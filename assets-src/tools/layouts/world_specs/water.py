"""WATER's continent spec and content (docs/NATURAL_WORLD_PLAN.md 2.3, 3.3, 3.5, 7; NW-0's pilot, preset B; NW-R WATER).

Design note (NW-R WATER; WAT-O's note of 4.0.4 carried to the generated world):
  Concept: a big cold continent in the north-west, hung from a central north-south ridge (Onrac's spine). Its north
    is a snowfield over taiga; the waterfall pours off the spine's east flank onto a rock ledge, and R-waterfall (the
    pinned canoe route) runs south down a valley of taiga to Onrac's meadow and out into Onrac's bay. West of the
    spine, in its lee, the caravan camps in an oasis meadow at the edge of a dune field; the south is cold forest
    and lakes; the Sunken isles (the second archipelago, for the look) lie south of it.
  Distinct: the falls on a rock ledge reached only by canoe; a ring of basalt sea-stacks across the mouth of Onrac's
    bay (with them WATER's coast index is 12.2, NW-0's lumpy 11.7; 3.10's target 12); the camp nudged (+2, +2) into
    the dunes, its clearing the oasis meadow; the snow and taiga north (D-NW9) with their own backdrops.
  Not tuned here (NW-R WATER's finding): a coast knob (`finger` 22, `fjord` 11: index 12.5) or a stronger arid hint
    at the camp (a 144-cell desert) changes 29 / 22 chunks outside WATER, since the westerly moisture sweep runs the
    whole row and the forest and sand thresholds are quantiles over all the land (12, Locality); that is over
    `--region`'s 160 painted chunks, so it waits for per-continent thresholds (the integrator's generator).
  Topology: airship-only (no dock, 2.8; `north`: its land joins only ORDEAL's and WIND's). Landings on grass:
    NW2-W's hikes (docs/NW2_EDITS_PLAN.md 7; `worldgen/hikes.py`): no grass within K 25 steps of the three sites,
    Onrac and the caravan share the south-coast meadow (S24's entry), the waterfall's meadow is on the east downs
    (foot+canoe). The ledge (NW-4, `stamps.ledges`: kept) touches only rock and R-waterfall, so the cave is the
    canoe's (T6b, GT-25).

The content (icons, dressing, inspect cells, sea-stacks, zones, backdrops, the region's map checks) is placed on the
composed ground by `content`, from `water/world_water_nw.py` and `water/world_water_nw_zones.py`.
"""
from __future__ import annotations

from worldgen.bundle import (Approach, ClimateHint, Continent, DryDisc, Gorge, Hike, IsleField, RegionSpec, Ridge,
                             SeaDisc, SpotDef)

from .common import sites
from .scale import at, moved

# pass S1 (5.3.2): Onrac's local move to the original's offset, (+2, -6) world cells after the k scale, carries the region's
# ground with it (its bay, the spine, the meadows); the waterfall and the caravan then move by their own remainders
SHIFT = (2, -6)

ONRAC_W = ((-110, -128), (-98, -136), (-84, -138), (-70, -132), (-62, -122), (-62, -110), (-66, -100), (-68, -94),
         (-71, -90), (-73, -82), (-80, -73), (-92, -70), (-104, -74), (-114, -80), (-122, -92), (-124, -106),
         (-120, -120))
ONRAC = moved(ONRAC_W, SHIFT)
# pass S1 (5.3.5, onrac - waterfall: the original 59 steps, entered from the south): the stream from the falls' ledge runs
# south, then east down its walled valley to the downs north-east of Onrac (world cells); the falls' airship landing
# lies beyond the valley's mouth, more than the hike floor from Onrac
R_WATERFALL = ((49, 23), (49, 31), (50, 33), (55, 35), (60, 34), (66, 36), (71, 37))
# the region's map checks on its raster (map_checks_region): every door leaves by one cell. Today's `river_check` and
# `min_blob` are not carried: the generated rivers rise in snow and taiga (the generator's hydrology; `routes`
# guards R-waterfall), the ledge is 2 sand cells by design (NW-4), and a raster's shared chunks hold other regions' cells
CHECKS = {"warp_leaves": True}


def spec() -> RegionSpec:
    from water import world_water_nw as NW
    return RegionSpec(
        region="water",
        continents=[Continent("onrac", "water", ONRAC, fjord=1.6, knobs={"grow": 9.0})],
        ridges=[Ridge(moved(((-90, -132), (-88, -116), (-86, -100), (-89, -84)), SHIFT), 1.1, 3.8, "Onrac's spine"),
                Ridge(moved(((-114, -96), (-106, -84)), SHIFT), 0.6, 2.5, "the caravan's hills")],
        sea_discs=[SeaDisc(moved(((-66, -83),), SHIFT)[0], 4.5)],
        routes={"R-waterfall": tuple(at(x, y) for x, y in R_WATERFALL)},
        isles=[IsleField(moved(((-98, -46),), SHIFT)[0], 16, 9, 105)],
        climate=[ClimateHint("arid", moved(((-103, -100),), SHIFT)[0], 16),
                 ClimateHint("cold", moved(((-74, -93),), SHIFT)[0], 10),     # NW2-T (D-NW2-8): taiga east of the spine
                 ClimateHint("warm", moved(((-102, -98),), SHIFT)[0], 6),     # ... and the caravan's dunes kept out of it
                 ClimateHint("arid", at(24, 47), 14), ClimateHint("warm", at(24, 47), 14)],   # S1: the dunes at the camp
        sites=sites("water", {"wat_caravan": (2, 2), "wat_onrac": (2, 0)}),   # the camp at the dunes' edge (inside the +-2 window)
        towns=("wat_onrac",),
        spots=[SpotDef("wat_s_onrac", "wat_onrac", (0, 0), "land"),
               *(SpotDef(name, site, off, "landing") for name, site, off in NW.HIKES),
               SpotDef("wat_s_seam_nw", "wat_onrac", (-53, -46), "dock")],     # WR: at sea by the corner (world (3, 3))
        hikes=[Hike(site, name) for name, site, _off in NW.HIKES],     # NW2-W (7): the three hikes
        north=("wat_onrac", "wat_waterfall", "wat_caravan"),
        # pass S1 (5.3.5): the stream's valley walled from below the falls to the meadow, so the ledge is reached up
        # the whole stream by canoe (the original: the falls reached up the river from Onrac, entered from the south)
        gorges=[Gorge("R-waterfall", 3, -8, "wat_waterfall", "S21")],
        approaches=[Approach("onrac-waterfall", "wat_waterfall", "wat_onrac", ("canoe", "walking"), "S", 59, 1.69,
                             ("R-waterfall", "Onrac's spine"),
                             "up the walled stream from Onrac's meadow to the falls' ledge")],
        ledges=("wat_waterfall",),           # NW-4: the cave mouth is a ledge on R-waterfall, reached by canoe only
        dry=[DryDisc(at(63, 60), 7.0, fill=True)],    # pass S1: no pond on the chunk line south-east of Onrac (G-NW3)
    )


def content(g, meta, _ctx=None) -> dict:
    """WATER's content on the composed ground (`world_content.merge`); stamps its own cells first."""
    from water import world_water_nw as NW
    from water import world_water_nw_zones as Z
    p = NW.Places(g, meta)
    p.ground()
    return {"objects": p.objects(), "inspect": p.inspect(), "encounterZones": Z.zones(g, p),
            "backdrops": Z.backdrops(), "checks": dict(CHECKS)}
