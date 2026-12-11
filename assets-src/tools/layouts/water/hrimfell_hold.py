"""Hrimfell 1, Hrimfell 3 and the jarl's barrow (docs/CLASSIC_SITES_PLAN.md 7.1 site 26, cs26; band B6) ->
assets-src/maps/wat-hrimfell-1.yaml, wat-hrimfell-3.yaml, wat-hrimfell-barrow.yaml.

  python3 -I assets-src/tools/layouts/water/hrimfell_hold.py && python3 -I assets-src/tools/build_map.py wat-hrimfell-1

Design sheet ~/temp/ff-game/cs6/design/site_26.md 5. Hrimfell 1, the gate yard: the giants' gate -> the yard under the
crag (a chest, the summoner's floor) -> the guardhouse (a chest) and the gate hall -> the stair up. Hrimfell 3, the
jarl's hall: the stair foot -> the long hall of the feast (the throne, the long tables, a chest) -> the barrow stair
behind the throne. The barrow: the stair foot -> the bier, where Jarl Hrimgar rises with two winter wolves (the boss
chest; the apothecary's corner).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import BARROW, FORT, SiteFloor, chest, cs6, table_lines  # noqa: E402
from sites.site_span import depth, pit, span  # noqa: E402

N = 26
EXIT = ("overworld", "wat_hrimfell")
NOTE = ("Concept: Hrimfell, the frost giants' hold cut into a crag above the snow, empty since its last jarl was laid "
        "in his barrow under it.\n"
        "Distinct: grey stone under snow-crusted timber, giant weapons and frozen banners on the walls, mead barrels, "
        "long tables and a throne for a giant, carved ice pillars, a barrow of runestones.\n"
        "Topology: the gate of Hrimfell -> the yard -> the gate hall -> the stair up -> (the sealed halls) -> the jarl's "
        "hall -> the barrow stair -> Jarl Hrimgar.\n")


def hold1() -> tuple[SiteFloor, dict, list, list | None]:
    f = SiteFloor(N, "wat-hrimfell-1", "Hrimfell, the gate yard", 56, 44, script="water/hrimfell_hold.py",
                  place="hrimfell", exit_to=EXIT)
    g = f.g
    for r in ((22, 30, 33, 37), (27, 38, 28, 43),             # the gate and the way in from the whiteout
              (6, 18, 49, 29),                                 # the yard
              (4, 8, 15, 15), (9, 16, 10, 17),                 # the guardhouse
              (30, 6, 47, 15), (38, 16, 39, 17)):              # the gate hall, the stair up
        g.carve(*r, "-")
    g.carve(8, 20, 47, 27, "_")
    g.faces(2)
    f.transitions += [{"x": x, "y": 43, "targetMap": "wat-hrimfell-approach", "targetEntrance": "f3"} for x in (27, 28)]
    for x in (27, 28):                                         # the way back down into the whiteout, drawn (L5)
        for y in (42, 43):
            f.deco(cs6("snow_drift"), x, y, block=False)
    f.look(26, 42, "The slope falls away into the white. The cairn line runs back down it.")
    f.look(26, 37, "The giants' gate stands open, each leaf as tall as four men. Snow has drifted through it.",
           "Down the slope behind you the cairn line runs back into the whiteout.")
    for (x, y) in ((23, 30), (32, 30)):
        f.deco(cs6("ice_pillar_carved", 1, 2), x, y)
    f.deco(cs6("runestone", 1, 2), 12, 26)
    for x in (12, 20, 35, 43):
        f.deco(cs6("frozen_banner", 1, 2), x, 16, on_wall=True)
    f.deco(cs6("giant_skull", 2, 1), 40, 24)
    f.deco(cs6("bear_pelt", 2, 1), 6, 12)
    f.deco(cs6("mead_barrels"), 14, 9)
    f.deco(cs6("mead_barrels"), 15, 9)
    f.deco(cs6("giant_weapons", 2, 2), 33, 4, on_wall=True)
    f.deco(cs6("giant_throne", 3, 2), 42, 6)
    f.look(43, 7, "The gatewarden's seat, a giant's chair of stone. Frost has grown over it like fur.",
           "A stair climbs behind the hall into the crag.")
    f.stairs_up(36, 4, "wat-hrimfell-2", "arrival")
    chests = [chest(N, "yard", 48, 28), chest(N, "guardhouse", 4, 14), chest(N, "gate_hall", 31, 14)]
    return f, {"arrival": [27, 40], "from_2": [36, 6], "cs26_anchor_summoner": [18, 23]}, chests, None


def hold3() -> tuple[SiteFloor, dict, list, list | None]:
    f = SiteFloor(N, "wat-hrimfell-3", "Hrimfell, the jarl's hall", 48, 38, script="water/hrimfell_hold.py",
                  place="hrimfell", exit_to=EXIT)
    g = f.g
    for r in ((4, 26, 15, 33),                                 # the stair foot
              (16, 28, 17, 29), (18, 8, 43, 33),               # the long hall
              (29, 4, 32, 7)):                                 # behind the throne, the barrow stair
        g.carve(*r, "-")
    g.carve(20, 12, 41, 31, "_")
    g.faces(2)
    f.stairs_up(6, 24, "wat-hrimfell-2", "from_3")
    f.deco(cs6("giant_throne", 3, 2), 29, 9)
    f.look(30, 10, "The jarl's high seat, empty. The furs on it are frozen stiff.",
           "Behind it a stair runs down into the rock, and cold breath rises up it.")
    for y in (15, 21, 27):
        f.deco(cs6("long_table", 3, 1), 23, y)
        f.deco(cs6("long_table", 3, 1), 35, y)
    for x in (19, 42):
        f.deco(cs6("ice_pillar_carved", 1, 2), x, 12)
        f.deco(cs6("ice_pillar_carved", 1, 2), x, 24)
    for x in (22, 38):
        f.deco(cs6("frozen_banner", 1, 2), x, 6, on_wall=True)
    f.deco(cs6("mead_barrels"), 4, 32)
    f.deco(cs6("mead_barrels"), 5, 32)
    f.deco(cs6("giant_skull", 2, 1), 41, 32)
    f.stairs_down(30, 4, "wat-hrimfell-barrow", "arrival")
    chests = [chest(N, "foot", 15, 33), chest(N, "hall", 43, 9)]
    return f, {"arrival": [6, 26], "from_barrow": [30, 6]}, chests, None


def barrow() -> tuple[SiteFloor, dict, list, list | None]:
    f = SiteFloor(N, "wat-hrimfell-barrow", "Hrimfell, the jarl's barrow", 36, 30, script="water/hrimfell_hold.py",
                  place="hrimfell", exit_to=EXIT)
    g = f.g
    for r in ((11, 22, 24, 27),                                # the stair foot
              (6, 4, 29, 15)):                                 # the barrow
        g.carve(*r, "-")
    stair = {(x, y) for x in range(20, 24) for y in range(19, 23)}
    pit(f, 16, 16, 21, 7, 6, kind="void", seed=2606, keep=stair)   # the frozen chasm before the barrow (CS-L163)
    g.faces(2)
    boss = span(f, "ice_bridge", 16, 16, 21, "south")
    f.stairs_up(21, 20, "wat-hrimfell-3", "from_barrow")
    f.deco(cs6("barrow_bier", 3, 2), 16, 5)
    f.look(17, 6, "The jarl's bier, empty. Frost has drawn the shape of a giant on its stone.",
           "His axe is gone from the bier's foot.")
    for (x, y) in ((8, 5), (27, 5), (8, 12), (27, 12)):
        f.deco(cs6("runestone", 1, 2), x, y)
    f.deco(cs6("giant_skull", 2, 1), 12, 14)
    f.deco(cs6("frozen_banner", 1, 2), 22, 2, on_wall=True)
    f.look(15, 21, "A bridge of old blue ice spans the chasm before the barrow, one giant's stride wide.",
           "Axe-marks are cut in it for footholds. They are the size of a man.")
    f.boss(*boss, ["jarl_hrimgar", "winter_wolf", "winter_wolf"],
           "Frost cracks along the ice bridge. A giant strides out onto it from the barrow with his wolves: Jarl Hrimgar!")
    chests = [chest(N, "barrow_west", 7, 9, last=True), chest(N, "bier", 22, 6, boss=True)]
    return f, {"arrival": [21, 22], "cs26_anchor_apothecary": [25, 10]}, chests, None


def main() -> None:
    for build, head, table, backdrop in (
            (hold1, "Hrimfell 1: the giants' gate, the yard and the gate hall.\n", FORT, "ice_cave"),
            (hold3, "Hrimfell 3: the jarl's hall.\n", FORT, "ice_cave"),
            (barrow, "Hrimfell, the jarl's barrow.\n", BARROW, "ice_cave")):
        f, ents, chests, roots = build()
        f.npcs += chests
        print(table_lines(chests))
        more = {"depth": depth(f, "hrimfell_far", "hrimfell_mid")} if build is barrow else None
        print(f.write_floor(head + NOTE, ents, table=table, roots=roots, backdrop=backdrop, extra=more))


if __name__ == "__main__":
    main()
