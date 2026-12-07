"""Pass CS-2 fix (the user's playtest of sites 5 and 6, 2026-12-07; lessons L18, L19 of docs/CLASSIC_SITES_PLAN.md):
two painting options of a map source, set by every Classic site floor (`layouts/sites/site_floor.py`):

- `face_phase: band_top` (L18): a wall-face texture is phased from the top row of each face run (the row under the
  wall top), not from the run's bottom, so a wall's faces join along its straight top edge where the floor below them
  steps by a row.
- `edge_blend: true` (L19): where two floor materials meet (floor, floor_stone, carpet, rubble), a dithered border
  band (an ordered 4x4 Bayer mask, `BAND` px each side, thinning away from the edge) mixes the two textures in their
  global phase; where floor meets water the land side gets a wet bank shade and the water side a 15-bit foam line in
  place of the canal's stone rim. Every pixel stays one of the two textures' (or a shaded) 15-bit colours.
The windows of a compile (chunks, patch rasters) see the same pixels: every mask is taken in global px.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain import frame as F  # noqa: E402

BAND = 8
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.int32)
BLEND = ("floor", "floor_stone", "carpet", "rubble")


def band_tops(full_grid) -> dict[tuple[int, int], int]:
    """Each face cell (full-map cell) -> the top row of its face run (the column's unbroken `in_wall_face` cells), the
    row under the wall top: a wall's faces join along its top edge whatever row the floor meets them at."""
    h, w = len(full_grid), len(full_grid[0])
    tops: dict[tuple[int, int], int] = {}
    for x in range(w):
        top = None
        for y in range(h):
            if full_grid[y][x] == "in_wall_face":
                top = y if top is None else top
                tops[(x, y)] = top
            else:
                top = None
    return tops


def band_face(tex: np.ndarray, cells: np.ndarray, H: int, W: int, tops: dict, wx0: int, wy0: int, T: int) -> np.ndarray:
    """The face texture over the window, each face cell's rows counted from its band's top row (global px)."""
    th = tex.shape[0]
    out = np.zeros((H, W, 3), np.uint8)
    cols = F.tile_at(tex, th, W, oy=0)
    for y, x in np.argwhere(cells):
        top = tops.get((x + wx0, y + wy0), y + wy0)
        for py in range(y * T, (y + 1) * T):
            gy = wy0 * T + py - top * T
            out[py, x * T:(x + 1) * T] = cols[gy % th, x * T:(x + 1) * T]
    return out


def _bayer(H: int, W: int) -> np.ndarray:
    yy = (np.arange(H)[:, None] + F.CTX.oy) % 4
    xx = (np.arange(W)[None, :] + F.CTX.ox) % 4
    return BAYER[yy, xx]


def blend_floors(below: np.ndarray, mat: np.ndarray, kit, T: int) -> None:
    """L19: the dithered border band between two different floor materials (in place)."""
    names = [n for n in BLEND if (mat == n).any()]
    if len(names) < 2:
        return
    H, W = below.shape[:2]
    idx = np.full(mat.shape, -1, np.int32)
    for i, n in enumerate(names):
        idx[mat == n] = i
    px = np.repeat(np.repeat(idx, T, 0), T, 1)
    tex = [F.tile_at(kit.material(n), H, W) for n in names]
    bay = _bayer(H, W)
    done = np.zeros((H, W), bool)
    for d in range(1, BAND + 1):
        thr = 8 * (BAND + 1 - d) // (BAND + 1)            # 8/16 at the edge, thinning to 0 at BAND px
        for dy, dx in ((0, d), (0, -d), (d, 0), (-d, 0)):
            other = np.full_like(px, -1)
            ys = slice(max(0, -dy), H - max(0, dy))
            xs = slice(max(0, -dx), W - max(0, dx))
            yd = slice(max(0, dy), H - max(0, -dy))
            xd = slice(max(0, dx), W - max(0, -dx))
            other[ys, xs] = px[yd, xd]
            m = (px >= 0) & (other >= 0) & (other != px) & (bay < thr) & ~done
            for i in range(len(names)):
                sel = m & (other == i)
                below[sel] = tex[i][sel]
            done |= m


def _snap15(c: np.ndarray) -> np.ndarray:
    v = np.clip(np.round(np.clip(c, 0, 255) / 255.0 * 31.0), 0, 31).astype(np.int32)
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def bank(below: np.ndarray, water_px: np.ndarray, erode_depth) -> None:
    """L19: a wet bank on the land side (3 px, shaded) and a foam line on the water side (2 px, lifted), 15-bit."""
    shore = ~water_px & _touching(water_px, 3)
    below[shore] = _snap15(below[shore].astype(np.float32) * 0.72)
    foam = water_px & (erode_depth(water_px, 3) <= 2)
    below[foam] = _snap15(below[foam].astype(np.float32) + 40)


def _touching(mask: np.ndarray, r: int) -> np.ndarray:
    """Pixels within r (Chebyshev) of `mask`."""
    out = mask.copy()
    for _ in range(r):
        g = out.copy()
        g[1:] |= out[:-1]; g[:-1] |= out[1:]; g[:, 1:] |= out[:, :-1]; g[:, :-1] |= out[:, 1:]
        out = g
    return out


def selftest() -> list[str]:
    """L18, L19 on synthetic grids: a face run's rows count from its top; a border band mixes both floors within
    BAND px of their edge and leaves the rest alone; the bank and the foam stay 15-bit."""
    bad = []
    T = 4
    tex = np.arange(8 * 4 * 3, dtype=np.uint8).reshape(8, 4, 3) * 2
    grid = [["in_wall_top"] * 3, ["in_wall_face"] * 3, ["in_wall_face", "in_wall_face", "floor"], ["in_wall_face", "floor", "floor"]]
    tops = band_tops(grid)
    if tops[(0, 3)] != 1 or tops[(1, 2)] != 1:
        bad.append(f"band_tops: {tops}")
    cells = np.array([[g == "in_wall_face" for g in r] for r in grid])
    with F.frame("selftest", 0, 0, 16, 12):
        out = band_face(tex, cells, 16, 12, tops, 0, 0, T)
    if not np.array_equal(out[4:8, 0:4], out[4:8, 4:8]) or not np.array_equal(out[8:12, 0:4], out[8:12, 4:8]):
        bad.append("band_face: the columns of one wall do not join row for row")

    class Kit:
        materials = {"floor": np.full((8, 8, 3), 200, np.uint8), "floor_stone": np.full((8, 8, 3), 40, np.uint8)}

        def material(self, n):
            return self.materials[n]
    mat = np.array([["floor", "floor_stone"]] * 2)
    T = 16
    below = np.zeros((32, 32, 3), np.uint8)
    below[:, :16], below[:, 16:] = 200, 40
    with F.frame("selftest", 0, 0, 32, 32):
        blend_floors(below, mat, Kit(), T)
    near_l, near_r = below[:, 16 - BAND:16, 0], below[:, 16:16 + BAND, 0]
    if not ((near_l == 40).any() and (near_r == 200).any()):
        bad.append("blend_floors: no mixed pixels at the edge")
    if (below[:, :16 - BAND, 0] != 200).any() or (below[:, 16 + BAND:, 0] != 40).any():
        bad.append("blend_floors: pixels changed beyond the band")
    water = np.zeros((16, 16), bool)
    water[:, 8:] = True
    img = np.full((16, 16, 3), 123, np.uint8)
    import importlib
    bm = importlib.import_module("build_map")
    bank(img, water, bm._erode_depth)
    v = img.astype(int)
    if not np.array_equal(((v >> 3) << 3) | (v >> 5), v):
        bad.append("bank: a colour off the 15-bit grid")
    if (img[:, :4] != 123).any() or (img[:, 6] == 123).all():
        bad.append("bank: the shore band is not 3 px")
    return bad


if __name__ == "__main__":
    problems = selftest()
    print("site_paint selftest: " + ("OK" if not problems else "; ".join(problems)))
    sys.exit(1 if problems else 0)
