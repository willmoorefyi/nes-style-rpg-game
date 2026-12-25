"""Ice Cavern B3, the eye's vault (docs/WORLD_PLAN.md 4.4, stage S16; FIR-D2; playtest fix 4) ->
assets-src/maps/ice-cavern-b3.yaml.

  python3 -I assets-src/tools/layouts/fire/ice_b3.py && python3 -I assets-src/tools/build_map.py ice-cavern-b3

The stair from B2's hidden hall comes down in the far south-west; the rime steps wind up from its landing to the hub
where two ways part (pass S1-4c: the original's length). Two ways lead to the vault in the north-east: north up the gallery of
the frozen watchers (figures frozen inside a row of ice columns) and east along its upper passage; or east along the
long south gut to the sump hall, then north up the rime stair. Between them lies the mirror pool, joined to both. The
vault holds the floating stone on its plinth; stepping into the gate before it wakes the eye, its warden and two rime-seers
(`[evil_eye, ice_gigas, dark_wizard x2]`, postVictoryCutscene `fir_evil_eye_falls`, which gives the levistone), and the
plinth stands empty after (a patch on EVIL_EYE_DEFEATED). Playtest fix 4 (CS-L191): two sealed pockets, cut off from
the rest of the floor, catch whoever falls through B2's thin ice (west of B2's x 22 the west pocket under the landing,
east of it the east pocket under the sump hall); each holds a chest and a stair back up to B2's arrival. The whole
floor is the boss approach (`canSave: false`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ice_b1 import NOTE  # noqa: E402
from ice_common import DONE, WALL, Floor, chest, ice, place  # noqa: E402

W, H = 40, 50
STONE = (33, 4)                          # the eye's gate: stepping into it wakes the eye (a step trigger, CS-L341)
PLINTH = (35, 3)                         # the levistone's plinth (its top cell), in the niche behind the gate
WARD = [(33, 2), (33, 3)]                # the frozen stalks over the gate (the gate's face), gone with the eye
GUARD = ["evil_eye", "ice_gigas", "dark_wizard", "dark_wizard"]


def build() -> Floor:
    f = Floor("ice-cavern-b3", "Ice Cavern B3", W, H, "fire/ice_b3.py")
    g = f.g
    g.rect(2, 38, 10, 41, "-")           # the landing (the stair from B2)
    # pass S1 (S1-4c): the original's length; the rime steps wind up from the landing to the old ice-cutters' hub
    g.rect(11, 39, 22, 40, "-")
    g.rect(21, 34, 22, 38, "-")
    g.rect(13, 34, 22, 35, "-")
    g.rect(11, 30, 12, 35, "-")
    g.rect(2, 26, 12, 29, "-")           # the hub, where the two ways part
    g.rect(5, 10, 7, 25, "-")            # the gallery of the frozen watchers, south to north
    g.rect(2, 3, 13, 9, "+")             # its north hall, glazed with sheet ice
    g.rect(14, 5, 25, 6, "-")            # the upper passage east to the vault
    g.rect(13, 27, 31, 28, "-")          # the long south gut
    g.rect(20, 29, 20, 30, "_")          # a drain off the gut (a dead end)
    g.rect(32, 22, 37, 29, "-")          # the sump hall
    g.rect(34, 26, 36, 28, "≈")          # its sump
    g.rect(34, 11, 35, 21, "-")          # the rime stair, north to the vault's door
    g.rect(15, 13, 27, 20, "+")          # the mirror pool's chamber
    g.rect(18, 15, 24, 18, "≈")          # the mirror pool
    g.rect(7, 16, 14, 17, "-")           # gallery <-> mirror chamber
    g.rect(28, 17, 33, 18, "-")          # mirror chamber <-> rime stair
    g.rect(26, 3, 32, 10, "-")           # the eye's vault
    g.rect(33, 8, 37, 10, "-")
    g.rect(29, 3, 32, 6, "+")            # its glazed dais
    # tranche C (CS-L260): the eye's gate (33, 4) is a 1-cell mouth in the dais's east wall, met single file from the
    # dais (rule 37); the plinth stands in the niche behind it, reached only through the gate once the eye is dead
    g.rect(33, 4, 33, 4, "+")            # the eye's gate
    g.rect(34, 3, 35, 4, "+")            # the plinth's niche behind it
    g.rect(38, 8, 38, 8, "-")            # a niche in the vault's east wall (a dead end; frost floor, FX-D P3-04)
    g.rect(2, 45, 9, 47, "-")            # the west pocket (B2's west thin ice drops here)
    g.rect(27, 34, 36, 38, "-")          # the east pocket (B2's east thin ice)
    g.faces(2)
    f.stairs_up(4, 36, "ice-cavern-b2", "down")              # back up to B2's hidden hall
    f.stairs_up(3, 43, "ice-cavern-b2", "arrival")           # the west pocket's only way out, back up
    f.stairs_up(30, 32, "ice-cavern-b2", "arrival")          # the east pocket's
    for y in (11, 14, 20, 23):           # the watchers stand along the gallery's east side
        f.column(7, y, watcher=True)
    for x, y in ((28, 3), (28, 7)):
        f.column(x, y)
    f.prop("plinth_stone", PLINTH[0], PLINTH[1], 1, 2)      # the plinth in its niche, behind the eye's gate
    f.patch("fir_d2_plinth", DONE, [PLINTH, (PLINTH[0], PLINTH[1] + 1)], ground="+", terrain=WALL,
            objects=[{"type": "deco", "parts": ice("plinth_empty", 1, 2), "x": PLINTH[0], "y": PLINTH[1]}])
    f.prop("fallen_plates", 8, 45)       # where the falls land (rule 21: a drop leaves its mark)
    f.prop("fallen_plates", 34, 35)
    f.prop("fallen_plates", 6, 47)
    f.prop("snow_drift", 3, 3)
    f.prop("frozen_bones", 27, 38, 2, 1)
    place(f, "bone_pile", 4, 27)
    place(f, "ice_spire", 17, 33)
    place(f, "frozen_knight", 9, 25)
    place(f, "ice_shards", 33, 24)
    f.npcs += [
        chest("b3_cleft", "opal_helm", "an Opal Helm", 2, 3),
        chest("b3_drain", "phoenix_down", "a Phoenix Down", 20, 30),
        chest("b3_niche_gauntlet", "silver_gauntlet", "a Silver Gauntlet", 38, 8),
        # pass CG-2 (C8, D-CG6): the original's Ice Cave B3 Ice Armor, "guarded by Frost Dragons": a monster-in-a-box
        {**chest("b3_landing_armor", "ice_armor", "Ice Armor", 10, 41), "guard": ["white_dragon"]},
        # CS-L191: the two pocket chests (ids kept from B1, where the pockets were before)
        chest("b1_pocket", "cabin", "a Cabin", 9, 47),
        chest("b1_pocket_east_shield", "ice_shield", "an Ice Shield", 36, 38),   # pass CG-2 (C7): the original's Ice Cave
    ]
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U17): the original's door rooms, unlocked
    f.room("landing_room", [(2, 38, 10, 41)], [(11, 39), (11, 40)])
    # classic playtest fix (CS-L341): the mouth is a tile monster attack, as the original's: stepping into it starts the eye's
    # fight (no NPC to talk to); once EVIL_EYE_DEFEATED is set the cell is plain floor and the stalks are gone
    f.encounters_.append({"x": STONE[0], "y": STONE[1], "enemyIds": list(GUARD), "flag": DONE,
                          "isBoss": True, "postVictoryCutscene": "fir_evil_eye_falls",
                          "message": "As you step between the stalks, they twitch, and the hall groans. Out of the "
                                     "vault's dark roof sinks a great eye ringed with stalks, and the frost giant who "
                                     "keeps it steps out of the wall."})
    return f


def main() -> None:
    f = build()
    f.prop("icicles", WARD[0][0], WARD[0][1], 1, 2, on_wall=True)     # the eye's stalks over its gate
    f.patch("fir_d2_ward", DONE, WARD, ground="F")                     # ... gone once it falls (rule 2)
    f.prop("icicles", 31, 1, 1, 2, on_wall=True)
    f.prop("frozen_fall", 19, 11, 2, 2, on_wall=True)
    for y in (12, 15, 21, 24):
        f.look(7, y, "Figures stand inside the ice of the column, arms raised as if to shield their eyes.",
               "Their own eyes are open.")
    f.inspect.append({"x": WARD[1][0], "y": WARD[1][1], "text": [      # the stalks answer from the dais (CS-L341)
        {"condition": DONE, "text": ["Wet stone where the frozen stalks hung. The niche beyond stands open."]},
        {"text": ["Frozen stalks thick as wrists hang over the niche's mouth like lashes over a shut eye.",
                  "Beyond them, on a plinth, a grey stone the size of a fist turns slowly above the ice, though no air "
                  "moves."]}]})
    f.inspect.append({"x": PLINTH[0], "y": PLINTH[1] + 1, "text": [
        {"condition": DONE, "text": ["An empty plinth of dark stone. The frost on it has gone dull and wet."]},
        {"text": ["A plinth of dark stone, rimed with frost. Something above it turns slowly in the cold."]}]})
    f.look(8, 45, "Broken plates of thin ice, still wet.", "You came down with them.")
    f.look(34, 35, "Broken plates of thin ice, still wet.", "You came down with them.")
    print(f.write_ice("b3", "Ice Cavern B3: the eye's vault lies north-east of the landing; two ways lead there; two "
                            "sealed pockets catch the falls from B2.\n" + NOTE,
                      {"arrival": [4, 39], "boss": [33, 8], "pocket_w": [7, 46], "pocket_e": [33, 36]},
                      extra={"canSave": False}, roots=["pocket_w", "pocket_e"]))


if __name__ == "__main__":
    main()
