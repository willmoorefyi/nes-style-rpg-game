"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.4): grips measured from the marker rod of a ChatGPT hero render.

Each gripping key of a hero job draws, at every gripping fist, a short rod in pure cyan #00FFFF (the pommel side) and
pure yellow #FFFF00 (the blade side), only where it lies over background. `find` reads one key's box of the render:

  find(rgb, fg, box, kind, k) -> {"marker": mask, "grips": [...], "drop": ..., "residual": r, "log": [...]}

`fg` is the figure mask (marker px included), `box` the key's guide box in render px, `kind` the guide's grip type
(front | back | two_hand | drop | guided | none) and `k` the render px per native px. Points are in render px (the
importer maps them to the cell); the residual is in native px. Angles: 0 = blade pointing left (toward the enemies),
90 = up, 180 = right, 270 = down. A key that breaks a rule raises GripError naming why.

Deviation from plan 2.4 step 1 (logged in the plan): the guides do not draw a 24 x 24 hand region, so the search runs
over the key's box, and a marker is a connected piece of near-pure marker colour of at least MIN_PIECE native px;
trim or an eye that is not pure #FFFF00 / #00FFFF is never read.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

if str(Path(__file__).resolve().parent.parent) not in sys.path:   # run as a script: make `gen` importable
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

CYAN = np.array([0, 255, 255], np.float32)
YELLOW = np.array([255, 255, 0], np.float32)
MARK_TOL = 70.0          # euclidean RGB distance that still reads as a marker colour
MIN_PIECE = 1.5          # native px^2: a smaller marker piece is noise (antialias, a glint)
RESIDUAL_MAX = 1.5       # native px: perpendicular RMS of the marker px about the fitted line
FILL_MAX = 8             # native px a key may fill where the erased marker touched the outline (D-HW6: 6 in the
                         # plan; the P1 renders measured 0-7 on clean rods)
GAP_MIN = 1.5            # native px: a gap along the rod at least this long is a fist
FIST_HALF = 2.0          # native px: a single half's fist end -> the fist's centre along the line
INSIDE_SHARE = 0.9       # a marker piece whose 1 px ring is more than this share body: drawn over the body (D-HW5:
                         # a short rod against its fist rings 60-85 % body; only an enclosed piece is inside)
INSIDE_SPECK = 6.0       # native px^2: an enclosed marker piece below this, beside another piece, is antialias
PRIOR_SPAN = 3.0         # native px: a shorter rod gives no angle
PRIOR_TOL = 60.0         # deg: a rod further than this from the brief is misdrawn
GRIPPING = ("front", "back", "two_hand")


class GripError(ValueError):
    pass


def marker_masks(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    c = rgb.astype(np.float32)
    dc = np.sqrt(((c - CYAN) ** 2).sum(-1))
    dy = np.sqrt(((c - YELLOW) ** 2).sum(-1))
    return (dc <= MARK_TOL) & (dc < dy), (dy <= MARK_TOL) & (dy < dc)


def _pieces(m: np.ndarray, min_px: float) -> list[np.ndarray]:
    from gen.monster_sheet_cut import label8
    lab, n = label8(m)
    if n == 0:
        return []
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    return [lab == i for i in range(1, n + 1) if sizes[i] >= min_px]


def _ring(m: np.ndarray) -> np.ndarray:
    r = np.zeros_like(m)
    r[1:] |= m[:-1]
    r[:-1] |= m[1:]
    r[:, 1:] |= m[:, :-1]
    r[:, :-1] |= m[:, 1:]
    return r & ~m


def fit(xs: np.ndarray, ys: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """(centre, unit direction, perpendicular RMS) of the total-least-squares line through the points."""
    p = np.stack([xs, ys], 1).astype(np.float64)
    c = p.mean(0)
    q = p - c
    cov = np.array([[(q[:, 0] ** 2).sum(), (q[:, 0] * q[:, 1]).sum()],
                    [(q[:, 0] * q[:, 1]).sum(), (q[:, 1] ** 2).sum()]])
    _, v = np.linalg.eigh(cov)
    d = v[:, 1]
    perp = q[:, 0] * v[0, 0] + q[:, 1] * v[1, 0]   # elementwise: matmul on Accelerate warns spuriously
    return c, d, float(np.sqrt((perp ** 2).mean()))


def angle_of(d: np.ndarray) -> float:
    """Degrees of the blade direction `d` (screen x right, y down): 0 left, 90 up, 180 right, 270 down."""
    return round(math.degrees(math.atan2(-d[1], -d[0])) % 360.0, 2)   # screen y is down: 90 = up


def _body_near(body: np.ndarray, x: float, y: float, r: float) -> int:
    h, w = body.shape
    x0, x1 = max(0, int(x - r)), min(w, int(x + r) + 1)
    y0, y1 = max(0, int(y - r)), min(h, int(y + r) + 1)
    return int(body[y0:y1, x0:x1].sum())


def _body_on_line(body: np.ndarray, c: np.ndarray, d: np.ndarray, e: float, sign: float, k: float) -> int:
    """Body px on the rod's own line just beyond end `e` (1-4 fist halves out): the fist end runs on into the hand,
    the free end into background, even where a leg or the torso lies beside it (P2: the thief's and ninja's legs)."""
    h, w = body.shape
    n = 0
    for j in range(1, 9):
        x, y = c + (e + sign * j * FIST_HALF * k / 2) * d
        xi, yi = int(round(x)), int(round(y))
        n += int(0 <= xi < w and 0 <= yi < h and body[yi, xi])
    return n


def find(rgb: np.ndarray, fg: np.ndarray, box, kind: str, k: float, name: str = "key", prior: float | None = None) -> dict:
    x0, y0, x1, y1 = (int(v) for v in box)
    cy_all, ye_all = marker_masks(rgb)
    inbox = np.zeros(fg.shape, bool)
    inbox[y0:y1, x0:x1] = True
    cy, ye = cy_all & inbox, ye_all & inbox
    min_px = MIN_PIECE * k * k
    pieces_c, pieces_y = _pieces(cy, min_px), _pieces(ye, min_px)
    marker = np.zeros(fg.shape, bool)
    for p in pieces_c + pieces_y:
        marker |= p
    body = fg & ~(cy | ye) & inbox
    out = {"kind": kind, "marker": marker, "grips": [], "drop": None, "residual": 0.0, "log": []}
    if kind == "none":
        if marker.any():
            raise GripError(f"{name}: a marker on a key the guide marks 'no marker'")
        return out
    if not marker.any():
        raise GripError(f"{name}: no marker on a '{kind}' key")
    ring_body = 0
    for p in ([] if kind == "guided" else pieces_c + pieces_y):     # a guided dot sits on the fist by design
        rg = _ring(p)
        share = float((rg & body).sum()) / max(1, int(rg.sum()))
        if share > INSIDE_SHARE and p.sum() < INSIDE_SPECK * k * k and len(pieces_c + pieces_y) > 1:
            # D-HW8: a speck of marker colour enclosed by the fist (antialias of a rod end) is erased, not read
            marker &= ~p
            out["log"].append(f"{name}: an enclosed marker speck of {int(p.sum())} render px ignored")
            continue
        if share > INSIDE_SHARE:
            ys, xs = np.nonzero(p)
            raise GripError(f"{name}: a marker piece drawn over the body at x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}"
                            f" ({share:.0%} of its edge is body)")
        ring_body += int((rg & body).sum())
    if kind == "guided":
        ys, xs = np.nonzero(marker)
        out["grips"].append({"x": float(xs.mean()), "y": float(ys.mean()), "angle": 0.0, "hand": "n", "guided": True})
        out["log"].append(f"{name}: guided grip (dot at {xs.mean():.0f}, {ys.mean():.0f})")
        return out
    ys, xs = np.nonzero(marker)
    c, d, rms = fit(xs, ys)
    out["residual"] = round(rms / k, 3)
    if out["residual"] > RESIDUAL_MAX:
        raise GripError(f"{name}: the marker px do not lie on one line (residual {out['residual']} px, max {RESIDUAL_MAX};"
                        " two rods, or a bent rod)")
    # orient d pommel -> blade from the colours
    t = (xs - c[0]) * d[0] + (ys - c[1]) * d[1]
    is_y = ye[ys, xs]
    has_c, has_y = bool((~is_y).any()), bool(is_y.any())
    if has_c and has_y:
        if t[is_y].mean() < t[~is_y].mean():
            d, t = -d, -t
    order = np.argsort(t)
    ts = t[order]
    gaps = []
    step = np.diff(ts)
    for i in np.nonzero(step > GAP_MIN * k)[0]:
        gaps.append((ts[i], ts[i + 1]))
    if kind == "drop":
        if gaps:
            raise GripError(f"{name}: a 'drop' rod with a gap (a fist on a dropped weapon?)")
        if not (has_c and has_y):
            out["log"].append(f"{name}: drop rod of one colour; direction from the guide (pommel toward the hero)")
        out["drop"] = {"x": float(c[0]), "y": float(c[1]), "angle": angle_of(d), "length": round(float(ts[-1] - ts[0]) / k, 1)}
        return out
    fists = [(a + b) / 2 for a, b in gaps]
    want = 2 if kind == "two_hand" else 1
    if want == 2 and len(gaps) == 1:
        # D-HW7: stacked fists hide the rod in one run: the two fists share the gap, a quarter in from each end
        a, b = gaps[0]
        fists = [a + (b - a) / 4, b - (b - a) / 4]
    if len(fists) > want:
        raise GripError(f"{name}: {len(fists)} fists along the rod, the guide wants {want} (two rods?)")
    if not has_y and not has_c:
        raise GripError(f"{name}: no marker colour")
    while len(fists) < want:
        # one half: the fist sits at the half's end that touches the body
        ends = [ts[0], ts[-1]]
        near = [_body_near(body, *(c + e * d), r=1.5 * k) for e in ends]
        if fists:   # the end not already beside a fist
            far = [min(abs(e - f) for f in fists) for e in ends]
            pick = int(np.argmax(far))
            if near[pick] == 0:
                # D-HW7: one visible half: the second fist sits one fist width further into the body
                inner = fists[0] + (FIST_HALF * 2 * k if fists[0] > t.mean() else -FIST_HALF * 2 * k)
                fists.append(inner)
                continue
        else:
            if max(near) == 0:
                raise GripError(f"{name}: the marker does not touch the figure (no fist at either end)")
            on = [_body_on_line(body, c, d, ends[0], -1.0, k), _body_on_line(body, c, d, ends[1], 1.0, k)]
            pick = int(np.argmax(on)) if on[0] != on[1] else int(np.argmax(near))
        sign = 1.0 if pick == 1 else -1.0
        fists.append(ends[pick] + sign * FIST_HALF * k)
        if not (has_c and has_y):
            # one colour: yellow beyond the fist means the blade points away from it; cyan, toward and through it
            beyond = t.mean() - fists[-1]
            if (has_y and beyond < 0) or (has_c and beyond > 0):
                d, t, ts = -d, -t, -ts[::-1]
                fists = [-f for f in fists]
    fists.sort()
    ang = angle_of(d)
    if prior is not None:
        # D-HW9: the rod's line, turned to the brief's side; the brief's angle when the rod is short or disagrees
        span = float(ts[-1] - ts[0]) / k
        diff = lambda a, b: abs(((a - b + 180) % 360) - 180)   # noqa: E731
        if diff(ang, prior) > 90:
            ang = (ang + 180) % 360
        if span < PRIOR_SPAN or diff(ang, prior) > PRIOR_TOL:
            out["log"].append(f"{name}: rod angle {ang:.0f} (span {span:.1f} px) -> the brief's {prior:.0f}")
            ang = float(prior)
    for i, f in enumerate(fists):
        p = c + f * d
        out["grips"].append({"x": float(p[0]), "y": float(p[1]), "angle": round(ang, 2), "hand": "n" if i == 0 else "f"})
    out["ring_body"] = ring_body
    return out


def fill_count(marker: np.ndarray, body: np.ndarray, k: float) -> int:
    """Native px the erase must fill: native cells whose marker px touch the outline and that hold a body share of a
    quarter to a half (the antialias edge the majority rule would otherwise cut away)."""
    touch = _ring(marker) & body
    if not touch.any():
        return 0
    ys, xs = np.nonzero(marker)
    cells = set()
    for x, y in zip(xs, ys):
        if touch[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
            cells.add((int(x // k), int(y // k)))
    n = 0
    for cx, cy in cells:
        sl = (slice(int(cy * k), int((cy + 1) * k)), slice(int(cx * k), int((cx + 1) * k)))
        tot = body[sl].size
        share = body[sl].sum() / max(1, tot)
        if 0.25 <= share <= 0.5:
            n += 1
    return n


# ---- selftest ----------------------------------------------------------------------------------------------------
def _canvas(k: int = 4, n: int = 80):
    rgb = np.zeros((n * k, n * k, 3), np.uint8)
    rgb[:] = (255, 0, 255)
    return rgb


def _disc(rgb, cx, cy, r, col):
    yy, xx = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
    rgb[(xx - cx) ** 2 + (yy - cy) ** 2 <= r * r] = col


def _rod(rgb, x, y, ang, a, b, col, th):
    d = np.array([-math.cos(math.radians(ang)), -math.sin(math.radians(ang))])
    for s in np.arange(a, b, 0.25):
        px, py = x + d[0] * s, y + d[1] * s
        _disc_small(rgb, px, py, th / 2, col)


def _disc_small(rgb, cx, cy, r, col):
    y0, y1 = int(cy - r - 1), int(cy + r + 2)
    x0, x1 = int(cx - r - 1), int(cx + r + 2)
    for yy in range(max(0, y0), min(rgb.shape[0], y1)):
        for xx in range(max(0, x0), min(rgb.shape[1], x1)):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                rgb[yy, xx] = col


def _fg(rgb):
    return ~((rgb[..., 0] == 255) & (rgb[..., 1] == 0) & (rgb[..., 2] == 255))


def selftest() -> list[str]:
    fails = []
    k = 4
    box = (0, 0, 320, 320)
    BODY = (90, 60, 40)
    C, Y = (0, 255, 255), (255, 255, 0)

    def expect(cond, what):
        if not cond:
            fails.append(what)

    for i in range(32):
        ang = i * 11.25
        rgb = _canvas(k)
        fx, fy = 160, 160
        _disc(rgb, fx, fy, 3 * k, BODY)          # the fist
        _rod(rgb, fx, fy, ang, 4 * k, 9 * k, Y, 3 * k)      # blade side
        _rod(rgb, fx, fy, ang + 180, 4 * k, 9 * k, C, 3 * k)  # pommel side
        g = find(rgb, _fg(rgb), box, "front", k, f"a{ang}")
        a = g["grips"][0]["angle"]
        err = min(abs(a - ang), 360 - abs(a - ang))
        expect(err < 2.0, f"two halves at {ang}: angle {a}")
        expect(abs(g["grips"][0]["x"] - fx) < k and abs(g["grips"][0]["y"] - fy) < k, f"two halves at {ang}: point")
        for half, col in (("blade", Y), ("pommel", C)):
            rgb = _canvas(k)
            _disc(rgb, fx, fy, 3 * k, BODY)
            if half == "blade":
                _rod(rgb, fx, fy, ang, 3 * k, 8 * k, col, 3 * k)
            else:
                _rod(rgb, fx, fy, ang + 180, 3 * k, 8 * k, col, 3 * k)
            g = find(rgb, _fg(rgb), box, "back", k, f"{half}{ang}")
            a = g["grips"][0]["angle"]
            err = min(abs(a - ang), 360 - abs(a - ang))
            expect(err < 2.0, f"{half} half only at {ang}: angle {a}")
            dx, dy = g["grips"][0]["x"] - fx, g["grips"][0]["y"] - fy
            expect(math.hypot(dx, dy) < 2.0 * k, f"{half} half only at {ang}: point off by {math.hypot(dx, dy) / k:.1f}")
    # two-hand: one rod through two fists
    rgb = _canvas(k)
    _disc(rgb, 150, 150, 3 * k, BODY)
    _disc(rgb, 150, 190, 3 * k, BODY)
    _rod(rgb, 150, 150, 90, 4 * k, 9 * k, Y, 3 * k)
    _rod(rgb, 150, 170, 90, -2.0 * k, 2.0 * k, Y, 3 * k)
    _rod(rgb, 150, 190, 270, 4 * k, 8 * k, C, 3 * k)
    g = find(rgb, _fg(rgb), box, "two_hand", k, "two_hand")
    expect(len(g["grips"]) == 2 and abs(g["grips"][0]["angle"] - 90) < 2, f"two_hand: {g['grips']}")
    # drop
    rgb = _canvas(k)
    _rod(rgb, 120, 300, 0, 0, 7 * k, Y, 3 * k)
    _rod(rgb, 120, 300, 0, -7 * k, 0, C, 3 * k)
    g = find(rgb, _fg(rgb), box, "drop", k, "drop")
    expect(g["drop"] is not None and min(g["drop"]["angle"], 360 - g["drop"]["angle"]) < 2, f"drop: {g['drop']}")
    # two rods -> residual fail
    rgb = _canvas(k)
    _disc(rgb, 100, 100, 3 * k, BODY)
    _rod(rgb, 100, 100, 0, 4 * k, 9 * k, Y, 3 * k)
    _disc(rgb, 220, 220, 3 * k, BODY)
    _rod(rgb, 220, 220, 90, 4 * k, 9 * k, Y, 3 * k)
    try:
        find(rgb, _fg(rgb), box, "front", k, "tworods")
        fails.append("two rods: no failure")
    except GripError:
        pass
    # marker inside the body
    rgb = _canvas(k)
    _disc(rgb, 160, 160, 14 * k, BODY)
    _rod(rgb, 160, 160, 0, -3 * k, 3 * k, Y, 3 * k)
    try:
        find(rgb, _fg(rgb), box, "front", k, "inside")
        fails.append("marker inside the body: no failure")
    except GripError:
        pass
    # yellow trim outside the box is ignored
    rgb = _canvas(k)
    _disc(rgb, 160, 160, 3 * k, BODY)
    _rod(rgb, 160, 160, 0, 4 * k, 9 * k, Y, 3 * k)
    _rod(rgb, 160, 160, 180, 4 * k, 9 * k, C, 3 * k)
    rgb[300:312, 4:30] = Y
    g = find(rgb, _fg(rgb), (0, 0, 320, 290), "front", k, "trim")
    expect(abs(g["grips"][0]["angle"]) < 2 or abs(g["grips"][0]["angle"] - 360) < 2, "trim outside the box was read")
    # no marker on a gripping key
    rgb = _canvas(k)
    _disc(rgb, 160, 160, 3 * k, BODY)
    try:
        find(rgb, _fg(rgb), box, "front", k, "none")
        fails.append("no marker: no failure")
    except GripError:
        pass
    # fill cap: a ragged edge of half-body cells under the marker
    body = np.zeros((320, 320), bool)
    marker = np.zeros((320, 320), bool)
    marker[100:104, 100:140] = True
    for x in range(100, 140, 4):
        body[104:106, x:x + 4] = True     # each cell under the marker: half body
    expect(fill_count(marker, body, k) == 0, "fill: cells wholly marker counted")
    body2 = np.zeros((320, 320), bool)
    for x in range(100, 140, 4):
        body2[100:102, x:x + 4] = True   # half of each marker cell is body: 10 fills
    marker2 = np.zeros((320, 320), bool)
    marker2[102:104, 100:140] = True
    expect(fill_count(marker2, body2, k) > FILL_MAX, "fill: the cap is not reached by 10 half cells")
    return fails


if __name__ == "__main__":
    f = selftest()
    for line in f:
        print("FAIL", line)
    print("hero_grip selftest:", "OK" if not f else f"{len(f)} failures")
    sys.exit(1 if f else 0)
