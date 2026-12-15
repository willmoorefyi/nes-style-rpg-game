"""Pass HW-S (sword hold, WP5b): the gates' selftest of the orchestrator's rulings R11, R12, R14 and R16, on the
synthetic hero of hero_hw_gates_selftest. Run by `hero_hw_gates.py selftest` after that module's cases.

  G8  (R11) an over cell with a second piece inside the fist box (stray hand px of a neighbouring part) fails `piece`;
      the cutter (hero_hw_blade.over_mask) does not cut one: on a cell with such px it gives the fist's piece alone
  G5  (R14) a step over the limit one of whose rows is a `lock` row is listed (`reports`), not failed; the same step
      between unlocked rows fails (hero_hw_gates_selftest `_g5`)
  G5  (R16) a frame with no row is judged where the game draws it today: its neighbour's step to it is checked
      against today's placement, and a step that was fine against the row fails against a different placement
  G11 (R12) a `keep` row's tile that differs past the fist box grown 1 px but inside the old fist patch's box passes;
      past the box of both it fails
"""
from __future__ import annotations

import copy

import numpy as np

from gen import hero_hw_blade as HB
from gen import hero_hw_gates_ext as GX
from gen import hero_hw_gates_selftest as GS
from gen import hero_hw_gates_table as GT
from gen import hero_hw_solve_intent as SI

CELL = 80
HAND = (240, 190, 150)


def _piece(intent: dict, base: dict) -> list[str]:
    f = []
    c = copy.deepcopy(base)
    box = c["data"]["frames"]["defend"]["rec"]["box"]
    c["over"]["defend"] = c["over"]["defend"].copy()
    c["over"]["defend"][box[1] - 1, box[2] + 1] = True       # one px at the grown box's corner, off the 5 x 5 fist
    c["over"]["defend"][box[1] + 1:box[3], box[0] + 1:box[2]] = True
    c["over"]["defend"][box[1], box[2]] = False              # ... and not touching it
    got = [x["clause"] for x in GT.judge(intent, c)["G8"]["fails"]]
    if "piece" not in got:
        f.append(f"G8 piece (R11): a second piece was not caught: {got}")
    cell = np.zeros((CELL, CELL, 4), np.uint8)
    cell[30:50, 10:40, 3] = 255
    cell[38:43, 17:22, :3] = HAND                            # the fist, round (19.5, 40.5): with its ring, 7 x 7 px
    cell[40, 25, :3] = HAND                                  # a stray hand-colour px at the box's right edge, 2 px off
    rec = {"hands": {"lead": {"vis": "full", "fist": [19.5, 40.5], "box": [16, 36, 24, 44]}}, "weapon": {"hand": "lead"}}
    m = HB.over_mask(cell, rec, [list(HAND)])
    both = HB.over_mask(cell, {**rec, "hands": {"lead": {**rec["hands"]["lead"], "fist": None}}}, [list(HAND)])
    if GT.pieces(m) != 1 or int(m.sum()) != 49 or m[40, 25] or GT.pieces(both) != 2 or int(both.sum()) != 55:
        f.append(f"G8 piece (R11): the cutter's mask is {GT.pieces(m)} pieces, {int(m.sum())} px "
                 f"(without the fist centre: {GT.pieces(both)} pieces, {int(both.sum())} px)")
    return f


def _g5(intent: dict, base: dict) -> list[str]:
    f = []
    c = copy.deepcopy(base)
    GS._move(c, "slash_b1", a=8)                              # ready 22.5 -> 90: 67.5 out of the opening guard
    c["rows"]["slash_b1"].update(lock=True, why="R14: test", by="solver")
    g5 = GT.judge(intent, c)["G5"]
    if any(x["frame"] == "slash_b1" for x in g5["fails"]) or not any(x["clause"] == "open" for x in g5["reports"]):
        f.append(f"G5 (R14): a lock row's step: fails {[(x['frame'], x['clause']) for x in g5['fails']]}, "
                 f"reports {[(x['frame'], x['clause']) for x in g5['reports']]}")
    # R16: slash_b1 has no row; the game draws it today at 90 (not at its row's angle): the opening step fails there
    c = copy.deepcopy(base)
    del c["rows"]["slash_b1"]
    if GT.judge(intent, c)["G5"]["fails"]:
        f.append("G5 (R16): a frame with no row, drawn today where its row was, must pass")
    c["data"]["frames"]["slash_b1"]["todays"][0]["a"] = 8
    got = [(x["frame"], x["clause"]) for x in GT.judge(intent, c)["G5"]["fails"]]
    if ("slash_b1", "open") not in got:
        f.append(f"G5 (R16): a frame with no row is judged at today's placement: {got}")
    return f


def _g11(base: dict) -> list[str]:
    c = copy.deepcopy(base)
    box = c["data"]["frames"]["defend"]["rec"]["box"]
    c["rows"]["defend"]["keep"] = True
    c["old_patch"] = {"defend": [box[0] - 1, box[1] + 2, box[2] + 3, box[3] + 4]}      # the old patch reached past the fist
    d = lambda tb: {"tiles": 1, "differences": [{"class": "warrior", "family": "sword", "weapon": "rod",     # noqa: E731
                                                 "frame": "defend", "tile": {"px": 9, "box": tb}}]}
    f = []
    if GX.others(d([box[0] - 1, box[1] - 1, box[2] + 3, box[3] + 4]), [c])[1]:
        f.append("G11 (R12): a difference inside the fist box grown 1 px and the old patch's box must pass")
    if [x["clause"] for x in GX.others(d([box[0] - 1, box[1] - 1, box[2] + 4, box[3] + 4]), [c])[1]] != ["keep"]:
        f.append("G11 (R12): a difference past the old patch's box must fail")
    c["old_patch"] = {"defend": None}                            # no old patch: the fist box grown 1 px alone
    if [x["clause"] for x in GX.others(d([box[0] - 1, box[1] - 1, box[2] + 3, box[3] + 4]), [c])[1]] != ["keep"]:
        f.append("G11 (R12): without an old patch the fist box grown 1 px is the limit")
    return f


def run() -> list[str]:
    intent = SI.load()
    base = GS.hero(intent)
    return _piece(intent, base) + _g5(intent, base) + _g11(base)
