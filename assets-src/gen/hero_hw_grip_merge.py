"""Pass HW-S (sword hold, WP1): the labellers' answers for one hand, merged (oracle design section 2, step 4). A
library of hero_hw_grip_apply.py; no pixel work.

The answer file's schema is in hero_hw_grip.py's docstring and in LABELLING.md. Rules:
  - two labellers differ on a hand when their `box`, `closed` or `side` differ, or their `fore` (arrow + 180) differs by
    over 22.5 degrees (one arrow apart still agrees; an "unreadable" against a number differs);
  - an adjudicator's answer for a hand is taken whole and wins over both labellers in every field it gives (box,
    closed, vis, side, arrow), whether the labellers differ or agree (HW-S WP5: the adjudicator also settles flagged
    hands, where the labellers agree); a hand without a box (`box: "none"`) needs only `vis`;
  - without an adjudicator, a difference in `fore` alone leaves `fore` null (the design's default, risk 10) and any
    other difference is unresolved;
  - where they agree: arrows one step apart take the one nearer the hand's measured forearm line (the importer's, else
    hero_hand.settle's; else the first labeller's), and `vis` takes the least visible answer.
"""
from __future__ import annotations

import json
from pathlib import Path

from gen import hero_hw_grip_snap as GS

HANDS = ("lead", "rear")
VIS = ("hidden", "partial", "full")         # least visible first
SIDES = ("free", "front", "behind")
ROLES = ("labeller", "adjudicator")
FORE_TOL = 22.5


def bad_hand(a, n_cands: int) -> str | None:
    """Why hand answer `a` is not usable, or None."""
    if not isinstance(a, dict):
        return "not a mapping"
    if a.get("vis") not in VIS:
        return f"vis {a.get('vis')!r}"
    box = a.get("box")
    if box == "none":
        return None
    if isinstance(box, bool) or not isinstance(box, int) or not 1 <= box <= n_cands:
        return f"box {box!r} (the frame has boxes 1..{n_cands})"
    if a["vis"] == "hidden":
        return "a hidden hand with a box"
    if not isinstance(a.get("closed"), bool):
        return f"closed {a.get('closed')!r}"
    if a.get("side") not in SIDES:
        return f"side {a.get('side')!r}"
    arrow = a.get("arrow")
    if arrow != "unreadable" and (isinstance(arrow, bool) or not isinstance(arrow, int) or not 1 <= arrow <= GS.ARROWS):
        return f"arrow {arrow!r}"
    return None


def read(files: list[Path]) -> dict[str, dict[str, dict]]:
    """{class: {"labeller": {id: frames}, "adjudicator": {id: frames}}} from the answer files."""
    out: dict[str, dict[str, dict]] = {}
    for f in files:
        d = json.loads(Path(f).read_text())
        role = d.get("role", "labeller")
        if role not in ROLES or not d.get("labeller") or not d.get("class") or not isinstance(d.get("frames"), dict):
            raise SystemExit(f"hero_hw_grip apply: {f}: needs labeller, class, frames and a role of {ROLES}")
        who = out.setdefault(d["class"], {r: {} for r in ROLES})[role]
        if d["labeller"] in who:
            raise SystemExit(f"hero_hw_grip apply: {f}: a second {role} file by {d['labeller']} for {d['class']}")
        who[d["labeller"]] = d["frames"]
    return out


def fore(a: dict) -> float | None:
    return GS.fore_of(a["arrow"]) if isinstance(a.get("arrow"), int) else None


def _gap(a: float, b: float, mod: float = 360.0) -> float:
    d = abs(a - b) % mod
    return min(d, mod - d)


def differ(a: dict, b: dict) -> list[str]:
    """The fields two answers for one hand differ in (box, closed, side, fore)."""
    if a["box"] != b["box"]:
        return ["box"]
    if a["box"] == "none":
        return []
    out = [k for k in ("closed", "side") if a[k] != b[k]]
    fa, fb = fore(a), fore(b)
    if (fa is None) != (fb is None) or (fa is not None and _gap(fa, fb) > FORE_TOL):
        out.append("fore")
    return out


def merge(answers: list[tuple[str, dict]], adj: tuple[str, dict] | None, line_of) -> dict:
    """One hand's merged answer: {ans: {box, closed, vis, side, fore} | None, by, agree, diff, notes}. `ans` None is
    unresolved. `line_of(box)`: the measured forearm line (mod 180) of that box's hand, or None."""
    by = [w for w, _a in answers]
    diff = sorted({k for i, (_w, a) in enumerate(answers) for _v, b in answers[i + 1:] for k in differ(a, b)})
    res = {"by": by, "agree": not diff, "diff": diff, "notes": []}
    if adj:
        # the adjudicator's answer is whole (bad_hand) and wins every field, also where the labellers agree: it was
        # asked about flagged hands too (vis, fore against the importer, an "open?" box)
        a = adj[1]
        ans = {**a, "fore": fore(a)}
        res["by"] = by + [adj[0]]
    elif [k for k in diff if k != "fore"]:
        return {**res, "ans": None}
    else:
        a = answers[0][1]
        ans = {**a, "fore": fore(a), "vis": min((x["vis"] for _w, x in answers), key=VIS.index)}
        if len({x["vis"] for _w, x in answers}) > 1:
            res["notes"].append(f"vis differs ({', '.join(x['vis'] for _w, x in answers)}): {ans['vis']} taken")
        if "fore" in diff:
            ans["fore"] = None
            res["notes"].append("fore differs by over 22.5 and no adjudicator answered: fore left null")
        elif a["box"] != "none":
            fores = [f for f in (fore(x) for _w, x in answers) if f is not None]
            line = line_of(a["box"])
            if len(set(fores)) > 1 and line is not None:    # one arrow apart: the one nearer the measured forearm
                ans["fore"] = min(fores, key=lambda f: _gap(f, line, 180.0))
    ans.pop("arrow", None)
    return {**res, "ans": ans}
