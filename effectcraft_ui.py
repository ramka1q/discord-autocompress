#!/usr/bin/env python3
"""
effectcraft_ui.py — вікно «З'явився кращий редактор — EffectCraft»: пропозиція, вибір папки,
завантаження й встановлення (effectcraft.install у фоні), готово / помилка.
Лише stdlib (tkinter), стиль — як у «Що нового» (картка з заокругленими кутами).
"""
import os
import threading
import time

import tkinter as tk
from tkinter import filedialog

import dc_core
import effectcraft
import i18n
import icons
import themes
import ui

KEY = "#010203"
F = themes.FONT
_open = {"win": None}


def show(master, cfg, lang, theme, on_cfg, remind=True):
    """Відкрити вікно (одне на програму). on_cfg(changes) — внести ці зміни в конфіг
    (None = прибрати ключ) і зберегти.
    remind=True — «Не зараз» відкладає наступну пропозицію на 3 дні."""
    w = _open.get("win")
    if w is not None:
        try:
            w.lift()
            return w
        except tk.TclError:
            pass
    _open["win"] = SetupDialog(master, cfg, lang, theme, on_cfg, remind)
    return _open["win"]


def merged(cfg, changes):
    """Копія cfg зі змінами; значення None — ключ прибрати."""
    c = dict(cfg)
    for k, v in changes.items():
        if v is None:
            c.pop(k, None)
        else:
            c[k] = v
    return c


class SetupDialog(tk.Toplevel):
    W, H = 500, 318

    def __init__(self, master, cfg, lang, theme, on_cfg, remind=True):
        super().__init__(master)
        self.cfg, self.lang, self.P = dict(cfg), lang, themes.palette(theme)
        self.on_cfg, self.remind = on_cfg, remind
        self._busy = False
        self._closed = False
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        try:
            self.attributes("-transparentcolor", KEY)
        except tk.TclError:
            pass
        self.configure(bg=KEY)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{self.W}x{self.H}+{(sw - self.W) // 2}+{(sh - self.H) // 2 - 20}")
        self.c = tk.Canvas(self, width=self.W, height=self.H, bg=KEY, highlightthickness=0)
        self.c.pack()
        self.c.bind("<ButtonPress-1>", self._drag_start)
        self.c.bind("<B1-Motion>", self._drag_move)
        self.bind("<Escape>", lambda e: self._later())
        self._card()
        self._offer()
        ui.fade_in(self, 160)

    def T(self, key, **kw):
        return i18n.tr(self.lang, key, **kw)

    # ------------------------------------------------------------ каркас -- #
    def _card(self):
        c, P, W, H = self.c, self.P, self.W, self.H
        for i, t in ((6, 0.55), (3, 0.35)):
            ui.round_rect(c, i, 2 + i, W - i, H - 8 + i, 26, fill=ui.darken(P["bg"], t), outline="")
        ui.round_rect(c, 2, 2, W - 4, H - 8, 26, fill=P["bg"], outline=ui.mix(P["bg"], P["text"], 0.12))
        ui.grad_round_rect(c, 30, 3, W - 32, 6, 2, P["accent"], ui.accent2(P))
        cx, cy = 50, 48
        c.create_oval(cx - 20, cy - 20, cx + 20, cy + 20, fill=ui.mix(P["bg"], P["accent"], 0.22), outline="")
        icons.draw(c, "film", cx, cy, 22, P["text"])
        c.create_text(84, 48, text=self.T("ecs_title"), anchor="w", fill=P["text"], font=(F, 14, "bold"))
        xx, xy = W - 34, 30
        c.create_oval(xx - 14, xy - 14, xx + 14, xy + 14, fill=P["bg"], outline="", tags=("x", "xbg"))
        icons.draw(c, "x", xx, xy, 14, P["muted"], tags=("x", "xfg"))
        c.tag_bind("x", "<Enter>", lambda e: c.itemconfig("xbg", fill=ui.mix(P["bg"], P["text"], 0.12)))
        c.tag_bind("x", "<Leave>", lambda e: c.itemconfig("xbg", fill=P["bg"]))
        c.tag_bind("x", "<ButtonRelease-1>", lambda e: self._later())

    def _clear(self):
        self.c.delete("dyn")
        for w in getattr(self, "_widgets", []):
            try:
                w.destroy()
            except tk.TclError:
                pass
        self._widgets = []

    def _text(self, txt, y, size=10, muted=False, bold=False):
        self.c.create_text(34, y, text=txt, anchor="nw", width=self.W - 70, tags="dyn",
                           fill=self.P["muted"] if muted else self.P["text"], font=(F, size, "bold" if bold else "normal"))

    def _buttons(self, primary, secondary=None):
        """Кнопки знизу праворуч: (текст, дія)."""
        x = self.W - 34
        for (txt, cmd), kind in ((primary, "primary"), (secondary, "ghost")):
            if not txt:
                continue
            b = ui.Button(self.c, txt, cmd, self.P, kind=kind, height=38, size=10)
            self._widgets.append(b)
            self.c.update_idletasks()
            bw = b._width()
            self.c.create_window(x - bw, self.H - 64, window=b, anchor="nw", tags="dyn")
            x -= bw + 10

    def _bar(self, frac, label):
        c, P = self.c, self.P
        c.delete("bar")
        y = 196
        c.create_text(34, y - 26, text=label, anchor="w", fill=P["text"], font=(F, 10), tags=("dyn", "bar"))
        ui.round_rect(c, 34, y, self.W - 36, y + 8, 4, fill=ui.mix(P["bg"], P["text"], 0.12), outline="",
                      tags=("dyn", "bar"))
        if frac > 0.005:
            x2 = 34 + max(8, (self.W - 70) * min(1.0, frac))
            ui.grad_round_rect(c, 34, y, x2, y + 8, 4, P["accent"], ui.accent2(P), tags=("dyn", "bar"))

    # ------------------------------------------------------------ екрани -- #
    def _offer(self):
        self._clear()
        self._text(self.T("ecs_body"), 86)
        self._text(self.T("ecs_body2"), 176, size=9, muted=True)
        self._buttons((self.T("ecs_install"), self._pick), (self.T("ecs_later"), self._later))

    def _pick(self):
        self.attributes("-topmost", False)
        d = filedialog.askdirectory(parent=self, title=self.T("ecs_pick_dir"), mustexist=False,
                                    initialdir=self.cfg.get("ec_setup_dir") or effectcraft.default_folder())
        if self._closed:
            return
        self.attributes("-topmost", True)
        self.lift()
        if not d:
            return
        d = os.path.normpath(d)
        self.cfg["ec_setup_dir"] = d
        self._start(d)

    def _start(self, folder):
        self._clear()
        self._busy = True
        self._text(self.T("ecs_where", p=folder), 86, size=9, muted=True)
        self._bar(0.0, self.T("ecs_check"))
        st = {"stage": "check", "frac": 0.0, "done": None}

        def progress(stage, frac):
            st["stage"], st["frac"] = stage, frac

        def work():
            try:
                st["done"] = ("ok", effectcraft.install(folder, progress))
            except effectcraft.SetupError as e:
                st["done"] = ("err", self.T(e.code, c=e.arg))
            except Exception as e:
                dc_core.dlog("EFFECTCRAFT setup EXCEPTION " + repr(e))
                st["done"] = ("err", str(e)[:120])
        threading.Thread(target=work, daemon=True).start()
        labels = {"check": "ecs_check", "dl_launcher": "ecs_dl_launcher", "dl_effectcraft": "ecs_dl_ec",
                  "verify": "ecs_verify", "install": "ecs_installing"}

        def poll():
            if self._closed:
                return
            if st["done"]:
                self._busy = False
                kind, val = st["done"]
                return self._done(val) if kind == "ok" else self._fail(val, folder)
            s, f = st["stage"], st["frac"]
            total = {"check": 0.0, "dl_launcher": 0.2 * f, "dl_effectcraft": 0.2 + 0.7 * f,
                     "verify": 0.9, "install": 0.95}.get(s, 0.0)
            self._bar(total, self.T(labels.get(s, "ecs_check"), pct=int(f * 100)))
            self.after(120, poll)
        poll()

    def _done(self, exe):
        ch = {"editor_app": "effectcraft", "effectcraft_path": exe, "ec_offer_at": None,
              "ec_setup_dir": self.cfg.get("ec_setup_dir")}
        self.cfg = merged(self.cfg, ch)
        try:
            self.on_cfg(ch)
        except Exception as e:
            dc_core.dlog("EFFECTCRAFT setup save fail " + repr(e))
        dc_core.dlog("EFFECTCRAFT setup: done -> " + exe)
        effectcraft.install_panel(self.lang, self.cfg)
        self._clear()
        self._text(self.T("ecs_done"), 86, size=12, bold=True)
        self._text(self.T("ecs_done_body", p=os.path.dirname(exe)), 116, muted=True)
        self._buttons((self.T("ecs_open"), self._open_ec), (self.T("close"), self.close))

    def _fail(self, msg, folder):
        dc_core.dlog("EFFECTCRAFT setup failed: " + msg)
        self._clear()
        self._text(self.T("ecs_fail"), 86, size=12, bold=True)
        self._text(msg, 116, muted=True)
        self._buttons((self.T("ecs_retry"), lambda: self._start(folder)), (self.T("close"), self.close))

    def _open_ec(self):
        effectcraft.open_video(self.cfg)
        self.close()

    # ------------------------------------------------------------ закриття -- #
    def _later(self):
        if self._busy:                       # іде встановлення — не перериваємо
            return
        if self.remind:
            try:
                self.on_cfg({"ec_offer_at": time.time() + 3 * 86400})
            except Exception:
                pass
        self.close()

    def close(self):
        if self._busy:
            return
        self._closed = True
        _open["win"] = None
        try:
            self.destroy()
        except tk.TclError:
            pass

    def _drag_start(self, e):
        self._dx, self._dy = e.x, e.y

    def _drag_move(self, e):
        self.geometry(f"+{self.winfo_x() + e.x - self._dx}+{self.winfo_y() + e.y - self._dy}")
