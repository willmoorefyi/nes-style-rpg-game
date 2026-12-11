"""The Basilisk Mire's sunken temple (docs/CLASSIC_SITES_PLAN.md 7.1 site 11, cs11; band B4) ->
assets-src/maps/ert-basilisk-temple.yaml.

  python3 -I assets-src/tools/layouts/earth/mire_temple.py && python3 -I assets-src/tools/build_map.py ert-basilisk-temple

The fen-folk's temple, half sunk in the peat. Its drowned narthex opens on the hall of eyes, a long gallery watched
from both ends by warden reliefs (one gaze lane, pillar alcoves for cover); off it the two vestries and the brood pool
where the basilisks nest; the processional leads to the sunning court, where Stonegaze lies on its stone among the
shapes of everything it has looked at (design sheet ~/temp/ff-game/cs3/design/site_11.md 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ert_common import TEMPLE, SiteFloor, chest, cs3, place, table_lines  # noqa: E402
from mire_common import N, lane  # noqa: E402

NOTE = ("Concept: the fen-folk's temple, sunk to its knees in the peat; the basilisks came back to nest in its flooded "
        "halls, and the eldest suns itself in the court among its stone victims.\n"
        "Distinct: the drowned narthex and its inscription; the hall of eyes, two warden reliefs gazing down one long "
        "gallery, cover in its pillar alcoves; the brood pool and its eggs; the sunning court's ring of stone shapes.\n"
        "Topology: the stair from the fen -> the narthex -> the hall of eyes (a gaze lane) -> the vestries and the brood "
        "pool -> the processional -> the court's arch (Stonegaze) -> the sunning court.")
W, H = 44, 36
HALL = [(x, 10) for x in range(5, 39)]
BOSS = (21, 23)
WARDENS = [(4, 10), (39, 10)]                                  # the hall's profile wardens (top cells), facing in


def build() -> tuple[SiteFloor, dict]:
    f = SiteFloor(N, "ert-basilisk-temple", "The Sunken Temple", W, H, script="earth/mire_temple.py",
                  place="sunken_temple", exit_to=("overworld", "ert_mire"))
    g = f.g
    for r in ((14, 4, 29, 7), (21, 8, 22, 9),                 # the narthex and its steps down to the hall
              (5, 10, 38, 10),                                 # the hall of eyes
              (4, 11, 5, 14), (3, 15, 11, 18),                 # the west vestry
              (38, 11, 39, 14), (32, 15, 40, 18),              # the east vestry
              (21, 11, 22, 13), (16, 14, 27, 18),              # the brood pool
              (6, 19, 7, 20), (35, 19, 36, 20), (6, 21, 36, 21),   # the processional
              (21, 22, 21, 23), (17, 24, 26, 31)):             # the court's arch, the sunning court
        g.carve(*r, "-")
    for x in (9, 14, 19, 25, 30, 35):                          # the pillar alcoves (cover), north of the hall
        g.set(x, 9, "-")
    for x, y in WARDENS:                                       # the wardens' plinths at the hall's two ends
        g.set(x, y, "-")
    g.set(33, 9, "-")                                          # the hall's bay (its chest; the east end is a warden's)
    g.carve(15, 5, 28, 6, "_")                                 # the narthex's silted flags
    g.rect(19, 15, 24, 17, "≈")                                # the brood pool
    g.faces(2)
    f.stairs_up(21, 2, "ert-basilisk-mire", "temple_top")
    blinks: list[dict] = []
    hazards: list[dict] = []
    # CS-L171 (rule 26 / 39): the hall's wardens are profile statues standing at its two ends, their eyes in the hall's
    # row, each glare coming out of its eyes along the whole hall (they were wall reliefs above the hall looking south,
    # the glare starting in front of them and running off sideways)
    lane(f, 4, HALL, WARDENS[0], wardens=WARDENS, faces=["e", "w"], phase=700, blinks=blinks, hazards=hazards)
    f.deco(cs3("egg_clutch", 2, 1), 25, 16, behind_rows=0)
    f.deco(cs3("petrified_man", 1, 2), 18, 25, behind_rows=0)
    f.deco(cs3("petrified_man", 1, 2), 25, 25, behind_rows=0)
    f.deco(cs3("petrified_heron"), 18, 29, behind_rows=0)
    f.deco(cs3("sunning_stone", 2, 2), 21, 26, behind_rows=0)
    f.boss(*BOSS, ["stonegaze", "cockatrice", "cockatrice"], "Stonegaze lifts its head from the sunning stone!")
    place(f, "bone_pile", 3, 15)
    place(f, "skeleton_slumped", 27, 14)
    place(f, "skull", 36, 21)
    f.npcs += [chest(N, "hall_bay", 33, 9), chest(N, "west_vestry", 4, 18), chest(N, "brood_pool", 17, 17),
               chest(N, "east_vestry", 40, 17, last=True), chest(N, "court", 25, 30, boss=True)]
    return f, {"blinks": blinks, "hazards": hazards}


def main() -> None:
    f, extra = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [21, 4], "cs11_anchor_druid": [22, 28], "cs11_anchor_beastmaster": [26, 17]}
    print(f.write_floor("The sunken temple: the hall of eyes, the brood pool and the sunning court.\n" + NOTE, ents,
                        table=TEMPLE, roots=["cs11_anchor_druid"], backdrop="temple", extra=extra))


if __name__ == "__main__":
    main()
