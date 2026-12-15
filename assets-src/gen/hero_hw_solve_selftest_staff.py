"""Pass HW-F, package F4 (the staff turned on; ruling R24): the selftest of what the staff pass added to the solver
and to the pole's rules, on the synthetic heroes of hero_hw_solve_selftest_groups (no atlas).

Run by `hero_hw_blade_hold.py selftest` (tests/data/hwBladeSolve.test.ts). Each case seeds the fault a new rule is
for and proves it is caught, and that the rule's own exception passes:
  front     hero_hw_solve_layer (`frontHold`): a carried frame whose pole the body hides on `back` is solved in
            FRONT when its fist is drawn free of the torso (the row says `z: front`, `over`, never `keep`); a fist
            drawn behind the body stays without a row; the frames of its `together` set follow it in front; a table
            without `frontHold` (the sword's) turns nothing
  cross     `limits.pole.crossFrames`: a frame's own number replaces `cross`; a two-fist frame is not judged by it
  second    G2 `second`: on a two-fist frame the pole runs through both fists (`limits.twoFist.offAxis`), on either
            side of the grip
  side      G6 `side` with `sideShare`: a side that shows 6 px of its 23 fails though it is over `sideMin`
  one       G6 `pole` on a `one` frame (defend, offhand) reads the side that shows more
  square    the solver's wrist cost of a pole: the degrees its line is nearer the forearm's than `limits.pole.square`
"""
from __future__ import annotations

import copy

from gen import hero_hw_gates_blade as GB
from gen import hero_hw_gates_pole as GP
from gen import hero_hw_gates_rules as GR
from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_groups as SG
from gen import hero_hw_solve_selftest as SS
from gen import hero_hw_solve_selftest_groups as SGS


def _walled(name: str, anim: str, side: str = "free") -> dict:
    """A carried frame whose fist is 2 px left of a wide body: on `back` the body hides the pole's far half at
    every angle but straight up and down, which the frame's window (the run's 0 to 135) and the ground refuse."""
    fr = SS.frame(name, anim, (27.5, 60.5), 4)
    fr["alpha"] = fr["alpha"].copy()
    fr["alpha"][10:77, 30:79] = True
    fr["alpha"][58:63, 25:30] = True                   # the fist itself
    fr["side"] = side
    return fr


def _front(intent: dict) -> list[str]:
    f = []
    res = SC.solve_class(intent, SGS.data(intent, SGS.pole(), [_walled("run_a", "run"), _walled("run_b", "run")]))
    rows = res["rows"]
    if set(rows) != {"run_a", "run_b"} or any(r["z"] != "front" or not r["over"] or r["keep"] for r in rows.values()):
        f.append(f"front: a pole the body hides on `back` must be solved in front from a free fist: {rows}")
    res = SC.solve_class(intent, SGS.data(intent, SGS.pole(), [_walled("run_a", "run", "behind"), _walled("run_b", "run", "behind")]))
    if any(r["z"] == "front" and not r.get("skip") for r in res["rows"].values()):
        f.append(f"front: a fist drawn behind the body was held in front: {res['rows']}")
    # `together`: run_b alone has candidates on `back` (a narrow body), but follows run_a in front
    lone = SS.frame("run_b", "run", (17.5, 45.5), 4)
    res = SC.solve_class(intent, SGS.data(intent, SGS.pole(), [_walled("run_a", "run"), lone]))
    if res["rows"].get("run_b", {}).get("z") != "front":
        f.append(f"front: a frame of a `together` set must follow its neighbour in front: {res['rows'].get('run_b')}")
    plain = {k: v for k, v in intent.items() if k != "frontHold"}
    res = SC.solve_class(plain, SGS.data(plain, SGS.pole(), [_walled("run_a", "run"), _walled("run_b", "run")]))
    if any(not r.get("skip") for r in res["rows"].values()):
        f.append("front: a table without `frontHold` left a hand's layer")
    if GR.front_hold(intent, _walled("run_a", "run")) != "front" or GR.front_hold(plain, _walled("run_a", "run")) \
            or GR.front_hold(intent, {**_walled("run_a", "run"), "hidden": True}):
        f.append("front: front_hold is `front` for a free, drawn fist of a `frontHold` group only")
    return f


def _rules(intent: dict) -> list[str]:
    f = []
    lim = copy.deepcopy(intent["limits"])
    lim["pole"].update(cross=45.0, crossFrames={"slash_strike": 33.75}, square=67.5, sideMin=4, sideShare=0.5)
    lim["twoFist"] = {"apart": 16, "offAxis": 3}
    ctx = {"foot": 76, "limits": lim, "shapes": [SGS.pole()], "model": "pole", "plant": {"minHead": 6}}
    fr = SS.frame("evade", "evade", (60.5, 30.5), 8, fore=45.0)
    strike = {**fr, "name": "slash_strike"}
    got = [[x["clause"] for x in GP.frame_faults(ctx, q, 60.5, 30.5, 7)] for q in (fr, strike, {**fr, "two_fist": True})]
    if got != [["cross"], [], []]:                      # 78.75 is 33.75 off the forearm (45)
        f.append(f"cross: 33.75 off the forearm fails `cross` 45, passes the frame's own 33.75 and a two-fist frame: {got}")
    two = SGS.second_fist(SS.frame("slash_wind", "attack_slash", (60.5, 30.5), 8), (60.5, 22.5))
    off = SGS.second_fist(SS.frame("slash_wind", "attack_slash", (60.5, 30.5), 8), (66.5, 36.5))
    got = [[x["clause"] for x in GP.frame_faults(ctx, q, 60.5, 30.5, 8) if x["gate"] == "G2"] for q in (two, off)]
    under = SGS.second_fist(SS.frame("slash_wind", "attack_slash", (60.5, 30.5), 8), (60.5, 38.5))
    if got != [[], ["second"]] or [x for x in GP.frame_faults(ctx, under, 60.5, 30.5, 8) if x["gate"] == "G2"]:
        f.append(f"second: the pole must run through both fists, the second above or below the grip: {got}")

    def g6(q: dict, rows: list[tuple[int, int]]) -> list[str]:
        q = {**q, "alpha": q["alpha"].copy()}
        for a, b in rows:
            q["alpha"][a:b, 55:66] = True
        s = ctx["shapes"][0]
        return [x["clause"] for x in GP.both_sides(lim["visible"], lim["pole"], s, q, GB.geometry(s, q, 60.5, 30.5, 8))]
    if "side" not in g6(fr, [(42, 59)]) or "side" in g6(fr, [(50, 59)]):
        f.append("side: a side showing 6 of 23 px must fail `sideShare`, one showing 14 pass")
    guard = {**fr, "name": "defend"}
    if g6(guard, [(36, 59)]) or "pole" not in g6(guard, [(36, 59), (15, 25)]):
        f.append(f"one: a `one` frame reads `pole` on the side that shows more: {g6(guard, [(36, 59)])}")
    if (GP.wrist_excess(ctx, fr, 7), GP.wrist_excess(ctx, fr, 12), GP.wrist_excess(ctx, {**fr, "plant": True}, 7)) != (33.75, 0.0, 0.0):
        f.append("square: the wrist cost is the degrees under `square` off the forearm's line, 0 when planted")
    return f


def run() -> list[str]:
    intent = SG.load("staff")
    return _front(intent) + _rules(intent)
