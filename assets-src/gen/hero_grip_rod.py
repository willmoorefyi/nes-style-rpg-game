"""Pass HW, the full-rod marker (tools repo specs/chatgpt_hero_sprites.md 4 and 8): grips read from a rod copy.

The ChatGPT process draws each weapon-holding sheet twice in one chat: the drawing with the real weapon (a reference,
never imported) and a *rod copy*, the same image with the whole weapon replaced by a straight, flat pure green #00FF00
rod about 3 art px thick, from the weapon's butt to its tip, the last 3 px at the tip end pure cyan #00FFFF, held in
the same hand(s) with the fingers drawn over it. The importer cuts the rod copy. `hero_hw.py` takes this reader for a
render recorded with `marker: rod`; every other render keeps `hero_grip`'s half-rod marker (plan 2.4).

  find(rgb, fg, box, kind, k, name, prior) -> the same dict as hero_grip.find, plus "length" (native px, butt to tip,
      fists included) and "over_body" (share of the rod's visible px lying over the figure: a rod held in front)
  masks(rgb) -> (green, cyan)
  erase(rgb, fg, rod) -> (rgb, filled): rod px with figure on both sides are filled from the sides (the torso behind a
      rod held in front); the rest go to the key colour

How it differs from the half-rod marker:
- The rod may lie over the body (a weapon held in front): that is read, not refused.
- The direction comes from the cyan tip: the tip is the rod end farther from the fists. Cyan at both ends (a known
  ChatGPT slip) takes the end farther from the fists and logs it; no cyan takes the longer side past the fists.
- A fist is a gap along the rod (fingers drawn over it), or, when the rod ends in the hand, one fist half past that end.
- The rod's length is reported: it is the weapon's drawn length, a check against the weapon sprite's.
Points are render px; angles as hero_grip (0 left, 90 up, 180 right, 270 down).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

if str(Path(__file__).resolve().parent.parent) not in sys.path:   # run as a script: make `gen` importable
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_grip as G   # noqa: E402
from gen import hero_grip_hidden as HID   # noqa: E402

GREEN = np.array([0, 255, 0], np.float32)
CYAN = G.CYAN
KEY = np.array([255, 0, 255], np.uint8)
TOL = 90.0              # RGB distance that still reads as a rod colour (a ChatGPT render's green drifts to 20-60)
MIN_PIECE = 1.5         # native px^2
RESIDUAL_MAX = 1.5      # native px: perpendicular RMS about the fitted line (a 3 px rod: about 0.9)
GAP_MIN = 3.0           # native px along the rod: a shorter break is noise (JPEG, a glint, a hair strand)
FIST_MAX = 12.0         # native px: a gap up to this long is a fist (measured 5-11); longer: the rod behind the figure
PAIR_MAX = 32.0         # native px: a two-hand key's one long gap up to this holds both fists (D-HW7)
FIST_HALF = 2.0         # native px
FILL_SPAN = 6           # native px: a rod run across the figure at most this wide is filled from its sides
HUES = ((90.0, 150.0), (150.0, 210.0))   # green, cyan: hero_hw's fringe sweep
BY_PERP = 4.0           # native px: a rod line this close to the known grip (`known`) passes through that fist
PIECE_SPREAD = 2.5      # native px off the rod's line: a piece further off is not part of this rod
OWN_TOUCH = 1.5         # native px: a rod piece this close to the key's own figure is its rod
OWN_DROP = 8.0          # ... a dropped weapon may lie a little apart
STRAY_MAX = 12.0        # native px^2: an off-line piece this big is a second rod (refused), smaller a glint (ignored)


def masks(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    c = rgb.astype(np.float32)
    dg = np.sqrt(((c - GREEN) ** 2).sum(-1))
    dc = np.sqrt(((c - CYAN) ** 2).sum(-1))
    return (dg <= TOL) & (dg < dc), (dc <= TOL) & (dc <= dg)


def _diff(a: float, b: float) -> float:
    return abs(((a - b + 180) % 360) - 180)


def _grow(m: np.ndarray, n: int) -> np.ndarray:
    g = m.copy()
    for _ in range(max(0, n)):
        h = g.copy()
        h[1:] |= g[:-1]
        h[:-1] |= g[1:]
        h[:, 1:] |= g[:, :-1]
        h[:, :-1] |= g[:, 1:]
        g = h
    return g


def find(rgb: np.ndarray, fg: np.ndarray, box, kind: str, k: float, name: str = "key",
         prior: float | None = None, own: np.ndarray | None = None, known=None, hand: np.ndarray | None = None,
         hidden: bool = False, tip: float | None = None) -> dict:
    """Pass RA (RA2): `tip`, the angle the figure's rod was asked to point at, picks the tip's end of a rod that
    shows no cyan (instead of the longer side past the fist).
    Pass RA (gen/hero_grip_hidden.py, a new class's sheets): `hidden` reads a rod piece that comes out from behind
    the figure a little off the line as the same rod's far part; `hand`, the figure's hand-coloured px, finds a fist
    in view farther along the line of a shaft that comes out from behind a painted prop.
    `known` (D-HW42): a point (render px) the fist is known to be by (the sword copy's grip): with more than one
    gap along the rod the gap nearest it is the fist's (a staff passing behind the body), not the butt's.
    `own`: this key's figure mask (rod px left out). A full rod reaches into the next key's box, so with `own` only
    the rod pieces that touch this figure (within OWN_TOUCH native px; OWN_DROP for a dropped weapon) are read, and
    only this figure is body."""
    x0, y0, x1, y1 = (int(v) for v in box)
    inbox = np.zeros(fg.shape, bool)
    if own is None:
        inbox[y0:y1, x0:x1] = True
    else:
        inbox[:] = True       # a rod may reach past its key's box (a lunge's rapier): the figure, not the box, owns it
    gr, cy = masks(rgb)
    gr, cy = gr & inbox, cy & inbox
    min_px = MIN_PIECE * k * k
    pieces = G._pieces(gr | cy, min_px)
    rod = np.zeros(fg.shape, bool)
    for p in pieces:
        rod |= p
    body = fg & ~(gr | cy) & inbox
    if own is not None:
        body = own & ~(gr | cy)
        near = _grow(own, int(math.ceil((OWN_DROP if kind == "drop" else OWN_TOUCH) * k)))
        mine = [p for p in pieces if (p & near).any()]
        if len(mine) < len(pieces):
            rod = np.zeros(fg.shape, bool)
            for p in mine:
                rod |= p
            pieces = mine
    out = {"kind": kind, "marker": rod, "grips": [], "drop": None, "residual": 0.0, "log": [], "length": 0.0,
           "over_body": 0.0}
    if kind == "none":
        if rod.any():
            raise G.GripError(f"{name}: a rod on a key the guide marks 'no weapon'")
        return out
    if not rod.any():
        raise G.GripError(f"{name}: no rod on a '{kind}' key")
    if kind == "guided":
        ys, xs = np.nonzero(rod)
        out["grips"].append({"x": float(xs.mean()), "y": float(ys.mean()), "angle": 0.0, "hand": "n", "guided": True})
        return out
    ys, xs = np.nonzero(rod)
    c, d, rms = G.fit(xs, ys)
    far = np.zeros(fg.shape, bool)
    if len(pieces) > 1:
        # pieces off the main line (a stray glint, a second rod) are dropped: the line is the largest piece's, and a
        # piece is kept when its mean distance from that line is small
        big = max(pieces, key=lambda p: int(p.sum()))
        by, bx = np.nonzero(big)
        bc, bd, _r = G.fit(bx, by)
        keep = np.zeros(fg.shape, bool)
        for p in pieces:
            py, px = np.nonzero(p)
            off = float(np.abs((px - bc[0]) * bd[1] - (py - bc[1]) * bd[0]).mean())
            if off <= PIECE_SPREAD * k:
                keep |= p
            elif hidden and HID.far_part(p, big, body, k):
                # pass RA: the shaft comes out from behind the figure a little off the near part's line: the same rod
                far |= p
                out["log"].append(f"{name}: the rod's far part comes out from behind the figure {off / k:.1f} px off "
                                  f"its line (the near part gives the angle)")
            elif p.sum() >= STRAY_MAX * k * k:
                ys2, xs2 = np.nonzero(p)
                raise G.GripError(f"{name}: a second rod at x {xs2.min()}-{xs2.max()}, y {ys2.min()}-{ys2.max()} "
                                  f"({off / k:.1f} px off the first's line)")
            else:
                out["log"].append(f"{name}: a rod-coloured piece {off / k:.1f} px off the rod's line ignored")
        if not np.array_equal(keep, rod):
            rod = keep | far
            out["marker"] = rod
            ys, xs = np.nonzero(keep)
            c, d, rms = G.fit(xs, ys)
            ys, xs = np.nonzero(rod)
    out["residual"] = round(rms / k, 3)
    if out["residual"] > RESIDUAL_MAX:
        raise G.GripError(f"{name}: the rod px do not lie on one line (residual {out['residual']} px, max "
                          f"{RESIDUAL_MAX}; two rods, or a bent rod)")
    ring = G._ring(rod)
    out["over_body"] = round(float((ring & body).sum()) / max(1, int(ring.sum())), 3)
    out["over_len"] = over_length(rod, body, c, d, rms, k)
    t = (xs - c[0]) * d[0] + (ys - c[1]) * d[1]
    ts = np.sort(t)
    gaps = [(ts[i], ts[i + 1]) for i in np.nonzero(np.diff(ts) > GAP_MIN * k)[0]]
    is_tip = cy[ys, xs]
    out["length"] = round(float(ts[-1] - ts[0]) / k, 1)
    if kind == "drop":
        if gaps:
            raise G.GripError(f"{name}: a 'drop' rod with a gap (a fist on a dropped weapon?)")
        if is_tip.any():
            if t[is_tip].mean() < t.mean():
                d = -d
        else:
            out["log"].append(f"{name}: drop rod with no tip; direction as fitted")
        out["drop"] = {"x": float(c[0]), "y": float(c[1]), "angle": G.angle_of(d), "length": out["length"]}
        return out
    want = 2 if kind == "two_hand" else 1
    # the tip side before the fists, when the cyan lies on one half of the rod only (+1: the high-t end)
    mid = (float(ts[0]) + float(ts[-1])) / 2
    tip_pre = None
    if is_tip.any():
        tt = t[is_tip]
        if (tt >= mid).all():
            tip_pre = 1
        elif (tt < mid).all():
            tip_pre = -1
    fist_gaps = [(a, b) for a, b in gaps if (b - a) <= FIST_MAX * k]
    for a, b in gaps:
        if (b - a) > FIST_MAX * k:
            out["log"].append(f"{name}: the rod passes behind the figure for {(b - a) / k:.1f} px")
    out["behind"] = round(float(sum(b - a for a, b in gaps if (b - a) > FIST_MAX * k)) / k, 1)

    def butt_first(gs):
        if tip_pre is None:
            return sorted(gs, key=lambda g: g[1] - g[0])      # unknown tip: the shortest gaps first
        return sorted(gs, key=lambda g: tip_pre * (g[0] + g[1]))   # nearest the butt first
    tn = None if known is None else float((known[0] - c[0]) * d[0] + (known[1] - c[1]) * d[1])
    perp = None if known is None else abs(float((known[0] - c[0]) * d[1] - (known[1] - c[1]) * d[0]))
    if tn is not None and want == 1 and gaps:
        # D-HW42: the fist is by `known`: the gap it lies in or nearest; a fist-sized gap's middle, else (a fist drawn
        # against the body joins the body's gap) `known` itself, kept inside that gap
        far = lambda g: 0.0 if g[0] <= tn <= g[1] else min(abs(g[0] - tn), abs(g[1] - tn))   # noqa: E731
        a, b = min(gaps, key=far)
        if far((a, b)) > FIST_MAX * k and perp <= BY_PERP * k and ts[0] <= tn <= ts[-1]:
            # every gap is far from the known grip and the rod's line runs through it: the rod is drawn over the fist
            fists = [tn]
            out["log"].append(f"{name}: no gap by the known grip ({far((a, b)) / k:.1f} px to the nearest); the rod "
                              f"is drawn over the fist")
        elif (b - a) <= FIST_MAX * k:
            fists = [(a + b) / 2]
        else:
            h = FIST_HALF * k
            fists = [float(min(max(tn, a + h), b - h))]
            out["log"].append(f"{name}: the fist is in the {(b - a) / k:.1f} px gap by the known grip")
        if len(gaps) > 1:
            out["log"].append(f"{name}: {len(gaps)} gaps along the rod; the one by the known grip taken")
    elif tn is not None and want == 1 and perp <= BY_PERP * k and ts[0] - PAIR_MAX * k <= tn <= ts[-1] + PAIR_MAX * k:
        # no gap, and the rod's line runs through the known grip: the rod is drawn over the fist, or runs on from
        # it behind the figure; the fist is the known grip on the line
        fists = [tn]
        out["log"].append(f"{name}: no gap along the rod; its line passes {perp / k:.1f} px from the known grip, "
                          f"which is the fist")
    else:
        fists = [(a + b) / 2 for a, b in butt_first(fist_gaps)[:want]]
        if want == 1 and not fists and hand is not None:
            # pass RA: no fist along the visible rod: the fist in view farther along its line (behind a painted prop)
            cuts = [float(ts[0])] + [float(v) for g in gaps for v in g] + [float(ts[-1])]
            hf = HID.hidden_fist(hand, body, c, d, list(zip(cuts[::2], cuts[1::2])), k)
            if hf:
                fists = [hf[0]]
                out["hidden_fist"] = True
                out["behind"] = round(out["behind"] + hf[1], 1)
                out["log"].append(f"{name}: the visible rod does not end in the fist; the fist is {hf[1]} px farther "
                                  f"along its line, the shaft between hidden behind the figure")
    if tn is None and len(fist_gaps) > want:
        out["log"].append(f"{name}: {len(fist_gaps)} fist-sized gaps along the rod; "
                          f"{'the nearest the butt' if tip_pre else 'the shortest'} taken")
    if want == 2 and not fists:
        pair = [(a, b) for a, b in gaps if FIST_MAX * k < (b - a) <= PAIR_MAX * k]
        if pair:
            a, b = butt_first(pair)[0]
            fists = [a + (b - a) / 4, b - (b - a) / 4]     # D-HW7: stacked fists in one gap
    elif want == 2 and len(fists) == 1 and len(fist_gaps) == 1 and len(gaps) == 1:
        a, b = fist_gaps[0]
        if (b - a) > FIST_MAX * k / 2:
            fists = [a + (b - a) / 4, b - (b - a) / 4]     # D-HW7: two stacked fists in one fist-sized gap
    ends = [float(ts[0]), float(ts[-1])]
    if out.get("hidden_fist"):       # the rod runs on, hidden, to the fist: its extent and length reach it
        ends = [min(ends[0], fists[0] - FIST_HALF * k), max(ends[1], fists[0] + FIST_HALF * k)]
        out["length"] = round((ends[1] - ends[0]) / k, 1)
    while len(fists) < want:
        # the rod ends in the hand: the fist is one fist half past the end that runs on into the figure
        cand = [0, 1]
        if fists:
            cand = [int(np.argmax([min(abs(e - f) for f in fists) for e in ends]))]
        on = {i: G._body_on_line(body, c, d, ends[i], -1.0 if i == 0 else 1.0, k) for i in cand}
        near = {i: G._body_near(body, *(c + ends[i] * d), r=1.5 * k) for i in cand}
        if fists and max(on.values()) == 0:
            # the other end does not run on into a hand (it may only brush the figure: a haft's head by a boot)
            if fists:
                inner = fists[0] + (FIST_HALF * 2 * k if fists[0] > t.mean() else -FIST_HALF * 2 * k)
                fists.append(inner)      # D-HW7: the second fist one fist width further in
                continue
        if max(near.values()) == 0 and max(on.values()) == 0:
            raise G.GripError(f"{name}: the rod does not touch the figure (no fist at either end)")
        pick = max(cand, key=lambda i: (on[i], near[i]))
        butt = 0 if tip_pre == 1 else 1
        if hidden and tip_pre is not None and not fists and butt in cand and pick != butt and (on[butt] or near[butt]):
            # pass RA3: the rod's cyan tip is at the picked end (it lies over a leg): the fist is at the other, the
            # butt, which touches the figure too
            pick = butt
            out["log"].append(f"{name}: the rod's tip end lies on the figure; the fist is at its butt end")
        fists.append(ends[pick] + (FIST_HALF * k if pick == 1 else -FIST_HALF * k))
    fists.sort()
    fm = float(np.mean(fists))
    # the tip: the cyan end farther from the fists; else the longer side past them
    tip_side = None
    if is_tip.any():
        tt = t[is_tip]
        neg, pos = tt[tt < fm], tt[tt >= fm]
        reach = {-1: float(fm - neg.min()) if neg.size else -1.0, 1: float(pos.max() - fm) if pos.size else -1.0}
        if neg.size and pos.size:
            out["log"].append(f"{name}: cyan at both ends of the rod; the tip is the end farther from the fist")
        tip_side = max(reach, key=lambda s: reach[s])
    elif tip is not None:
        tip_side = 1 if _diff(G.angle_of(d), tip) <= 90.0 else -1
        out["log"].append(f"{name}: no cyan tip; the tip is the end nearer the asked {tip:.0f} deg")
    else:
        tip_side = 1 if (ends[1] - fm) >= (fm - ends[0]) else -1
        out["log"].append(f"{name}: no cyan tip; the tip is the longer side past the fist")
    if tip_side < 0:
        d, t = -d, -t
        fists = sorted(-f for f in fists)
        ends = [-ends[1], -ends[0]]
    ang = G.angle_of(d)
    if prior is not None and _diff(ang, prior) > 135:
        out["log"].append(f"{name}: rod angle {ang:.0f} is opposite the brief's {prior:.0f} (tip read as drawn)")
    if kind == "back" and out["over_body"] > G.INSIDE_SHARE:
        out["log"].append(f"{name}: a 'back' key whose rod lies over the body ({out['over_body']:.0%}): held in front?")
    for i, f in enumerate(fists):
        p = c + f * d
        out["grips"].append({"x": float(p[0]), "y": float(p[1]), "angle": round(ang, 2), "hand": "n" if i == 0 else "f"})
    out["ring_body"] = int((ring & body).sum())
    out["gaps"] = len(gaps)
    # the near fist's place along the rod, butt 0 .. tip 1 (D-HW42: a staff held mid-shaft)
    out["frac"] = round(float(min(1.0, max(0.0, (fists[0] - ends[0]) / max(1e-6, ends[1] - ends[0])))), 3)
    return out


def over_length(rod: np.ndarray, body: np.ndarray, c, d, rms: float, k: float) -> float:
    """Pass RA: the native px of the rod's length drawn OVER the figure: rod px with figure px on both sides across
    the rod (a rod that only touches the figure, ends in a fist or passes behind it has none)."""
    ys, xs = np.nonzero(rod)
    th = max(1.0, rms * 12 ** 0.5)                    # the rod's thickness from its spread about the line
    off = th / 2 + max(2.0, 0.6 * k)
    H, W = rod.shape
    both = np.ones(len(xs), bool)
    for sg in (-1.0, 1.0):
        px = np.rint(xs + sg * off * d[1]).astype(int)
        py = np.rint(ys - sg * off * d[0]).astype(int)
        ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
        hit = np.zeros(len(xs), bool)
        hit[ok] = body[py[ok], px[ok]]
        both &= hit
    return round(float(both.sum()) / th / k, 1)


def erase(rgb: np.ndarray, fg: np.ndarray, rod: np.ndarray, k: float) -> tuple[np.ndarray, np.ndarray]:
    """(rgb with the rod gone, filled mask). A rod px whose shortest crossing of the rod (along x, y or a diagonal,
    at most FILL_SPAN native px) has figure at both ends takes one end's colour (equal, else the darker): the figure
    behind a rod held in front. Every other rod px becomes the key colour (background)."""
    out = rgb.copy()
    body = fg & ~rod
    H, W = rod.shape
    filled = np.zeros_like(rod)
    lim = int(math.ceil(FILL_SPAN * k)) + 1
    ys, xs = np.nonzero(rod)
    n = len(ys)
    # every rod px at once (a per-px walk took seconds a render): per direction, the first non-rod px each way
    best = np.full(n, 2 * lim, np.int64)           # the shortest crossing so far (the first direction wins a tie)
    ends = np.zeros((2, 2, n), np.int64)           # [end, y / x] of that crossing
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        dist = np.zeros((2, n), np.int64)          # 0: no end this way (the canvas edge, or rod past the span)
        for i, sg in enumerate((-1, 1)):
            live = np.arange(n)
            for s in range(1, lim):
                if not len(live):
                    break
                yy, xx = ys[live] + sg * dy * s, xs[live] + sg * dx * s
                inside = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
                on = np.zeros(len(live), bool)
                on[inside] = rod[yy[inside], xx[inside]]
                dist[i, live[inside & ~on]] = s
                live = live[on]
        span = dist[0] + dist[1]
        take = (dist[0] > 0) & (dist[1] > 0) & (span < best)
        best[take] = span[take]
        for i, sg in enumerate((-1, 1)):
            ends[i, 0, take] = ys[take] + sg * dy * dist[i, take]
            ends[i, 1, take] = xs[take] + sg * dx * dist[i, take]
    got = best < 2 * lim
    (ay, ax), (by, bx) = ends[0], ends[1]
    got[got] = body[ay[got], ax[got]] & body[by[got], bx[got]]
    ca, cb = rgb[ay[got], ax[got]].astype(int), rgb[by[got], bx[got]].astype(int)
    use_a = (np.abs(ca - cb).sum(axis=1) < 24) | (ca.sum(axis=1) <= cb.sum(axis=1))
    out[ys[got], xs[got]] = np.where(use_a[:, None], ca, cb)
    filled[ys[got], xs[got]] = True
    out[rod & ~filled] = KEY
    return out, filled


# ---- selftest ----------------------------------------------------------------------------------------------------
def selftest() -> list[str]:
    fails = []
    k = 4
    box = (0, 0, 320, 320)
    BODY, TORSO = (90, 60, 40), (120, 130, 140)
    Gc, Cc = (0, 255, 0), (0, 255, 255)

    def expect(cond, what):
        if not cond:
            fails.append(what)

    def rod(rgb, x, y, ang, a, b, tip=True, th=3):
        G._rod(rgb, x, y, ang, a, b, Gc, th * k)
        if tip:
            G._rod(rgb, x, y, ang, b - 3 * k, b, Cc, th * k)

    fx, fy = 160, 160
    for i in range(32):
        ang = i * 11.25
        # a sword: a 3 px butt past the fist, the fist drawn over the rod, the tip 30 px out
        rgb = G._canvas(k)
        rod(rgb, fx, fy, ang + 180, -30 * k, 3 * k, tip=False)
        rod(rgb, fx, fy, ang, 26 * k, 30 * k)
        G._disc(rgb, fx, fy, 3 * k, BODY)
        g = find(rgb, G._fg(rgb), box, "front", k, f"sword{ang}")
        a = g["grips"][0]["angle"]
        expect(_diff(a, ang) < 2.0, f"sword at {ang}: angle {a}")
        expect(abs(g["grips"][0]["x"] - fx) < k and abs(g["grips"][0]["y"] - fy) < k, f"sword at {ang}: point")
        expect(abs(g["length"] - 33) < 3, f"sword at {ang}: length {g['length']}")
        # the rod ends in the hand (no butt): the fist is half a fist past the rod's end
        rgb = G._canvas(k)
        rod(rgb, fx, fy, ang, 3 * k, 30 * k)
        G._disc(rgb, fx, fy, 3 * k, BODY)
        g = find(rgb, G._fg(rgb), box, "front", k, f"end{ang}")
        expect(_diff(g["grips"][0]["angle"], ang) < 2.0, f"rod ending in the fist at {ang}: angle")
        expect(math.hypot(g["grips"][0]["x"] - fx, g["grips"][0]["y"] - fy) < 2 * k, f"rod ending in the fist at {ang}: point")
    # no tip: the longer side is the blade
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 0, -4 * k, 30 * k, tip=False)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    g = find(rgb, G._fg(rgb), box, "front", k, "notip")
    expect(_diff(g["grips"][0]["angle"], 0) < 2, "no tip: the longer side")
    # cyan at both ends: the end farther from the fist is the tip
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 90, -8 * k, 30 * k)
    G._rod(rgb, fx, fy, 90, -8 * k, -5 * k, Cc, 3 * k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    g = find(rgb, G._fg(rgb), box, "front", k, "twotips")
    expect(_diff(g["grips"][0]["angle"], 90) < 2, "two cyan ends: the farther is the tip")
    expect(any("both ends" in s for s in g["log"]), "two cyan ends: logged")
    # a two-handed haft: two fists along one rod, the near hand nearer the butt
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 45, -14 * k, 30 * k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    q = np.array([-math.cos(math.radians(45)), -math.sin(math.radians(45))])
    sx, sy = fx + q[0] * 10 * k, fy + q[1] * 10 * k
    G._disc(rgb, sx, sy, 3 * k, BODY)
    g = find(rgb, G._fg(rgb), box, "two_hand", k, "haft")
    expect(len(g["grips"]) == 2, "two-hand: two grips")
    if len(g["grips"]) == 2:
        expect(math.hypot(g["grips"][0]["x"] - fx, g["grips"][0]["y"] - fy) < 1.5 * k, "two-hand: butt fist")
        expect(math.hypot(g["grips"][1]["x"] - sx, g["grips"][1]["y"] - sy) < 1.5 * k, "two-hand: head fist")
    # a two-handed haft ending in stacked fists, its head end brushing a boot: the second fist is in the hand
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 225, 3 * k, 30 * k)
    G._disc(rgb, fx, fy, 4 * k, BODY)
    q = np.array([-math.cos(math.radians(225)), -math.sin(math.radians(225))])
    G._disc(rgb, fx + q[0] * 33 * k, fy + q[1] * 33 * k + 4 * k, 2 * k, BODY)   # a boot by the head
    g = find(rgb, G._fg(rgb), box, "two_hand", k, "stacked")
    expect(len(g["grips"]) == 2 and all(math.hypot(p["x"] - fx, p["y"] - fy) < 6 * k for p in g["grips"]),
           f"stacked two-hand by a boot: {[(round(p['x']), round(p['y'])) for p in g['grips']]}")
    # a rod held in front of the torso: read (not refused), over_body reported, and the erase fills the torso
    rgb = G._canvas(k)
    rgb[100:260, 20:220] = TORSO
    rod(rgb, 150, 200, 20, -4 * k, 28 * k)
    G._disc(rgb, 150, 200, 3 * k, BODY)
    fg = G._fg(rgb)
    g = find(rgb, fg, box, "front", k, "front")
    expect(g["over_body"] > 0.5, f"rod over the torso: over_body {g['over_body']}")
    clean, filled = erase(rgb, fg, g["marker"], k)
    inside = g["marker"].copy()
    inside[:, :] &= False
    inside[104:256, 24:216] = g["marker"][104:256, 24:216]
    yy, xx = np.mgrid[:320, :320]
    inside &= (xx - 150) ** 2 + (yy - 200) ** 2 > (5 * k) ** 2     # the fist's own px fill with the fist
    expect(filled[inside].mean() > 0.9, f"erase over the torso: {filled[inside].mean():.2f} filled")
    expect((clean[inside] == np.array(TORSO, np.uint8)).all(-1).mean() > 0.9, "erase over the torso: torso colour")
    gr, cy = masks(clean)
    expect(not (gr | cy).any(), "erase: no rod colour left")
    # the rod over background becomes background
    out_bg = g["marker"] & ~fg[:, :].copy()
    out_bg[104:256, 24:216] = False
    expect((clean[out_bg & g["marker"]] == KEY).all(), "erase: rod over background -> key colour")
    # a stray rod-coloured speck far off the line is ignored
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 0, -3 * k, 30 * k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    rgb[40:52, 40:52] = Gc
    g = find(rgb, G._fg(rgb), box, "front", k, "speck")
    expect(_diff(g["grips"][0]["angle"], 0) < 2, "speck off the line: ignored")
    # failures: no rod, a rod on a 'none' key, a rod off the figure, two crossing rods
    rgb = G._canvas(k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    for kind, what in (("front", "no rod"),):
        try:
            find(rgb, G._fg(rgb), box, kind, k, what)
            fails.append(f"{what}: no failure")
        except G.GripError:
            pass
    rod(rgb, fx, fy, 0, 4 * k, 20 * k)
    try:
        find(rgb, G._fg(rgb), box, "none", k, "none")
        fails.append("rod on a 'none' key: no failure")
    except G.GripError:
        pass
    rgb = G._canvas(k)
    rod(rgb, 60, 60, 0, 0, 20 * k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    try:
        find(rgb, G._fg(rgb), box, "front", k, "off")
        fails.append("rod off the figure: no failure")
    except G.GripError:
        pass
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 0, -20 * k, 20 * k)
    rod(rgb, fx, fy, 90, -20 * k, 20 * k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    try:
        find(rgb, G._fg(rgb), box, "front", k, "cross")
        fails.append("two crossing rods: no failure")
    except G.GripError:
        pass
    # a neighbour's rod reaching into the box is not read when the key's own figure is given
    rgb = G._canvas(k)
    rod(rgb, fx, fy, 0, -3 * k, 20 * k)
    G._disc(rgb, fx, fy, 3 * k, BODY)
    rod(rgb, 300, 60, 135, 0, 25 * k)              # someone else's rod, off this figure
    fg = G._fg(rgb)
    yy, xx = np.mgrid[:320, :320]
    own = ((xx - fx) ** 2 + (yy - fy) ** 2 <= (3 * k) ** 2)
    g = find(rgb, fg, box, "front", k, "neighbour", own=own)
    expect(_diff(g["grips"][0]["angle"], 0) < 2 and g["length"] < 26, "a neighbour's rod read with own")
    # a drop: no gap, the tip gives the direction
    rgb = G._canvas(k)
    rod(rgb, fx, 280, 180, -15 * k, 15 * k)
    g = find(rgb, G._fg(rgb), box, "drop", k, "drop")
    expect(g["drop"] is not None and _diff(g["drop"]["angle"], 180) < 2, "drop: direction from the tip")
    return fails + HID.selftest()     # pass RA: a rod partly hidden behind the figure


if __name__ == "__main__":
    f = selftest()
    print("\n".join(f) or "hero_grip_rod selftest: OK")
    sys.exit(1 if f else 0)
