"""FIRE's continent spec (docs/NATURAL_WORLD_PLAN.md 2.3; NW-0's pilot, preset B; NW-R FIRE tunes it; NW2-F moves
the Ice Cavern, docs/NW2_EDITS_PLAN.md 4).

The south-east continent: joined to Pravoka's range by a rock neck (wall W_south toward Elfland's fells), a long east
coast, the volcanic arc (Gurgu's cone; Crescent's caldera ring, barrier `crescent_ring`, closed on foot only, its
south side thickened into the Cinder Wall), Crescent Lake in the caldera with the pinned canoe route R-volcano down
the Cinder Gorge, the north hills, the Lykion desert in the south-east lee, an island group off the east coast.
Crescent's harbour (`fir_crescent`) is on the outer fjord. North of the ridge `ice_neck` the peninsula's cold tip:
the Rime Hollow (the Ice Cavern in a walled snow floor, barrier `ice_ring`, closed on foot only) whose tarn drains by
R-ice down the Rime Gorge through the Rime Fells to the Frost Shore and its own dock `fir_ice`.

Design note (NW-R FIRE, NW2-F). Concept: a lake country walled off by a fold of mountains, whose outlet carries the
canoe south through the fold into ash and dune, and a frozen tip beyond a ridge reached only by sea and then by
canoe. Distinct: Crescent Lake is bent into its crescent by a spur of the ring that carries the Circle's standing
stones; Gurgu's cone stands over the ash fields with its vents; the Ice Cavern opens in a rock ledge on the hollow's
north wall over a snow floor of pines; the buried hull lies in the dunes. Topology: Crescent's shore (dock, town,
lake) | the ring | the south lands (ash -> Gurgu; dunes -> the hull and the airship's grass), one land on foot (the
corridor `fir_south` keeps the generated rivers off that walk, a ford at most); R-volcano the only way through, by
canoe (S14 -> S15); the tip (the Frost Shore, by the `fir_ice` dock) | the Rime Fells | the hollow, R-ice the only
way in (S16); the hatch takes the levistone (S17). The neck to Elfland's east fells is rock
(`fire/world_fire_nw.neck`), so no river at the seam carries an early canoe in (NW-4's T2 row). Content, zones and
stamps: `fire/world_fire_nw.py`; the tables: `fire/fire_tables.py`.
"""
from __future__ import annotations

import math

from worldgen.spec import Shrink
from worldgen.bundle import (Approach, Barrier, ClimateHint, Cone, Continent, Corridor, Dock, DryDisc, Gorge, IsleField, Lake,
                             RegionSpec, Relation, Ridge, SeaLine, SpotDef, WallLine)

from .common import sites
from .scale import at


def A(*pts) -> tuple:
    """Pass S1: S1-3's world cells -> the unscaled offsets the k scale maps onto them."""
    return tuple(at(x, y) for x, y in pts)


SOUTHEAST = ((60, -40), (65, -44), (71, -40), (77, -30), (81, -16), (80, -2), (83, 12), (85, 26), (83, 40), (80, 54),
             (72, 64), (60, 69), (46, 68), (34, 64), (24, 58), (18, 48), (19, 40), (26, 35), (40, 33), (52, 30),
             (59, 24), (63, 10), (64, -8), (63, -24))    # pass S1: the west coast 3 east (Pravoka's harbour, W_east)
# pass S1 (5.3.2, FIRE re-layout): Crescent moves to the original's offset (67, 56), world (213, 211); its lake, ring and dock
# move south with it, the volcano (36, 43) and the hull desert (69, 75) sit in the south lands outside the ring (world
# cells). The ring closes Crescent's basin on the west and south; the Cinder Gorge (R-volcano, 5.3.5: the original 118 steps,
# entered from the north) leaves the lake northward, loops north round the lobe's south end, runs back south beside
# W_east's foot and west under the Aldi's south shore, and comes down to the volcano's north; the ship docks in the
# east bay below the lake
# PT3 R3: a vertex (203.5, 198) on its straight west arm, so its massif's lake face is no 11-cell straight edge
CRESCENT_RING = A((205, 190), (203.5, 198), (205, 204), (207, 214), (210, 221), (220, 224), (234, 223), (247, 222))
# NW2-F: the Rime Hollow's wall (a circle), the Rime Tarn, the neck across the peninsula, the two gorges
HOLLOW, HOLLOW_R = (69, -44), 6.0
TARN = ((70, -42), 2.0)
ICE_NECK = ((56, -21), (64, -21), (72, -22), (80, -23), (87, -24))
ROUTES = {
    "R-ice": A((227, 106), (228, 111), (222, 113), (216, 113), (211, 114)),
    # pass CS r4 (CS-L173): a meltwater stream across the Frost Shore's east neck, so the lobe beyond it (the Frost
    # Shrine's) is canoe country like the Rime Hollow, far from the Ice Cavern
    "R-frost": A((238, 114), (238, 121)),
    "R-volcano": A((229, 198), (231, 192), (231, 178), (222, 178), (221, 188), (200, 189), (186, 190), (182, 192)),
}
# (route, first and last walled cell (bundle.Gorge), the site it gates, its stage, the dock that alone reaches it)
GORGES = (("R-volcano", 3, -6, "fir_volcano", "S15", ""), ("R-ice", 3, -6, "fir_ice", "S16", "fir_ice"))
DOCK = at(220, 212)
EAST_BAY = A((250, 203), (241, 207), (235, 212), (223, 213))
# pass S1 (5.3.5, crescent - ice: the original 229, entered from the south): the Frost Shore's dock on the tip's west coast,
# R-ice's mouth beside it; the gorge runs east under the hollow and climbs north into the tarn
ICE_DOCK, ICE_FACE, ICE_MOUTH = at(209, 110), at(210, 110), at(210, 114)
LAKE_C = at(227, 203)   # the dock, the cell it faces, R-ice's mouth side


def ring(c: tuple, r: float, n: int = 20) -> tuple:
    """A closed circle polyline of radius r round c (Cornelia-relative)."""
    return tuple((c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n))
                 for i in range(n + 1))


def spec() -> RegionSpec:
    return RegionSpec(
        region="fire",
        continents=[Continent("southeast", "fire", SOUTHEAST, fjord=1.0, knobs={"grow": 8.5})],
        ridges=[Ridge(((62, -30), (70, -18), (74, -4)), 0.8, 3.0, "the north hills"),
                Ridge(A((174, 219), (184, 231)), 0.6, 2.4, "the south hills")],     # pass S1: in the south lands
        barriers=[Barrier("crescent_ring", CRESCENT_RING), Barrier("ice_neck", ICE_NECK),
                  Barrier("ice_ring", ring(HOLLOW, HOLLOW_R), warped=False)],
        # pass S1: W_south runs on north to the Aldi's south shore west of the Cinder Gorge's mouth (NW's W_east tail
        # held that shore; W_east now ends at the gorge), so Elfland's march never walks into the south lands
        walls=[WallLine("W_south", ((12, 39), (18, 35.5), (24, 37.5)) + A((177, 196), (179, 190), (179, 186)))],
        cones=[Cone(at(182, 201), 1.25, 4.5)],
        lakes=[Lake(LAKE_C, 5.0, "Crescent Lake"), Lake(TARN[0], TARN[1], "the Rime Tarn")],
        sea_lines=[SeaLine(EAST_BAY, 3.2)],
        dry=[DryDisc(at(220, 206), 15.0)],      # pass S1: no outflow river from Crescent Lake round the gorge
        routes=dict(ROUTES),
        isles=[IsleField((94, 30), 9, 4, 107)],
        climate=[ClimateHint("arid", at(222, 232), 12), ClimateHint("arid", at(200, 228), 8),
                 ClimateHint("arid", at(218, 210), 9),          # pass S1: Crescent's basin dry (no outflow river)
                 ClimateHint("cold", (73, -40), 22),
                 ClimateHint("cold", at(243, 117), 3)],         # CS-L173: the Frost Shrine's snowfield
        sites=sites("fire", nudges={"fir_crescent": (2, 0), "fir_desert": (0, 2)}),   # S1: the hull off the ring
        towns=("fir_crescent",),
        docks=[Dock("fir_crescent", DOCK, "ocean", "fir_crescent"),
               Dock("fir_ice", ICE_DOCK, "ocean", "fir_ice", toward=ICE_FACE)],
        corridors=[Corridor("fir_crescent", (DOCK, "fir_crescent")),
                   Corridor("fir_south", ("fir_volcano", *A((186, 214), (200, 232)), "fir_desert")),
                   Corridor("fir_ice_shore", (ICE_DOCK, ICE_MOUTH))],
        dock_links=("fir_crescent",),
        barrier_seeds={"crescent_ring": ("fir_crescent", ("fir_volcano", "fir_desert"), False, False),
                       "ice_neck": ("fir_crescent", ("spot:fir_s_ice_shore", "fir_ice"), True, False),
                       "ice_ring": ("spot:fir_s_ice_shore", ("fir_ice",), False, False)},
        gorges=[Gorge(*g) for g in GORGES],
        # PT3 R3's fallback: the Rime Gorge's bank no flank or spur along the Frost Shore's way south past the
        # gorge's mouth and east under its south bank into the tip's taiga (pass S1's walk), so the tip stays one
        # walk (fireWorld's taiga share)
        shrinks=[Shrink("bank:R-ice", A((210, 112), (210, 119), (213, 117), (232, 117)), 3)],
        approaches=[Approach("crescent-volcano", "fir_volcano", "fir_crescent", ("canoe", "walking"), "N", 118, 2.68,
                             ("crescent_ring", "R-volcano"), "by canoe up the Cinder Gorge round the basin's north, then "
                             "down to the volcano from the north"),
                    Approach("crescent-ice", "fir_ice", "fir_crescent", ("canoe", "ship", "walking"), "S", 229, 4.02,
                             ("ice_neck", "ice_ring", "R-ice"), "by sea to the Frost Shore, then up the Rime Gorge into "
                             "the hollow from the south")],
        relations=[Relation("fir_ice", "fir_crescent", "north_of", 40),
                   Relation("fir_ice", "fir_crescent", "bearing", 30, 0),
                   Relation("fir_ice", "fir_volcano", "min_dist", 60)],
        spots=[SpotDef("fir_s_crescent", "fir_crescent", (0, 0), "land"),
               SpotDef("fir_s_crescent_road", "dock:fir_crescent", (1, 0), "land"),
               SpotDef("fir_s_desert", "fir_desert", (0, 0), "land"),
               SpotDef("fir_s_hull", "fir_desert", (6, 3), "land"),
               SpotDef("fir_s_crescent_ship", "dock:fir_crescent", (0, 0), "dock"),
               SpotDef("fir_s_airship", "fir_desert", (6, 2), "landing"),
               SpotDef("fir_s_ice_ship", "dock:fir_ice", (0, 0), "dock"),
               SpotDef("fir_s_ice_shore", "dock:fir_ice", (1, 0), "land"),
               SpotDef("fir_s_seam_e", "fir_desert", (38, -30), "dock")],     # WR: at sea by the east seam (world (253, 200))
    )


def content(g, meta, ctx) -> dict:
    """NW-R FIRE: the region's content on the composed ground (`fire/world_fire_nw.py`), for
    `world_content.merge` (`ctx.bundle`, `ctx.trans`)."""
    from fire import world_fire_nw
    return world_fire_nw.content(g, meta, ctx.bundle, ctx.trans)
