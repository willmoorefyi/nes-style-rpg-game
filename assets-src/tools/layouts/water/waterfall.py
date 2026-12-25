"""The waterfall cave (docs/WORLD_PLAN.md 4.6; WAT-O; pass S1-4e at the original's figures; classic pass tranche D,
docs/CLASSIC_SITES_PLAN.md "Classic pass tranche D", CS-L280..) -> assets-src/maps/waterfall-cave.yaml.

  python3 -I assets-src/tools/layouts/water/waterfall.py && python3 -I assets-src/tools/build_map.py waterfall-cave

One floor, 56x44, entered from the ledge behind the falls (overworld `wat_waterfall`, reached only by canoe). A wet
ramp climbs from the curtain into the curtain hall, which runs west under the falls to a stair-cut; the drip gallery
above it runs back east, cut by two tide pools, to the cleft that climbs to the spray hall, where a channel of falls
water pours down the north wall and cuts the floor in two, and one footbridge crosses it. At the spray hall's west end
a passage climbs to the vault where the automaton keeps the cube (S21: `giftItem: cube`, `giftFlag: CUBE_GIVEN`, then
the cutscene `wat_cube_given`, the lore of its twin). Seven chests stand in nooks of the halls' walls, each beside the
way on. Battles at the original's 8/256 (pass S1, D-S2), the Onrac coast's roster (`wat_isles`, no new enemy).

Classic pass D (CS-L280): a `ClassicFloor` of place type `waterfall_cave` (the matched set `clt_waterfall_cave_*`:
`-` wet rock, `+` fern moss, `≈` falls water) with the waterfall pack's props (`gen/approved/town/wfc_props`, cells
`wfc_<piece>_<r>_<c>`, gen/cld_art_cut.py): the falls pour from the north wall into the channel (CS-L283), the
footbridge is drawn, every wall a wall top over a 2-row face.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.tranche_d import DFloor  # noqa: E402
from props_ar import place  # noqa: E402
from water.world_water_zones import COAST_TABLE  # noqa: E402  (pass S1: the Onrac coast's roster, the original's battles)

MAP, W, H = "waterfall-cave", 56, 44
GAP = (48, 49)                                   # the exit on the bottom row, back to the ledge
CHANCE = 8                                       # pass S1 (S1-4e): the original's dungeon chance, 8/256 (D-S2)
CHANNEL = (30, 31)                               # the channel of falls water across the spray hall
# classic playtest fix (CS-L343): the vault's guardians rise in the passage up from the spray hall, now one cell wide,
# so every way to the automaton steps on GUARD_AT (a tile attack, once by its flag; no Run: isBoss)
GUARD_AT = (4, 8)
GUARD = {"x": GUARD_AT[0], "y": GUARD_AT[1], "enemyIds": ["dragon_zombie", "dragon_zombie", "dragon_zombie",
                                                            "king_mummy", "king_mummy"],
         "flag": "WATERFALL_GUARD_DEFEATED", "isBoss": True,
         "message": "The spray in the passage thickens and goes cold. Out of it climb the vault's old wardens: the bones "
                    "of three drakes the sky folk bound to this door, and two gold-masked kings wrapped for the grave."}
HEADER = """Concept: a sanctum hidden behind the falls, where an automaton of old make has stood watch over a humming cube
  for centuries; the falls' water pours down the spray hall's north wall into a cut channel and the spray drips off
  every wall.
Distinct: three long halls stacked behind the curtain of the falls, each turning back on the one below; a falls-fed
  channel splitting the spray hall, crossed by one footbridge; tide pools in the drip gallery; the automaton's
  workbench and a worn statue whose plinth shows its twin.
Topology: one floor, no stairs: entry ramp -> curtain hall (west) -> stair-cut -> drip gallery (east) -> cleft ->
  spray hall (west, over the footbridge) -> passage (its wardens' fight, CS-L343) -> the vault (the automaton). Seven
  chests in wall nooks beside the way. No boss."""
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


class Floor(DFloor):
    """The waterfall cave: a ClassicFloor of place type `waterfall_cave` with the `wfc` prop pack."""

    def __init__(self):
        super().__init__(MAP, "Waterfall Cave", W, H, script="water/waterfall.py", place="waterfall_cave",
                         exit_to=("overworld", "wat_waterfall"), pack="wfc")


def build() -> Floor:
    f = Floor()
    g = f.g
    g.carve(GAP[0], H - 1, GAP[1], H - 1)        # the curtain gap
    g.carve(46, 37, 51, 42)                      # the wet ramp
    g.carve(4, 32, 51, 36)                       # the curtain hall (west)
    g.carve(4, 28, 8, 31)                        # the stair-cut up to the drip gallery
    g.carve(4, 22, 50, 27)                       # the drip gallery (east) ...
    g.carve(15, 24, 17, 25, "≈")                 # ... and its two tide pools
    g.carve(33, 23, 35, 24, "≈")
    g.carve(46, 18, 50, 21)                      # the cleft up to the spray hall
    g.carve(4, 11, 50, 17)                       # the spray hall (west) ...
    g.carve(CHANNEL[0], 11, CHANNEL[1], 17, "≈")             # ... cut by the channel of falls water ...
    for x0, y0, x1, y1 in ((20, 22, 22, 23), (40, 32, 42, 33), (11, 11, 13, 12)):
        g.rect(x0, y0, x1, y1, "W")              # rock shoulders jutting from the north walls
    g.carve(4, 6, 4, 10)                         # the passage up from the spray hall (one cell wide, CS-L343) ...
    g.carve(4, 4, 7, 5)                          # ... and in at the vault's west door
    g.carve(8, 3, 21, 7)                         # the vault
    g.rect(9, 4, 20, 6, "+")                     # its floor of fern moss, kept by the spray
    g.rect(5, 34, 11, 36, "+")                   # moss under the curtain hall's west drips
    g.rect(37, 24, 45, 27, "+")                  # and the drip gallery's east end
    for x, y in ((26, 31), (36, 37), (12, 28), (40, 21), (44, 18), (36, 10), (41, 21)):
        g.carve(x, y, x, y)                      # the chest nooks in the halls' walls (41, 21: pass CG-2, the Ribbon)
    g.faces(2)
    f.npcs.append(dict(AUTOMATON))
    f.npcs += [
        chest("curtain", "hi_potion", "a Hi-Potion", 26, 31),
        chest("pool", "phoenix_down", "a Phoenix Down", 36, 37),
        chest("west", "ether", "an Ether", 12, 28),
        chest("drip", "cabin", "a Cabin", 40, 21),
        chest("east_knife", "rune_knife", "a Rune Knife", 44, 18),
        chest("spray", "hi_potion", "a Hi-Potion", 36, 10),
        chest("drip_ribbon", "ribbon", "a Ribbon", 41, 21),   # pass CG-2: the original's Waterfall Ribbon
    ]
    f.transitions += [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "wat_waterfall"} for x in GAP]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U18): the original's door rooms, unlocked
    f.room("vault", [(8, 3, 21, 7)], [(7, 4), (7, 5)])
    f.encounters_.append(dict(GUARD))
    return f


def dress(f: Floor) -> None:
    """The cave's props (CS-L281, CS-L283): the vault's workshop, the falls and the drips, the halls' leavings."""
    f.put("workbench", 9, 5, 2, 1)              # the automaton's workbench
    f.put("gear_heap", 11, 5)
    f.put("brass_lamp", 18, 3, 1, 2)
    f.put("brass_lamp", 21, 3, 1, 2)
    f.put("automaton_statue", 12, 2, 1, 2)      # the worn likeness (its plinth on the vault floor)
    f.put("clay_jar", 20, 6)
    f.put("falls", CHANNEL[0], 9, 2, 2)       # the falls pour from the north wall into the channel
    # CS-L283: the plank footbridge over the channel, off the falls' foot: laid on the water (its gaps show it), walked
    # on both rows, drawn under the party, no shimmer over its planks
    f.put("footbridge", CHANNEL[0], 14, 2, 2, on_water=True, walkable_rows=[0, 1], above_rows=0)
    for x, y in ((44, 9), (16, 20), (30, 30), (8, 1)):
        f.put("fern_wall", x, y, 1, 2)       # ferns and moss down the wet walls
    for x, y in ((24, 20), (47, 30), (14, 30)):
        f.put("falls_thin", x, y, 1, 2)      # drips and trickles down the faces
    for x, y in ((16, 13), (25, 26), (44, 34), (48, 12)):
        f.put("dripstone", x, y, 1, 2)          # wet limestone columns
    for x, y in ((6, 35), (49, 26), (24, 16), (51, 32)):
        f.put("clay_jar", x, y)                 # the sky folk's water jars
    f.put("gear_heap", 39, 16)
    place(f, "kelp", 32, 23)                     # AR dressing (was props_ar_dress/waterfall.py), moved into the script
    place(f, "wall_torch", 24, 9)
    place(f, "robot_husk", 8, 15)
    place(f, "barrel_tipped", 20, 4)
    place(f, "skull", 16, 15)


def main() -> None:
    f = build()
    dress(f)
    f.look(12, 3, *CARVING)
    f.look(CHANNEL[0] - 1, 11, "The falls pour out of a cleft high in the wall and roar down into the cut channel.",
           "The spray is cold. Through it, the far side of the hall flickers like a picture under water.")
    f.look(10, 5, "The automaton's workbench: gears, springs and a lens on a brass arm.",
           "Every tool is laid out in order, oiled, waiting for a hand that has not come in a thousand years.")
    f.keep([(4, y) for y in range(6, 11)] + [(x, y) for x in range(46, 51) for y in range(18, 22)]
           + [(x, y) for x in range(4, 9) for y in range(28, 32)])
    print(f.write_classic(HEADER, {"arrival": [GAP[0], H - 2]}, chance=CHANCE, table=COAST_TABLE,
                          backdrop="waterfall", extra={"canSave": True, "no_static_chokepoints": True}))


if __name__ == "__main__":
    main()
