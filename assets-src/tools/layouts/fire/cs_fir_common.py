"""Pass CS-4 (docs/CLASSIC_SITES_PLAN.md 7.1 FIRE, 9.5; the self-approved design sheets ~/temp/ff-game/cs4/design/):
what the FIRE region's four Classic sites share: their band (B5 for reach, the canoe country, CS-L64; the first floors
of sites 12 and 13 keep B4 treasure), their fight tables (by theme from the band pools, D-CS8), the CS-4 art pack's
cells (`gen/approved/town/cs4_sites`, `cs4_<piece>_<r>_<c>`) and the helpers the floors share: a two-state swap
(`swap`: the Sand-Keel's valves, the Ember Shrine's sluices) and the ASCII plan of a room (`plan`).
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

# Site 12, the Sand-Keel: the desert's diggers and stingers
KEEL_1 = table([[("scorpion", 2, 3)], [("ankheg", 1, 1)], [("crawler", 2, 3)], [("gray_ooze", 1, 2)],
                [("sand_worm", 1, 1)]])
KEEL_2 = table([[("scorpion", 3, 4)], [("ankheg", 1, 2)], [("desert_baretta", 1, 1)],
                [("crawler", 2, 2), ("gray_ooze", 1, 1)], [("sabertooth", 1, 2)]])
KEEL_3 = table([[("ankheg", 2, 2)], [("desert_baretta", 1, 2)], [("sand_worm", 1, 1)], [("scorpion", 3, 4)],
                [("manticore", 1, 1)]])
# Site 13, the Mistwood and the Shadow Glen: the forest's beasts, then the clan's shadows
MIST = table([[("werewolf", 2, 3)], [("gr_wolf", 3, 4)], [("lesser_tiger", 1, 2)], [("black_widow", 3, 5)],
              [("tarantula", 2, 3)]])
GLEN = table([[("weretiger", 1, 2)], [("werewolf", 3, 3)], [("shadow", 3, 4)], [("specter", 2, 2)],
              [("sabertooth", 1, 1)]])
# Site 14, the Ember Shrine: the fire's kin
EMBER_1 = table([[("pyrolisk", 3, 4)], [("fire_lizard", 1, 1)], [("lava_worm", 1, 1)], [("hellhound", 1, 2)],
                 [("fire_elemental", 1, 1)]])
EMBER_2 = table([[("fire_elemental", 1, 1)], [("fire_gigas", 1, 1)], [("lava_worm", 1, 2)], [("hellhound", 2, 2)],
                 [("pyrolisk", 3, 3), ("fire_lizard", 1, 1)]])
# Site 15, the Frost Shrine: the ice's kin
FROST_1 = table([[("winter_wolf", 3, 4)], [("ice_gigas", 1, 1)], [("remorazz", 1, 1)], [("specter", 2, 3)],
                 [("winter_wolf", 2, 2), ("remorazz", 1, 1)]])
FROST_2 = table([[("ice_gigas", 1, 1)], [("remorazz", 1, 2)], [("winter_wolf", 4, 4)], [("specter", 3, 3)],
                 [("white_dragon", 1, 1)]])


def cs4(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-4 pack piece (gen/approved/town/cs4_sites: `cs4_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="cs4")


def chest(n: int, band: str, cid: str, x: int, y: int, **kw) -> dict:
    """A chest of FIRE site n in `band` (site_loot's draw)."""
    return chest_npc(n, cid, band, x, y, **kw)


def deco_at(piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
    """A placed object (for a patch's `objects`)."""
    return {"type": "deco", "parts": cs4(piece, w, h), "x": x, "y": y, **kw}


def swap(f, flag: str, off_cells: list, on_cells: list, *, open_: str, shut: str,
         props: list[tuple[str, str, int, int, int, int, dict]]) -> None:
    """A two-state swap (M2 toggle + M6 patches, D-CS16): with `flag` unset the `off_cells` are open (`open_`) and the
    `on_cells` shut (`shut`, blocked); set, the two trade places. The base state is drawn in the grid; each state
    change is a patch. `props`: (off piece, on piece, x, y, w, h, deco options), drawn off in the base and on in a
    patch on the same flag; a prop on a floor keeps its cells solid (`terrain` Wall), one on a face keeps them a face."""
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


def plan(f, x0: int, y0: int, rows: list[str], legend: dict) -> dict[str, list[tuple[int, int]]]:
    """Carve a room from an ASCII plan at (x0, y0): ground chars (`-`, `_`, `%`, `≈`, `W`) are written as they are,
    every other char is looked up in `legend` (char -> its ground) and its cells returned by char, for the props,
    chests and marks the script places there. ` ` leaves the cell as it was."""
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
