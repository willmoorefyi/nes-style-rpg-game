"""The Shadow Glen (docs/CLASSIC_SITES_PLAN.md 7.1 site 13, cs13; band B5) -> assets-src/maps/fir-shadow-glen.yaml.

  python3 -I assets-src/tools/layouts/fire/shadow_glen.py && python3 -I assets-src/tools/build_map.py fir-shadow-glen

The ravine out of the Mistwood's last glade comes down at the glen's south gate (design sheet
~/temp/ff-game/cs4/design/site_13.md 4). The hidden village of the ninja guild: the gate, four shuttered houses, the
open storehouse, the koi pool with its stepping stones to the islet, the gate shrine; the dojo stands on the north
terrace above a wall, and the one stair up through it is held by Mistfang, the weretiger that made the dojo's court
its den. Two ninjas who stayed keep watch by the houses.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import GLEN, SiteFloor, chest, cs4, place, table_lines  # noqa: E402

N, BAND = 13, "B5"
NOTE = ("Concept: the ninja guild's hidden village in a ravine below the Mistwood, its people fled to the cliffs from "
        "a weretiger that came down the ravine.\n"
        "Distinct: a dark gate at the ravine's foot; shuttered houses under the cliff; a koi pool with stepping stones "
        "to its islet; the storehouse left open; the dojo on its terrace over a wall, one stair up.\n"
        "Topology: the ravine path -> the gate -> the village (storehouse, the pool's islet, the gate shrine) -> the "
        "terrace stair (Mistfang) -> the dojo's court (the boss chest, the guild's anchor).")
W, H = 44, 34
BOSS = (21, 13)
POOL = (10, 19, 17, 26)
STONES = [(17, 23), (16, 23), (15, 23)]
BEATEN = "CS13_BOSS"


def ninja(nid: str, x: int, y: int, before: list[str], after: list[str]) -> dict:
    return {"id": f"cs13_{nid}", "sprite": "ninja", "x": x, "y": y,
            "dialog": [{"condition": BEATEN, "text": after}, {"text": before}]}


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-shadow-glen", "The Shadow Glen", W, H, script="fire/shadow_glen.py", place="glen",
                  exit_to=("overworld", "fir_mistwood"))
    g = f.g
    g.carve(3, 5, 40, 11, "-")                                 # the dojo's terrace
    g.carve(BOSS[0], 12, BOSS[0], 14, "-")                     # the one stair up through the terrace wall
    g.carve(3, 15, 40, 29, "-")                                # the village
    g.carve(21, 30, 22, H - 1, "-")                            # the ravine path
    g.carve(21, 15, 22, 29, "_")                               # the lane from the gate to the stair
    g.carve(20, 8, 23, 11, "_")                                # the dojo's court
    g.carve(*POOL, "≈")                                        # the koi pool
    g.carve(13, 22, 14, 23, "-")                               # its islet
    for x, y in STONES:
        g.set(x, y, "-")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": "fir-mistwood", "targetEntrance": "from_glen"}
                      for x in (21, 22)]
    for x in (21, 22):                                          # the ravine back up into the Mistwood's mist (L27)
        for y in (H - 2, H - 1):
            f.deco(cs4("mist_bank"), x, y, block=False)
    f.deco(cs4("glen_gate", 3, 2), 20, 28, collide="alpha", walk_cells=[[1, 0], [1, 1]], behind_rows=0)   # its middle column the way through
    f.look(23, 29, "A gate of black wood, no wider than one walker. A crest is cut on it: a shuriken in a cloud.",
           "\"Those who find the glen by the rhyme may enter. Those who come by the ravine are eaten.\"")
    # the houses under the cliffs, shuttered; the storehouse open
    for piece, x, y in (("glen_house_a", 4, 16), ("glen_house_b", 4, 23), ("glen_house_a", 36, 16),
                        ("glen_house_b", 36, 23)):
        # the west house under the cliff keeps its upper rows solid (the compiler's walk-behind settle): drawn whole
        f.deco(cs4(piece, 3, 3), x, y, **({"behind_rows": 0} if (x, y) == (4, 16) else {}))
    f.look(5, 18, "The house is shuttered from inside. No smoke.", "A child's straw sandal lies by the step.")
    f.look(37, 25, "The shutters are barred. Claw marks score them, high up.", "Nobody answers.")
    f.deco(cs4("glen_storehouse", 3, 2), 29, 16)
    f.look(30, 17, "The guild's storehouse. Its door hangs open; the shelves are bare but one.",
           "The guild left in a hurry.")
    # the koi pool's stepping stones and islet
    for x, y in STONES:
        f.deco(cs4("stepping_stone"), x, y, block=False)
    f.look(18, 21, "Koi drift under the dark water, white and red.", "Flat stones lead out to the islet.")
    place(f, "mushrooms_glow", 10, 27)
    f.deco(cs4("stone_lantern", 1, 2), 9, 22)                      # on the pool's west bank, across from the islet
    # the gate shrine, the terrace's dressing and the dojo
    f.deco(cs4("wayside_shrine", 1, 2), 25, 27)
    f.deco(cs4("bamboo_clump", 1, 2), 3, 15)
    f.deco(cs4("bamboo_clump", 1, 2), 40, 15)
    f.deco(cs4("bamboo_clump", 1, 2), 27, 23)
    f.deco(cs4("glen_dojo", 4, 3), 20, 5)
    f.look(24, 7, "The dojo. Its paper doors are torn through, the floor inside clawed to splinters.",
           "Tiger hair, grey as ash, clings to every splinter.")
    f.deco(cs4("training_dummy", 1, 2), 15, 7)
    f.deco(cs4("training_dummy", 1, 2), 28, 7)
    f.deco(cs4("weapon_rack", 2, 1), 9, 6)
    f.deco(cs4("stone_lantern", 1, 2), 18, 9)
    f.deco(cs4("stone_lantern", 1, 2), 25, 9)
    f.deco(cs4("spirit_crystal", 1, 2), 34, 6)
    f.look(22, 13, "Grey fur on the stair, and the smell of a big cat.", "Something waits at the top.")
    f.boss(*BOSS, ["mistfang", "werewolf", "werewolf"], "Mistfang slides out of the mist, grey stripes and white teeth!")
    f.npcs += [ninja("ninja_west", 8, 21,
                     ["A ninja drops from the eaves. \"Quiet. The tiger sleeps on the dojo stair.\"",
                      "\"It came down the ravine. The guild went up into the cliffs. We two stayed.\""],
                     ["\"The tiger is gone. The guild will come down from the cliffs.\"",
                      "\"Our thanks. The dojo is yours to walk.\"",
                      "\"We have cut you a trail: east out of the first glade, by our waymark. No rhyme needed.\""]),
               ninja("ninja_east", 34, 20,
                     ["\"The storehouse? Take what is left. Better you than the tiger.\""],
                     ["\"You beat Mistfang. The cliffs will hear of it by nightfall.\""]),
               chest(N, BAND, "storehouse", 31, 18), chest(N, BAND, "islet", 13, 22),
               chest(N, BAND, "gate_shrine", 26, 28, last=True), chest(N, BAND, "dojo", 32, 9, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [21, 31], "cs13_anchor_ninja_guild": [22, 10]}
    print(f.write_floor("The Shadow Glen: the hidden village of the ninja guild.\n" + NOTE, ents, table=GLEN,
                        roots=["cs13_anchor_ninja_guild"], backdrop="forest"))


if __name__ == "__main__":
    main()
