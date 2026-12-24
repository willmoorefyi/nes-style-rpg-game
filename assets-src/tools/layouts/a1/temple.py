"""The Temple of Fiends (pass S1, docs/STEPS_ORIG_PLAN.md 5.4; S0) -> assets-src/maps/temple-of-fiends.yaml.

  python3 -I assets-src/tools/layouts/a1/temple.py && python3 -I assets-src/tools/build_map.py temple-of-fiends

The original's shape in our own words, at the original's size (table 4.2: at least 473 walkable cells, 5+ chests, entrance to Garland
2-14 steps, the full clear 156-212): a corridor from the south door into a ring of galleries round the altar room,
Garland in the altar room's doorway with the princess behind him, chest rooms at the four corners. The hour keeper's
corner (the time gate to the past, PST) is a one-cell niche in the altar room's north wall.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from classic.classic_floor import ClassicFloor  # noqa: E402
from common import Room  # noqa: E402

W, H = 44, 38
DOOR = (21, 22)                       # the south door cells, row H - 1
GARLAND = (21, 25)                    # the doorway row 25, x 20-23
GATE = (17, 18)                       # the time gate cell under the keeper's niche (17, 17)
NECK = [(20, y) for y in (26, 27, 28)] + [(x, y) for x in (22, 23) for y in (26, 27, 28)]   # classic pass E (CS-L30x)
GARLAND_MSG = "Garland: I, Garland, will knock you all down!"
TABLE = [{"groups": [{"id": "skeleton", "min": 1, "max": 3}], "weight": 4},
         {"groups": [{"id": "skeleton", "min": 1, "max": 2}, {"id": "gr_imp", "min": 1, "max": 2}], "weight": 3},
         {"groups": [{"id": "gr_imp", "min": 2, "max": 3}], "weight": 2},
         {"groups": [{"id": "skeleton", "min": 2, "max": 3}], "weight": 1}]
CHESTS = [("chest_potion", "potion", "CHEST_TOF_POTION", "a Potion", 3, 4),
          ("chest_cabin", "cabin", "CHEST_TOF_CABIN", "a Cabin", 8, 4),
          ("chest_antidote", "antidote", "CHEST_TOF_ANTIDOTE", "an Antidote", 35, 4),
          ("chest_heal", "potion", "CHEST_TOF_HEAL", "a Potion", 40, 4),
          ("chest_cap", "cap", "CHEST_TOF_CAP", "a Cap", 1, 20),
          ("chest_rapier", "rapier", "CHEST_TOF_RAPIER", "a Rapier", 42, 20),
          # pass CG-2: the original's Mystic Key room (the Were and Rune swords), a locked treasury off the north gallery
          ("chest_were_sword", "were_sword", "CHEST_TOF_WERE_SWORD", "a Were Sword", 13, 9),
          ("chest_rune_sword", "rune_sword", "CHEST_TOF_RUNE_SWORD", "a Rune Sword", 16, 9)]


def carve(r: Room) -> None:
    g = r.g
    for x0, y0, x1, y1 in ((2, 3, 9, 9), (34, 3, 41, 9),          # the north-west and north-east chest rooms
                           (7, 10, 8, 12), (35, 10, 36, 12),        # their doors down to the north gallery
                           (6, 13, 37, 15),                         # the north gallery
                           (6, 13, 10, 31), (33, 13, 37, 31),       # the west and east wings
                           (6, 29, 37, 31),                         # the south gallery
                           (1, 20, 3, 27), (4, 23, 5, 24),          # the south-west chest room and its door
                           (40, 20, 42, 27), (38, 23, 39, 24),      # the south-east chest room and its door
                           (16, 18, 27, 24),                        # the altar room
                           (20, 25, 23, 28),                        # its doorway passage (Garland's row 25)
                           (DOOR[0], 32, DOOR[1], H - 1)):          # the entry corridor to the south door
        g.carve(x0, y0, x1, y1, "-")
    # the locked treasury (pass CG-2), since classic pass E (CS-L301) a vault three rows deep up a short passage: a
    # one-row room under the gallery's wall left no room for a topped wall, and its growth cut the gallery in two
    g.carve(13, 7, 16, 9, "-")
    g.carve(14, 10, 14, 12, "-")                                    # ... the passage and its barred door (14, 12)
    g.carve(GATE[0], GATE[1] - 1, GATE[0], GATE[1] - 1, "-")        # the keeper's niche
    for y in range(19, H):                                          # the causeway: door -> altar
        g.carve(20, y, 23, y, "_") if 25 <= y <= 31 else None
        g.carve(DOOR[0], y, DOOR[1], y, "_") if y >= 32 else None
    g.carve(20, 19, 23, 24, "_")
    for x, y in ((8, 17), (9, 18), (35, 26), (34, 27), (12, 30), (13, 30), (30, 14), (31, 14), (3, 7), (39, 8),
                 (25, 23), (18, 22), (2, 25), (41, 22), (7, 22), (36, 18), (14, 31), (15, 31), (28, 30), (29, 31),
                 (7, 6), (6, 7), (37, 4), (36, 3), (9, 14), (10, 15), (34, 15), (33, 21), (7, 28), (36, 30),
                 (24, 13), (25, 14), (18, 15), (3, 23), (40, 25), (5, 4)):
        g.set(x, y, "%")
    for x, y in NECK:                                               # classic pass E: Garland's neck, single file
        g.set(x, y, "W")
    g.faces(2)


def dress(r: ClassicFloor) -> None:
    """The ruin's props (rule 7). Each answers with its kind's shared line (site_props.d/classic_e.json), the altar,
    the statues and the fallen pillar with their own (`looks`)."""
    r.deco([["altar_l", "altar_r"]], 21, 19)
    for x in (19, 24):
        r.deco([["brazier"]], x, 19)
    for x in (17, 26):
        r.deco([["fiend_statue_top"], ["fiend_statue_bottom"]], x, 20)
    for x, y in ((12, 13), (31, 13), (12, 29), (31, 29)):
        r.deco([["tpillar_top"], ["tpillar_bottom"]], x, y)
    for x, y in ((16, 29), (27, 29)):
        r.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], x, y, collide="alpha")
    r.deco([["fallen_l", "fallen_r"]], 7, 25)
    r.prop("time_ring", GATE[0], GATE[1], block=False)  # the time gate drawn (rule 21, CS-L317): a worn gold ring
    for x, y in ((5, 8), (37, 5), (9, 30)):
        r.deco([["skulls"]], x, y, block=False)
    for x in (2, 41):
        r.deco([["brazier"]], x, 26)


def looks(r: ClassicFloor) -> None:
    """The temple's own lines (rule 6: the altar, the statues, the fallen pillar and the neck say something of their
    own; every other prop takes its kind's line)."""
    altar = ("The altar is black with old smoke. Fresh scratches run across it, where something heavy was dragged.",
             "A strand of pale gold hair is caught on its edge.")
    r.look(21, 19, *altar)
    r.look(22, 19, *altar)
    r.look(17, 21, "A fiend squats on a block, wings folded, one claw on its knee. Its eyes are cut to follow you.",
           "On the block, in a script no one in Cornelia can read, the same word over and over.")
    r.look(26, 21, "The second fiend leans the other way, as if the two of them were whispering across the altar.",
           "Its tongue has been broken off, long ago.")
    r.look(7, 25, "A column lies where it fell, broken into drums. Moss has grown along its length.",
           "Whatever brought it down came from inside the temple.")
    r.look(21, 28, "Rubble has narrowed the way to the altar room to a single gap, the old flagstones worn into a "
           "path by many feet.", "Someone has walked here often, and lately.")
    r.look(GATE[0], GATE[1], "A ring of worn gold is set into the floor under the old man's niche, marked round with "
           "the hours.", "The air above it hums, like a lute string just plucked.")      # L27: the time gate's cue


def people(r: ClassicFloor) -> None:
    for cid, item, flag, name, x, y in CHESTS:
        r.npcs.append({"chestFlag": flag, "chestItem": item, "dialog": [f"You found {name}!"], "id": cid,
                       "sprite": "chest", "x": x, "y": y})
    # B1: Garland stands in the doorway row; with the three trigger cells beside him the altar room's whole 4-wide cut
    # is closed, so no path reaches the princess without the fight
    r.npcs += [
        {"id": "garland", "sprite": "garland_npc", "x": GARLAND[0], "y": GARLAND[1], "hideIf": "GARLAND_DEFEATED",
         "dialog": ["Garland: You dare follow me here?", "No one will take the princess from me!"]},
        {"id": "captive_princess", "sprite": "princess", "x": 25, "y": 21, "hideIf": "PRINCESS_RESCUED",
         "dialog": ["Please... help me! Garland has gone mad!"]},
        # PST (WORLD 4.8, S29): the time gate; the keeper stands in the niche once the earth crystal is lit, and the
        # niche's one walkable neighbour is the gate cell (the lute and the four crystal flags) and the stair down
        {"id": "hour_keeper", "sprite": "old_man", "tint": "#b9c6d6", "x": GATE[0], "y": GATE[1] - 1,
         "showIf": "EARTH_CRYSTAL_LIT",
         "dialog": [{"condition": "TIME_GATE_OPEN", "text": [
             "The keeper's outline is fainter than before. 'The stair will hold while the four lights burn. Go down when you are ready.'"]},
             {"text": ["A grey old man stands in the corner as if he had always stood there, though no dust has settled on him.",
                       "Keeper: I tended this house before it was a ruin. Your song, and the light of the four crystals, can wind it back to the day I left."]}],
         "cutscene": {"id": "pst_time_gate", "onceFlag": "TIME_GATE_OPEN"}},
    ]
    r.transitions += [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "temple"} for x in DOOR]
    r.transitions.append({"x": GATE[0], "y": GATE[1], "targetMap": "past-temple-1", "targetEntrance": "arrival",
                          "requiredFlags": ["TIME_GATE_OPEN"]})


def encounters_and_gates(r: ClassicFloor) -> None:
    r.encounters_ += [{"enemyIds": ["garland"], "flag": "GARLAND_DEFEATED", "isBoss": True, "message": GARLAND_MSG,
                       "preBattleMusic": "tension",
                       "postVictoryCutscene": "garland_defeated", "x": x, "y": GARLAND[1],
                       **({"npc": "garland"} if x == 22 else {})} for x in (20, 22, 23)]
    gate = {"x": GATE[0], "y": GATE[1], "requiredItem": "lute",
            "requiredFlags": ["EARTH_CRYSTAL_LIT", "FIRE_CRYSTAL_LIT", "WATER_CRYSTAL_LIT", "WIND_CRYSTAL_LIT"],
            "permanent": False, "message": [
                {"condition": "EARTH_CRYSTAL_LIT", "text": [
                    "The old man in the corner shakes his head. 'Not while any of the four lights is dark, and not without the princess's song.'"]},
                {"text": ["The air in this corner is cold and still, and the floor stones are worn into a shallow ring."]}]}
    # pass CG-2: the treasury's barred door, the original's Mystic Key room
    r.gates += [gate, Room.door_gate(14, 12, "A door of black iron bars the treasury. Its lock is of curious, unrusted make.")]


# PT3-R1 (docs/PLAYTEST_PT3_PLAN.md R1 table, L1 and U1-U4): the original's door rooms, on the rooms the carve already has
ROOMS = [("treasury", [(13, 7, 16, 9), (14, 10, 14, 11)], [(14, 12)]),                # L1: the Mystic Key room (its gate above)
         ("north_west", [(2, 3, 9, 9)], [(7, 10), (8, 10)]),          # U1-U4: the four corner chest rooms
         ("north_east", [(34, 3, 41, 9)], [(35, 10), (36, 10)]),
         ("west", [(1, 20, 3, 27)], [(4, 23), (4, 24)]),
         ("east", [(40, 20, 42, 27)], [(39, 23), (39, 24)])]


# TF-2's opt-in (map_checks contrast), restored on the ClassicFloor set: the ruin's ceiling `W` must read apart from
# the floor `-` it borders. Pass S1's entries (W/- and W/_ at 0.2) were tuned for the shaded slab; on the fiend_ruin
# set the ceiling is 0.085 of luma off the floor and 0.025 off the path `_` (its ground2), while the old one-slab
# material list (build_map's selftest) is 0.007 off. So one entry, W/- at 0.06: it passes the set and fails one texture.
CONTRAST = [{"a": "W", "b": "-", "min": 0.06}]


def build() -> Path:
    r = ClassicFloor("temple-of-fiends", "Temple of Fiends", W, H, script="a1/temple.py", place="fiend_ruin",
                     exit_to=("overworld", "temple"), pack="clfiend")
    carve(r)
    dress(r)
    people(r)
    encounters_and_gates(r)
    looks(r)
    for rid, rects, doors in ROOMS:
        r.room(rid, rects, doors)
    r.keep([(DOOR[0], y) for y in range(26, H)] + [(21, y) for y in range(25, 29)])   # the story route stays open
    ent = {"entry": [DOOR[0], H - 2], "time_gate": [GATE[0], GATE[1] + 1], "garland_front": [GARLAND[0], GARLAND[1] + 1]}
    return r.write_classic("Temple of Fiends (pass S1: the original's shape and size, docs/STEPS_ORIG_PLAN.md 5.4; classic pass "
                           "E: the ruin on the site construction path).", ent, chance=8, table=TABLE, backdrop="temple",
                           extra={"canSave": False, "contrast": CONTRAST})


if __name__ == "__main__":
    print(build())
