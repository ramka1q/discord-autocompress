#!/usr/bin/env python3
"""
webov.py — вікно стиснення (оверлей над Discord) у веб-дизайні Moon.

Логіку не дублюємо: працює звичайний Tk-оверлей (discord_overlay.Overlay), але його вікно
сховане. Те, що він малює на своєму canvas (тексти, кнопки, чипи, кільце прогресу, поле
вводу), ~30 разів/с перетворюється на «сцену» (JSON) і показується у вікні Edge з живою
луною (webui/index.html#overlay). Кліки з веб-сторінки викликають ті самі команди кнопок.

Вікно Edge для оверлея запускається ЗАЗДАЛЕГІДЬ (сховане), тому після Ctrl+V воно
з'являється одразу, без очікування запуску браузера.
"""
import ctypes
from ctypes import wintypes
import json
import os
import subprocess
import threading
import time

import dc_core

user32 = ctypes.windll.user32
TITLE = "DAC Overlay"
_st = {"proc": None, "hwnd": None, "cur": None, "launched": 0.0}

GWL_STYLE, GWL_EXSTYLE = -16, -20
WS_CAPTION, WS_THICKFRAME, WS_SYSMENU = 0x00C00000, 0x00040000, 0x00080000
WS_MINIMIZEBOX, WS_MAXIMIZEBOX = 0x00020000, 0x00010000
WS_EX_TOOLWINDOW, WS_EX_APPWINDOW = 0x00000080, 0x00040000
HWND_TOPMOST = -1
SWP_NOACTIVATE, SWP_SHOWWINDOW, SWP_FRAMECHANGED, SWP_HIDEWINDOW = 0x10, 0x40, 0x20, 0x80


def _find():
    from webui import _find_window
    h = _find_window(TITLE)
    if not h:
        # шукаємо і сховане вікно (IsWindowVisible = False)
        found = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def cb(hwnd, _):
            n = user32.GetWindowTextLengthW(hwnd)
            if n:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                if buf.value == TITLE:
                    found.append(hwnd)
            return True
        user32.EnumWindows(cb, 0)
        h = found[0] if found else None
    return h


def _stuck_windows():
    """Edge-вікна, сторінка в яких так і не завантажилась: замість назви вони показують голу адресу
    («127.0.0.1…»). Сторож шукає вікно за назвою «DAC Overlay», тож такі вікна раніше накопичувались
    десятками (кожні 10 с нове)."""
    from webui import _is_edge
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(hwnd, _):
        n = user32.GetWindowTextLengthW(hwnd)
        if n:
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if buf.value.startswith("127.0.0.1") and _is_edge(hwnd):
                found.append(hwnd)
        return True
    user32.EnumWindows(cb, 0)
    return found


def close_stuck():
    """Закриває завислі вікна оверлея і процес, який їх запустив.
    Щойно запущене (до 15 с) не чіпаємо — воно може ще вантажитись."""
    if time.monotonic() - float(_st.get("launched") or 0.0) < 15.0:
        return
    for h in _stuck_windows():
        user32.PostMessageW(ctypes.c_void_p(h), 0x0010, 0, 0)       # WM_CLOSE
    p = _st.get("proc")
    if p is not None and p.poll() is None:
        try:
            p.kill()
        except OSError:
            pass
    _st["proc"] = None


def _style(hwnd):
    """Без кнопки на панелі задач (рамку Edge не чіпаємо — її ховає обрізка вікна в place)."""
    h = ctypes.c_void_p(hwnd)
    user32.GetWindowLongW.restype = ctypes.c_long
    ex = user32.GetWindowLongW(h, GWL_EXSTYLE)
    if not ex & WS_EX_TOOLWINDOW:
        user32.SetWindowLongW(h, GWL_EXSTYLE, (ex | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW)
    try:      # свої заокруглення робимо регіоном — системні вимикаємо
        v = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(h, 33, ctypes.byref(v), ctypes.sizeof(v))
    except Exception:
        pass


# стандартні типи wintypes: discord_overlay оголошує GetWindowRect.argtypes саме з ними,
# і свій RECT ctypes відкидав (ArgumentError 20 разів на секунду, рамка не рахувалась)
_RECT = wintypes.RECT
_PT = wintypes.POINT


def _frame(hw):
    """Скільки займає рамка/заголовок Edge: (зліва, зверху, справа, знизу)."""
    h = ctypes.c_void_p(hw)
    wr, cr, pt = _RECT(), _RECT(), _PT(0, 0)
    user32.GetWindowRect(h, ctypes.byref(wr))
    user32.GetClientRect(h, ctypes.byref(cr))
    user32.ClientToScreen(h, ctypes.byref(pt))
    dl, dt = pt.x - wr.left, pt.y - wr.top
    dr = (wr.right - wr.left) - cr.right - dl
    db = (wr.bottom - wr.top) - cr.bottom - dt
    # Edge малює свій заголовок («— □ ✕») ВСЕРЕДИНІ клієнтської області, тож GetClientRect
    # казав «рамки 0». Через це смуга заголовка потрапляла у видиму картку, і натискання на її ✕
    # закривало сам Edge -> наступний Ctrl+V показував запасне вікно. Висоту заголовка міряємо
    # тим, що Edge відповідає на WM_NCHITTEST, і ховаємо його за межами видимої області.
    dt = max(dt, _caption(hw, wr))
    return max(0, dl), max(0, dt), max(0, dr), max(0, db)


def _caption(hw, wr):
    """Висота смуги заголовка Edge над сторінкою (px). Кешується на вікно."""
    c = _st.get("cap")
    if c and c[0] == hw:
        return c[1]
    u = user32
    u.SendMessageTimeoutW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t,
                                      ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_size_t)]
    u.SendMessageTimeoutW.restype = ctypes.c_ssize_t
    x = (wr.left + wr.right) // 2
    res = ctypes.c_size_t()
    for y in range(0, 120):
        lp = (((wr.top + y) & 0xFFFF) << 16) | (x & 0xFFFF)
        if not u.SendMessageTimeoutW(ctypes.c_void_p(hw), 0x0084, 0, lp, 0x0002, 200, ctypes.byref(res)):
            return 0                                 # Edge не відповідає — спробуємо наступного разу
        if res.value == 1:                           # HTCLIENT: тут починається сторінка
            _st["cap"] = (hw, y)
            if y:
                dc_core.dlog(f"webov: Edge caption {y}px hidden")
            return y
    return 0


def prelaunch(watcher):
    """Запускає приховане вікно оверлея (раз). False — Edge немає."""
    import webui
    if watcher.cfg.get("web_ui", True) is False:
        return False
    exe = webui.edge_path()
    if not exe:
        return False
    _st["watcher"] = watcher
    if _st.get("migrating"):
        return True          # саме перезапускаємо Edge з правильним прапорцем
    h = _find()
    if h and _old_mode(h) and _st.get("mig_n", 0) < 3:
        _migrate(watcher)
        return True
    if _st["proc"] and _st["proc"].poll() is None and (
            h or time.monotonic() - float(_st.get("launched") or 0.0) < 15.0):
        return True          # уже є або щойно запущене ще вантажиться — друге не відкриваємо
    return _launch(watcher, exe)


def _migrate(watcher):
    """У фоні: закрити Edge, запущений без прапорця, і запустити заново (не блокує Tk)."""
    if _st.get("migrating") or _st.get("mig_n", 0) >= 3:
        return               # 3 спроби не вийшли — працюємо як є (з рамкою), без вічного перезапуску
    _st["migrating"] = True
    _st["mig_n"] = _st.get("mig_n", 0) + 1

    def run():
        try:
            _close_old_mode()
            import webui
            exe = webui.edge_path()
            ok = bool(exe) and _launch(watcher, exe)
        except Exception as e:
            dc_core.dlog("webov migrate fail " + repr(e))
            ok = False
        finally:
            _st["migrating"] = False
        if ok and window(wait=20):
            ensure_keep(watcher)
    threading.Thread(target=run, daemon=True).start()


def _launch(watcher, exe):
    import webui
    bridge, port = webui.start(watcher)
    url = f"http://127.0.0.1:{port}/?t={bridge.token}#overlay"
    os.makedirs(webui.PROFILE + "_ov", exist_ok=True)
    args = [exe, f"--app={url}", f"--user-data-dir={webui.PROFILE}_ov", "--window-size=460,452",
            "--window-position=-32000,-32000", "--no-first-run", "--no-default-browser-check",
            "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows",
            "--disable-features=Translate,msEdgeSidebarV2,msUndersideButton,msHubApps",
            "--disable-sync", "--force-dark-mode"] + NO_DCOMP
    si = subprocess.STARTUPINFO()
    si.dwFlags |= 1                # STARTF_USESHOWWINDOW
    si.wShowWindow = 0             # SW_HIDE: вікно створюється, але не показується (без кнопки на панелі)
    try:
        _st["proc"] = subprocess.Popen(args, creationflags=0x08000000, startupinfo=si)
        _st["launched"] = time.monotonic()
    except OSError as e:
        dc_core.dlog("webov launch fail " + repr(e))
        return False
    return True


KEEP_TITLE = "DAC Keep"

# ГОЛОВНЕ для вигляду: за замовчуванням Edge малює вікно через DirectComposition
# (WS_EX_NOREDIRECTIONBITMAP), а такому вікну Windows НЕ застосовує обрізку SetWindowRgn —
# тому навколо картки було видно рамку Edge і смугу заголовка з ✕. З цим прапорцем вікно
# звичайне, і обрізка працює до пікселя (перевірено на екрані).
NO_DCOMP = ["--disable-direct-composition"]
WS_EX_NOREDIRECTIONBITMAP = 0x00200000


def _old_mode(hwnd):
    """Вікно запущене ще без прапорця (обрізка на ньому не працює)."""
    user32.GetWindowLongW.restype = ctypes.c_long
    return bool(user32.GetWindowLongW(ctypes.c_void_p(hwnd), GWL_EXSTYLE) & WS_EX_NOREDIRECTIONBITMAP)


def _close_old_mode():
    """Закриває вікна оверлея й запасне, запущені старим способом, і чекає, поки Edge цього
    профілю вийде — тоді наступний запуск уже з правильним прапорцем."""
    hs = [h for h in (_find_title(TITLE), _find_title(KEEP_TITLE)) if h]
    if not hs:
        return
    dc_core.dlog("webov: Edge window without region support -> relaunching it")
    for h in hs:
        user32.PostMessageW(ctypes.c_void_p(h), 0x0010, 0, 0)
    t0 = time.monotonic()
    while time.monotonic() - t0 < 4 and (_find_title(TITLE) or _find_title(KEEP_TITLE)):
        time.sleep(0.05)
    p = _st.get("proc")
    if p is not None and p.poll() is None:
        try:
            p.wait(timeout=3)
        except Exception:
            pass
    else:
        time.sleep(1.5)     # процес Edge з попереднього запуску програми — даємо йому вийти
    _st.update(proc=None, hwnd=None, launched=0.0, cap=None, rgn=None)


def _find_title(title):
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(hwnd, _):
        n = user32.GetWindowTextLengthW(hwnd)
        if n == len(title):
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if buf.value == title:
                found.append(hwnd)
        return True
    user32.EnumWindows(cb, 0)
    return found[0] if found else None


def ensure_keep(watcher):
    """Друге, порожнє й сховане вікно Edge у тому ж профілі. Поки воно є, Edge не вимикається,
    навіть якщо вікно стиснення закрили (Alt+F4 / ✕ самого Edge) — і нове відкривається за
    частку секунди в дизайні Moon, а не через 6 с запасним Tk-вікном."""
    import webui
    try:
        if watcher.cfg.get("web_ui", True) is False or _find_title(KEEP_TITLE):
            return
        exe = webui.edge_path()
        if not exe:
            return
        url = "data:text/html,<title>" + KEEP_TITLE.replace(" ", "%20") + "</title>"
        args = [exe, f"--app={url}", f"--user-data-dir={webui.PROFILE}_ov", "--window-size=120,80",
                "--window-position=-32000,-32000", "--no-first-run", "--no-default-browser-check",
                "--disable-features=Translate,msEdgeSidebarV2,msUndersideButton,msHubApps", "--disable-sync"] + NO_DCOMP
        si = subprocess.STARTUPINFO()
        si.dwFlags |= 1
        si.wShowWindow = 0
        subprocess.Popen(args, creationflags=0x08000000, startupinfo=si)
        t0 = time.monotonic()
        seen = None
        while time.monotonic() - t0 < 15:
            h = _find_title(KEEP_TITLE)
            if h:
                if seen is None:
                    seen = time.monotonic()
                    _style(h)
                if user32.IsWindowVisible(ctypes.c_void_p(h)):
                    user32.ShowWindow(ctypes.c_void_p(h), 0)   # SW_HIDE (Edge інколи показує його вже після нас)
                if time.monotonic() - seen > 4:
                    return
            time.sleep(0.05)
    except Exception as e:
        dc_core.dlog("webov keep fail " + repr(e))


def window(wait=6.0):
    """hwnd вікна оверлея (чекає, поки Edge його створить)."""
    t0 = time.monotonic()
    while time.monotonic() - t0 < wait:
        h = _find()
        if h and (_st.get("migrating") or (_old_mode(h) and _st.get("mig_n", 0) < 3)):
            # вікно старого зразка (рамку не сховати) — перезапускаємо у фоні, а поки його не беремо
            if not _st.get("migrating") and _st.get("watcher") is not None:
                _migrate(_st["watcher"])
            h = None
        if h:
            if _st["hwnd"] != h:
                _st["hwnd"] = h
                _style(h)
                user32.ShowWindow(ctypes.c_void_p(h), 0)      # ховаємо до першого Ctrl+V
            return h
        time.sleep(0.05)
    return None


def place(x, y, w, h, show=True, activate=False):
    """Вміст (без заголовка Edge) рівно w×h у точці x,y; усе зайве обрізане регіоном
    з заокругленими кутами — тож видно лише нашу картку, всі кнопки влазять."""
    hw = _st.get("hwnd") or _find()
    if not hw:
        return
    hv = ctypes.c_void_p(hw)
    if show:
        _style(hw)
        if user32.IsIconic(hv):
            user32.ShowWindow(hv, 4)      # SW_SHOWNOACTIVATE — із згорнутого
    dl, dt, dr, db = _frame(hw)
    fl = (SWP_SHOWWINDOW if show else SWP_HIDEWINDOW) | (0 if activate else SWP_NOACTIVATE)
    W, H = int(w) + dl + dr, int(h) + dt + db
    user32.SetWindowPos(hv, ctypes.c_void_p(HWND_TOPMOST), int(x) - dl, int(y) - dt, W, H, fl)
    _apply_rgn(hw, w, h)


def _apply_rgn(hw, w, h):
    """Обрізка вікна до картки з заокругленими кутами (рамка й заголовок Edge — поза нею)."""
    dl2, dt2, _r, _b = _frame(hw)          # після зміни розміру — точні відступи ще раз
    gdi = ctypes.windll.gdi32
    gdi.CreateRoundRectRgn.restype = ctypes.c_void_p
    rgn = gdi.CreateRoundRectRgn(dl2, dt2, dl2 + int(w) + 1, dt2 + int(h) + 1, 52, 52)
    user32.SetWindowRgn(ctypes.c_void_p(hw), ctypes.c_void_p(rgn), True)
    _st["rgn"] = (hw, int(w), int(h))


def keep_region():
    """Edge після показу/зміни розміру інколи САМ скидає обрізку вікна — тоді видно його рамку
    й заголовок з ✕ (саме вона на скріні користувача). Повертаємо обрізку, щойно вона зникла."""
    r = _st.get("rgn")
    if not r:
        return
    hw, w, h = r
    gdi = ctypes.windll.gdi32
    gdi.CreateRectRgn.restype = ctypes.c_void_p
    tmp = gdi.CreateRectRgn(0, 0, 0, 0)
    try:
        has = user32.GetWindowRgn(ctypes.c_void_p(hw), ctypes.c_void_p(tmp))
    finally:
        gdi.DeleteObject(ctypes.c_void_p(tmp))
    if has == 0 and user32.IsWindow(ctypes.c_void_p(hw)):          # ERROR = обрізки немає
        n = _st["rgn_fix"] = _st.get("rgn_fix", 0) + 1
        if n <= 5:
            dc_core.dlog("webov: Edge dropped the window region -> re-applied")
        _apply_rgn(hw, w, h)


def hide():
    hw = _st.get("hwnd") or _find()
    if hw:
        user32.ShowWindow(ctypes.c_void_p(hw), 0)     # SW_HIDE
    try:
        import webui
        s = webui._srv.get("obj")
        if s and getattr(s[0], "overlay", None) is None:
            s[0].set_vis("ov", False)
    except Exception:
        pass


def is_own(hwnd):
    return bool(hwnd) and hwnd == _st.get("hwnd")


# ------------------------------------------------------------------ сцена --- #
SKIP = {"chip", "badge", "donering", "ring", "acbar", "card"}


def _font_info(c, item):
    f = c.itemcget(item, "font")
    try:
        act = c.tk.call("font", "actual", f)
        d = dict(zip(act[0::2], act[1::2]))
        fam, size = str(d.get("-family", "")), abs(int(d.get("-size", 10)))
        return fam, size, str(d.get("-weight", "normal")) == "bold", str(d.get("-slant", "roman")) == "italic"
    except Exception:
        return "", 10, False, False


def scene(ov):
    """Знімок поточного екрана оверлея для веб-сторінки."""
    c = ov.canvas
    out = {"H": ov.H, "W": ov.W, "screen": ov._screen, "texts": [], "buttons": [], "chips": [],
           "badge": getattr(ov, "_w_badge", None), "done": getattr(ov, "_w_done", None),
           "ring": None, "entry": None, "ac": getattr(ov, "_w_ac", None)}
    btn_tags = set(ov._btns.keys())
    for item in c.find_withtag("dyn"):
        tags = set(c.gettags(item))
        if c.type(item) != "text" or tags & SKIP or tags & btn_tags:
            continue
        txt = c.itemcget(item, "text")
        if not txt:
            continue
        x, y = c.coords(item)[:2]
        fam, size, bold, italic = _font_info(c, item)
        out["texts"].append({"x": round(x, 1), "y": round(y, 1), "t": txt, "fill": c.itemcget(item, "fill"),
                             "size": size, "bold": bold, "serif": italic or "Serif" in fam or "Cormorant" in fam,
                             "anchor": c.itemcget(item, "anchor"), "w": float(c.itemcget(item, "width") or 0)})
    for tag, b in ov._btns.items():
        out["buttons"].append({"id": tag, "t": b["text"], "cx": b["cx"], "cy": b["cy"], "w": b["w"],
                               "kind": b["kind"]})
    out["chips"] = list(getattr(ov, "_w_chips", []))
    if ov._screen == "progress" and getattr(ov, "_ring", None):
        r = ov._ring
        out["ring"] = {"cx": r["cx"], "cy": r["cy"], "R": r["R"], "pct": round(ov._pct_disp, 1),
                       "eta": getattr(ov, "_eta_txt", "")}
    e = getattr(ov, "mb_entry", None)
    if ov._screen == "input" and e is not None:
        try:
            out["entry"] = {"v": e.get(), "y": 214}
        except Exception:
            pass
    return out


class Mirror:
    """Тримає зв'язок одного оверлея з веб-вікном."""

    def __init__(self, ov, bridge):
        self.ov, self.b = ov, bridge
        self.last = None
        self.shown = False
        self.seq = getattr(bridge, "ov_seq_base", 0) + 1000
        bridge.ov_seq_base = self.seq
        self.first_seq, self.first_t = None, 0.0
        self.bridge_cb()
        self.tick()

    def bridge_cb(self):
        self.b.overlay = self
        try:
            self.b.set_vis("ov", True)
        except Exception:
            pass

    def tick(self):
        ov = self.ov
        if ov._closed:
            return self.close()
        hw = _st.get("hwnd")
        if hw and not user32.IsWindow(ctypes.c_void_p(hw)):
            # веб-вікно закрили напряму (Alt+F4 / хрестик Windows). Раніше Tk-вікно під ним лишалось
            # «відкритим» і невидимим — наступні Ctrl+V ігнорувались або чекали новий Edge.
            _st["hwnd"] = None
            if self.shown:
                dc_core.dlog("webov: web window closed by user -> close overlay")
                if getattr(self.b, "overlay", None) is self:
                    self.b.overlay = None
                try:
                    ov._close()
                except Exception:
                    pass
            else:
                self._fail()
            return
        try:
            sc = scene(ov)
            js = json.dumps(sc, ensure_ascii=False, sort_keys=True)
            now = time.monotonic()
            if js != self.last:
                self.last = js
                self.seq += 1
                sc["seq"] = self.seq
                self.b.emit("ov", scene=sc)
                self.last_emit = now
                if not self.shown and self.first_seq is None:
                    self.first_seq, self.first_t = self.seq, now
            elif getattr(self.b, "ov_ack", 0) < self.seq and now - getattr(self, "last_emit", 0.0) > 0.4:
                # сторінка ще не підтвердила цей екран (щойно запущене вікно пропускає події,
                # що прийшли до її старту) — шлемо його ще раз, поки не намалює
                sc["seq"] = self.seq
                self.b.emit("ov", scene=sc)
                self.last_emit = now
            # показуємо ЛИШЕ коли сторінка вже намалювала цей екран (вона відповідає «готово»).
            # Раніше через 1.5 с без відповіді вікно показувалось усе одно; якщо сторінка в Edge
            # заснула/зависла, у ньому лишалась стара порожня картинка — вікно «не з'являлось».
            # Тепер: 2.5 с без відповіді -> звичайне вікно, а зависле веб-вікно перезапускаємо.
            ready = self.first_seq is not None and getattr(self.b, "ov_ack", 0) >= self.first_seq
            if not ready and not self.shown and self.first_seq is not None and now - self.first_t > 2.5:
                return self._fail()
            vis = getattr(ov, "_visible", True)       # Discord згорнули / перейшли в інше вікно
            if vis and ready and (not self.shown or sc["H"] != getattr(self, "_h", None)):
                self._h = sc["H"]
                self.show()
            elif not vis and self.shown:
                hide()
                self.shown = False
            if self.shown:
                keep_region()
        except Exception as e:
            dc_core.dlog("webov tick fail " + repr(e))
        ov.after(33, self.tick)

    def _fail(self):
        """Сторінка не відповідає: віддаємо екран звичайному Tk-вікну і перезапускаємо веб-вікно."""
        dc_core.dlog("webov: page did not answer in 2.5 s -> Tk overlay, relaunch web window")
        if getattr(self.b, "overlay", None) is self:
            self.b.overlay = None
        hide()
        self.shown = False
        h = _st.get("hwnd")
        if h:
            user32.PostMessageW(ctypes.c_void_p(h), 0x0010, 0, 0)       # WM_CLOSE
        _st["hwnd"] = None
        p = _st.get("proc")
        if p is not None and p.poll() is None:
            try:
                p.kill()
            except OSError:
                pass
        _st["proc"], _st["launched"] = None, 0.0     # сторож (кожні 10 с) запустить свіже
        try:
            self.ov._web_failed()
        except Exception as e:
            dc_core.dlog("webov fallback fail " + repr(e))

    def show(self):
        ov = self.ov
        if getattr(ov, "_visible", True) is False:
            return
        try:
            self.b.set_vis("ov", True)
        except Exception:
            pass
        place(ov._x, ov._y, ov.W, ov.H, show=True)
        self.shown = True

    def set_visible(self, on):
        if on:
            self.show()
        else:
            hide()
            self.shown = False

    def close(self):
        if getattr(self.b, "overlay", None) is self:
            self.b.overlay = None
            self.b.emit("ov", scene=None)
        hide()

    # ---- дії з веб-сторінки (викликаються в потоці Tk) ----
    def click(self, bid):
        b = self.ov._btns.get(bid)
        if b and b.get("cmd"):
            b["cmd"]()

    def chip(self, tag):
        if tag == "custmb":
            self.ov._custom_input()

    def esc(self):
        self.ov._esc()

    def entry(self, value, submit):
        e = getattr(self.ov, "mb_entry", None)
        if e is None:
            return
        try:
            e.delete(0, "end")
            e.insert(0, str(value)[:12])
        except Exception:
            return
        if submit and getattr(self.ov, "_entry_ok", None):
            self.ov._entry_ok()

    def drag(self, dx, dy):
        ov = self.ov
        ov._x += int(dx)
        ov._y += int(dy)
        place(ov._x, ov._y, ov.W, ov.H, show=True)
