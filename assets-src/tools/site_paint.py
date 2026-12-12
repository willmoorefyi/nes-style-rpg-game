"""Pass CS-2 fix (the user's playtest of sites 5 and 6, 2026-12-07; lessons L18, L19 of docs/CLASSIC_SITES_PLAN.md):
two painting options of a map source, set by every Classic site floor (`layouts/sites/site_floor.py`):

- `face_phase: band_top` (L18): a wall-face texture is phased from the top row of each face run (the row under the
  wall top), not from the run's bottom, so a wall's faces join along its straight top edge where the floor below them
  steps by a row.
- `edge_blend: {ground2, kerb, soft, foam}` (L19, the user's ruling 2026-12-07): the place type's edge options
  (`layouts/sites/site_places.json` `edges`); every edge that must fit exactly is made in code from the loaded
  textures (`site_edges`: E1-E6 of the texture pack's spec, in site_edges.py and site_edges_walls.py), in place of
  the generic carpet / wall-top / face edge shading and the canal's stone rim.
The windows of a compile (chunks, patch rasters) see the same pixels: every mask is taken in global px.
"""
from __future__ import annotations

import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrain import frame as F  # noqa: E402
import site_edges as E  # noqa: E402
import site_edges_walls as EW  # noqa: E402


def band_tops(full_grid) -> dict[tuple[int, int], tuple[int, int]]:
    """Each face cell (full-map cell) -> (the top row, the length) of its face run (the column's unbroken `in_wall_face` cells), the
    row under the wall top: a wall's faces join along its top edge whatever row the floor meets them at."""
    h, w = len(full_grid), len(full_grid[0])
    tops: dict[tuple[int, int], int] = {}
    for x in range(w):
        y = 0
        while y < h:
            if full_grid[y][x] != "in_wall_face":
                y += 1
                continue
            y1 = y
            while y1 + 1 < h and full_grid[y1 + 1][x] == "in_wall_face":
                y1 += 1
            for yy in range(y, y1 + 1):
                tops[(x, yy)] = (y, y1 - y + 1)
            y = y1 + 1
    return tops


CAP = 8          # px: the face texture's top rows, the course that meets the ceiling


def face_row(r: int, n: int, th: int, T: int) -> int:
    """The face cut (spec 5.1): the texture row for px row r (from the top) of a face run of n cells. A 2-row texture
    fills a 2-row run exactly; a 1-row run shows the cap (rows 0..cap-1) and then the foot (the last T - cap rows); a
    run of n >= 3 shows the cap, the courses cap..cap+T-1 repeated n - 2 times (period T), then rows cap..th-1. The cap
    is never repeated, and runs whose bottoms differ by a row stay in register (the courses repeat every T px)."""
    cap = min(CAP, th // 4)
    if r < cap or th != 2 * T:
        return r if r < cap else (r % th if th != 2 * T else r)
    if n == 1:
        return th - T + r
    if n == 2:
        return r
    rep = (n - 2) * T
    if r < cap + rep:
        return cap + (r - cap) % T
    return cap + (r - cap - rep)


def band_face(tex: np.ndarray, cells: np.ndarray, H: int, W: int, tops: dict, wx0: int, wy0: int, T: int) -> np.ndarray:
    """The face texture over the window, each face run's rows counted from its top row (global px), its height fitted
    by `face_row`."""
    th = tex.shape[0]
    out = np.zeros((H, W, 3), np.uint8)
    cols = F.tile_at(tex, th, W, oy=0)
    for y, x in np.argwhere(cells):
        top, n = tops.get((x + wx0, y + wy0), (y + wy0, 1))
        for py in range(y * T, (y + 1) * T):
            r = wy0 * T + py - top * T
            out[py, x * T:(x + 1) * T] = cols[face_row(r, n, th, T) % th, x * T:(x + 1) * T]
    return out


def site_edges(below: np.ndarray, mat: np.ndarray, kit, T: int, src: dict, tops: dict | None, wx0: int, wy0: int) -> None:
    """L19 (the user's ruling 2026-12-07; the spec "Edges in code"): after the full-cell paint of a site map, the edges
    made in code from the loaded textures, in the spec's order: water full-cell, E1 the ground-2 band, E2 the shore, E3
    a wall's foot in water, E4 the floor shadows, E7 the rubble decals, E5 the ceiling rims, E6 the face ends (site_edges.py,
    site_edges_walls.py), then E8 a pool of light. `src["edge_blend"]` holds the place type's `ground2`, `kerb`,
    `soft`, `foam` and `pool`."""
    opts = src.get("edge_blend") if isinstance(src.get("edge_blend"), dict) else {}
    H, W = below.shape[:2]
    k = E.Ctx(mat, T, H, W, opts)
    names = {"floor_stone": "floor_stone", "g2": k.g2_name, "water": "water", "ceiling": "in_wall_top",
             "face": "in_wall_face"}
    raw = {n: kit.material(m) for n, m in names.items() if m in kit.materials}
    tex = {n: F.tile_at(t, H, W) for n, t in raw.items()}
    st = {n: E.stats(t) for n, t in raw.items()}
    st["floor"] = st["floor_stone"]
    if k.c["water"].any():
        below[k.c["water"]] = tex["water"][k.c["water"]]
    seed = zlib.crc32(str(src.get("id", "")).encode())
    E.e1_ground2(below, k, tex, st, opts, seed)
    E.e2_shore(below, k, tex, st, opts, seed)
    E.e3_foot(below, k, st)
    EW.e4_shadows(below, k)
    EW.e7_rubble(below, k, kit, opts, mat, wx0, wy0, str(src.get("id", "")))
    EW.e5_rims(below, k, st, tex)
    bottom = np.full(mat.shape, -1, np.int32)
    for (gx, gy), (top, n) in (tops or {}).items():
        x, y = gx - wx0, gy - wy0
        if 0 <= x < mat.shape[1] and 0 <= y < mat.shape[0]:
            bottom[y, x] = top + n - 1
    EW.e6_face_ends(below, k, st, bottom)
    if opts.get("pool") and src.get("ground"):            # E8: the pools of light (whole-map runs of ground 2)
        E.e8_pool(below, k, opts, E.pool_rects(src["ground"], opts.get("ground2", "_")))

def _runs(mask: np.ndarray) -> list[list[int]]:
    rows = []
    for y in range(mask.shape[0]):
        x = 0
        while x < mask.shape[1]:
            if mask[y, x]:
                x1 = x
                while x1 + 1 < mask.shape[1] and mask[y, x1 + 1]:
                    x1 += 1
                rows.append([y, x, x1])
                x = x1 + 1
            else:
                x += 1
    return rows


WET = ("water", "lake")
WET_TERRAIN = (2, 11)           # TerrainType Water, Lake: the collision of a cell that is still water


def water_patches(mat: np.ndarray, patches: list[dict], legend: dict, kinds: tuple = WET) -> list[dict]:
    """CS-3 (M6): the water cells each patch adds (its ground water where the base is dry: `wet`) or dries up (its
    ground dry where the base is water), so the shimmer follows the water level. T0: `kinds` the legend names that
    count (the lava's own ground for `lava_field`)."""
    out = []
    base = np.isin(mat, kinds)
    for p in patches or []:
        wet = legend.get(p.get("ground", "-")) in kinds
        mask = np.zeros_like(base)
        for x, y in p["cells"]:
            if 0 <= y < mask.shape[0] and 0 <= x < mask.shape[1] and base[y, x] != wet:
                mask[y, x] = True
        if mask.any():
            out.append({"flag": p["flag"], "rows": _runs(mask), "wet": bool(wet)})
    return out


def water_field(mat: np.ndarray, kit, patches: list[dict] | None = None, legend: dict | None = None,
                collision: np.ndarray | None = None) -> dict | None:
    """CS-2 fix2 (L28): the compiled `water` of a site map: its water cells as runs [y, x0, x1] and the colours of its
    moving ripple lines (the water texture's lightest, lifted) and glints (near white over it), 15-bit, from whichever
    water texture is loaded (the effect is runtime's: src/scenes/exploration/water/). With `collision`, a wet cell an
    object stands on (blocked, so not water there: a crystal outcrop in the Deepmine's clay, playtest fix 2026-12-09)
    gets no shimmer over its art."""
    wet = np.isin(mat, WET)
    if collision is not None:
        wet &= np.isin(collision, WET_TERRAIN)
    flagged = water_patches(mat, patches or [], legend or {})
    if (not wet.any() and not any(p["wet"] for p in flagged)) or "water" not in kit.materials:
        return None
    st = E.stats(kit.material("water"))
    hex15 = lambda c: int.from_bytes(bytes(E.snap15(c).tolist()), "big")     # noqa: E731
    out = {"rows": _runs(wet), "ripple": hex15(E.mix(st["max"], st["mean"], 0.35) * 1.15),
           "glint": hex15(E.mix(st["max"], (248, 248, 248), 0.65))}
    if flagged:
        out["patches"] = flagged
    return out


def lava_field(spec: dict, mat: np.ndarray, kit, patches: list[dict] | None = None,
               legend: dict | None = None) -> dict | None:
    """Classic pass T0 (CS-L207): the compiled `lava` of a map whose source opts in with `lava: {ground: <legend
    name>}` (Gurgu's `%` rubble, remapped to `ar_lava`): its lava cells as runs [y, x0, x1], their patches (a sluice
    that floods or crusts a channel) and two 15-bit colours from the loaded texture of that ground (the map's
    remaps applied): `ripple` the slow bright veins, `glint` the bubbles' near-yellow white. The motion is runtime's
    (src/scenes/exploration/lava/), patch-aware like the water's; nothing here is random."""
    if not isinstance(spec, dict) or set(spec) != {"ground"} or not isinstance(spec["ground"], str):
        raise ValueError(f"lava: want {{ground: <legend name>}}, not {spec!r}")
    kinds = (spec["ground"],)
    cells = np.isin(mat, kinds)
    flagged = water_patches(mat, patches or [], legend or {}, kinds)
    if not cells.any() and not any(p["wet"] for p in flagged):
        return None
    st = E.stats(kit.material(spec["ground"]))
    hex15 = lambda c: int.from_bytes(bytes(E.snap15(c).tolist()), "big")     # noqa: E731
    out = {"rows": _runs(cells), "ripple": hex15(np.minimum(E.mix(st["max"], st["mean"], 0.25) * 1.2, 248)),
           "glint": hex15(E.mix(st["max"], (248, 240, 160), 0.7))}
    if flagged:
        out["patches"] = flagged
    return out


def selftest() -> list[str]:
    """L18 on synthetic grids: a face run's rows count from its top; the face cut of spec 5.1 (site_edges_selftest
    checks E1-E6)."""
    bad = []
    T = 4
    tex = np.arange(8 * 4 * 3, dtype=np.uint8).reshape(8, 4, 3) * 2
    grid = [["in_wall_top"] * 3, ["in_wall_face"] * 3, ["in_wall_face", "in_wall_face", "floor"], ["in_wall_face", "floor", "floor"]]
    tops = band_tops(grid)
    if tops[(0, 3)] != (1, 3) or tops[(1, 2)] != (1, 2):
        bad.append(f"band_tops: {tops}")
    cells = np.array([[g == "in_wall_face" for g in r] for r in grid])
    with F.frame("selftest", 0, 0, 16, 12):
        out = band_face(tex, cells, 16, 12, tops, 0, 0, T)
    if not np.array_equal(out[4:8, 0:4], out[4:8, 4:8]):
        bad.append("band_face: two runs from one top do not share their cap row")
    rows = [face_row(r, n, 96, 48) for r, n in ((0, 2), (95, 2), (7, 1), (8, 1), (47, 1), (8, 3), (55, 3), (56, 3), (143, 3))]
    if rows != [0, 95, 7, 56, 95, 8, 55, 8, 95]:
        bad.append(f"face_row: {rows} (a 2-row run exact, a 1-row run cap + foot, a 3-row run cap, courses, foot)")

    return bad


if __name__ == "__main__":
    import site_edges_selftest
    problems = selftest() + site_edges_selftest.selftest()
    print("site_paint selftest: " + ("OK" if not problems else "; ".join(problems)))
    sys.exit(1 if problems else 0)
