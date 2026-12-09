"""The selftest of the site edges made in code (CS-2 fix, lesson L19; site_edges.py, site_edges_walls.py), run by
`python3 -I assets-src/tools/site_paint.py` (and so by tests/data/siteCraft.test.ts): on a synthetic site (a ceiling,
a face run, a floor with a carpet slab, a pool under a face) every option set paints E1-E6 where they belong, writes
only 15-bit colours, leaves cells far from any edge alone, and gives byte-equal pixels in a window offset by cells."""
from __future__ import annotations

import numpy as np

from terrain import frame as F

GRID = ["WWWWWWWWWW",
        "WFFFFFFFFW",
        "W________W",
        "W__++++__W",
        "W__++++__W",
        "W_______%W",
        "WWWWW~~~WW",
        "W%%__~~~_W",
        "WWWWWWWWWW"]
NAMES = {"W": "in_wall_top", "F": "in_wall_face", "_": "floor", "+": "carpet", "~": "water", "%": "rubble"}


def _tex(seed: int, base: int) -> np.ndarray:
    v = np.random.default_rng(seed).integers(0, 6, (96, 48, 3)) * 8 + base
    return (((v >> 3) << 3) | (v >> 5)).astype(np.uint8)


class Kit:
    def __init__(self):
        self.materials = {"floor": _tex(1, 120), "floor_stone": _tex(2, 96), "carpet": _tex(3, 160),
                          "water": _tex(4, 40), "in_wall_top": _tex(5, 16), "in_wall_face": _tex(6, 64)}
        from PIL import Image
        blob = np.zeros((48, 48, 4), np.uint8)
        blob[16:32, 12:36] = (255, 0, 0, 255)
        self.parts = {f"rub_{n}_0_{c}": Image.fromarray(blob) for n, c in (("a", 0), ("b", 0), ("c", 0), ("c", 1))}

    def material(self, n):
        return self.materials[n]


def _paint(opts: dict, y0: int = 0, x0: int = 0, T: int = 48):
    import site_paint as SP
    rows = [r[x0:] for r in GRID[y0:]]
    mat = np.array([[NAMES[c] for c in r] for r in rows])
    kit = Kit()
    full = [[NAMES[c] for c in r] for r in GRID]
    tops = SP.band_tops(full)
    H, W = mat.shape[0] * T, mat.shape[1] * T
    with F.frame("selftest", y0 * T, x0 * T, len(GRID) * T, len(GRID[0]) * T):
        below = np.zeros((H, W, 3), np.uint8)
        for n in NAMES.values():
            m = np.repeat(np.repeat(mat == n, T, 0), T, 1)
            src = kit.material("water" if n == "water" else "floor_stone" if n in ("floor", "rubble") else n)
            below[m] = F.tile_at(src, H, W)[m]
        base = below.copy()
        SP.site_edges(below, mat, kit, T, {"id": "selftest", "edge_blend": opts, "ground": "\n".join(GRID)}, tops, x0, y0)
    return base, below


def selftest() -> list[str]:
    bad = []
    T = 48
    for opts in ({"ground2": "+", "kerb": True, "rubble": "rub"}, {"ground2": "+", "soft": True, "foam": "glint"},
                 {"ground2": "+", "foam": "surf", "rubble": "rub"}):
        base, out = _paint(opts)
        diff = (base != out).any(2)
        v = out[diff].astype(int)
        if not np.array_equal(((v >> 3) << 3) | (v >> 5), v):
            bad.append(f"{opts}: a written colour off the 15-bit grid")
        cell = lambda x, y: diff[y * T:(y + 1) * T, x * T:(x + 1) * T]     # noqa: E731
        checks = {"E5 rim on the ceiling's south edge": cell(4, 6)[:6].any() or cell(2, 6)[:6].any(),
                  "E1 band at the carpet slab": cell(3, 3).any() and cell(2, 3).any(),
                  "E2 shore at the pool": cell(6, 7).any(),
                  "E4 shadow under the face": cell(4, 2)[:3].any(),
                  "E6 face end beside the side wall": cell(1, 1)[:, :6].any()}
        if opts.get("rubble"):
            red = lambda x, y: (out[y * T:(y + 1) * T, x * T:(x + 1) * T] == (255, 0, 0)).all(2).sum()   # noqa: E731
            checks["E7 decal on a lone rubble cell"] = red(8, 5) == 16 * 24
            checks["E7 the wide decal over the rubble pair"] = red(1, 7) + red(2, 7) == 2 * 16 * 24
        bad += [f"{opts}: no {k}" for k, ok in checks.items() if not ok]
        if cell(8, 4)[8:-8, 8:-8].any():
            bad.append(f"{opts}: a floor cell far from every edge changed")
        _, win = _paint(opts, 2, 2)
        if not np.array_equal(win[2 * T:5 * T, 2 * T:6 * T], out[4 * T:7 * T, 4 * T:8 * T]):
            bad.append(f"{opts}: a window offset by 2 cells paints other pixels")
    # E8 (beacon-2x3): a pool of light over the carpet slab: no E1 band, only the slab's px lifted, brightest at its
    # centre, its rim untouched, 15-bit, and the same px in a window offset by 2 cells
    opts = {"ground2": "+", "pool": {"lift": 0.4, "warm": [248, 236, 200], "steps": 6}}
    base, out = _paint(opts)
    edges = (base != _paint({"ground2": "+"})[1]).any(2)           # what E1-E7 change without the pool
    lifted = (base != out).any(2) & ~edges
    slab = np.zeros(lifted.shape, bool)
    slab[3 * T:5 * T, 3 * T:7 * T] = True
    luma = lambda a: a.astype(np.float32).sum(2)     # noqa: E731
    gain = luma(out) - luma(base)
    if (lifted & ~slab).any():
        bad.append("E8: a px outside the slab was lifted")
    if not gain[4 * T - 8:4 * T + 8, 5 * T - 8:5 * T + 8].mean() > 3 * max(1.0, gain[3 * T:3 * T + 4, 3 * T:3 * T + 4].mean()):
        bad.append("E8: the pool is not brightest at its centre")
    if (gain[3 * T, 3 * T:7 * T] != 0).any():
        bad.append("E8: the pool's rim is not untouched")
    v = out[lifted].astype(int)
    if not np.array_equal(((v >> 3) << 3) | (v >> 5), v):
        bad.append("E8: a written colour off the 15-bit grid")
    _, win = _paint(opts, 2, 2)
    if not np.array_equal(win[1 * T:3 * T, 1 * T:5 * T], out[3 * T:5 * T, 3 * T:7 * T]):
        bad.append("E8: a window offset by 2 cells paints other pixels")
    return bad
