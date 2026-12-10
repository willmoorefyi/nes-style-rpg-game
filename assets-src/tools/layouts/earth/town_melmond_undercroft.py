"""Melmond's two cellar hatches into the Undercroft (docs/CLASSIC_SITES_PLAN.md 7.1 site 10, D-CS19; pass CS-3; the
design sheet ~/temp/ff-game/cs3/design/site_10.md 2). Each of the town's two ruins (`town_melmond.RUINS`, LANDMARKS)
gets a cellar hatch on its free floor cell (dx 2, dy 2), entered from the rubble in front of it (dx 2, dy 3): a town
door into `ert-undercroft-b1` (the named entrances `melmond_undercroft_a`, north, and `_b`, south, both in the town's
one walking component). The ruins' own texts stay; each hatch adds its look line.
"""
from __future__ import annotations

HATCH_LINES = ["A cellar hatch, its boards furred with grey rot. A sour mist breathes up through the cracks.",
               "A ladder goes down into the dark."]


def hatches(ruins: list[tuple[int, int]]) -> dict:
    """The hatches' objects, transitions, entrances and look cells, by ruin (north first)."""
    out = {"objects": [], "transitions": [], "entrances": {}, "inspect": []}
    for (rx, ry), (name, arrival), art in zip(ruins, (("melmond_undercroft_a", "arrival"), ("melmond_undercroft_b", "arrival_b")),
                                             ("cs3_ruin_hatch_a_0_0", "cs3_ruin_hatch_b_0_0")):
        hx, hy = rx + 2, ry + 2                        # the hatch set into the ruin's courtyard floor (CS-L116)
        out["objects"].append({"type": "deco", "parts": [[art]], "x": hx, "y": hy, "block": False})
        out["transitions"].append({"x": hx, "y": hy, "targetMap": "ert-undercroft-b1", "targetEntrance": arrival})
        out["entrances"][name] = [hx, hy + 1]
        out["inspect"].append({"x": hx, "y": hy, "text": list(HATCH_LINES)})
    return out
