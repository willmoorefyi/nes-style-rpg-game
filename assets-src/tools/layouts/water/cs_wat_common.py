"""Pass CS-6 (docs/CLASSIC_SITES_PLAN.md 7.1 WATER, 9.7; the self-approved design sheets ~/temp/ff-game/cs6/design/):
what the WATER region's four Classic sites share: their band (B6, the airship's band; every site is walked in, CS-L100),
their fight tables (by theme from the band pool, D-CS8), the CS-6 art pack's cells (`gen/approved/town/cs6_sites`,
`cs6_<piece>_<r>_<c>`) and the helpers the floors share: FIRE's two-state swap (`swap`, the galleon's pumps), the ASCII
plan of a room (`plan`) and the lost-way rooms of M8 (`lost_exit`: a way that leads back to the start).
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
BAND = "B6"
WALL = 1                      # TerrainType.Wall: a patch that keeps a repainted prop's cells solid

# Site 19, the Drowned Galleon: the sea's raiders and the wreck's crew
GALLEON_1 = table([[("sahagin", 3, 4)], [("buccaneer", 2, 3)], [("sea_snake", 1, 2)], [("sea_scorpion", 2, 3)],
                   [("sea_troll", 1, 1)]])
GALLEON_2 = table([[("buccaneer", 3, 4)], [("sahagin_chief", 1, 2)], [("sea_troll", 1, 2)], [("sea_scorpion", 3, 3)],
                   [("water_elemental", 1, 1)]])
# Site 20, the Lost Oasis: the dunes' stingers, then the tomb's dead
OASIS = table([[("scorpion", 3, 4)], [("desert_baretta", 1, 2)], [("cobra", 2, 3)], [("ankheg", 1, 2)],
               [("sand_worm", 1, 1)]])
TOMB = table([[("mummy", 2, 3)], [("king_mummy", 1, 1)], [("cobra", 3, 3)], [("wraith", 2, 3)],
              [("manticore", 1, 1)]])
# Site 21, the Hidden Lagoon: the shallows' hunters, then the grotto's
LAGOON = table([[("sahagin", 3, 4)], [("sea_snake", 2, 2)], [("crocodile", 1, 2)], [("sea_scorpion", 2, 3)],
                [("white_crocodile", 1, 1)]])
GROTTO = table([[("sahagin_chief", 2, 2)], [("sea_troll", 1, 2)], [("ochu", 1, 1)], [("sea_snake", 3, 3)],
                [("shark", 1, 1)]])
# Site 26, Hrimfell: the snow's beasts, the giants' hold, the jarl's barrow
SNOW = table([[("winter_wolf", 3, 4)], [("remorazz", 1, 1)], [("specter", 2, 3)], [("wraith", 2, 2)],
              [("winter_wolf", 2, 2), ("remorazz", 1, 1)]])
FORT = table([[("hill_gigas", 1, 1)], [("winter_wolf", 3, 4)], [("ogre_chief", 1, 2)], [("troll", 1, 2)],
              [("ice_gigas", 1, 1)]])
BARROW = table([[("wight", 3, 4)], [("wraith", 2, 3)], [("ghast", 2, 3)], [("mummy", 2, 2)], [("specter", 3, 3)]])


def cs6(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-6 pack piece (gen/approved/town/cs6_sites: `cs6_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="cs6")


def chest(n: int, cid: str, x: int, y: int, band: str = BAND, **kw) -> dict:
    """A chest of WATER site n (site_loot's draw)."""
    return chest_npc(n, cid, band, x, y, **kw)


def deco_at(piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
    """A placed object (for a patch's `objects`)."""
    return {"type": "deco", "parts": cs6(piece, w, h), "x": x, "y": y, **kw}


def rect(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def swap(f, flag: str, off_cells: list, on_cells: list, *, open_: str, shut: str,
         props: list[tuple[str, str, int, int, int, int, dict]]) -> None:
    """FIRE's two-state swap (cs_fir_common.swap, M2 + M6, D-CS16): unset `off_cells` open and `on_cells` shut; set,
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
        if kw.get("on_wall"):
            f.patch(f"{tag}_p{i}", flag, cells, ground="F", objects=[deco_at(on, x, y, w, h, **kw)])
        else:
            f.patch(f"{tag}_p{i}", flag, cells, terrain=WALL, objects=[deco_at(on, x, y, w, h, **kw)])


def pair(f, flag: str, off: str, on: str, x: int, y: int, w: int = 1, h: int = 2, **kw) -> None:
    """A flag-driven prop with no ground change (a lit brazier, a raised windlass): off drawn, on in a patch (L4)."""
    f.objects.append(deco_at(off, x, y, w, h, behind_rows=0, **kw))
    cells = [(x + i, y + j) for j in range(h) for i in range(w)]
    if kw.get("on_wall"):
        f.patch(f"{flag.lower()}_{off}_{x}_{y}", flag, cells, ground="F", objects=[deco_at(on, x, y, w, h, **kw)])
    else:
        f.patch(f"{flag.lower()}_{off}_{x}_{y}", flag, cells, terrain=WALL,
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
