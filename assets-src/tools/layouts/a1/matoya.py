"""Matoya's cave (docs/WORLD_PLAN.md 4.1, S3 and S7; A1-O): one floor inside the hillock of the north-west grove.

  python3 -I assets-src/tools/layouts/a1/matoya.py && python3 -I assets-src/tools/build_map.py matoya-cave

Matoya needs `crystal_eye`: talking to her while it is held plays `a1_matoya_sight` (it takes the eye, gives the
herb and sets A1_O_HERB_GIVEN). Her lines differ before, while the eye is held (`item:crystal_eye`) and after. Three
enchanted brooms wander the floor and change their tune once she sees again.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402

EXIT = ("overworld", "a1_matoya")                  # pass S1: the original has no battles in Matoya's cave (chance 0)
NOTE = """Concept: a witch's burrow scooped out of a mossy hillock: one lopsided chamber round a hearth, jars to the roof, a bed in a bay.
Distinct: a lit hearth between two torches as the room's heart, with a nook dug in under its wall; a sleeping bay off the east side with her bed; a lopsided, stepped chamber with two side bays instead of a square room
Topology: one floor; the door passage opens into the chamber, a north nook, a west bay and an east sleeping bay"""
SEEN = "A1_O_HERB_GIVEN"
EYE = "item:crystal_eye"
W, H = 26, 22
OX = 4                                   # pass S1: the chamber sits 4 cells east, a store and a tunnel added
DOOR_X = 16                              # the tunnel's mouth in the hill (the original: story 16-28, clear 28-40)


def matoya_lines() -> list[dict]:
    return [
        {"condition": SEEN, "text": [
            "Matoya: I can count the cobwebs again, and I don't care for the number.",
            "The prince of the elves sleeps under a curse in his own castle, south across the water. That herb will wake him.",
            "Off with you! And if you pass a well-mannered broom on your travels, send it my way."]},
        {"condition": EYE, "text": [
            "Matoya: Wait. Wait! Something in your pack is humming at me. I know that hum.",
            "That's mine. That is MY eye. Where did you... no, never mind where. Hand it over."]},
        {"text": [
            "Matoya: Who's there? Speak up, I'm half blind... no, wholly blind, since that thief took my eye.",
            "A crystal, round as a plum. I see through it, you understand, not with it. Without it I'm a mole in a bonnet.",
            "The thief wore a crown and talked like a king. Kings! Find it, and I'll make it worth your while."]},
    ]


def broom(n: int, x: int, y: int, before: str, after: str) -> dict:
    return {"id": f"broom_{n}", "sprite": "broom", "x": x, "y": y, "wander": True,
            "dialog": [{"condition": SEEN, "text": [after]}, {"text": [before]}]}


def backwards(hint: str) -> str:
    """LANDMARKS (user ruling 2026-12-03): the original's broom that talks backwards. The hint is true of this game's world map
    (the torus of pass WR; the airship's grass-only landing, fieldRulesVehicles.ts), spelt from its last letter."""
    return f"The broom mutters: \"{hint[::-1]}\""


def build() -> ClassicFloor:
    f = ClassicFloor("matoya-cave", "Matoya's Cave", W, H, script="a1/matoya.py", place="cave_dwelling",
                     exit_to=EXIT, pack="dwell")
    g = f.g
    for x0, y0, x1, y1, ch in ((3, 4, 14, 10, "-"),    # the chamber
                               (6, 3, 11, 3, "-"),     # the north nook under the hearth wall
                               (2, 6, 2, 9, "-"),      # the west bay
                               (15, 5, 16, 8, "-"),    # the sleeping bay
                               (7, 7, 10, 8, "+"),     # her woven rug before the hearth
                               (8, 11, 9, 14, "-")):   # the chamber's door passage
        g.rect(x0 + OX, y0, x1 + OX, y1, ch)
    for x0, y0, x1, y1 in ((3, 14, 7, 20),                       # pass S1: a store bay off the tunnel (classic
                           (8, 15, 13, 16), (8, 15, 10, 20),     # pass: down to row 20); the tunnel west, then down
                           (8, 20, DOOR_X, 20), (14, 19, DOOR_X, 19)):   # and east under the hill to the mouth
        g.rect(x0, y0, x1, y1, "-")
    g.rect(DOOR_X, H - 1, DOOR_X, H - 1, "-")      # the crack in the hill
    g.faces(2)
    # the burrow's own things (classic pass A, CS-L22x): the dwelling pack (gen/approved/town/dwell_props), every one
    # a witch's home-made piece instead of the town house's furniture it replaced
    f.prop("rush_light", 10, 1, 1, 2, on_wall=True)
    f.prop("herb_rack", 11, 1, 1, 2, on_wall=True)
    f.prop("hearth", 12, 1, 2, 2, on_wall=True)
    f.prop("jar_niche", 14, 1, 1, 2, on_wall=True)
    f.prop("rush_light", 15, 1, 1, 2, on_wall=True)
    f.prop("jar_niche", 7, 2, 1, 2, on_wall=True)    # each wall piece on a face reached only from below (rule 18)
    f.prop("book_niche", 8, 2, 1, 2, on_wall=True)
    f.prop("herb_rack", 17, 2, 1, 2, on_wall=True)
    f.prop("book_niche", 18, 2, 1, 2, on_wall=True)
    f.prop("jar_niche", 20, 3, 1, 2, on_wall=True)
    f.prop("cot", 20, 6, 1, 2)                   # her cot in the sleeping bay
    f.prop("stump_table", 15, 5)
    f.prop("orb_stand", 9, 4, 1, 2)              # the empty cradle of her crystal eye, under the book niche
    f.prop("cauldron", 16, 4)
    for x, y in ((17, 10), (18, 10), (8, 10), (3, 14), (3, 20)):
        f.prop("jars", x, y)
    f.prop("stump_table", 6, 9)
    for i, (item, name, x, y) in enumerate((("potion", "a Potion", 7, 14), ("antidote", "an Antidote", 7, 18),
                                            ("tent", "a Tent", 13, 16))):   # pass S1: the original's three chests, in the store
        f.npcs.append({"id": f"chest_matoya_{i + 1}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
                       "chestFlag": f"CHEST_A1_O_MATOYA_{i + 1}", "dialog": [f"You found {name}!"]})
    f.npcs.append({"id": "matoya", "sprite": "vendor_f", "tint": "#b59ad6", "x": 9 + OX, "y": 5, "dialog": matoya_lines(),
                   "requiredItem": "crystal_eye", "cutscene": {"id": "a1_matoya_sight", "onceFlag": SEEN}})
    f.npcs += [
        broom(1, 5 + OX, 8, "The broom sweeps a circle round your feet, then sweeps the circle again, a little smaller.",
              "The broom stands to attention. Somewhere in its bristles, it is very pleased."),
        broom(2, 12 + OX, 9, backwards("The world is round: sail or fly off any edge of the map and you come "
                                       "back on the far side."),
              backwards("The mistress sees again! Mind, the airship sets down on grass and nowhere else.")),
        broom(3, 15 + OX, 7, "The broom leans close, as if to whisper. The mistress hasn't seen a thing in weeks, it seems to say.",
              "The broom is dancing. There is no other word for it."),
    ]
    f.transitions.append({"x": DOOR_X, "y": H - 1, "targetMap": "overworld", "targetEntrance": "a1_matoya"})
    return f


def looks(f: ClassicFloor) -> None:
    """Rule 7: her burrow's story, in its own pieces' lines."""
    f.inspect.append({"x": 9, "y": 5, "text": [
        {"condition": SEEN, "text": ["The claws of the old root stand hold her crystal eye again. It hums faintly, "
                                     "and for a moment you feel looked at from every side."]},
        {"text": ["A stand of twisted root with three claws at its top, closed on nothing.",
                  "Something round sat here once. The claws are worn smooth where it rested."]}]})
    f.look(12, 2, "A low fire of root and peat, and an iron pot that smells of mint and something worse.",
           "\"Don't touch the pot,\" says a voice from nowhere. \"It's not soup.\"")
    f.look(13, 2, "A low fire of root and peat, and an iron pot that smells of mint and something worse.",
           "\"Don't touch the pot,\" says a voice from nowhere. \"It's not soup.\"")


def main() -> None:
    f = build()
    looks(f)
    print(f.write_classic(f"Matoya's cave (WORLD_PLAN 4.1).\n{NOTE}", {"arrival": [DOOR_X, H - 2]}, chance=0,
                          table=None, backdrop="cave", music="town",
                          extra={"no_static_chokepoints": True}))


if __name__ == "__main__":
    main()
