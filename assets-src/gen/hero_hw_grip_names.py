"""Pass HW-S (sword hold, WP5b): the orchestrator's rulings R9 and R10 on the hands of a grip record. A library of
hero_hw_grip_apply.py; no pixel work, no file.

R9, hand names. The labellers named the fists by their place in the image (`lead` = the left-most fist);
weapon-motion.yaml `weaponHands` names the arms. On some frames the two disagree: a hero drawn facing right (the run
frames), the sword arm cocked back across the body (a wind-up), the rear arm swung across to the front (the thief's
strike), the knight's `run_a`. There today's sword grip sits in the labelled fist box the answers call the OTHER
hand. The weapon fist is the labelled fist that holds today's grip, so the record exchanges the two hands' entries,
sets `crossed: true` (lead is then not the left-most fist) and says so in `note`. The answer files are not edited.
  held_by_other(f, hands)   why the frame's hands are exchanged, or None. Today's grip is the proposal's `placement`
                            (the class's sword as the game placed it before any blade hold); the test is the hold
                            solver's own (hero_hw_solve_inputs.other_hand): inside the other hand's box and outside
                            the weapon hand's. A hidden weapon hand has no box to be outside of (its point is
                            inferred, design H7): never exchanged. A weapon hand that is drawn but has no box (the
                            knight's `run_a`: no candidate was on the hand the answers call `rear`) is exchanged like
                            any other, which is what gives it a box.
  exchange(d)               {lead: d.rear, rear: d.lead}

R10, the two-hand grip. When the answers put both hands on one box (the master's `slash_wind`, `slash_follow` and
its bridge `slash_b3`: two fists side by side on one hilt), that box is the weapon fist: the record gives both
hands the same fist, box and px (their `vis`, `closed`, `side` and `fore` stay each hand's own answers) and says so in
`note`. The "lead left of rear" rule has nothing to order there.
  shared(pick)              both hands took the same candidate box
"""
from __future__ import annotations

HANDS = ("lead", "rear")
R9 = ("R9: today's grip {x:g},{y:g} sits in the fist the answers call `{other}` (box {box}); weaponHands' `{hand}` "
      "arm holds it there, so the two hands' entries are exchanged")
R10 = "R10: a two-hand grip, both hands on box {n}: that box is the weapon fist"


def in_box(box: list | None, x: float, y: float) -> bool:
    """Is the point inside the inclusive px box (hero_hw_gates_rules.in_fist's test)?"""
    return box is not None and box[0] <= x <= box[2] + 1 and box[1] <= y <= box[3] + 1


def held_by_other(f: dict, hands: dict) -> str | None:
    """R9: the note of the exchange when the proposal frame `f`'s placement lies in the other hand's box and not in
    the weapon hand's, else None."""
    at = f.get("placement")
    if not at or len(f.get("weapon_hand") or []) != 1:
        return None
    hand = f["weapon_hand"][0]
    other = HANDS[1 - HANDS.index(hand)]
    w, o = hands[hand], hands[other]
    if w.get("vis") == "hidden" or not in_box(o.get("box"), *at) or in_box(w.get("box"), *at):
        return None
    return R9.format(x=at[0], y=at[1], other=other, box=o["box"], hand=hand)


def exchange(d: dict) -> dict:
    return {"lead": d["rear"], "rear": d["lead"]}


def shared(pick: dict) -> bool:
    """R10: both hands on one candidate box."""
    return pick["lead"] is not None and pick["lead"] == pick["rear"]


def join(*notes: str | None) -> str | None:
    """The frame's `note`: the notes that apply, in order; None when there is none."""
    return "; ".join(n for n in notes if n) or None
