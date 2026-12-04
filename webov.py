#!/usr/bin/env python3
"""
webov.py — вікно стиснення (оверлей над Discord) у веб-дизайні Moon.

Логіку не дублюємо: працює звичайний Tk-оверлей (discord_overlay.Overlay), але його вікно
сховане. Те, що він малює на своєму canvas (тексти, кнопки, чипи, кільце прогресу, поле
вводу), ~30 разів/с перетворюється на «сцену» (JSON) і показується у веб-сторінці з живою
луною (webui/index.html#overlay). Кліки з веб-сторінки викликають ті самі команди кнопок.

Сторінка показується у ВЛАСНОМУ вікні програми з вбудованим WebView2 (wv2.py) — так само,
як роблять інші програми з інтерфейсом на CSS. Раніше це було окреме вікно браузера Edge, у
якого доводилось ховати рамку, заголовок і ✕ (і його можна було випадково закрити). Тепер
рамки просто немає. Вікно готується заздалегідь (сховане), тож після Ctrl+V з'являється одразу.
"""
import ctypes
import json
import time

import dc_core
import wv2

user32 = ctypes.windll.user32
TITLE = "DAC Overlay"
_st = {"host": None, "hwnd": None}


def prelaunch(watcher):
    """Готує сховане вікно стиснення (раз). False — веб-вікно на цьому ПК недоступне."""
    if watcher.cfg.get("web_ui", True) is False or not wv2.available():
        return False
    h = _st.get("host")
    if h is not None:
        if h.alive() or starting():
            return True
        h.close()                        # впало / не завантажилось — замінюємо новим
    import webui
    bridge, port = webui.start(watcher)
    url = f"http://127.0.0.1:{port}/?t={bridge.token}#overlay"
    _st["host"] = wv2.Host(url, TITLE, webui.PROFILE + "_wv2")
    _st["hwnd"] = None
    return True


def starting():
    """Вікно щойно створюється (до 15 с)."""
    h = _st.get("host")
    return h is not None and h.state == "starting" and time.monotonic() - h.started < 15


def alive():
    h = _st.get("host")
    return bool(h and h.alive())


def window(wait=6.0):
    """hwnd готового вікна (чекає до wait с, поки сторінка завантажиться) або None."""
    h = _st.get("host")
    if h is None:
        return None
    if h.state == "starting" and wait > 0:
        h.ready_evt.wait(wait)
    if h.alive():
        _st["hwnd"] = h.hwnd
        return h.hwnd
    return None


def showing():
    """Картку зараз видно на екрані (а не припарковано за його межами)."""
    h = _st.get("host")
    return bool(h and h.alive() and h.on_screen)


def shutdown():
    """Закрити вікно стиснення зовсім (інша тема / вимкнули веб-дизайн)."""
    h = _st.get("host")
    _st["host"] = _st["hwnd"] = None
    if h is not None:
        h.close()


def place(x, y, w, h, show=True, activate=False):
    """Вікно рівно w×h у точці x,y — це і є картка (кути заокруглює сама сторінка)."""
    host = _st.get("host")
    if host is not None and host.state == "ready":
        host.place(x, y, w, h, show, activate)


def hide():
    host = _st.get("host")
    if host is not None:
        host.hide()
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
                               "kind": b["kind"], "ic": b.get("icon")})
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
        host = _st.get("host")
        if host is None or host.state != "ready":
            return self._fail("web window failed")
        if host.user_closed:
            # Alt+F4 по веб-вікну: вікно лише сховалось (лишається готовим), а саме вікно
            # стиснення закриваємо, як хрестиком на картці
            host.user_closed = False
            if self.shown:
                dc_core.dlog("webov: web window closed by user -> close overlay")
                if getattr(self.b, "overlay", None) is self:
                    self.b.overlay = None
                try:
                    ov._close()
                except Exception:
                    pass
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
            # показуємо ЛИШЕ коли сторінка вже намалювала цей екран (вона відповідає «готово»):
            # 2.5 с без відповіді -> звичайне вікно, а зависле веб-вікно готуємо заново.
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
        except Exception as e:
            dc_core.dlog("webov tick fail " + repr(e))
        ov.after(33, self.tick)

    def _fail(self, why="page did not answer in 2.5 s"):
        """Сторінка не відповідає: віддаємо екран звичайному Tk-вікну і готуємо веб-вікно заново."""
        dc_core.dlog(f"webov: {why} -> Tk overlay, new web window")
        if getattr(self.b, "overlay", None) is self:
            self.b.overlay = None
        hide()
        self.shown = False
        shutdown()                       # сторож (кожні 10 с) або наступний Ctrl+V підготує нове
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
