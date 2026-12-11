"""The Star Vaults under Lufenia's observatory (docs/CLASSIC_SITES_PLAN.md 7.1 site 24, cs24; band B7) ->
assets-src/maps/wnd-star-vaults-b1.yaml, -b2.yaml, -b3.yaml.

  python3 -I assets-src/tools/layouts/wind/star_vaults.py && python3 -I assets-src/tools/build_map.py wnd-star-vaults-b1

Design sheet ~/temp/ff-game/cs7/design/site_24.md 4. B1, the star floor: the stair from Lufenia's scholars' quarter ->
the hall whose night-blue floor is a star map, four signs inlaid in it as plates; the star chart on the north wall
draws three of them joined (lantern, wheel, crown); stepped in that order (M3, `CS24_STARS`; each plate lights as it
is stepped) the vault seal in the floor opens on a starry well, the way down. The serpent is the false sign. The
steles are written in Lufenian (plain once LUFENIAN_LEARNED; flavour, never a gate). B2, the dark gallery (M7): the
lens at its door, turned to the star brazier's light (`CS24_LENS`, once), lights the gallery and the stair down at
its far end; the book stacks (the scholar's floor). B3, the eye: the vault's great orrery and its well, where the
Starseer watches with two bigeyes (the boss chest).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import VAULT, chest, cs7, deco_at, extra, floor, pair, table_lines  # noqa: E402
from lufenia_people import written  # noqa: E402
from sites.site_span import depth, pit, span  # noqa: E402

N = 24
EXIT = ("lufenia", "lufenia_vaults")
SCRIPT = "wind/star_vaults.py"
STARS, LENS = "CS24_STARS", "CS24_LENS"
PLATES = [("lantern", (13, 19)), ("wheel", (21, 24)), ("crown", (30, 19))]
SERPENT = (21, 20)
SEAL = (21, 16)
SEAL_CELLS = [(21, 16), (22, 16), (21, 17), (22, 17)]
NOTE = ("Concept: the vaults the sky-folk cut under their observatory to keep their star charts, their lenses and "
        "the eye they set to watch the sky; sealed with a star map only the learned could walk.\n"
        "Distinct: white marble and gold, a night-blue floor inlaid with stars, constellation plates, star charts, "
        "lens cases, telescopes and astrolabes, a great orrery over a starry well.\n"
        "Topology: Lufenia's stair -> B1 the star floor (the plates: lantern, wheel, crown) -> the vault seal -> B2 the "
        "dark gallery (the lens) -> the stair down -> B3 the eye -> the Starseer.\n")


def b1():
    f = floor(N, "wnd-star-vaults-b1", "The Star Vaults, the star floor", 44, 34, SCRIPT, "vaults", EXIT)
    g = f.g
    for r in ((4, 4, 13, 9), (8, 10, 9, 13), (6, 14, 37, 29)):   # the stair foot, its passage, the star floor
        g.carve(*r, "-")
    g.carve(10, 16, 33, 27, "_")
    g.faces(2)
    f.stairs_up(6, 2, *EXIT)
    f.look(10, 5, "The marble stair climbs back to Lufenia's scholars' quarter.")
    lit = [f"CS{N}_STAR_{k}" for k in range(len(PLATES))]
    for k, (name, (x, y)) in enumerate(PLATES):
        f.deco(cs7(f"plate_{name}"), x, y, block=False)
        for flag in (lit[k], STARS):
            f.patch(f"cs24_{name}_{flag.lower()}", flag, [(x, y)], ground="_",
                    objects=[deco_at(f"plate_{name}_lit", x, y, block=False)])
    f.sequences.append({"id": "cs24_star_walk", "cells": [list(c) for _, c in PLATES], "flag": STARS, "stepFlags": lit,
                        "text": ["The crown's stars blaze, and the three signs answer it with a line of light.",
                                 "In the floor the vault seal turns with a sound like a bell, and opens on a well of stars."],
                        "stepText": ["The sign's stars light under your feet."],
                        "resetText": ["The lit stars go out. The sky is dark again."]})
    f.deco(cs7("plate_serpent"), *SERPENT, block=False)
    f.look(*SERPENT, "A serpent of stars coils in the floor here, its eyes two dull gems.",
           "It is not on the chart: the chart's line passes it by.")
    f.deco(cs7("star_chart", 2, 2), 14, 12, on_wall=True)
    f.look(14, 14, "A great star chart on the wall. Three signs are joined on it by a line of gold:",
           "first the LANTERN, then the WHEEL, then the CROWN. The serpent is drawn apart, crossed out.")
    f.deco(cs7("vault_seal", 2, 2), *SEAL, block=False)
    f.patch("cs24_seal_open", STARS, SEAL_CELLS, ground="_", objects=[deco_at("eye_well", *SEAL, 2, 2, block=False)])
    seal_msg = [{"condition": STARS, "text": ["The seal has opened on a well of stars. Steps wind down into it."]},
                {"text": ["A great seal of marble and gold set in the floor, an eye closed at its heart.",
                          "It will not move. Its rim reads: \"WALK THE SKY AS IT IS WRITTEN.\""]}]
    f.gates += [{"x": x, "y": y, "requiredFlag": STARS, "permanent": False, "message": seal_msg} for x, y in SEAL_CELLS]
    f.transitions += [{"x": x, "y": 16, "targetMap": "wnd-star-vaults-b2", "targetEntrance": "arrival",
                       "requiredFlag": STARS} for x in (21, 22)]
    for x, y, lines in ((7, 16, ["THE FIRST LIGHT IS THE LANTERN, THAT SHOWS THE ROAD.",
                                 "THE WHEEL TURNS THE NIGHT; THE CROWN ENDS IT."]),
                        (36, 16, ["HERE THE SKY-FOLK KEEP THEIR CHARTS. LET NONE WALK THE SERPENT'S ROAD."])):
        f.deco(cs7("stele", 1, 2), x, y - 1)
        f.inspect.append(written(x, y, lines))
    for x, y in ((6, 28), (37, 28)):
        f.deco(cs7("star_brazier", 1, 2), x, y)
    for x, y in ((5, 5), (12, 8)):
        f.deco(cs7("lens_case"), x, y)
    chests = [chest(N, "foot", 13, 4), chest(N, "floor_west", 6, 23), chest(N, "floor_east", 37, 23)]
    return f, {"arrival": [7, 4], "from_b2": [23, 19], "r_seal": [21, 18]}, chests, {}


def b2():
    f = floor(N, "wnd-star-vaults-b2", "The Star Vaults, the dark gallery", 48, 36, SCRIPT, "vaults", EXIT)
    g = f.g
    for r in ((19, 4, 28, 9),                                  # the stair foot (the lens)
              (23, 10, 24, 12), (4, 13, 43, 30)):              # the gallery
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_up(21, 2, "wnd-star-vaults-b1", "from_b2")
    pair(f, LENS, "star_lens", "star_lens_lit", 26, 5)
    f.look(26, 6, {"condition": LENS, "text": ["The lens blazes. Its light runs down the gallery like a road."]},
           {"text": ["A great lens on a brass stand, a crank at its side. Beside it a star brazier burns.",
                     "Turn the lens to the brazier's flame?"]}, setFlag=LENS, once=True,
           onText=["The crank turns and the lens swings to the flame. A beam leaps from it down the gallery,",
                   "and far off at the gallery's end a stairwell shows in the light."])
    f.deco(cs7("star_brazier", 1, 2), 28, 5)
    f.look(20, 8, "The gallery below is black as the space between stars. A lens stands by the stair,",
           "and a brazier beside it, as if one were meant for the other.")
    for x in range(6, 42, 5):
        f.deco(cs7("scroll_shelf", 1, 2), x, 14)
    for x, y in ((8, 21), (18, 26), (30, 21), (39, 27)):
        f.deco(cs7("book_heap"), x, y)
    for x, y in ((12, 24), (35, 24)):
        f.deco(cs7("telescope", 1, 2), x, y)
    f.deco(cs7("broken_globe"), 24, 22)
    f.deco(cs7("astrolabe"), 25, 22)
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], 40, 17, walkable_rows=[0])
    stair_msg = [{"condition": LENS, "text": ["Steps go down in the lens's light."]},
                 {"text": ["You feel for the stairwell's first step and find only the edge of a drop.",
                           "Without light you dare not go down."]}]
    f.gates += [{"x": x, "y": 17, "requiredFlag": LENS, "permanent": False, "message": stair_msg} for x in (40, 41)]
    f.transitions += [{"x": x, "y": 17, "targetMap": "wnd-star-vaults-b3", "targetEntrance": "arrival",
                       "requiredFlag": LENS} for x in (40, 41)]
    chests = [chest(N, "shelves_west", 4, 29), chest(N, "shelves_east", 43, 29), chest(N, "globe", 24, 29),
              chest(N, "foot", 19, 8)]
    ents = {"arrival": [22, 5], "from_b3": [40, 19], "cs24_anchor_books": [15, 20]}
    return f, ents, chests, {"dark": {"lightFlag": LENS, "radius": 6, "radiusUnlit": 1, "rects": [[4, 13, 43, 30]]}}


def b3():
    f = floor(N, "wnd-star-vaults-b3", "The Star Vaults, the eye", 44, 34, SCRIPT, "vaults", EXIT)
    g = f.g
    for r in ((15, 25, 30, 31), (8, 5, 35, 18)):   # the stair foot, the eye
        g.carve(*r, "-")
    g.carve(12, 8, 31, 16, "_")
    stair = {(x, y) for x in range(27, 31) for y in range(22, 26)}
    pit(f, 20, 19, 24, 7, 7, kind="void", seed=2403, keep=stair)   # the star-well before the eye (CS-L163)
    g.faces(2)
    boss = span(f, "star_span", 20, 19, 24, "south")
    f.stairs_up(28, 23, "wnd-star-vaults-b2", "from_b3")
    f.deco(cs7("orrery", 2, 2), 21, 6)
    f.look(21, 7, "The vault's great orrery, its worlds of crystal turning on their own.",
           "Under it a well of stars opens in the floor, and something in the well opens an eye.")
    f.deco(cs7("eye_well", 2, 2), 21, 10)
    for x, y in ((10, 7), (33, 7), (10, 15), (33, 15)):
        f.deco(cs7("star_brazier", 1, 2), x, y)
    for x in (13, 30):
        f.deco(cs7("star_chart", 2, 2), x, 3, on_wall=True)
    f.deco(cs7("telescope", 1, 2), 17, 27)
    f.look(19, 24, "A span of night-blue stone, inlaid with gold stars, crosses a well of stars before the eye.",
           "It is one stride wide. Far below it, the stars turn.")
    f.boss(*boss, ["starseer", "bigeyes", "bigeyes"],
           "The stars under the span go dark. The eye rises out of the well beside you, its servants at its side: "
           "the Starseer!")
    chests = [chest(N, "foot", 30, 31), chest(N, "eye_west", 8, 17, last=True), chest(N, "orrery", 24, 7, boss=True)]
    return f, {"arrival": [28, 25]}, chests, {"depth": depth(f, "vaults_far", "vaults_mid")}


def main() -> None:
    for build, head, roots in ((b1, "The Star Vaults B1: the star floor.\n", ["from_b2"]),
                               (b2, "The Star Vaults B2: the dark gallery.\n", ["from_b3"]),
                               (b3, "The Star Vaults B3: the eye.\n", None)):
        f, ents, chests, more = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=VAULT, roots=roots, backdrop="palace", extra=extra(f, more)))


if __name__ == "__main__":
    main()
