"""The waterfall cave (docs/WORLD_PLAN.md 4.6; WAT-O; pass S1-4e at FF1's figures) -> assets-src/maps/waterfall-cave.yaml.

  python3 -I assets-src/tools/layouts/water/waterfall.py && python3 -I assets-src/tools/build_map.py waterfall-cave

One floor, 56x44, entered from the ledge behind the falls (overworld `wat_waterfall`, reached only by canoe). A wet
ramp climbs from the curtain into the curtain hall, which runs west under the falls to a stair-cut; the drip gallery
above it runs back east, cut by two tide pools, to the cleft that climbs to the spray hall, where a channel of falls
water cuts the floor in two and one footbridge crosses it. At the spray hall's west end a passage climbs to the vault
where the automaton keeps the cube (S21: `giftItem: cube`, `giftFlag: CUBE_GIVEN`, then the cutscene
`wat_cube_given`, the lore of its twin). Six chests stand in nooks of the halls' walls, each beside the way on.
Battles at FF1's 8/256 (pass S1, D-S2), the Onrac coast's roster (`wat_isles`, no new enemy).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from common import Room  # noqa: E402
from water.world_water_zones import COAST_TABLE  # noqa: E402  (pass S1: the Onrac coast's roster, FF1's battles)

MAP, W, H = "waterfall-cave", 56, 44
GAP = (48, 49)                                   # the exit on the bottom row, back to the ledge
CHANCE = 8                                       # pass S1 (S1-4e): FF1's dungeon chance, 8/256 (D-S2)
HEADER = """Concept: a sanctum hidden behind the falls, where an automaton of old make has stood watch over a humming cube
  for centuries; the falls' water runs through the upper hall in a cut channel and the spray drips off every wall.
Distinct: three long halls stacked behind the curtain of the falls, each turning back on the one below; a falls-fed
  channel splitting the spray hall, crossed by one footbridge; tide pools in the drip gallery; the automaton's
  workbench and a worn statue whose plinth shows its twin.
Topology: one floor, no stairs: entry ramp -> curtain hall (west) -> stair-cut -> drip gallery (east) -> cleft ->
  spray hall (west, over the footbridge) -> passage -> the vault (the automaton). Six chests in wall nooks beside
  the way. No boss.
legend: W wall top  F wall face  - wet stone floor  ≈ falls water  = footbridge"""
MATS = {"floor_stone": {"from": "ar_cave"},                     # AR-T2: the AR cave floor
        "in_wall_top": {"from": "temple_wall_top", "shade": 0.4},
        "in_wall_face": {"from": "temple_wall_face", "hue": 150, "sat": 0.6, "shade": 1.0}}
AUTOMATON = {
    "id": "automaton", "x": 14, "y": 4, "sprite": "robot_ancient", "tint": "#c8a860",
    "dialog": [
        {"condition": "CUBE_GIVEN",
         "text": ["The automaton stands still again. Somewhere in its chest a slow tick keeps time with the falls."]},
        {"text": ["Brass shutters slide back from two lamp-eyes. A voice like a wound-down music box:",
                  "\"Visitor. Warm hands, at last. I have held this for the sky folk longer than the river has run "
                  "this way.\"",
                  "\"They are not coming back for it. Take it to a tower that remembers them, and it will open.\"",
                  "The cube leaves the brass hands, and the automaton's lamp-eyes flicker."]},
    ],
    "giftItem": "cube", "giftFlag": "CUBE_GIVEN",
    "cutscene": {"id": "wat_cube_given", "requiredFlag": "CUBE_GIVEN", "onceFlag": "WAT_O_TWIN_TOLD"},
}
CARVING = ["A stone likeness of the automaton, worn smooth by the spray. Scratched into its plinth is a second "
           "figure of the same make, taller, holding a blade where this one holds a lantern."]


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_wat_o_falls_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_WAT_O_FALLS_{cid.upper()}", "dialog": [f"You found {label}!"]}


def build() -> Room:
    r = Room(MAP, "Waterfall Cave", W, H)
    g = r.g
    g.carve(GAP[0], H - 1, GAP[1], H - 1)        # the curtain gap
    g.carve(46, 37, 51, 42)                      # the wet ramp
    g.carve(4, 32, 51, 36)                       # the curtain hall (west)
    g.carve(4, 28, 8, 31)                        # the stair-cut up to the drip gallery
    g.carve(4, 22, 50, 27)                       # the drip gallery (east) ...
    g.carve(15, 24, 17, 25, "≈")                 # ... and its two tide pools
    g.carve(33, 23, 35, 24, "≈")
    g.carve(46, 18, 50, 21)                      # the cleft up to the spray hall
    g.carve(4, 11, 50, 17)                       # the spray hall (west) ...
    g.carve(30, 11, 31, 17, "≈")                 # ... cut by the channel of falls water ...
    g.carve(30, 11, 31, 12, "=")                 # ... and its footbridge
    for x0, y0, x1, y1 in ((20, 22, 22, 23), (40, 32, 42, 33), (11, 11, 13, 12)):
        g.rect(x0, y0, x1, y1, "W")              # rock shoulders jutting from the north walls
    g.carve(4, 6, 5, 10)                         # the passage up from the spray hall ...
    g.carve(4, 4, 7, 5)                          # ... and in at the vault's west door
    g.carve(8, 3, 21, 7)                         # the vault
    for x, y in ((26, 31), (36, 37), (12, 28), (40, 21), (44, 18), (36, 10), (41, 21)):
        g.carve(x, y, x, y)                      # the chest nooks in the halls' walls (41, 21: pass CG-2, the Ribbon)
    g.faces()
    r.npcs.append(dict(AUTOMATON))
    r.npcs += [
        chest("curtain", "hi_potion", "a Hi-Potion", 26, 31),
        chest("pool", "phoenix_down", "a Phoenix Down", 36, 37),
        chest("west", "ether", "an Ether", 12, 28),
        chest("drip", "cabin", "a Cabin", 40, 21),
        chest("east_knife", "rune_knife", "a Rune Knife", 44, 18),
        chest("spray", "hi_potion", "a Hi-Potion", 36, 10),
        chest("drip_ribbon", "ribbon", "a Ribbon", 41, 21),   # pass CG-2: FF1's Waterfall Ribbon
    ]
    r.deco([["map_table_l", "map_table_r"]], 10, 4)          # the automaton's workbench
    r.deco([["lectern"]], 18, 4)
    for x in (9, 20):
        r.pillar(x, 6)
    r.statue(12, 3)
    for x, y in ((44, 9), (16, 20), (30, 30), (5, 2)):
        r.deco([["vines"]], x, y, on_wall=True, block=True)
    for x, y in ((6, 35), (49, 26), (24, 16), (51, 32)):
        r.deco([["urn"]], x, y)
    r.transitions += [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "wat_waterfall"} for x in GAP]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U18): FF1's door rooms, unlocked
    r.room("vault", [(8, 3, 21, 7)], [(7, 4), (7, 5)])
    return r


def main() -> None:
    r = build()
    extra = {"inspect": [{"x": 12, "y": 3, "text": list(CARVING)}], "exit": {"map": "overworld",
             "entrance": "wat_waterfall"}, "no_static_chokepoints": True, "no_unreachable_walkable": True}
    print(r.write(HEADER, {"arrival": [GAP[0], H - 2]}, kits=["temple", "castle", "interior", "town"], mats=MATS,
                  trim=None, quiet={"encounterChance": CHANCE, "encounters": COAST_TABLE,
                         "battleBackgrounds": {"default": "waterfall"}},
                  script="water/waterfall.py", legend="", music="dungeon", extra=extra))


if __name__ == "__main__":
    main()
