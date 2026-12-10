"""Pass MSR (docs/MONSTER_REGEN_PLAN.md 3.3, 5 item 1): the render side of gen/monster_sheet.py.

A ChatGPT render (flat RGB, any size, #FF00FF background, one figure per guide box) is keyed on magenta (tolerant: the
near-magenta background and the magenta-tinted antialias fringe next to it), its 8-connected pieces of >= SPECK px are
assigned to the guide box they overlap most (the box scaled from the guide canvas to the render), a box keeps every
small piece it owns (keep_pieces: all_in_cell), and the format rules of plan 5 item 1 refuse the render (FormatError).
`native` then brings one box's figure to native px: the render px labelled with the sheet palette first, then the
majority label per native pixel (a cell is opaque when more than half its px are figure), on a grid anchored at the
figure's bottom-left so the feet row is a whole native row.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from gen import pixelize as PX

SPECK = 24                  # render px: a smaller piece is noise (monster_user.SPECK)
KEY = np.array([255, 0, 255], np.float32)
KEY_TOL = 110.0             # euclidean RGB distance to #FF00FF that is still background
CROSS_SHARE = 0.25          # a piece with more than this share of its area in a second box: a crossing figure
OUTSIDE_SHARE = 0.01        # a piece outside every box larger than this share of the canvas: text, a strip, a frame
NATIVE_SPECK = 3            # native px: a smaller native piece is dropped (downsample noise)


class FormatError(SystemExit):
    """A render that breaks the plan's format rules (5 item 1): the first failure, named."""


def figure_mask(rgb: np.ndarray, tol: float = KEY_TOL, fringe: bool = True, band: int = 2) -> np.ndarray:
    """The figure px: not within `tol` of magenta, and (fringe) not a magenta-tinted px within `band` px of the background
    (an antialias blend of the key colour, PX.magenta_fringe's rule; a recipe's `key.band` widens it for a render whose
    upscaled outline blends the key deeper in, msr-fix2 L27: minotaur_zombie, a figure with no purple of its own)."""
    bg = np.sqrt(((rgb.astype(np.float32) - KEY) ** 2).sum(-1)) <= tol
    fg = ~bg
    if fringe:
        fg &= ~PX.magenta_fringe(rgb, fg, band)
    return fg


def label8(m: np.ndarray) -> tuple[np.ndarray, int]:
    """8-connected labels (1..n, 0 = background) by row runs and union-find: fast on a full render."""
    h, w = m.shape
    lab = np.zeros((h, w), np.int32)
    parent: list[int] = [0]

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    prev: list[tuple[int, int, int]] = []
    for y in range(h):
        row = np.concatenate([[False], m[y], [False]])
        d = np.diff(row.astype(np.int8))
        starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        cur = []
        j = 0
        for s, e in zip(starts.tolist(), ends.tolist()):
            ids = []
            while j < len(prev) and prev[j][1] < s:
                j += 1
            k = j
            while k < len(prev) and prev[k][0] <= e:
                ids.append(prev[k][2])
                k += 1
            if ids:
                r = find(ids[0])
                for i in ids[1:]:
                    ri = find(i)
                    if ri != r:
                        parent[max(ri, r)] = min(ri, r)
                        r = min(ri, r)
                n = r
            else:
                parent.append(len(parent))
                n = len(parent) - 1
            cur.append((s, e, n))
            lab[y, s:e] = n
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))], np.int32)
    uniq, dense = np.unique(roots, return_inverse=True)
    dense = dense.astype(np.int32)
    out = dense[lab]
    return out, int(len(uniq) - 1)


def scaled_boxes(layout: dict, size: tuple[int, int]) -> dict[str, tuple[int, int, int, int]]:
    """The guide boxes in render px (the render may come back at another size than the guide canvas)."""
    cw, ch = layout["canvas"]
    sx, sy = size[0] / cw, size[1] / ch
    return {k: (int(round(x0 * sx)), int(round(y0 * sy)), int(round(x1 * sx)), int(round(y1 * sy)))
            for k, (x0, y0, x1, y1) in layout["boxes"].items()}


def assign(fg: np.ndarray, boxes: dict[str, tuple], keys: list[str]) -> tuple[dict[str, np.ndarray], dict]:
    """{key: its figure mask} and the report (pieces per box, dropped specks / outside pieces). FormatError on a
    missing figure, a piece crossing into a second box or a large piece outside every box."""
    lab, n = label8(fg)
    if n == 0:
        raise FormatError("format: the render has no figure (all background)")
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    names = list(boxes)
    over = np.zeros((n + 1, len(names)), np.int64)
    for i, k in enumerate(names):
        x0, y0, x1, y1 = boxes[k]
        over[:, i] = np.bincount(lab[y0:y1, x0:x1].ravel(), minlength=n + 1)
    area = fg.shape[0] * fg.shape[1]
    out = {k: np.zeros(fg.shape, bool) for k in names}
    owner = np.full(n + 1, -1, np.int32)
    rep = {"pieces": {k: 0 for k in names}, "specks": 0, "outside": []}
    for p in range(1, n + 1):
        if sizes[p] < SPECK:
            rep["specks"] += 1
            continue
        o = over[p]
        if o.max() == 0:
            if sizes[p] > OUTSIDE_SHARE * area:
                ys, xs = np.nonzero(lab == p)
                raise FormatError(f"format: a piece of {int(sizes[p])} px outside every box at x {xs.min()}-{xs.max()},"
                                  f" y {ys.min()}-{ys.max()} (text, a ground strip or a frame?)")
            rep["outside"].append(int(sizes[p]))
            continue
        order = np.argsort(-o, kind="stable")
        if len(order) > 1 and o[order[1]] > CROSS_SHARE * sizes[p]:
            raise FormatError(f"format: a figure crosses from box {names[order[0]]} into {names[order[1]]} "
                              f"({o[order[1]] / sizes[p]:.0%} of its {int(sizes[p])} px)")
        owner[p] = order[0]
        rep["pieces"][names[order[0]]] += 1
    for i, k in enumerate(names):
        out[k] = owner[lab] == i
        out[k] &= lab > 0
    missing = [k for k in keys if not out[k].any()]
    if missing:
        raise FormatError(f"format: no figure in box(es) {missing}")
    return out, rep


def height(m: np.ndarray) -> int:
    ys = np.nonzero(m.any(1))[0]
    return int(ys.max() - ys.min() + 1)


def bbox(m: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def labels_of(rgb: np.ndarray, pal: np.ndarray, ink_max: int = 40) -> np.ndarray:
    """Each px's nearest palette index (the darkest entry for near-black ink), chunked to bound memory."""
    flat = rgb.reshape(-1, 3).astype(np.float32)
    out = np.empty(len(flat), np.int32)
    p = pal.astype(np.float32)
    for i in range(0, len(flat), 200000):
        c = flat[i:i + 200000]
        out[i:i + 200000] = ((c[:, None, :] - p[None]) ** 2).sum(-1).argmin(1)
    dark = int(pal.sum(1).argmin())
    out[flat.max(1) < ink_max] = dark
    return out.reshape(rgb.shape[:2])


def native(rgb: np.ndarray, m: np.ndarray, k: float, pal: np.ndarray) -> np.ndarray:
    """The figure `m` of `rgb` at k render px per native px: an RGBA crop (its bbox), the majority palette label per
    native pixel, opaque when more than half the cell's render px are figure; then an outline ring where the edge is
    light (PX.pixelize_native's rule) and native specks under NATIVE_SPECK px dropped."""
    x0, y0, x1, y1 = bbox(m)
    nw, nh = max(1, int(np.ceil((x1 - x0 + 1) / k - 1e-6))), max(1, int(np.ceil((y1 - y0 + 1) / k - 1e-6)))
    top = y1 + 1 - nh * k
    ys = np.arange(int(np.floor(top)), y1 + 1)
    xs = np.arange(x0, int(np.ceil(x0 + nw * k)))
    yy, xx = np.meshgrid(ys, xs, indexing="ij")
    inside = (yy >= 0) & (xx < rgb.shape[1])
    cy = np.clip(((yy - top) / k).astype(np.int64), 0, nh - 1)
    cx = np.clip(((xx - x0) / k).astype(np.int64), 0, nw - 1)
    cell = (cy * nw + cx).ravel()
    yc, xc = np.clip(yy, 0, rgb.shape[0] - 1), np.clip(xx, 0, rgb.shape[1] - 1)
    fg = (m[yc, xc] & inside).ravel()
    lab = labels_of(rgb[yc, xc], pal).ravel()
    P = len(pal)
    tot = np.bincount(cell, minlength=nw * nh)
    nfg = np.bincount(cell[fg], minlength=nw * nh)
    votes = np.bincount(cell[fg] * P + lab[fg], minlength=nw * nh * P).reshape(nw * nh, P)
    opaque = (nfg * 2 > tot).reshape(nh, nw)
    idx = votes.argmax(1).reshape(nh, nw)
    out = np.zeros((nh + 2, nw + 2, 4), np.uint8)
    q = np.rint(pal).astype(np.uint8)              # the sheet palette as is: 15-bit, PX.OUTLINE its darkest
    out[1:-1, 1:-1, :3] = np.where(opaque[..., None], q[idx], 0)
    out[1:-1, 1:-1, 3] = np.where(opaque, 255, 0)
    out = drop_specks(out)
    return ring(out, tuple(int(v) for v in q[int(pal.sum(1).argmin())]))


def drop_specks(a: np.ndarray) -> np.ndarray:
    lab, n = label8(a[..., 3] > 0)
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    out = a.copy()
    out[(sizes[lab] < NATIVE_SPECK) & (lab > 0)] = 0
    return out


def ring(a: np.ndarray, dark: tuple[int, int, int]) -> np.ndarray:
    """An outline px outside every light edge px (an edge px that is not the outline colour)."""
    fg = a[..., 3] > 0
    is_dark = fg & (a[..., :3] == np.array(dark)).all(-1)
    light = fg & ~is_dark
    r = np.zeros_like(fg)
    r[1:] |= light[:-1]
    r[:-1] |= light[1:]
    r[:, 1:] |= light[:, :-1]
    r[:, :-1] |= light[:, 1:]
    r &= ~fg
    out = a.copy()
    out[r, :3] = dark
    out[r, 3] = 255
    return out


def detail_px(rgb: np.ndarray, masks: list[np.ndarray], k: float) -> np.ndarray:
    """PX.detail_mask's small features (eyes) over every figure's bbox crop."""
    out = []
    for m in masks:
        x0, y0, x1, y1 = bbox(m)
        c, cm = rgb[y0:y1 + 1, x0:x1 + 1], m[y0:y1 + 1, x0:x1 + 1]
        out.append(c[PX.detail_mask(c, cm, k)])
    return np.concatenate(out) if out else np.zeros((0, 3), np.uint8)


def rgba(rgb: np.ndarray, fg: np.ndarray) -> Image.Image:
    """The render as RGBA with the figure mask as alpha (monster_user_palette reads its regions from it)."""
    a = np.dstack([rgb, np.where(fg, 255, 0).astype(np.uint8)])
    a[~fg] = 0
    return Image.fromarray(a, "RGBA")


def render_rgb(img: Image.Image) -> np.ndarray:
    """The render's RGB as uint8 (an RGBA or palette render is flattened onto magenta first)."""
    if img.mode in ("RGBA", "LA", "P", "PA"):
        bg = Image.new("RGBA", img.size, (255, 0, 255, 255))
        bg.alpha_composite(img.convert("RGBA"))
        img = bg
    return np.asarray(img.convert("RGB")).copy()
