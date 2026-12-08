"""Pass CS-2 site 5 (cs05), the Elfheim Royal Barrow: what its three floors share (the design sheet
~/temp/ff-game/cs2/design/site_05.md 5): the dark (M7: radius 4 with the elven lamp `CS05_LAMP`, 1 without) and the
lamp seams, the barrow's hidden doors. A seam is a cell of the north wall's lower face (M2: an inspect lever with
`requiredFlag: CS05_LAMP`, `once`); it opens a passage patch up through the wall, drawn closed (`cs2_lamp_seam_closed`,
nearly the wall itself); opened, it is a passage carved through the wall (CS-2 fix2, L22: the floor, its faces and
edges, and nothing in the opening).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import SiteFloor, cs2  # noqa: E402,F401

N = 5
LAMP = "CS05_LAMP"
SEAM_BLOCKED = ["Cold stone, smooth under your hand.", "In this dark you can make out nothing more."]
GLYPH = ["A carving at eye height: a leaf, and over it a lamp.", "The leaf's stem points along the wall."]


def dark(rects: list[tuple[int, int, int, int]] | None = None) -> dict:
    """The floor's M7 dark: its rects (None: the whole floor)."""
    base = {"lightFlag": LAMP, "radius": 4, "radiusUnlit": 1}
    return {**base, "rects": [list(r) for r in rects]} if rects else {**base, "all": True}


def seam(f: SiteFloor, pid: str, flag: str, x: int, y_face: int, rows: int, *, king: bool = False,
         lines: tuple[list[str], list[str], list[str]] | None = None) -> None:
    """A lamp seam at column x (king: columns x, x + 1): the face cell (x, y_face) the party inspects from below, and
    the passage cells from it up `rows` cells (the wall between the two rooms) that its flag opens."""
    xs = (x, x + 1) if king else (x,)
    cells = [(cx, y_face - k) for k in range(rows) for cx in xs]
    if king:
        f.wall(cs2("king_door_closed", 2, 2), x, y_face - 1)
        opened = [{"type": "deco", "parts": cs2("king_door_open", 2, 2), "x": x, "y": y_face - 1, "block": False}]
    else:
        f.wall(cs2("lamp_seam_closed"), x, y_face)
        opened = []                    # CS-2 fix2 (L22): an opened secret door is a carved passage, nothing left in it
    f.patch(pid, flag, cells, objects=opened)
    blocked, shown, pressed = lines or (SEAM_BLOCKED, [
        "In the lamp's light a hair-thin seam shows in the stone, an arch round a carved leaf.",
        "You press the leaf. It sinks under your thumb, and the stone swings inward without a sound."],
        ["The hidden door stands open."])
    for cx in xs:
        f.inspect.append({"x": cx, "y": y_face, "text": [{"condition": flag, "text": pressed}, {"text": blocked}],
                          "requiredFlag": LAMP, "blockedText": blocked, "setFlag": flag, "once": True,
                          "onText": shown})


def niche(f: SiteFloor, x: int, y: int) -> None:
    """A grave niche, the user's 1x2 niche render on a wall's 2-row face (top at (x, y)). CS-2 fix2 (L24): a wall prop
    belongs to one face of one wall, with solid wall behind it, so it is reached only from the side it faces."""
    f.wall(cs2("grave_niches", 1, 2), x, y)


def sconce(f: SiteFloor, x: int, y: int, lit: bool) -> None:
    """An elven wall lamp on a face cell; a lit one glows green (a glow-only flame light)."""
    f.wall(cs2("elven_sconce_lit" if lit else "elven_sconce_cold"), x, y)
    if lit:
        f.ambient.append({"kind": "flame", "x": x, "y": y, "ox": 24, "oy": 26, "style": "green", "glow": 40})


def grave_fire(f: SiteFloor, place, x: int, y: int) -> None:
    """A tall AR brazier burning the king's cold blue grave-fire (the flame style cyan)."""
    place(f, "brazier_tall", x, y, lit=False)
    f.ambient.append({"kind": "flame", "prop": "brazier_tall", "x": x, "y": y, "style": "cyan"})
