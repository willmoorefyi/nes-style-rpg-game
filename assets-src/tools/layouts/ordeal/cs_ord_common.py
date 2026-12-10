"""Pass CS-5 (docs/CLASSIC_SITES_PLAN.md 7.1 ORDEAL, 9.6; the self-approved design sheets ~/temp/ff-game/cs5/design/):
what the ORDEAL region's three Classic sites share: their band (B5: airship country, S17 on), their fight tables
(winged things, from the band pools, D-CS8), the CS-5 art pack's cells (`gen/approved/town/cs5_sites`,
`cs5_<piece>_<r>_<c>`) and the helpers the floors share: a two-state swap (`swap`, as CS-4's), the ASCII plan of a
room (`plan`), the Stormspire's gusts (`gust`: M5, `MapData.gusts`, its streaks drawn while it blows) and the Eyrie's
cracks (`crack`: M9, `MapData.cracks`, the cracked nest tile and its split state on the cell's display flag).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from props_ar import place  # noqa: E402,F401
from sites.site_floor import SiteFloor, art  # noqa: E402,F401
from sites.site_loot import chest_npc, table_lines  # noqa: E402,F401
from sites.site_tables import table  # noqa: E402

OUT = "overworld"
WALL = 1                      # TerrainType.Wall: a patch that keeps a repainted prop's cells solid
BAND = "B5"

# Site 16, the Stormspire: the storm's fliers and its stone watchers
STORM_1 = table([[("gargoyle", 2, 3)], [("cockatrice", 1, 2)], [("horned_devil", 1, 2)], [("gr_imp", 3, 4)],
                 [("wyvern", 1, 1)]])
STORM_2 = table([[("gargoyle", 3, 4)], [("wyvern", 1, 2)], [("horned_devil", 2, 2)], [("cockatrice", 2, 3)],
                 [("wyrm", 1, 1)]])
# Site 17, the Roc's Eyrie: the nest's hunters
EYRIE_1 = table([[("cockatrice", 2, 3)], [("wyvern", 1, 2)], [("manticore", 1, 1)], [("sabertooth", 1, 2)],
                 [("gargoyle", 2, 3)]])
EYRIE_2 = table([[("wyvern", 2, 2)], [("manticore", 1, 2)], [("cockatrice", 3, 4)], [("hyenadon", 2, 3)],
                 [("wyrm", 1, 1)]])

STREAK = {"right": "gust_east", "left": "gust_west", "down": "gust_south", "up": "gust_north"}


def cs5(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-5 pack piece (gen/approved/town/cs5_sites: `cs5_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="cs5")


def chest(n: int, cid: str, x: int, y: int, **kw) -> dict:
    """A chest of ORDEAL site n (band B5, site_loot's draw)."""
    return chest_npc(n, cid, BAND, x, y, **kw)


def deco_at(piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
    """A placed object (for a patch's `objects`)."""
    return {"type": "deco", "parts": cs5(piece, w, h), "x": x, "y": y, **kw}


def rect(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def plan(f, x0: int, y0: int, rows: list[str], legend: dict) -> dict[str, list[tuple[int, int]]]:
    """Carve a room from an ASCII plan at (x0, y0): ground chars (`-`, `_`, `%`, `≈`, `W`) as they are, every other
    char looked up in `legend` (char -> its ground) and its cells returned by char. ` ` leaves the cell as it was."""
    marks: dict[str, list[tuple[int, int]]] = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == " ":
                continue
            x, y = x0 + i, y0 + j
            if ch in "-_%≈W":
                f.g.set(x, y, ch)
            else:
                f.g.set(x, y, legend[ch])
                marks.setdefault(ch, []).append((x, y))
    return marks


def gust(f, gid: str, rect_: tuple[int, int, int, int], dir_: str, cells: int, *, required: str | None = None,
         calm: str | None = None) -> dict:
    """A gust (M5) over one rect: a step onto it pushes the party `cells` cells along `dir_`. Its streak decals are
    drawn on every cell while it blows: in the base when it blows unset (a `calm` flag patches them away), in a patch
    on `required` when it blows only with that flag set. Returns the `MapData.gusts` record (added to `f.gusts`)."""
    x0, y0, x1, y1 = rect_
    cs = rect(x0, y0, x1, y1)
    grounds = {f.g[x, y] for x, y in cs}
    assert len(grounds) == 1 and grounds <= set("-_+"), f"{f.id}: gust {gid} must lie on one floor ground: {grounds}"
    ground = grounds.pop()
    streaks = [deco_at(STREAK[dir_], x, y, block=False) for x, y in cs]
    if required:
        f.patch(f"{gid}_blows", required, cs, ground=ground, objects=streaks)
    else:
        f.objects.extend(streaks)
    if calm:
        f.patch(f"{gid}_calm", calm, cs, ground=ground)
    rec = {"id": gid, "rects": [[x0, y0, x1, y1]], "dir": dir_, "cells": cells,
           **({"requiredFlag": required} if required else {}), **({"calmFlag": calm} if calm else {})}
    f.gusts.append(rec)
    return rec


def wheel(f, flag: str, x: int, y: int, louvres: list[tuple[int, int]], *, off_says: str, on_says: str) -> None:
    """A wind wheel at (x, y) (1x2, its look on its foot) toggling `flag`, and the louvres it turns: each (x, y) a
    2x2 window on a wall face, drawn open unset and shut set (a patch on the flag), or shut unset and open set when
    its x is negative (the swap's other side)."""
    f.objects.append(deco_at("wheel_open", x, y, 1, 2, behind_rows=0))
    f.patch(f"{flag.lower()}_wheel", flag, rect(x, y, x, y + 1), terrain=WALL,
            objects=[deco_at("wheel_shut", x, y, 1, 2, behind_rows=0)])
    for i, (lx, ly) in enumerate(louvres):
        first, second = ("louvre_open", "louvre_shut") if lx >= 0 else ("louvre_shut", "louvre_open")
        lx = abs(lx)
        f.objects.append(deco_at(first, lx, ly, 2, 2, on_wall=True))
        f.patch(f"{flag.lower()}_louvre{i}", flag, rect(lx, ly, lx + 1, ly + 1), ground="F",
                objects=[deco_at(second, lx, ly, 2, 2, on_wall=True)])
    f.look(x, y + 1, {"condition": flag, "text": ["A bronze wind wheel, its pointer at SHUT.", "Turn it back to OPEN?"]},
           {"text": ["A bronze wind wheel, its pointer at OPEN.", "Turn it to SHUT?"]},
           toggleFlag=flag, onText=[on_says], offText=[off_says])


def crack(f, cid: str, cells: list[tuple[int, int]], drop: tuple[str, str], flag_base: str) -> dict:
    """Cracking nest floor (M9) on `cells` (woven nest floor `_`): each cell drawn as the cracked tile, its split tile
    a patch on its own display flag (`<flag_base>_<i>`, set by the first step); a second step on a marked cell drops
    the party to `drop` (map, entrance). Returns the `MapData.cracks` record (added to `f.cracks`)."""
    flags = []
    for i, (x, y) in enumerate(cells, 1):
        assert f.g[x, y] == "_", f"{f.id}: crack cell {(x, y)} is not nest floor"
        fl = f"{flag_base}_{i}"
        flags.append(fl)
        f.objects.append(deco_at("nest_crack", x, y, block=False))
        f.patch(f"{fl.lower()}", fl, [(x, y)], ground="_", objects=[deco_at("nest_split", x, y, block=False)])
    rec = {"id": cid, "cells": [list(c) for c in cells], "drop": {"map": drop[0], "entrance": drop[1]}, "flags": flags}
    f.cracks.append(rec)
    return rec


def floor(n: int, map_id: str, name: str, w: int, h: int, script: str, place: str, exit_to: tuple[str, str]) -> SiteFloor:
    """A CS-5 site floor with its gust and crack lists (written into `extra` by `write`)."""
    f = SiteFloor(n, map_id, name, w, h, script=script, place=place, exit_to=exit_to)
    f.gusts, f.cracks = [], []
    return f


def extra(f, more: dict | None = None) -> dict:
    """The floor's `extra` keys: its gusts and cracks (only when it has some)."""
    out = dict(more or {})
    if f.gusts:
        out["gusts"] = f.gusts
    if f.cracks:
        out["cracks"] = f.cracks
    return out
