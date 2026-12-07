"""The Elfheim Royal Barrow B1 (docs/CLASSIC_SITES_PLAN.md 7.1 site 5, cs05; band B2, S4-S6; design sheet
~/temp/ff-game/cs2/design/site_05.md) -> assets-src/maps/elf-royal-barrow-b1.yaml.

  python3 -I assets-src/tools/layouts/elf/barrow_b1.py && python3 -I assets-src/tools/build_map.py elf-royal-barrow-b1

The mound at the head of Elfheim's grave path leads down to the mourners' gallery. The antechamber and the lamp chapel
are lit; the rest is the Long Dark (M7, radius 1). The lamp taken from the chapel's stand (`CS05_LAMP`, radius 4) shows
the hidden door in the gallery's north wall (`CS05_SEAM_GALLERY`) to the stair room and the way down.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from barrow_common import GLYPH, LAMP, N, dark, sconce, seam  # noqa: E402
from cs_elf_common import BARROW_B1, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

NOTE = ("Concept: the burial gallery of Elfheim's first kings under the castle rise, its lamps all gone out the night "
        "Astos laid his sleep on the prince.\n"
        "Distinct: a lit mourners' antechamber; the Long Dark, a gallery of grave niches where the light reaches one "
        "step; a green-lit chapel of elven lamps; a hidden door that only lamplight shows.\n"
        "Topology: B1 (the mound's stair) -> the Long Dark -> the stair-corridor west and south -> the lamp chapel "
        "(the lamp) -> back to the gallery, where the lamp shows the seam -> the stair room -> B2.")
W, H = 44, 36
STAND = (12, 29)
SEAM_X, SEAM_FACE = 33, 9
FS = "CS05_SEAM_GALLERY"


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-royal-barrow-b1", "The Royal Barrow B1", W, H, script="elf/barrow_b1.py", place="barrow",
                  exit_to=("elfheim", "elfheim_barrow"))
    g = f.g
    for r in ((14, 4, 26, 7), (20, 8, 20, 9), (3, 10, 40, 12), (8, 13, 8, 14), (5, 15, 14, 20), (36, 13, 36, 14),
              (30, 15, 40, 20), (3, 13, 3, 24), (3, 24, 9, 24), (9, 25, 9, 28), (10, 28, 18, 32), (30, 3, 38, 6),
              (32, 21, 32, 27), (24, 28, 36, 32)):
        g.carve(*r, "-")
    for x, y in ((6, 11), (39, 11), (13, 20), (25, 31), (35, 29), (3, 18)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(20, 2, "elfheim", "elfheim_barrow")
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], 34, 4, walkable_rows=[0])
    f.transitions += [{"x": x, "y": 4, "targetMap": "elf-royal-barrow-b2", "targetEntrance": "arrival"} for x in (34, 35)]
    seam(f, "cs05_seam_gallery", FS, SEAM_X, SEAM_FACE, 3)
    f.look(SEAM_X - 2, SEAM_FACE, *GLYPH)
    # the antechamber: two lit sconces, the mourners' bench, the inscription
    sconce(f, 16, 3, True)
    sconce(f, 24, 3, True)
    f.look(22, 3, "Beyond this arch the kings sleep in the long dark.", "Carry the light of the hedges, or go no further.")
    f.look(18, 3, "A stone bench for mourners stands below. Wax from a thousand candles has run over its edge.",
           "The candles burned out long ago.")
    # the Long Dark: grave niches along the gallery's north wall, cold sconces between
    for x in (5, 9, 13, 17, 24, 28, 37):
        f.wall(cs2("grave_niches", 1, 2), x, 8)
    for x in (11, 26, 39):
        sconce(f, x, 9, False)
    # the tomb of the lesser kings (west, open)
    for x in (6, 9, 12):
        f.deco(cs2("elven_sarcophagus", 1, 2), x, 16)
    f.look(9, 17, "This lid bears a small sleeping fox among the leaves.",
           "Cut round its edge: \"He slept lightly, and woke for his people.\"")
    # the mourners' row (east, open): three biers, Lirael Leafwarden's among them
    for x in (32, 35, 38):
        f.deco(cs2("elven_bier", 1, 2), x, 16)
    f.look(35, 17, "Lirael Leafwarden lies here, a broken bow on her breast.",
           "She went west after the dark elf and came home on a bier.")
    # the lamp chapel (lit): the stand, the carving, one sconce
    f.deco(cs2("lamp_stand_full", 1, 2), *STAND)
    f.patch("cs05_lamp_taken", LAMP, [STAND, (STAND[0], STAND[1] + 1)], ground="-", terrain=1,
            objects=[{"type": "deco", "parts": cs2("lamp_stand_taken", 1, 2), "x": STAND[0], "y": STAND[1]}])
    f.inspect.append({"x": STAND[0], "y": STAND[1] + 1, "text": [
        {"condition": LAMP, "text": ["One hook on the stand is empty. Its lamp is in your hand."]},
        {"text": ["Elven lamps hang on a silver stand, their glass the green of young leaves."]}],
        "setFlag": LAMP, "once": True, "onText": [
        "Elven lamps hang on a silver stand. One still holds a little light.",
        "You lift the lamp from its hook. Green light spills over the floor, and the dark draws back."]})
    f.look(14, 27, "Carved on the wall: an elf holds a lamp up to a blank wall,",
           "and in the wall, where the light falls, a door.")
    sconce(f, 16, 27, True)
    # the ossuary (a dead end of bones off the mourners' row)
    for x, y in ((26, 29), (30, 31), (34, 29)):
        place(f, "bone_pile", x, y)
    place(f, "skull", 28, 32)
    f.look(30, 27, "Bones are stacked to the roof in this ossuary, the oldest dead of Elfheim.",
           "Silver leaves were laid on each skull. Most have turned black.")
    place(f, "cobweb", 4, 8)
    f.npcs += [chest(N, "lesser_kings", 13, 19), chest(N, "mourners_row", 39, 19), chest(N, "stair_room", 37, 5)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [20, 4], "from_b2": [34, 6], "stair_room": [32, 5]}
    rects = [(0, 8, 43, 25), (0, 26, 9, 35), (19, 26, 43, 35), (0, 0, 13, 7), (27, 0, 43, 7)]
    print(f.write_floor("The Royal Barrow B1: the mourners' gallery; the Long Dark, the lamp chapel, the gallery seam.\n"
                        + NOTE, ents, table=BARROW_B1, roots=["stair_room"], extra={"dark": dark(rects)}))


if __name__ == "__main__":
    main()
