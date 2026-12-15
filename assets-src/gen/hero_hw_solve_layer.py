"""Pass HW-F, package F4 (the staff; ruling R24): the one case in which the hold solver leaves a hand's layer.

D-HW40 draws a weapon on the layer of the hand that holds it, and the solver never changes that. A pole breaks it
where the hand is the left-most (`back`) one: the body then hides the half of the pole under the fist and a staff
"must show on both sides of the fist and read as held" (R24; the user: "never hidden"). R24's order of choices a
frame: the hold on the hand's own layer if it passes; else a `front` hold with the fist mask, where the weapon fist
is drawn free of the torso or in front of it (the record's `side`); never from a fist drawn behind the body.

A hold group opts in with `frontHold` in its intent table (hero_hw_solve_groups.py; the sword table has none, so
`apply` does nothing for it):

  frontHold:
    sides: [free, front]        the record `side` values of a weapon fist that may be held in front
    together: [[frame, ...]]    frames that go in front together: when one of a set does, every other frame of the
                                set that may (its side, a candidate in front) follows, so the pole does not flicker
                                between in front of the body and behind it inside the set (the idle and the kneel's
                                planted pole; the walk; the run)

`hero_hw_gates_rules.front_hold` is the one definition of "may be held in front" (gate G9 reads it too).
`apply(intent, st, own)` works on hero_hw_solve_class._prepare's frame states: a frame left without a candidate on
its hand's layer (`infeasible`, no `front` exception pending for the user) is asked again as the same frame on
`front` (`own(s, fr)` -> its pins and free candidates there); with a candidate it is solved in front: its state's
`fr.z` is `front`, so its row says `z: front` and `over`, and is never `keep` (today's placement is on `back`).
A hand-set lock row and a skipped frame are left alone.
"""
from __future__ import annotations

from typing import Callable

from gen import hero_hw_gates_rules as GR


def turn(intent: dict, s: dict, own: Callable) -> bool:
    """Solve frame state `s` in front if it may be and has a candidate there; True when it was turned."""
    fr = s["fr"]
    if s["status"] == "locked" or fr["z"] == "front" or GR.front_hold(intent, fr) is None:
        return False
    front = {**fr, "z": "front"}
    pins, free = own(s, front)
    if not pins and not free:
        return False
    s.update(fr=front, pins=pins, free=free, fixed=False, status="solved", why=None, propose=False)
    return True


def apply(intent: dict, st: dict[str, dict], own: Callable) -> list[str]:
    """Ruling R24 on every frame state of a class (the module docstring); the frames turned to `front`."""
    spec = intent.get("frontHold")
    if not spec:
        return []
    out = [n for n, s in st.items() if s["status"] == "infeasible" and turn(intent, s, own)]
    for group in spec.get("together", []):
        if any(n in out for n in group):                # one of the set is in front: the others follow where they may
            out += [n for n in group if n in st and n not in out and turn(intent, st[n], own)]
    return out
