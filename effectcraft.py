#!/usr/bin/env python3
"""
effectcraft.py — EffectCraft (ArtCraft) як редактор замість вбудованого (перемикач у меню).
Програма запускається з `--control PORT`, а відео передається їй через effectcraft-cli
(`--bridge PORT run file.import {"paths": [...], "newComp": true}`): файл імпортується і
з нього одразу робиться композиція. Якщо EffectCraft уже відкритий з тим самим портом
(наприклад, через «EffectCraft + Claude.bat») — відео відкривається в ньому, другого вікна нема.
Тільки стандартна бібліотека.
"""
import base64
import ctypes
import json
import os
import re
import socket
import struct
import subprocess
import tempfile
import threading
import time
import urllib.request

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


def _registry_dir():
    """Інсталятор EffectCraft пише HKLM (або HKCU) Software\\EffectCraft\\InstallDir."""
    try:
        import winreg
    except ImportError:
        return None
    for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(root, r"Software\EffectCraft") as k:
                return winreg.QueryValueEx(k, "InstallDir")[0]
        except OSError:
            continue
    return None


def _candidates():
    env = os.environ.get
    d = _registry_dir()
    if d:
        yield os.path.join(d, EXE)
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


def forget():
    """Скинути кеш пошуку (після встановлення)."""
    _cache.update(t=0.0, path=None)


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


# --------------------------------------------- автоматичне встановлення -- #
# Лише з ОФІЦІЙНИХ релізів на GitHub (storytold/craft-launcher, storytold/effectcraft), з
# перевіркою SHA-256, яку GitHub публікує для кожного файла. Обидва MSI ставляться одним
# запитом Windows «Дозволити зміни?» (вони встановлюються для всіх користувачів ПК).
REPOS = (("launcher", "storytold/craft-launcher", "ArtCraft Launcher"),
         ("effectcraft", "storytold/effectcraft", "EffectCraft"))
_UA = {"User-Agent": "DAC-effectcraft/1.0", "Accept": "application/vnd.github+json"}


class SetupError(Exception):
    """code — ключ тексту помилки (ecs_err_*), arg — подробиці для тексту."""
    def __init__(self, code, arg=""):
        super().__init__(f"{code} {arg}")
        self.code, self.arg = code, arg


def _arch():
    a = (os.environ.get("PROCESSOR_ARCHITEW6432") or os.environ.get("PROCESSOR_ARCHITECTURE") or "").upper()
    return "arm64" if a == "ARM64" else "x64"


def _get(url, timeout=25):
    return urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=timeout)


def latest(repo):
    """Останній реліз: {"name","url","size","sha256","version"} інсталятора MSI для Windows."""
    with _get(f"https://api.github.com/repos/{repo}/releases/latest") as r:
        d = json.loads(r.read().decode("utf-8"))
    tail = f"-windows-{_arch()}.msi"
    assets = d.get("assets") or []
    a = next((x for x in assets if x.get("name", "").endswith(tail)), None)
    if a is None:
        raise SetupError("ecs_err_net", repo)
    sha = ""
    dig = a.get("digest") or ""
    if dig.startswith("sha256:"):
        sha = dig[7:].lower()
    if not sha:                                   # старіші релізи: список сум окремим файлом
        sums = next((x for x in assets if x.get("name") == "SHA256SUMS.txt"), None)
        if sums:
            with _get(sums["browser_download_url"]) as r:
                for line in r.read().decode("utf-8", "replace").splitlines():
                    m = re.match(r"([0-9a-fA-F]{64})\s+\*?(.+)$", line.strip())
                    if m and m.group(2).strip() == a["name"]:
                        sha = m.group(1).lower()
    if not re.fullmatch(r"[0-9a-f]{64}", sha):
        raise SetupError("ecs_err_hash", a["name"])
    return {"name": a["name"], "url": a["browser_download_url"], "size": int(a.get("size") or 0),
            "sha256": sha, "version": d.get("tag_name", "")}


def _download(url, dst, progress):
    with _get(url, timeout=60) as r, open(dst + ".part", "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        got = 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            f.write(chunk)
            got += len(chunk)
            if total:
                progress(got / total)
    os.replace(dst + ".part", dst)


def _sha256(path):
    """SHA-256 через certutil (є в кожній Windows; hashlib у старому exe немає)."""
    r = subprocess.run(["certutil", "-hashfile", path, "SHA256"], capture_output=True,
                       creationflags=dc_core.NO_WINDOW, timeout=300)
    m = re.search(r"\b([0-9a-f]{64})\b", (r.stdout or b"").decode("ascii", "replace").replace(" ", "").lower())
    return m.group(1) if m else ""


class _SEI(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_ulong), ("fMask", ctypes.c_ulong), ("hwnd", ctypes.c_void_p),
                ("lpVerb", ctypes.c_wchar_p), ("lpFile", ctypes.c_wchar_p), ("lpParameters", ctypes.c_wchar_p),
                ("lpDirectory", ctypes.c_wchar_p), ("nShow", ctypes.c_int), ("hInstApp", ctypes.c_void_p),
                ("lpIDList", ctypes.c_void_p), ("lpClass", ctypes.c_wchar_p), ("hkeyClass", ctypes.c_void_p),
                ("dwHotKey", ctypes.c_ulong), ("hIcon", ctypes.c_void_p), ("hProcess", ctypes.c_void_p)]


def _ps_quote(v):
    return "'" + str(v).replace("'", "''") + "'"


def _run_elevated(msis, result_file):
    """Один запит Windows (UAC) -> msiexec для кожного MSI по черзі. Повертає коди виходу."""
    lines = ["$codes = @()"]
    for msi, folder in msis:
        args = f'/i "{msi}" INSTALLFOLDER="{folder}" ALLUSERS=1 /passive /norestart'
        lines.append(f"$p = Start-Process -FilePath msiexec.exe -ArgumentList {_ps_quote(args)} -Wait -PassThru")
        lines.append("$codes += $p.ExitCode")
        lines.append("if ($p.ExitCode -ne 0 -and $p.ExitCode -ne 3010) { break }")
    lines.append(f"Set-Content -LiteralPath {_ps_quote(result_file)} -Value ($codes -join ',') -Encoding ascii")
    enc = base64.b64encode("\n".join(lines).encode("utf-16-le")).decode("ascii")
    sei = _SEI()
    sei.cbSize = ctypes.sizeof(_SEI)
    sei.fMask = 0x00000040                       # SEE_MASK_NOCLOSEPROCESS
    sei.lpVerb = "runas"
    sei.lpFile = "powershell.exe"
    sei.lpParameters = f"-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -EncodedCommand {enc}"
    sei.nShow = 0
    sh = ctypes.windll.shell32
    sh.ShellExecuteExW.argtypes = [ctypes.POINTER(_SEI)]
    if not sh.ShellExecuteExW(ctypes.byref(sei)):
        err = ctypes.GetLastError()
        raise SetupError("ecs_err_uac" if err == 1223 else "ecs_err_msi", str(err))
    k = ctypes.windll.kernel32
    k.WaitForSingleObject(ctypes.c_void_p(sei.hProcess), 0xFFFFFFFF)
    k.CloseHandle(ctypes.c_void_p(sei.hProcess))
    try:
        with open(result_file, encoding="ascii") as f:
            return [int(x) for x in f.read().strip().split(",") if x.strip()]
    except (OSError, ValueError):
        return []


def install(folder, progress):
    """Скачати й встановити лаунчер ArtCraft і EffectCraft у папку folder (блокує — з фонового
    потоку). progress(stage, frac): stage = check / dl_launcher / dl_effectcraft / verify / install.
    Повертає шлях до effectcraft.exe або кидає SetupError."""
    folder = os.path.abspath(folder)
    work = os.path.join(tempfile.gettempdir(), "dac_effectcraft")
    os.makedirs(work, exist_ok=True)
    progress("check", 0.0)
    try:
        rel = {key: latest(repo) for key, repo, _n in REPOS}
    except SetupError:
        raise
    except Exception as e:
        dc_core.dlog("EFFECTCRAFT setup: release info fail " + repr(e))
        raise SetupError("ecs_err_net", str(e)[:80])
    files = {}
    for key, _repo, _n in REPOS:
        a = rel[key]
        dst = os.path.join(work, a["name"])
        if not (os.path.isfile(dst) and os.path.getsize(dst) == a["size"] and _sha256(dst) == a["sha256"]):
            try:
                _download(a["url"], dst, lambda f, k=key: progress("dl_" + k, f))
            except Exception as e:
                dc_core.dlog(f"EFFECTCRAFT setup: download {a['name']} fail " + repr(e))
                raise SetupError("ecs_err_net", str(e)[:80])
            progress("verify", 0.0)
            if _sha256(dst) != a["sha256"]:
                try:
                    os.remove(dst)
                except OSError:
                    pass
                raise SetupError("ecs_err_hash", a["name"])
        files[key] = dst
    dc_core.dlog(f"EFFECTCRAFT setup: installing {rel['launcher']['version']} + {rel['effectcraft']['version']} "
                 f"into {folder}")
    progress("install", 0.0)
    res = os.path.join(work, "result.txt")
    try:
        os.remove(res)
    except OSError:
        pass
    codes = _run_elevated([(files["launcher"], os.path.join(folder, "ArtCraft Launcher")),
                           (files["effectcraft"], os.path.join(folder, "EffectCraft"))], res)
    dc_core.dlog(f"EFFECTCRAFT setup: msiexec codes {codes}")
    if len(codes) < 2 or any(c not in (0, 3010) for c in codes):
        bad = next((c for c in codes if c not in (0, 3010)), None)
        raise SetupError("ecs_err_uac" if bad == 1602 else "ecs_err_msi", str(bad if bad is not None else "?"))
    forget()
    exe = find({})
    if not exe:
        exe = os.path.join(folder, "EffectCraft", EXE)
        if not os.path.isfile(exe):
            raise SetupError("ecs_err_msi", "no exe")
    return exe


def default_folder():
    return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "Programs", "ArtCraft")
