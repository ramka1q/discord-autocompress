#!/usr/bin/env python3
"""
exe_update.py — програма сама замінює свій старий DiscordAutoCompress.exe на новий.
Звичайне оновлення (update.py) качає лише код, а сам exe лишався тим, який людина колись
скачала. Тут: качаємо новий exe з релізу поруч зі старим, звіряємо SHA-256, пробно запускаємо
(--ping) і лише перед перезапуском міняємо місцями. Щось не так — лишається старий.
Випуск нового exe: зібрати, викласти в реліз, вписати сюди URL, SIZE і SHA256.
Тільки стандартна бібліотека.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time
import urllib.request

URL = "https://github.com/ramka1q/discord-autocompress/releases/download/v3.7.0/DiscordAutoCompress.exe"
SIZE = 11874184
SHA256 = "07a089cad94d5157f46d4d0b3eca97dc546d58698d075172d97aa301b79d9cc2"
NO_WINDOW = 0x08000000


def _log(m):
    try:
        import dc_core
        dc_core.dlog("EXE: " + m)
    except Exception:
        pass


def _paths(exe=None):
    exe = os.path.abspath(exe or sys.executable)
    root = os.path.splitext(exe)[0]
    return exe, root + ".new.exe", root + ".old.exe", os.path.join(os.path.dirname(exe), ".exe_update")


def _sha(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
    except OSError:
        return ""
    return h.hexdigest()


def _rm(p):
    try:
        os.remove(p)
    except OSError:
        pass


def clean_env():
    """Середовище без слідів поточного onefile-exe (інакше дочірній exe вважає себе його частиною)."""
    return {k: v for k, v in os.environ.items()
            if not k.startswith(("_PYI", "_MEI")) and k not in ("TCL_LIBRARY", "TK_LIBRARY", "TKPATH")}


def _runs(exe):
    """Чи новий exe взагалі запускається на цьому ПК (антивірус, пошкодження)."""
    try:
        return subprocess.run([exe, "--ping"], env=clean_env(), creationflags=NO_WINDOW,
                              stdin=subprocess.DEVNULL, timeout=90).returncode == 0
    except Exception as e:
        _log(f"trial run failed {e!r}")
        return False


def prepare(exe=None):
    """У фоні: True — новий exe скачаний, перевірений і чекає перезапуску (його зробить swap)."""
    if not exe and not getattr(sys, "frozen", False):
        return False
    exe, new, old, mark = _paths(exe)
    _rm(old)
    if _sha(exe) == SHA256:
        _rm(new)
        _rm(mark)
        return False
    try:                                  # невдала спроба цієї ж версії — не частіше разу на добу
        with open(mark, encoding="utf-8") as f:
            sha, t = f.read().split("|")
        if sha == SHA256 and 0 <= time.time() - float(t) < 86400:
            return False
    except (OSError, ValueError):
        pass
    try:
        if _sha(new) != SHA256:
            if shutil.disk_usage(os.path.dirname(exe)).free < SIZE * 4:
                _log("not enough disk space")
                return False
            req = urllib.request.Request(URL, headers={"User-Agent": "DAC-Updater/3.0"})
            with urllib.request.urlopen(req, timeout=20) as r, open(new, "wb") as f:
                shutil.copyfileobj(r, f, 1 << 18)
        if _sha(new) != SHA256:
            raise ValueError("checksum mismatch")
    except Exception as e:                # нема мережі / обірвалось — спробуємо при наступному старті
        _log(f"download failed {e!r}")
        _rm(new)
        return False
    try:                                  # далі — лише одна спроба на добу: ніяких кіл перезапусків
        with open(mark, "w", encoding="utf-8") as f:
            f.write(f"{SHA256}|{int(time.time())}")
    except OSError:
        return False
    if not _runs(new):
        _log("new exe does not start here -> keeping the old one")
        _rm(new)
        return False
    _log("new exe is ready")
    return True


def swap(exe=None):
    """Безпосередньо перед перезапуском. Windows дозволяє перейменувати запущений exe, але не
    перезаписати його; після заміни ця копія вже не має довантажувати свої модулі."""
    if not exe and not getattr(sys, "frozen", False):
        return False
    exe, new, old, _mark = _paths(exe)
    if not os.path.exists(new) or _sha(new) != SHA256:
        return False
    try:
        _rm(old)
        os.rename(exe, old)
    except OSError as e:
        _log(f"swap failed {e!r}")
        return False
    try:
        os.rename(new, exe)
    except OSError as e:
        _log(f"swap failed, old exe is back {e!r}")
        os.rename(old, exe)
        return False
    _log("exe replaced")
    return True
