"""Pass HW P2, repair batch D hardening (docs/HERO_WEAPON_PLAN.md D-HW33): every pixel op of a hand-redrawn key must
stay inside the guide slot the key is drawn into (hero_hw_redraw.build), so an op can never paint, erase or copy px of
a neighbouring key's slot. A footprint px outside the slot is an error (never clipped), named by class / job / key /
op index and kind. Run through `python3 -I assets-src/gen/hero_hw_redraw.py` (the selftest runs here too).

Footprint of each op, in the canvas px of the redraw (the source's render px shifted by the key's dx, dy):
  erase / paint            the polygon's rasterised px (hero_hw_redraw._poly_mask, the px the op writes)
  erase_rect / paint_rect  the rect; recolor its rect (every px it may write)
  copy                     the source rect and the destination rect (the same size, at `to`)
  marker_src               the rect (shifted with the key)
  marker                   every px of the rod (hero_hw_redraw._rod), drawn or not
A rect must also be well formed (x0 < x1, y0 < y1) and on the canvas, a polygon vertex or rod corner on the canvas
(the footprint is measured there, so nothing is clipped out of sight), and a footprint with no px at all is an error
too (an op that can never write is a typo).
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np


class RedrawError(ValueError):
    """A recipe that cannot be built as written: the message names class, job, key and field."""


def _rect(shape, r, where: str) -> np.ndarray:
    if not (isinstance(r, (list, tuple)) and len(r) == 4 and r[0] < r[2] and r[1] < r[3]):
        raise RedrawError(f"{where}: rect {r} is not [x0, y0, x1, y1] with x0 < x1 and y0 < y1")
    h, w = shape[:2]
    if r[0] < 0 or r[1] < 0 or r[2] > w or r[3] > h:
        raise RedrawError(f"{where}: rect {r} leaves the {w} x {h} canvas")
    m = np.zeros(shape[:2], bool)
    m[r[1]:r[3], r[0]:r[2]] = True
    return m


def _points_on_canvas(shape, pts, where: str) -> None:
    # a footprint is measured on the canvas, so a vertex (or rod corner) off it would hide clipped px: refused
    h, w = shape[:2]
    for x, y in pts:
        if not (0 <= x <= w and 0 <= y <= h):
            raise RedrawError(f"{where}: point {[round(float(x), 2), round(float(y), 2)]} leaves the {w} x {h} canvas")


def _poly(shape, pts, where: str) -> np.ndarray:
    from gen import hero_hw_redraw as RD
    if not (isinstance(pts, list) and len(pts) >= 3 and all(len(p) == 2 for p in pts)):
        raise RedrawError(f"{where}: polygon {pts} needs 3 or more [x, y] points")
    _points_on_canvas(shape, pts, where)
    return RD._poly_mask(shape, pts)


def footprints(shape, op: dict, dx: int, dy: int, where: str) -> list[tuple[str, np.ndarray]]:
    """(part, mask) of every canvas px the op may read from or write to."""
    from gen import hero_hw_redraw as RD
    mv = lambda pts: [[p[0] + dx, p[1] + dy] for p in pts]   # noqa: E731
    mr = lambda r: [r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy]   # noqa: E731
    try:
        if "erase" in op:
            return [("erase", _poly(shape, mv(op["erase"]), f"{where} erase"))]
        if "paint" in op:
            return [("paint", _poly(shape, mv(op["paint"]), f"{where} paint"))]
        for k in ("erase_rect", "paint_rect", "recolor", "marker_src"):
            if k in op:
                return [(k, _rect(shape, mr(op[k]), f"{where} {k}"))]
        if "copy" in op:
            x0, y0, x1, y1 = mr(op["copy"])
            tx, ty = op["to"][0] + dx, op["to"][1] + dy
            return [("copy source", _rect(shape, [x0, y0, x1, y1], f"{where} copy")),
                    ("copy to", _rect(shape, [tx, ty, tx + x1 - x0, ty + y1 - y0], f"{where} copy to"))]
        if "marker" in op:
            on, corners = RD._rod(shape, op["marker"], dx, dy)
            _points_on_canvas(shape, corners, f"{where} marker")
            return [("marker rod", on)]
    except (KeyError, IndexError, TypeError) as e:
        raise RedrawError(f"{where}: malformed op {op!r} ({type(e).__name__}: {e})") from e
    raise RedrawError(f"{where}: unknown op {sorted(op)}")


def check_slot(shape, ops: list, dx: int, dy: int, slot, where: str) -> None:
    """Raise RedrawError when any op's footprint has a px outside `slot` ([x0, y0, x1, y1], x1 / y1 exclusive)."""
    inside = _rect(shape, list(slot), f"{where} slot")
    for i, op in enumerate(ops):
        if not isinstance(op, dict):
            raise RedrawError(f"{where} op {i}: not a mapping ({op!r})")
        for part, m in footprints(shape, op, dx, dy, f"{where} op {i}"):
            if not m.any():
                raise RedrawError(f"{where} op {i} ({part}): writes no px")
            out = m & ~inside
            if out.any():
                ys, xs = np.nonzero(out)
                raise RedrawError(f"{where} op {i} ({part}): {int(out.sum())} px outside the key's slot {list(slot)}"
                                  f" (x {int(xs.min())}..{int(xs.max())}, y {int(ys.min())}..{int(ys.max())})")


def check_figure(shape, xs: np.ndarray, ys: np.ndarray, dx: int, dy: int, slot, where: str) -> None:
    """Raise RedrawError when a source figure's px (xs, ys in its render), moved by (dx, dy) into its destination
    slot, would land outside that slot (a neighbouring key's) or off the canvas (numpy would wrap a negative index
    onto the far edge, or raise on a large one): checked before any px of the figure is copied."""
    h, w = shape[:2]
    if not len(xs):
        raise RedrawError(f"{where}: the source figure has no px")
    tx, ty = np.asarray(xs) + dx, np.asarray(ys) + dy
    off = (tx < 0) | (ty < 0) | (tx >= w) | (ty >= h)
    if off.any():
        raise RedrawError(f"{where}: {int(off.sum())} figure px moved by {[dx, dy]} leave the {w} x {h} canvas"
                          f" (x {int(tx.min())}..{int(tx.max())}, y {int(ty.min())}..{int(ty.max())}): they would wrap")
    _rect(shape, list(slot), f"{where} slot")
    out = (tx < slot[0]) | (ty < slot[1]) | (tx >= slot[2]) | (ty >= slot[3])
    if out.any():
        raise RedrawError(f"{where}: {int(out.sum())} figure px moved by {[dx, dy]} fall outside the destination slot"
                          f" {list(slot)} (x {int(tx[out].min())}..{int(tx[out].max())},"
                          f" y {int(ty[out].min())}..{int(ty[out].max())})")


def selftest() -> None:
    sh, slot = (40, 40, 3), [10, 10, 30, 30]

    def bad(ops, dx=0, dy=0, want="outside the key's slot") -> None:
        try:
            check_slot(sh, ops, dx, dy, slot, "t/j/K")
        except RedrawError as e:
            assert want in str(e) and str(e).startswith("t/j/K op "), str(e)
            return
        raise AssertionError(f"accepted out-of-slot ops {ops}")
    check_slot(sh, [{"erase_rect": [10, 10, 30, 30]}, {"paint": [[12, 12], [20, 12], [20, 20]], "rgb": [1, 2, 3]},
                    {"recolor": [11, 11, 29, 29], "src": [[0, 0, 0]], "rgb": [1, 1, 1]},
                    {"copy": [10, 10, 15, 15], "to": [24, 24]}, {"marker_src": [10, 10, 30, 30]},
                    {"marker": {"at": [20, 20], "angle": 0, "len": 8, "width": 2}}], 0, 0, slot, "t/j/K")
    check_slot(sh, [{"erase_rect": [0, 0, 20, 20]}], 10, 10, slot, "t/j/K")          # inside once shifted
    bad([{"erase_rect": [9, 10, 20, 20]}])                                              # one column left of the slot
    bad([{"erase_rect": [0, 0, 20, 20]}], 5, 5)                                         # shifted, still out
    bad([{"erase": [[12, 12], [31, 12], [20, 20]]}])                                    # a polygon past the right edge
    bad([{"paint_rect": [10, 25, 20, 31]}])
    bad([{"recolor": [10, 10, 31, 20], "src": [[0, 0, 0]], "rgb": [1, 1, 1]}])
    bad([{"copy": [5, 10, 15, 15], "to": [20, 20]}])                                    # copy source outside
    bad([{"copy": [10, 10, 15, 15], "to": [27, 27]}])                                   # copy destination outside
    bad([{"marker_src": [10, 10, 31, 30]}])
    bad([{"marker": {"at": [20, 20], "angle": 0, "len": 15, "width": 2}}])             # the rod reaches x 35
    bad([{"erase_rect": [20, 20, 20, 25]}], want="is not [x0, y0, x1, y1]")
    bad([{"erase_rect": [-2, 10, 20, 20]}], want="leaves the 40 x 40 canvas")
    bad([{"erase": [[12, 12], [45, 12], [20, 20]]}], want="leaves the 40 x 40 canvas")     # clipped px refused
    bad([{"erase": [[12, 12], [20, 12]]}], want="needs 3 or more")
    bad([{"marker": {"at": [20, 20], "angle": 0, "len": 30, "width": 2}}], want="leaves the 40 x 40 canvas")
    bad([{"copy": [10, 10, 15, 15]}], want="malformed op")
    bad([{"smudge": [10, 10, 15, 15]}], want="unknown op")
    # a figure copied into its destination slot: inside passes; past the slot, or off the canvas (a wrap), is refused
    xs, ys = np.array([0, 5, 9]), np.array([0, 3, 9])
    check_figure(sh, xs, ys, 10, 10, slot, "t/j/K")
    for dx, dy, want in ((25, 10, "fall outside the destination slot"), (-5, 10, "would wrap"),
                         (35, 10, "would wrap"), (10, 25, "fall outside the destination slot")):
        try:
            check_figure(sh, xs, ys, dx, dy, slot, "t/j/K")
            raise AssertionError(f"accepted a figure moved by {dx}, {dy}")
        except RedrawError as e:
            assert want in str(e) and str(e).startswith("t/j/K: "), str(e)
    try:
        check_figure(sh, xs[:0], ys[:0], 0, 0, slot, "t/j/K")
        raise AssertionError("accepted an empty figure")
    except RedrawError as e:
        assert "has no px" in str(e), str(e)
    print("hero_hw_redraw_bounds selftest: OK")


if __name__ == "__main__":
    selftest()
