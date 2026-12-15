"""Pass HW-S (sword hold, WP3; design 2026-12-13 section 2): the grip record as the hold solver reads it.

Split from hero_hw_solve_inputs.py (pass HW-F, for its size); that module re-exports every name here, so
`hero_hw_solve_inputs.load_records` and the rest read as before. `load_records` and `hand_record` are the ONE place
that knows the record's shape (assets-src/gen/hero_hw_grip/<cls>.json); provisional (mechanical) records and the
labelled ones are read the same way. `other_hand` is WP5's test for a frame drawn today in the fist the record gives
the other hand (hero_hw_solve_inputs' docstring).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

HANDS = ("lead", "rear")


def body_digest(cell: np.ndarray) -> str:
    """The frame manifest's 8-hex digest of a body cell (hero_hw_frames._cell: sha1 of the shape and the bytes)."""
    return hashlib.sha1(repr(cell.shape).encode() + cell.tobytes()).hexdigest()[:8]


def load_records(directory: Path, cls: str) -> dict | None:
    """The class's grip record file ({class, version, frames}), or None when there is none."""
    p = directory / f"{cls}.json"
    if not p.exists():
        return None
    rec = json.loads(p.read_text())
    if rec.get("class") != cls or not isinstance(rec.get("frames"), dict):
        raise ValueError(f"{p}: not a grip record of {cls}")
    return rec


def hand_record(records: dict, frame: str) -> dict | None:
    """What the solver reads of a frame's record: {body, source, hand, rec (the weapon hand's entry), other (the
    other hand's entry), hidden, can_hold, side, extra}; an alias entry is followed to its source. None when the
    frame has no record."""
    fr = records["frames"].get(frame)
    seen = set()
    while fr is not None and fr.get("source") == "alias" and fr.get("of") not in seen:
        seen.add(fr["of"])
        fr = records["frames"].get(fr["of"])
    if fr is None or "weapon" not in fr:
        return None
    hand = fr["weapon"]["hand"]
    rec = (fr.get("hands") or {}).get(hand) or {}
    return {"body": fr.get("body"), "source": fr.get("source"), "hand": hand, "rec": rec,
            "other": (fr.get("hands") or {}).get(HANDS[1 - HANDS.index(hand)]) or {},
            "hidden": rec.get("vis") == "hidden", "can_hold": fr["weapon"].get("can_hold"), "side": rec.get("side"),
            "extra": fr.get("over_extra") or []}


def _in_box(box: list | None, x: float, y: float) -> bool:
    """Is the point inside the inclusive px box (hero_hw_gates_rules.in_fist's test)?"""
    return box is not None and box[0] <= x <= box[2] + 1 and box[1] <= y <= box[3] + 1


def other_hand(hr: dict, todays: list[dict]) -> str | None:
    """Why the frame is skipped as held in the other hand today (the module docstring), or None. Read on the
    reference shape's placement; a hidden weapon hand has no box to be outside of."""
    t = todays[0] if todays else None
    if t is None or hr["hidden"] or not _in_box(hr["other"].get("box"), t["x"], t["y"]) \
            or _in_box(hr["rec"].get("box"), t["x"], t["y"]):
        return None
    name = HANDS[1 - HANDS.index(hr["hand"])]
    return (f"other hand: today's grip {t['x']:g},{t['y']:g} is in the fist box the record gives the {name} hand "
            f"({hr['other']['box']}), not in the {hr['hand']} hand's ({hr['rec'].get('box')}), the weaponHands hand")
