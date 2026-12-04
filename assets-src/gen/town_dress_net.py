"""Pass TDN (user ruling 2026-12-04): the fishing net of Onrac's net-drying frame, drawn in code.

The frame (two driftwood posts, a crossbar with cork floats, a net bundle at a post's foot) is a Stable Image Ultra
render cut by gen/town_dress_cut.py like every TD prop; the net itself is drawn here, offline and deterministically,
on the frame's native 48-px-per-cell art, because a pixelized render never keeps a readable mesh:

  1. `erase`: rectangles of the cut cleared to transparent (whatever the render drew between the posts, the ground
     shadow), then `mend`: post columns the erase left ragged re-filled by repeating a clean run of the same columns;
  2. the curtain: a 1-px diamond grid of pitch `pitch` hung from a head rope under the crossbar (`top`; dipping 1 px between
     ties `ties` px apart), from column
     `x0` to `x1`, a few px behind each post), bowing down by `sag` px at the middle (a parabola, the catenary's shape
     at this sag, growing with depth so the head rope stays straight), its foot `depth` rows down with a ragged edge
     (each diamond column ends up to `ragged` px short or long, drawn from a seeded generator);
  3. colours (each one of the frame's own palette, checked): the '/' strands face the top-left light and take
     `light`, the '\\' strands and the head rope `cord`, the knots and the lowest cord px of each column `dark`;
  4. the net is drawn only where the frame is transparent, so the posts, the crossbar, the floats and the bundle stay
     in front of it and the ground shows through every hole (binary alpha);
  5. stray cord specks (8-connected runs of under `min_run` px left by the ragged cut) are dropped, then the art is
     moved down so its lowest px sits on the cell's bottom row (every TD prop is bottom aligned).

No randomness but numpy's PCG64 under a fixed seed, integers only in the output: the cutter's --check rebuilds it
byte for byte.
"""
from __future__ import annotations

import numpy as np
from PIL import Image


def _palette(a: np.ndarray) -> set[tuple[int, int, int]]:
    return {tuple(int(v) for v in c) for c in a[a[..., 3] > 0][:, :3]}


def _components(mask: np.ndarray) -> list[list[tuple[int, int]]]:
    """8-connected components of a small boolean mask (an explicit stack; no scipy)."""
    seen = np.zeros_like(mask)
    out = []
    H, W = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, comp = [(int(y0), int(x0))], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        out.append(comp)
    return out


def _line(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    """Bresenham's line, both ends included (a 1-px 8-connected strand)."""
    pts, dx, dy = [], abs(x1 - x0), -abs(y1 - y0)
    sx, sy, err = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1), abs(x1 - x0) - abs(y1 - y0)
    while True:
        pts.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def mesh(w: int, h: int, net: dict) -> np.ndarray:
    """The curtain alone: an (h, w) int8 array, 0 empty, 1 cord, 2 light, 3 dark (the foot).

    The knots sit on a diamond lattice, `pitch` = (width, height) of a mesh cell in px: knot (i, j) at
    x0 + i * pw + (pw / 2 if j is odd), top + j * ph / 2, then moved down by the bow; each knot is joined to its two
    neighbours in the next row by a Bresenham strand, so every strand stays 1 px wide and connected however the
    lattice is bent. Strands running down-left ('/', facing the top-left light) take `light`."""
    pw, ph = net["pitch"] if isinstance(net["pitch"], (list, tuple)) else (net["pitch"], net["pitch"])
    x0, x1, top = net["x0"], net["x1"], net["top"]
    depth, sag, ragged = net["depth"], net.get("sag", 0), net.get("ragged", 0)
    ties = net.get("ties", 0)                           # the head rope dips 1 px between ties this far apart
    rng = np.random.default_rng(net.get("seed", 0))
    cx, hw = (x0 + x1) / 2, max(1.0, (x1 - x0) / 2)

    def bow(x: float) -> float:                         # the parabola: 0 at the posts, sag at the middle
        t = min(1.0, abs(x - cx) / hw)
        return sag * (1.0 - t * t)

    rows = (2 * depth) // ph                            # knot rows below the head rope
    ncol = (x1 - x0) // pw + 2
    # the ragged foot: per lattice column, how many knot rows it keeps (whole ints)
    keep = [rows - int(v) for v in rng.integers(0, ragged + 1, ncol + 1)] if ragged else [rows] * (ncol + 1)

    def knot(i: int, j: int) -> tuple[int, int]:
        x = x0 + i * pw + (pw // 2 if j % 2 else 0)
        y = top + 1 + (j * ph) // 2
        return x, int(round(y + bow(x) * (y - top) / depth))

    out = np.zeros((h, w), np.int8)
    for j in range(rows):
        for i in range(-1, ncol + 1):
            xa, ya = knot(i, j)
            # the next row's neighbours: an odd row is shifted half a cell right
            nb = (knot(i, j + 1), knot(i - 1, j + 1)) if j % 2 == 0 else (knot(i + 1, j + 1), knot(i, j + 1))
            for (xb, yb) in nb:
                col = min(max((min(xa, xb) - x0) // pw, 0), ncol)
                if j + 1 > keep[col]:
                    continue                            # this column's net is torn short here
                kind = 1 if xb > xa else 2              # '\\' down-right: cord; '/' down-left: light
                for x, y in _line(xa, ya, xb, yb):
                    if x0 <= x <= x1 and 0 <= y < h:
                        out[y, x] = out[y, x] or kind     # the first strand drawn keeps a shared px
    for x in range(x0, x1 + 1):                          # the foot: each column's lowest cord px is the darkest
        ys = np.nonzero(out[:, x])[0]
        if len(ys):
            out[ys.max(), x] = 3
        rope = top + (1 if ties and 1 < (x - x0) % ties < ties - 1 else 0)
        out[top:rope + 1, x] = 0
        out[rope, x] = 1                                # the head rope
    return out


def draw(im: Image.Image, net: dict) -> Image.Image:
    a = np.array(im.convert("RGBA"))
    H, W = a.shape[:2]
    pal = _palette(a)
    cols = {k: tuple(net[k]) for k in ("cord", "light", "dark")}
    for k, c in cols.items():
        if c not in pal:
            raise SystemExit(f"town_dress_net: colour {k} {c} is not in the frame's palette")
    for x0, y0, x1, y1 in net.get("erase", []):           # inclusive rectangles
        a[y0:y1 + 1, x0:x1 + 1] = 0
    for x0, x1, y0, y1, src, period in net.get("mend", []):   # repeat rows src .. src+period-1 of columns x0..x1
        for y in range(y0, y1 + 1):
            a[y, x0:x1 + 1] = a[src + (y - y0) % period, x0:x1 + 1]
    m = mesh(W, H, net)
    m[a[..., 3] > 0] = 0                                   # behind every px of the frame
    keep = np.zeros_like(m, bool)
    for comp in _components(m > 0):
        if len(comp) >= net.get("min_run", 3):
            for y, x in comp:
                keep[y, x] = True
    m[~keep] = 0
    for k, c in ((1, cols["cord"]), (2, cols["light"]), (3, cols["dark"])):
        a[m == k] = (*c, 255)
    ys = np.nonzero(a[..., 3].any(axis=1))[0]
    drop = H - 1 - int(ys.max())
    if drop > 0:                                           # bottom aligned, as LP.pix leaves every prop
        a = np.concatenate([np.zeros((drop, W, 4), np.uint8), a[:H - drop]])
    return Image.fromarray(a, "RGBA")
