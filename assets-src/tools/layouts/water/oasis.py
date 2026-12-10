"""The Lost Oasis (docs/CLASSIC_SITES_PLAN.md 7.1 site 20, cs20; band B6) -> assets-src/maps/wat-lost-oasis.yaml.

  python3 -I assets-src/tools/layouts/water/oasis.py && python3 -I assets-src/tools/build_map.py wat-lost-oasis

The mirage doors (M8, layout only; design sheet ~/temp/ff-game/cs6/design/site_20.md 3): the ruined city's gate court
has three shimmering doorways in its north wall and a dead well in the middle. Every doorway is a mirage: walk into
one and the heat turns you round, back at the court's south gate (`lost`). The windlass at the well (`CS20_MIRAGE`,
once) draws up the first water in a hundred years; then the mirages are gone (the doorways walled, `mirage_gone`) and
the true door, a sun carved on the plain wall between them, stands open (its transition needs the flag). The court
also holds the palm garden (the druid's floor) and a caravan's bones.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import OASIS, OUT, WALL, SiteFloor, chest, cs6, deco_at, pair, table_lines  # noqa: E402

N = 20
MIRAGE = "CS20_MIRAGE"
NOTE = ("Concept: a desert city under the dunes south-east of the caravan's camp, whose gate court is still open to "
        "the sky; its well went dry and its doors became mirages.\n"
        "Distinct: sandstone walls and broken obelisks, date palms round a dead well with its windlass, shimmering "
        "doorways that walk you back into the sun, a sun carved over the true door.\n"
        "Topology: the door -> the court (the well) -> any doorway -> back at the south gate; after the windlass the "
        "true door -> the ruin B1.")
W, H = 60, 46
FACE = 24                                    # the court's north wall face: rows 24-25, the court from row 26
FALSE = (20, 39)                             # the mirage doorways' columns
TRUE = 30                                    # the true door's column


def build() -> SiteFloor:
    f = SiteFloor(N, "wat-lost-oasis", "The Lost Oasis", W, H, script="water/oasis.py", place="oasis",
                  exit_to=(OUT, "wat_oasis"))
    g = f.g
    for r in ((12, 26, 47, 38),                                # the gate court
              (29, 39, 30, H - 1),                             # the way in from the dunes
              (4, 28, 11, 36),                                 # the palm garden
              (48, 30, 55, 36)):                               # the caravan's corner
        g.carve(*r, "-")
    g.carve(24, 30, 35, 35, "_")                               # the well's paving
    g.faces(2)
    for x in FALSE:                                            # after the faces: a doorway's foot cut into the face
        g.set(x, FACE + 1, "-")
    g.set(TRUE, FACE + 1, "-")                                 # the true door's foot, shut by its gate
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "wat_oasis"} for x in (29, 30)]
    for x in FALSE:                                            # each mirage turns the party back to the south gate
        f.transitions.append({"x": x, "y": FACE + 1, "targetMap": "wat-lost-oasis", "targetEntrance": "lost"})
        f.deco(cs6("mirage_door", 1, 2), x, FACE, block=False, on_wall=True)
        cells = [(x, FACE), (x, FACE + 1)]                     # the transition is the doorway's foot, under its art
        f.patch(f"cs20_mirage_{x}", MIRAGE, cells, ground="F", objects=[deco_at("mirage_gone", x, FACE, 1, 2,
                                                                                     on_wall=True)])
    # the true door: a sun carved on the wall face, opened by the well's water
    f.deco(cs6("true_door_hidden", 1, 2), TRUE, FACE, block=False, on_wall=True)
    f.patch("cs20_true", MIRAGE, [(TRUE, FACE + 1)], ground="-",
            objects=[deco_at("true_door_open", TRUE, FACE, 1, 2, block=False, on_wall=True)])
    f.patch("cs20_true_head", MIRAGE, [(TRUE, FACE)], ground="F")   # the door's head stays face (its 1-row stack kept)
    f.gates.append({"x": TRUE, "y": FACE + 1, "requiredFlag": MIRAGE, "permanent": False, "message": [
        {"text": ["A sun is carved on the wall between the doorways, its rays worn by sand.",
                  "The stone is solid. It is the only door here that does not shimmer."]}]})
    f.transitions.append({"x": TRUE, "y": FACE + 1, "targetMap": "wat-lost-oasis-ruin-b1", "targetEntrance": "arrival",
                          "requiredFlag": MIRAGE})
    # the well and its windlass (the one lever); the hint on its curb (L5)
    pair(f, MIRAGE, "windlass_down", "windlass_up", 29, 31, 2, 2)
    f.look(29, 32, {"condition": MIRAGE, "text": ["The windlass is wound up. Cool water stands in the bucket.",
                                                  "The doorways in the north wall have stopped shimmering."]},
           {"text": ["A windlass over a dead well. Its rope runs down into the dark.", "Wind it up?"]},
           setFlag=MIRAGE, once=True,
           onText=["The rope comes up wet. The bucket brims with water, the first in a hundred years.",
                   "A breath of cool air crosses the court, and the shimmer in the north wall fades."])
    f.deco(cs6("sundial"), 33, 33)
    f.look(33, 33, "A sundial on the well's paving. Words run round its rim:",
           "\"WHILE THE WELL IS DRY, THE CITY'S DOORS ARE DREAMS. GIVE IT WATER AND THE SUN WILL OPEN ITS OWN.\"")
    f.look(26, 36, "The heat shakes the air over the court. The doorways in the north wall shimmer like water.",
           "The well in the middle has a windlass, its rope still on the drum.")
    for (x, y) in ((14, 27), (44, 27), (14, 36), (44, 36)):
        f.deco(cs6("broken_obelisk", 1, 2), x, y)
    f.deco(cs6("fallen_column", 2, 1), 38, 30)
    f.deco(cs6("fallen_column", 2, 1), 17, 33)
    for (x, y) in ((5, 28), (9, 30), (5, 33)):
        f.deco(cs6("date_palm", 2, 3), x, y)
    f.deco(cs6("rock_pool"), 9, 35)
    f.deco(cs6("caravan_bones", 2, 1), 50, 34)
    f.deco(cs6("canopic_urns"), 54, 31)
    f.look(50, 33, "A caravan's bones, its packs rotted round them. One pack still holds a waterskin, dry as paper.",
           "They walked into the doorways and out again until the water ran out.")
    f.npcs += [chest(N, "garden", 11, 36), chest(N, "caravan", 55, 35), chest(N, "court", 46, 37)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [29, 43], "lost": [30, 38], "from_ruin": [TRUE, FACE + 2], "cs20_anchor_druid": [7, 34]}
    print(f.write_floor("The Lost Oasis: the gate court, its well and its doorways.\n" + NOTE, ents, table=OASIS,
                        roots=["from_ruin"], backdrop="desert"))


if __name__ == "__main__":
    main()
