"""Pass HW-S (sword hold, WP3; design 2026-12-13 section 3): the hold table of one class, from prepared inputs.

  solve_class(intent, data) -> {rows: {frame: row}, frames: {frame: note}, proposals: [..]}

`data` (hero_hw_solve_inputs.class_data, or the selftest's synthetic one) =
  {cls, ctx (hero_hw_solve_limits), idle_hand, aliases: {alias: {of, body}},
   frames: {name: {name, anim, hand, z, hidden, can_hold, rec, side, alpha, hmask, fmask, body, raised, lock,
                   todays: [{x, y, a, z}, ...]}}}
`todays`: the frame's drawn placement today per art shape (after the weaponHands override and the ground rule),
distinct ones only, the longest shape's first; empty when the frame draws no weapon today.
Rulings R4, R5: a row is ONE placement for every art shape and animation; `keep` is judged against the reference
shape (`todays[0]`) in the frame's own animation (idle for `ready`: its row and idle layer are the walk's too).

The order (design: "solve ready first and pin it in every animation that shows it"): the idle animation, then every
other animation of the intent table's `playback`, each with hero_hw_solve.solve_sequence.
A row is {x, y, a, z, over, keep, body, why?, lock?, by?, loose_hand?, skip?}. `keep`: the row is a placement drawn
today. A frame with no candidate that meets H1-H6 (WP5: or whose sequence breaks) keeps today's placement and says so
in `why` (design section 5 decides what follows).
WP5b, the rulings R14 to R16 (hero_hw_solve_rows.py words them): a frame whose pick meets its own limits and breaks
only continuity with a neighbour is written as a `lock` row (`by: solver`, R14); a weapon hand that cannot hold a
hilt is solved like any other and its row says `loose_hand` (R15); every other infeasible frame keeps today's
placement and its row carries `skip`, so the table has no row for it (R16).
The layer `z` is the hand's (or the frame's weaponHands exception) and is never changed here; `proposals` lists the
lead-hand frames drawn across the front of the torso whose blade fails H5 behind the body.

Two refinements of the design's keep rule and candidates, both so that a reviewed ANGLE is not lost to a point fault:
  - the grip points tried are today's, the fist centre and the fist centre shifted by a playback neighbour's offset
    (G5 holds the offset from the fist within 2 px between neighbours; with only two points a kept frame and its
    neighbour could not agree);
  - a frame whose placement today fails only at its point (H1, or H5 at that point) is pinned at today's angle on
    another of those points; it is re-solved over all angles only when its angle itself fails or its sequence
    releases it.
HW-F (the weapon families): a frame whose rule says `plant` has planted candidates (`plant: True`: the weapon upright
through the point, its foot on the ground; the row says `plant`), judged by the group's handling model
(hero_hw_gates_rules); today's placement may be planted too (`todays[i].plant`) and is `keep` only as the same kind.
`prefer: fists` reads the line through a two-fist frame's fists (hero_hw_solve_today.fists_line).
HW-F F4 (ruling R24, hero_hw_solve_layer.py): a group whose table says `frontHold` may hold a frame that has no
candidate on its hand's layer in front, with the fist mask, where the record draws its fist free of the torso or in
front of it; the row's `z` is then `front` (the one case in which the solver's row is not on the hand's layer).
"""
from __future__ import annotations

import math

from gen import hero_hw_solve as SV
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_layer as SY
from gen import hero_hw_solve_limits as SL
from gen import hero_hw_solve_rows as RW
from gen import hero_hw_solve_today as ST
from gen.hero_hw_solve_rows import own_failures as _own_failures


def _points(intent: dict, fr: dict, today: dict | None, offsets: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """The grip points to try, in order: today's, the fist centre, the fist centre shifted as a playback neighbour's
    point is shifted off its own fist (so neighbours can share one offset, G5); each passes H1. A hidden hand keeps
    its inferred point."""
    if fr["hidden"]:
        return [(today["x"], today["y"])] if today else []
    fist = (fr["rec"] or {}).get("fist")
    raw = [(today["x"], today["y"])] if today else []
    # a shifted point is put on the half-px grid the fist centres are on
    raw += [(fist[0], fist[1])] + [(math.floor(2 * (fist[0] + dx) + 0.5) / 2, math.floor(2 * (fist[1] + dy) + 0.5) / 2)
                                   for dx, dy in offsets] if fist else []
    # F3 (a group's `limits.fist.lift`; the sword table has none): a frame that rests the weapon's far end on the
    # ground (`tip`) may also grip up to `lift` px above the fist centre, in half px, so one row can rest a short
    # shape's head without sinking the longest shape's (a haft row serves hammers of 45 px and a great axe of 62)
    raw += [(fist[0], fist[1] - d / 2) for d in range(1, int(2 * intent["limits"]["fist"].get("lift", 0)) + 1)] if fist and fr.get("tip") else []
    out: list[tuple[float, float]] = []
    for x, y in raw:
        pt = (round(float(x), 2), round(float(y), 2))
        if all(math.dist(pt, q) > 0.25 for q in out) and SL.in_fist(intent["limits"]["fist"], fr, *pt) is None:
            out.append(pt)
    return out


def _candidates(intent: dict, ctx: dict, fr: dict, rule: dict, today: dict | None, tip: float | None,
                pts: list[tuple[float, float]], angles=range(SV.ANGLES)) -> list[dict]:
    """Every (point, angle) of `pts` x `angles` that meets the frame's own limits, each with its static cost."""
    k = intent["cost"]
    pref = SI.prefer_of(rule, today["a"] * SV.STEP if today else None, tip, {},        # None: relative (a term)
                        ST.fists_axis(fr, lambda a: SI.static_ok(rule, a)))
    kind = {"plant": True} if fr.get("plant") else {}      # HW-F: a planted candidate (the row says `plant`)
    out = []
    for x, y in pts:
        for a in angles:
            if _own_failures(intent, ctx, fr, rule, x, y, a, first=True):
                continue
            ang = a * SV.STEP
            cost = k["wrist"] * SL.wrist_excess(ctx, fr, a)     # the degrees past limits.wrist.soft (the model's)
            if pref is not None:
                cost += k["prefer"] * SV.dist(ang, pref)
            if today:
                cost += k["today"] * SV.dist(ang, today["a"] * SV.STEP) + k["point"] * math.dist((x, y), (today["x"], today["y"]))
            out.append({"x": x, "y": y, "a": a, "cost": cost, **kind})
    return out


def _own(intent: dict, ctx: dict, fr: dict, rule: dict, today: dict | None, tip: float | None,
         offsets: list[tuple[float, float]]) -> tuple[list[dict], list[dict]]:
    """(the keep rule's pins, the free candidates) of the frame as `fr` draws it (HW-F: on `fr`'s layer)."""
    pts, pins = _points(intent, fr, today, offsets), []
    for t in fr["todays"]:
        # the keep rule: a placement drawn today that meets H1-H6 is kept; where only its point fails, its
        # angle is kept at another point of the fist (the angle is what was reviewed; H1 moves the point)
        own = [(t["x"], t["y"])] + [q for q in pts if math.dist(q, (t["x"], t["y"])) > 0.25]
        pins = [{**c, "kept": True} for c in _candidates(intent, ctx, fr, rule, today, tip, own, [t["a"]])]
        if pins:
            break
    return pins, _candidates(intent, ctx, fr, rule, today, tip, pts)


def _offsets(intent: dict, frames: dict[str, dict]) -> dict[str, list[tuple[float, float]]]:
    """Per frame, the offsets (today's grip point less the fist centre) of its neighbours in playback that hold the
    weapon in the same hand."""
    off = {n: (f["todays"][0]["x"] - f["rec"]["fist"][0], f["todays"][0]["y"] - f["rec"]["fist"][1])
           for n, f in frames.items() if f["todays"] and not f["hidden"] and (f["rec"] or {}).get("fist")}
    out: dict[str, list[tuple[float, float]]] = {n: [] for n in frames}
    for seq in intent["playback"].values():
        for i, u in enumerate(seq):
            v = seq[(i + 1) % len(seq)]
            if u != v and u in frames and v in frames and frames[u]["hand"] == frames[v]["hand"]:
                out[u] += [off[v]] if v in off and off[v] not in out[u] else []
                out[v] += [off[u]] if u in off and off[u] not in out[v] else []
    return out


def _prepare(intent: dict, data: dict) -> dict[str, dict]:
    """Per frame: its rule, the keep rule's pins, its free candidates and what to report about today's placement."""
    ctx, st = data["ctx"], {}
    offsets = _offsets(intent, data["frames"])
    for name, fr in data["frames"].items():
        rule = SI.rule_for(intent, data["cls"], name, fr["hand"] == data["idle_hand"], fr.get("raised", False),
                           fr.get("planted", False))                  # R13: a kneel fist planted on the ground
        fr = {**fr, "tip": bool(rule.get("tip")), **({"plant": True} if rule.get("plant") else {})}
        today = fr["todays"][0] if fr["todays"] else None
        tip = SL.tip_angle(ctx, today["y"] if today else (fr["rec"] or {}).get("fist", [0, 0])[1], rule["window"]) \
            if rule["prefer"] == "tip" else None
        s = {"fr": fr, "rule": rule, "today": today, "tip": tip, "pins": [], "fixed": False, "free": [],
             "status": "solved", "fails": [], "why": None, "propose": False}
        st[name] = s
        if fr.get("lock"):                               # a hand-set row: left alone, never released, never checked
            s.update(pins=[{k: fr["lock"][k] for k in ("x", "y", "a")}], fixed=True, status="locked")
            continue
        if today:
            # (HW-F: today's placement is judged as the kind it is drawn, planted or carried, not as the rule's)
            as_drawn = fr if bool(today.get("plant")) == bool(fr.get("plant")) else {**fr, "plant": bool(today.get("plant"))}
            s["fails"] = _own_failures(intent, ctx, as_drawn, rule, today["x"], today["y"], today["a"])
        # (R15, WP5b: a weapon hand that cannot hold a hilt, open or under 8 px, was infeasible here. It is solved
        # under the same limits now; hero_hw_solve_rows flags its row `loose_hand`.)
        s["pins"], s["free"] = _own(intent, ctx, fr, rule, today, tip, offsets[name])
        # the layer rule: a lead-hand frame drawn across the torso that fails H5 behind the body gets a proposal;
        # it is not turned further than limits.layer.maxTurn on `back` to dodge the body (the layer is the question)
        s["propose"] = bool(fr["hand"] == "lead" and fr["z"] == "back" and today and (     # (R5: or H6 on `ready`'s one layer)
            fr.get("side") == "front" or fr.get("r5")) and any(f.startswith(("H5", "H6") if fr.get("r5") else "H5") for f in s["fails"]))
        if s["propose"]:
            turn = intent["limits"]["layer"]["maxTurn"]
            near = [c for c in s["free"] if SV.dist(c["a"] * SV.STEP, today["a"] * SV.STEP) <= turn + SV.EPS]
            if not near:
                best = min(s["free"], key=lambda c: c["cost"], default=None)
                s.update(pins=[today], fixed=True, free=[], status="infeasible",
                         why=f"the blade fails H5 behind the body within {turn:g} degrees of today's angle and a `front` "
                             "exception is proposed" + (f" (the nearest passing angle on `back` is {best['a'] * SV.STEP:g})" if best else ""))
            s["free"] = near
        elif not s["pins"] and not s["free"]:
            s.update(pins=[today] if today else [], fixed=True, status="infeasible",
                     why="no candidate meets " + RW.blockers(intent, ctx, s))
    # HW-F (ruling R24): a pole that cannot show on its hand's layer is held in front where its fist allows it
    SY.apply(intent, st, lambda s, fr: _own(intent, ctx, fr, s["rule"], s["today"], s["tip"], offsets[s["fr"]["name"]]))
    return st


def _far(s: dict, st: dict) -> float:
    """A kept frame's distance from its preferred angle (the frames it reads at their kept or today's angle)."""
    if not s["pins"]:
        return 0.0
    angles = {n: (o["pins"][0] if o["pins"] else o["today"])["a"] * SV.STEP for n, o in st.items() if o["pins"] or o["today"]}
    pref = SI.prefer_of(s["rule"], s["today"]["a"] * SV.STEP if s["today"] else None, s["tip"], angles)
    return 0.0 if pref is None else SV.dist(s["pins"][0]["a"] * SV.STEP, pref)


def solve_class(intent: dict, data: dict) -> dict:
    """The class's rows and notes. A note = {status: keep | solved | locked | infeasible, old, new, fails, unpinned,
    conflict, shapes}: `old` / `new` = {x, y, a, z} or None, `fails` = the limits today's placement breaks,
    `unpinned` = why a passing frame was released, `shapes` = today's placement differs between art shapes."""
    st = _prepare(intent, data)
    absent = {n for n, s in st.items() if not s["pins"] and not s["free"]}          # no weapon today, no candidate
    facts = {n: {"hand": s["fr"]["hand"], "hidden": s["fr"]["hidden"], "fist": (s["fr"]["rec"] or {}).get("fist"),
                 "fore": (s["fr"]["rec"] or {}).get("fore")} for n, s in st.items()}
    rules = {n: s["rule"] for n, s in st.items()}
    exempt = {n for n, s in st.items() if s["fixed"]}
    pick: dict[str, dict] = {}
    notes: dict[str, dict] = {n: {"unpinned": None, "conflict": None, "conflicts": []} for n in st}
    anims = ["idle"] + [a for a in intent["playback"] if a != "idle"]
    for anim in anims:
        seq = [f for f in intent["playback"][anim] if f in st and f not in absent]
        if not seq:
            continue
        order, terms = SI.sequence_terms({**intent, "playback": {anim: seq}}, anim, facts, rules, exempt)
        frames = {n: {"pins": st[n]["pins"], "free": st[n]["free"], "fixed": st[n]["fixed"], "far": _far(st[n], st)}
                  for n in order}
        res = SV.solve_sequence(order, frames, terms)
        for n, why in res["unpinned"]:
            notes[n]["unpinned"] = why
        for names, label in res["conflicts"]:             # the soft pass: name the limit on each frame it joins
            for n in names:
                if not st[n]["fixed"]:
                    notes[n]["conflict"] = label
                    notes[n]["conflicts"].append(label)   # every limit it breaks: R14 asks "only continuity?"
        for n in order:
            if n not in pick:
                pick[n] = res["pick"][n]
                if n == "ready":                          # solved once, in idle: every other animation keeps it
                    st[n].update(pins=[pick[n]], fixed=True)
                    exempt.add(n)
    rows = {}
    for n, s in st.items():
        note, today = notes[n], s["today"]
        note.update(status=s["status"], fails=s["fails"], why=s["why"], shapes=len(s["fr"]["todays"]) > 1,
                    old=today and {**today}, new=None)
        if n not in pick:
            note.update(status="infeasible", why="no weapon is drawn today and no candidate meets H1-H6")
            continue
        rows[n] = RW.finish(s, note, pick[n])             # the row and the note's final status (R14, R15, R16)
        note["new"] = {k: rows[n][k] for k in ("x", "y", "a", "z")}
    for alias, src in data.get("aliases", {}).items():   # an alias takes its source's row, on its own body cell
        if src["of"] in rows:
            rows[alias] = {**rows[src["of"]], "body": src["body"]}
    return {"rows": rows, "frames": notes, "proposals": RW.proposals(intent, data["ctx"], st)}
