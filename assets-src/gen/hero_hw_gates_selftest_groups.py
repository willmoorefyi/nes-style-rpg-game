"""Pass HW-F (the weapon families): the gates' selftest of the hold groups, on synthetic heroes (no atlas).

Run by `hero_hw_gates.py selftest` (tests/data/hwBladeGates.test.ts). The heroes are hero_hw_solve_selftest_groups':
a staff hero (a 56 px pole gripped at its middle: idle planted, the run and `evade` carried) and a haft hero (a
38 px rod gripped 30 px from its head: idle, the heavy swing with a second fist on the raise and the strike, a raised
`victory`). First the solver's own table of each hero is judged with the group's intent table and must pass every
gate (the rules are one set of functions). Then ONE failure a new rule is seeded and must be caught by the named gate
and clause:

  pole (hero_hw_gates_pole)
    G3 cross         the pole along its own forearm
    G4 plant         a planted frame's row that does not say `plant`
    G5 open          the planted `ready` opening a cast 56.25 degrees away, once `plantFree` is taken out (with it
                     the same step passes: `_plant_free`)
    G6 side          the pole hidden on the head side of the fist
    G6 pole          each side shows, but under 60 % of the pole
    G6 head          the head end hidden
    G6 handle        no fist px over the pole
    G7 plant         a pole too short above the fist to stand (minHead)
    G15 gap (head)   the pole hidden for 6 px toward the head and out again
  haft (hero_hw_gates_haft)
    G2 lower         the weapon gripped at the head (the retired carry's frames, 0.8 from the foot)
    G2 second        the second fist 6 px off the haft
    G2 hand          F3: the other fist of a one-hand frame under the head (a hand at the head)
    G4 fists         the haft 45 degrees off the line through the two fists
    G4 strike        the head above hand height at the impact
    G6 head          the hammer head hidden
    G15 gap          the walk not started past the outer fist (the frame read as one-handed)
  butt               F3: a second fist behind the grip is on the butt (G2 `second` and G4 `fists` pass, the line read
                     the other way round); past the butt's end by over `butt` px, or with no `butt` limit, it fails
  G8 two_hand        a solver-written `two_hand` row passes on a two-fist frame and fails off one
  G8 empty           an over cell another table of the sheet cut for the frame is no fault of a `back` row
  G9 layer           (F4, R24) a `front` row of a `frontHold` group: a fist free of the torso passes, one behind fails
  G11 group          (F4) a tile of another built group's row is listed, not failed; off its rows it fails `other`
"""
from __future__ import annotations

import copy

import numpy as np

from gen import hero_hw_gates_blade as GB
from gen import hero_hw_gates_ext as GX
from gen import hero_hw_gates_haft as GH
from gen import hero_hw_gates_table as GT
from gen import hero_hw_mid as HM
from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_groups as SG
from gen import hero_hw_solve_selftest as SS
from gen import hero_hw_solve_selftest_groups as SGS

CELL = 80


def hero(intent: dict, shape: dict, frames: list[dict]) -> dict:
    """A synthetic class as hero_hw_gates_data.load gives one, its rows the solver's own (all on `back`)."""
    data = SGS.data(intent, shape, frames)
    rows = SC.solve_class(intent, data)["rows"]
    return {"cls": "warrior", "mode": "table", "data": data, "faults": [], "band": False, "families": intent["families"],
            "rows": rows, "built": None, "bodies": {n: "0" * 8 for n in rows}, "cells": {},
            "placed": {n: {shape["id"]: {**{k: r[k] for k in ("x", "y", "a", "z")}, "moved": False}} for n, r in rows.items()},
            "over": {n: np.zeros((CELL, CELL), bool) for n in rows}, "cut": {n: None for n in rows},
            "raw": {n: data["frames"][n]["hmask"] for n in rows},
            "layer": {n: {"hand": "lead", "hand_z": "back", "exc": None, "why": True, "hands": ["lead"]} for n in rows}}


def staff(intent: dict) -> dict:
    frames = SGS.staff_frames() + [SS.frame("cast_gather", "cast", (20.5, 49.5), 13)]     # 146.25, carried
    return hero(intent, SGS.pole(), frames)


def haft(intent: dict) -> dict:
    return hero(intent, SGS.haft(), SGS.haft_frames())


def _move(c: dict, name: str, **to) -> None:
    """Change a row and the twin's placement of it together (the twin places what the row says)."""
    c["rows"][name].update(to)
    next(iter(c["placed"][name].values())).update({k: v for k, v in to.items() if k in ("x", "y", "a", "z")})


def _cover(c: dict, name: str, rows: slice, cols: slice) -> None:
    fr = c["data"]["frames"][name]
    fr["alpha"] = fr["alpha"].copy()
    fr["alpha"][rows, cols] = True


def _cross(c, intent):
    c["data"]["frames"]["run_a"]["rec"]["fore"] = 45.0             # the pole (45) on the forearm's line


def _plant_row(c, intent):
    del c["rows"]["ready"]["plant"]


def _open(c, intent):
    _move(c, "cast_gather", a=13)                                   # ready 90 planted -> cast_gather 146.25 carried
    intent["limits"]["continuity"]["plantFree"] = []


def _side(c, intent):
    _cover(c, "evade", slice(0, 28), slice(55, 66))                 # everything above the fist


def _share(c, intent):
    _cover(c, "evade", slice(15, 25), slice(55, 66))               # (F4) 13 of 23 px a side: over `sideShare`,
    _cover(c, "evade", slice(36, 46), slice(55, 66))               # together under `share`


def _pole_head(c, intent):
    _cover(c, "evade", slice(0, 8), slice(55, 66))


def _handle(c, intent):
    c["data"]["frames"]["evade"]["fmask"] = np.zeros((CELL, CELL), bool)


def _min_head(c, intent):
    c["data"]["ctx"]["plant"] = {"minHead": 40}                     # 30 px of pole stand above the fist


def _gap(c, intent):
    _cover(c, "evade", slice(10, 16), slice(55, 66))


def _lower(c, intent):
    s = c["data"]["ctx"]["shapes"][0]
    s["frames"] = HM.mid_frames(s["frames"], 0.8)                   # the carry grip: the fist under the head


def _second(c, intent):
    c["data"]["frames"]["heavy_raise"]["other"]["fist"] = [64.5, 10.0]


def _hand(c, intent):
    c["data"]["frames"]["victory"]["other"] = {"vis": "full", "fist": [60.5, 16.5], "box": [58, 14, 62, 18]}     # 6 px from the far end


def _fists(c, intent):
    _move(c, "heavy_raise", a=6)                                    # 67.5 in the window; the fists' line is 113.2


def _strike(c, intent):
    _move(c, "heavy_strike", a=3)                                   # 33.75: the head still 17 px above the hands


def _haft_head(c, intent):
    _cover(c, "victory", slice(8, 24), slice(56, 66))


def _one_hand(c, intent):
    del c["data"]["frames"]["heavy_raise"]["two_fist"]              # the second fist's px now break the haft


POLE = [("G3", "cross", _cross), ("G4", "plant", _plant_row), ("G5", "open", _open), ("G6", "side", _side),
        ("G6", "pole", _share), ("G6", "head", _pole_head), ("G6", "handle", _handle), ("G7", "plant", _min_head),
        ("G15", "gap (head)", _gap)]
HAFT = [("G2", "lower", _lower), ("G2", "second", _second), ("G2", "hand", _hand), ("G4", "fists", _fists), ("G4", "strike", _strike),
        ("G6", "head", _haft_head), ("G15", "gap", _one_hand)]


def _seeded(name: str, intent: dict, make, seeds: list) -> list[str]:
    out = []
    clean = GT.judge(intent, make(intent))
    bad = [f"{g} {x['frame']} {x['clause']}: {x['why']}" for g, r in clean.items() for x in r["fails"]]
    if bad:
        out.append(f"{name}: the solver's own table fails its gates: {bad[:4]}")
    for gate, clause, seed in seeds:
        mine, c = copy.deepcopy(intent), make(intent)
        seed(c, mine)
        got = [x["clause"] for x in GT.judge(mine, c)[gate]["fails"]]
        if clause not in got:
            out.append(f"{name}: the seeded {gate} `{clause}` was not caught (that gate found {got})")
    return out


def _butt(intent: dict) -> list[str]:
    """The strike's fist at (12.5, 46.5), the haft level (0): the 38 px rod has 8 px of butt behind the grip."""
    lim, head, rod = intent["limits"]["twoFist"], intent["limits"]["head"], SGS.haft()
    fr = lambda dx: SGS.second_fist(SS.frame("heavy_strike", "attack_heavy", (12.5, 46.5), 0, 0.0), (12.5 + dx, 46.5))     # noqa: E731
    faults = lambda dx, lm=lim: ([x["clause"] for x in GH.second_fist(lm, head, fr(dx), 12.5, 46.5, 0, rod)]     # noqa: E731
                                 + [x["clause"] for x in GH.line(lm, fr(dx), 0)])
    out = [] if not faults(6) else [f"butt: a second fist 6 px behind the grip, on the butt, was refused: {faults(6)}"]
    if faults(14) != ["second"]:
        out.append(f"butt: a second fist 14 px behind the grip (the butt ends at 8, `butt` {lim['butt']}) must fail G2 second: {faults(14)}")
    strict = {k: v for k, v in lim.items() if k != "butt"}
    if faults(6, strict) != ["second", "fists"]:
        out.append(f"butt: with no `butt` limit a fist behind the grip fails G2 second and G4 fists: {faults(6, strict)}")
    return out


def _two_hand(intent: dict) -> list[str]:
    fr = next(f for f in SGS.haft_frames() if f["name"] == "heavy_raise")
    row = {"x": 55.5, "y": 14.5, "a": 10, "z": "front", "two_hand": True}
    out = [] if not list(GB.two_hand(fr, row)) else ["two_hand: a solver-written row on a two-fist frame was refused"]
    if not list(GB.two_hand({**fr, "two_fist": False}, row)) or not list(GB.two_hand({**fr, "extra": []}, row)):
        out.append("two_hand: off a two-fist frame it needs a hand-set lock; on one, a rect on the second fist")
    return out


def _plant_free(intent: dict) -> list[str]:
    """The same 56.25 degree opening step as `_open`, with `plantFree` in place: the pole is lifted, G5 passes."""
    c = staff(intent)
    _move(c, "cast_gather", a=13)
    got = [x["clause"] for x in GT.judge(intent, c)["G5"]["fails"]]
    return [f"plantFree: a planted frame opening a carried one failed G5 {got}"] if got else []


def _empty(intent: dict) -> list[str]:
    c = staff(intent)
    c["over"]["ready"] = c["data"]["frames"]["ready"]["hmask"]       # the cell holds the fist: cut for another table
    out = [] if any(x["clause"] == "empty" for x in GT.judge(intent, c)["G8"]["fails"]) else \
        ["empty: px in the over cell of a `back` row with no other table must fail"]
    c["over_other"] = {"ready"}
    if GT.judge(intent, c)["G8"]["fails"]:
        out.append("empty: an over cell another table of the sheet cut was held against a `back` row")
    c["over_other"] = set()                            # (F4) or the frame's own row inside another animation
    c["rows"]["ready@walk"] = {**c["rows"]["run_a"], "z": "front", "over": True}
    if any(x["frame"] == "ready" for x in GT.judge(intent, c)["G8"]["fails"]):
        out.append("empty: the over cell of `ready@walk`'s front row was held against the `back` row of `ready`")
    return out


def _front(intent: dict) -> list[str]:
    """G9 (F4, ruling R24): a `front` row of a `frontHold` group passes on a fist drawn free of the torso and fails
    on one drawn behind it (the row then needs a hand-set lock with a why)."""
    out = []
    for side, want in (("free", False), ("behind", True)):
        c = staff(intent)
        fr = c["data"]["frames"]["evade"]
        fr["side"] = side
        _move(c, "evade", z="front")
        c["rows"]["evade"]["over"], c["over"]["evade"] = True, fr["fmask"]
        got = any(x["clause"] == "layer" for x in GT.judge(intent, c)["G9"]["fails"])
        if got != want:
            out.append(f"front: a `front` row on a lead fist drawn `{side}` must {'fail' if want else 'pass'} G9")
    return out


def _group(intent: dict) -> list[str]:
    """G11 (F4): a differing tile of a family another built group of the sheet holds is listed (`group`) on a frame
    with a row in that group's table and fails `other` on any other frame."""
    c = {**staff(intent), "group_rows": {"sword": {"evade", "ready@walk"}}}
    d = [{"class": "warrior", "family": "sword", "weapon": "long_sword", "frame": f, "row": r, "tile": {"px": 9, "box": [1, 1, 5, 5]}}
         for f, r in (("evade", "evade"), ("ready", "walk"), ("run_a", "run"))]
    _n, fails, _note, reports = GX.others({"tiles": 3, "differences": d}, [c])
    got = ([x["frame"] for x in reports if x["clause"] == "group"], [x["frame"] for x in fails if x["clause"] == "other"])
    return [] if got == (["evade", "ready"], ["run_a"]) else [f"group: another group's rows are listed, the rest fails: {got}"]


def run() -> list[str]:
    staff_intent, haft_intent = SG.load("staff"), SG.load("haft")
    return (_seeded("pole", staff_intent, staff, POLE) + _seeded("haft", haft_intent, haft, HAFT)
            + _butt(haft_intent) + _two_hand(haft_intent) + _plant_free(staff_intent) + _empty(staff_intent) + _front(staff_intent)
            + _group(staff_intent))
