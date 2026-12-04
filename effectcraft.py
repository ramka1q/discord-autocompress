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
import ctypes.wintypes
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

    install_panel((cfg or {}).get("lang", "en"), cfg)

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
            cli = os.path.join(os.path.dirname(exe), CLI)
            if path:
                ok, msg = _bridge(cli, "file.import", {"paths": [os.path.abspath(path)], "newComp": True})
                dc_core.dlog(f"EFFECTCRAFT import ok={ok} {msg}")
            try:
                _show_panel(cli)
            except Exception as e:
                dc_core.dlog("EFFECTCRAFT panel open fail " + repr(e))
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


# ------------------------------------------------ «Експорт у Discord» -- #
# Панель (ScriptUI) у самому EffectCraft: кнопка рендерить активну композицію у нашу папку
# експорту, а програма, побачивши готовий файл, стискає його (якщо завеликий) і вставляє в
# Discord. Скрипти EffectCraft не можуть запускати програми чи писати куди завгодно, тож
# зв'язок — через папку: Windows сама повідомляє про зміни в ній (ReadDirectoryChangesW),
# файл готовий, коли EffectCraft його відпустив (вдається відкрити без спільного доступу).
PANEL = "Discord Auto-Compress.jsx"


def export_dir():
    return os.path.join(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir(), "DiscordAutoCompress",
                        "effectcraft_export")


def panels_dir():
    """Папка ScriptUI-панелей EffectCraft (у його папці налаштувань, поруч із prefs.json)."""
    return os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "EffectCraft", "Scripts",
                        "ScriptUI Panels")


def panel_source(lang, cfg=None):
    import i18n
    T = {k: i18n.tr(lang, "ecp_" + k) for k in ("btn", "hint", "rendering", "done", "no_comp", "fail", "bg", "prog",
                                                  "left", "size", "size_auto", "size_full")}
    out = export_dir().replace("\\", "/")
    cfg = cfg or {}
    # ліміт Discord і звук — як у стисненні (dc_core): панель рахує, до якого розміру кадру
    # програма все одно стисне відео, і одразу рендерить у ньому (у рази швидше)
    lim = {"mb": float(cfg.get("target_mb") or 10), "akbps": int(cfg.get("audio_kbps") or 128),
           "auto": cfg.get("auto_scale", True) is not False}
    return """// %s - created by Discord Auto-Compress (rewritten on every start; edits here are lost).
// The button renders the active composition into the export folder; Discord Auto-Compress
// notices the finished file, compresses it if it is over the Discord limit and pastes it into Discord.
(function (me) {
    var OUT = %s;
    var T = %s;
    var LIM = %s;
    function pad(n) { return (n < 10 ? "0" : "") + n; }
    function stamp() {
        var d = new Date();
        return d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()) + "_" +
            pad(d.getHours()) + pad(d.getMinutes()) + pad(d.getSeconds());
    }
    function clean(s) {
        s = String(s).replace(/[\\\\\\/:*?"<>|\\u0000-\\u001f]/g, "_").replace(/^[\\s.]+|[\\s.]+$/g, "");
        return (s || "clip").substr(0, 48);
    }
    // a setter whose value is already there throws "nothing to change" in EffectCraft: that is fine
    function quiet(fn) {
        try { fn(); } catch (e) { if (!/nothing to change/i.test(String(e))) throw e; }
    }
    // In the EffectCraft window renderQueue.render() from a script blocks the whole window until the
    // render ends ("Not Responding"); there the render is started in the background instead and the
    // finished file reaches Discord through the export folder anyway. me.dacWait: tests (headless).
    function background() { return (me instanceof Panel) && typeof __call == "function" && !me.dacWait; }
    function norm(p) { return String(p).replace(/\\\\/g, "/").toLowerCase(); }
    function tidy(rq) {
        // our items from earlier exports that are finished (done / stopped / failed) leave the queue
        for (var i = rq.numItems; i >= 1; i--) {
            try {
                var x = rq.item(i), f = x.outputModule(1).file;
                if (x.status >= 3017 && norm(f.fsName || f).indexOf(norm(OUT)) == 0) x.remove();
            } catch (e) {}
        }
    }
    // --- the same sums as dc_core.fit_bitrates / pick_auto_scale (keep them in step) ---
    function ceilMb(t) { return Math.max(0.5, t - Math.max(0.2, t * 0.02)); }
    function videoKbps(d, a, has) {
        if (d <= 0) return null;
        return Math.floor((ceilMb(LIM.mb) * 8 * 1024 * 1024 - (has ? a * 1000 * d : 0)) / d / 1000);
    }
    function fitAudio(d, has) {
        var a = LIM.akbps, v = videoKbps(d, a, has), opts = [64, 48, 32, 24];
        if (!has || a <= 0 || (v && v >= 150)) return a;
        for (var i = 0; i < opts.length; i++) {
            if (opts[i] >= a) continue;
            a = opts[i];
            v = videoKbps(d, a, has);
            if (v && v >= 150) return a;
        }
        return a;
    }
    function discordShortSide(c, d) {
        // 0 = the compression keeps the size; else the shorter side it scales the video to
        if (!LIM.auto) return 0;
        var h = Math.min(c.width, c.height), cands = [0], all = [1080, 720, 480, 360, 240];
        for (var i = 0; i < all.length; i++) if (all[i] < h) cands.push(all[i]);
        var has = c.hasAudio !== false, v = videoKbps(d, fitAudio(d, has), has) || 0;
        for (var j = 0; j < cands.length; j++) {
            var eff = cands[j] == 0 ? h : Math.min(cands[j], h);
            if (v >= eff * 2.2) return cands[j];
        }
        return cands[cands.length - 1];
    }
    function renderFactor(c, d) {
        // full / half / third / quarter: the smallest render that is still not below the Discord size
        var s = discordShortSide(c, d), h = Math.min(c.width, c.height), f = 1;
        if (!s) return 1;
        for (var k = 2; k <= 4; k++) if (h / k >= s) f = k;
        return f;
    }
    var RES = ["", "full", "half", "third", "quarter"];
    var mode = "auto";
    try { if (app.settings.haveSetting("Discord Auto-Compress", "size")) mode = app.settings.getSetting("Discord Auto-Compress", "size"); } catch (e) {}
    function exportActive() {
        var c = app.project.activeItem;
        if (!c || !(c instanceof CompItem)) return { err: T.no_comp };
        var s = c.workAreaStart, d = c.workAreaDuration;
        if (!(d > 0)) { s = 0; d = c.duration; }
        var f = new File(OUT + "/" + clean(c.name) + "_" + stamp() + ".mp4");
        var rq = app.project.renderQueue;
        tidy(rq);
        var it = rq.items.add(c);
        try {
            quiet(function () { it.outputModule(1).file = f; });
            quiet(function () { it.timeSpanStart = s; });
            quiet(function () { it.timeSpanDuration = d; });
            var fct = mode == "full" ? 1 : renderFactor(c, d);
            if (fct > 1) {
                quiet(function () { it.setSettings({ resolution: RES[fct] }); });
                // a smaller frame needs fewer bits: lighter file, faster encode (the compression follows)
                try { __call("renderQueue.setOutputModule", { bitrate: Math.max(3000, Math.round(15000 / (fct * fct))) }); } catch (e) {}
            }
            sizeText = Math.round(c.width / fct) + "x" + Math.round(c.height / fct);
            if (background()) {
                var started = false;
                try {
                    __call("renderQueue.render", { wait: false });
                    started = true;
                } catch (e) {
                    if (!/invalid parameters/i.test(String(e))) throw e;    // then: the old way below
                }
                if (started) return { file: f, bg: true };
            }
            rq.render();
        } catch (e) {
            try { it.remove(); } catch (e2) {}
            throw e;
        }
        try { it.remove(); } catch (e) {}
        return { file: f };
    }
    var w = (me instanceof Panel) ? me : new Window("palette", "Discord", undefined, { resizeable: true });
    w.orientation = "column";
    w.alignChildren = ["fill", "top"];
    w.margins = 10;
    w.spacing = 8;
    var b = w.add("button", undefined, T.btn);
    var row = w.add("group");
    row.orientation = "row";
    row.alignChildren = ["left", "center"];
    row.add("statictext", undefined, T.size);
    var dd = row.add("dropdownlist", undefined, [T.size_auto, T.size_full]);
    dd.selection = mode == "full" ? 1 : 0;
    dd.onChange = function () {
        mode = dd.selection && dd.selection.index == 1 ? "full" : "auto";
        try { app.settings.saveSetting("Discord Auto-Compress", "size", mode); } catch (e) {}
    };
    var st = w.add("statictext", undefined, T.hint, { multiline: true });
    // Background render: once a second the panel reads the queue's progress and shows the percent and
    // the time left; it stops by itself when the render ends. EffectCraft runs scheduled tasks as code
    // strings in the script's global scope, hence the global name.
    var task = null, sizeText = "";
    function clock(sec) {
        sec = Math.max(0, Math.round(sec));
        var h = Math.floor(sec / 3600), m = Math.floor(sec / 60) %% 60, s = sec %% 60;
        return (h ? h + ":" + pad(m) : m) + ":" + pad(s);
    }
    function progressText(p) {
        var pct = p.total ? Math.min(99, Math.floor(100 * p.done / p.total)) : 0;
        var left = (typeof p.remaining == "number") ? p.remaining
            : (p.done > 0 && p.total ? p.item_elapsed / p.done * (p.total - p.done) : null);
        return (sizeText ? sizeText + " · " : "") + T.prog.replace("{pct}", pct) +
            (left === null ? "" : T.left.replace("{t}", clock(left)));
    }
    function stopTicking() {
        if (task !== null) { try { app.cancelTask(task); } catch (e) {} task = null; }
        b.enabled = true;
    }
    function tick() {
        var r = null;
        try { r = __call("renderQueue.list", {}); } catch (e) {}
        if (!r || !r.rendering || !r.progress) {
            if (task !== null) st.text = T.done;
            return stopTicking();
        }
        st.text = progressText(r.progress);
    }
    $.global.__dacExportTick = tick;
    w.progressText = progressText;
    w.renderFactor = renderFactor;
    w.sizeBox = dd;
    b.onClick = function () {
        b.enabled = false;
        st.text = T.rendering;
        try {
            var r = exportActive();
            st.text = r.err ? r.err : (r.bg ? T.bg : T.done);
            if (r.bg && typeof app.scheduleTask == "function") {
                task = app.scheduleTask("__dacExportTick()", 1000, true);
                return;                                   // the button comes back when the render ends
            }
        } catch (e) {
            st.text = T.fail + " " + e;
        }
        b.enabled = true;
    };
    w.exportActive = exportActive;
    if (w instanceof Window) { w.center(); w.show(); } else { w.layout.layout(true); }
    return w;
})(this);
""" % (PANEL, json.dumps(out, ensure_ascii=False), json.dumps(T, ensure_ascii=False), json.dumps(lim))


def install_panel(lang, cfg=None):
    """Покласти (оновити) нашу панель у папку ScriptUI-панелей EffectCraft. Пише лише коли
    вміст змінився. Повертає шлях або None."""
    try:
        os.makedirs(export_dir(), exist_ok=True)
        d = panels_dir()
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, PANEL)
        src = panel_source(lang, cfg).encode("utf-8")
        try:
            with open(p, "rb") as f:
                if f.read() == src:
                    return p
        except OSError:
            pass
        with open(p, "wb") as f:
            f.write(src)
        dc_core.dlog("EFFECTCRAFT panel written -> " + p)
        return p
    except Exception as e:
        dc_core.dlog("EFFECTCRAFT panel write fail " + repr(e))
        return None


def _bridge(cli, command, params):
    r = subprocess.run([cli, "run", command, json.dumps(params), "--bridge", str(PORT), "--json"],
                       capture_output=True, timeout=90, creationflags=dc_core.NO_WINDOW)
    out = (r.stdout or b"").decode("utf-8", "replace") + (r.stderr or b"").decode("utf-8", "replace")
    # у відповіді буває "error":null — це успіх; помилка — "error":"…" або "error":{…}
    return r.returncode == 0 and not re.search(r'"error"\s*:\s*(?!null)', out), out.strip()[-300:]


def _show_panel(cli):
    """Відкрити нашу панель у EffectCraft — один раз (далі EffectCraft сам відкриває панелі,
    що були відкриті при виході; з меню Window її теж видно)."""
    mark = os.path.join(os.path.dirname(export_dir()), "ec_panel_shown")
    if os.path.exists(mark):
        return
    ok, out = _bridge(cli, "window.scriptPanel", {"name": PANEL})
    if not ok and "no" in out.lower():
        # раптом папка панелей у цієї версії інша — нехай EffectCraft сам скопіює панель куди треба
        p = os.path.join(panels_dir(), PANEL)
        ok2, out2 = _bridge(cli, "file.installScriptUIPanel", {"path": p})
        dc_core.dlog(f"EFFECTCRAFT panel install via bridge ok={ok2} {out2}")
        ok, out = _bridge(cli, "window.scriptPanel", {"name": PANEL})
    dc_core.dlog(f"EFFECTCRAFT panel open ok={ok} {out}")
    if ok:
        try:
            open(mark, "w").close()
        except OSError:
            pass


def _exclusive(path):
    """Чи файл уже ніхто не тримає відкритим (EffectCraft дописав і закрив)."""
    k = ctypes.windll.kernel32
    k.CreateFileW.restype = ctypes.c_void_p
    k.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p,
                              ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]
    h = k.CreateFileW(path, 0x80000000, 0, None, 3, 0, None)       # GENERIC_READ, без спільного доступу
    if h in (None, ctypes.c_void_p(-1).value):
        return False
    k.CloseHandle(ctypes.c_void_p(h))
    return True


class ExportWatch:
    """Стежить за папкою експорту; on_file(path) — з ФОНОВОГО потоку, один раз на готовий файл."""

    def __init__(self, on_file, folder=None):
        self.on_file, self.folder = on_file, folder or export_dir()
        self._seen = set()
        self._h = None
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        k = ctypes.windll.kernel32
        try:
            os.makedirs(self.folder, exist_ok=True)
            self._cleanup()
            k.CreateFileW.restype = ctypes.c_void_p
            k.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p,
                                      ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]
            k.ReadDirectoryChangesW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_bool,
                                                ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong), ctypes.c_void_p,
                                                ctypes.c_void_p]
            # FILE_LIST_DIRECTORY, спільний доступ — усім, BACKUP_SEMANTICS (так відкривається папка)
            self._h = k.CreateFileW(self.folder, 0x0001, 0x7, None, 3, 0x02000000, None)
            if self._h in (None, ctypes.c_void_p(-1).value):
                dc_core.dlog("EFFECTCRAFT export watch: cannot open folder")
                return
            buf = ctypes.create_string_buffer(32768)
            n = ctypes.c_ulong()
            while True:
                # FILE_NAME | SIZE | LAST_WRITE; виклик чекає, доки в папці щось зміниться
                if not k.ReadDirectoryChangesW(self._h, buf, len(buf), False, 0x1 | 0x8 | 0x10,
                                               ctypes.byref(n), None, None):
                    dc_core.dlog("EFFECTCRAFT export watch stopped")
                    return
                names = set()
                off = 0
                while n.value:
                    nxt, act, ln = struct.unpack_from("<III", buf.raw, off)
                    if act != 2:                                   # не FILE_ACTION_REMOVED
                        names.add(buf.raw[off + 12: off + 12 + ln].decode("utf-16-le"))
                    if not nxt:
                        break
                    off += nxt
                for name in names:
                    self._check(os.path.join(self.folder, name))
        except Exception as e:
            dc_core.dlog("EFFECTCRAFT export watch fail " + repr(e))

    def _check(self, p):
        if not p.lower().endswith((".mp4", ".mov", ".webm")):
            return
        try:
            st = os.stat(p)
        except OSError:
            return
        key = (os.path.normcase(p), st.st_size, st.st_mtime_ns)
        if st.st_size <= 0 or key in self._seen or not _exclusive(p):
            return
        self._seen.add(key)
        if any(k[0] == key[0] for k in self._seen if k != key):
            return                                                  # цей файл уже віддали
        try:
            info = dc_core.ffprobe_info(p)                          # цілий відеофайл?
            whole = info["duration"] > 0 and info["width"] > 0
        except Exception:
            whole = False
        if not whole:
            # ffprobe_info не кидає виняток на битому файлі, а дає тривалість 0. Битий і вже ніким не
            # відкритий файл = рендер обірвали (EffectCraft закрили посеред рендера) — не відправляємо
            self._seen.discard(key)
            dc_core.dlog(f"EFFECTCRAFT export not a whole video (render cut off?) {os.path.basename(p)}")
            return
        dc_core.dlog(f"EFFECTCRAFT export ready {os.path.basename(p)} {st.st_size / 1048576:.1f}MB")
        try:
            self.on_file(p)
        except Exception as e:
            dc_core.dlog("EFFECTCRAFT export handler fail " + repr(e))

    def _cleanup(self, days=7):
        """Старі експорти (старші за тиждень) прибираємо — вони вже в Discord."""
        lim = time.time() - days * 86400
        for f in os.listdir(self.folder):
            p = os.path.join(self.folder, f)
            try:
                if os.path.isfile(p) and os.path.getmtime(p) < lim:
                    os.remove(p)
            except OSError:
                pass


DISCORD_EXES = ("discord.exe", "discordptb.exe", "discordcanary.exe")


def _windows_of(exes):
    """Видимі головні вікна процесів з цими іменами: [(hwnd, площа)], найбільше першим."""
    u = ctypes.windll.user32
    k = ctypes.windll.kernel32
    found = []
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(h, _l):
        hv = ctypes.c_void_p(h)
        if not u.IsWindowVisible(hv) or u.GetWindow(hv, 4) or not u.GetWindowTextLengthW(hv):   # GW_OWNER
            return True
        p = ctypes.c_ulong(0)
        u.GetWindowThreadProcessId(hv, ctypes.byref(p))
        hp = k.OpenProcess(0x1000, False, p.value)                      # QUERY_LIMITED_INFORMATION
        if hp:
            buf = ctypes.create_unicode_buffer(520)
            n = ctypes.c_ulong(520)
            if k.QueryFullProcessImageNameW(ctypes.c_void_p(hp), 0, buf, ctypes.byref(n)) \
                    and os.path.basename(buf.value).lower() in exes:
                # саме wintypes.RECT: discord_overlay оголошує GetWindowRect з LP_RECT, і власна
                # структура тоді відкидається (вікно Discord мовчки не знаходилось)
                r = ctypes.wintypes.RECT()
                u.GetWindowRect(hv, ctypes.byref(r))
                found.append((h, (r.right - r.left) * (r.bottom - r.top)))
            k.CloseHandle(ctypes.c_void_p(hp))
        return True
    try:
        u.EnumWindows(proto(cb), None)
    except Exception:
        pass
    return sorted(found, key=lambda x: -x[1])


def discord_window():
    w = _windows_of(DISCORD_EXES)
    return w[0][0] if w else None


def bring_front(h):
    """Вікно наперед, навіть коли активна інша програма (EffectCraft): на мить під'єднуємось до
    потоку активного вікна, інакше Windows лише блимне кнопкою на панелі завдань."""
    u = ctypes.windll.user32
    hv = ctypes.c_void_p(h)
    if u.IsIconic(hv):
        u.ShowWindow(hv, 9)                                             # SW_RESTORE
    fg = u.GetForegroundWindow()
    t1 = u.GetWindowThreadProcessId(ctypes.c_void_p(fg), None)
    t2 = ctypes.windll.kernel32.GetCurrentThreadId()
    if t1 and t1 != t2:
        u.AttachThreadInput(t2, t1, True)
        ok = u.SetForegroundWindow(hv)
        u.AttachThreadInput(t2, t1, False)
    else:
        ok = u.SetForegroundWindow(hv)
    return bool(ok)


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
