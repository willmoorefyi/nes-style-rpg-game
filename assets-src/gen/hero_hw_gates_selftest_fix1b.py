"""Pass HW-S (sword hold, fix round 1b): the gates' selftest of the orchestrator's rulings R17 and R22, on the
synthetic hero of hero_hw_gates_selftest. Run by `hero_hw_gates.py selftest` after the WP5b cases.

R17, a two-hand row: the hero's `defend` (a 5 x 5 px fist in front, the rod down-left at 303.75) gets a second fist,
an `over_extra` rect below the weapon fist that covers the rod's slices 3 to 12, and the record's other hand on it.
  G15  without `two_hand` the rect fails `extra` and `start` (the rod first shows 12 px out); with it both pass, the
       walk starting past the second fist; hand px that hide the next 9 slices past the second fist still fail `start`
  G8   with `two_hand` each fist is a piece and the row passes; a row that is not a hand-set lock with a `why`, a
       record whose two fists do not touch, and a rect that is not on the second fist each fail `two_hand`; `px` is
       judged a fist: a 120 px second fist passes beside the 25 px fist (145 px together), a 132 px one fails
R22, G11: on a frame a native patch redrew, a family outside the hold tables whose placement moved is listed under
`patch grip` (old -> new), apart from the tiles that only differ by the patched px (`patch`).
"""
from __future__ import annotations

import copy

import numpy as np

from gen import hero_hw_gates_ext as GX
from gen import hero_hw_gates_selftest as GS
from gen import hero_hw_gates_table as GT
from gen import hero_hw_solve_intent as SI

CELL = 80
SECOND = [55, 43, 61, 50]           # the second fist's box: it touches the weapon fist's ([60, 38, 64, 42]) from below


def two_hand(base: dict, flag: bool = True, second: list | None = None) -> dict:
    """The hero with a second fist (the rect `second`) on `defend`'s hilt; `flag`: the row says `two_hand` (a
    hand-set lock)."""
    c, second = copy.deepcopy(base), second or SECOND
    fr, x = c["data"]["frames"]["defend"], np.zeros((CELL, CELL), bool)
    x[second[1]:second[3] + 1, second[0]:second[2] + 1] = True
    fr["xmask"], fr["fmask"] = x, fr["fmask"] | x
    fr["extra"], fr["other"] = [{"rect": list(second)}], {"vis": "full", "box": list(second)}
    c["over"]["defend"] = c["cut"]["defend"] = fr["fmask"]
    c["rows"]["defend"].update(keep=False, lock=True, why="R17: test", **({"two_hand": True} if flag else {}))
    return c


def _clauses(intent: dict, c: dict, gate: str) -> list[str]:
    return [x["clause"] for x in GT.judge(intent, c)[gate]["fails"] if x["frame"] == "defend"]


def _r17(intent: dict, base: dict) -> list[str]:
    f = []
    got = _clauses(intent, two_hand(base, False), "G15")
    if sorted(got) != ["extra", "start"]:
        f.append(f"G15 (R17): without `two_hand` a second fist over the rod must fail `extra` and `start`: {got}")
    c = two_hand(base)
    got = _clauses(intent, c, "G15") + _clauses(intent, c, "G8")
    if got:
        f.append(f"G15 / G8 (R17): a `two_hand` row with its second fist must pass: {got}")
    far = two_hand(base)
    fr = far["data"]["frames"]["defend"]
    fr["fmask"] = fr["fmask"].copy()
    fr["fmask"][51:59, 48:57] = True            # the weapon fist's own px, they say, hiding the rod past the second fist
    far["over"]["defend"] = far["cut"]["defend"] = fr["fmask"]
    if "start" not in _clauses(intent, far, "G15"):
        f.append(f"G15 (R17): a rod hidden past the outer fist must fail `start`: {_clauses(intent, far, 'G15')}")
    seeds = {"not a lock": lambda c: c["rows"]["defend"].pop("lock"),
             "fists apart": lambda c: c["data"]["frames"]["defend"]["other"].update(box=[10, 10, 14, 14]),
             "rect off the second fist": lambda c: c["data"]["frames"]["defend"]["extra"][0].update(rect=[40, 43, 61, 50])}
    for name, seed in seeds.items():
        c = two_hand(base)
        seed(c)
        if "two_hand" not in _clauses(intent, c, "G8"):
            f.append(f"G8 two_hand (R17): {name}: not caught: {_clauses(intent, c, 'G8')}")
    for rect, want in (([50, 43, 61, 52], False), ([50, 43, 61, 53], True)):      # a second fist of 120 / 132 px
        if ("px" in _clauses(intent, two_hand(base, second=rect), "G8")) != want:
            f.append(f"G8 px (R17): a second fist {rect} must {'fail' if want else 'pass'} `px` on its own")
    return f


def _r22(base: dict) -> list[str]:
    d = lambda family, **kw: {"class": "warrior", "family": family, "weapon": "w", "frame": "defend", **kw}  # noqa: E731
    diff = {"tiles": 3, "differences": [d("axe", placement={"x": [3, 5], "y": [7, 7]}, tile={"px": 30, "box": [1, 1, 9, 9]}),
                                        d("axe", tile={"px": 2, "box": [5, 5, 6, 6]}),
                                        d("sword", placement={"x": [3, 5]})]}
    _n, fails, _note, reports = GX.others(diff, [copy.deepcopy(base)], {("warrior", "defend")})
    if fails or [x["clause"] for x in reports] != ["patch grip", "patch", "patch"]:
        return [f"G11 (R22): reports {[x['clause'] for x in reports]}, fails {[x['clause'] for x in fails]}"]
    return []


def run() -> list[str]:
    intent = SI.load()
    base = GS.hero(intent)
    return _r17(intent, base) + _r22(base)
