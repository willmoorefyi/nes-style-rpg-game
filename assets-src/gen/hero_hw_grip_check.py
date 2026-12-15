"""Pass HW-S (sword hold, WP1): gate G1 of the oracle design's section 6, on the committed grip records. A library of
hero_hw_grip.py (`check`); the rules are listed in that file's docstring.

check_class(rec, bodies, hands, want) is pure: a record, the atlas digest of every frame, the weaponHands hand(s) of
every frame and the in-scope frame names give the failure lines. check(root, records) reads them from a checkout; with
no record file it reads nothing else and passes with "0 records".
"""
from __future__ import annotations

import json
from pathlib import Path

from gen import hero_hand as HH
from gen import hero_hw_grip_merge as GM
from gen import hero_hw_grip_snap as GS


def _hand(h: dict, weapon: bool) -> str | None:
    """Why a record's hand entry is malformed, or None."""
    if h.get("vis") not in GM.VIS:
        return f"vis {h.get('vis')!r}"
    fist, box = h.get("fist"), h.get("box")
    if fist is not None and any(v * 2 != int(v * 2) for v in fist):
        return f"fist {fist} is off the 0.5 px grid"
    if box is None:
        # no box: a hidden hand (H7; the weapon hand's point is inferred), or the other hand drawn where no box was
        if h["vis"] != "hidden" and weapon:
            return "the weapon hand is drawn but has no box"
        return None
    if h["vis"] == "hidden":
        return "a hidden hand with a box"
    w, hh = box[2] - box[0] + 1, box[3] - box[1] + 1
    if not (GS.SIDE[0] <= w <= GS.SIDE[1] and GS.SIDE[0] <= hh <= GS.SIDE[1]):
        return f"box {box} is {w} x {hh} px (each side {GS.SIDE[0]} to {GS.SIDE[1]})"
    if fist is None or not isinstance(h.get("closed"), bool) or h.get("side") not in GM.SIDES:
        return "a boxed hand needs fist, closed and side"
    if h.get("fore") is not None and h["fore"] % GS.STEP:
        return f"fore {h['fore']} is off the {GS.STEP} grid"
    if not isinstance(h.get("px"), int) or h["px"] < 0:
        return f"px {h.get('px')!r}"
    return None


def check_class(rec: dict, bodies: dict[str, str], hands: dict[str, list[str]], want: list[str]) -> list[str]:
    cls, frames = rec.get("class", "?"), rec.get("frames") or {}
    fails = [f"{cls} {n}: in scope but not in the record" for n in want if n not in frames]
    for name, f in frames.items():
        def fail(msg: str) -> None:
            fails.append(f"{cls} {name}: {msg}")

        if name not in bodies:
            fail("not a frame of the atlas")
            continue
        if f.get("body") != bodies[name]:
            fail(f"stale: body {f.get('body')} but the atlas frame is {bodies[name]} (re-measure)")
        if f.get("source") == "alias":
            if f.get("of") not in frames:
                fail(f"an alias of {f.get('of')!r}, which has no record")
            elif bodies.get(f["of"]) != bodies[name]:
                fail(f"an alias of {f['of']}, but the atlas frames differ")
            continue
        hs = f.get("hands") or {}
        w = f.get("weapon") or {}
        if sorted(hs) != sorted(GM.HANDS) or w.get("hand") not in GM.HANDS:
            fail("needs hands.lead, hands.rear and weapon.hand")
            continue
        for k in GM.HANDS:
            bad = _hand(hs[k], k == w["hand"])
            if bad:
                fail(f"{k}: {bad}")
        lead, rear = hs["lead"].get("fist"), hs["rear"].get("fist")
        # R10 (WP5b): a two-hand grip gives both hands one box; there is no left and right fist to order
        two = hs["lead"].get("box") is not None and hs["lead"].get("box") == hs["rear"].get("box")
        if lead and rear and lead[0] >= rear[0] and not f.get("crossed") and not two:
            fail(f"lead fist {lead} is not left of rear fist {rear} and the frame is not `crossed`")
        if hands.get(name) != [w["hand"]]:
            fail(f"weapon.hand {w['hand']} but weaponHands gives {hands.get(name)} for the animations showing it")
        h = hs[w["hand"]]
        hold = "inferred" if h.get("vis") == "hidden" else bool(h.get("closed") and (h.get("px") or 0) >= HH.MIN_PX)
        if w.get("can_hold") != hold:
            fail(f"weapon.can_hold {w.get('can_hold')!r} but the hand derives {hold!r}")
    return fails


def check(root: Path, records: Path) -> tuple[list[str], int, int]:
    """(failure lines, record files, frames checked) of every `<cls>.json` under `records`."""
    files = sorted(records.glob("*.json")) if records.is_dir() else []
    if not files:
        return [], 0, 0
    from gen import hero_hw_frames as HF
    from gen import hero_hw_grip_propose as GP
    from gen import hero_hw_hands as HN
    cells, _atlas = HF.cells(root)
    wh = HN.load()
    fails, n = [], 0
    for p in files:
        rec = json.loads(p.read_text())
        cls = rec.get("class")
        if cls != p.stem or cls not in cells:
            fails.append(f"{p.name}: class {cls!r} (the file name is the class; it needs an @hw sheet)")
            continue
        keys = json.loads((root / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["poses"]
        bodies = {name: HF._cell(c[0]) for name, c in cells[cls].items()}
        spec = wh["classes"].get(cls) or {}
        hands = {name: sorted({spec[a]["weaponHand"] for a, fr in wh["animations"].items() if name in fr and a in spec})
                 for name in bodies}
        fails += check_class(rec, bodies, hands, list(GP.scope(keys)))
        n += len(rec.get("frames") or {})
    return fails, len(files), n
