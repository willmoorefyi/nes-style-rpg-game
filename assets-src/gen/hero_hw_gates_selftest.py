"""Pass HW-S (sword hold, WP4): the gates' selftest, on a synthetic hero (no atlas, no record file).

Run by `hero_hw_gates.py selftest` (tests/data/hwBladeGates.test.ts). The hero and the weapon are the solver
selftest's (hero_hw_solve_selftest: a torso block, a 5 x 5 px fist a frame, a 3 px wide rod): idle and the slash loop
on `back`, plus a `defend` in front of the body with its fist mask. First the solver's own table of that hero is
judged and must pass every gate: a row the solver wrote meets the limits by definition (one set of functions). Then
one fault a gate is seeded and each must be caught, by the named gate and clause:

  G1  a hold row whose `body` is not the frame's digest; a line of the grip record check
  G2  a grip point outside the fist box
  G3  a blade folded back over its forearm
  G4  a strike hanging down (outside its window); a strike off the line of the sword arm; a `lock` without a `why`
  G5  a 67.5 degree step out of the opening `ready`
  G6  a blade behind the body; in front, a guard under the fist is REPORTED and fails nothing (ruling R2)
  G7  a shape under the ground line; a hold the ground rule moves
  G8  an over cell with px outside the fist box; an over cell on a `back` hold; a mask of 122 px (121, a 9 px box
      grown 1 px, passes: ruling R3)
  G9  a `front` row on a hand whose layer is `back`, with no exception
  G10 a twin that places the weapon 1 px off the row
  G11 a tile outside the hold tables that differs from the snapshot; a `keep` row that moved; (passing: a `keep`
      row that differs only inside its fist box, a solved row). Ruling R4: a `keep` row's tile of another art shape
      or another animation that moved, and a frame a native patch redrew, are listed and fail nothing; the
      reference tile (the longest shape, the frame's own animation) still fails
  G12 a failing manifest check
  G13 one fault a clause of the patch rules (hero_hw_patch_selftest lists them); a patch recipe that cannot be read
  G14 a table that does not rebuild
  G15 a blade that passes behind a limb and shows again; a blade that first shows 12 px out; an `over_extra`
      region ahead of the grip
"""
from __future__ import annotations

import copy
import tempfile
from pathlib import Path

import numpy as np

from gen import hero_hw_gates_ext as GX
from gen import hero_hw_gates_table as GT
from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_selftest as SS

CELL = 80


def hero(intent: dict) -> dict:
    """The synthetic class as hero_hw_gates_data.load gives one, its rows the solver's own."""
    front = SS.frame("defend", "defend", (62.5, 40.5), 27, z="front")       # held out past the torso, drawn in front
    data = SS.data(intent, SS.slash() + [front])
    rows = SC.solve_class(intent, data)["rows"]
    frames = data["frames"]
    for fr in frames.values():
        fr["rec"]["fore"] = fr["rec"]["fore"] if fr["name"] == "slash_wind" else None
    is_front = {n: rows[n]["z"] == "front" for n in rows}
    return {"cls": "warrior", "mode": "table", "data": data, "faults": [], "band": False, "families": intent["families"],
            "rows": rows, "built": None, "bodies": {n: "0" * 8 for n in rows}, "cells": {},
            "placed": {n: {"rod": {**{k: r[k] for k in ("x", "y", "a", "z")}, "moved": False}} for n, r in rows.items()},
            "over": {n: frames[n]["fmask"] if is_front[n] else np.zeros((CELL, CELL), bool) for n in rows},
            "cut": {n: frames[n]["fmask"] if is_front[n] else None for n in rows},
            "raw": {n: frames[n]["hmask"] for n in rows},
            "layer": {n: {"hand": "lead", "hand_z": "back", "exc": "front" if is_front[n] else None, "why": True,
                          "hands": ["lead"]} for n in rows}}


def _move(c: dict, name: str, **to) -> None:
    """Change a row and the twin's placement of it together (the twin places what the row says)."""
    c["rows"][name].update(to)
    c["placed"][name]["rod"].update(to)


def _g2(c):
    _move(c, "ready", x=c["rows"]["ready"]["x"] + 4)


def _g3(c):
    c["data"]["frames"]["ready"]["rec"]["fore"] = 180.0             # the blade (22.5) 157.5 off its forearm


def _g4_window(c):
    _move(c, "slash_strike", a=26)                                   # 292.5: the strike hangs down


def _g4_arm(c):
    c["data"]["frames"]["slash_strike"]["rec"]["fore"] = 45.0       # the arm points up-left, the blade (337.5) down-left


def _g4_lock(c):
    c["rows"]["slash_strike"]["lock"] = True


def _g5(c):
    _move(c, "slash_b1", a=8)                                        # ready 22.5 -> 90: a 67.5 step out of the guard


def _g6_blade(c):
    c["data"]["frames"]["ready"]["alpha"][20:77, 0:51] = True       # the body now covers the whole blade


def _g6_guard(c):
    c["over"]["defend"] = c["over"]["defend"].copy()
    c["over"]["defend"][32:49, 54:71] = True                         # a 17 x 17 px "fist": the guard is under it


def _g7_under(c):
    c["data"]["ctx"]["foot"] = 66                                    # the ground line 10 px higher: the follow sinks


def _g7_moved(c):
    p = c["placed"]["slash_follow"]["rod"]
    p.update(a=p["a"] + 1, moved=True)


def _g8_box(c):
    c["over"]["defend"] = c["over"]["defend"].copy()
    c["over"]["defend"][10:13, 10:13] = True


def _g8_back(c):
    c["over"]["ready"] = c["data"]["frames"]["ready"]["fmask"]


def _g9(c):
    c["layer"]["defend"]["exc"] = None


def _g10(c):
    c["placed"]["ready"]["rod"]["x"] += 1


def _g15_gap(c):
    c["data"]["frames"]["ready"]["alpha"][:, 6:12] = True           # a limb across the middle of the blade


def _g15_start(c):
    c["data"]["frames"]["ready"]["alpha"][:, 9:30] = True           # the body hides the first 12 px; the tip shows


def _g15_extra(c):
    x = np.zeros((CELL, CELL), bool)
    x[45:52, 50:57] = True                                           # an `over_extra` region ahead of the fist
    fr = c["data"]["frames"]["defend"]
    fr["xmask"], fr["fmask"] = x, fr["fmask"] | x
    c["over"]["defend"] = c["cut"]["defend"] = fr["fmask"]
    fr["extra"] = [{"rect": [50, 45, 56, 51]}]


def _g8_px(c, n: int = 122):
    """R3: a 9 x 9 px fist box, its over cell the box grown 1 px (121 px), plus the px that make `n`."""
    fr, m = c["data"]["frames"]["defend"], np.zeros((CELL, CELL), bool)
    fr["rec"]["box"] = [58, 36, 66, 44]
    m[35:46, 57:68] = True
    m[46, 57:57 + n - 121] = True
    fr["fmask"] = c["over"]["defend"] = c["cut"]["defend"] = c["raw"]["defend"] = m


SEEDS = [("G2", "box", _g2), ("G3", "wrist", _g3), ("G4", "window", _g4_window), ("G4", "arm", _g4_arm),
         ("G4", "lock", _g4_lock), ("G5", "open", _g5), ("G6", "blade", _g6_blade), ("G8", "px", _g8_px),
         ("G7", "under", _g7_under), ("G7", "moved", _g7_moved), ("G8", "box", _g8_box), ("G8", "empty", _g8_back),
         ("G9", "layer", _g9), ("G10", "twin", _g10), ("G15", "gap", _g15_gap), ("G15", "start", _g15_start),
         ("G15", "extra", _g15_extra)]


def _ext(base: dict) -> list[str]:
    """G1, G11-G14: the readers of hero_hw_gates_ext."""
    f = []
    stale = copy.deepcopy(base)
    stale["rows"]["ready"]["body"] = "deadbeef"
    got = GX.record(["warrior idle_b: stale: body 1 but the atlas frame is 2 (re-measure)", "monk ready: not judged"], 1, [stale])[1]
    if sorted((x["frame"], x["clause"]) for x in got) != [("idle_b", "record"), ("ready", "stale")]:
        f.append(f"G1: a stale row and a record check line were not both caught: {got}")
    if GX.record([], 1, [base])[1]:
        f.append("G1: the clean table fails")
    keep = next(n for n, r in base["rows"].items() if r["keep"] and r["z"] == "back")
    solved = next(n for n, r in base["rows"].items() if not r["keep"])
    box = base["data"]["frames"]["defend"]["rec"]["box"]
    base["rows"]["defend"]["keep"] = True
    d = lambda frame, family="sword", **kw: {"class": "warrior", "family": family, "weapon": "rod", "frame": frame, **kw}   # noqa: E731
    ok = {"tiles": 9, "differences": [d(solved, placement={"index": [1, 2]}, tile={"px": 40, "box": [0, 0, 70, 70]}),
                                      d("defend", placement={"patch_px": [9, 25]},
                                        tile={"px": 9, "box": [box[0] - 1, box[1], box[2], box[3] + 1]})]}
    if GX.others(ok, [base])[1]:
        f.append(f"G11: a solved row and a `keep` row changed inside its fist box must pass: {GX.others(ok, [base])[1]}")
    bad = {"tiles": 9, "differences": [d("ready", family="axe", tile={"px": 3, "box": [1, 1, 2, 2]}),
                                       d(keep, placement={"x": [3, 4]}), d(keep, tile={"px": 2, "box": [5, 5, 6, 6]}),
                                       d("defend", tile={"px": 30, "box": [box[0] - 4, box[1], box[2], box[3]]})]}
    got = [x["clause"] for x in GX.others(bad, [base])[1]]
    if got != ["other", "keep", "keep", "keep"]:
        f.append(f"G11: seeded differences gave {got}")
    # R4: the same `keep` differences on another art shape, or in another animation that shows the frame, and any
    # tile of a frame a native patch redrew, are allowed and listed; on the reference tile they still fail
    r4 = copy.deepcopy(base)
    r4.update(shape_of={"rod": "rod", "stub": "stub"}, own={keep: "idle"}, shows={keep: ["idle", "walk"]})
    lst = {"tiles": 9, "differences": [d(keep, placement={"x": [3, 4]}, weapon="stub", row="idle"),
                                       d(keep, placement={"z": ["back", "front"]}, row="walk"),
                                       d(keep, tile={"px": 2, "box": [5, 5, 6, 6]}, row="walk"),
                                       d(solved, family="axe", tile={"px": 3, "box": [1, 1, 2, 2]}),
                                       d(keep, placement={"x": [3, 4]}, row="idle"),
                                       d(keep, placement={"x": [3, 4]}, row="cast")]}
    _n, fails, _note, reports = GX.others(lst, [r4], {("warrior", solved)})      # `solved`'s art was patched
    if [x["clause"] for x in reports] != ["shape", "animation", "animation", "patch"] \
            or [x["clause"] for x in fails] != ["keep", "keep"]:
        f.append(f"G11 (R4): reports {[x['clause'] for x in reports]}, fails {[x['clause'] for x in fails]}")
    if not GX.manifest(1, "hero_hw_frames: warrior ready differs from the baseline (body)")[1] or GX.manifest(0, "OK\nbatch a: 1")[1]:
        f.append("G12: a failing manifest check must fail, a passing one pass")
    with tempfile.TemporaryDirectory() as tmp:
        if GX.redraw(Path(tmp)) != (0, [], "no patches"):
            f.append("G13: no patch layer must read `no patches`")
        (Path(tmp) / "assets-src" / "gen").mkdir(parents=True)
        # WP8a: the gate reads a patch layer (never passes it unread): a recipe it cannot read as patches fails
        (Path(tmp) / "assets-src" / "gen" / "hero_hw_patch.yaml").write_text("no_such_class:\n  kneel: {file: x.png}\n")
        if {x["clause"] for x in GX.redraw(Path(tmp))[1]} != {"recipe"}:
            f.append("G13: a patch recipe of an unknown class with a bad row was not flagged")
    from gen import hero_hw_patch_selftest as PS          # WP8a: one seeded failure a G13 clause
    f += [f"G13: {x}" for x in PS.run()]
    got = GX.rebuild(1, "hero_hw_blade_hold check: warrior: the committed table is not what the records give\n")[1]
    if [x["cls"] for x in got] != ["warrior"] or GX.rebuild(0, "hero_hw_blade_hold check: OK (0 tables in x: nothing to rebuild)\n")[1]:
        f.append(f"G14: a table that does not rebuild must fail, a clean check pass: {got}")
    return f


def run() -> list[str]:
    intent = SI.load()
    base = hero(intent)
    fails = [f"clean: {g} fails on the solver's own table: {[x['why'] for x in r['fails']][:3]}"
             for g, r in GT.judge(intent, base).items() if r["fails"]]
    fails += [f"clean: {g} checked nothing" for g, r in GT.judge(intent, base).items() if not r["checks"]]
    for gate, clause, seed in SEEDS:
        c = copy.deepcopy(base)
        seed(c)
        got = GT.judge(intent, c)[gate]["fails"]
        if not any(x["clause"] == clause for x in got):
            fails.append(f"{gate} {clause} ({seed.__name__}): not caught; {gate} gave {[(x['frame'], x['clause']) for x in got]}")
    # R2: the guard under the fist is measured and listed (`reports`), and fails nothing
    c = copy.deepcopy(base)
    _g6_guard(c)
    g6 = GT.judge(intent, c)["G6"]
    if not any(x["clause"] == "guard" for x in g6["reports"]) or any(x["clause"] == "guard" for x in g6["fails"]):
        fails.append(f"G6 guard (R2): reports {[x['clause'] for x in g6['reports']]}, fails {[x['clause'] for x in g6['fails']]}")
    # R3: 121 px (a 9 px box grown 1 px) is a mask; the seed above is 122
    c = copy.deepcopy(base)
    _g8_px(c, 121)
    if any(x["clause"] == "px" for x in GT.judge(intent, c)["G8"]["fails"]) or intent["limits"]["mask"]["max"] != 121:
        fails.append("G8 px (R3): a 121 px mask must pass")
    return fails + _ext(base)
