"""Code-drawn placeholders for the CS-2 art pack (docs/CLASSIC_SITES_PLAN.md 9.3; brief
`cs2_art_pack/README.md` of the old scratch folder): one deterministic drawing per piece at the brief's exact size,
15-bit colours, binary alpha, a 1-px dark outline, light from the top left. `gen/cs2_art_cut.py` uses one for every
piece whose render has not arrived, so importing a render later is a drop-in (same name, cells and state pair).
"""
from __future__ import annotations

import numpy as np

T = 48
OUT = (24, 16, 24)


def c15(r: int, g: int, b: int) -> tuple[int, int, int]:
    """A 5-bit triple (the brief's palette) as 8-bit 15-bit colour."""
    return tuple(((v << 3) | (v >> 2)) for v in (r, g, b))          # type: ignore[return-value]


MOON = [c15(17, 18, 19), c15(22, 23, 24), c15(26, 27, 27), c15(30, 30, 29)]
VERD = [c15(4, 12, 11), c15(7, 17, 15), c15(11, 22, 19), c15(17, 27, 23)]
SILV = [c15(13, 14, 17), c15(17, 18, 21), c15(24, 25, 28)]
LEAF = [c15(3, 8, 4), c15(5, 13, 6), c15(9, 19, 8), c15(14, 24, 11)]
GLOW = [c15(16, 26, 28), c15(22, 30, 31), c15(28, 31, 31)]
LAMP = [c15(12, 22, 10), c15(20, 28, 14), c15(28, 30, 22)]
WOOD = [c15(8, 5, 3), c15(12, 8, 4), c15(17, 12, 7), c15(22, 17, 10)]
ROCK = [c15(6, 5, 9), c15(9, 8, 13), c15(13, 12, 17), c15(18, 17, 21)]
WEB = [c15(20, 21, 22), c15(26, 27, 27), c15(30, 30, 30)]
DARK = [c15(1, 1, 3), c15(3, 3, 6), c15(5, 5, 9)]
ASH = [c15(6, 6, 6), c15(11, 11, 11), c15(17, 16, 15)]
FIRE = [c15(31, 12, 2), c15(31, 22, 6)]
BLUE = [c15(8, 14, 24), c15(14, 22, 30)]
FLESH = [c15(25, 21, 18)]
BONE = [c15(22, 21, 17), c15(28, 27, 23)]


class Canvas:
    def __init__(self, w: int, h: int):
        self.a = np.zeros((h * T, w * T, 4), np.uint8)
        self.W, self.H = w * T, h * T

    def rect(self, x0, y0, x1, y1, col) -> None:
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        self.a[max(0, y0):max(0, min(self.H, y1)), max(0, x0):max(0, min(self.W, x1))] = (*col, 255)

    def ellipse(self, cx, cy, rx, ry, col, ramp=None) -> None:
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        d = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2
        m = d <= 1.0
        self.a[m] = (*col, 255)
        if ramp:                                           # a top-left light: brighter toward the upper left
            lit = m & (((xx + 0.5 - cx + rx * 0.35) / rx) ** 2 + ((yy + 0.5 - cy + ry * 0.35) / ry) ** 2 <= 0.35)
            self.a[lit] = (*ramp, 255)

    def line(self, x0, y0, x1, y1, col, w: int = 1) -> None:
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for t in np.linspace(0, 1, n):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            self.rect(x - w // 2, y - w // 2, x - w // 2 + w, y - w // 2 + w, col)

    def clear(self, x0, y0, x1, y1) -> None:
        self.a[max(0, y0):y1, max(0, x0):x1] = 0

    def outline(self) -> np.ndarray:
        """The figure with a 1-px dark outline on its transparent neighbours (4-connected)."""
        a = self.a.copy()
        op = a[..., 3] > 0
        ring = np.zeros_like(op)
        ring[1:] |= op[:-1]
        ring[:-1] |= op[1:]
        ring[:, 1:] |= op[:, :-1]
        ring[:, :-1] |= op[:, 1:]
        ring &= ~op
        a[ring] = (*OUT, 255)
        a[a[..., 3] == 0] = 0
        return a


def _stone(c: Canvas, x0, y0, w, h, ramp=MOON) -> None:
    c.rect(x0, y0 + 6, x0 + w, y0 + h, ramp[1])
    c.ellipse(x0 + w / 2, y0 + 8, w / 2, 8, ramp[1])
    c.rect(x0 + 3, y0 + 8, x0 + 7, y0 + h - 4, ramp[3])
    c.rect(x0 + w - 6, y0 + 10, x0 + w - 2, y0 + h, ramp[0])


def _moon(c: Canvas, cx, cy, phase: int, lit: bool) -> None:
    col = GLOW[2] if lit else MOON[0]
    if lit:
        c.ellipse(cx, cy, 8, 8, GLOW[0])
    c.ellipse(cx, cy, 6, 6, col)
    if phase == 0:
        c.ellipse(cx, cy, 4, 4, GLOW[0] if lit else MOON[2])
    elif phase < 4:
        off = {1: -2, 2: 0, 3: 3}[phase]
        c.rect(cx + off, cy - 6, cx + 7, cy + 7, GLOW[0] if lit else MOON[2])


def _web(c: Canvas, x0, y0, w, h, burned: bool) -> None:
    if burned:
        for x in range(x0, x0 + w, 7):
            c.line(x, y0, x + 2, y0 + 5, ASH[0])
            c.line(x + 3, y0 + h - 1, x + 1, y0 + h - 6, ASH[0])
        for i in range(5):
            c.rect(x0 + 6 + i * (w - 12) // 4, y0 + h - 8, x0 + 10 + i * (w - 12) // 4, y0 + h - 5, ASH[1])
        c.rect(x0 + w // 2, y0 + h - 7, x0 + w // 2 + 2, y0 + h - 5, FIRE[0])
        return
    cx, cy = x0 + w / 2, y0 + h / 2
    for k in range(8):
        ang = k * np.pi / 4
        c.line(cx, cy, cx + np.cos(ang) * w, cy + np.sin(ang) * h, WEB[1], 2)
    for r in (0.18, 0.32, 0.46):
        pts = [(cx + np.cos(k * np.pi / 4) * w * r, cy + np.sin(k * np.pi / 4) * h * r) for k in range(9)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            c.line(ax, ay, bx, by, WEB[2])
    c.a[:, :x0] = 0
    c.a[:, x0 + w:] = 0
    c.a[:y0] = 0
    c.a[y0 + h:] = 0


def _tree(c: Canvas, x0, y0, w, h, trunk, crown) -> None:
    c.rect(x0 + w / 2 - 4, y0 + h * 0.45, x0 + w / 2 + 4, y0 + h, trunk[1])
    c.ellipse(x0 + w / 2, y0 + h * 0.3, w * 0.45, h * 0.3, crown[1], crown[2])
