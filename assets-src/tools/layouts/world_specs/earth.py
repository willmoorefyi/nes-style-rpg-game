"""EARTH's continent spec (docs/NATURAL_WORLD_PLAN.md 2.3; NW-0's pilot, preset B; NW-R EARTH tunes it).

The Duergar isthmus (a curved neck west of the Aldi with its hogback, walls W_west and W_isthmus, the canal saddle a
pass on it) and the western continent: the western range from sea cliff to sea cliff (barrier `western_range`, the
giant's tunnel the only crossing), Melmond on its east shore in the range's rain shadow (the badlands), Sarda's wet
coast west of it, Melmond's strait to the ocean, islands off Sarda.

NW-R EARTH: the giant's two mouths sit 9 cells apart (the west mouth at rel (-87, 3), the east one +1 x inside its
anchor window), so the ridge between them is 3 rock cells thick where it was 1 (at (64, 157)); the range's line is
NW-0's (moving it shifts the world-wide forest quantile and so repaints far chunks, 12's locality note), and the
range is thickened where its cut is thinner than 3 by `earth/world_earth_nw.thicken` (rock on the flanks of its
thinnest cells, inside its mask). The content (icons, zones, backdrops, the canal's dressing) is
`earth/world_earth_nw.py`, with the design note.

NW2-E (docs/NW2_EDITS_PLAN.md 5): Mount Duergar moved north of the canal. The isthmus polygon grows north over the
mainland's west lobe (`ISTHMUS`'s first nine points; act 1's `EXT_A1` is trimmed east of it and its fjord-free
`a1_duergar_east` field holds the far side, so the owner line runs on the crest), the hall sits at the hogback's north
peak (anchor ref (-54, -40)), the new barrier `duergar_range` walls the lobe off from Matoya (foot and canoe; seeds
Matoya -> the hall), the dock `ert_dwarf` is a cove in the Aldi's north-west corner, and `duergar_south` keeps the
hall apart from the Western Keep with the canal shut. The old south isthmus stays land, empty, its cove closed.
"""
from __future__ import annotations

import sys
from pathlib import Path

from worldgen.spec import Shrink
from worldgen.bundle import (Apart, Approach, Barrier, ClimateHint, Continent, Corridor, Dock, DryDisc, IsleField, Pass,
                             RegionSpec,
                             Relation, Ridge, SeaLine, SpotDef, WallLine)

from .common import sites
from .scale import at


def A(*pts) -> tuple:
    """Pass S1: S1-3's world cells -> the unscaled offsets the k scale maps onto them."""
    return tuple(at(x, y) for x, y in pts)


ISTHMUS = ((-53, -31), (-49, -36), (-44, -42), (-40, -47), (-35, -49), (-38, -41), (-37, -37), (-36, -34), (-38, -32),
           (-45, -31), (-43, -22), (-45, -17), (-46, -12), (-44, -6), (-43, 2), (-44, 10), (-42, 17), (-48, 21),
           (-53, 14), (-55, 6), (-54, -4), (-53, -10), (-54, -16), (-56, -24))
MELMOND = ((-60, -13), (-66, -18), (-76, -16), (-86, -20), (-96, -16), (-104, -10), (-110, -2), (-108, 8), (-102, 14),
           (-98, 24), (-90, 30), (-80, 34), (-72, 30), (-66, 24), (-62, 16), (-61, 8), (-61, 0), (-61, -6))
# pass S1 (5.3.2): the giant's local move (-18, +8) carries the range west with its mouths; its south end bends
# south-east so Sarda's cave (kept, QW2) stays on the cape west of it (world cells)
# PT3 R3: its (32, 172) vertex 0.5 west, so its massif's west face below it is no straight 9-cell edge (`ranges`)
WESTERN_RANGE = A((31, 117), (32, 132), (30, 147), (32, 160), (31.5, 172), (36, 181), (42, 189), (45, 197), (47, 204), (50, 209))
# pass S1 (5.3.5, melmond - earth_cave: the original 67, entered from the west): the badlands ridge wraps the Cavern's mouth on
# the north and east, so the way from Melmond runs round its west end
BADLANDS_RIDGE = A((49, 173), (56, 172), (63, 174), (66, 180), (66, 190))
DWARF_DOCK = (-40, -34)
MELMOND_DOCK = at(75, 163)          # pass S1: Melmond moved 6 north (the original); its dock stays south (dwarf - melmond 99-133)
# NW2-E: the north coast (world (109, 95)) to the Aldi's north-west corner (world (112, 122)), on the crest line
DUERGAR_RANGE = ((-37, -60), (-36, -51), (-36, -44), (-35, -38), (-34, -33))


def spec() -> RegionSpec:
    return RegionSpec(
        region="earth",
        continents=[Continent("isthmus", "earth", ISTHMUS, fjord=0.0),
                    Continent("melmond", "earth", MELMOND, fjord=0.5, knobs={"grow": 7.0}),
                    # pass S1: the cape west of the moved range, whole from the giant's west mouth to Sarda's cave
                    Continent("sarda_cape", "earth", A((16, 158), (29, 157), (29, 186), (20, 190), (15, 178)), fjord=0.0)],
        ridges=[Ridge(A((17, 176), (24, 182)), 0.6, 2.4, "Sarda's hills"),
                Ridge(BADLANDS_RIDGE, 0.9, 2.2, "the badlands ridge")],
        barriers=[Barrier("western_range", WESTERN_RANGE), Barrier("duergar_range", DUERGAR_RANGE),
                  # pass S1 (5.3.5, melmond - giant_east: the original 57, entered from the east): the range's spur north of
                  # the east mouth, so the way from Melmond comes along its foot from the east
                  Barrier("ert_giant_spur", A((33, 163), (40, 164), (47, 165)), base=1.3),
                  # ... and (giant_west - sarda) the cape's cliffs from the range west, so the coast path to Sarda
                  # keeps to the cape's west side
                  Barrier("ert_sarda_cliffs", A((27, 185), (30, 185), (34, 186)), base=1.2)],
        walls=[WallLine("W_west", ((-44, -31), (-47, -28), (-50, -24))),
               WallLine("W_isthmus", ((-50, -24), (-49.5, -16), (-49, -6), (-48.5, 4), (-48, 12)))],
        passes=[Pass((-49.5, -14), 4.0, "the canal saddle")],
        sea_lines=[SeaLine(((-56.5, -24), (-57, 0), (-57.5, 10), (-61, 22), (-66, 34), (-74, 44)), 2.8),   # S1: 1.6 -> 2.8
                   SeaLine(((-57.5, -14), (-53.5, -14)), 1.7), SeaLine(((-45.5, -14), (-41.5, -14)), 1.7)],   # S1: +1 to the canal
        isles=[IsleField((-118, 8), 10, 4, 104)],
        climate=[ClimateHint("arid", (-70, 18), 10), ClimateHint("wet", (-98, 4), 9)],
        sites=sites("earth", nudges={"ert_melmond": (-2, -1), "ert_giant": (1, 0)},
                    extra={"ert_giant_west": at(27, 170)}),    # pass S1: west of the moved range
        towns=("ert_melmond",),
        docks=[Dock("ert_dwarf", DWARF_DOCK, "aldi", "ert_dwarf"),
               Dock("ert_melmond", MELMOND_DOCK, "ocean", "ert_melmond")],
        corridors=[Corridor("ert_dwarf", (DWARF_DOCK, "ert_dwarf")),
                   Corridor("ert_melmond", (MELMOND_DOCK, "ert_melmond")),
                   Corridor("ert_cave", ("ert_melmond", *A((60, 160), (47, 172), (48, 180)), "ert_earth_cave")),
                   Corridor("ert_giant", ("ert_melmond", at(62, 160), "ert_giant")),
                   Corridor("ert_sarda", ("ert_giant_west", at(24, 186), "ert_sarda"))],
        dock_links=("ert_dwarf", "ert_melmond"),
        canal=((-15, -14, -13), (-53, -46)),
        barrier_seeds={"western_range": ("ert_melmond", ("ert_sarda",), True, False),
                       "duergar_range": ("temple", ("ert_dwarf",), True, False)},   # pass S1: the temple arm
        relations=[Relation("ert_dwarf", "canal", "north_of", 10), Relation("ert_dwarf", "canal", "bearing", 45, 0)],
        apart=[Apart("duergar_south", "ert_dwarf", "elf_keep")],
        # PT3 R3's fallback: the spur's south flank 1 cell narrower, no spur, along its foot where Melmond's track to
        # the giant's east mouth ran (pass S1's cells), so the track and the Cavern's fork still route
        shrinks=[Shrink("ert_giant_spur", A((47, 158), (47, 169), (37, 169)), 1)],
        dry=[DryDisc(at(34, 196), 5.0, fill=True),       # pass S1: no pond beside Sarda's door (the cliffs make the detour),
             DryDisc(at(44, 198), 5.0, fill=True)],      # ... nor at the range's south end (the canoe never rounds it)
        # pass S1 (5.3.5): the original's approaches on EARTH's legs (the sea legs check steps and side only)
        approaches=[Approach("melmond-earth_cave", "ert_earth_cave", "ert_melmond", ("walking",), "W", 67, 1.56,
                             ("the badlands ridge",), "round the badlands ridge's west end, the cave's mouth facing west"),
                    Approach("melmond-giant_east", "ert_giant", "ert_melmond", ("walking",), "E", 57, 1.08,
                             ("ert_giant_spur",), "round the spur's east end and west along its foot to the giant's east mouth"),
                    Approach("giant_west-sarda", "ert_sarda", "ert_giant_west", ("walking",), "N", 43, 2.87,
                             ("ert_sarda_cliffs",),
                             "Sarda's cave kept at its QW2 place (ruled 2026-11-28): the cape's coast path comes down "
                             "from the west mouth, so it enters from the north (the original: round the cliffs' east side)"),
                    Approach("elfheim-dwarf", "ert_dwarf", "elf_elfheim", ("ship", "walking"), "E", 155, 1.5, (),
                             "by sea to the dwarves' dock under Mount Duergar, the hall's door on its east"),
                    Approach("dwarf-melmond", "ert_melmond", "ert_dwarf", ("ship", "walking"), "S", 116, 4.83, (),
                             "through the canal and down Melmond's channel, landing south of the town")],
        links={"giant_west_to_sarda_foot": ("ert_giant_west", "ert_sarda")},
        spots=[SpotDef("ert_s_dwarf", "ert_dwarf", (0, 0), "land"),
               SpotDef("ert_s_melmond", "ert_melmond", (0, 0), "land"),
               SpotDef("ert_s_giant", "ert_giant", (0, 0), "land"),
               SpotDef("ert_s_earth_cave", "ert_earth_cave", (0, 0), "land"),
               SpotDef("ert_s_dwarf_ship", "dock:ert_dwarf", (0, 0), "dock"),
               SpotDef("ert_s_melmond_ship", "dock:ert_melmond", (0, 0), "dock"),
               SpotDef("ert_s_melmond_airship", "ert_melmond", (-2, -3), "landing")],
    )


def content(g, meta: dict, ctx) -> dict:
    """EARTH's content on the generated ground (objects, inspect cells, zones, backdrops, the canal's dressing, its
    map checks): `earth/world_earth_nw.py` (NW-R EARTH), for `world_content.merge` (`ctx.doors`, `ctx.taken`)."""
    here = str(Path(__file__).resolve().parents[1] / "earth")
    if here not in sys.path:
        sys.path.insert(0, here)
    import world_earth_nw  # noqa: PLC0415
    return world_earth_nw.content(g, meta, ctx.doors, set(ctx.taken))
