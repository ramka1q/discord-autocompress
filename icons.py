#!/usr/bin/env python3
"""
icons.py — прості лінійні іконки програми (замість емодзі; на прохання користувача).

Одне джерело для всіх вікон: кожна іконка — кілька ламаних у квадраті 24×24.
  • веб-сторінки (Moon) отримують їх як SVG (svg_all() -> стан сторінки);
  • Tk-вікна малюють їх лініями на канвасі (draw()).
Тому кнопка «Обрізати» має ті самі ножиці і в меню, і в редакторі, і у вікні стиснення.
Тільки стандартна бібліотека.
"""
import math
import re

# ---- геометрія в квадраті 24×24 ----


def _arc(cx, cy, r, a0, a1, n=None, rx=None):
    """Точки дуги (градуси; 0 = праворуч, 90 = вниз, бо y росте донизу)."""
    rx = r if rx is None else rx
    n = n or max(6, int(abs(a1 - a0) / 12))
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out += [round(cx + rx * math.cos(a), 2), round(cy + r * math.sin(a), 2)]
    return out


def _circ(cx, cy, r):
    return _arc(cx, cy, r, 0, 360, n=max(12, int(r * 4)))


def _ell(cx, cy, rx, ry):
    return _arc(cx, cy, ry, 0, 360, n=24, rx=rx)


def _rr(x, y, w, h, r):
    """Заокруглений прямокутник (замкнена ламана)."""
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        pts += _arc(cx, cy, r, a0, a0 + 90, n=5)
    return pts + pts[:2]


def _closed(pts):
    return list(pts) + list(pts[:2])


def _star(cx, cy, ro, ri):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        r = ro if i % 2 == 0 else ri
        pts += [round(cx + r * math.cos(a), 2), round(cy + r * math.sin(a), 2)]
    return _closed(pts)


def _crescent():
    """Місяць: велике коло мінус зсунуте менше (дві дуги між точками перетину)."""
    (x1, y1), r1, (x2, y2), r2 = (12, 12), 9, (16.5, 7.5), 7.5
    d = math.hypot(x2 - x1, y2 - y1)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(r1 * r1 - a * a)
    mx, my = x1 + a * (x2 - x1) / d, y1 + a * (y2 - y1) / d
    p1 = (mx + h * (y2 - y1) / d, my - h * (x2 - x1) / d)
    p2 = (mx - h * (y2 - y1) / d, my + h * (x2 - x1) / d)
    deg = lambda p, c: math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))

    def sweep(c, r, pa, pb, away):
        """Дуга кола c від pa до pb, що проходить через напрямок away (градуси)."""
        a0, a1 = deg(pa, c), deg(pb, c)
        cw = (a1 - a0) % 360
        mid = a0 + cw / 2
        if abs(((mid - away + 180) % 360) - 180) > 90:
            cw -= 360
        return _arc(c[0], c[1], r, a0, a0 + cw, n=40)
    to2 = math.degrees(math.atan2(y2 - y1, x2 - x1))
    outer = sweep((x1, y1), r1, p1, p2, to2 + 180)
    inner = sweep((x2, y2), r2, p2, p1, to2 + 180)
    return _closed(outer + inner)


def _gear():
    prims = [("c", _circ(12, 12, 3))]
    prims.append(("c", _circ(12, 12, 7.5)))
    for i in range(8):
        a = math.radians(i * 45)
        prims.append(("l", [round(12 + 7.5 * math.cos(a), 2), round(12 + 7.5 * math.sin(a), 2),
                            round(12 + 10 * math.cos(a), 2), round(12 + 10 * math.sin(a), 2)]))
    return prims


def _speaker():
    return [("c", [4, 9, 8, 9, 13, 5, 13, 19, 8, 15, 4, 15, 4, 9])]


# Примітиви: ("l", точки) — відкрита ламана, ("c", точки) — замкнена, ("f", точки) — залита фігура.
ICONS = {
    "play": [("f", [8, 5.5, 18.5, 12, 8, 18.5])],
    "pause": [("l", [9, 6, 9, 18]), ("l", [15, 6, 15, 18])],
    "record": [("f", _circ(12, 12, 5.5))],
    "prev": [("l", [6, 6, 6, 18]), ("f", [18, 6, 9, 12, 18, 18])],
    "next": [("l", [18, 6, 18, 18]), ("f", [6, 6, 15, 12, 6, 18])],
    "cut": [("c", _circ(6, 6, 3)), ("c", _circ(6, 18, 3)), ("l", [20, 4, 8.1, 15.9]),
            ("l", [14.5, 14.5, 20, 20]), ("l", [8.1, 8.1, 12, 12])],
    "trash": [("l", [4, 7, 20, 7]), ("l", [10, 7, 10, 4.5, 14, 4.5, 14, 7]),
              ("c", [6, 7, 7, 20, 17, 20, 18, 7]), ("l", [10, 11, 10, 16]), ("l", [14, 11, 14, 16])],
    "copy": [("c", _rr(9, 9, 11, 11, 2)), ("l", [5, 15, 4, 15, 4, 4, 15, 4, 15, 5])],
    "bolt": [("c", [13, 2, 4, 14, 12, 14, 11, 22, 20, 10, 12, 10, 13, 2])],
    "sound": _speaker() + [("l", _arc(13, 12, 4, -45, 45)), ("l", _arc(13, 12, 7.5, -45, 45))],
    "mute": _speaker() + [("l", [16.5, 9.5, 21.5, 14.5]), ("l", [21.5, 9.5, 16.5, 14.5])],
    "layers": [("c", [12, 3, 21, 8, 12, 13, 3, 8, 12, 3]), ("l", [3, 12, 12, 17, 21, 12]),
               ("l", [3, 16, 12, 21, 21, 16])],
    "snow": [("l", [12, 2.5, 12, 21.5]), ("l", [3.8, 7.2, 20.2, 16.8]), ("l", [3.8, 16.8, 20.2, 7.2]),
             ("l", [9.5, 4, 12, 6.5, 14.5, 4]), ("l", [9.5, 20, 12, 17.5, 14.5, 20])],
    "mic": [("c", _rr(9, 3, 6, 11, 3)), ("l", _arc(12, 11, 7, 0, 180)), ("l", [12, 18, 12, 21]),
            ("l", [8, 21, 16, 21])],
    "plus": [("l", [12, 5, 12, 19]), ("l", [5, 12, 19, 12])],
    "x": [("l", [6, 6, 18, 18]), ("l", [18, 6, 6, 18])],
    "check": [("l", [5, 12.5, 10, 17, 19, 7])],
    "gear": _gear(),
    "help": [("c", _circ(12, 12, 9.5)), ("l", _arc(12, 9.2, 2.6, 180, 400) + [12, 14]), ("l", [12, 17, 12, 17.3])],
    "maximize": [("l", [4, 9, 4, 4, 9, 4]), ("l", [15, 4, 20, 4, 20, 9]), ("l", [20, 15, 20, 20, 15, 20]),
                 ("l", [9, 20, 4, 20, 4, 15])],
    "video": [("c", _rr(3, 5, 18, 14, 3)), ("f", [10, 9, 15, 12, 10, 15])],
    "image": [("c", _rr(3, 4, 18, 16, 3)), ("c", _circ(9, 10, 2)), ("l", [21, 15, 16, 10, 6, 20])],
    "audio": [("l", [9, 18, 9, 5, 20, 3, 20, 16]), ("c", _circ(6, 18, 3)), ("c", _circ(17, 16, 3))],
    "film": [("c", _rr(3, 4, 18, 16, 2)), ("l", [8, 4, 8, 20]), ("l", [16, 4, 16, 20]), ("l", [3, 9, 8, 9]),
             ("l", [3, 15, 8, 15]), ("l", [16, 9, 21, 9]), ("l", [16, 15, 21, 15])],
    "shrink": [("l", [4, 14, 10, 14, 10, 20]), ("l", [20, 10, 14, 10, 14, 4]), ("l", [14, 10, 21, 3]),
               ("l", [3, 21, 10, 14])],
    "warn": [("c", [12, 3, 22, 20, 2, 20, 12, 3]), ("l", [12, 9, 12, 14]), ("l", [12, 17, 12, 17.3])],
    "edit": [("c", [4, 20, 5, 16, 16.5, 4.5, 19.5, 7.5, 8, 19, 4, 20]), ("l", [13, 20, 21, 20])],
    "parts": [("c", _rr(3.5, 3.5, 7, 7, 2)), ("c", _rr(13.5, 3.5, 7, 7, 2)), ("c", _rr(3.5, 13.5, 7, 7, 2)),
              ("c", _rr(13.5, 13.5, 7, 7, 2))],
    "balance": [("l", [12, 3, 12, 9]), ("l", [9, 6, 12, 9, 15, 6]), ("l", [12, 21, 12, 15]),
                ("l", [9, 18, 12, 15, 15, 18]), ("l", [4, 12, 20, 12])],
    "search": [("c", _circ(10.5, 10.5, 6.5)), ("l", [15.3, 15.3, 21, 21])],
    "palette": [("c", _circ(12, 12, 9)), ("f", _circ(8, 10, 1.4)), ("f", _circ(12, 7, 1.4)),
                ("f", _circ(16, 10, 1.4)), ("f", _circ(15, 15, 1.4))],
    "sliders": [("l", [4, 6, 20, 6]), ("l", [4, 12, 20, 12]), ("l", [4, 18, 20, 18]),
                ("f", _circ(9, 6, 2.2)), ("f", _circ(15, 12, 2.2)), ("f", _circ(8, 18, 2.2))],
    "sparkle": [("c", [12, 3, 13.8, 10.2, 21, 12, 13.8, 13.8, 12, 21, 10.2, 13.8, 3, 12, 10.2, 10.2, 12, 3])],
    "text": [("l", [5, 7, 5, 4, 19, 4, 19, 7]), ("l", [12, 4, 12, 20]), ("l", [9, 20, 15, 20])],
    "moon": [("c", _crescent())],
    "wrench": [("l", [4.5, 19.5, 12.5, 11.5]), ("l", _arc(15.5, 8.5, 5, 5, 265))],
    "star": [("c", _star(12, 12.5, 9.5, 4))],
    "chart": [("l", [4, 20, 20, 20]), ("l", [7, 20, 7, 13]), ("l", [12, 20, 12, 8]), ("l", [17, 20, 17, 4])],
    "box": [("c", [3, 7.5, 12, 3, 21, 7.5, 21, 16.5, 12, 21, 3, 16.5, 3, 7.5]), ("l", [3, 7.5, 12, 12, 21, 7.5]),
            ("l", [12, 12, 12, 21])],
    "save": [("c", _rr(4, 4, 16, 16, 2)), ("l", [8, 4, 8, 9, 15, 9, 15, 4]), ("l", [8, 20, 8, 14, 16, 14, 16, 20])],
    "trend": [("l", [3, 6, 9, 12, 13, 8, 21, 16]), ("l", [15, 16, 21, 16, 21, 10])],
    "gpu": [("c", _rr(3, 7, 18, 10, 2)), ("c", _circ(9, 12, 2.5)), ("l", [14, 10, 18, 10]), ("l", [14, 14, 18, 14])],
    "bulb": [("c", _arc(12, 10, 6, 135, 405) + [15, 18, 9, 18]), ("l", [10, 21, 14, 21])],
    "refresh": [("l", _arc(12, 12, 8, 40, 330)), ("l", [19.5, 3.8, 18.9, 8, 14.7, 7.4])],
    "info": [("c", _circ(12, 12, 9.5)), ("l", [12, 11, 12, 17]), ("l", [12, 7.5, 12, 7.8])],
    "download": [("l", [12, 4, 12, 15]), ("l", [7, 10, 12, 15, 17, 10]), ("l", [5, 20, 19, 20])],
    "frame": [("c", _rr(3, 6, 18, 12, 2))],
    "globe": [("c", _circ(12, 12, 9)), ("l", [3, 12, 21, 12]), ("c", _ell(12, 12, 4, 9))],
    "dot": [("f", _circ(12, 12, 2.5))],
    "smile": [("c", _circ(12, 12, 9)), ("l", _arc(12, 12, 5, 30, 150)), ("l", [9, 9.5, 9, 9.8]),
              ("l", [15, 9.5, 15, 9.8])],
}

# Емодзі старих версій (історія змін, налаштування) -> іконка. Невідомі — «sparkle».
_FROM_EMOJI = {
    "wrench": "🛠🐞⚙🔧", "bolt": "⚡", "moon": "🌙", "video": "🎬", "play": "▶⏯", "sparkle": "✨✦✋🎯◆◌⋈",
    "palette": "🎨", "layers": "🎭⧉", "smile": "☺", "snow": "❄", "text": "T🔤🏷", "frame": "▭📐📱",
    "image": "🖼", "refresh": "⟳🔄", "sound": "🔊🔔", "audio": "🎵🥁🗣", "sliders": "🎚🎛", "mic": "🎙",
    "cut": "✂", "shrink": "🗜", "trash": "🗑", "edit": "✏", "warn": "💀⚠", "search": "🔍", "globe": "🌍",
    "parts": "🧩", "balance": "⚖", "help": "❓", "maximize": "⛶", "plus": "➕",
}
EMOJI_ICON = {ch: name for name, chars in _FROM_EMOJI.items() for ch in chars}


def of_emoji(s, default="sparkle"):
    """Ім'я іконки для емодзі (або вже готового імені)."""
    if s in ICONS:
        return s
    return next((EMOJI_ICON[ch] for ch in str(s) if ch in EMOJI_ICON), default)


# ---- прибрати емодзі з тексту (✓ ✕ ✗ і стрілки — звичайні символи, лишаються) ----
_EMOJI = ("[\U0001F000-\U0001FFFF⌀-⏿▶◀☀-✒✔✖✘-➿"
          "⬀-⯿️‍]")
_EMOJI_RE = re.compile("[ \t]*(?:" + _EMOJI + ")+[ \t]*")
_ONE = re.compile(_EMOJI)


def plain(text):
    """(текст без емодзі, ім'я іконки першого знайомого емодзі або None)."""
    text = str(text)
    icon = next((EMOJI_ICON[ch] for ch in text if ch in EMOJI_ICON and _ONE.match(ch)), None)
    return _EMOJI_RE.sub(" ", text).strip(), icon


# ---- веб: SVG ----

def _pts(p):
    return " ".join(f"{p[i]:g},{p[i + 1]:g}" for i in range(0, len(p), 2))


def svg(name):
    """Вміст <svg viewBox="0 0 24 24"> (обведення = currentColor)."""
    out = []
    for kind, p in ICONS.get(name, ()):
        if kind == "f":
            out.append(f'<polygon points="{_pts(p)}" fill="currentColor" stroke="none"/>')
        else:
            out.append(f'<polyline points="{_pts(p)}"/>')
    return "".join(out)


def svg_all():
    return {n: svg(n) for n in ICONS}


# ---- Tk: лінії на канвасі ----

def draw(canvas, name, cx, cy, size, color, tags=(), width=None):
    """Малює іконку з центром (cx, cy) розміром size px. Усі елементи мають тег(и) tags
    і колір у властивості fill — тож перефарбувати можна одним itemconfig(tag, fill=...)."""
    k = size / 24.0
    w = width or max(1.3, 1.75 * k)
    ids = []
    for kind, p in ICONS.get(name, ()):
        xy = [cx + (v - 12) * k if i % 2 == 0 else cy + (v - 12) * k for i, v in enumerate(p)]
        if kind == "f":
            ids.append(canvas.create_polygon(*xy, fill=color, outline="", tags=tags))
        else:
            ids.append(canvas.create_line(*xy, fill=color, width=w, capstyle="round", joinstyle="round",
                                          tags=tags))
    return ids
