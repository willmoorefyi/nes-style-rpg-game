"""The CS-2 pack's story and decorative props (section C of `cs2_art_pack/README.md` of the old scratch folder): their
code-drawn placeholders, on gen/cs2_placeholder.py's primitives (cs2_placeholder_pieces.py lists every piece)."""
import math

from gen.cs2_placeholder import (ASH, BLUE, BONE, DARK, FIRE, FLESH, GLOW, LAMP, LEAF, MOON, ROCK, SILV, VERD, WEB,
                                 WOOD, Canvas, _moon, _stone)


def _bier(c: Canvas) -> None:
    c.rect(6, 10, 42, 92, MOON[1])
    c.rect(6, 10, 42, 14, MOON[3])
    c.ellipse(24, 22, 7, 7, FLESH[0])
    for y in range(32, 86, 8):
        c.ellipse(24, y, 14, 6, SILV[2])


def _king_bier(c: Canvas) -> None:
    c.rect(8, 22, 88, 84, MOON[1])
    c.rect(8, 6, 88, 22, VERD[1])
    c.line(48, 6, 48, 22, VERD[3], 2)
    c.rect(56, 40, 92, 52, SILV[2])
    c.line(20, 82, 36, 94, WOOD[3], 2)
    c.line(36, 82, 24, 94, WOOD[2], 2)


def _sarcophagus(c: Canvas) -> None:
    c.rect(8, 6, 40, 92, MOON[1])
    c.rect(10, 8, 38, 88, MOON[2])
    for x in (16, 22, 28):
        c.rect(x, 14, x + 3, 22, SILV[2])
    for y in range(30, 84, 10):
        c.ellipse(24, y, 10, 4, LEAF[2])


def _niches(c: Canvas) -> None:
    for y in (12, 54):
        c.rect(6, y, 42, y + 30, DARK[2])
        c.ellipse(18, y + 18, 6, 10, BONE[0])
        c.rect(30, y + 18, 36, y + 28, SILV[2])


def _sconce(lit: bool):
    def f(c: Canvas) -> None:
        c.ellipse(24, 30, 9, 13, SILV[1])
        c.ellipse(24, 30, 6, 9, LAMP[2] if lit else VERD[0])
        if lit:
            c.rect(22, 10, 26, 18, LAMP[1])
            c.rect(23, 6, 25, 10, LAMP[2])
    return f


def _goods(c: Canvas) -> None:
    c.rect(4, 36, 44, 44, BLUE[0])
    c.line(10, 36, 18, 12, SILV[2], 2)
    c.line(18, 12, 22, 36, SILV[1])
    for x in (30, 38):
        c.ellipse(x, 28, 4, 9, SILV[1])


def _warden(c: Canvas) -> None:
    c.ellipse(24, 14, 7, 8, MOON[2])
    c.rect(14, 22, 34, 88, MOON[1])
    c.rect(12, 86, 36, 94, MOON[0])
    c.rect(38, 6, 41, 92, SILV[1])


def _sunstone(c: Canvas) -> None:
    _stone(c, 10, 18, 28, 74)
    c.ellipse(24, 38, 5, 5, MOON[0])
    for dx, dy in ((0, -9), (0, 9), (-9, 0), (9, 0), (6, 6), (-6, -6), (6, -6), (-6, 6)):
        c.rect(24 + dx - 1, 38 + dy - 1, 24 + dx + 1, 38 + dy + 1, MOON[0])


def _tablet(c: Canvas) -> None:
    c.rect(6, 10, 90, 84, MOON[1])
    c.rect(2, 80, 94, 94, WOOD[1])
    for k in range(5):
        _moon(c, 16 + k * 16, 42, k, False)


def _birch(c: Canvas) -> None:
    c.rect(20, 36, 28, 96, MOON[3])
    for y in (46, 60, 74, 86):
        c.rect(20, y, 26, y + 2, DARK[0])
    c.ellipse(24, 22, 18, 20, LEAF[2], LEAF[3])


def _pool(c: Canvas) -> None:
    c.ellipse(48, 52, 42, 34, MOON[2])
    c.ellipse(48, 52, 34, 26, GLOW[1], GLOW[2])
    for k in range(10):
        c.rect(10 + k * 8, 84 - (k % 2) * 4, 13 + k * 8, 87 - (k % 2) * 4, MOON[3])


def _fallen(c: Canvas) -> None:
    c.rect(6, 18, 90, 40, MOON[1])
    c.rect(6, 18, 90, 22, MOON[3])
    c.rect(52, 18, 90, 30, LEAF[1])
    _moon(c, 28, 29, 4, False)


def _tent(c: Canvas) -> None:
    for y in range(20, 84):
        half = (y - 20) * 0.62
        c.rect(48 - half, y, 48 + half, y + 1, WOOD[3] if y < 50 else WOOD[2])
    c.rect(42, 54, 54, 84, DARK[1])
    for k in range(5):
        c.line(10 + k * 18, 30, 30 + k * 14, 84, WEB[2])
    c.rect(56, 80, 64, 88, WOOD[0])


def _block(c: Canvas) -> None:
    c.ellipse(24, 34, 18, 10, WOOD[2], WOOD[3])
    c.rect(6, 34, 42, 44, WOOD[1])
    c.line(24, 30, 34, 10, WOOD[0], 2)
    c.rect(32, 6, 40, 12, SILV[1])


def _campfire(c: Canvas) -> None:
    for k in range(8):
        c.ellipse(24 + 15 * math.cos(k * math.pi / 4), 28 + 10 * math.sin(k * math.pi / 4), 4, 3, ROCK[2])
    c.ellipse(24, 28, 9, 6, ASH[1])
    c.line(18, 26, 30, 30, DARK[1], 2)


def _cocoon(c: Canvas) -> None:
    c.rect(23, 0, 25, 12, WEB[1])
    c.ellipse(24, 52, 11, 38, WEB[1], WEB[2])
    for y in range(22, 86, 9):
        c.line(14, y, 34, y + 4, WEB[0])


def _board(c: Canvas) -> None:
    c.rect(21, 40, 27, 94, WOOD[1])
    c.rect(4, 16, 44, 44, WOOD[3])
    c.line(10, 30, 36, 30, DARK[0], 2)
    c.line(10, 30, 16, 24, DARK[0], 2)
    c.line(10, 30, 16, 36, DARK[0], 2)
    c.line(28, 16, 44, 36, WEB[2])


def _oak(c: Canvas) -> None:
    c.ellipse(96, 66, 94, 62, ROCK[1], ROCK[2])
    for k in range(7):
        c.line(10 + k * 28, 20, 40 + k * 20, 100, WEB[2])
    c.rect(52, 90, 140, 192, WOOD[1])
    c.rect(52, 90, 62, 192, WOOD[2])
    c.rect(48, 144, 144, 168, WOOD[1])
    c.rect(64, 110, 128, 192, DARK[0])
    for x in (30, 150):
        c.line(x + 20, 170, x, 190, WOOD[1], 4)


def _webwort(c: Canvas) -> None:
    c.ellipse(24, 40, 18, 5, ASH[1])
    for x in (12, 20, 28, 36):
        c.line(x, 40, x - 3, 16, LEAF[2], 2)
        c.rect(x - 5, 12, x - 1, 16, BONE[1])


def _roots(up: bool):
    def f(c: Canvas) -> None:
        c.rect(6, 6, 42, 42, DARK[0] if not up else DARK[2])
        for k in range(4):
            y = 10 + k * 8
            c.rect(10 + (k if up else 3 - k) * 2, y, 38 - (k if up else 3 - k) * 2, y + 4, WOOD[2])
        if up:
            c.rect(16, 6, 32, 8, GLOW[0])
    return f


def _nest(c: Canvas) -> None:
    c.ellipse(48, 56, 44, 30, WEB[0], WEB[1])
    c.ellipse(48, 56, 30, 18, WEB[1])
    for x, y in ((30, 50), (60, 62), (48, 46)):
        c.rect(x, y, x + 8, y + 3, BONE[1])
    c.rect(66, 46, 74, 52, WOOD[2])


def _shaft(c: Canvas) -> None:
    c.ellipse(24, 26, 19, 15, ROCK[2])
    c.ellipse(24, 26, 15, 11, DARK[0])
    for x, y in ((8, 14), (38, 36)):
        c.rect(x, y, x + 3, y + 2, ROCK[3])


def _shaft_great(c: Canvas) -> None:
    c.ellipse(48, 50, 42, 36, ROCK[2])
    c.ellipse(48, 50, 34, 28, DARK[0])
    for x in range(26, 72, 9):
        c.line(x, 26, x + 4, 52, SILV[0], 2)
    for x, y in ((36, 60), (58, 44)):
        c.rect(x, y, x + 2, y + 2, MOON[1])


def _landing(c: Canvas) -> None:
    c.rect(12, 0, 36, 30, ROCK[3])
    c.ellipse(24, 34, 18, 10, ROCK[2])
    c.rect(14, 30, 22, 33, BONE[1])
    c.rect(28, 36, 34, 39, BONE[0])


def _rope(c: Canvas) -> None:
    c.rect(16, 0, 32, 6, DARK[0])
    c.rect(23, 4, 26, 90, WOOD[3])
    for y in range(12, 88, 12):
        c.rect(21, y, 28, y + 4, WOOD[2])
    c.line(24, 90, 20, 95, WOOD[2])


def _rope_top(c: Canvas) -> None:
    c.rect(4, 28, 44, 46, DARK[0])
    c.ellipse(24, 16, 7, 7, SILV[0])
    c.ellipse(24, 16, 4, 4, ROCK[2])
    c.rect(23, 20, 26, 40, WOOD[3])


def _roost(c: Canvas) -> None:
    c.rect(2, 4, 46, 10, ROCK[2])
    for k, x in enumerate((6, 13, 20, 27, 34, 41)):
        c.ellipse(x, 18 + (k % 2) * 3, 3, 7, DARK[2])
    c.rect(26, 24, 28, 26, FIRE[1])


def _guano(c: Canvas) -> None:
    c.ellipse(24, 34, 18, 9, BONE[0], BONE[1])


def _marker(c: Canvas) -> None:
    c.rect(8, 8, 40, 40, ROCK[3])
    for x in (12, 16, 20, 24):
        c.rect(x, 12, x + 1, 20, DARK[0])
    c.ellipse(28, 30, 5, 5, DARK[0])


def _desk(c: Canvas) -> None:
    c.rect(4, 14, 44, 30, WOOD[2])
    c.rect(6, 30, 10, 46, WOOD[1])
    c.rect(38, 30, 42, 46, WOOD[1])
    c.rect(12, 8, 30, 18, WOOD[0])
    c.line(30, 14, 40, 26, SILV[0])
    c.rect(34, 6, 40, 12, SILV[1])


def _chute(c: Canvas) -> None:
    c.rect(14, 0, 34, 70, WOOD[0])
    c.rect(14, 0, 18, 70, FIRE[0])
    c.rect(10, 66, 38, 74, WOOD[1])
    c.ellipse(24, 88, 16, 7, BONE[1])
