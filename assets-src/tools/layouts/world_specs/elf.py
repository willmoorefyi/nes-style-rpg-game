"""ELF's continent spec (docs/NATURAL_WORLD_PLAN.md 2.3; NW-0's pilot, preset B; tuned by NW-R ELF).

Design note (NW-R ELF).
- Concept: Elfland, the Aldi's south shore: a broad lobed continent between the inner sea and the southern ocean.
  Its north-west arm climbs to the Western Keep's crag above a tarn, where it meets the dwarves' isthmus (wall W_arm
  closes the Aldi there); the low fells run east-west across its middle with the elves' forest heartland on their
  wet south flank; the east fells and the march (a rock spine from W_south down to the southern sea) wall it from
  the volcanic land; the marsh lies in the south-west delta, a lobed fen round three wet hints, with two firths
  biting into the south coast and an archipelago of grass isles off it (the second archipelago of 0.1).
- Sites (world-anchors.yaml targets, no nudge): Elfheim's gate (132, 196) on the harbour plain south of `elf_port`,
  its approved 3x3 icon below the gate; the Western Keep (105, 176) alone on its crag; the
  Marsh Cave (98, 220) in the fen. The king's road runs from Elfheim's gate north-west by the harbour bay, round the
  fells and up the arm to the Keep, with a branch south-west through the fen to the cave; the waystone stands
  beside it a third of the way to the Keep. Content: `elf/world_nw.py`; zones: `elf/world_nw_zones.py` (today's ids
  and rosters).
- Gates: S4-S9 walk from `elf_port` (the corridors keep the walks under mountain height; prewalk proves them).
  `--worst-canoe` row T2 (NW-4): a one-cell FIRE river on the seam (x 164, y 192-205) gave an early canoe from
  Elfland a way to Crescent and the south lands. The march ridge closes it: rock between Elfland's walkable land
  and the seam river from W_south to the sea. A strait there (the first try) closed it too but refilled the westerly
  moisture sweep, which shrank FIRE's Lykion desert by 40 %; the ridge leaves FIRE's climate as it was.
- Coast: the firths, the isles and the fjord warp raise ELF's coast index from 8.1 to about 10.5 (reported, not
  gated). The per-continent knobs (`detail`, `finger`) were tried (12.7) and dropped: the sweep carries Elfland's
  coast changes east along every row into FIRE (its desert shrank by a fifth).
"""
from __future__ import annotations

from worldgen.bundle import (Approach, Barrier, ClimateHint, Continent, Corridor, Dock, IsleField, RegionSpec, Ridge,
                             SeaLine, SpotDef, WallLine)

from .common import sites
from .scale import at, moved
from elf import world_sites_cs as CSELF  # pass CS-2: the site doors


def A(*pts) -> tuple:
    """Pass S1: S1-3's world cells -> the unscaled offsets the k scale maps onto them."""
    return tuple(at(x, y) for x, y in pts)


ELFLAND = ((-52, 15), (-44, 16), (-38, 19), (-32, 25), (-24, 31), (-16, 36), (-8, 35), (0, 37), (8, 36), (16, 34),
           (22, 34), (20, 42), (14, 50), (8, 58), (-2, 64), (-14, 70), (-28, 74), (-42, 77), (-54, 74), (-62, 66),
           (-64, 54), (-61, 42), (-58, 32), (-55, 22))
# pass S1 (5.3.2): Elfheim's local move (0, +12) to the original's offset carries its dock south with it, at the head of a firth
# cut from the Aldi's south shore (FIRTH), and the low fells behind it; the fen wall (5.3.5, elfheim - marsh: the original
# 102, entered from the west) runs from the south coast north to the moor, so the way to the Marsh Cave goes round its
# north end and down the fens' west side (world cells)
ELF_MOVE = (0, 12)
PORT = moved(((-12, 33),), ELF_MOVE)[0]
FIRTH = A((132, 188), (132, 196), (131, 204))
FEN_WALL = A((114, 240), (113, 228), (110, 214), (104, 205), (101, 203))
FEN_NORTH = A((109, 224), (99, 225), (90, 224))     # ... and its spur west across the fens' north, so the cave's
#                                                      mouth is entered from the west
# 5.3.5, elfheim - keep (the original 77, entered from the south): W_arm runs north and east of the keep's crag (its moor
# walled on the east and north, as the original's), so the moor road climbs to it from the south
W_ARM = A((90, 166), (93, 173), (100, 177), (108, 186))
MOOR_SCARP = A((102, 183), (99, 188), (97, 192))   # ... and the moor's scarp south-east of it, rounded at its foot


def elf_sites() -> dict[str, tuple[int, int]]:
    """The anchored sites, plus Elfheim's side arrivals (PT-5): the cells beside its icon's middle row, 2 west / east
    of the gate and 2 north (the icon stands north of the gate, its door the bottom-middle cell)."""
    out = sites("elf", nudges={"elf_keep": (1, 1)})    # pass S1: the keep on Elfland's own arm (owner grid)
    gx, gy = out["elf_elfheim"]
    out["elf_elfheim_west"], out["elf_elfheim_east"] = (gx - 2, gy - 2), (gx + 2, gy - 2)
    return out


def spec() -> RegionSpec:
    return RegionSpec(
        region="elf",
        continents=[Continent("elfland", "elf", ELFLAND, fjord=0.5, knobs={"grow": 8.0})],
        ridges=[Ridge(moved(((-36, 44), (-20, 50), (-4, 50)), ELF_MOVE), 0.55, 2.5, "the low fells"),
                Ridge(((6, 42), (12, 50)), 0.7, 2.6, "the east fells"),
                Ridge(((13, 38), (14, 45), (14.5, 52)), 0.9, 1.6, "the march")],
        barriers=[Barrier("elf_fen_wall", FEN_WALL), Barrier("elf_fen_north", FEN_NORTH),
                  Barrier("elf_moor_scarp", MOOR_SCARP, base=1.3)],
        walls=[WallLine("W_arm", W_ARM)],
        sea_lines=[SeaLine(((-38, 84), (-41, 75), (-45, 69)), 1.0), SeaLine(((-20, 80), (-23, 72), (-25, 67)), 1.0),
                   SeaLine(FIRTH, 1.6)],
        isles=[IsleField((-22, 88), 12, 4, 106), IsleField((-60, 88), 12, 5, 109)],
        climate=[ClimateHint("wet", (-47, 61), 6), ClimateHint("wet", (-41, 67), 6), ClimateHint("wet", (-51, 68), 5),
                 ClimateHint("wet", moved(((-24, 49),), ELF_MOVE)[0], 10)],
        sites=elf_sites(),
        towns=("elf_elfheim",),
        docks=[Dock("elf_port", PORT, "aldi", "elf_elfheim")],
        corridors=[Corridor("elf_port", (PORT, moved(((-12, 36),), ELF_MOVE)[0], "elf_elfheim")),
                   Corridor("elf_keep", ("elf_elfheim", (-26, 38), (-36, 30), "elf_keep")),
                   Corridor("elf_marsh", ("elf_elfheim", *A((104, 198), (84, 204), (82, 229)), "elf_marsh"),
                            max_fords=3)],    # pass S1: the long way round the fen wall fords three streams
        dock_links=("elf_port",),
        approaches=[Approach("pravoka-elfheim", "elf_elfheim", "a1_pravoka", ("ship", "walking"), "N", 156, 1.07, (),
                             "across the Aldi to the firth's head, then south to Elfheim's gate"),
                    Approach("elfheim-marsh", "elf_marsh", "elf_elfheim", ("walking",), "W", 102, 2.12,
                             ("elf_fen_wall", "elf_fen_north"),
                             "round the fen wall's north end, entering the fens from the west"),
                    Approach("elfheim-keep", "elf_keep", "elf_elfheim", ("walking",), "S", 77, 1.12, ("elf_moor_scarp",),
                             "round the moor scarp's foot and up to the keep's crag below W_arm, from the south")],
        spots=[SpotDef("elf_s_keep", "elf_keep", (0, 0), "land"),
               SpotDef("elf_s_elfheim", "elf_elfheim", (0, 0), "land"),
               SpotDef("elf_s_port_ship", "dock:elf_port", (0, 0), "dock"),
               SpotDef("elf_s_seam_s", "elf_elfheim", (-30, 38), "dock"),
               # pass CS-2: the Classic site doors (world cells, elf/world_sites_cs.py)
               *(SpotDef(k, "", at, "land") for k, at in CSELF.SPOTS.items())],     # WR: at sea by the south seam (world (100, 253))
    )


def content(g, meta, ctx) -> dict:
    """ELF's content on the composed ground (`layouts/elf/world_nw.py`, NW-R ELF) for `world_content.merge`: its
    `zones` are the encounter zones, its `region` record (`checks`, `land`) joins `regions.elf`."""
    from elf import world_nw
    c = dict(world_nw.content(g, meta, ctx.doors))
    c["encounterZones"] = c.pop("zones", [])
    return c
