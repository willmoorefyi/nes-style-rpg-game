"""Pass HW-S (sword hold, WP3; design 2026-12-13 section 3): the intent table, read and turned into solver terms.

`hero_hw_intent.yaml` (beside this file) says, per frame of the slash set, the angle a sword is meant to take (its
`prefer`) and the hard window it must stay in (H3 = gate G4), plus the limits of the sequence (G5). This module:

  load(path)                           the table, validated (unknown keys, frames and references are refused)
  rule_for(intent, cls, frame, ...)    the first rule that names the frame for this class and case
  static_ok(rule, angle)               the rule's absolute window
  prefer_of(rule, today, tip, angles)  its preferred angle (None: it reads a frame `angles` does not give)
  rule_term(intent, frame, rule)       the solver term of a rule that reads other frames (near, arc, relative prefer)
  pairs(intent, anim)                  the neighbours of one animation in playback, loops closed, each pair once
  step_fault(intent, u, v, ...)        G5 for one pair of neighbours: None, or why the step is refused. The ONE
                                       definition: `pair_term` forbids a step with it and the gates tool
                                       (hero_hw_gates.py, WP4) judges a solved table with it
  pair_term(intent, anim, u, v, ...)   the solver term of two neighbours in playback (G5)
  sequence_terms(...)                  every term of one animation

A solver candidate is {x, y, a, cost}; a frame's facts are {hand, fist, fore, hidden} of its weapon hand's record.

Pass HW-F (the weapon families): a hold group's table is this one overlaid by its own file and validated by `validate`
(hero_hw_solve_groups.py lists what a group may add: `@` keys, `plant`, `near` lists, `prefer: fists`, `plantFree`).
"""
from __future__ import annotations

import math
from pathlib import Path

import yaml

from gen import hero_hw_solve as SV

PATH = Path(__file__).resolve().parent / "hero_hw_intent.yaml"
RULE_KEYS = {"frames", "classes", "when", "intent", "prefer", "else", "window", "near", "arc", "tip", "plant"}
TOP_KEYS = {"version", "families", "playback", "aliases", "limits", "cost", "rules"}
# HW-F: what a hold group's table carries besides (hero_hw_solve_groups.py describes each)
GROUP_KEYS = {"group", "model", "grip", "plant", "twoFist", "today", "stub", "frontHold"}
LIMIT_KEYS = {"fist", "wrist", "arm", "continuity", "openers", "equal", "visible", "depth", "ground", "raised", "layer", "mask",
              "planted"}
FISTS = ("raised", "low", "planted")        # `when.fist`: R13's planted fist is a third case, neither raised nor low


def frame_of(key: str) -> tuple[str, str | None]:
    """HW-F: (hero frame, animation or None) of a frame key: `ready@walk` is `ready` inside the walk, its own row."""
    frame, _, anim = key.partition("@")
    return frame, anim or None


def nears(rule: dict) -> list[dict]:
    """A rule's `near` clauses: one {of, within}, or (HW-F) a list of them (every one must hold)."""
    n = rule.get("near")
    return [] if n is None else n if isinstance(n, list) else [n]


def _refs_of(rule: dict) -> list[str]:
    """The other frames a rule reads, in a fixed order (the term's argument order)."""
    out: list[str] = []
    p = rule.get("prefer")
    if isinstance(p, dict):
        out += [p[k] for k in ("of", "toward") if k in p] + list(p.get("mid", []))
    out += [n["of"] for n in nears(rule)]
    if "arc" in rule:
        out += [rule["arc"]["from"], rule["arc"]["to"]]
    return list(dict.fromkeys(out))


def load(path: Path | None = None) -> dict:
    """The intent table. Raises ValueError with every fault found."""
    return validate(yaml.safe_load((path or PATH).read_text()), (path or PATH).name)


def validate(t: dict, name: str = "hero_hw_intent.yaml", limits: frozenset = frozenset()) -> dict:
    """`t` when it is a sound table, else ValueError with every fault. HW-F: `limits`: its model's own limit keys."""
    top = TOP_KEYS | (GROUP_KEYS if "group" in t else set())
    bad = [f"unknown key {k}" for k in set(t) - top] + [f"unknown limit {k}" for k in set(t["limits"]) - LIMIT_KEYS - limits]
    frames = {f for seq in t["playback"].values() for f in seq}
    for i, r in enumerate(t["rules"]):
        bad += [f"rule {i}: unknown key {k}" for k in set(r) - RULE_KEYS]
        bad += [f"rule {i}: unknown frame {f}" for f in r["frames"] + _refs_of(r) if f not in frames]
        if r.get("prefer") in ("keep", "fists") and "else" not in r:
            bad.append(f"rule {i}: `prefer: {r['prefer']}` needs an `else`")
        if not _refs_of(r) and "window" not in r:
            bad.append(f"rule {i}: no window")
        for f in r["frames"]:                      # a relative rule's frames are solved with the frames it reads
            bad += [f"rule {i}: {f} never plays with {x}" for x in _refs_of(r)
                    if not any(f in seq and x in seq for seq in t["playback"].values())]
    bad += [f"rule {i}: unknown `when.fist` {r['when']['fist']}" for i, r in enumerate(t["rules"])
            if (r.get("when") or {}).get("fist", FISTS[0]) not in FISTS]
    for f in sorted(frames):                           # every case of every frame, for a class no rule names
        for same in (True, False):
            for fist in FISTS:
                try:
                    rule_for(t, "", f, same, fist == "raised", fist == "planted")
                except ValueError:
                    bad.append(f"no rule covers {f} (hand {'ready' if same else 'resting'}, fist {fist})")
    bad += [f"alias {a}: unknown source {s}" for a, s in t["aliases"].items() if s not in frames]
    if bad:
        raise ValueError(f"{name}: " + "; ".join(bad))
    return t


def rule_for(intent: dict, cls: str, frame: str, same_hand: bool, raised: bool, planted: bool = False) -> dict:
    """The frame's rule: the first whose `frames`, `classes` and `when` all hold. `same_hand`: the frame's weapon
    hand is idle's (ready's); `raised`: its fist is above the limits.raised row; `planted` (ruling R13): its fist
    rests on the ground (limits.planted; hero_hw_solve_inputs reads it off the record's box)."""
    fist = "planted" if planted else "raised" if raised else "low"
    for r in intent["rules"]:
        w = r.get("when") or {}
        if (frame in r["frames"] and cls in r.get("classes", [cls])
                and w.get("hand", "ready" if same_hand else "resting") == ("ready" if same_hand else "resting")
                and w.get("fist", fist) == fist):
            return r
    raise ValueError(f"no intent rule for {cls} {frame}")


def static_ok(rule: dict, angle: float) -> bool:
    """H3, the absolute part: the angle is inside the rule's `window` (a rule without one allows every angle here)."""
    return "window" not in rule or SV.inside(angle, *rule["window"])


def prefer_of(rule: dict, today: float | None, tip: float | None, angles: dict[str, float],
              line: float | None = None) -> float | None:
    """The preferred angle. `today`: today's angle; `tip`: the tip-on-the-ground angle; `angles`: the angles of the
    frames the rule reads. None when one of those is missing. HW-F: `line`: the direction from the weapon fist to
    the second fist of a two-fist frame (`prefer: fists`: a haft runs through both; None: the rule's `else`)."""
    p = rule["prefer"]
    if p == "keep":             # today's angle is the intent while it is inside the window, else the stated angle
        return today if today is not None and static_ok(rule, today) else float(rule["else"])
    if p == "fists":            # the two fists' line while it is inside the window, else the stated angle
        # (F3: `line` is hero_hw_solve_today.fists_axis's: the caller already took the direction the window allows)
        return line if line is not None and static_ok(rule, line) else float(rule["else"])
    if p == "tip":
        return tip
    if not isinstance(p, dict):
        return float(p)
    if any(f not in angles for f in _refs_of({"prefer": p})):
        return None
    if "mid" in p:
        return SV.turn(angles[p["mid"][0]], angles[p["mid"][1]], 0.5)
    return SV.turn(angles[p["of"]], angles[p["toward"]], p["u"]) if "toward" in p else angles[p["of"]]


def relative_ok(rule: dict, angle: float, angles: dict[str, float]) -> bool:
    """H3, the relative part: `near` and `arc` against the angles of the frames they name."""
    if any(SV.dist(angle, angles[n["of"]]) > n["within"] + SV.EPS for n in nears(rule)):
        return False
    if "arc" in rule:
        w = SV.arc(angles[rule["arc"]["from"]], angles[rule["arc"]["to"]], rule["arc"].get("widen", 0.0))
        return w is None or SV.inside(angle, *w)
    return True


def rule_term(intent: dict, frame: str, rule: dict) -> SV.Term | None:
    """The term of a rule that reads other frames: forbidden outside `near` / `arc`, else the distance to a relative
    preferred angle (an absolute preferred angle is in the candidate's own cost). None for an absolute rule."""
    refs = _refs_of(rule)
    if not refs:
        return None
    k = intent["cost"]["prefer"]
    rel_pref = isinstance(rule["prefer"], dict)

    def cost(c: dict, *others: dict) -> float | None:
        angles = {f: o["a"] * SV.STEP for f, o in zip(refs, others)}
        a = c["a"] * SV.STEP
        if not relative_ok(rule, a, angles):
            return None
        # a kept placement (`kept`: the keep rule's pin) follows its neighbours' window but does not pull them:
        # a kept bridge's "midway" would otherwise drag a re-solved key off its own preferred angle
        return k * SV.dist(a, prefer_of(rule, None, None, angles)) if rel_pref and not c.get("kept") else 0.0
    return (frame, *refs), cost, f"window of {frame} ({rule['intent']})"


def step_fault(intent: dict, u: str, v: str, fu: dict, fv: dict, opening: bool, cu: dict, cv: dict) -> dict | None:
    """G5 for neighbours u -> v in playback holding the weapon in the same hand: None, or the fault
    {clause, value, limit, why}. `fu`, `fv`: the frames' facts; `cu`, `cv`: their placements {x, y, a};
    `opening`: u is the `ready` that opens v's animation (the 45-degree step)."""
    lim = intent["limits"]["continuity"]
    both = not (fu.get("hidden") or fv.get("hidden")) and fu.get("fist") and fv.get("fist")
    # the hand itself turns: the fist travels (a swing) or the forearm turns with the blade
    swing = bool(both) and math.dist(fu["fist"], fv["fist"]) >= lim["travel"] - SV.EPS
    fore = SV.dist(fu["fore"], fv["fore"]) if fu.get("fore") is not None and fv.get("fore") is not None else None
    same = any(u in g and v in g for g in intent["limits"].get("equal", []))
    step = SV.dist(cu["a"] * SV.STEP, cv["a"] * SV.STEP)
    # HW-F: between a planted and a carried placement the weapon is set down or lifted (D-HW40's accepted change):
    # the clauses the group's `plantFree` names are not judged on that pair. No group, no `plant`: nothing is free
    free = lim.get("plantFree", []) if bool(cu.get("plant")) != bool(cv.get("plant")) else []
    opening, both = opening and "open" not in free, both and "offset" not in free
    if same and step > SV.EPS:
        return {"clause": "equal", "value": step, "limit": 0.0, "why": f"{u} and {v} must share one angle (a step of {step:g})"}
    if opening and step > lim["open"] + SV.EPS:
        return {"clause": "open", "value": step, "limit": lim["open"],
                "why": f"the step from the opening {u} to {v} is {step:g} degrees (at most {lim['open']:g})"}
    if step > lim["step"] + SV.EPS and not swing and (fore is None or fore < step - lim["foreSlack"] - SV.EPS):
        return {"clause": "step", "value": step, "limit": lim["step"],
                "why": f"the step {u} -> {v} is {step:g} degrees with a still hand (at most {lim['step']:g})"}
    if both:        # the hilt does not slide in the hand: the grip point's offset from the fist centre holds
        du = (cu["x"] - fu["fist"][0], cu["y"] - fu["fist"][1])
        dv = (cv["x"] - fv["fist"][0], cv["y"] - fv["fist"][1])
        if math.dist(du, dv) > lim["offset"] + SV.EPS:
            return {"clause": "offset", "value": round(math.dist(du, dv), 2), "limit": lim["offset"],
                    "why": f"the grip point's offset from the fist changes by {math.dist(du, dv):.1f} px {u} -> {v}"}
    return None


def pair_term(intent: dict, u: str, v: str, fu: dict, fv: dict, opening: bool) -> SV.Term | None:
    """G5 for neighbours u -> v in playback. None when the weapon changes hands between them (D-HW40: "the hand may
    change"; nothing to keep continuous). `opening`: u is the `ready` that opens v's animation (the 45-degree step)."""
    if fu["hand"] != fv["hand"]:
        return None
    lim, k = intent["limits"]["continuity"], intent["cost"]
    both = not (fu.get("hidden") or fv.get("hidden")) and fu.get("fist") and fv.get("fist")
    # the hand itself turns: the fist travels (a swing) or the forearm turns with the blade
    swing = bool(both) and math.dist(fu["fist"], fv["fist"]) >= lim["travel"] - SV.EPS

    def cost(cu: dict, cv: dict) -> float | None:
        if step_fault(intent, u, v, fu, fv, opening, cu, cv):
            return None
        step = SV.dist(cu["a"] * SV.STEP, cv["a"] * SV.STEP)
        return 0.0 if swing else k["step"] * max(0.0, step - k["stepFree"])
    return (u, v), cost, f"continuity {u} -> {v}"


def pairs(intent: dict, anim: str) -> list[tuple[str, str, bool]]:
    """(u, v, opening) of every pair of neighbours of `anim` in playback order, loops closed, each pair once."""
    seq = intent["playback"][anim]
    out, seen = [], set()
    for i, u in enumerate(seq):
        v = seq[(i + 1) % len(seq)]                              # loops closed
        if u == v or frozenset((u, v)) in seen:
            continue
        seen.add(frozenset((u, v)))
        out.append((u, v, anim in intent["limits"]["openers"] and i == 0 and u == "ready"))
    return out


def sequence_terms(intent: dict, anim: str, facts: dict[str, dict], rules: dict[str, dict],
                   exempt: set[str] = frozenset()) -> tuple[list[str], list[SV.Term]]:
    """(the animation's distinct frames in playback order, its terms). `exempt`: frames whose own window is not
    enforced (a lock row, a frame left as today's for want of a candidate); their neighbours' limits still read them."""
    seq = intent["playback"][anim]
    order = list(dict.fromkeys(seq))
    terms: list[SV.Term] = []
    for f in order:
        t = None if f in exempt or (f == "ready" and anim != "idle") else rule_term(intent, f, rules[f])
        if t:
            terms.append(t)
    for u, v, opening in pairs(intent, anim):
        t = pair_term(intent, u, v, facts[u], facts[v], opening)
        if t:
            terms.append(t)
    return order, terms
