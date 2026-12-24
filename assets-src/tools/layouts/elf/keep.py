"""The Western Keep (docs/WORLD_PLAN.md 4.2, stage S6; ELF-O), original layouts -> assets-src/maps/western-keep-*.yaml.

  python3 -I assets-src/tools/layouts/elf/keep.py && python3 -I assets-src/tools/build_map.py western-keep-1f western-keep-2f

  western-keep-1f  the courtyard between two wings; a long hall across the north joins the wings' stair rooms, so 1F
                   is one loop (courtyard, west wing, long hall, east wing); two dead-end store passages; the grand
                   stair in the courtyard's north wall climbs straight to the throne room (pass S1)
  western-keep-2f  the throne room between two galleries, each reached by its own stair from 1F; the false king on the
                   one whole throne, the second throne beside it broken and empty

KEEP (playtest 2026-12-03, "the western keep is a ruined castle where the only residents are bats and Astos
himself"): the keep is a ruin. No courtier, guard, steward or page lives here any more (the six 1F / 2F residents and
the mirror king are gone); its only people are the false king and Astos (one NPC each, on one cell: the boss set-up
below). The floors are cracked and dim, heaped with fallen masonry (`%`, the warm temple rubble), the pillars broken
and toppled, the furniture tipped over, the walls hung with cobwebs and chains; the torches are dead but by the
throne. The walkable layout, the routes, the stairs, the four chests and the two Mystic Key niches are as they were
(the travel figures of orig-travel.yaml's `western_keep` stay in window): the rubble is walkable floor, and every
blocking piece stands off the ways, in corners and against walls.

Bats (the user's cave bat field sheet `bat`, 2026-12-03; it hovers and flaps instead of walking): four flit about the
ruin, the courtyard (20, 19) and the long hall (18, 8) on 1F, the two galleries (4, 12) and (29, 12) on 2F.

Pass S1 (S1-4a, docs/STEPS_ORIG_PLAN.md 4.2): the original's keep has no random battles (chance 0), and its story route (gate
to the king) is about 23 steps: the grand stair gives that route; the wings, galleries and chests stay for the clear.

The false king asks for the crown from the Marsh Cave (he sits his throne from the start, as in the original; 2026-12-03, before that he appeared only once the Marsh Cave's guard had fallen).
His cutscene `elf_o_crown_taken` takes it, pays the party off with an Ether and sets ELF_O_CROWN_GIVEN; then Astos
stands in his place, and talking to him starts the fight (astos and his three gargoyle sentinels). His
postVictoryCutscene `elf_astos_unmasked` gives the crystal eye (D-W14) and points to Matoya (the herb chain, PT3-B4;
the pointer was a 1F courtier's line before KEEP).

Classic pass tranche A (CS-L220..CS-L239, docs/CLASSIC_SITES_PLAN.md "Classic pass tranche A"): both floors are
`ClassicFloor`s (layouts/classic/classic_floor.py) of place type `keep_ruin`, on its matched texture set
(`clt_keep_ruin_*`: grey limestone flags `-`, rotten planks `+`, fallen masonry `%`, the ruined wall's own ceiling
over every 2-row face; the slate tops are gone) and the keep's prop pack (`gen/approved/town/keep_props`, cells
`keep_<piece>_<r>_<c>`, gen/cla_art_cut.py): the stairs cut into its stone, the broken throne, the weapon racks, the
toppled armour, the torn banners, the dead braziers and Astos's hoard, each with its line. The AR props (the T0 file
props_ar_dress/keep.py) are placed here. Every cell of the pins (tests/fixtures/classicPins/western-keep-*.json) holds;
2F's stairs down are the pack's, cut into the floor north of each arrival (entered from the south, rule 39), so their
transition cells moved one row up. Astos is met single file (rule 37): the roof of the throne room has fallen either
side of the dais, and one aisle through the masonry (x 14) leads up to the throne.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from keep_2f import ASTOS, floor_2f  # noqa: E402
from keep_common import Floor, NOTE, bat, chest, place, rubble  # noqa: E402


def floor_1f() -> Floor:
    f = Floor("western-keep-1f", "Western Keep 1F", 36, 31)
    g = f.g
    g.carve(11, 6, 24, 9)                    # the long hall (north)
    g.carve(2, 6, 9, 11)                     # the west stair room
    g.carve(26, 6, 33, 11)                   # the east stair room
    g.carve(10, 7, 10, 8)                    # long hall <-> west stair room
    g.carve(25, 7, 25, 8)                    # long hall <-> east stair room
    g.carve(2, 14, 9, 23, "+")               # the west wing: the old guard hall, its plank floor rotten
    g.carve(26, 14, 33, 23)                  # the east wing: the old chapel
    g.carve(5, 12, 6, 13)                    # west stair room <-> guard hall
    g.carve(29, 12, 30, 13)                  # east stair room <-> chapel
    g.carve(12, 14, 23, 23)                  # the courtyard
    g.carve(10, 18, 11, 19)                  # courtyard <-> guard hall
    g.carve(24, 18, 25, 19)                  # courtyard <-> chapel
    g.carve(16, 24, 19, 28)                  # the gatehouse passage
    g.carve(17, 29, 18, 30)                  # the gate, out to the moor
    g.carve(3, 24, 3, 27, "+")               # the west store passage (a dead end)
    g.carve(32, 24, 32, 27)                  # the east store passage (a dead end)
    keep = {(4, 5), (5, 5), (30, 5), (31, 5), (15, 13), (16, 13), (15, 14), (17, 28), (3, 27), (32, 27)}
    rubble(g, [(14, 15), (15, 15), (13, 16), (21, 21), (20, 22), (21, 22), (13, 22), (14, 22), (22, 16), (22, 15),
               (12, 17), (12, 18), (23, 19), (23, 20), (16, 24), (19, 24), (19, 25), (16, 28), (19, 28),
               (11, 6), (12, 6), (24, 6), (24, 9), (23, 9), (17, 9), (18, 9),
               (2, 6), (3, 6), (2, 7), (9, 11), (8, 11), (33, 6), (33, 7), (26, 11), (27, 11),
               (2, 15), (2, 16), (9, 20), (9, 21), (4, 23), (33, 15), (33, 16), (26, 19), (26, 20), (31, 23),
               (15, 7), (16, 7), (16, 8), (20, 6), (21, 6), (21, 7), (22, 14), (12, 23), (13, 23), (33, 10), (2, 11)],
           keep)
    g.faces(2)
    f.keep(keep)
    f.stairs_up(4, 4, "western-keep-2f", "arrival")          # the west wing's stair
    f.stairs_up(30, 4, "western-keep-2f", "arrival_east")    # the east wing's stair
    f.stairs_up(15, 12, "western-keep-2f", "arrival_centre")  # the grand stair, straight up to the throne room
    f.transitions += [{"x": x, "y": 30, "targetMap": "overworld", "targetEntrance": "elf_keep"} for x in (17, 18)]
    for x in (12, 18, 24):                   # the hall's tall windows, the panes long gone to cobwebs
        f.deco([["arch_window_top"], ["arch_window_bottom"]], x, 4, on_wall=True)
    f.deco([["pillar_top"], ["pillar_bottom"]], 12, 14, fit=True)   # of the courtyard's four pillars two still stand
    f.deco([["pillar_top"], ["pillar_bottom"]], 23, 22, fit=True)
    f.broken_pillar(23, 14)
    f.broken_pillar(12, 22)
    f.fallen(19, 15)                         # the king's statue is gone; a column lies across the flags before the gate
    f.fallen(13, 20)
    # the guard hall: the racks stripped, the armour fallen off its stand, the stores broken open (the keep pack)
    f.prop("weapon_rack", 8, 12, 1, 2, on_wall=True)
    f.prop("armour_toppled", 7, 21, 2, 1)
    f.prop("masonry_heap", 2, 14)
    f.fallen(5, 19)
    # the chapel: a torn banner over the lectern, a toppled column, the brazier cold
    f.prop("banner_torn", 27, 12, 1, 2, on_wall=True)
    f.deco([["lectern"]], 29, 15)
    f.look(29, 15, "A lectern of pale elven wood. The book on it has rotted to a black block.",
           "Only the first line can still be read: \"Watch the west, for the dark folk...\"")
    f.fallen(27, 21)
    f.prop("brazier_dead", 30, 16, 1, 2)
    f.broken_pillar(2, 8)                    # the stair rooms' corner columns, snapped
    f.broken_pillar(33, 8)
    f.prop("masonry_wide", 20, 23, 2, 1)     # where the gatehouse vault came down
    for x in (20, 21):
        f.look(x, 23, "A broken lintel and rubble, heaped where the gatehouse vault came down.")
    f.npcs += [
        bat("courtyard", 20, 19),
        bat("hall", 18, 8),
        chest("courier", "phoenix_down", "a Phoenix Down", 3, 27),
        chest("chapel", "ether", "an Ether", 32, 27),
    ]
    # the keep's AR props (ex props_ar_dress/keep.py): a rusted portcullis, cages, cobwebs, chains, bones
    for pid, x, y in (("portcullis_closed", 7, 4), ("bookshelf_ruined", 32, 13), ("cage_hanging", 26, 5),
                      ("cobweb", 13, 4), ("cobweb", 23, 5), ("cobweb", 33, 4),
                      ("cobweb", 2, 12), ("cobweb", 16, 5), ("wall_chains", 3, 12),
                      ("wall_chains", 20, 12), ("barrel_tipped", 16, 27), ("skull", 19, 26),
                      ("skeleton_slumped", 2, 22), ("bone_pile", 9, 23), ("skull", 33, 22), ("bone_pile", 26, 23),
                      ("barrel_tipped", 22, 23), ("bone_pile", 22, 17)):
        place(f, pid, x, y)
    f.look(7, 5, "A portcullis rusted shut in its slot. Beyond the bars, only a heap of fallen stone.",
           "Whatever it guarded, the roof has guarded it since.")
    f.look(26, 6, "An iron cage hangs from a chain, its door torn off its hinges. Something sat in it once.")
    f.look(32, 14, "A bookcase split down its back, its books spilled and rotted to pulp.",
           "One spine still shows a gilt elven tree: the keep's roll of its guard.")
    for x, y in ((16, 27), (22, 23)):
        f.look(x, y, "A barrel on its side, its staves sprung. Whatever was in it has long since run out.")
    return f


# ════════════════════════════ 2F: the galleries and the throne room ════════════════════════════


def main() -> None:
    f1 = floor_1f()
    print(f1.write_keep("Western Keep 1F: the ruined courtyard between the old guard hall and the chapel; the long hall "
                        "joins the two stair rooms.\n" + NOTE,
                        {"arrival": [17, 28], "up": [4, 6], "up_east": [30, 6], "up_centre": [15, 14]}))
    f2 = floor_2f()
    f2.encounters_.append(ASTOS)
    print(f2.write_keep("Western Keep 2F: the ruined throne room between the west and east galleries; the false king "
                        "waits on the one whole throne.\n" + NOTE,
                        {"arrival": [3, 19], "arrival_east": [29, 19], "arrival_centre": [16, 13], "boss": [14, 8]}))


if __name__ == "__main__":
    main()
