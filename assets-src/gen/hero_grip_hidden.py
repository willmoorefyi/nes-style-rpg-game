"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 6; R5: a painted shield): a rod partly hidden behind the figure.

A new class may carry a painted prop (the legionnaire's shield) the rod's shaft passes behind. hero_grip_rod reads
the rod from its visible px; this module holds the two cases its one-straight-piece rules do not cover:

  far_part     the shaft comes out again on the far side of the figure a few px off the near part's line (the model
               redraws it by eye). Such a piece is the same rod, not a second one: parallel to the near part, within
               HIDDEN_SPREAD native px of its line, and parted from it by a stretch of figure longer than a fist. It
               is left out of the line fit (the near part, the one in the hand, gives the angle) and counted in the
               rod's extent (its length, the fist's place along it).
  hidden_fist  the visible shaft does not end in the fist: it comes out from behind the prop, and the fist is in view
               farther along its line (the card's rule: the fist is always drawn in full view, the shaft behind the
               shield is simply hidden, the tip in view). With the class's hand colours (`hand`: the figure's
               hand-coloured px) the fist is the nearest hand-coloured run on the visible shaft's line that is joined
               to the visible rod through figure px only.

  python3 -I assets-src/gen/hero_grip_hidden.py        # selftest (also run by hero_grip_rod's)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_grip as G   # noqa: E402

HIDDEN_SPREAD = 6.0   # native px off the near part's line a far part may come out
HIDDEN_DEG = 12.0     # ... and off its direction
HIDDEN_GAP = 12.0     # native px (hero_grip_rod.FIST_MAX): a shorter parting is a fist, not the figure
COVER = 0.6           # the share of the hidden stretch that must lie over the figure
HAND_PERP = 2.5       # native px off the line a hand px may sit
HAND_RUN = 2.0        # native px along the line: a shorter hand-coloured run is no fist
HAND_ADJ = 3.0        # native px: a hand run this close to a visible end is the fist the rod ends in (the old rule)
REACH = 40.0          # native px past the visible rod the fist is looked for
FIST_HALF = 2.0
FIST_DISC = 2.5       # native px: the disc round a hidden fist that must be hand-coloured ...
FIST_FILL = 0.6       # ... for this share (a fist is a blob; a painted line of a hand colour is not)


def _covered(body: np.ndarray, c, d, a: float, b: float) -> float:
    """The share of the line's px between t = a and b that lie over the figure."""
    ts = np.arange(min(a, b), max(a, b), 1.0)
    if not len(ts):
        return 1.0
    xs = np.rint(c[0] + ts * d[0]).astype(int)
    ys = np.rint(c[1] + ts * d[1]).astype(int)
    ok = (xs >= 0) & (xs < body.shape[1]) & (ys >= 0) & (ys < body.shape[0])
    hit = np.zeros(len(ts), bool)
    hit[ok] = body[ys[ok], xs[ok]]
    return float(hit.mean())


def far_part(p: np.ndarray, near: np.ndarray, body: np.ndarray, k: float) -> bool:
    """Whether rod piece `p`, off the line of the largest piece `near`, is that rod's far part (module doc)."""
    ny, nx = np.nonzero(near)
    c, d, _ = G.fit(nx, ny)
    py, px = np.nonzero(p)
    pc, pd, _ = G.fit(px, py)
    off = float(np.abs((px - c[0]) * d[1] - (py - c[1]) * d[0]).mean())
    turn = math.degrees(math.acos(min(1.0, abs(float(pd[0] * d[0] + pd[1] * d[1])))))
    tn = (nx - c[0]) * d[0] + (ny - c[1]) * d[1]
    tp = (px - c[0]) * d[0] + (py - c[1]) * d[1]
    a, b = (tn.max(), tp.min()) if tp.min() > tn.max() else (tp.max(), tn.min())
    if b - a <= HIDDEN_GAP * k:              # overlapping, or parted by a fist only
        return False
    return off <= HIDDEN_SPREAD * k and turn <= HIDDEN_DEG and _covered(body | near | p, c, d, a, b) >= COVER


def _filled(m: np.ndarray, x: float, y: float, r: float) -> float:
    """The share of the disc of radius `r` round (x, y) that `m` fills."""
    h, w = m.shape
    y0, y1, x0, x1 = max(0, int(y - r)), min(h, int(y + r) + 1), max(0, int(x - r)), min(w, int(x + r) + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    disc = (xx - x) ** 2 + (yy - y) ** 2 <= r * r
    return float(m[y0:y1, x0:x1][disc].mean()) if disc.any() else 0.0


def hidden_fist(hand: np.ndarray, body: np.ndarray, c, d, segs: list[tuple[float, float]], k: float):
    """(the fist's t along the line, the hidden native px between it and the visible rod) or None: the nearest
    hand-coloured run on the line, off every visible segment `segs` [(t0, t1)], joined to one through figure px.
    None as well when a hand run adjoins a visible end (the rod ends in that hand: hero_grip_rod's own rule)."""
    ys, xs = np.nonzero(hand)
    if not len(xs):
        return None
    t = (xs - c[0]) * d[0] + (ys - c[1]) * d[1]
    perp = np.abs((xs - c[0]) * d[1] - (ys - c[1]) * d[0])
    lo, hi = segs[0][0] - REACH * k, segs[-1][1] + REACH * k
    sel = (perp <= HAND_PERP * k) & (t >= lo) & (t <= hi)
    for s0, s1 in segs:
        sel &= ~((t >= s0) & (t <= s1))
    if not sel.any():
        return None
    occ = np.zeros(int(hi - lo) + 2, bool)
    occ[(t[sel] - lo).astype(int)] = True
    runs, start = [], None
    for i, v in enumerate(np.append(occ, False)):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= HAND_RUN * k:
                runs.append((start + lo, i + lo))
            start = None
    ends = [e for s in segs for e in s]
    best = None
    for r0, r1 in runs:
        e = min(ends, key=lambda v: min(abs(v - r0), abs(v - r1)))
        near = r0 if abs(e - r0) <= abs(e - r1) else r1
        dist = abs(e - near)
        if dist <= HAND_ADJ * k:
            return None
        if _covered(body, c, d, e, near) < COVER:
            continue
        f = near + math.copysign(min(FIST_HALF * k, (r1 - r0) / 2), (r0 + r1) / 2 - near)
        if _filled(hand, c[0] + d[0] * f, c[1] + d[1] * f, FIST_DISC * k) < FIST_FILL:
            continue        # strokes of a hand colour (a shield's painted laurel, a gold trim), not a fist
        if best is None or dist < best[1]:
            best = (float(f), dist)
    return (best[0], round(best[1] / k, 1)) if best else None


def selftest() -> list[str]:
    from gen import hero_grip_rod as GR
    fails = []
    k = 4
    box = (0, 0, 320, 320)
    SKIN, SHIELD = (240, 180, 140), (160, 40, 30)
    Gc, Cc = (0, 255, 0), (0, 255, 255)

    def scene(fist_x: int, rod_from: int, far: tuple | None = None):
        """A shield block at x 120-200, a rod along y 160 with its tip at x 40, visible from the tip to `rod_from`,
        the fist a skin disc at `fist_x`; `far`: (x0, x1, dy) a far part coming out past the shield."""
        rgb = G._canvas(k)
        G._rod(rgb, 0, 160, 180, 40, rod_from, Gc, 3 * k)
        G._rod(rgb, 0, 160, 180, 40, 40 + 3 * k, Cc, 3 * k)
        if far:
            G._rod(rgb, 0, 160 + far[2], 180, far[0], far[1], Gc, 3 * k)
        rgb[100:230, 120:200] = SHIELD
        G._disc(rgb, fist_x, 160, 3 * k, SKIN)
        fg = G._fg(rgb)
        gr, cy = GR.masks(rgb)
        own = fg & ~(gr | cy)
        hand = own & (rgb == np.array(SKIN, np.uint8)).all(-1)
        return rgb, fg, own, hand
    # the fist beyond the shield: without hand colours the old rule puts it at the shield's edge; with them, on the fist
    rgb, fg, own, hand = scene(216, 120)
    old = GR.find(rgb, fg, box, "front", k, "edge", own=own)["grips"][0]
    new = GR.find(rgb, fg, box, "front", k, "hidden", own=own, hand=hand)
    if abs(old["x"] - 124) > 6:
        fails.append(f"hidden: without hand colours the fist is at the shield's edge ({old['x']:.0f})")
    g = new["grips"][0]
    if abs(g["x"] - 210) > 8 or GR._diff(g["angle"], 0) > 2 or not new.get("hidden_fist"):
        fails.append(f"hidden: the fist beyond the shield ({g['x']:.0f}, {g['angle']}, {new.get('hidden_fist')})")
    if not 38 <= new["length"] <= 48:
        fails.append(f"hidden: the rod's length reaches the fist ({new['length']})")
    # a painted line of a hand colour on the shield (a laurel) is no fist: the rod ends where it is seen to
    rgb, fg, own, hand = scene(216, 120)
    rgb[100:230, 196:240] = SHIELD                    # the shield over the far fist ...
    rgb[158:162, 150:170] = SKIN                      # ... and a 1 px (native) stroke of the skin's colour on it
    fg = G._fg(rgb)
    gr, cy = GR.masks(rgb)
    own = fg & ~(gr | cy)
    lau = GR.find(rgb, fg, box, "front", k, "laurel", own=own, hand=own & (rgb == np.array(SKIN, np.uint8)).all(-1))
    if lau.get("hidden_fist") or abs(lau["grips"][0]["x"] - 124) > 6:
        fails.append(f"hidden: a painted stroke read as the fist ({lau['grips'][0]['x']:.0f}, {lau.get('hidden_fist')})")
    # the rod ends in a fist in view at the shield's near edge: the old rule stands with or without hand colours
    rgb, fg, own, hand = scene(112, 100)
    a = GR.find(rgb, fg, box, "front", k, "adj", own=own)["grips"][0]
    b = GR.find(rgb, fg, box, "front", k, "adj", own=own, hand=hand)
    if abs(a["x"] - b["grips"][0]["x"]) > 0.01 or b.get("hidden_fist"):
        fails.append("hidden: a rod ending in a fist in view must read as before")
    # a far part 4 px off the line past the shield: one rod (the near part's angle, the whole extent), not two
    rgb, fg, own, hand = scene(112, 100, far=(200, 260, 4 * k))
    try:
        g = GR.find(rgb, fg, box, "front", k, "far", own=own, known=(112, 160), hidden=True)
        if GR._diff(g["grips"][0]["angle"], 0) > 2 or abs(g["grips"][0]["x"] - 112) > 8 or g["length"] < 50 or g["behind"] < 15:
            fails.append(f"far part: {g['grips'][0]}, length {g['length']}, behind {g.get('behind')}")
    except G.GripError as e:
        fails.append(f"far part refused: {e}")
    # a second rod crossing the first is still refused; so is a parallel one with background between
    rgb, fg, own, hand = scene(112, 100)
    G._rod(rgb, 0, 160 + 4 * k, 180, 230, 290, Gc, 3 * k)
    rgb[100:230, 120:200] = (255, 0, 255)
    G._disc(rgb, 112, 160, 3 * k, SKIN)
    G._disc(rgb, 296, 160 + 4 * k, 3 * k, SKIN)       # the second rod is in the figure's other hand
    fg = G._fg(rgb)
    gr, cy = GR.masks(rgb)
    try:
        GR.find(rgb, fg, box, "front", k, "two", own=fg & ~(gr | cy), known=(112, 160), hidden=True)
        fails.append("far part: a parallel rod with background between must be refused")
    except G.GripError:
        pass
    return fails


if __name__ == "__main__":
    f = selftest()
    print("\n".join(f) or "hero_grip_hidden selftest: OK")
    sys.exit(1 if f else 0)
