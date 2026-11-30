"""Stage `relief` (docs/NATURAL_WORLD_PLAN.md 3.1, 2.4 rules 3, 4, 4b, 7): the elevation field.

Elevation is a coast-distance term plus the ridgelines (a Gaussian falloff of each ridge's width, modulated by ridged
noise: spurs, crags, saddles) and the volcanic cones, plus a little fbm. The wall lines and barrier ridges are forced
high; the passes (the canal saddle) are forced low. Then the pinned canoe routes carve their valleys (so the
hydrology follows them), the walking corridors are kept under mountain height outside the walls, and every site is
flattened round its pin. NW-0's pilot math, unchanged.
"""
from __future__ import annotations

import numpy as np

from . import gorges, massif
from . import spec as S
from .bundle import RegionSpec
from .geom import components, disc, edt_signed, pline, raster_line
from .noise import N, XX, YY, fbm

ROUTE_FLOOR, ROUTE_SLOPE, ROUTE_REACH = 0.05, 0.1, 3     # a route's valley: its floor and walls (cells)
CORRIDOR_MAX = 0.45                          # a corridor stays under mountain height (climate.H_M 0.46)
SITE_MAX, SITE_R = 0.3, 2.5                  # every site is flattened within 2.5 cells of its pin
MASSIF_ELEV = 0.8                            # PT3 R3: a massif cell is raised to at least this (mountain height)
KEEP_R = 1.5                                 # ... and never painted within this of a dock or a spot


def relief(sh: dict, b: RegionSpec, seed: int, land: np.ndarray) -> np.ndarray:
    """Elevation in [0, ~1.4] on land, -1 at sea."""
    dist_in = np.clip(edt_signed(land), 0, 30) / 30
    rn = sh["rn"]
    ridge = np.zeros((N, N))
    for r in b.ridges:
        d = pline(S.poly(r.points))
        ridge = np.maximum(ridge, r.height * np.exp(-(d / (r.width * (0.8 + rn))) ** 2))
    for c in b.cones:
        x, y = S.poly([c.at])[0]
        ridge = np.maximum(ridge, c.height * np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (c.width * c.width)))
    elev = 0.25 * dist_in + 0.85 * ridge * (0.75 + 0.5 * rn) + 0.08 * fbm(seed + 41)
    # PT3 R3: the wall lines and barrier ridges are no longer forced high here: the massif pass (`massifs`, after
    # `carve`) raises each one's forced band, and its copy moved sideways by its centreline warp, flanks and spurs
    for ps in b.passes:
        cx, cy = S.poly([ps.at])[0]
        elev = np.where(disc(cx, cy, ps.radius), np.minimum(elev, 0.3), elev)
    return np.where(land, elev, -1.0)


def walls_all(sh: dict) -> np.ndarray:
    """Every wall line and barrier ridge mask."""
    return sh["walls"] | np.logical_or.reduce(list(sh["barriers"].values()))


def carve(elev: np.ndarray, land: np.ndarray, sh: dict, rmask: np.ndarray, cmask: np.ndarray, sites: dict,
          bank: np.ndarray | None = None):
    """The pinned canoe valleys (2.4 rule 4), the corridors under mountain height (4b), the sites flattened (7);
    NW2: then a gorge's banks (`gorges.banks`) raised again above the valley, so the gorge stays walled."""
    valley = edt_signed(rmask)
    nobar = ~walls_all(sh) | rmask
    elev = np.where(land & (valley > -ROUTE_REACH) & nobar,
                    np.minimum(elev, ROUTE_FLOOR + ROUTE_SLOPE * np.clip(-valley, 0, ROUTE_REACH)), elev)
    elev = np.where(cmask & land & ~walls_all(sh), np.minimum(elev, CORRIDOR_MAX), elev)
    for x, y in sites.values():
        elev = np.where(disc(x, y, SITE_R) & land, np.minimum(elev, SITE_MAX), elev)
    return elev if bank is None else gorges.raise_banks(elev, land, bank)


def corridor_mask(corr: dict) -> np.ndarray:
    """The 3-cell band of every corridor's raster line."""
    cmask = np.zeros((N, N), bool)
    for cells in corr.values():
        for x, y in cells:
            cmask[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
    return cmask


def massif_lines(sh: dict, b: RegionSpec, routes: dict) -> list:
    """PT3 R3: the massif lines, in a fixed order: the wall lines and the barrier ridges (each in its forced mask's
    warped frame, its core the forced band's own half-width, at least the massif's 1.0), the massif-only ranges
    (`b.ranges`), then each gorge's banks (no core, flanks beyond BANK_R); each with its `Shrink` fallback cells."""
    lw, rn = sh["lw"], sh["rn"]
    cuts: dict = {}                          # the fallback (`Shrink`): each line's cells (+1 ring) and steps
    for sk in b.shrinks:
        m = np.zeros((N, N), bool)
        for x, y in raster_line(S.poly(sk.points)):
            m[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
        cuts.setdefault(sk.line, []).append((m, sk.steps))
    wall_r = np.maximum(1.6 + 1.2 * rn + 1.5 * np.clip(sh["detail"], -0.3, 1), 1.5)   # shape's forced wall band
    out = [massif.Line(wl.id, tuple(S.poly(wl.points)), XX + .5 + lw[0] * wl.wobble, YY + .5 + lw[1] * wl.wobble,
                       radius=wall_r, shrink=tuple(cuts.get(wl.id, ()))) for wl in b.walls]
    for br in b.barriers:
        px, py = (XX + .5 + lw[0], YY + .5 + lw[1]) if br.warped else (None, None)
        out.append(massif.Line(br.name, tuple(S.poly(br.points)), px, py, radius=br.base + br.rn * rn,
                               shrink=tuple(cuts.get(br.name, ()))))
    out += [massif.Line(r.name, tuple(S.poly(ln)), shrink=tuple(cuts.get(r.name, ()))) for r in b.ranges
            for ln in r.lines]
    for gz in b.gorges:
        cells = gorges.stretch(routes[gz.route], gz.i0, gz.i1)
        pts = [(x + .5, y + .5) for x, y in cells[::3] + cells[-1:]]
        out.append(massif.Line(f"bank:{gz.route}", tuple(pts), core=False, base=gorges.BANK_R + 0.5,
                               shrink=tuple(cuts.get(f"bank:{gz.route}", ()))))
    return out


def massif_keep(sh: dict, b: RegionSpec, land: np.ndarray, rmask: np.ndarray, cmask: np.ndarray,
                doors: dict) -> np.ndarray:
    """The cells no massif paints: the water, the keep mask (act 1's kept cells and roads; the corridors' bands, the
    sites' pins and doors, the docks, the spots), act 1's kept rectangles, the routes, the passes, the lakes. The
    generated roads are routed over the finished ground (`roads.lay`), so they keep their own way round a massif."""
    out = ~land | sh["keep"] | rmask | cmask
    for e, (x, y) in b.sites.items():
        dx, dy = doors.get(e, (0, -1))
        out |= disc(x, y, SITE_R) | disc(x + dx, y + dy, KEEP_R)
    for d in b.docks:
        out |= disc(*S.world(d.at), KEEP_R + 1)
    for sp in b.spots:                       # an entrance's spot or an absolute one (a dock's: the dock's disc)
        if sp.base in b.sites or not sp.base:
            bx, by = b.sites.get(sp.base, (0, 0))
            out |= disc(bx + sp.offset[0], by + sp.offset[1], KEEP_R)
    for x0, y0, x1, y1 in (b.template.keep_rects if b.template is not None else ()):
        out[y0:y1 + 1, x0:x1 + 1] = True
    for ps in b.passes:
        out |= disc(*S.poly([ps.at])[0], ps.radius)
    for lk in b.lakes:
        out |= disc(*S.poly([lk.centre])[0], lk.radius)
    return out


def massifs(sh: dict, b: RegionSpec, routes: dict, keep: np.ndarray, land: np.ndarray,
            rmask: np.ndarray) -> tuple[dict, np.ndarray]:
    """(name -> its painted cells, every massif cell): of each `massif_lines` line, its core on land off the routes
    and the sites' flats (where a wall's or barrier's forced band was kept before PT3: a corridor that met a band
    never crossed it, and does not now), the rest outside `keep`; but for a barrier's, both outside each gorge's
    landing too (its route's last cell to its site, a 3-cell band: Gurgu's walk off the Cinder Gorge crosses
    W_south's massif; a barrier ring round a gorge's site, the ice ring, stays closed)."""
    landing = corridor_mask({gz.site: raster_line([tuple(routes[gz.route][-1]), tuple(b.sites[gz.site])])
                             for gz in b.gorges})
    flat = np.zeros(land.shape, bool)
    for x, y in b.sites.values():
        flat |= disc(x, y, SITE_R)
    bars, by = {br.name for br in b.barriers}, {}
    forced = {k for k in [*sh["wall_masks"], *sh["barriers"]]}
    near_route = rmask.copy()                # a bank's own cells start beside its route
    for _ in range(gorges.RAISE_R):
        near_route |= np.roll(near_route, 1, 0) | np.roll(near_route, -1, 0)
        near_route |= np.roll(near_route, 1, 1) | np.roll(near_route, -1, 1)
    for k, (core, rest) in massif.masks(massif_lines(sh, b, routes), keep).items():
        c = core & land & ~rmask & ~flat if k in forced else core & ~keep
        m = c | (rest & ~keep)
        m = m if k in bars else m & ~landing
        by[k] = _attached(m, (c & m) if core.any() else m & near_route)
    return by, np.logical_or.reduce(list(by.values())) if by else np.zeros(keep.shape, bool)


def _attached(m: np.ndarray, seed: np.ndarray) -> np.ndarray:
    """The 4-connected parts of `m` that hold a `seed` cell (a flank cut off by the clip, across a strait onto another
    shore or behind a corridor, is dropped)."""
    lab, _ = components(m)
    keep = np.unique(lab[seed & m])
    return np.isin(lab, keep[keep > 0])


def with_massif(masks: dict, mass: dict) -> dict:
    """PT3 R3: each barrier's forced band with its massif's cells (the band moved, its flanks and spurs), the cells
    its gate cuts across (a wall's gate measures land and water, which the massif never changes: its band is kept)."""
    return {k: m | mass[k] if k in mass else m for k, m in masks.items()}
