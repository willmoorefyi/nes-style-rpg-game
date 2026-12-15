"""Pass HW-S (sword hold, WP5): the selftest of the solver's integration rules, on the synthetic hero of
hero_hw_solve_selftest (no atlas, no record file). Run by `hero_hw_blade_hold.py selftest` after that module's cases.

  other      hero_hw_solve_inputs.other_hand: today's grip inside the fist box the record gives the OTHER hand, and
             outside the weapon hand's, skips the frame; inside the weapon hand's box, a hidden weapon hand or no
             weapon drawn today do not
  skip       a skipped frame is pinned at today's placement as a lock with `skip` (its row carries `skip`, which
             hero_hw_blade_hold.build drops): it is not moved or checked, and its neighbour is solved against it
  unknown    a frame with no record has no hand (`hand: None`): no continuity term joins it
  stands     a frame whose sequence breaks one of its own windows (it must stay within 45 degrees of `ready` and
             its wrist allows no such angle) keeps today's placement, as every infeasible frame does, and says why
  r5         (ruling R5) `ready` drawn `front` today and ruled `back` (one layer in every animation): the point and
             the angle stay, the row is on `back` and is `solved`, not `keep` (its layer is not today's); where the
             ruled layer hides the blade from the fist (H6), a `front` exception is proposed
"""
from __future__ import annotations

from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_inputs as SN
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_selftest as SS


def _other() -> list[str]:
    hr = {"hand": "rear", "hidden": False, "rec": {"box": [44, 40, 52, 47]}, "other": {"box": [7, 40, 15, 48]}}
    at = lambda x, y: [{"x": x, "y": y, "a": 2, "z": "front"}]      # noqa: E731
    f = []
    if "rear hand" not in (SN.other_hand(hr, at(10.26, 46.36)) or "") or "lead hand" not in (SN.other_hand(hr, at(10.26, 46.36)) or ""):
        f.append(f"other: a grip in the lead hand's box was not skipped: {SN.other_hand(hr, at(10.26, 46.36))}")
    for what, got in (("in its own box", SN.other_hand(hr, at(48.0, 43.5))), ("no weapon today", SN.other_hand(hr, [])),
                      ("on neither fist", SN.other_hand(hr, at(30.0, 30.0))),
                      ("a hidden weapon hand", SN.other_hand({**hr, "hidden": True}, at(10.26, 46.36)))):
        if got is not None:
            f.append(f"other: {what} was skipped: {got}")
    return f


def _skip(intent: dict) -> list[str]:
    """run_a is skipped at 135 (outside the run's window; a lock is never checked), drawn in the fist 12 px left of
    run_b's: run_b is kept, the step being the hand's own travel."""
    a = SS.frame("run_a", "run", (16.5, 45.5), 12, lock={"x": 16.5, "y": 45.5, "a": 12, "z": "back", "skip": "other hand"})
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [a, SS.frame("run_b", "run", (28.5, 45.5), 1)]))
    row, f = res["rows"]["run_a"], []
    if (row["x"], row["y"], row["a"], row.get("skip")) != (16.5, 45.5, 12, "other hand") or res["frames"]["run_a"]["status"] != "locked":
        f.append(f"skip: the skipped frame was not left as drawn: {row}")
    if not res["rows"]["run_b"]["keep"]:
        f.append(f"skip: its neighbour was moved: {res['rows']['run_b']}")
    return f


def _unknown(intent: dict) -> list[str]:
    lead = {"hand": "lead", "fist": (20.0, 50.0), "fore": 0.0}
    none = {"hand": None, "fist": None, "fore": None}
    ok = SI.pair_term(intent, "slash_b1", "slash_wind", lead, none, False) is None \
        and SI.pair_term(intent, "slash_wind", "slash_strike", none, lead, False) is None
    return [] if ok else ["unknown: a frame with no hand has a continuity term"]


def _stands(intent: dict) -> list[str]:
    """slash_b1 must stay within 45 degrees of `ready` (22.5) and its forearm (202.5) allows no angle under 90: the
    sequence breaks slash_b1's own window, so it stays where it is drawn today. (WP5b: a frame that breaks only
    continuity with a neighbour is ruling R14's lock row instead, hero_hw_solve_selftest_wp5b; and the row of a frame
    that stands carries `skip`, R16: the table gets no row for it.)"""
    b1 = SS.frame("slash_b1", "attack_slash", (21.5, 49.5), 12, 202.5)
    res = SC.solve_class(intent, SS.data(intent, [b1 if fr["name"] == "slash_b1" else fr for fr in SS.slash()]))
    row, note = res["rows"]["slash_b1"], res["frames"]["slash_b1"]
    ok = (row["x"], row["y"], row["a"], row["keep"]) == (21.5, 49.5, 12, True) and note["status"] == "infeasible" \
        and "the sequence breaks: window of slash_b1" in row.get("why", "") and row.get("skip", "").startswith("R16")
    return [] if ok else [f"stands: {row} ({note['status']})"]


def _r5(intent: dict) -> list[str]:
    ready = {**SS.frame("ready", "idle", (20.5, 50.5), 2), "r5": True}
    ready["todays"] = [{**ready["todays"][0], "z": "front"}]              # idle draws it in front today
    res = SC.solve_class(intent, SS.data(intent, [ready]))
    row, f = res["rows"]["ready"], []
    if (row["x"], row["y"], row["a"], row["z"], row["keep"]) != (20.5, 50.5, 2, "back", False) or res["proposals"]:
        f.append(f"r5: {row}, proposals {res['proposals']}")
    hid = {**SS.frame("ready", "idle", (48.5, 50.5), 0), "r5": True}      # the fist over the torso: the blade behind it
    res = SC.solve_class(intent, SS.data(intent, [hid]))
    if [p["frame"] for p in res["proposals"]] != ["ready"]:
        f.append(f"r5: a blade hidden on the ruled layer proposed {res['proposals']}")
    return f


def run() -> list[str]:
    intent = SI.load()
    return _other() + _skip(intent) + _unknown(intent) + _stands(intent) + _r5(intent)
