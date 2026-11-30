"""PT3 R3 (docs/PLAYTEST_PT3_PLAN.md item 3, Rev 2 R3): the massif pass, natural mountain ranges along the lines.

Every wall line, barrier ridge, act-1 range (`spec.Range`) and gorge bank becomes a massif instead of a ribbon or a
rectangle. Per line (its points in world coordinates, measured in the line's own warped frame, as its forced mask):

- **centreline:** the line offset sideways by 2-octave value noise of its arc length (wavelengths `WAVE` 14 and 7,
  scaled so its peak over the line is `AMP` 1.5 cells), the offset fading to 0 over the last 4 cells of each end (an
  end still meets the coast or the range it met);
- **core:** every cell within `CORE` (1.0) of that centreline, 2 cells wide, impassable always (a 4-step moves the
  signed distance by at most 1, so no walk crosses a closed band of width 2); a wall line's or a barrier's core is
  its forced band's own half-width (at least 1.0), so its minimal cut is kept and the band is moved, not drawn twice;
- **flanks:** 0-3 more cells on each side by value noise of the arc length (wavelength `FLANK_WAVE` 18 and a
  half-amplitude octave at 9, one field per side), the lowest 40 % of each side's samples width 0 (`FLANK_ZERO`),
  the rest spread over 1..3; a flank's edge is measured at a cell-scale jittered point (`JITTER`, std 0.75 cells),
  so a bare side is ragged too, never ruled;
- **spurs:** one every 12-20 cells of length, 3-6 cells long, 1 wide, at 45-80 deg off the line, from the flank's
  edge on a random side (a bare side, flank 0 there, takes it);
- **ends:** past each end, 3 cells (`TAPER`) of scattered peaks at density 0.5, narrowing to nothing;
- **skirts:** grass within 1 cell of a massif takes forest `f` at 35 % (`skirts`).

A gorge's bank (`core=False`, `base` its bank reach) gets no centreline warp, no core and no taper (its route is
pinned): only the flanks and the spurs outside the bank, its flanks 1..3 everywhere (no 0: the stamped bank is a
Chebyshev band round a straight raster route, so a bare stretch would show its straight edge). The fallback
(`Line.shrink`, from `spec.Shrink`) narrows the flanks by its steps and drops the spurs along a failing route's
cells; it never touches the core. The caller (`relief.massifs`) clips the masks by the keep mask (roads, corridors,
sites, doors, docks, spots, pins), act 1's kept rectangles, the routes and the water. Seeded from `SEED`
(1987 ^ 0x4D41) and the line's index only: deterministic under any PYTHONHASHSEED.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .noise import N, XX, YY, fbm

SEED = 1987 ^ 0x4D41
AMP, WAVE = 1.5, 14.0                        # the centreline's sideways warp (cells) and its wavelength
CORE = 1.0                                   # the core's half-width: 2 cells, impassable
FLANK_MAX, FLANK_WAVE, FLANK_ZERO = 3, 18.0, 0.40
SPUR_GAP, SPUR_LEN, SPUR_ANG = (12.0, 20.0), (3, 6), (45.0, 80.0)
TAPER, TAPER_P = 3.0, 0.5
SKIRT_P = 0.35
PAD = 12                                     # a line's bounding box margin (cells): warp + flank + spur + taper
JITTER = 2.5                                 # the flanks are measured at a cell-scale jittered point (std 0.75 cells)


@dataclass(frozen=True)
class Line:
    """One massif line: world points, the warp of its frame (`px`, `py` full grids; None = the cell centres)."""
    name: str
    points: tuple
    px: np.ndarray | None = None
    py: np.ndarray | None = None
    core: bool = True
    base: float = 0.0                        # a bank line: flanks start beyond this distance (no core)
    radius: np.ndarray | float = CORE        # the core's half-width (a grid: a wall's or barrier's forced band)
    shrink: tuple = ()                       # the fallback: ((cells mask, steps), ...): flanks narrower, no spur


def _vnoise1(s: np.ndarray, wave: float, seed: int) -> np.ndarray:
    """1-D smooth value noise in [-1, 1] at arc lengths `s` (lattice spacing `wave`)."""
    k = int(np.max(s, initial=0) / wave) + 4
    lat = np.random.default_rng(seed).random(k + 2) * 2 - 1
    f = np.clip(s / wave + 1, 0, k)
    i = f.astype(int)
    t = f - i
    t = t * t * (3 - 2 * t)
    return lat[i] * (1 - t) + lat[i + 1] * t


def _offset(s: np.ndarray, seed: int, length: float) -> np.ndarray:
    """The centreline's sideways offset: 2 octaves (WAVE, WAVE / 2), scaled so its peak over the line is AMP."""
    def n(t):
        return _vnoise1(t, WAVE, seed) + 0.5 * _vnoise1(t, WAVE / 2, seed + 1)
    peak = float(np.max(np.abs(n(np.arange(0, length + 0.5, 0.5))))) or 1.0
    return AMP * n(s) / peak


def _widths(length: float, seed: int, zero: float = FLANK_ZERO):
    """A side's flank width function of arc length: 0 on the lowest `zero` of its samples, else 1..FLANK_MAX."""
    def f(t):                                # 2 octaves (18, 9): the width changes every few cells, not every 18
        return _vnoise1(t, FLANK_WAVE, seed) + 0.5 * _vnoise1(t, FLANK_WAVE / 2, seed + 50)
    v = f(np.arange(0, length + 0.5, 0.5))
    lo, hi = float(np.quantile(v, zero)) if zero > 0 else float(v.min()) - 1e-9, float(v.max())

    def w(s: np.ndarray) -> np.ndarray:
        n = f(s)
        return np.where(n <= lo, 0, np.clip(np.ceil(FLANK_MAX * (n - lo) / max(hi - lo, 1e-9)), 1, FLANK_MAX))
    return w


def _frame(pts, px, py):
    """Per cell of the window: (signed distance, arc length, distance past the start, past the end); total length."""
    best = np.full(px.shape, np.inf)
    sd, arc = np.zeros(px.shape), np.zeros(px.shape)
    before, after = np.zeros(px.shape), np.zeros(px.shape)
    acc, last = 0.0, len(pts) - 2
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        vx, vy = bx - ax, by - ay
        ln = math.hypot(vx, vy) or 1e-9
        t = ((px - ax) * vx + (py - ay) * vy) / (ln * ln)
        tc = np.clip(t, 0, 1)
        d = np.hypot(px - ax - tc * vx, py - ay - tc * vy)
        hit = d < best
        best = np.where(hit, d, best)
        sd = np.where(hit, (vx * (py - ay) - vy * (px - ax)) / ln, sd)
        arc = np.where(hit, acc + tc * ln, arc)
        before = np.where(hit & (i == 0), np.maximum(-t, 0) * ln, np.where(hit, 0, before))
        after = np.where(hit & (i == last), np.maximum(t - 1, 0) * ln, np.where(hit, 0, after))
        acc += ln
    return sd, arc, before, after, acc


def _at(pts, s: float):
    """The point, unit tangent and unit left normal at arc length `s` of the polyline."""
    acc = 0.0
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        ln = math.hypot(bx - ax, by - ay) or 1e-9
        if s <= acc + ln or i == len(pts) - 2:
            t = min(max((s - acc) / ln, 0.0), 1.0)
            tx, ty = (bx - ax) / ln, (by - ay) / ln
            return (ax + t * (bx - ax), ay + t * (by - ay)), (tx, ty), (-ty, tx)
        acc += ln
    raise ValueError("empty polyline")


def line_mask(ln: Line, index: int, rnd: np.ndarray, block: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """The massif cells of one line (before the keep clip), full N x N masks: (its core, the rest)."""
    pts = []
    for x, y in ln.points:                   # repeated points dropped (a zero-length segment has no ends)
        if not pts or (float(x), float(y)) != pts[-1]:
            pts.append((float(x), float(y)))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1 = max(0, int(min(xs)) - PAD), min(N, int(max(xs)) + PAD + 1)
    y0, y1 = max(0, int(min(ys)) - PAD), min(N, int(max(ys)) + PAD + 1)
    win = (slice(y0, y1), slice(x0, x1))
    px = (XX + .5 if ln.px is None else ln.px)[win]
    py = (YY + .5 if ln.py is None else ln.py)[win]
    seed = SEED + 101 * index
    zero = FLANK_ZERO if ln.core else 0.0      # a bank's flanks never 0: its stamped band is a straight box
    length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    left, right = _widths(length, seed + 2, zero), _widths(length, seed + 3, zero)
    rad = np.maximum(ln.radius[win] if isinstance(ln.radius, np.ndarray) else ln.radius, CORE)
    inner = rad if ln.core else ln.base

    cut = np.zeros(px.shape)                 # the fallback's flank cut per cell, and where no spur is drawn
    for mask, steps in ln.shrink:
        cut = np.maximum(cut, np.where(mask[win], steps, 0))

    def frame(qx, qy):                       # (signed distance off the warped centreline, inside, flank width)
        sd, arc, before, after, _ = _frame(pts, qx, qy)
        fade = np.clip(np.minimum(arc, length - arc) / 4, 0, 1)
        d_ = sd - (_offset(arc, seed, length) * fade if ln.core else 0.0)
        w_ = np.maximum(np.where(d_ >= 0, left(arc), right(arc)) - cut, 0)
        return d_, (before == 0) & (after == 0), w_, np.maximum(before, after)
    d, inside, w, e = frame(px, py)
    jd, jin, jw, _e = frame(px + _JIT[0][win], py + _JIT[1][win])   # the flanks' edge, ragged at the cell scale
    core = (inside & (np.abs(d) <= inner)) if ln.core else np.zeros(d.shape, bool)
    flank = np.where(cut > 0, inside & (np.abs(d) <= inner + w), jin & (np.abs(jd) <= inner + jw))   # (no jitter
    m = flank & (np.abs(d) > (0 if ln.core else ln.base)) & ~core                                     # on a shrink)
    r = np.random.default_rng(seed + 4)          # the spurs, along the length
    s = r.uniform(*SPUR_GAP) / 2
    while s < length:
        (cx, cy), (tx, ty), (nx, ny) = _at(pts, s)
        side = 1 if r.random() < 0.5 else -1     # a random side, but a bare side (flank 0) takes the spur
        wl_, wr_ = float(left(np.array([s]))[0]), float(right(np.array([s]))[0])
        side = 1 if wl_ == 0 < wr_ else (-1 if wr_ == 0 < wl_ else side)
        ang = math.radians(r.uniform(*SPUR_ANG))
        fwd = 1 if r.random() < 0.5 else -1
        n_ = int(r.integers(SPUR_LEN[0], SPUR_LEN[1] + 1))
        o = float(_offset(np.array([s]), seed, length)[0]) * min(max(min(s, length - s) / 4, 0), 1) if ln.core \
            else 0.0
        wd = float((left if side > 0 else right)(np.array([s]))[0])
        ri = float(np.median(rad)) if ln.core else ln.base
        bx_, by_ = cx + nx * (o + side * (ri + wd)), cy + ny * (o + side * (ri + wd))
        ca, sa = fwd * math.cos(ang), side * math.sin(ang)
        dx, dy = ca * tx + sa * nx, ca * ty + sa * ny
        ex, ey = bx_ + n_ * dx, by_ + n_ * dy
        t = np.clip(((px - bx_) * (ex - bx_) + (py - by_) * (ey - by_)) / (n_ * n_), 0, 1)
        hit = (np.hypot(px - bx_ - t * (ex - bx_), py - by_ - t * (ey - by_)) <= 0.6) & (cut == 0)
        for iy, ix in sorted(map(tuple, np.argwhere(hit)), key=lambda c: (t[c], c)):   # from its root outward,
            if block is not None and block[y0 + iy, x0 + ix]:                         # up to the first kept or
                break                                                                 # water cell (no spur
            m[iy, ix] = True                                                          # leaps a strait)
        s += r.uniform(*SPUR_GAP)
    if ln.core:                              # the ragged ends: scattered peaks narrowing over TAPER cells
        taper = (e > 0) & (e <= TAPER) & (np.abs(d) <= (CORE + 1.0) * (1 - e / (TAPER + 1)) + 0.5)
        m |= taper & (rnd[win] < TAPER_P)
    out, oc = np.zeros((N, N), bool), np.zeros((N, N), bool)
    out[win], oc[win] = m & ~core, core
    return oc, out


def skirts(g: np.ndarray, massif: np.ndarray, frozen: np.ndarray) -> int:
    """Grass `.` within 1 cell (Chebyshev) of a massif cell takes forest `f` at SKIRT_P (not on `frozen`)."""
    near = massif.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            near |= np.roll(np.roll(massif, dy, 0), dx, 1)
    rnd = np.random.default_rng(SEED + 9).random(g.shape)
    hit = near & ~massif & (g == ".") & ~frozen & (rnd < SKIRT_P)
    g[hit] = "f"
    return int(hit.sum())


_JIT = (JITTER * fbm(SEED + 11, (3.0, 1.5)), JITTER * fbm(SEED + 12, (3.0, 1.5)))


def masks(lines: list[Line], block: np.ndarray | None = None) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Every line's massif masks by name, (core, the rest) (lines of one name merged), in the order given; a spur
    stops at its first `block` cell (the caller's keep mask: kept cells and water)."""
    rnd = np.random.default_rng(SEED + 7).random((N, N))
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for i, ln in enumerate(lines):
        c, m = line_mask(ln, i, rnd, block)
        out[ln.name] = (out[ln.name][0] | c, out[ln.name][1] | m) if ln.name in out else (c, m)
    return out
