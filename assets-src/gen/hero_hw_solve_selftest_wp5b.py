"""Pass HW-S (sword hold, WP5b): the selftest of the orchestrator's rulings R11 and R13 to R16 in the solver, on the
synthetic hero of hero_hw_solve_selftest (no atlas, no record file). Run by `hero_hw_blade_hold.py selftest`.

  piece    (R11) hero_hw_blade.fist_piece: stray hand px at the box edge are dropped, the piece on the fist centre is
           kept; a centre on no hand px takes the nearest piece; no centre, no change. The solver's fist mask
           (hero_hw_solve_limits.fist_mask) is that one piece plus its `over_extra` rects
  planted  (R13) a kneel fist 8 px over the ground line: the "tip on the ground in front" window has no angle that
           stays out of the ground, so held above the ground the frame is infeasible; read as planted it takes the
           flat window (337.5 to 22.5) and is solved, at most 2 px under the line. The rule is the kneel frames' only
  lock     (R14) a frame whose pick breaks only continuity with a (fixed) neighbour is a `lock` row `by: solver` with
           a `why`, at a pick inside its own window; the neighbour's hand-set lock is untouched
  loose    (R15) a weapon hand that cannot hold is solved like any other: a passing placement is kept, a failing one
           re-solved, and the row says `loose_hand`
  stands   (R16) an infeasible frame's row carries `skip` (no row in the table): hero_hw_solve_selftest_wp5 `stands`
           and `planted` above; a hold tool that reads tables back drops a `by: solver` lock (hero_hw_blade_hold._locks)
"""
from __future__ import annotations

import numpy as np

from gen import hero_hw_blade as HB
from gen import hero_hw_solve as SV
from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_limits as SL
from gen import hero_hw_solve_selftest as SS

CELL = 80


def _piece() -> list[str]:
    m = np.zeros((CELL, CELL), bool)
    m[38:43, 18:23] = True                                  # the fist: 5 x 5 px round (20.5, 40.5)
    m[36, 24:26] = True                                     # 2 stray px of a neighbouring part at the box's corner
    f = []
    got = HB.fist_piece(m, [20.5, 40.5])
    if int(got.sum()) != 25 or got[36, 24]:
        f.append(f"piece: the stray px were kept ({int(got.sum())} px)")
    hole = m.copy()
    hole[40, 20] = False                                    # the centre px is a dither hole: the nearest px's piece
    if int(HB.fist_piece(hole, [20.5, 40.5]).sum()) != 24:
        f.append("piece: a centre on no hand px must take the nearest piece")
    if int(HB.fist_piece(m, [25.0, 36.5]).sum()) != 2:      # (the centre on the stray part: that part is the piece)
        f.append("piece: the piece is the one at the centre")
    if not (HB.fist_piece(m, None) == m).all() or HB.fist_piece(np.zeros_like(m), [1.0, 1.0]).any():
        f.append("piece: no centre (or no px) must change nothing")
    cell = np.zeros((CELL, CELL, 4), np.uint8)
    cell[30:50, 10:30, 3] = 255
    box, extra = [17, 36, 25, 43], [{"rect": [10, 30, 11, 31]}]
    one = SL.fist_mask(cell, m, box, extra, [20.5, 40.5])
    if int(one.sum()) != 25 + 4 or int(SL.fist_mask(cell, m, box, extra).sum()) != 27 + 4:
        f.append(f"piece: the solver's mask is the fist's piece plus its over_extra rects ({int(one.sum())} px)")
    return f


def _kneel(planted: bool) -> dict:
    """A kneel whose weapon fist hangs at rows 66-70 (8 px over the ground line, row 77), drawn today pointing down
    and forward at 303.75 from a point above the fist (as the thief's)."""
    fr = {**SS.frame("kneel", "kneel", (22.5, 68.5), 27), "planted": planted}
    return fr


def _planted(intent: dict) -> list[str]:
    f = []
    flat, tip = SI.rule_for(intent, "thief", "kneel", False, False, True), SI.rule_for(intent, "thief", "kneel", False, False)
    if flat["window"] != [337.5, 22.5] or flat["prefer"] != 0 or flat.get("tip") or not tip.get("tip") \
            or tip["window"] != [258.75, 326.25]:
        f.append(f"planted: the kneel's rules: {flat} / {tip}")
    if any(SI.rule_for(intent, "thief", n, False, False, True) is not SI.rule_for(intent, "thief", n, False, False)
           for n in ("kneel_in1", "defend", "hurt", "slash_follow")):
        f.append("planted: only kneel_in2, kneel and kneel_b have a planted rule")
    held = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [_kneel(False)]))
    if held["frames"]["kneel"]["status"] != "infeasible" or not held["rows"]["kneel"].get("skip", "").startswith("R16"):
        f.append(f"planted: held above the ground the low fist has a tip angle: {held['rows']['kneel']}")
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [_kneel(True)]))
    row, note = res["rows"]["kneel"], res["frames"]["kneel"]
    d = res and SL.sink({"foot": 76}, SS.rod(), row["y"], row["a"])
    if note["status"] != "solved" or not SV.inside(row["a"] * SV.STEP, 337.5, 22.5) or d > 2 or "skip" in row:
        f.append(f"planted: {row} ({note['status']}, {d} px under the line)")
    return f


def _lock(intent: dict) -> list[str]:
    """run_a is a hand-set lock at 180; run_b (56.25 today, a still fist) has no angle in the run's window within 90
    degrees of it. Its pick meets its own limits and breaks only that step: R14's lock row."""
    lock = {"x": 16.5, "y": 45.5, "a": 16, "z": "back", "over": False, "keep": True, "body": "0" * 8, "why": "t", "lock": True}
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [SS.frame("run_a", "run", (16.5, 45.5), 16, lock=lock),
                                                                 SS.frame("run_b", "run", (16.5, 45.5), 5)]))
    row, note = res["rows"]["run_b"], res["frames"]["run_b"]
    f = []
    if not (row.get("lock") is True and row.get("by") == "solver" and row.get("why", "").startswith("R14")
            and "continuity run_a -> run_b" in row["why"] and note["status"] == "locked" and "skip" not in row
            and SV.inside(row["a"] * SV.STEP, 315, 67.5)):
        f.append(f"lock: {row} ({note['status']})")
    if res["rows"]["run_a"] != lock:
        f.append(f"lock: the hand-set lock was changed: {res['rows']['run_a']}")
    return f


def _loose(intent: dict) -> list[str]:
    f = []
    ok = {**SS.frame("evade", "evade", (20.5, 30.5), 4), "can_hold": False}      # 45: inside evade's window
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [ok]))
    row, note = res["rows"]["evade"], res["frames"]["evade"]
    if not row["keep"] or row.get("loose_hand") is not True or note["status"] != "keep" or "skip" in row:
        f.append(f"loose: a passing loose hand was not kept and flagged: {row} ({note['status']})")
    bad = {**SS.frame("evade", "evade", (20.5, 30.5), 29), "can_hold": False}    # 326.25: outside the window
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [bad]))
    row, note = res["rows"]["evade"], res["frames"]["evade"]
    if row["keep"] or row.get("loose_hand") is not True or note["status"] != "solved" \
            or not SV.inside(row["a"] * SV.STEP, 11.25, 123.75):
        f.append(f"loose: a failing loose hand was not re-solved under the same limits: {row} ({note['status']})")
    if any("loose_hand" in r for n, r in res["rows"].items() if n != "evade"):
        f.append("loose: a hand that can hold was flagged")
    return f


def run() -> list[str]:
    intent = SI.load()
    return _piece() + _planted(intent) + _lock(intent) + _loose(intent)
