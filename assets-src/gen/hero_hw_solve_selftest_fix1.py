"""Pass HW-S, fix round 1 (the blind judges' round 1): the selftest of what the round changed in the solver's data.

  defend   `defend` has its own intent rule, a guard: every direction but the hanging ones (225 to 292.5). A
           `defend` drawn today hanging straight down from a fist held high is re-solved into the window; one
           raised back behind the guard arm (135) is kept; the resting-hand frames (`offhand`, `item`, ...) keep the
           old window, where straight down is allowed.
  lock     a hand-set lock row may put a frame on another layer than its hand's (the follow-through drawn in front
           of the thigh): the solver writes it back unchanged, `by` and all, and solves its neighbours round it.
"""
from __future__ import annotations

from gen import hero_hw_solve as SV
from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_selftest as SS


def _defend(intent: dict) -> list[str]:
    f = []
    guard, rest = SI.rule_for(intent, "monk", "defend", False, False), SI.rule_for(intent, "monk", "offhand", False, False)
    if guard is rest or guard["window"] != [303.75, 213.75] or rest["window"] != [123.75, 348.75] \
            or "defend" in rest["frames"]:
        f.append(f"defend: its own rule and window: {guard} / {rest}")
    for ang, ok in ((247.5, False), (270.0, False), (225.0, False), (213.75, True), (135.0, True), (0.0, True),
                    (303.75, True), (292.5, False)):
        if SI.static_ok(guard, ang) != ok:
            f.append(f"defend: {ang:g} is {'inside' if not ok else 'outside'} the guard's window")
    if not SI.static_ok(rest, 270.0):
        f.append("defend: the resting hand's window lost straight down")
    # a fist held high beside the body (rows 28-32, right of the torso), the blade hanging straight down today
    hang = SS.frame("defend", "defend", (62.5, 30.5), 24, z="front")
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [hang]))
    row, note = res["rows"]["defend"], res["frames"]["defend"]
    if row["keep"] or note["status"] != "solved" or not SV.inside(row["a"] * SV.STEP, 303.75, 213.75) \
            or not any(x.startswith("H3") for x in note["fails"]):
        f.append(f"defend: a hanging blade was not re-solved into the guard's window: {row} ({note['status']}, {note['fails']})")
    back = SS.frame("defend", "defend", (62.5, 30.5), 12, z="front")       # 135: raised back behind the guard arm
    res = SC.solve_class(intent, SS.data(intent, SS.slash()[:2] + [back]))
    row, note = res["rows"]["defend"], res["frames"]["defend"]
    if not row["keep"] or row["a"] != 12 or note["status"] != "keep":
        f.append(f"defend: a blade raised back was not kept: {row} ({note['status']})")
    return f


def _lock_layer(intent: dict) -> list[str]:
    """The follow-through's hand-set row is `front` though its (lead) hand's layer is `back`: kept as written."""
    frames = SS.slash()
    i = next(k for k, fr in enumerate(frames) if fr["name"] == "slash_follow")
    t = frames[i]["todays"][0]
    lock = {"x": t["x"], "y": t["y"], "a": 29, "z": "front", "over": True, "keep": False, "body": "0" * 8,
            "why": "by eye", "lock": True}
    frames[i] = {**frames[i], "lock": lock}
    res = SC.solve_class(intent, SS.data(intent, frames))
    f = []
    if res["rows"]["slash_follow"] != lock or res["frames"]["slash_follow"]["status"] != "locked":
        f.append(f"lock: the hand-set front row was changed: {res['rows']['slash_follow']}")
    if any(r.get("by") == "solver" and "slash_follow" not in r.get("why", "") for r in res["rows"].values()):
        f.append("lock: a row that is no neighbour of the lock became a lock by solver")
    return f


def run() -> list[str]:
    intent = SI.load()
    return _defend(intent) + _lock_layer(intent)
