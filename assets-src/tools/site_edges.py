"""The site edges made in code (CS-2 fix, lesson L19; the user's ruling 2026-12-07 and the spec "Edges in code" of
~/temp/ff-game/cs2_texture_pack/README.md 5). A place type's set gives only its big pieces (ceiling, face, floor,
ground 2, water); every piece that must fit exactly is computed here, per px, from those textures and the cell grid:
E1 the floor / ground-2 band, E2 the shore, E3 a wall's foot in water, E4 the floor shadows, E5 the ceiling rims and
corners, E6 the face ends and side-wall joins, E7 the rubble decals (site_edges_walls.py). Everything is a
function of global px (terrain.frame.CTX) and the grid, ordered-dithered by the 4x4 Bayer matrix in global phase, and
every written px is 15-bit, so a chunk is byte-equal in any window. `site_paint.site_edges` calls `paint`.
"""
from __future__ import annotations

import zlib

import numpy as np

from terrain import frame as F

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16
LAND = ("floor", "floor_stone", "carpet", "rubble")
G2_MAT = {"_": "floor", "+": "carpet", "-": "floor_stone"}   # CS art: the house's ground 2 is `-` (its boards `_`)


def snap15(c) -> np.ndarray:
    v = np.clip(np.round(np.clip(np.asarray(c, np.float32), 0, 255) / 255.0 * 31.0), 0, 31).astype(np.int32)
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def lift(c, f: float) -> np.ndarray:
    return snap15(np.minimum(255, np.asarray(c, np.float32) * f))


def mix(a, b, t: float) -> np.ndarray:
    return snap15(np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t)


def stats(tex: np.ndarray) -> dict:
    """A texture's colour stats: min / max by luma (its outline and its lightest), lo / hi at the 10th / 90th luma
    percentile, its snapped mean."""
    px = tex[..., :3].reshape(-1, 3).astype(np.float32)
    luma = 0.299 * px[:, 0] + 0.587 * px[:, 1] + 0.114 * px[:, 2]
    order = np.argsort(luma, kind="stable")
    return {"min": px[order[0]], "max": px[order[-1]], "lo": px[order[len(order) // 10]],
            "hi": px[order[(len(order) * 9) // 10]], "mean": snap15(px.mean(0)).astype(np.float32)}


def dist(mask: np.ndarray, maxd: int) -> np.ndarray:
    """Chamfer distance (1 / 1.41) to the nearest px of `mask`, capped at maxd + 1 (0 on the mask)."""
    d = np.where(mask, 0.0, maxd + 1.0).astype(np.float32)
    for _ in range(maxd + 1):
        n = d.copy()
        for dy, dx, c in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.41), (-1, -1, 1.41)):
            s = np.full_like(d, maxd + 1.0)
            s[max(0, dy):d.shape[0] + min(0, dy), max(0, dx):d.shape[1] + min(0, dx)] = \
                d[max(0, -dy):d.shape[0] - max(0, dy), max(0, -dx):d.shape[1] - max(0, dx)]
            n = np.minimum(n, s + c)
        if np.array_equal(n, d):
            break
        d = n
    return np.minimum(d, maxd + 1.0)


def noise(H: int, W: int, seed: int, cell: int) -> np.ndarray:
    """Value noise in 0..1 on a `cell`-px lattice in global px (crc32 lattice values, bilinear), seed-determined."""
    gy = np.arange(H) + F.CTX.oy
    gx = np.arange(W) + F.CTX.ox
    iy, fy = gy // cell, (gy % cell) / cell
    ix, fx = gx // cell, (gx % cell) / cell

    def lat(a, b):
        return np.array([[zlib.crc32(f"{seed}:{x}:{y}".encode()) / 0xFFFFFFFF for x in b] for y in a], np.float32)
    ys, xs = np.unique(np.concatenate([iy, iy + 1])), np.unique(np.concatenate([ix, ix + 1]))
    L = lat(ys, xs)
    yi, xi = np.searchsorted(ys, iy), np.searchsorted(xs, ix)
    a, b = L[yi][:, xi], L[yi][:, xi + 1]
    c, d = L[yi + 1][:, xi], L[yi + 1][:, xi + 1]
    fx, fy = fx[None, :], fy[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _sh(m: np.ndarray, dy: int, dx: int, fill=False) -> np.ndarray:
    """out[y, x] = m[y - dy, x - dx] (fill off the map)."""
    out = np.full_like(m, fill)
    h, w = m.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


class Ctx:
    """One window's px grids: the cell classes upscaled, global px coords, the Bayer threshold, cell-local px rows."""

    def __init__(self, mat: np.ndarray, T: int, H: int, W: int, opts: dict):
        self.T, self.H, self.W = T, H, W
        up = lambda m: np.repeat(np.repeat(m, T, 0), T, 1)   # noqa: E731
        self.up = up
        self.g2_name = G2_MAT.get(opts.get("ground2", "_"), "floor")
        self.cells = {"wall": mat == "in_wall_top", "face": mat == "in_wall_face", "water": np.isin(mat, ("water", "lake")),
                      "bridge": mat == "bridge", "g2": mat == self.g2_name,
                      "land": np.isin(mat, LAND)}
        self.c = {k: up(v) for k, v in self.cells.items()}
        self.bay = BAYER[(np.arange(H) + F.CTX.oy)[:, None] % 4, (np.arange(W) + F.CTX.ox)[None, :] % 4]
        self.ry = (np.arange(H) % T)[:, None] + np.zeros((1, W), int)
        self.rx = (np.arange(W) % T)[None, :] + np.zeros((H, 1), int)


def e1_ground2(below, k: Ctx, tex: dict, st: dict, opts: dict, seed: int) -> None:
    """E1: the dithered cross-fade between the floor and ground 2 (kerbed sets: a raised slab's lit, shaded and
    shadow edges)."""
    M, R = k.c["g2"], k.c["land"]
    if not M.any() or not (R & ~M).any():
        return
    B = 3 if opts.get("kerb") else 10 if opts.get("soft") else 6
    J = 6 if opts.get("soft") else 4
    reach = B + J + 1                                     # beyond it a px is wholly one side (t <= 0 or >= 1)
    s = np.where(M, dist(~M & R, reach), -dist(M, reach))
    j = (noise(k.H, k.W, seed + 101, 12) - 0.5) * 2 * J
    t = np.clip((s + j + B) / (2 * B), 0, 1)
    show = R & (t > k.bay)
    floor = tex["floor_stone"]
    below[R & show] = tex["g2"][R & show]
    back = R & M & ~show
    below[back] = floor[back]
    if not opts.get("kerb"):
        return
    n4 = sum(_sh(show, dy, dx).astype(int) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    show2 = R & ((show & (n4 >= 2)) | (~show & (n4 >= 3)))
    below[R & show2 & ~show] = tex["g2"][R & show2 & ~show]
    below[R & ~show2 & show] = floor[R & ~show2 & show]
    fl = R & ~show2
    lit = show2 & (_sh(fl, 1, 0) | _sh(fl, 0, 1))        # its N or W neighbour is floor
    shade = show2 & (_sh(fl, -1, 0) | _sh(fl, 0, -1))    # its S or E neighbour is floor
    below[lit] = snap15(st["g2"]["hi"])
    below[shade] = snap15(st["g2"]["min"])
    cast = fl & (_sh(shade, 1, 0) | _sh(shade, 0, 1))
    below[cast] = snap15(below[cast].astype(np.float32) * 0.75)


def e2_shore(below, k: Ctx, tex: dict, st: dict, opts: dict, seed: int) -> np.ndarray:
    """E2: shallows, the north shores' bank face, the shadow lip, the lit land lip and the foam or glint; returns the
    px it reserved (bank and shadow) so E3 and the foam skip them."""
    Wm = k.c["water"] | k.c["bridge"]
    paint = k.c["water"]                                  # the bridge paints itself
    Lm = k.c["land"]
    Sm = Lm | k.c["wall"] | k.c["face"]
    if not paint.any():
        return np.zeros((k.H, k.W), bool)
    dw = np.where(Wm, dist(Sm, 8), 99)
    sh = paint & (dw <= 6) & (k.bay < 0.35 * (1 - np.minimum(dw, 6) / 6))
    below[sh] = mix(below[sh], st["floor"]["mean"], 0.5)
    hb = 3 + (BAYER[0, (np.arange(k.W) + F.CTX.ox) % 4] > 0.5).astype(int)
    bank = np.zeros((k.H, k.W), bool)
    for kk in range(1, 5):
        above_land = _sh(Lm, kk, 0)                       # the px kk rows above is land
        water_run = np.ones((k.H, k.W), bool)
        for i in range(kk):
            water_run &= _sh(Wm, i, 0)
        here = paint & above_land & water_run & (kk <= hb[None, :])
        below[here & (kk < hb[None, :])] = snap15(st["floor"]["lo"])
        below[here & (kk == hb[None, :])] = snap15(st["floor"]["min"])
        bank |= here
    near_s = np.zeros_like(bank)
    for d in range(1, 4):
        near_s |= _sh(Sm, d, 0) | _sh(Sm, 0, d)
    lip = paint & ~bank & near_s
    below[lip] = snap15(below[lip].astype(np.float32) * 0.6)
    north = Lm & (_sh(Wm, -1, 0) | _sh(Wm, 0, -1))        # the land is north or west of the water
    south = Lm & (_sh(Wm, 1, 0) | _sh(Wm, 0, 1)) & ~north
    below[north] = snap15(st["floor"]["min"])
    below[south] = lift(st["floor"]["hi"], 1.1)
    free = paint & ~bank & ~lip
    if opts.get("foam") == "surf":
        n = noise(k.H, k.W, seed + 202, 4)
        surf = free & (((dw >= 1) & (dw < 2.5) & (n > 0.45)) | ((dw >= 4) & (dw < 5) & (n > 0.72)))
        below[surf] = mix(st["water"]["max"], (248, 248, 248), 0.6)
    else:
        se = _sh(Lm, -1, 0) | _sh(Lm, 0, -1)
        near_se = se | _sh(se, -1, 0) | _sh(se, 0, -1)
        glint = free & (dw >= 1) & (dw < 2) & near_se & (k.bay < 0.3)
        below[glint] = lift(st["water"]["max"], 1.15)
    return bank | lip


def e3_foot(below, k: Ctx, st: dict) -> None:
    """E3: a face standing in water: its wet band, then in the water cell the waterline, the mirrored reflection and
    the ripple."""
    T = k.T
    foot_cells = k.cells["face"] & _sh(k.cells["water"], -1, 0)        # a face whose south neighbour is water
    if not foot_cells.any():
        return
    wet = k.up(foot_cells) & (k.ry >= T - 4)
    below[wet] = snap15(below[wet].astype(np.float32) * 0.7)
    inwater = k.up(_sh(foot_cells, 1, 0))
    r = k.ry
    below[inwater & (r == 0)] = snap15(st["face"]["min"])
    for rr in range(1, 5):
        m = inwater & (r == rr)
        if not m.any():
            continue
        src = np.roll(below, 2 * rr + 1, axis=0)          # face row (T - 1 - r): mirrored about the waterline
        mixd = mix(src[m], below[m], 0.55)
        dark = snap15(below[m].astype(np.float32) * 0.75)
        below[m] = np.where((k.bay[m] < 0.5)[:, None], mixd, dark)
    rip = inwater & (r == 5) & (k.bay < 0.4)
    below[rip] = lift(st["water"]["max"], 1.1)
