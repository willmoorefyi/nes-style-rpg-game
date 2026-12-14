"""The pixel steps of the CS-2 texture-set importer (gen/cs2_tex_cut.py; the pack's import notes,
the old scratch folder's cs2_texture_pack/README.md 6.2-6.4): majority-colour cut to native, 15-bit colour, a set-wide
quantise, despeckle, the wrap-seam measure and its size-keeping repair, and the join checks. Every step is deterministic
(no random init, stable sorts), so `cs2_tex_cut.py --check` rebuilds byte for byte."""
from __future__ import annotations

import numpy as np

KEY = np.array([255, 0, 255])
LUMA = np.array([0.299, 0.587, 0.114])


def snap15(c) -> np.ndarray:
    v = np.clip(np.round(np.asarray(c, np.float64) / 255.0 * 31.0), 0, 31).astype(np.int32)
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def magenta(rgb: np.ndarray, tol: int) -> np.ndarray:
    return np.all(np.abs(rgb.astype(np.int32) - KEY) <= tol, axis=-1)


def extent(rgb: np.ndarray, rect, pad: float = 0.06, tol: int = 48) -> tuple[float, float, float, float]:
    """The drawn bbox (x, y, w, h, render px) of the non-magenta px inside `rect` grown by `pad` of its size."""
    x, y, w, h = rect
    x0, y0 = max(0, int(x - pad * w)), max(0, int(y - pad * h))
    x1, y1 = min(rgb.shape[1], int(np.ceil(x + w + pad * w))), min(rgb.shape[0], int(np.ceil(y + h + pad * h)))
    m = ~magenta(rgb[y0:y1, x0:x1], tol)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return float(x), float(y), float(w), float(h)
    return float(x0 + xs.min()), float(y0 + ys.min()), float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1)


def majority(rgb: np.ndarray, box, size, tol: int = 48, alpha: bool = False) -> np.ndarray:
    """`box` (x, y, w, h, render px, fractional) to `size` (w, h) native px, each the majority colour of the render px
    it covers. Textures: magenta px are left out of the vote (a px all magenta is a defect, alpha 0). Overlays
    (`alpha`): a px is opaque when at least half its render px are not magenta."""
    x, y, w, h = box
    nw, nh = size
    out = np.zeros((nh, nw, 4), np.uint8)
    xe = [int(round(x + i * w / nw)) for i in range(nw + 1)]
    ye = [int(round(y + j * h / nh)) for j in range(nh + 1)]
    for j in range(nh):
        for i in range(nw):
            blk = rgb[ye[j]:max(ye[j + 1], ye[j] + 1), xe[i]:max(xe[i + 1], xe[i] + 1)].reshape(-1, 3)
            bg = magenta(blk, tol)
            fg = blk[~bg]
            if not len(fg) or (alpha and len(fg) * 2 < len(blk)):
                continue
            vals, cnt = np.unique(fg, axis=0, return_counts=True)
            out[j, i, :3] = vals[cnt.argmax()]
            out[j, i, 3] = 255
    return out


def fill_holes(a: np.ndarray) -> int:
    """A texture px with alpha 0 (magenta in the render: a defect) takes its neighbours' majority; returns how many."""
    holes = np.argwhere(a[..., 3] == 0)
    for y, x in holes:
        nb = [tuple(a[(y + dy) % a.shape[0], (x + dx) % a.shape[1], :3]) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))
              if a[(y + dy) % a.shape[0], (x + dx) % a.shape[1], 3]]
        if nb:
            a[y, x, :3] = max(sorted(set(nb)), key=nb.count)
            a[y, x, 3] = 255
    return len(holes)


def despill(a: np.ndarray, tol: int = 60) -> None:
    a[magenta(a[..., :3], tol) & (a[..., 3] > 0), 3] = 0


def kmeans(px: np.ndarray, k: int, iters: int = 24) -> np.ndarray:
    """Deterministic k-means: init at evenly spaced luma ranks of the distinct colours, snapped to 15-bit at the end."""
    px = px.astype(np.float64)
    u = np.unique(px, axis=0)
    lum = 0.299 * u[:, 0] + 0.587 * u[:, 1] + 0.114 * u[:, 2]
    u = u[np.argsort(lum, kind="stable")]
    c = u[np.linspace(0, len(u) - 1, min(k, len(u))).astype(int)].copy()
    k = len(c)
    for _ in range(iters):
        lab = ((px[:, None, :] - c[None]) ** 2).sum(2).argmin(1)
        for i in range(k):
            sel = px[lab == i]
            if len(sel):
                c[i] = sel.mean(0)
    return np.unique(snap15(c), axis=0)


def nearest(px: np.ndarray, pal: np.ndarray) -> np.ndarray:
    return pal[((px[:, None, :].astype(np.int32) - pal[None].astype(np.int32)) ** 2).sum(2).argmin(1)]


def quantise(pieces: dict[str, np.ndarray], total: int = 32, each: int = 16) -> np.ndarray:
    """The whole set to at most `total` 15-bit colours (k-means over every opaque px), then each piece to at most
    `each` of them (its least used colours merged into their nearest kept one). In place; returns the set palette."""
    opaque = np.concatenate([p[p[..., 3] > 0][:, :3] for p in pieces.values()])
    pal = kmeans(snap15(opaque), total)
    for p in pieces.values():
        m = p[..., 3] > 0
        q = nearest(p[m][:, :3], pal)
        vals, cnt = np.unique(q, axis=0, return_counts=True)
        if len(vals) > each:
            keep = vals[np.argsort(-cnt, kind="stable")[:each]]
            q = nearest(q, keep)
        p[m, :3] = q
    return pal


def despeckle(a: np.ndarray, wrap_x: bool, wrap_y: bool) -> int:
    """A px whose four neighbours share one other colour takes it (wrap on the tiling axes); returns how many."""
    h, w = a.shape[:2]
    rgb = a[..., :3].astype(np.int32)
    key = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
    out, n = a.copy(), 0
    for y in range(h):
        for x in range(w):
            if not a[y, x, 3]:
                continue
            nb = []
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                yy, xx = y + dy, x + dx
                if not (0 <= xx < w) and not wrap_x or not (0 <= yy < h) and not wrap_y:
                    continue
                yy, xx = yy % h, xx % w
                if a[yy, xx, 3]:
                    nb.append((key[yy, xx], yy, xx))
            if len(nb) >= 3 and len({k for k, _, _ in nb}) == 1 and nb[0][0] != key[y, x]:
                out[y, x, :3] = a[nb[0][1], nb[0][2], :3]
                n += 1
    a[:] = out
    return n


def seam_ratio(t: np.ndarray, axis: int) -> float:
    """Wrap seam over interior step: mean |first - last| line against mean |diff| along `axis` (1 = x, 0 = y)."""
    a = t[..., :3].astype(np.float64)
    inner = np.abs(np.diff(a, axis=axis)).sum(-1).mean()
    seam = (np.abs(a[:, 0] - a[:, -1]) if axis == 1 else np.abs(a[0] - a[-1])).sum(-1).mean()
    return float(seam / max(inner, 1e-6))


def band(t: np.ndarray, axis: int) -> float:
    """The outer 2 lines' mean luma against the tile's, the worse side (axis 1: left / right)."""
    a = t[..., :3].astype(np.float64)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    m = lum.mean()
    sides = (lum[:, :2], lum[:, -2:]) if axis == 1 else (lum[:2], lum[-2:])
    return float(max(abs(s.mean() - m) for s in sides))


def _seam(e: np.ndarray) -> np.ndarray:
    H, W = e.shape
    c = e.copy()
    back = np.zeros((H, W), np.int8)
    for y in range(1, H):
        p = c[y - 1]
        st = np.stack([np.concatenate([[np.inf], p[:-1]]), p, np.concatenate([p[1:], [np.inf]])])
        k = st.argmin(0)
        c[y] += st[k, np.arange(W)]
        back[y] = k - 1
    xs = np.zeros(H, int)
    xs[-1] = int(c[-1].argmin())
    for y in range(H - 1, 0, -1):
        xs[y - 1] = xs[y] + back[y, xs[y]]
    return xs


def repair_x(t: np.ndarray, o: int = 24) -> tuple[np.ndarray, int]:
    """A size-keeping wrap repair on x: B, the tile rolled by half its width, wraps seamlessly (its edge columns are
    the tile's two middle ones). The result keeps the tile and takes B only in an `o`-px zone at each edge, joined to
    the tile along a min-error seam, so only a narrow strip of the tile's middle shows twice. Px are copied, never
    mixed (the palette is kept). Kept only when it beats the tile as it is; returns (tile, o, 0 when kept)."""
    W = t.shape[1]
    B = np.roll(t, W // 2, axis=1)
    out = t.copy()
    for z0, b_left in ((0, True), (W - o, False)):
        za, zb = t[:, z0:z0 + o], B[:, z0:z0 + o]
        cost = ((za[..., :3].astype(np.float64) - zb[..., :3]) ** 2).sum(2)
        if b_left:                                            # the seam must leave B at column 0 and the tile at o
            cost[:, 0] += 1e12
        else:
            cost[:, -1] += 1e12
        xs = _seam(cost)
        right = np.arange(o)[None, :] >= xs[:, None]
        pick_b = ~right if b_left else right
        out[:, z0:z0 + o] = np.where(pick_b[..., None], zb, za)
    if seam_ratio(out, 1) < seam_ratio(t, 1):
        return out, o
    return t, 0


def join_ratio(a_row: np.ndarray, b_row: np.ndarray, t: np.ndarray) -> float:
    inner = np.abs(np.diff(t[..., :3].astype(np.float64), axis=0)).sum(-1).mean()
    return float(np.abs(a_row[..., :3].astype(np.float64) - b_row[..., :3]).sum(-1).mean() / max(inner, 1e-6))


def edge_profile_corr(face: np.ndarray, r0: int, r1: int, s0: int) -> float:
    """Correlation of the horizontal-edge profile (mean |row diff| per row) of rows r0..r1 and s0..s0 + (r1 - r0)."""
    f = face[..., :3].astype(np.float64)
    lum = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
    d = np.abs(np.diff(lum, axis=0)).mean(1)
    a, b = d[r0:r1], d[s0:s0 + (r1 - r0)]
    if a.std() < 1e-9 or b.std() < 1e-9:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])
