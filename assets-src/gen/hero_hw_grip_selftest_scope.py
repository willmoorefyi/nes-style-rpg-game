"""Pass HW-F (the other weapon families, F1): the selftest of the grip record's profile sets, on hand-written data.
Run by hero_hw_grip_selftest.selftest. No file of the repo is read.

  scope     the sword set is what it was (no frame of another attack profile); a profile set is the drawn keys and
            the bridges of the named profiles only, and a profile with a key missing gives nothing
  context   the record's `ready` as numbered candidates (one a boxed hand, both hands on one box one candidate, a
            hidden hand none); a record of another body is refused
  add       `apply --add`: build() carries <p>_b1 from the record's `ready` and <p>_b2 from the labelled key, leaves
            `ready` out of the result; `added` puts the new frames after the record's lines, which keep their
            bytes, and replaces a frame the file already has where it stands
"""
from __future__ import annotations

import copy
import json

from gen import hero_hw_grip_apply as GA
from gen import hero_hw_grip_propose as GP
from gen import hero_hw_grip_scope as GSC
from gen import hero_hw_grip_selftest_apply as SA

KEYS = ["ready", "cast", "kneel", "slash_wind", "slash_strike", "slash_follow", "heavy_raise", "heavy_strike",
        "heavy_follow", "thrust_draw", "thrust_lunge", "punch_chamber", "punch_jab", "punch_recover"]
READY = {"body": "aaaa0001", "source": "measured", "hands": {
    "lead": {"vis": "full", "fist": [20.5, 40.5], "box": [17, 37, 23, 43], "closed": True, "fore": 0.0, "side": "free",
             "px": 30},
    "rear": {"vis": "full", "fist": [50.5, 45.5], "box": [47, 42, 53, 48], "closed": True, "fore": 270.0,
             "side": "front", "px": 28}},
    "weapon": {"hand": "lead", "can_hold": True}, "over_extra": [], "label": {"by": ["L1", "L2"], "agree": True}}


def _raises(fn) -> bool:
    try:
        fn()
    except SystemExit:
        return True
    return False


def _scope() -> list[str]:
    fails = []
    sword = GSC.scope(KEYS)
    want = ["ready", "cast", "kneel", "slash_wind", "slash_strike", "slash_follow", "idle_b", "cast_gather",
            "cast_rise", "cast_release", "kneel_in1", "kneel_in2", "kneel_b", "slash_b1", "slash_b2", "slash_b3",
            "attack", "atk_wind1", "atk_wind2", "atk_mid", "atk_follow"]
    b1 = ("bridge", "ready", "slash_wind", 0.35)
    if list(sword) != want or sword != GP.scope(KEYS, None) or sword["slash_b1"] != b1:
        fails.append(f"scope: the sword set changed: {list(sword)}")
    got = GSC.scope(KEYS, ["heavy", "thrust", "punch"])         # thrust_recover is not drawn: no thrust frame
    if list(got) != ["heavy_raise", "heavy_strike", "heavy_follow", "punch_chamber", "punch_jab", "punch_recover",
                     "heavy_b1", "heavy_b2", "heavy_b3", "punch_b1", "punch_b2", "punch_b3"]:
        fails.append(f"scope: a profile set is its drawn keys, then its bridges: {list(got)}")
    elif (got["heavy_raise"], got["heavy_b1"], got["heavy_b2"], got["punch_b3"]) != (
            ("key",), ("bridge", "ready", "heavy_raise", 0.35), ("bridge", "heavy_strike", "heavy_follow", 0.35),
            ("bridge", "punch_recover", "ready", 0.35)):
        fails.append(f"scope: a profile's bridges are hero_drawn's: {got}")
    if set(sword) & set(got) or GSC.scope(KEYS, ["flail"]):
        fails.append("scope: the two sets share no frame; an undrawn profile has none")
    if (GSC.profiles_arg(""), GSC.profiles_arg("punch,heavy")) != (None, ["heavy", "punch"]) \
            or not _raises(lambda: GSC.profiles_arg("slash")):
        fails.append("profiles_arg: empty is the sword set, names in SEEDS' order, an unknown name is refused")
    if [GSC.profile_of(n) for n in ("heavy_b2", "punch_jab", "slash_b1", "ready", "heavy")] != \
            ["heavy", "punch", None, None, None]:
        fails.append("profile_of: the other attack profile of a key or bridge, None for a sword-set frame")
    return fails


def _context() -> list[str]:
    fails = []
    rec = {"frames": {"ready": copy.deepcopy(READY)}}
    c = GSC.context(rec, "t", "ready", "aaaa0001")
    if (c["source"], c["hands"], [(k["n"], k["fist"], k["box"], k["px"]) for k in c["candidates"]]) != (
            "record", {"lead": 1, "rear": 2},
            [(1, [20.5, 40.5], [17, 37, 23, 43], 30), (2, [50.5, 45.5], [47, 42, 53, 48], 28)]):
        fails.append(f"context: one numbered candidate a boxed hand: {c}")
    two = copy.deepcopy(rec)
    two["frames"]["ready"]["hands"]["rear"].update(fist=[20.5, 40.5], box=[17, 37, 23, 43], px=30)
    c = GSC.context(two, "t", "ready", "aaaa0001")
    seeds = [s["from"] for s in c["candidates"][0]["seeds"]]
    if c["hands"] != {"lead": 1, "rear": 1} or seeds != ["record:lead", "record:rear"]:
        fails.append(f"context: both hands on one box (R10) are one candidate: {c}")
    hid = copy.deepcopy(rec)
    hid["frames"]["ready"]["hands"]["lead"] = {**GA.HIDDEN, "fist": [20.0, 40.5]}
    c = GSC.context(hid, "t", "ready", "aaaa0001")
    if c["hands"] != {"lead": None, "rear": 1} or len(c["candidates"]) != 1:
        fails.append(f"context: a hidden hand has no candidate: {c}")
    if not (_raises(lambda: GSC.context(rec, "t", "ready", "bbbb0001"))
            and _raises(lambda: GSC.context(None, "t", "ready", "aaaa0001"))):
        fails.append("context: a record of another body, or no record, is refused")
    return fails


def proposal() -> dict:
    """A profile set: the record's `ready`, the key `heavy_strike` (boxes 1 and 2 the fists), `heavy_b1` carried from
    `ready` and `heavy_b2` carried from the key."""
    ok = {"travel": 1.0, "ok": True, "seeded": True}
    f = {"anims": ["attack_heavy"], "weapon_hand": ["lead"], "importer": None, "weapon_cand": 1, "rejected": []}
    carry = {"carry": {"1": {"to": 1, **ok}, "2": {"to": 2, **ok}}, "ask": False}
    return {"class": "t", "version": 1, "weapons": {"heavy": "hammer"}, "frames": {
        "ready": GSC.context({"frames": {"ready": copy.deepcopy(READY)}}, "t", "ready", "aaaa0001"),
        "heavy_strike": {**f, "body": "aaaa0003", "source": "measured", "placement": [10.2, 50.4],
                         "candidates": [SA._cand(1, 10.5, 50.5), SA._cand(2, 16.5, 47.5)]},
        "heavy_b1": {**f, "body": "aaaa0004", "source": "carried", "of": "ready", "kind": "bridge", **carry,
                     "placement": [19.2, 39.4], "candidates": [SA._cand(1, 19.5, 39.5), SA._cand(2, 49.5, 44.5)]},
        "heavy_b2": {**f, "body": "aaaa0005", "source": "carried", "of": "heavy_strike", "kind": "bridge", **carry,
                     "placement": [10.2, 52.4], "candidates": [SA._cand(1, 10.5, 52.5), SA._cand(2, 16.5, 49.5)]}}}


def _add() -> list[str]:
    fails = []
    prop, old = proposal(), {"ready": copy.deepcopy(READY)}
    lab = SA.labels(SA.GOOD, copy.deepcopy(SA.GOOD), frame="heavy_strike")
    if GP.counts(prop)["frames"] != 3:
        fails.append("counts: the record's own frame is not a proposed frame")
    rec, fl = GA.build(prop, lab, old)
    b1 = rec["frames"].get("heavy_b1", {})
    if fl["unresolved"] or list(rec["frames"]) != ["heavy_strike", "heavy_b1", "heavy_b2"]:
        fails.append(f"add: the key and both bridges resolve, `ready` stays the record's: {list(rec['frames'])} {fl}")
    elif (b1["source"], b1["of"], b1["hands"]["lead"], b1["hands"]["rear"]["fist"], b1["hands"]["rear"]["fore"],
          b1["label"]) != ("carried", "ready",
                           {**READY["hands"]["lead"], "fist": [19.5, 39.5], "box": [16, 36, 22, 42]},
                           [49.5, 44.5], 270.0, READY["label"]):
        fails.append(f"add: <p>_b1 takes its own fists and boxes and the record's answers for `ready`: {b1}")
    elif rec["frames"]["heavy_b2"]["hands"]["lead"]["fist"] != [10.5, 52.5] or old["ready"] != READY:
        fails.append("add: <p>_b2 carries from its labelled key; the record's frame is not edited")
    for bad in (None, {"ready": {**READY, "body": "bbbb0001"}}):       # no record, or a `ready` drawn since
        got, fl2 = GA.build(prop, lab, bad)
        if list(got["frames"]) != ["heavy_strike", "heavy_b2"] or SA._kinds(fl2, "unresolved") != ["key"]:
            fails.append(f"add: without the record's `ready`, <p>_b1 is unresolved (`key`): {list(got['frames'])}")
    text = GA.dumps({"class": "t", "version": 1, "frames": {**old, "cast": {"body": "c"}}})
    out = GSC.added(text, "t", GA.rows(rec))
    again = GSC.added(out, "t", GA.rows({"frames": {"heavy_b1": {"body": "again"}, "heavy_b9": {"body": "new"}}}))
    if out != GA.dumps({"class": "t", "version": 1, "frames": {**old, "cast": {"body": "c"}, **rec["frames"]}}) \
            or out.split("\n")[1:3] != [ln.rstrip(",") + "," for ln in text.split("\n")[1:3]]:
        fails.append("added: the new frames follow the record's own lines, which keep their bytes")
    elif list(json.loads(again)["frames"]) != ["ready", "cast", "heavy_strike", "heavy_b1", "heavy_b2", "heavy_b9"] \
            or [a == b for a, b in zip(again.split("\n")[:5], out.split("\n"))] != [True, True, True, True, False]:
        fails.append("added: a frame the file has is replaced where it stands, a new one follows the last")
    elif not _raises(lambda: GSC.added(json.dumps({"frames": old}), "t", GA.rows(rec))):
        fails.append("added: a file not in `dumps`' form is refused")
    return fails


def selftest() -> list[str]:
    return _scope() + _context() + _add()
