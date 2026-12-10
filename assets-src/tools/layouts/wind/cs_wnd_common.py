"""Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 WIND, 9.8; the self-approved design sheets ~/temp/ff-game/cs7/design/):
what the WIND region's five Classic sites share: their bands (Cairnmoor's hub B6, the rest B7), their fight tables (by
theme from the band pool, D-CS8), the CS-7 art pack's cells (`gen/approved/town/cs7_sites`, `cs7_<piece>_<r>_<c>`) and
the helpers the floors share: the two-state swap (`swap`, the turbine bridges), the flag-driven prop (`pair`), the
ASCII plan of a room (`plan`), the thin ice (`crack`, M9) and the floor with its crack list (`floor`, `extra`).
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
BAND = "B7"
WALL = 1                      # TerrainType.Wall: a patch that keeps a repainted prop's cells solid

# Site 22, Cairnmoor: the moor's barrow dead (the hub B6, the deep barrows B7)
CAIRN_1 = table([[("wight", 3, 4)], [("ghast", 2, 3)], [("wraith", 2, 3)], [("mummy", 2, 2)], [("specter", 2, 3)]])
CAIRN_2 = table([[("bloodbones", 2, 3)], [("king_mummy", 1, 2)], [("shadow", 3, 4)], [("ghost", 2, 3)],
                 [("minotaur_zombie", 1, 1)]])
# Site 23, the Windworks: the dock's machines and the winged things nesting in it
WORKS = table([[("gargoyle", 3, 4)], [("air_elemental", 1, 2)], [("wyvern", 1, 2)], [("guardian", 1, 1)],
               [("stone_golem", 1, 1)]])
WORKS_2 = table([[("guardian", 1, 2)], [("air_elemental", 2, 2)], [("wyrm", 1, 2)], [("stone_golem", 1, 1)],
                 [("nightmare", 2, 3)]])
# Site 24, the Star Vaults: the observatory's guardians
VAULT = table([[("sphinx", 1, 2)], [("bigeyes", 2, 3)], [("guardian", 1, 1)], [("mindflayer", 1, 2)],
               [("earth_medusa", 1, 2)]])
# Site 25, Nocturne: the moon castle's dead
NOCT = table([[("bloodbones", 3, 4)], [("ghost", 2, 3)], [("shadow", 3, 4)], [("dark_wizard", 1, 2)],
              [("black_knight", 1, 2)]])
NOCT_2 = table([[("black_knight", 2, 3)], [("king_mummy", 1, 2)], [("spirit_naga", 1, 1)], [("dark_fighter", 1, 2)],
                [("death_knight", 1, 1)]])
# Site 27, the Tusk Barrens: the tundra's beasts, then the ice caves'
BARRENS = table([[("winter_wolf", 3, 4)], [("sabertooth", 1, 2)], [("remorazz", 1, 1)], [("hill_gigas", 1, 1)],
                 [("winter_wolf", 2, 3), ("sabertooth", 1, 1)]])
ICE_CAVE = table([[("remorazz", 1, 2)], [("ice_gigas", 1, 1)], [("sabertooth", 2, 3)], [("white_dragon", 1, 1)],
                  [("winter_wolf", 3, 4)]])


def cs7(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-7 pack piece (gen/approved/town/cs7_sites: `cs7_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="cs7")


def chest(n: int, cid: str, x: int, y: int, band: str = BAND, **kw) -> dict:
    """A chest of WIND site n (site_loot's draw)."""
    return chest_npc(n, cid, band, x, y, **kw)


def deco_at(piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
    """A placed object (for a patch's `objects`)."""
    return {"type": "deco", "parts": cs7(piece, w, h), "x": x, "y": y, **kw}


def rect(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def swap(f, flag: str, off_cells: list, on_cells: list, *, open_: str, shut: str,
         props: list[tuple[str, str, int, int, int, int, dict]] = ()) -> None:
    """The two-state swap (cs_fir_common.swap, M2 + M6, D-CS16): unset `off_cells` open and `on_cells` shut; set,
    they trade. `props`: (off piece, on piece, x, y, w, h, options), off in the base, on in a patch on the flag."""
    for x, y in off_cells:
        f.g.set(x, y, open_)
    for x, y in on_cells:
        f.g.set(x, y, shut)
    tag = flag.lower()
    f.patch(f"{tag}_a", flag, off_cells, ground=shut)
    f.patch(f"{tag}_b", flag, on_cells, ground=open_)
    for i, (off, on, x, y, w, h, kw) in enumerate(props):
        f.objects.append(deco_at(off, x, y, w, h, **kw))
        cells = [(x + i2, y + j) for j in range(h) for i2 in range(w)]
        ground = {"ground": "F"} if kw.get("on_wall") else {"terrain": WALL}
        f.patch(f"{tag}_p{i}", flag, cells, **ground, objects=[deco_at(on, x, y, w, h, **kw)])


def pair(f, flag: str, off: str, on: str, x: int, y: int, w: int = 1, h: int = 2, **kw) -> None:
    """A flag-driven prop with no ground change (a lit lamp, a thrown lever): off drawn, on in a patch (L4)."""
    f.objects.append(deco_at(off, x, y, w, h, behind_rows=0, **kw))
    cells = [(x + i, y + j) for j in range(h) for i in range(w)]
    ground = {"ground": "F"} if kw.get("on_wall") else {"terrain": WALL}
    f.patch(f"{flag.lower()}_{off}_{x}_{y}", flag, cells, **ground,
            objects=[deco_at(on, x, y, w, h, behind_rows=0, **kw)])


def plan(f, x0: int, y0: int, rows: list[str], legend: dict) -> dict[str, list[tuple[int, int]]]:
    """Carve a room from an ASCII plan at (x0, y0) (cs_fir_common.plan): ground chars as they are, others by
    `legend`, their cells returned by char. ` ` leaves the cell as it was."""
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


def crack(f, cid: str, cells: list[tuple[int, int]], drop: tuple[str, str], flag_base: str) -> dict:
    """Thin ice (M9, cs_ord_common.crack) on `cells` (lake ice `_`, at most 6): each cell drawn as the thin-ice tile,
    its cracked tile a patch on its own display flag (`<flag_base>_<i>`, set by the first step); a second step on a
    marked cell drops the party to `drop` (map, entrance). Returns the `MapData.cracks` record."""
    assert len(cells) <= 6, f"{f.id}: a crack has at most 6 cells"
    flags = []
    for i, (x, y) in enumerate(cells, 1):
        assert f.g[x, y] == "_", f"{f.id}: crack cell {(x, y)} is not lake ice"
        fl = f"{flag_base}_{i}"
        flags.append(fl)
        f.objects.append(deco_at("thin_ice", x, y, block=False))
        f.patch(fl.lower(), fl, [(x, y)], ground="_", objects=[deco_at("thin_ice_cracked", x, y, block=False)])
    rec = {"id": cid, "cells": [list(c) for c in cells], "drop": {"map": drop[0], "entrance": drop[1]}, "flags": flags}
    f.cracks.append(rec)
    return rec


def floor(n: int, map_id: str, name: str, w: int, h: int, script: str, place: str,
          exit_to: tuple[str, str]) -> SiteFloor:
    """A CS-7 site floor with its crack list (written into `extra` by `write_floor`)."""
    f = SiteFloor(n, map_id, name, w, h, script=script, place=place, exit_to=exit_to)
    f.cracks = []
    return f


def extra(f, more: dict | None = None) -> dict:
    """The floor's `extra` keys: its cracks (only when it has some)."""
    out = dict(more or {})
    if getattr(f, "cracks", None):
        out["cracks"] = f.cracks
    return out
