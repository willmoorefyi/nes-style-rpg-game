"""Pass HW (docs/HERO_WEAPON_PLAN.md 11): see-through holes in a hero frame.

  holes(cell)                     every transparent region the figure encloses (not joined to the cell border)
  fill_near(cell, points, r, log) the holes within `r` px of the grip points filled: the marker stick is cut out of the
                                  render, and where it crossed the fist it left a hole (the knight's punch_chamber,
                                  2026-12-10 review); each px takes the commonest non-outline colour round the hole
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

NEAR_R = 6.0        # native px from a grip point a marker hole may lie
MAX_FILL = 16       # a bigger enclosed region is a real gap (between an arm and the body), never filled
OUTLINE_SUM = 60    # an RGB sum at or under this is outline


def holes(cell: np.ndarray) -> list[list[tuple[int, int]]]:
    op = cell[..., 3] > 0
    h, w = op.shape
    seen = np.zeros_like(op)
    out = []
    for y0 in range(h):
        for x0 in range(w):
            if op[y0, x0] or seen[y0, x0]:
                continue
            seen[y0, x0] = True
            st, pts, edge = [(y0, x0)], [], False
            while st:
                y, x = st.pop()
                pts.append((y, x))
                edge |= y in (0, h - 1) or x in (0, w - 1)
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and not op[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        st.append((yy, xx))
            if not edge:
                out.append(pts)
    return out


def _ring(cell: np.ndarray, pts) -> Counter:
    op = cell[..., 3] > 0
    c = Counter()
    for y, x in pts:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = y + dy, x + dx
                if 0 <= yy < cell.shape[0] and 0 <= xx < cell.shape[1] and op[yy, xx]:
                    c[tuple(int(v) for v in cell[yy, xx, :3])] += 1
    return c


def fill_near(cell: np.ndarray, points, log: list[str] | None = None, name: str = "",
              r: float = NEAR_R) -> np.ndarray:
    pts_g = [p for p in points if p is not None]
    out = cell.copy()
    for pts in holes(cell):
        if len(pts) > MAX_FILL:
            continue
        if not any(math.dist((x + 0.5, y + 0.5), p) <= r for y, x in pts for p in pts_g):
            continue
        ring = _ring(cell, pts)
        body = [(k, n) for k, n in ring.most_common() if sum(k) > OUTLINE_SUM]
        col = (body or ring.most_common())[0][0]
        for y, x in pts:
            out[y, x] = (*col, 255)
        if log is not None:
            log.append(f"{name}: a {len(pts)} px marker hole by the grip filled with {col}")
    return out


def selftest() -> list[str]:
    a = np.zeros((20, 20, 4), np.uint8)
    a[5:12, 5:12] = (150, 90, 60, 255)
    a[8, 8] = 0                                     # a hole by the grip
    a[2:4, 14:18] = (150, 90, 60, 255)
    b = fill_near(a, [(8.5, 8.5)])
    fails = []
    if b[8, 8, 3] != 255 or tuple(b[8, 8, :3]) != (150, 90, 60):
        fails.append("the marker hole was not filled")
    if len(holes(a)) != 1:
        fails.append(f"holes: {len(holes(a))}")
    if fill_near(a, [(18.0, 18.0)])[8, 8, 3] != 0:
        fails.append("a hole far from the grip was filled")
    return fails


if __name__ == "__main__":
    f = selftest()
    print("\n".join(f) or "hero_holes selftest: OK")
    raise SystemExit(1 if f else 0)
