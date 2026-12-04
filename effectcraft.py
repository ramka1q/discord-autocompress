#!/usr/bin/env python3
"""
effectcraft.py — EffectCraft (ArtCraft) як редактор замість вбудованого (перемикач у меню).
Програма запускається з `--control PORT`, а відео передається їй через effectcraft-cli
(`--bridge PORT run file.import {"paths": [...], "newComp": true}`): файл імпортується і
з нього одразу робиться композиція. Якщо EffectCraft уже відкритий з тим самим портом
(наприклад, через «EffectCraft + Claude.bat») — відео відкривається в ньому, другого вікна нема.
Тільки стандартна бібліотека.
"""
import ctypes
import json
import os
import socket
import struct
import subprocess
import threading
import time

import dc_core

PORT = 9877                     # той самий порт, що й у «EffectCraft + Claude.bat»
EXE = "effectcraft.exe"
CLI = "effectcraft-cli.exe"
_cache = {"t": 0.0, "path": None}


# ------------------------------------------------------------ де встановлено -- #
def _lnk_target(path):
    """Шлях, на який веде ярлик .lnk (формат MS-SHLLINK, LinkInfo -> LocalBasePath)."""
    try:
        with open(path, "rb") as f:
            b = f.read(65536)
        if len(b) < 0x4C or struct.unpack_from("<I", b, 0)[0] != 0x4C:
            return None
        flags = struct.unpack_from("<I", b, 0x14)[0]
        pos = 0x4C
        if flags & 0x01:                                   # HasLinkTargetIDList
            pos += 2 + struct.unpack_from("<H", b, pos)[0]
        if not flags & 0x02:                               # HasLinkInfo
            return None
        hsize = struct.unpack_from("<I", b, pos + 4)[0]
        if hsize >= 0x24:                                  # є Unicode-шлях
            off = struct.unpack_from("<I", b, pos + 0x1C)[0]
            if off:
                s = b[pos + off:]
                end = 0
                while end + 1 < len(s) and s[end:end + 2] != b"\0\0":
                    end += 2
                return s[:end].decode("utf-16-le", "replace") or None
        off = struct.unpack_from("<I", b, pos + 0x10)[0]
        if not off:
            return None
        s = b[pos + off:]
        return s[:s.index(b"\0")].decode("mbcs", "replace") or None
    except (OSError, ValueError, struct.error):
        return None


def _candidates():
    env = os.environ.get
    dirs = [os.path.join(env("PUBLIC") or r"C:\Users\Public", "Desktop"),
            os.path.join(os.path.expanduser("~"), "Desktop"),
            os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
            os.path.join(env("ProgramData") or r"C:\ProgramData", r"Microsoft\Windows\Start Menu\Programs"),
            os.path.join(env("APPDATA") or "", r"Microsoft\Windows\Start Menu\Programs")]
    for d in dirs:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if n.lower().endswith(".lnk") and "effectcraft" in n.lower():
                t = _lnk_target(os.path.join(d, n))
                if t and t.lower().endswith(EXE):
                    yield t
    for root in (env("ProgramFiles"), env("LOCALAPPDATA") and os.path.join(env("LOCALAPPDATA"), "Programs")):
        if root:
            yield os.path.join(root, "EffectCraft", EXE)


def find(cfg=None):
    """Повний шлях до effectcraft.exe або None. Спершу — шлях, вказаний у меню."""
    p = (cfg or {}).get("effectcraft_path") or ""
    if p and os.path.isfile(p):
        return p
    now = time.monotonic()
    if now - _cache["t"] < 30:
        return _cache["path"]
    found = next((c for c in _candidates() if os.path.isfile(c)), None)
    _cache.update(t=now, path=found)
    return found


def wanted(cfg):
    """У меню вибрано EffectCraft і він є на ПК."""
    return (cfg or {}).get("editor_app") == "effectcraft" and bool(find(cfg))


# ------------------------------------------------------------------ запуск -- #
def _port_open():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=0.25):
            return True
    except OSError:
        return False


def _front(pid=None):
    """Вікно EffectCraft — наперед (ми зараз активні, тож Windows це дозволяє)."""
    u = ctypes.windll.user32
    k = ctypes.windll.kernel32
    found = []
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(h, _l):
        if not u.IsWindowVisible(ctypes.c_void_p(h)) or u.GetWindow(ctypes.c_void_p(h), 4):   # GW_OWNER
            return True
        p = ctypes.c_ulong(0)
        u.GetWindowThreadProcessId(ctypes.c_void_p(h), ctypes.byref(p))
        hp = k.OpenProcess(0x1000, False, p.value)                      # QUERY_LIMITED_INFORMATION
        if hp:
            buf = ctypes.create_unicode_buffer(520)
            n = ctypes.c_ulong(520)
            if k.QueryFullProcessImageNameW(ctypes.c_void_p(hp), 0, buf, ctypes.byref(n)) \
                    and buf.value.lower().endswith("\\" + EXE):
                found.append(h)
            k.CloseHandle(ctypes.c_void_p(hp))
        return True
    try:
        u.EnumWindows(proto(cb), None)
        for h in found[:1]:
            if u.IsIconic(ctypes.c_void_p(h)):
                u.ShowWindow(ctypes.c_void_p(h), 9)                     # SW_RESTORE
            u.SetForegroundWindow(ctypes.c_void_p(h))
    except Exception:
        pass


def open_video(cfg, path=None, on_done=None):
    """Відкрити EffectCraft (і відео в ньому, якщо path). Робота — у фоновому потоці.
    on_done(ok, msg) — з ФОНОВОГО потоку. Повертає False, якщо EffectCraft не знайдено."""
    exe = find(cfg)
    if not exe:
        return False

    def work():
        ok, msg = True, ""
        try:
            if not _port_open():
                subprocess.Popen([exe, "--control", str(PORT)], cwd=os.path.dirname(exe),
                                 creationflags=0x00000008 | 0x00000200)  # DETACHED | NEW_PROCESS_GROUP
                t0 = time.monotonic()
                while not _port_open() and time.monotonic() - t0 < 60:
                    time.sleep(0.3)
                dc_core.dlog(f"EFFECTCRAFT started, control port after {time.monotonic() - t0:.1f}s")
            if path:
                cli = os.path.join(os.path.dirname(exe), CLI)
                args = json.dumps({"paths": [os.path.abspath(path)], "newComp": True})
                r = subprocess.run([cli, "run", "file.import", args, "--bridge", str(PORT), "--json"],
                                   capture_output=True, timeout=90, creationflags=dc_core.NO_WINDOW)
                out = (r.stdout or b"").decode("utf-8", "replace") + (r.stderr or b"").decode("utf-8", "replace")
                ok = r.returncode == 0 and '"error"' not in out
                msg = out.strip()[-300:]
                dc_core.dlog(f"EFFECTCRAFT import rc={r.returncode} {msg}")
            _front()
        except Exception as e:
            ok, msg = False, repr(e)
            dc_core.dlog("EFFECTCRAFT fail " + msg)
        if on_done:
            try:
                on_done(ok, msg)
            except Exception:
                pass
    threading.Thread(target=work, daemon=True).start()
    return True
