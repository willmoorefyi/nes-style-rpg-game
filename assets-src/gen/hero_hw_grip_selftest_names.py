"""Pass HW-S (sword hold, WP5b): the selftest of rulings R9 and R10 in the grip record (hero_hw_grip_names.py), on
hero_hw_grip_selftest_apply's hand-written proposal. Run by hero_hw_grip_selftest_apply.selftest.

  R9   today's grip in the fist the answers call the other hand: the hands are exchanged, `crossed` and a `note`
       are set, the breathing drop carries the exchanged hands, `check` passes; a weapon hand drawn without a box
       takes the other hand's box the same way; today's grip on neither fist, or a hidden weapon hand, exchanges
       nothing
  R10  both hands on one box: recorded with one fist and box, each hand's own answers, a `note`; `check` passes
       without `crossed`, and still refuses two different boxes in the wrong order
"""
from __future__ import annotations

import copy

from gen import hero_hw_grip_apply as GA
from gen import hero_hw_grip_check as GC
from gen import hero_hw_grip_selftest_apply as SA

BODIES = {"ready": "aaaa0001", "idle_b": "aaaa0002", "attack": "aaaa0001"}
WANT = list(BODIES)


def _check(rec: dict, hand: str) -> list[str]:
    return GC.check_class(rec, BODIES, {n: [hand] for n in BODIES}, WANT)


def _r9() -> list[str]:
    fails = []
    # weaponHands gives `rear`; today's grip (20.2, 40.4) is in box 1, which the labellers call `lead` (the left-most)
    prop = SA.proposal()
    for f in prop["frames"].values():
        if "weapon_hand" in f:
            f["weapon_hand"] = ["rear"]
    rec, fl = GA.build(prop, SA.labels(SA.GOOD, copy.deepcopy(SA.GOOD)))
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or not r or (r["hands"]["rear"]["box"], r["hands"]["lead"]["box"], r.get("crossed")) != \
            ([17, 37, 23, 43], [47, 42, 53, 48], True) or not r.get("note", "").startswith("R9") \
            or r["hands"]["rear"]["fore"] != 0.0 or r["weapon"] != {"hand": "rear", "can_hold": True}:
        fails.append(f"R9: the hands are exchanged whole, crossed, with a note: {fl['unresolved']} {r}")
    else:
        b = rec["frames"]["idle_b"]
        if (b["hands"]["rear"]["box"], b.get("crossed"), b["source"]) != ([17, 38, 23, 44], True, "carried") \
                or "as its key ready" not in b.get("note", ""):
            fails.append(f"R9: the drop carries its key's exchanged hands: {b}")
        if _check(rec, "rear"):
            fails.append(f"R9: check refuses the exchanged record: {_check(rec, 'rear')}")
    # the weapon hand drawn but without a box (the knight's run_a): the other hand's box is the weapon fist
    nobox = {"lead": SA.hand(1, 9), "rear": {"box": "none", "vis": "partial"}}
    rec, fl = GA.build(prop, SA.labels(nobox, copy.deepcopy(nobox)))
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or not r or r["hands"]["rear"]["box"] != [17, 37, 23, 43] or r["hands"]["lead"]["box"] is not None \
            or r["hands"]["lead"]["vis"] != "partial" or not r.get("crossed") or _check(rec, "rear"):
        fails.append(f"R9: a weapon hand without a box takes the fist that holds today's grip: {fl['unresolved']} {r}")
    # today's grip on neither fist: nothing is exchanged (the solver moves the point into the labelled fist)
    away = copy.deepcopy(prop)
    away["frames"]["ready"]["placement"], away["frames"]["idle_b"]["placement"] = [30.0, 30.0], [30.0, 31.0]
    rec, fl = GA.build(away, SA.labels(SA.GOOD, copy.deepcopy(SA.GOOD)))
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or r.get("crossed") or "note" in r or r["hands"]["rear"]["box"] != [47, 42, 53, 48]:
        fails.append(f"R9: a grip on neither fist exchanges nothing: {r}")
    if "no_box" not in [u["kind"] for u in GA.build(away, SA.labels(nobox, copy.deepcopy(nobox)))[1]["unresolved"]]:
        fails.append("R9: a weapon hand without a box, today's grip elsewhere: still unresolved")
    # a hidden weapon hand: its point is inferred (today's placement) and is never exchanged for the other fist. Here
    # the inferred point lies on the lead fist, so the frame stays what it was before the ruling: `order`, unresolved
    gone = {"lead": SA.hand(1, 9), "rear": {"box": "none", "vis": "hidden"}}
    rec, fl = GA.build(prop, SA.labels(gone, copy.deepcopy(gone)))
    if "ready" in rec["frames"] or [u["kind"] for u in fl["unresolved"]] != ["order", "key"]:
        fails.append(f"R9: a hidden weapon hand is not exchanged: {fl['unresolved']}")
    return fails


def _r10() -> list[str]:
    fails = []
    same = {"lead": SA.hand(1, 9), "rear": SA.hand(1, 7, side="front")}
    rec, fl = GA.build(SA.proposal(), SA.labels(same, copy.deepcopy(same)))
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or not r or r["hands"]["lead"]["box"] != r["hands"]["rear"]["box"] \
            or r["hands"]["lead"]["fist"] != r["hands"]["rear"]["fist"] or r.get("crossed") \
            or (r["hands"]["lead"]["fore"], r["hands"]["rear"]["fore"], r["hands"]["rear"]["side"]) != (0.0, 315.0, "front") \
            or not r.get("note", "").startswith("R10"):
        fails.append(f"R10: both hands on one box is a two-hand grip: {fl['unresolved']} {r}")
    else:
        b = rec["frames"]["idle_b"]
        if b["hands"]["lead"]["box"] != b["hands"]["rear"]["box"] or b["hands"]["lead"]["box"] != [17, 38, 23, 44]:
            fails.append(f"R10: the drop carries the shared box: {b}")
        if _check(rec, "lead"):
            fails.append(f"R10: check refuses a shared box: {_check(rec, 'lead')}")
        bad = copy.deepcopy(rec)
        bad["frames"]["ready"]["hands"]["rear"].update(box=[10, 37, 16, 43], fist=[13.5, 40.5])
        if not any("not left of rear" in ln for ln in _check(bad, "lead")):
            fails.append("R10: two different boxes in the wrong order are still refused")
    return fails


def selftest() -> list[str]:
    return _r9() + _r10()
