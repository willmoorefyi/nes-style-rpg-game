"""The Hermit's cellar (docs/CLASSIC_SITES_PLAN.md 7.1 site 18, cs18; band B5; playtest fix 4, CS-L182) ->
assets-src/maps/ord-hermit-cellar.yaml.

  python3 -I assets-src/tools/layouts/ordeal/hermit_cellar.py && python3 -I assets-src/tools/build_map.py ord-hermit-cellar

The user's round 4 asked "what is the point of the hermit's hut?". Under Oddo's floor, a cellar cut into the islet's
rock: his trial (M3). Five stones, each carved with a sign of the road that brought him from the Shadow Glen to this
islet (the moon of the glen by Crescent Lake, the dragons of Cardia, the roc's feather, the storm of the spire, the
fish of his islet), set in a ring round a sealed hatch. His journal on the desk tells the road in its order; walked in
that order the stones light one by one (a wrong stone puts them out), and the last opens the hatch: the box he kept of
his life in black (the site's reward). The journal's lines are also the ORDEAL band's hints: the Eyrie's rotten
bridge, the Stormspire's wheels. Quiet: no fights, no boss.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_ord_common import OUT, chest, cs5, deco_at, floor, table_lines  # noqa: E402

N = 18
W, H = 16, 14
LADDER = (7, 2)                                                # the ladder up to the hut (its foot (7, 3))
CACHE = (7, 8)                                                 # the sealed hatch in the ring's middle
TRIAL = "CS18_TRIAL"
# the road in Oddo's order, and where each stone lies in the ring (not in walking order)
ROAD = [("moon", (9, 6)), ("dragon", (4, 9)), ("feather", (10, 9)), ("storm", (5, 6)), ("fish", (7, 11))]
SIGN = {"moon": "a crescent moon", "dragon": "a coiled dragon", "feather": "a great feather",
        "storm": "a gust of wind", "fish": "a leaping fish"}
NOTE = ("Concept: a retired ninja's cellar cut into the islet's rock under his hut, where he keeps what he kept of his "
        "life in black.\n"
        "Distinct: dark cellar stone; five carved trial stones in a ring round a sealed hatch; a desk with a journal; "
        "the clan's shrine; barrels of salt fish.\n"
        "Topology: the ladder down from the hut -> the cellar (the trial: five stones in the journal's order) -> the "
        "hatch opens (the chest).")


def build():
    f = floor(N, "ord-hermit-cellar", "The Hermit's Cellar", W, H, "ordeal/hermit_cellar.py", "cellar",
              (OUT, "ord_hermit"))
    g = f.g
    g.carve(2, 4, 13, 12, "-")                                 # the cellar
    g.carve(3, 5, 11, 11, "_")                                 # the ring's swept floor
    g.faces(2)
    lx, ly = LADDER
    f.deco(cs5("cellar_ladder", 1, 2), lx, ly, on_wall=True, walkable_rows=[1])
    f.transitions += [{"x": lx, "y": ly + 1, "targetMap": "ord-hermit-hut", "targetEntrance": "hatch"}]
    # the trial: the stones, dark, lit one by one as they are walked in order (a display flag each, L26), all lit once
    # the trial is done (its flag)
    lit = [f"CS18_STONE_{k}" for k in range(len(ROAD))]
    for k, (sym, (x, y)) in enumerate(ROAD):
        f.deco(cs5(f"trial_stone_{sym}"), x, y, block=False)
        for pid, flag in ((f"cs18_lit_{sym}", lit[k]), (f"cs18_done_{sym}", TRIAL)):
            f.patch(pid, flag, [(x, y)], ground="_", objects=[deco_at(f"trial_stone_{sym}_lit", x, y, block=False)])
    f.sequences.append({"id": "cs18_trial", "cells": [list(c) for _, c in ROAD], "flag": TRIAL, "stepFlags": lit,
                        "text": ["The fish stone flares, and all five signs burn white.",
                                 "With a clank, the hatch in the middle of the ring swings open."],
                        "stepText": ["The sign under your feet glows."],
                        "resetText": ["The signs go dark. That was not the way Oddo came."]})
    # the cache: a sealed hatch, open once the trial is done, the box in it (the chest shows only then)
    cx, cy = CACHE
    f.deco(cs5("hut_hatch_shut"), cx, cy, block=False)
    f.patch("cs18_cache_open", TRIAL, [CACHE], ground="_", objects=[deco_at("hut_hatch_open", cx, cy, block=False)])
    f.look(cx, cy, {"condition": TRIAL, "text": ["The hatch stands open. Something lacquered sits in it."]},
           {"text": ["An iron-bound hatch set in the floor, with no ring and no keyhole.",
                     "The five stones round it face it."]})
    # the journal: the road in order, and the band's hints
    f.deco(cs5("scroll_desk", 2, 1), 10, 4)
    f.look(10, 4, "Oddo's journal lies open on the desk. \"The road that brought me here, as I walked it:\"",
           "\"Under the moon of the glen by the crescent lake I put down the clan's blade.\"",
           "\"The dragons of Cardia took me in, and taught me to sit still.\"",
           "\"At the roc's eyrie I won a feather, where the nest's bridge rots and drops a man to the wyvern king. "
           "Go there ready, or not at all.\"",
           "\"At the storm spire I walked out of the wind: shut its windows by their wheels, and it lets you walk.\"",
           "\"And last the fish of this islet fed me, and here I stayed. Walk my road, and what I kept is yours.\"")
    f.deco(cs5("ninja_shrine", 1, 2), 12, 4)
    f.look(12, 5, "The clan's shrine, its lacquer cracked with damp.", "A throwing star is pinned to it, rusted fast.")
    f.deco(cs5("fish_barrel"), 2, 12)
    f.deco(cs5("fish_barrel"), 13, 12)
    for k, (sym, (x, y)) in enumerate(ROAD):
        f.inspect.append({"x": x, "y": y, "text": [
            {"condition": TRIAL, "text": [f"The stone's sign, {SIGN[sym]}, burns a steady white."]},
            {"text": [f"A flat stone set in the floor, carved with {SIGN[sym]}.", "It is worn smooth by feet."]}]})
    f.npcs += [{**chest(N, "hermit", cx, cy, boss=True), "showIf": TRIAL}]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [LADDER[0], LADDER[1] + 2]}
    print(f.write_floor("The Hermit's Cellar: Oddo's trial.\n" + NOTE, ents, table=None, backdrop="cave", music="town"))


if __name__ == "__main__":
    main()
