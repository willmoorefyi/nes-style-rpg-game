"""Lufenia's four newer homes (LUFENIA, user ruling 2026-12-04): the Hall of Copies in the scholars' quarter, the
senator's villa on the forum, a terrace family's house and the sky-watch lodge on the cliff garden
-> assets-src/maps/lufenia-house-{archive,senator,terrace,skywatch}.yaml.

  python3 -I assets-src/tools/layouts/wind/lufenia_homes.py
  python3 -I assets-src/tools/build_map.py lufenia-house-archive   # (and -senator, -terrace, -skywatch)

Every exit returns to the town's `house_<name>` entrance (`interiors_common.Town`). The people speak the old tongue
until LUFENIAN_LEARNED (`lufenia_people.talk`), like everyone in town; none of them trades or gives anything.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
from interiors_common import Town, wood  # noqa: E402
from lufenia_interiors import PALE, note  # noqa: E402
from lufenia_people import talk  # noqa: E402

HOMES = Town("lufenia", script="wind/lufenia_homes.py")


def archive() -> Path:
    """The Hall of Copies: a long copy hall of shelves and lecterns, the copyist's cell through an inner doorway."""
    r = HOMES.house("archive", "Hall of Copies", 14, 10, [6])
    g = r.g
    g.carve(1, 3, 8, 8, "-")                     # the copy hall
    g.carve(10, 3, 12, 8, "_")                   # the copyist's cell
    g.carve(9, 7, 9, 8, "-")                     # the inner doorway
    g.carve(5, 4, 6, 8, "+")                     # the carpet run from the door to the reading desk
    r.open_exit("-")
    g.faces(2)
    for x in (1, 2, 7, 8):
        r.tall("bookshelf", x, 3)
    r.wall([["banner"]], 5, 1)
    r.wall([["window_in"]], 3, 1)
    r.wall([["window_in"]], 11, 1)
    r.one("desk", 5, 3)
    r.one("lectern", 2, 6)
    r.one("lectern", 8, 6)
    r.one("table", 1, 8)
    r.long_bed(12, 3)
    r.one("desk", 10, 3)
    r.one("plant", 12, 8)
    r.npc("lufenia_copy_keeper", "luf_senator", 6, 4, talk([
        "Every word our makers left is kept here in stone, in the order they wrote it.",
        "The last tablet lists the four lights and ends with a warning: a keeper that forgets its purpose keeps "
        "only itself."], 24))
    r.npc("lufenia_reader", "luf_citizen_f", 3, 7, talk([
        "I am reading the tablets on the warp cube. Two keepers of brass were made: one to guard it, one to walk the "
        "sky.",
        "The tablet calls the cube a key that is also a road. I do not understand it yet."], 25))
    return r.save(note("the Hall of Copies, a copy hall of tall shelves and lecterns with the copyist's cell beside it",
                       "four shelves of stone tablets on the back wall; a carpet run to the reading desk; a cot in a cell",
                       "two rooms joined by an inner doorway; the door is the only way in or out"),
                  {"floor_stone": "marble", "floor": wood(1.0), **PALE}, [150, 160, 210])


def senator() -> Path:
    """The senator's villa: a pillared atrium with a rug, the sleeping room east through an inner doorway."""
    r = HOMES.house("senator", "Senator's Villa", 12, 9, [4])
    g = r.g
    g.carve(1, 3, 7, 7, "-")                     # the atrium
    g.carve(9, 3, 10, 7, "_")                    # the sleeping room
    g.carve(8, 6, 8, 7, "-")                     # the inner doorway
    g.carve(3, 4, 5, 6, "+")
    r.open_exit("-")
    g.faces(2)
    r.wall([["tapestry"]], 2, 1)
    r.wall([["banner"]], 4, 1)
    r.wall([["tapestry"]], 6, 1)
    r.wall([["window_in"]], 10, 1)
    r.pillar(1, 4)
    r.pillar(7, 4)
    r.one("plant", 1, 7)
    r.one("table", 7, 7)
    r.long_bed(9, 3)
    r.long_bed(10, 3)
    r.one("plant", 10, 7)
    r.npc("lufenia_senator", "luf_senator", 4, 4, talk([
        "Sit, if you like. A senator's house is open to anyone who can read the law over its door.",
        "When Melmond's doctor learned our letters, the senate voted that whoever brought them back would be one "
        "of us."], 26))
    r.npc("lufenia_senator_wife", "luf_citizen_f", 9, 6, talk([
        "He votes all day and talks about it all night. I water the laurels and say nothing."], 27))
    return r.save(note("a senator's villa, a pillared atrium under three hangings and a sleeping room beside it",
                       "two pillars flanking a rug where the senator receives; two beds in the east room",
                       "two rooms joined by an inner doorway; the door is the only way in or out"),
                  {"floor_stone": "marble", "floor": wood(0.95), **PALE}, [190, 120, 90])


def terrace() -> Path:
    """A terrace family's house: one long room, the hearth shelves at the west end and three beds at the east."""
    r = HOMES.house("terrace", "Terrace House", 12, 8, [2])
    g = r.g
    g.carve(1, 3, 10, 6, "_")
    g.carve(3, 4, 5, 5, "+")
    r.open_exit()
    g.faces(2)
    r.wall([["potion_shelf"]], 1, 1)
    r.wall([["potion_shelf"]], 2, 1)
    r.wall([["window_in"]], 5, 1)
    r.one("table", 4, 4)
    r.thing("barrel", 1, 6)
    r.thing("crate", 1, 5)
    r.one("desk", 7, 6)
    r.one("plant", 6, 3)
    for x in (8, 9, 10):
        r.long_bed(x, 3)
    r.one("plant", 10, 6)
    r.npc("lufenia_grandmother", "luf_citizen_f", 5, 5, talk([
        "My grandson told you our people came down in a boat of light? It is true. My grandmother dreamt of it.",
        "The castle up there has berths for a hundred such boats, they say. Only one ever came back down."], 28))
    r.npc("lufenia_terrace_father", "luf_citizen_m", 2, 4, talk([
        "I mend the terrace walls after every frost. Without the wind the frost sits longer on the stones."], 29))
    return r.save(note("a terrace family's long room, shelves by the hearth end and three beds at the far end",
                       "a rug round the family table; three full-length beds in a row under the east wall"),
                  {"floor": wood(1.05), **PALE}, [200, 140, 100])


def skywatch() -> Path:
    """The sky-watch lodge: a round watch room with a globe on its stand, two beds for the two watches."""
    r = HOMES.house("skywatch", "Sky-Watch Lodge", 11, 9, [5])
    g = r.g
    g.carve(1, 3, 9, 7, "_")
    g.carve(4, 4, 6, 6, "+")
    r.open_exit()
    g.faces(2)
    r.wall([["window_in"]], 3, 1)
    r.wall([["window_in"]], 7, 1)
    r.wall([["arch_window_top"], ["arch_window_bottom"]], 5, 1)
    r.one("globe", 5, 4)
    r.one("lectern", 1, 3)
    r.one("desk", 2, 3)
    r.tall("bookshelf", 9, 3)
    r.long_bed(8, 5)
    r.long_bed(9, 5)
    r.one("plant", 1, 7)
    r.npc("lufenia_skywatch_elder", "luf_senator", 3, 5, talk([
        "This lodge has kept the sky-watch since the makers went up. One of us is always awake.",
        "On my watch the castle's lights went out one by one, from the top down. I wrote each one in the log."], 30))
    r.npc("lufenia_skywatch_novice", "luf_citizen_m", 6, 6, talk([
        "The night watch is mine. I count the castle's dark windows and hope one of them lights again."], 31))
    return r.save(note("the sky-watch lodge, a watch room with a globe on its stand under an arched window",
                       "a globe on a carpet where the hearth would be; two beds for the day and the night watch"),
                  {"floor": wood(1.15), **PALE}, [140, 170, 220])


def build() -> list[Path]:
    return [archive(), senator(), terrace(), skywatch()]


if __name__ == "__main__":
    for p in build():
        print(p)
