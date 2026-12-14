"""The site edges made in code, part 2 (CS-2 fix, lesson L19; the old scratch folder's cs2_texture_pack/README.md 5,
E4-E7): the floor shadows of the walls, the ceiling rims and corners, the face ends and the side-wall joins, the rubble
decals, computed per px from the ceiling's and the face's own colours (site_edges.py holds E1-E3 and the shared
helpers)."""
from __future__ import annotations

import zlib

import numpy as np

from site_edges import BAYER, Ctx, _sh, lift, snap15

DENS = {3: 0.75, 4: 0.5, 5: 0.25}         # a band's k = 3, 4, 5 px are dithered at these densities
JOIN = {1: 1.0, 2: 0.75, 3: 0.5, 4: 0.25}


def e4_shadows(below, k: Ctx) -> None:
    """E4: contact shadow under a face; a shadow east of a wall (light from the top left)."""
    open_ = k.c["land"] | k.c["water"]
    under = k.up(_sh(k.cells["face"], 1, 0)) & k.c["land"]
    m = under & ((k.ry <= 1) | ((k.ry == 2) & (k.bay < 0.5)))
    below[m] = snap15(below[m].astype(np.float32) * 0.7)
    east = k.up(_sh(k.cells["wall"] | k.cells["face"], 0, 1)) & open_
    m = east & ((k.rx <= 2) | ((k.rx == 3) & (k.bay < 0.5)))
    below[m] = snap15(below[m].astype(np.float32) * 0.75)


def _band(below, where: np.ndarray, kk: np.ndarray, near: np.ndarray, far: np.ndarray, outline: np.ndarray,
          bay: np.ndarray) -> None:
    """A 6 px band: k = 0 the outline, 1-2 `near`, 3-5 `near` at the DENS densities (else the texture under it)."""
    below[where & (kk == 0)] = outline
    m = where & ((kk == 1) | (kk == 2))
    below[m] = near
    for d, p in DENS.items():
        m = where & (kk == d) & (bay < p)
        below[m] = far


def e5_rims(below, k: Ctx, st: dict, tex: dict) -> None:
    """E5: a 6 px rim inside every wall top on each side open to floor or water (lit north and west, in shade east),
    its outer px the ceiling's outline; outer corners by the nearer edge (ties to north) and chamfered; inner corners
    joined by a px."""
    T, c = k.T, st["ceiling"]
    open_ = k.cells["land"] | k.cells["water"] | k.cells["bridge"]
    wall = k.cells["wall"]
    L, D, O = lift(c["hi"], 1.2), snap15(c["lo"] * 0.8), snap15(c["min"])
    sides = {"n": wall & _sh(open_, 1, 0), "w": wall & _sh(open_, 0, 1), "e": wall & _sh(open_, 0, -1)}
    dist = {"n": k.ry, "w": k.rx, "e": T - 1 - k.rx}
    up = {s: k.up(m) for s, m in sides.items()}
    for s in ("e", "w", "n"):                              # north last: it wins the ties at the corners
        others = [o for o in ("n", "w", "e") if o != s and o != {"w": "e", "e": "w"}.get(s)]
        near = up[s] & (dist[s] <= 5)
        for o in others:                                   # inside a corner square, the nearer edge's band
            near &= ~(up[o] & (dist[o] < dist[s]))
        _band(below, near, dist[s], D if s == "e" else L, D if s == "e" else L, O, k.bay)
    for s, xs in (("w", k.rx), ("e", T - 1 - k.rx)):       # outer corners: chamfer the 3 px, outline the next diagonal
        corner = up["n"] & up[s]
        diag = xs + k.ry
        fill = corner & (diag <= 1)
        below[fill] = tex["floor_stone"][fill]
        below[corner & (diag == 2)] = O
    for s, (xcol, dx) in (("e", (T - 1, -1)), ("w", (0, 1))):   # inner corners: N and side walls, the diagonal open
        cell = wall & _sh(wall, 1, 0) & _sh(wall, 0, dx) & _sh(open_, 1, dx)
        m = k.up(cell)
        below[m & (k.ry == 0) & (k.rx == xcol)] = O
        below[m & (k.ry == 1) & (k.rx == xcol + dx)] = L


def e6_face_ends(below, k: Ctx, st: dict, run_bottom: np.ndarray) -> None:
    """E6: a face's end band beside open ground or beside a face set back (its run ends higher); the side-wall join
    beside a wall top; the band's cap corner where no rim sits above it."""
    T, f, c = k.T, st["face"], st["ceiling"]
    face, wall = k.cells["face"], k.cells["wall"]
    open_ = k.cells["land"] | k.cells["water"]
    hi, lo, O = lift(f["hi"], 1.15), snap15(f["lo"] * 0.8), snap15(f["min"])
    for side, dx in (("w", 1), ("e", -1)):                 # dx: the shift that brings the neighbour onto the cell
        nb_open = _sh(open_, 0, dx)
        nb_face = _sh(face, 0, dx)
        nb_bottom = _sh(run_bottom, 0, dx, fill=-1)
        ends = face & (nb_open | (nb_face & (nb_bottom >= 0) & (nb_bottom < run_bottom)))
        kk = k.rx if side == "w" else T - 1 - k.rx
        m = k.up(ends) & (kk <= 5)
        tone = hi if side == "w" else lo
        _band(below, m, kk, tone, tone, O, k.bay)
        top_cell = ends & ~_sh(face, 1, 0)                 # the run's top cell: the cap corner unless a rim sits above
        rim_above = _sh(wall & _sh(open_, 0, dx), 1, 0)
        corner = k.up(top_cell & ~rim_above) & (k.ry == 0) & (kk <= 5)
        below[corner] = O
        join = k.up(face & _sh(wall, 0, dx))
        below[join & (kk == 0)] = snap15(c["min"])
        for d, p in JOIN.items():
            mm = join & (kk == d) & (k.bay < p)
            below[mm] = snap15(below[mm].astype(np.float32) * 0.6)


def e7_rubble(below, k: Ctx, kit, opts: dict, mat: np.ndarray, wx0: int, wy0: int, map_id: str) -> None:
    """E7: a rubble decal on each rubble cell (the set's `rubble_a` / `_b`, or `rubble_c` over two cells side by side),
    picked and offset by crc32 of the map and the global cell, opaque px only. Runs pair left to right from the run's
    start (a site map is one window; a patch window's ring is a whole chunk, wider than any run)."""
    pre = opts.get("rubble")
    parts = getattr(kit, "parts", {})
    if not pre or f"{pre}_a_0_0" not in parts or f"{pre}_b_0_0" not in parts:
        return
    T = k.T
    dec = {n: np.asarray(parts[f"{pre}_{n}_0_0"].convert("RGBA")) for n in ("a", "b")}
    if f"{pre}_c_0_0" in parts and f"{pre}_c_0_1" in parts:
        dec["c"] = np.concatenate([np.asarray(parts[f"{pre}_c_0_{i}"].convert("RGBA")) for i in (0, 1)], axis=1)
    rub = mat == "rubble"
    for y, row in enumerate(rub):
        taken = np.zeros(len(row), bool)
        for x in np.nonzero(row)[0]:
            if taken[x]:
                continue
            h = zlib.crc32(f"{map_id}:{x + wx0}:{y + wy0}".encode())
            if "c" in dec and x + 1 < len(row) and row[x + 1]:
                d, w = dec["c"], 2
                taken[x + 1] = True
            else:
                d, w = dec["a" if h % 2 == 0 else "b"], 1
            dh, dw = d.shape[:2]
            ys, xs = np.nonzero(d[..., 3])
            if not len(xs):
                continue
            dx = int(np.clip((h >> 4) % 9 - 4, -xs.min(), w * T - 1 - xs.max()))
            dy = int(np.clip((h >> 8) % 5 - 2, -ys.min(), T - 1 - ys.max()))
            below[y * T + dy + ys, x * T + dx + xs] = d[ys, xs, :3]
