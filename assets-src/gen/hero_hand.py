"""Pass HW (docs/HERO_WEAPON_PLAN.md 11): the gripping hand of a redrawn hero frame, measured from its own pixels.

The P1 review (2026-12-10) found the weapon placed at the marker rod's contact (the fist's edge) and angled by the
pose brief, so it ignored the drawn hand. This module finds the hand instead:

  colours(cells, grips)        the class's glove colours: the light colours that crowd the measured grips
  hand(cell, seed, colours)    the glove patch nearest the seed (within SEED_R), its forearm axis (the patch's long
                               axis within AXIS_R of the seed, a line angle 0-180) and the fist centre (the patch's
                               end nearest the seed)
  solve(h, prior, align)       the blade angle: across the fist (`perp`, a fist grip) or along the forearm (`along`:
                               thrusts and claws), the side and up to TILT degrees of lean taken from the brief prior
  rotate(angle, fa_from, fa_to)  a weapon turned rigidly with its hand (the bridges)

Angles: 0 = blade left, 90 = up, 180 = right, 270 = down. Line angles (the forearm) are mod 180.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

SEED_R = 4.0        # native px: the glove patch must come this close to the measured grip
AXIS_R = 9.0        # native px round the seed whose patch px give the forearm axis (two-hand grips merge further out)
FIST_DEPTH = 3.0    # native px from the patch's end that make the fist
MIN_PX = 8          # a smaller patch is no hand (a hand holding a potion, a hidden hand)
MIN_ELONG = 1.25    # a rounder patch gives no forearm axis (the brief's angle is kept)
TILT = 20.0         # degrees the brief may lean the blade off the hand's axis
ALIGN = {"thrust_lunge": "along", "thrust_recover": "along", "punch_chamber": "along", "punch_jab": "along",
         "punch_recover": "along"}
STOW = ("item",)    # keys whose gripping hand is busy: the weapon is not shown (the original: no weapon on Item)


def colours(cells: dict[str, np.ndarray], grips: dict[str, dict], top: int = 4) -> list[list[int]]:
    near, tot = Counter(), Counter()
    for n, a in cells.items():
        op = a[..., 3] > 0
        tot.update(map(tuple, a[op][:, :3].tolist()))
        g = grips.get(n)
        if not g or "drop" in g:
            continue
        x, y = g["at"]
        ys, xs = np.nonzero(op)
        sel = (xs - x) ** 2 + (ys - y) ** 2 <= 9
        near.update(map(tuple, a[ys[sel], xs[sel], :3].tolist()))
    out = [list(p) for p, k in near.most_common(8) if sum(p) > 60 and k / tot[p] > 0.015]
    return out[:top]


def _mask(cell: np.ndarray, cols) -> np.ndarray:
    c = np.asarray(cols, np.uint8).reshape(-1, 3)
    return (cell[..., 3] > 0) & (cell[..., :3][..., None, :] == c[None, None]).all(-1).any(-1)


def _label8(m: np.ndarray) -> np.ndarray:
    lab = np.zeros(m.shape, np.int32)
    n = 0
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]:
            continue
        n += 1
        st = [(y, x)]
        lab[y, x] = n
        while st:
            cy, cx = st.pop()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                yy, xx = cy + dy, cx + dx
                if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    st.append((yy, xx))
    return lab


def line_angle(v) -> float:
    """The screen vector's line angle in the blade convention, mod 180."""
    return round(math.degrees(math.atan2(-v[1], -v[0])) % 180.0, 2)


def hand(cell: np.ndarray, seed, cols) -> dict:
    """{ok, fist [x, y], forearm (line angle) | None, prox [x, y], n, dist, why} for the hand nearest `seed`."""
    m = _mask(cell, cols)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return {"ok": False, "why": "no glove px"}
    d2 = (xs + 0.5 - seed[0]) ** 2 + (ys + 0.5 - seed[1]) ** 2       # px centres (grips are continuous cell coords)
    j = int(d2.argmin())
    dist = math.sqrt(float(d2[j]))
    if dist > SEED_R:
        return {"ok": False, "why": f"no glove within {SEED_R} px (nearest {dist:.1f})", "dist": round(dist, 2)}
    lab = _label8(m)
    close = np.unique(lab[ys[d2 <= SEED_R ** 2], xs[d2 <= SEED_R ** 2]])
    sizes = {int(L): int((lab == L).sum()) for L in close}
    comp = lab == max(sizes, key=lambda L: (sizes[L], -L))      # the largest patch that reaches the grip
    cy, cx = np.nonzero(comp)
    if len(cx) < MIN_PX:
        return {"ok": False, "why": f"hand patch of {len(cx)} px", "n": int(len(cx)), "dist": round(dist, 2)}
    # the fist is the patch's end away from the torso (2026-12-10: a glove the arm's colour made the patch the whole
    # arm, and its end nearest the marker was the elbow); the axis is measured round that end
    seed = _distal(cell, cx, cy, seed)
    near = (cx + 0.5 - seed[0]) ** 2 + (cy + 0.5 - seed[1]) ** 2 <= AXIS_R ** 2
    pts = np.stack([cx[near], cy[near]], 1).astype(np.float64) + 0.5
    mu = pts.mean(0)
    if len(pts) < 3:
        return {"ok": False, "why": "hand patch too small near the grip", "n": int(len(cx))}
    _, s, vt = np.linalg.svd(pts - mu, full_matrices=False)
    elong = float(s[0] / max(s[1], 1e-6)) if len(s) > 1 else 99.0
    ax = vt[0]
    proj = (pts - mu) @ ax
    sp = (np.asarray(seed, np.float64) - mu) @ ax
    end = proj.max() if sp >= 0 else proj.min()
    fist_sel = np.abs(proj - end) <= FIST_DEPTH
    fist = pts[fist_sel].mean(0)
    prox = pts[np.abs(proj - (proj.min() if sp >= 0 else proj.max())) <= FIST_DEPTH].mean(0)
    return {"ok": True, "fist": [round(float(fist[0]), 2), round(float(fist[1]), 2)],
            "forearm": line_angle(ax) if elong >= MIN_ELONG else None, "elong": round(elong, 2),
            "prox": [round(float(prox[0]), 2), round(float(prox[1]), 2)], "n": int(len(cx)),
            "dist": round(dist, 2)}


DISTAL_MIN = 14.0   # native px: a patch shorter than this along its axis is a fist already (the seed stands)


def _distal(cell: np.ndarray, cx, cy, seed):
    """The seed moved to the patch's end farther from the torso centre (the opaque px above the boots) when the patch
    is long enough to be an arm; else the seed."""
    pts = np.stack([cx, cy], 1).astype(np.float64) + 0.5
    mu = pts.mean(0)
    _, _, vt = np.linalg.svd(pts - mu, full_matrices=False)
    proj = (pts - mu) @ vt[0]
    if proj.max() - proj.min() < DISTAL_MIN:
        return seed
    op = cell[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    top, bot = ys.min(), ys.max()
    oy, ox = np.nonzero(op[top:top + int((bot - top) * 0.6)])
    torso = np.array([ox.mean() + 0.5, oy.mean() + top + 0.5])
    ends = [pts[proj <= proj.min() + FIST_DEPTH].mean(0), pts[proj >= proj.max() - FIST_DEPTH].mean(0)]
    far = max(ends, key=lambda e: float(np.linalg.norm(e - torso)))
    return (float(far[0]), float(far[1]))


TWO_HAND_MIN = 4.0  # native px: two grip points closer than this give no line (one fist, or a hand-marked pair)
BRIDGE_MOVE = 5.0   # native px a bridge's refit fist may move off its carried grip (further: another hand)


def settle(cell: np.ndarray, seed, cols, max_move: float | None = None) -> dict:
    """hand() refitted from its own fist (the grip ends there, so the lint measures from the same seed); with
    `max_move` a fist further than that from the seed is refused (a bridge's carried grip found the other hand)."""
    h = hand(cell, seed, cols)
    for _ in range(6):                  # to a fixed point: the lint, seeded at the recorded fist, measures the same
        if not h.get("ok"):
            break
        h2 = hand(cell, h["fist"], cols)
        if not h2.get("ok"):
            break
        moved = math.dist(h2["fist"], h["fist"])
        h = h2
        if moved < 0.05:
            break
    if h.get("ok") and max_move is not None and math.dist(h["fist"], seed) > max_move:
        return {"ok": False, "why": f"the fist moved {math.dist(h['fist'], seed):.1f} px off the carried grip"}
    return h


def two_hand_line(at, second) -> float | None:
    """The blade line through two grip points, or None when they are too close to give one."""
    if second is None or math.dist(at, second) < TWO_HAND_MIN:
        return None
    return line_angle((second[0] - at[0], second[1] - at[1]))


def _diff(a: float, b: float) -> float:
    return ((a - b + 180.0) % 360.0) - 180.0


def _tip_y(gy: float, ang: float, length: float) -> float:
    return gy - math.sin(math.radians(ang)) * length


def solve(h: dict, prior: float, align: str = "perp", tilt: float = TILT, floor: tuple[float, float] | None = None,
          length: float | None = None) -> tuple[float, float]:
    """(blade angle, its offset from the hand's axis) for hand `h` and the brief's `prior`. With `floor` = (grip y,
    lowest allowed row) the blade leans up to FLOOR_TILT off the hand's axis to keep a FLOOR_L blade above the floor
    (the nearest lean that does; the other end of the axis if neither does), never through it."""
    L = FLOOR_L if length is None else length
    ang, off = _solve(h, prior, align, tilt)
    if floor is None or _tip_y(floor[0], ang, L) <= floor[1]:
        return ang, off             # (no hand axis: the brief's angle is the axis the floor rule leans from)
    axis = (ang - off) % 360.0
    for end in (axis, (axis + 180.0) % 360.0):
        leans = sorted(range(-int(FLOOR_TILT), int(FLOOR_TILT) + 1), key=lambda d: (abs(d - off), d))
        for d in leans:
            if _tip_y(floor[0], end + d, L) <= floor[1]:
                return round((end + d) % 360.0, 2), float(d)
    return ang, off


FLOOR_L = 32.0      # native px: the probe blade length the floor rule keeps above the feet row (a long sword's ~29)
FLOOR_L_HEAVY = 44.0  # P2 (D-HW31): the heavy profile's probe, the 1.5x hammer the lint measures it with (~41)
FLOOR_TILT = 45.0   # degrees a wrist may bend to keep a blade off the floor


def _solve(h: dict, prior: float, align: str = "perp", tilt: float = TILT) -> tuple[float, float]:
    if not h.get("ok") or h.get("forearm") is None:
        return round(prior % 360.0, 2), 0.0
    base = h["forearm"] + (90.0 if align == "perp" else 0.0)     # "along_line": along, the end by the prior
    cands = [base % 360.0, (base + 180.0) % 360.0]
    if align == "along":
        # the blade leaves the fist away from the elbow
        fx, fy = h["fist"]
        px, py = h["prox"]
        out = math.degrees(math.atan2(-(fy - py), -(fx - px))) % 360.0 if (fx, fy) != (px, py) else cands[0]
        axis = min(cands, key=lambda c: abs(_diff(c, out)))
    else:                       # perp and along_line: the end nearer the brief
        axis = min(cands, key=lambda c: abs(_diff(c, prior)))
    off = max(-tilt, min(tilt, _diff(prior, axis)))
    return round((axis + off) % 360.0, 2), round(off, 2)


def rotate(angle: float, fa_from: float | None, fa_to: float | None) -> float:
    """`angle` turned with its hand from forearm line `fa_from` to `fa_to` (the shorter way, lines mod 180)."""
    if fa_from is None or fa_to is None:
        return angle
    d = ((fa_to - fa_from + 90.0) % 180.0) - 90.0
    return round((angle + d) % 360.0, 2)


def selftest() -> list[str]:
    fails = []
    a = np.zeros((40, 40, 4), np.uint8)
    glove = (150, 90, 60)
    for i in range(12):                     # a forearm from (10, 10) down-right to (21, 21)
        a[10 + i, 10 + i] = a[10 + i, 11 + i] = (*glove, 255)
    a[20:24, 19:24] = (*glove, 255)         # the fist
    h = hand(a, (22.0, 22.0), [glove])
    if not h["ok"] or abs(_diff(h["forearm"] * 2, 45 * 2)) > 12 or h["fist"][0] < 19:
        fails.append(f"hand: {h}")
    ang, off = solve(h, 30.0)
    if abs(_diff(ang - off, 315.0)) > 12 or abs(off) > TILT:
        fails.append(f"solve perp: {ang}")
    ang2, off2 = solve(h, 0.0, "along")
    if abs(_diff(ang2 - off2, 225.0)) > 12:
        fails.append(f"solve along: {ang2}")
    if rotate(10.0, 170.0, 10.0) != 30.0:
        fails.append("rotate wrap")
    if hand(a, (2.0, 38.0), [glove])["ok"]:
        fails.append("a far seed found a hand")
    return fails


if __name__ == "__main__":
    f = selftest()
    print("\n".join(f) or "hero_hand selftest: OK")
    raise SystemExit(1 if f else 0)
