"""Pass HW (docs/HERO_WEAPON_PLAN.md D-HW35): a weapon shape lengthened to another shape's length.

The user's ruling (2026-12-12): the original's heal, mage and wizard staves are full-length staffs. A `gen/weapons.yaml` row with
`length: <shape>` (the three implement-topped staves: `length: staff`) has its shape's plain shaft lengthened, before the recolour and the 32 turns, until
the shape is as long as <shape>, so every frame of the weapon (idle, kneel and attack alike) has that length.

The shape is drawn horizontal, head left, grip right. Its plain shaft is the longest run of identical columns left
of the grip (the short staves' `rod` art shape: its metal shaft between the head's collar and the grip binding); that column is repeated after
the run. The grip binding, the grip point and the foot cap keep their distance from the foot end, so the hand sits
as far up the shaft as on the plain staff (the `rod` shape: 7.06 px from the foot, the staff: 7.06) and the head moves away
from the hand. Pure numpy, no hash order: deterministic.
"""
from __future__ import annotations

import numpy as np


def span(a: np.ndarray) -> int:
    """The opaque length (columns, head to foot) of horizontal shape `a`."""
    xs = np.nonzero((a[..., 3] > 0).any(0))[0]
    return int(xs.max() - xs.min() + 1) if xs.size else 0


def plain_run(a: np.ndarray, grip_x: float) -> tuple[int, int]:
    """(first, last) column of the longest run of identical columns left of the grip (the first such run on a tie).
    Fully transparent columns (a gap, the margin before the head) are never a shaft: they end a run and start none."""
    end = min(a.shape[1], int(grip_x))
    solid = (a[..., 3] > 0).any(0)
    best, s = (0, 0, 0), 0
    for x in range(1, end + 1):
        if x == end or not np.array_equal(a[:, x], a[:, s]):
            if solid[s] and x - s > best[0]:     # a run of transparent columns is skipped, however long
                best = (x - s, s, x - 1)
            s = x
    if best[0] < 2:
        raise SystemExit("weapon_lengthen: no plain shaft (two identical columns) left of the grip")
    return best[1], best[2]


def lengthen(a: np.ndarray, grip: tuple[float, float], target: int) -> tuple[np.ndarray, tuple[float, float]]:
    """`a` with its plain shaft column repeated until its opaque length is `target` (never shortened): (RGBA, grip)."""
    n = target - span(a)
    if n <= 0:
        return a, grip
    _first, last = plain_run(a, grip[0])
    col = a[:, last:last + 1]
    out = np.concatenate([a[:, :last + 1], np.repeat(col, n, axis=1), a[:, last + 1:]], axis=1)
    return out, (grip[0] + n, grip[1])        # the grip is right of the inserted shaft: it moves n px with the foot


def selftest() -> list[str]:
    fails = []
    a = np.zeros((3, 12, 4), np.uint8)
    a[1, 0:3] = (200, 0, 0, 255)                # the head
    a[1, 3:7] = (90, 90, 90, 255)               # the plain shaft
    a[1, 7] = (10, 10, 10, 255)                 # the binding
    a[1, 8:11] = (90, 60, 30, 255)              # the foot
    out, g = lengthen(a, (8.0, 1.0), 20)
    if span(out) != 20 or g != (17.0, 1.0):
        fails.append(f"lengthen: span {span(out)}, grip {g} (want 20, (17.0, 1.0))")
    if not np.array_equal(out[:, 16:], a[:, 7:]) or not np.array_equal(out[:, :7], a[:, :7]):
        fails.append("lengthen: the head, binding and foot must be kept")
    if lengthen(a, (8.0, 1.0), 5)[0] is not a:
        fails.append("lengthen: a longer shape is left as it is")
    b = np.zeros((3, 16, 4), np.uint8)          # five transparent columns before the head: longer than the shaft
    b[1, 5:7] = (200, 0, 0, 255)
    b[1, 7:10] = (90, 90, 90, 255)
    b[1, 10] = (10, 10, 10, 255)
    if plain_run(b, 11.0) != (7, 9):
        fails.append(f"plain_run: {plain_run(b, 11.0)} (want the shaft (7, 9), not the transparent margin)")
    return fails
