"""Pass HW-S (sword hold, WP3): the hold solver's selftest, on synthetic heroes (no atlas, no record file).

Run by `hero_hw_blade_hold.py selftest` (tests/data/hwBladeSolve.test.ts). The hero is a torso block with a 5 x 5 px
fist per frame; the weapon a 3 px wide rod, 24 px of blade and 5 px of handle, drawn at the 32 hold angles. Cases:
  helpers    the window test, the angular distance, the hold index, the arc, the layered shortest path
  keep       a frame that meets every limit stays `keep` with the identical point, angle and layer
  strike     a strike hanging down (292.5) from an arm extended left is re-solved into the strike window
  lock       a `lock` row is left as it is, outside its window or not
  unpin      two kept neighbours 101.25 degrees apart with a still fist: the one further from its preferred angle
             is released and re-solved, the other stays
  travel     the same pair with the fist travelling 12 px: the step is the hand's own, both stay
  point      today's point 3 px off the fist: the angle is kept (not turned to the preferred one), the point moves
  layer      a lead fist drawn across the torso whose blade is hidden behind it: no turn within 45 degrees shows
             it, so today's placement stands, the frame is infeasible and a `front` exception is proposed
  table      the intent table loads and covers every frame; the table text is stable and parses
  guard      (ruling R2) a `front` hold whose guard lies under the fist mask is no limit of the solver's: kept
  shapes     (ruling R4) `keep` is judged against the reference shape: a frame that takes another shape's placement
             of today (the reference one fails) is `solved`, not `keep`
"""
from __future__ import annotations

import json
import math

import numpy as np

from gen import hero_hw_solve as SV
from gen import hero_hw_solve_class as SC
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_report as SR

CELL = 80


def rod(length: int = 24, tail: int = 5) -> dict:
    """A synthetic weapon in the weapon atlas's form: `frames[a]` = [0, 0, w, h, gx, gy], `px[a]` its opaque px."""
    frames, px = [], []
    for a in range(SV.ANGLES):
        th = math.radians(a * SV.STEP)
        ux, uy = -math.cos(th), -math.sin(th)
        pts = {(math.floor(0.5 + t / 2 * ux - s * uy), math.floor(0.5 + t / 2 * uy + s * ux))
               for t in range(-2 * tail, 2 * length + 1) for s in (-1, 0, 1)}
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        m = np.zeros((max(p[1] for p in pts) - y0 + 1, max(p[0] for p in pts) - x0 + 1), bool)
        for x, y in pts:
            m[y - y0, x - x0] = True
        frames.append([0, 0, m.shape[1], m.shape[0], 0.5 - x0, 0.5 - y0])
        px.append(np.nonzero(m))
    return {"id": "rod", "shape": "rod", "frames": frames, "px": px}


def frame(name: str, anim: str, fist: tuple[float, float], a: int, fore: float | None = None, z: str = "back",
          lock: dict | None = None) -> dict:
    """A frame whose weapon hand is the lead fist at `fist`, drawing the rod today at the fist centre, index a."""
    alpha = np.zeros((CELL, CELL), bool)
    alpha[20:77, 30:51] = True                                  # the torso: columns 30-50, rows 20-76
    x0, y0 = int(fist[0] - 2.5), int(fist[1] - 2.5)
    hand = np.zeros((CELL, CELL), bool)
    hand[y0:y0 + 5, x0:x0 + 5] = True
    return {"name": name, "anim": anim, "hand": "lead", "z": z, "hidden": False, "can_hold": True, "side": "free",
            "rec": {"vis": "full", "fist": [fist[0], fist[1]], "box": [x0, y0, x0 + 4, y0 + 4], "closed": True,
                    "fore": fore, "px": 25},
            "alpha": alpha | hand, "hmask": hand, "fmask": hand, "body": "0" * 8, "raised": False, "lock": lock,
            "source": "synthetic", "todays": [{"x": fist[0], "y": fist[1], "a": a, "z": z}]}


def data(intent: dict, frames: list[dict]) -> dict:
    ctx = {"foot": 76, "limits": intent["limits"], "shapes": [rod()]}
    return {"cls": "warrior", "ctx": ctx, "idle_hand": "lead", "frames": {f["name"]: f for f in frames}, "aliases": {}}


def slash(strike_lock: dict | None = None) -> list[dict]:
    """idle and the slash loop; every frame meets its limits today but the strike, which hangs down at 292.5."""
    return [frame("ready", "idle", (20.5, 50.5), 2), frame("idle_b", "idle", (20.5, 51.5), 2),
            frame("slash_b1", "attack_slash", (21.5, 49.5), 4), frame("slash_wind", "attack_slash", (55.5, 14.5), 11, 90.0),
            frame("slash_strike", "attack_slash", (12.5, 46.5), 26, 0.0, lock=strike_lock),
            frame("slash_b2", "attack_slash", (14.5, 48.5), 27), frame("slash_follow", "attack_slash", (22.5, 58.5), 29),
            frame("slash_b3", "attack_slash", (21.5, 55.5), 31)]


def _helpers() -> list[str]:
    f = []
    win = [(0, True), (45, True), (303.75, True), (90, True), (101.25, False), (180, False), (292.5, False)]
    f += [f"inside({a}, 303.75, 90) is not {want}" for a, want in win if SV.inside(a, 303.75, 90) != want]
    f += [f"inside({a}, 56.25, 191.25) is not {want}" for a, want in ((123.75, True), (45, False), (337.5, False))
          if SV.inside(a, 56.25, 191.25) != want]
    if (SV.dist(350, 10), SV.dist(10, 350), SV.dist(0, 180), SV.signed(350, 10), SV.signed(10, 350)) != (20, 20, 180, 20, -20):
        f.append("dist / signed across 0")
    if [SV.index(v) for v in (292.5, 295.82, 354.4, 0, 359.9)] != [26, 26, 0, 0, 0]:
        f.append("index")
    if SV.arc(337.5, 326.25, 22.5) != (303.75, 0.0) or SV.arc(326.25, 22.5, 22.5) != (303.75, 45.0) or SV.arc(0, 180, 90) is not None:
        f.append(f"arc: {SV.arc(337.5, 326.25, 22.5)} {SV.arc(326.25, 22.5, 22.5)}")
    if abs(SV.turn(22.5, 123.75, 0.35) - 57.9375) > 1e-6 or abs(SV.turn(350, 10, 0.5)) > 1e-6:
        f.append("turn")
    # the layered path: three frames, the middle one's cost reads both neighbours (a bridge); c is forced to 2
    cands = {n: [{"a": a, "cost": 0.0} for a in range(4)] for n in "abc"}
    terms = [(("b", "a", "c"), lambda b, a, c: abs(2 * b["a"] - a["a"] - c["a"]), "window of b"),
             (("a",), lambda a: 3.0 * a["a"], "a"), (("c",), lambda c: None if c["a"] != 2 else 0.0, "c")]
    got = SV.shortest(list("abc"), cands, terms)
    if got is None or [got[1][n]["a"] for n in "abc"] != [0, 1, 2] or got[0] != 0:
        f.append(f"shortest: {got}")
    if SV.shortest(list("abc"), cands, terms + [(("a", "c"), lambda a, c: None, "never")]) is not None:
        f.append("shortest: an infeasible graph gave a path")
    return f


def _keep(intent: dict) -> list[str]:
    res = SC.solve_class(intent, data(intent, slash()[:2]))
    row = res["rows"]["ready"]
    want = {"x": 20.5, "y": 50.5, "a": 2, "z": "back", "over": False, "keep": True, "body": "0" * 8}
    out = [] if row == want and res["frames"]["ready"]["status"] == "keep" else [f"keep: ready became {row}"]
    return out + ([] if res["rows"]["idle_b"]["keep"] else ["keep: idle_b was moved"])


def _strike(intent: dict) -> list[str]:
    res = SC.solve_class(intent, data(intent, slash()))
    row, note = res["rows"]["slash_strike"], res["frames"]["slash_strike"]
    out = []
    # 337.5, the strike's preferred angle: the kept bridge after it (slash_b2, 303.75) does not pull it back
    if row["keep"] or row["a"] != 30 or note["status"] != "solved":
        out.append(f"strike: {row} ({note['status']})")
    if not any(w.startswith("H3") for w in note["fails"]):
        out.append(f"strike: today's 292.5 was not refused by the window: {note['fails']}")
    moved = [n for n, r in res["rows"].items() if n != "slash_strike" and not r["keep"]]
    return out + ([f"strike: frames that passed were moved: {moved}"] if moved else [])


def _lock(intent: dict) -> list[str]:
    lock = {"x": 12.5, "y": 46.5, "a": 26, "z": "back", "over": False, "keep": True, "body": "0" * 8,
            "why": "evaluator: the body pivots, the blade hangs", "lock": True}
    res = SC.solve_class(intent, data(intent, slash(lock)))
    ok = res["rows"]["slash_strike"] == lock and res["frames"]["slash_strike"]["status"] == "locked"
    return [] if ok else [f"lock: {res['rows']['slash_strike']}"]


def _pair(intent: dict, gap: float) -> dict:
    """run_a at 315 and run_b at 56.25 (both inside the run window, 101.25 apart), the fists `gap` px apart."""
    return SC.solve_class(intent, data(intent, slash()[:2] + [frame("run_a", "run", (16.5, 45.5), 28),
                                                             frame("run_b", "run", (16.5 + gap, 45.5), 5)]))


def _unpin(intent: dict) -> list[str]:
    res = _pair(intent, 11.0)
    a, b = res["rows"]["run_a"], res["rows"]["run_b"]
    out = []
    # preferred 11.25: run_a (315) is 56.25 from it, run_b (56.25) is 45: run_a is the one released
    if not b["keep"] or b["a"] != 5 or a["keep"] or SV.dist(a["a"] * SV.STEP, b["a"] * SV.STEP) > 90:
        out.append(f"unpin: run_a {a}, run_b {b}")
    if not (res["frames"]["run_a"]["unpinned"] or "").startswith("continuity"):
        out.append(f"unpin: no reason reported: {res['frames']['run_a']}")
    return out


def _travel(intent: dict) -> list[str]:
    res = _pair(intent, 12.0)
    ok = all(res["rows"][n]["keep"] and res["frames"][n]["status"] == "keep" for n in ("run_a", "run_b"))
    f = [] if ok else [f"travel: a 12 px swing did not free the step: {res['rows']['run_a']}, {res['rows']['run_b']}"]
    lead = {"hand": "lead", "fist": (20.0, 50.0), "fore": 0.0}
    turned = SI.pair_term(intent, "run_a", "run_b", lead, {**lead, "fore": 90.0}, False)
    still = SI.pair_term(intent, "run_a", "run_b", lead, lead, False)
    c0, c1 = {"x": 20.0, "y": 50.0, "a": 0}, {"x": 20.0, "y": 50.0, "a": 12}      # 135 degrees apart
    if turned[1](c0, c1) is None or still[1](c0, c1) is not None:
        f.append("travel: a forearm turned 90 must free a 135 step, a still one must not")
    if SI.pair_term(intent, "ready", "cast_gather", lead, {**lead, "hand": "rear"}, True) is not None:
        f.append("travel: a change of hand has no continuity term")
    return f


def _point(intent: dict) -> list[str]:
    fr = frame("evade", "evade", (20.5, 30.5), 4)                 # 45 degrees: inside evade's window, not its preferred 90
    fr["todays"] = [{"x": 23.5, "y": 30.5, "a": 4, "z": "back"}]  # the grip 3 px off the fist centre, outside its box
    res = SC.solve_class(intent, data(intent, slash()[:2] + [fr]))
    row, note = res["rows"]["evade"], res["frames"]["evade"]
    ok = (row["x"], row["y"], row["a"], row["keep"]) == (20.5, 30.5, 4, False) and note["status"] == "solved" \
        and any(w.startswith("H1") for w in note["fails"])
    return [] if ok else [f"point: {row} {note}"]


def _layer(intent: dict) -> list[str]:
    fr = {**frame("hurt", "hurt", (48.5, 50.5), 0), "side": "front"}      # the blade runs left behind the torso
    res = SC.solve_class(intent, data(intent, slash()[:2] + [fr]))
    row, note = res["rows"]["hurt"], res["frames"]["hurt"]
    out = []
    if not row["keep"] or row["a"] != 0 or note["status"] != "infeasible" or "exception is proposed" not in row.get("why", ""):
        out.append(f"layer: {row} ({note['status']})")
    if [(q["frame"], q["passes"]) for q in res["proposals"]] != [("hurt", True)]:
        out.append(f"layer: proposals {res['proposals']}")
    free = {**fr, "side": "free"}       # the same fist read as clear of the torso: no proposal, solved on `back`
    res = SC.solve_class(intent, data(intent, slash()[:2] + [free]))
    if res["proposals"] or res["rows"]["hurt"]["keep"] or res["frames"]["hurt"]["status"] != "solved":
        out.append(f"layer: a free fist was not solved on its layer: {res['rows']['hurt']}")
    return out


def _table(intent: dict) -> list[str]:
    f = []
    for name in {n for seq in intent["playback"].values() for n in seq}:
        for same in (True, False):
            for raised in (True, False):
                SI.rule_for(intent, "warrior", name, same, raised)       # raises when no rule covers the case
    if "near" in SI.rule_for(intent, "black_mage", "walk_a", True, False) or "near" not in SI.rule_for(intent, "thief", "walk_a", True, False):
        f.append("table: the black mage's walk keeps no 45 limit; every other class's does")
    if SI.rule_for(intent, "monk", "victory", True, True)["prefer"] != 90 or SI.rule_for(intent, "thief", "victory", True, False)["prefer"] != "keep":
        f.append("table: victory raised / low")
    if "near" not in SI.rule_for(intent, "knight", "cast", True, False) or "window" not in SI.rule_for(intent, "red_wizard", "cast", False, False):
        f.append("table: cast in ready's hand / in the resting hand")
    rows = SC.solve_class(intent, data(intent, slash()))["rows"]
    text = SR.table_text("warrior", intent["families"], rows, ["ready", "idle_b", "slash_strike", "nope"])
    if text != SR.table_text("warrior", intent["families"], dict(reversed(rows.items())), ["ready", "idle_b", "slash_strike"]):
        f.append("table: the text depends on the rows' order")
    if list(json.loads(text)["frames"]) != ["ready", "idle_b", "slash_strike"] or not text.endswith("}}\n"):
        f.append("table: the text does not parse to the frames in sheet order")
    return f


def _guard(intent: dict) -> list[str]:
    """R2: the fist mask (13 x 13 px here) covers the guard's slices; the handle is held and the blade shows from 6 px
    out, so every hard clause passes and today's placement is kept. Before the ruling the guard clause refused it."""
    from gen import hero_hw_gates_blade as GB
    fr = frame("offhand", "offhand", (62.5, 40.5), 24, z="front")         # straight down (FIX1: not a `defend` angle)
    fr["fmask"] = np.zeros((CELL, CELL), bool)
    fr["fmask"][34:47, 56:69] = True
    d = data(intent, slash()[:2] + [fr])
    g = GB.geometry(d["ctx"]["shapes"][0], fr, 62.5, 40.5, 24)
    got = list(GB.visible(intent["limits"]["visible"], d["ctx"]["shapes"][0], {**fr, "tip": False}, g))
    out = [] if [(f["clause"], f.get("report")) for f in got] == [("guard", True)] else [f"guard: the seed gives {got}"]
    res = SC.solve_class(intent, d)
    row, note = res["rows"]["offhand"], res["frames"]["offhand"]
    if not row["keep"] or note["status"] != "keep" or note["fails"]:
        out.append(f"guard: a covered guard refused today's placement: {row} {note['fails']}")
    return out


def _shapes(intent: dict) -> list[str]:
    """R4: evade's reference placement sits 3 px off the fist (H1); the row is a second shape's, so `solved`."""
    fr = frame("evade", "evade", (20.5, 30.5), 4)
    fr["todays"] = [{"x": 23.5, "y": 30.5, "a": 4, "z": "back"}, {"x": 20.5, "y": 30.5, "a": 4, "z": "back"}]
    res = SC.solve_class(intent, data(intent, slash()[:2] + [fr]))
    row, note = res["rows"]["evade"], res["frames"]["evade"]
    ok = (row["x"], row["y"], row["a"], row["keep"]) == (20.5, 30.5, 4, False) and note["status"] == "solved"
    return [] if ok else [f"shapes: {row} ({note['status']})"]


def run() -> list[str]:
    intent = SI.load()
    fails = _helpers()
    for case in (_keep, _strike, _lock, _unpin, _travel, _point, _layer, _table, _guard, _shapes):
        fails += case(intent)
    return fails
