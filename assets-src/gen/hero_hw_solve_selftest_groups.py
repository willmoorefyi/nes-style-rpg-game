"""Pass HW-F (the weapon families): the hold groups' selftest on the solver's side, on synthetic heroes (no atlas).

Run by `hero_hw_blade_hold.py selftest` (tests/data/hwBladeSolve.test.ts). The heroes are the sword selftest's
(hero_hw_solve_selftest: a torso block, a 5 x 5 px fist a frame); `pole()` is a 56 px rod gripped at its middle,
`haft()` a 38 px rod gripped 30 px from its head, with the frames of `staff_frames` / `haft_frames`. The gates' side
(one seeded failure a new rule) is hero_hw_gates_selftest_groups. Cases:
  overlay   the merge (a mapping key by key, null removes, a list replaces), the attack row in the place of
            `attack_slash`, the base rules cut to the group's frames, the group's rules first
  files     every hero_hw_intent_<group>.yaml loads and validates; the base group is hero_hw_solve_intent.load()
            itself; a stub says so; haft and staff are not stubs and name their models
  keys      `frame_of`, a list of `near`, `prefer: fists`
  plant     the staff's `ready` and `idle_b`, planted today, are kept as `plant` rows; a pole carried today on a
            planted frame is re-solved to a planted row (`keep` false); G5 lets the planted `ready` open the cast
            90 degrees away only through `plantFree`
  fists     a two-fist heavy key takes the line through its fists as its preferred angle, and its row says
            `two_hand` when an `over_extra` rect lies on the second fist
  f3        the haft group turned on: `fists_axis` reads the fists' line the way round a rule's window allows (a
            second fist on the butt); `two_fist` is off where both hands share one box (R10) and on a frame
            `twoFist.oneHand` names for the class; a `tip` frame also tries grip points up to `limits.fist.lift` px
            above the fist centre, any other frame none; the gather of the cast in the resting hand may be level
            (the haft's own `cast_gather` rule), the rest of the cast and the sword's gather may not
  header    a group's table text carries its header keys and orders `<frame>@<animation>` after its frame
"""
from __future__ import annotations

import copy
import json

from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_groups as SG
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_report as SR
from gen import hero_hw_solve_selftest as SS
from gen import hero_hw_solve_today as ST

CELL = 80


def pole() -> dict:
    """A pole in a mid group's form: gripped at its middle; `own` = the art's frames (here the same)."""
    s = SS.rod(28, 28)
    return {**s, "id": "pole", "shape": "pole", "own": s["frames"]}


def haft() -> dict:
    return {**SS.rod(30, 8), "id": "haft", "shape": "haft"}


def data(intent: dict, shape: dict, frames: list[dict]) -> dict:
    """SS.data with the group's context (hero_hw_solve_today.group_ctx) and one shape."""
    d = SS.data(intent, frames)
    d["ctx"].update(shapes=[shape], **ST.group_ctx(intent))
    return d


def staff_frames() -> list[dict]:
    """idle planted at the fist (as the idle hold draws it today), the run and `evade` carried at the middle."""
    out = [SS.frame("ready", "idle", (20.5, 50.5), 8), SS.frame("idle_b", "idle", (20.5, 51.5), 8),
           SS.frame("run_a", "run", (16.5, 45.5), 4), SS.frame("run_b", "run", (17.5, 45.5), 4),
           SS.frame("evade", "evade", (60.5, 30.5), 8)]
    for f in out[:2]:
        f["todays"][0]["plant"] = True
    return out


def second_fist(fr: dict, at: tuple[float, float], extra: bool = True) -> dict:
    """`fr` as a two-fist frame: the other hand's 5 x 5 fist at `at` (body px), an `over_extra` rect on it."""
    x0, y0 = int(at[0] - 2.5), int(at[1] - 2.5)
    fr["alpha"] = fr["alpha"].copy()
    fr["alpha"][y0:y0 + 5, x0:x0 + 5] = True
    fr.update(other={"vis": "full", "fist": [at[0], at[1]], "box": [x0, y0, x0 + 4, y0 + 4]}, two_fist=True,
              extra=[{"rect": [x0, y0, x0 + 4, y0 + 4]}] if extra else [])
    return fr


def haft_frames() -> list[dict]:
    """idle and the heavy swing (the slash selftest's fists); the raise and the strike with a second fist 8 px up
    the haft; `victory` raised clear of the torso."""
    f = SS.frame
    vic = {**f("victory", "victory", (60.5, 40.5), 8), "raised": True}
    return [f("ready", "idle", (20.5, 50.5), 2), f("idle_b", "idle", (20.5, 51.5), 2),
            f("heavy_b1", "attack_heavy", (21.5, 49.5), 4),
            second_fist(f("heavy_raise", "attack_heavy", (55.5, 14.5), 10, 90.0), (58.5, 7.5)),
            second_fist(f("heavy_strike", "attack_heavy", (12.5, 46.5), 0, 0.0), (4.5, 46.5)),
            f("heavy_b2", "attack_heavy", (14.5, 48.5), 31), f("heavy_follow", "attack_heavy", (22.5, 58.5), 29),
            f("heavy_b3", "attack_heavy", (21.5, 55.5), 31), vic]


def _overlay() -> list[str]:
    f = []
    got = SG.merge({"a": {"x": 1, "y": 2}, "l": [1, 2], "k": 3}, {"a": {"y": None, "z": 4}, "l": [9], "k": None})
    if got != {"a": {"x": 1, "z": 4}, "l": [9]}:
        f.append(f"overlay: merge gave {got}")
    base = SI.load()
    over = {"group": "t", "families": ["axe"], "model": "haft", "playback": {"attack_heavy": ["ready", "heavy_raise"]},
            "rules": [{"frames": ["heavy_raise"], "intent": "t", "prefer": 90, "window": [45, 135]}]}
    t = SG.overlay(copy.deepcopy(base), over, "t.yaml")
    if "attack_slash" in t["playback"] or list(t["playback"]).index("attack_heavy") != list(base["playback"]).index("attack_slash"):
        f.append("overlay: the attack row did not replace attack_slash in place")
    if t["rules"][0]["frames"] != ["heavy_raise"] or any(x.startswith("slash_") for r in t["rules"] for x in r["frames"]):
        f.append("overlay: the group's rules are not first, or a base rule kept a frame the group does not play")
    if t["aliases"] or base["aliases"] != SI.load()["aliases"]:
        f.append("overlay: an alias of a frame the group does not play survived, or the base table was changed")
    try:
        SG.overlay(base, {**over, "model": "nope"}, "t.yaml")
        f.append("overlay: an unknown model was accepted")
    except ValueError:
        pass
    return f


def _files() -> list[str]:
    f = []
    if SG.load(None) != SI.load() or SG.load(SG.BASE) != SI.load() or SG.names()[0] != SG.BASE:
        f.append("files: the base group is not the sword table")
    for g in SG.names()[1:]:
        try:
            t = SG.load(g)
        except ValueError as e:
            f.append(f"files: {e}")
            continue
        if t["group"] != g or t["model"] not in SG.MODEL_LIMITS:
            f.append(f"files: {g}: group / model")
    live = {g: SG.load(g) for g in ("haft", "staff")}
    if any(t.get("stub") for t in live.values()) or (live["haft"]["model"], live["staff"]["model"]) != ("haft", "pole"):
        f.append("files: haft and staff must be live tables of the models haft and pole")
    if "attack_slash" in live["haft"]["playback"] or "ready@walk" not in live["staff"]["playback"]["walk"]:
        f.append("files: haft plays the heavy keys; the staff's walk shows ready@walk")
    if live["haft"]["today"] != {"without": ["carryGrip"]} or live["staff"]["grip"] != {"mid": 0.5}:
        f.append("files: haft reads today without the carry grip; the staff is gripped at 0.5")
    return f


def _keys() -> list[str]:
    f = []
    if SI.frame_of("ready@walk") != ("ready", "walk") or SI.frame_of("ready") != ("ready", None):
        f.append("keys: frame_of")
    rule = {"frames": ["walk_b"], "prefer": 78.75, "near": [{"of": "a", "within": 22.5}, {"of": "b", "within": 22.5}]}
    if SI._refs_of(rule) != ["a", "b"] or not SI.relative_ok(rule, 90.0, {"a": 78.75, "b": 101.25}) \
            or SI.relative_ok(rule, 90.0, {"a": 78.75, "b": 123.75}):
        f.append("keys: a list of `near` must hold every clause")
    r = {"prefer": "fists", "else": 112.5, "window": [67.5, 157.5]}
    if (SI.prefer_of(r, None, None, {}, 101.25), SI.prefer_of(r, None, None, {}), SI.prefer_of(r, None, None, {}, 0.0)) \
            != (101.25, 112.5, 112.5):
        f.append("keys: `prefer: fists` is the fists' line inside the window, else `else`")
    return f


def _plant(intent: dict) -> list[str]:
    f = []
    res = SC.solve_class(intent, data(intent, pole(), staff_frames()))
    row = res["rows"]["ready"]
    want = {"x": 20.5, "y": 50.5, "a": 8, "z": "back", "over": False, "keep": True, "body": "0" * 8, "plant": True}
    if row != want or res["frames"]["ready"]["status"] != "keep" or not res["rows"]["idle_b"].get("plant"):
        f.append(f"plant: a planted `ready` was not kept as a plant row: {row}")
    if any(res["rows"][n].get("plant") for n in ("run_a", "run_b", "evade")) or not res["rows"]["run_a"]["keep"]:
        f.append(f"plant: a carried frame became planted or moved: {res['rows']['run_a']}")
    carried = staff_frames()
    del carried[0]["todays"][0]["plant"]               # the same point and angle, drawn carried today
    res = SC.solve_class(intent, data(intent, pole(), carried))
    row = res["rows"]["ready"]
    if not row.get("plant") or row["keep"] or res["frames"]["ready"]["status"] != "solved":
        f.append(f"plant: a pole carried today on a planted frame must be re-solved planted: {row}")
    # G5: the planted ready (90) opens the cast at 146.25: free with plantFree, an `open` fault without it
    facts = {"hand": "lead", "fist": (20.5, 50.5), "fore": None}
    cu, cv = {"x": 20.5, "y": 50.5, "a": 8, "plant": True}, {"x": 23.5, "y": 50.5, "a": 13}
    strict = SG.merge(intent, {"limits": {"continuity": {"plantFree": []}}})
    got = SI.step_fault(strict, "ready", "cast_gather", facts, facts, True, cu, cv)
    if SI.step_fault(intent, "ready", "cast_gather", facts, facts, True, cu, cv) or (got or {}).get("clause") != "open":
        f.append(f"plant: planted -> carried must skip `open` and `offset` only through plantFree: {got}")
    if (SI.step_fault(intent, "a", "b", facts, facts, False, {**cu, "plant": False}, cv) or {}).get("clause") != "offset":
        f.append("plant: two carried frames still hold the grip's offset")
    return f


def _fists(intent: dict) -> list[str]:
    f = []
    frames = haft_frames()
    frames[3]["todays"][0]["a"] = 7                    # the raise drawn at 78.75 today; its fists' line is 113.2
    frames[3]["two_hand"] = True                       # (hero_hw_solve_today.two_fist: a rect on the second fist)
    res = SC.solve_class(intent, data(intent, haft(), frames))
    row = res["rows"].get("heavy_raise")
    if not row or row["a"] != 10 or not row.get("two_hand") or row.get("lock"):
        f.append(f"fists: the raise must turn to its fists' line (112.5) as a solver-written two_hand row: {row}")
    hr = {"rec": frames[3]["rec"], "other": frames[3]["other"], "hidden": False, "extra": frames[3]["extra"]}
    if ST.two_fist(intent, "heavy_raise", hr) != {"two_fist": True, "two_hand": True} or ST.two_fist(intent, "ready", hr) \
            or ST.two_fist(intent, "heavy_raise", {**hr, "other": {**hr["other"], "fist": [58.5, 40.5]}}):
        f.append("fists: two_fist reads a twoFist frame whose second fist is within `apart` px")
    return f


def _f3(intent: dict) -> list[str]:
    f = []
    fr = second_fist(SS.frame("heavy_strike", "attack_heavy", (12.5, 46.5), 0, 0.0), (18.5, 46.5))     # 6 px behind: the butt
    front = lambda a: SI.static_ok({"window": [315, 33.75]}, a)     # noqa: E731
    if (ST.fists_line(fr), ST.fists_axis(fr, front), ST.fists_axis(fr), ST.fists_axis(fr, lambda a: False)) != (180.0, 0.0, 180.0, None):
        f.append("f3: fists_axis must give the line the way round the window allows (0 for a fist on the butt), else None")
    hr = {"rec": fr["rec"], "other": fr["other"], "hidden": False, "extra": []}
    one = {**intent, "twoFist": {**intent["twoFist"], "oneHand": {"knight": ["heavy_strike"]}}}
    if ST.two_fist(one, "heavy_strike", hr, "warrior") != {"two_fist": True} or ST.two_fist(one, "heavy_strike", hr, "knight") \
            or ST.two_fist(intent, "heavy_strike", {**hr, "other": {**hr["other"], "fist": fr["rec"]["fist"]}}):
        f.append("f3: two_fist is off for a class's `oneHand` frame and where both hands share one box")
    tip = {**SS.frame("kneel", "kneel", (20.5, 50.5), 30), "tip": True}
    lift = intent["limits"]["fist"]["lift"]
    up = sorted(50.5 - y for x, y in SC._points(intent, tip, None, []) if x == 20.5 and y < 50.5)
    if up != [d / 2 for d in range(1, int(2 * lift) + 1)] or len(SC._points(intent, {**tip, "tip": False}, None, [])) != 1:
        f.append(f"f3: a tip frame tries every half px up to `lift` ({lift}) above the fist centre, another frame none: {up}")
    # F3 resume: the haft's own `cast_gather` rule (the resting hand; the ninja's fist at the chest): level is inside
    # its window, head-up is not; `cast_rise` and the sword table's gather keep the sword's window (the seeded failure)
    g, r, s = (SI.rule_for(t, "ninja", n, False, False) for t, n in ((intent, "cast_gather"), (intent, "cast_rise"), (SI.load(), "cast_gather")))
    if [SI.static_ok(x, 0.0) for x in (g, r, s)] != [True, False, False] or SI.static_ok(g, 22.5) \
            or "window" in SI.rule_for(intent, "ninja", "cast_gather", True, False):
        f.append("f3: the haft's cast_gather in the resting hand allows level, not head-up; cast_rise and the sword's refuse level")
    return f


def _header(intent: dict) -> list[str]:
    rows = {"ready": {"a": 8}, "ready@walk": {"a": 7}, "walk_a": {"a": 7}}
    text = SR.table_text("warrior", intent["families"], rows, ["walk_a", "ready"], {"group": "staff", "mid": 0.5, "minHead": 6})
    t = json.loads(text)
    ok = list(t["frames"]) == ["walk_a", "ready", "ready@walk"] and (t["group"], t["mid"], t["minHead"]) == ("staff", 0.5, 6)
    same = SR.table_text("warrior", ["sword"], {"ready": {"a": 1}}, ["ready"]) == \
        '{"class": "warrior", "version": 1, "families": ["sword"], "frames": {\n  "ready": {"a": 1}\n}}\n'
    return [] if ok and same else [f"header: {text}"]


def run() -> list[str]:
    fails = _overlay() + _files() + _keys()
    staff, hafts = SG.load("staff"), SG.load("haft")
    return fails + _plant(staff) + _fists(hafts) + _f3(hafts) + _header(staff)
