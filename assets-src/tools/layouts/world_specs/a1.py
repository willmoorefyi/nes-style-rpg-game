"""A1's continent spec (docs/NATURAL_WORLD_PLAN.md 2.3, 3.6; NW-0's pilot, preset B; NW-3).

Cornelia's continent: an east-west mainland with a ragged north coast; the peninsula hanging south-west into the Aldi
(today's outline as the template); the spine (barrier `spine`, the bridge its only cut); the mainland ridges;
Pravoka's range (wall W_east) with spurs; the outer fjord east of it; the Aldi's open water and two islets;
Cornelia's mild open fields. Every act-1 pin comes from `a1/world_a1_pins.py` (derived by NW-3 from pass W's
world; the source since NW-5), Cornelia-relative: its world cell is CORNELIA_NW + rel. The spec's own lines below are
Cornelia-relative too.

The roads (2.4 rule 8, 3.10's stub fix) are today's network, routed through its points: every gate road starts on
its gate's warp cell, the ring joins the gates, and the east road crosses the footbridge onto the tomb road, so no
road ends one cell off a gate (`a1/world_a1_checks.stubs`).
"""
from __future__ import annotations

import numpy as np

from a1 import world_a1_pins as P
from a1 import world_a1_sites as CSA1
from world_api import CORNELIA_NW, WORLD_W

from worldgen import spec as S
from worldgen.bundle import (Approach, Barrier, ClimateHint, Continent, Corridor, Dock, DryDisc, InlandSea, IsleField, RegionSpec,
                             Ridge, Road, SeaLine, SpotDef, Template, WallLine)

# pass S1 (5.3.3): act 1 redrawn at the original's offsets (never scaled): the temple arm (Cornelia's land north of the old
# sound, the temple at (-22, -39)) west of the channel, the mainland east of it (Matoya (16, -45) behind the north
# shore ridge, Pravoka (58, -12) on the Aldi's new north-east arm); the mainland's north coast reaches past Matoya
EXT_A1 = ((-25, -34), (-26, -40), (-28, -47), (-28, -52), (-20, -51), (-12, -54), (-2, -55), (6, -57),
          (14, -57), (22, -56), (30, -52), (38, -52), (45, -48), (49, -41), (47, -34), (30, -31), (0, -31),
          (-26, -31))
# NW2-E (docs/NW2_EDITS_PLAN.md 5): the mainland east of the Duergar range, a fjord-free field beside EARTH's lobe so
# the owner line follows the range's crest (EXT_A1's fjord warp folds there, so it is trimmed east of the crest)
DUERGAR_EAST = ((-32, -47), (-22, -47), (-22, -32), (-29, -30), (-32, -32))
# pass S1: Pravoka's range, the Aldi's east wall, moved east with Pravoka (the original's offset): from the mainland's
# north-east corner (R1's east end) south to the Aldi's south-east corner, where FIRE's land meets it
W_EAST = ((68, -29), (69, -22), (68, -15), (70, -8), (69.5, -1), (69, 6), (68, 13), (69, 20), (69, 32))
RIDGES = (
    Ridge(((-30, -50), (-20, -53), (-12, -51)), 0.8, 2.6, "the arm's north downs"),
    Ridge(((30, -46), (38, -46), (44, -42)), 0.85, 2.8, "mainland north-east ridge"),
)
# pass S1: the western channel (the ocean between the mainland and FIRE's Frost Shore); NW's outer fjord east of
# W_east is gone (FIRE's land stands against the moved wall)
OUTER_FJORD = SeaLine(((55.5, -58), (55.5, -40), (55.5, -31)), 2.8, fjord=True, keep_wall="W_east")
ALDI = ((-42, -26), (-33, -28), (-32, -22), (-32, -12), (-28, 0), (-20, 12), (0, 12), (16, 8), (20, -2), (32, 3),
        (44, 3), (52, 3), (58, 1), (65, -1), (68, 2), (68, 36), (56, 37), (46, 36), (36, 34), (22, 32), (8, 31), (-6, 30),
        (-8, 34), (-15, 34), (-18, 30), (-30, 25), (-38, 19), (-43, 10), (-43, 0), (-43, -14))
# 2.4 rule 4b: the walks of S0-S3 (Cornelia -> the bridge, the temple; the north shore -> Pravoka, Matoya)
CORRIDORS = (
    Corridor("a1_bridge", ("cornelia", P.BRIDGE_FOOT)),
    Corridor("a1_temple", ("cornelia", (-6, -5), (-11, -14), (-15, -25), (-20, -33), "temple")),
    Corridor("a1_pravoka", ("north_shore", (9, -22), (24, -23), (31, -20), (32, -6), (40, -6), (50, -8), "a1_pravoka")),
    Corridor("a1_matoya", ("north_shore", (17, -23), (17, -30), (28, -31), (29, -36), (16, -37), "a1_matoya")),
)


def at(p) -> tuple:
    """A Cornelia-relative point -> its unrounded world point (fractional lines)."""
    return (CORNELIA_NW[0] + p[0], CORNELIA_NW[1] + p[1])


def grids(n: int = WORLD_W) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(land, keep, keepch) world rasters from the pins' template grid."""
    land, keep, keepch = np.zeros((n, n), bool), np.zeros((n, n), bool), np.full((n, n), "o")
    ox, oy = S.world(P.TEMPLATE_AT)
    for j, row in enumerate(P.TEMPLATE):
        for i, c in enumerate(row):
            x, y = ox + i, oy + j
            land[y, x] = c not in " o"
            if c not in " #":
                keep[y, x], keepch[y, x] = True, c
    # pass CS-1 (docs/CLASSIC_SITES_PLAN.md 7.1 site 3): the cove islet, its causeway water and a ring of open water,
    # an unscaled act-1 shape input before ownership and zones (a1/world_a1_sites.py)
    for (rx, ry), c in CSA1.keep_cells().items():
        x, y = S.world((rx, ry))
        land[y, x], keep[y, x], keepch[y, x] = c != "o", True, c
    return land, keep, keepch


def template() -> Template:
    land, keep, keepch = grids()
    x0, y0, x1, y1 = P.CHANNEL
    return Template(
        land=land, keep=keep, keepch=keepch, sound=tuple(at(q) for q in P.SOUND_LINE),
        channel=(*S.world((x0, y0)), *S.world((x1, y1))), channel_wall="W_east", warp=0.25,
        road_keep=((0, 0), 0.0),                          # no road of today is kept: all are routed
        icons=tuple(S.world(q) for q in P.CITY_ICON + P.PRAVOKA_ICON + P.TEMPLE_ICON),
        exempt=tuple(S.world(q) for q in P.BRIDGE_PATCH + P.FOOTBRIDGE + P.JETTY),
        bridge=tuple(S.world(q) for q in P.BRIDGE_PATCH), seed_cell=S.world(P.ALDI_SEED),
        named={n: [S.world((x, y)) for x0, y0, x1, y1 in rs for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
                   if P.TEMPLATE[y - P.TEMPLATE_AT[1]][x - P.TEMPLATE_AT[0]] == "m"]
               for n, rs in P.A1_WALLS.items()},        # PT3 R3: the A1_RANGES' cells are named by the composer
        keep_rects=tuple((*S.world((x0, y0)), *S.world((x1, y1))) for x0, y0, x1, y1 in P.KEEP_RECTS.values()))


def spots() -> list[SpotDef]:
    """Act 1's spots (absolute world cells)."""
    return [SpotDef(k, "", S.world(v["at"]), v["kind"]) for k, v in {**P.SPOTS, **CSA1.SPOTS}.items()]   # + pass CS-1's


def spec() -> RegionSpec:
    return RegionSpec(
        region="a1",
        # PT3 R4 (D-W4-3): the mainland grown one step (1 cell, preset 6.5 -> 7.5) for the harbours' bays (land >= 33,000)
        continents=[Continent("a1_ext", "a1", EXT_A1, fjord=1.0, knobs={"grow": 7.5}),
                    Continent("a1_duergar_east", "a1", DUERGAR_EAST)],
        ridges=list(RIDGES),
        barriers=[Barrier("spine", tuple(P.SPINE), base=1.6, rn=0.8, warped=False)],
        ranges=[S.Range(n, tuple(tuple(ln) for ln in lines)) for n, lines in P.A1_RANGES.items()],   # PT3 R3
        # ... and Matoya's horseshoe keeps its hollow: no flank or spur inside it (the cliffs are open to the south)
        shrinks=[S.Shrink("a1_matoya_cliffs", ((x, -39.5), (x, -51.5)), 3) for x in (14.5, 16.5, 18.5)],
        walls=[WallLine("W_east", W_EAST, wobble=0.5)],
        # pass S1: the channel between the temple arm and the mainland, forced open from the bridge bay to the north sea
        sea_lines=[OUTER_FJORD, SeaLine(((-6, -24), (-6, -50), (-6, -72)), 1.4)],
        inland_seas=[InlandSea("aldi", ALDI)],
        isles=[IsleField((-36, 2), 3, 1, 102), IsleField((-6, 23), 3, 1, 103)],
        climate=[ClimateHint("mild", (2, -6), 26)],
        sites={e: S.world(c) for e, c in P.ENTRANCES.items()},
        towns=("cornelia", "a1_pravoka"),
        docks=[Dock("a1_pravoka", P.PRAVOKA_DOCK, "aldi", "a1_pravoka", cove=False)],
        corridors=list(CORRIDORS),
        roads=[Road(f"a1_road_{i}", tuple(r)) for i, r in enumerate(P.ROADS)],
        spots=spots(),
        template=template(),
        barrier_seeds={"spine": ("cornelia", ("a1_pravoka",), True, True)},
        dry=[DryDisc((33, -3), 6.0)],
        approaches=[Approach("cornelia-temple", "temple", "cornelia", ("walking",), "S", 65, 1.07,
                             ("a1_temple_hollow",), "up the temple arm to the hollow, opened to the south"),
                    Approach("cornelia-pravoka", "a1_pravoka", "cornelia", ("walking",), "W", 104, 1.49,
                             ("spine", "a1_spur", "a1_pravoka_scarp"), "over the bridge (the spine closes the peninsula),"
                             " along the north shore, round the spur's foot and the scarp to the harbour, from the west"),
                    Approach("cornelia-matoya", "a1_matoya", "cornelia", ("walking",), "S", 83, 1.36,
                             ("a1_vale_wall", "a1_matoya_cliffs"), "through the ridge's pass, round the vale wall "
                             "and up into Matoya's cliffs from the south"),
                    Approach("pravoka-matoya", "a1_matoya", "a1_pravoka", ("walking",), "S", 109, 1.45,
                             ("a1_north_shore_ridge", "a1_vale_wall"), "back round the spur to the ridge's pass, "
                             "then the vale to Matoya's cliffs from the south")],       # pass S1: no river along the spine's foot under the spur (the way east)
    )


def content(g, meta, _ctx=None) -> dict:
    """Act 1's content beyond its kept pins (NW-RINT: its zones, the map default, Pravoka's lighthouse):
    `a1/world_a1_nw.py`, for `world_content.merge`."""
    from a1 import world_a1_nw
    return world_a1_nw.content(g, meta)
