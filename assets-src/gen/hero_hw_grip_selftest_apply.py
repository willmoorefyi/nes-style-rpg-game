"""Pass HW-S (sword hold, WP1): the selftest of the grip record's merge, apply and check rules, on a hand-written
proposal (three boxes on a key, a breathing drop carried from it, an alias). Run by hero_hw_grip_selftest.selftest.
"""
from __future__ import annotations

import copy

from gen import hero_hw_grip_apply as GA
from gen import hero_hw_grip_check as GC
from gen import hero_hw_grip_merge as GM


def _cand(n: int, x: float, y: float, is_open: bool = False, px: int = 30) -> dict:
    return {"n": n, "fist": [x, y], "box": [int(x) - 3, int(y) - 3, int(x) + 3, int(y) + 3], "px": px, "fill": 0.6,
            "raw": [7, 7], "open": is_open, "mech": {"forearm": None, "fore": None}, "seeds": []}


def proposal() -> dict:
    """`ready`: box 1 the lead fist (the importer's hand, forearm line 170), box 2 the rear fist (flagged open?), box
    3 a boot. `idle_b`: boxes 1 and 2 carried, box 3 not. `attack`: an alias."""
    ok = {"travel": 1.0, "ok": True, "seeded": True}
    return {"class": "t", "version": 1, "frames": {
        "ready": {"body": "aaaa0001", "source": "measured", "anims": ["idle"], "weapon_hand": ["lead"],
                  "placement": [20.2, 40.4], "importer": {"at": [20.0, 40.0], "forearm": 170.0}, "weapon_cand": 1,
                  "candidates": [_cand(1, 20.5, 40.5), _cand(2, 50.5, 45.5, True), _cand(3, 35.5, 70.5)], "rejected": []},
        "idle_b": {"body": "aaaa0002", "source": "carried", "of": "ready", "kind": "drop", "anims": ["idle"],
                   "weapon_hand": ["lead"], "placement": [20.2, 41.4], "importer": None, "weapon_cand": 1,
                   "candidates": [_cand(1, 20.5, 41.5), _cand(2, 50.5, 46.5, True)], "rejected": [],
                   "carry": {"1": {"to": 1, **ok}, "2": {"to": 2, **ok},
                             "3": {"to": None, "travel": None, "ok": False, "seeded": False}}, "ask": False},
        "attack": {"source": "alias", "of": "ready", "body": "aaaa0001"}}}


def hand(box=1, arrow=9, closed: bool = True, vis: str = "full", side: str = "free") -> dict:
    return {"box": box, "closed": closed, "vis": vis, "side": side, "arrow": arrow}


def labels(l1: dict, l2: dict | None = None, adj: dict | None = None, frame: str = "ready") -> dict:
    out = {"labeller": {"L1": {frame: l1}}, "adjudicator": {}}
    if l2:
        out["labeller"]["L2"] = {frame: l2}
    if adj:
        out["adjudicator"]["A"] = {frame: adj}
    return out


GOOD = {"lead": hand(1, 9), "rear": hand(2, 5)}


def _kinds(fl: dict, key: str) -> list[str]:
    return sorted(u["kind"] for u in fl[key])


def _merge() -> list[str]:
    fails = []
    prop = proposal()

    def run(l1, l2=None, adj=None, p=prop):
        return GA.build(p, labels(l1, l2, adj))

    rec, fl = run(GOOD, copy.deepcopy(GOOD))
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or fl["flags"] or list(rec["frames"]) != ["ready", "idle_b", "attack"]:
        fails.append(f"two agreeing labellers: {fl}")
    elif (r["hands"]["lead"] != {"vis": "full", "fist": [20.5, 40.5], "box": [17, 37, 23, 43], "closed": True,
                                "fore": 0.0, "side": "free", "px": 30}
          or r["hands"]["rear"]["fore"] != 270.0 or r["weapon"] != {"hand": "lead", "can_hold": True}
          or r["label"] != {"by": ["L1", "L2"], "agree": True} or r["over_extra"] != [] or r["body"] != "aaaa0001"):
        fails.append(f"the key's record: {r}")
    else:
        b = rec["frames"]["idle_b"]
        if (b["source"], b["of"], b["hands"]["lead"]["fist"], b["hands"]["lead"]["fore"], b["hands"]["rear"]["box"]) != \
                ("carried", "ready", [20.5, 41.5], 0.0, [47, 43, 53, 49]) or b["label"] != r["label"]:
            fails.append(f"the drop takes its own fist and box and its key's answers: {b}")
        if rec["frames"]["attack"] != {"body": "aaaa0001", "source": "alias", "of": "ready"}:
            fails.append("the alias points at its source")
    rec, fl = run(GOOD, {**GOOD, "lead": hand(3, 9)})
    if (list(rec["frames"]) or _kinds(fl, "unresolved") != ["disagree", "key"]
            or fl["unresolved"][0]["fields"] != ["box"]):
        fails.append(f"a box disagreement keeps the key, its drop and its alias out: {fl['unresolved']}")
    rec, fl = run(GOOD, {**GOOD, "lead": hand(3, 9)}, {"lead": hand(1, 9)})
    if fl["unresolved"] or rec["frames"]["ready"]["label"] != {"by": ["L1", "L2", "A"], "agree": False}:
        fails.append(f"the adjudicator settles a disagreement: {fl['unresolved']}")
    rec, fl = run(GOOD, {**GOOD, "lead": hand(1, 11)})
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or r["hands"]["lead"]["fore"] is not None or _kinds(fl, "flags") != ["fore_null"] \
            or r["label"]["agree"]:
        fails.append(f"arrows two steps apart and no adjudicator: fore null, flagged: {fl}")
    for a1, a2 in ((9, 10), (10, 9)):          # one step apart agrees; the importer's line (170) is nearer fore 0
        rec, fl = run({**GOOD, "lead": hand(1, a1)}, {**GOOD, "lead": hand(1, a2)})
        if fl["flags"] or rec["frames"]["ready"]["hands"]["lead"]["fore"] != 0.0 or not rec["frames"]["ready"]["label"]["agree"]:
            fails.append(f"arrows {a1}, {a2}: {rec['frames'].get('ready')}")
    rec, fl = run(GOOD, {**GOOD, "rear": hand(2, 5, closed=False)})           # box 2 is flagged open?
    if _kinds(fl, "unresolved") != ["disagree", "key"]:
        fails.append(f"an open? box the labellers differ on is unresolved without an adjudicator: {fl}")
    # HW-S WP5 (the orchestrator's merge rule): the adjudicator's answer wins every field it gives, `closed` on an
    # open? box included (before, the box needed both labellers' yes whatever the adjudicator said)
    rec, fl = run(GOOD, {**GOOD, "rear": hand(2, 5, closed=False)}, {"rear": hand(2, 5)})
    if fl["unresolved"] or rec["frames"]["ready"]["hands"]["rear"]["closed"] is not True or fl["flags"]:
        fails.append(f"the adjudicator's closed stands on an open? box: {fl}")
    # the WP5 crash: one labeller puts no box on the hand (only `vis`), the other and the adjudicator take the open?
    # box 2; the answer without a box has no `closed` and must not be read for one
    for none in ({"box": "none", "vis": "partial"}, {"box": "none", "vis": "hidden"}):
        rec, fl = run(GOOD, {**GOOD, "rear": none}, {"rear": hand(2, 5, vis="partial")})
        r = rec["frames"].get("ready", {}).get("hands", {}).get("rear")
        if fl["unresolved"] or not r or (r["box"], r["closed"], r["vis"]) != ([47, 42, 53, 48], True, "partial"):
            fails.append(f"a labeller's answer without a box beside the adjudicator's box: {fl['unresolved']} {r}")
        rec, fl = run(GOOD, {**GOOD, "rear": none}, {"rear": none})       # ... and the adjudicator agrees: no box
        r = rec["frames"].get("ready", {}).get("hands", {}).get("rear")
        if fl["unresolved"] or not r or (r["box"], r["vis"], r["closed"]) != (None, none["vis"], None):
            fails.append(f"the adjudicator's answer without a box needs only vis: {fl['unresolved']} {r}")
    # the labellers agree (side free, vis full, arrow 5), the adjudicator answers the flagged hand: every field its
    won = {"rear": hand(2, 7, closed=False, vis="partial", side="front")}
    rec, fl = run(GOOD, copy.deepcopy(GOOD), won)
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or (r["hands"]["rear"]["closed"], r["hands"]["rear"]["vis"], r["hands"]["rear"]["side"],
                            r["hands"]["rear"]["fore"]) != (False, "partial", "front", GM.fore(won["rear"])) \
            or r["label"] != {"by": ["L1", "L2", "A"], "agree": True} or r["hands"]["lead"]["fore"] != 0.0:
        fails.append(f"the adjudicator wins every field where the labellers agree: {r}")
    # a derived frame the adjudicator answered: its answer for that hand, not the carry of the key's (the other hand
    # still carries); and an adjudicator alone can label a hand whose box did not carry
    lab = labels(GOOD, copy.deepcopy(GOOD))
    lab["adjudicator"]["A"] = {"idle_b": {"rear": hand(2, 6, side="front")}}
    rec, fl = GA.build(prop, lab)
    b = rec["frames"].get("idle_b", {})
    if fl["unresolved"] or b.get("source") != "measured" or b["hands"]["rear"]["side"] != "front" \
            or b["hands"]["rear"]["fore"] != GM.fore(hand(2, 6)) or b["hands"]["lead"]["fist"] != [20.5, 41.5] \
            or b["label"]["by"] != ["A"]:
        fails.append(f"the adjudicator's answer on a derived frame wins over the carry: {fl['unresolved']} {b}")
    boot2 = {"lead": hand(1, 9), "rear": hand(3, 5)}
    lab = labels(boot2, copy.deepcopy(boot2))
    lab["adjudicator"]["A"] = {"idle_b": {"rear": hand(2, 6)}}
    rec, fl = GA.build(prop, lab)
    if fl["unresolved"] or rec["frames"].get("idle_b", {}).get("hands", {}).get("rear", {}).get("box") != [47, 43, 53, 49]:
        fails.append(f"an adjudicator alone labels a derived hand whose box did not carry: {fl['unresolved']}")
    swap = {"lead": hand(2, 5), "rear": hand(1, 9)}
    # (WP5b: today's grip in the weapon hand's own box, box 2 here; in the other hand's box ruling R9 exchanges the
    # hands instead, hero_hw_grip_selftest_names)
    there = copy.deepcopy(prop)
    there["frames"]["ready"]["placement"], there["frames"]["idle_b"]["placement"] = [50.2, 45.4], [50.2, 46.4]
    rec, fl = run(swap, copy.deepcopy(swap), p=there)
    if "ready" in rec["frames"] or "order" not in _kinds(fl, "unresolved"):
        fails.append("lead right of rear is unresolved")
    rec, fl = run({**swap, "crossed": True, "note": "arms crossed"}, copy.deepcopy(swap), p=there)
    if fl["unresolved"] or rec["frames"]["ready"].get("crossed") is not True or not rec["frames"]["idle_b"].get("crossed"):
        fails.append(f"`crossed` allows it, and the drop keeps it: {fl['unresolved']}")
    rec, fl = run({**GOOD, "lead": hand(1, 5)}, {**GOOD, "lead": hand(1, 5)})
    if fl["unresolved"] or _kinds(fl, "flags") != ["fore_vs_importer"]:
        fails.append(f"fore 270 against the importer's 170 is flagged: {fl}")
    gone = {"lead": {"box": "none", "vis": "hidden"}, "rear": hand(2, 5)}
    rec, fl = run(gone, copy.deepcopy(gone))
    r = rec["frames"].get("ready", {})
    if fl["unresolved"] or r["hands"]["lead"]["fist"] != [20.0, 40.5] or r["hands"]["lead"]["box"] is not None \
            or r["weapon"]["can_hold"] != "inferred" or rec["frames"]["idle_b"]["hands"]["lead"]["fist"] != [20.0, 41.5]:
        fails.append(f"a hidden weapon hand: the placement's point, no box, can_hold inferred: {r}")
    drawn = {"lead": {"box": "none", "vis": "full"}, "rear": hand(2, 5)}
    if "no_box" not in _kinds(run(drawn, copy.deepcopy(drawn))[1], "unresolved"):
        fails.append("a drawn weapon hand without a box is unresolved")
    small = copy.deepcopy(prop)
    small["frames"]["ready"]["candidates"][0]["px"] = 5
    if run(GOOD, copy.deepcopy(GOOD), p=small)[0]["frames"]["ready"]["weapon"]["can_hold"] is not False:
        fails.append("under 8 px cannot hold")
    boot = {"lead": hand(1, 9), "rear": hand(3, 5)}
    rec, fl = run(boot, copy.deepcopy(boot))
    if "idle_b" in rec["frames"] or [(u["kind"], u.get("hand")) for u in fl["unresolved"]] != [("needs_label", "rear")]:
        fails.append(f"a chosen box that did not carry sends the drop to the labellers: {fl['unresolved']}")
    lab = labels(boot, copy.deepcopy(boot))
    for who in lab["labeller"].values():
        who["idle_b"] = {"lead": hand(1, 9), "rear": hand(2, 6)}
    rec, fl = GA.build(prop, lab)
    b = rec["frames"].get("idle_b", {})
    if fl["unresolved"] or b.get("source") != "measured" or b["hands"]["rear"]["fore"] != GM.fore(hand(2, 6)) \
            or b["hands"]["lead"]["fist"] != [20.5, 41.5]:
        fails.append(f"a labelled drop: the carried hand carried, the other as labelled: {b}")
    for bad in (hand(9, 9), hand(1, 17), {"box": 1, "vis": "hidden"}, hand(1, 9, side="left")):
        if _kinds(run({**GOOD, "lead": bad}, copy.deepcopy(GOOD))[1], "unresolved")[:1] != ["bad_answer"]:
            fails.append(f"a malformed answer is refused: {bad}")
    # (WP5b, ruling R10: one box for both hands was `same_box`, unresolved; it is a two-hand grip now, recorded:
    # hero_hw_grip_selftest_names)
    if _kinds(run(GOOD)[1], "flags") != ["single_labeller"]:
        fails.append("one labeller alone is flagged")
    return fails


def _check() -> list[str]:
    fails = []
    rec, _fl = GA.build(proposal(), labels(GOOD, copy.deepcopy(GOOD)))
    bodies = {"ready": "aaaa0001", "idle_b": "aaaa0002", "attack": "aaaa0001"}
    hands = {"ready": ["lead"], "idle_b": ["lead"], "attack": ["lead"]}
    want = list(bodies)
    got = GC.check_class(rec, bodies, hands, want)
    if got:
        fails.append(f"check: a good record fails: {got}")
    if GA.dumps(rec).count("\n") != len(rec["frames"]) + 2:
        fails.append("dumps: one frame a line")

    def broken(edit, word: str, b=bodies, h=hands, w=want) -> None:
        r = copy.deepcopy(rec)
        edit(r["frames"])
        out = GC.check_class(r, b, h, w)
        if len(out) != 1 or word not in out[0]:
            fails.append(f"check: wanted one failure with {word!r}: {out}")

    broken(lambda f: None, "stale", b={**bodies, "idle_b": "bbbb0002"})
    broken(lambda f: f["ready"]["hands"]["lead"].update(fist=[60.0, 40.5]), "not left of rear")
    broken(lambda f: None, "weaponHands gives ['rear']", h={**hands, "idle_b": ["rear"]})
    broken(lambda f: None, "weaponHands gives ['lead', 'rear']", h={**hands, "ready": ["lead", "rear"]})
    broken(lambda f: f["ready"]["weapon"].update(can_hold=False), "can_hold")
    broken(lambda f: f.pop("attack"), "in scope")
    broken(lambda f: f["ready"]["hands"]["rear"].update(box=[40, 40, 52, 46]), "13 x 7")
    broken(lambda f: f["ready"]["hands"]["lead"].update(fore=10.0), "off the 22.5 grid")
    broken(lambda f: f["attack"].update(of="idle_b"), "atlas frames differ")
    return fails


def selftest() -> list[str]:
    from gen import hero_hw_grip_selftest_names as SN       # WP5b: rulings R9 (hand names) and R10 (two-hand grip)
    return _merge() + _check() + SN.selftest()
