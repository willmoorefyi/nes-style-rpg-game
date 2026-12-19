"""Pass IA (item art; docs/ITEM_ART_PLAN.md): the cut every card picture shares, whether it comes from a battle weapon
shape (gen/weapon_portrait.py) or from a card-only item sheet (gen/item_portrait.py).

A picture is cut at the sheet's own resolution: its box grown by GROW px, reduced to the figure pieces that touch the
box (a tip that leaves the box is whole, a neighbour never comes along). Two cuts:
  hard   the hard-edged battle sheets, brought to the art-pixel grid as weapon_cut does (one px per art px, binary alpha)
  soft   everything else, at source size: the magenta share taken out of the edge px (alpha)
`dot=True` (battle shapes only) redraws the cyan grip dot from the handle on either side of it. A card-only picture
has no grip dot, so its cyan is its own colour and is never touched or flagged.
Also here: the shelf packer of the pages (pack_pages) and the checks on one built frame (frame_faults).
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter

GROW = 12                        # render px the box grows by before the cut
MIN_PIECE = 24                   # render px: a smaller piece is noise
A0 = 40.0                        # RGB distance to magenta that is still background
HOLE_MIN, HOLE_SHARE = 150, 100 / 255   # a px this bright in R and B with this magenta share is background showing through
EDGE = 3                         # only px within EDGE of the background are ever part transparent
DOT_RING = {"px": 2, "soft": 4}  # px round the cyan core that are replaced with it (the soft dots have a blurred rim)
GUTTER = 2
MAGENTA = np.array([255.0, 0.0, 255.0])

def _dilate(m: np.ndarray, r: int) -> np.ndarray:
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0


def _dist(rgb: np.ndarray) -> np.ndarray:
    return np.sqrt(((rgb.astype(np.float64) - MAGENTA) ** 2).sum(-1))


def crop(rgb: np.ndarray, box, hard: bool) -> tuple[np.ndarray, np.ndarray]:
    """(the grown box of the render, the mask of the figure pieces that touch the box itself)."""
    from gen import hero_grip as G
    from gen import monster_sheet_cut as C
    H, Wd = rgb.shape[:2]
    bx0, by0, bx1, by1 = (int(round(v)) for v in box)
    x0, y0, x1, y1 = max(0, bx0 - GROW), max(0, by0 - GROW), min(Wd, bx1 + GROW), min(H, by1 + GROW)
    sub = np.pad(rgb[y0:y1, x0:x1], ((1, 1), (1, 1), (0, 0)), constant_values=0)
    sub[[0, -1]] = sub[:, [0, -1]] = (255, 0, 255)         # a magenta border: the cut never touches the crop's edge
    x0, y0 = x0 - 1, y0 - 1
    fg = C.figure_mask(sub) if hard else _dist(sub) > A0
    inner = np.zeros_like(fg)
    inner[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = True
    keep = np.zeros_like(fg)
    for piece in G._pieces(fg, MIN_PIECE):
        if (piece & inner).any():
            keep |= piece
    return sub, keep


def fill_dot(sub: np.ndarray, fg: np.ndarray, k: float, hard: bool) -> tuple[np.ndarray, np.ndarray]:
    """`sub` with the cyan grip dot (and DOT_RING px round it) redrawn from the handle on either side of it, along the
    weapon's long axis: each row (or column) of the dot repeats the art px next to the dot (sampled at that px's
    middle, `k` render px per art px). Where both sides are alike they blend (soft); where they differ they meet in
    the middle; a side that is only outline while the other is not (a band's edge, a stick's end) is not used.
    Returns (the new render, the replaced mask)."""
    from gen import hero_grip as G
    core = G.marker_masks(sub)[0] & fg
    if not core.any():
        return sub, core
    reg = _dilate(core, DOT_RING["px" if hard else "soft"]) & fg
    ys, xs = np.nonzero(core)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    solid = fg & ~reg
    horizontal = solid[y0:y1 + 1].sum() / (y1 - y0 + 1) >= solid[:, x0:x1 + 1].sum() / (x1 - x0 + 1)
    src = sub.astype(np.float64)
    if not horizontal:
        src, reg, solid, x0, x1 = src.transpose(1, 0, 2), reg.T, solid.T, y0, y1
    out = src.copy()
    luma = src[..., 0] * 0.3 + src[..., 1] * 0.59 + src[..., 2] * 0.11
    mid = max(2, int(round(k / 2)))
    spans = ((max(0, x0 - mid - 1), max(0, x0 - mid + 2)), (min(src.shape[1], x1 + mid - 1), min(src.shape[1], x1 + mid + 2)))
    rows = np.unique(np.nonzero(reg)[0])
    sides: list[dict[int, tuple[np.ndarray, float]]] = []
    for lo, hi in spans:
        got = {}
        for y in rows:
            ok = solid[y, lo:hi]
            if ok.any():
                got[int(y)] = (src[y, lo:hi][ok].mean(0), float(luma[y, lo:hi][ok].mean()))
        sides.append(got)
    for me, other in ((0, 1), (1, 0)):                 # a side that is all outline, against one that is not: unused
        if sides[me] and sides[other] and max(v[1] for v in sides[me].values()) < 60 <= max(v[1] for v in sides[other].values()):
            sides[me] = {}
    near = _dilate(reg, 2) & solid
    flat = np.median(src[near], 0) if near.any() else np.array([90.0, 60.0, 40.0])
    for y in rows:
        cols = np.nonzero(reg[y])[0]
        a, b = cols.min(), cols.max()
        left, right = sides[0].get(int(y)), sides[1].get(int(y))
        for x in cols:
            if left and right:
                t = (x - a + 0.5) / (b - a + 1)
                split = hard or np.abs(left[0] - right[0]).max() > 40
                out[y, x] = (left[0] if t < 0.5 else right[0]) if split else left[0] * (1 - t) + right[0] * t
            else:
                out[y, x] = (left or right or (flat,))[0]
    if not horizontal:
        out, reg = out.transpose(1, 0, 2), reg.T
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), reg


def soft_rgba(sub: np.ndarray, fg: np.ndarray) -> np.ndarray:
    """The soft cut: within EDGE px of the background a px's alpha is one minus its magenta share (how much of
    #FF00FF can be taken out of it before green is its largest channel), and that share is taken out of its colour;
    deeper px are opaque (the art's own purples). A blend of an outline with the background is then a part-transparent
    outline px, not an opaque dark purple one (which a distance ramp leaves, and which shows on the blue windows)."""
    f = sub.astype(np.float64)
    share = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1], 0, 255) / 255      # how much magenta is in the px
    alpha = 1.0 - share
    hole = (np.minimum(f[..., 0], f[..., 2]) > HOLE_MIN) & (share > HOLE_SHARE)   # bright near-magenta inside the
    alpha[~_dilate(~fg | hole, EDGE)] = 1.0               # figure: a pocket of background the blur closed, not art
    alpha[~fg] = 0.0
    c = sub.astype(np.float64)
    part = (alpha > 0) & (alpha < 1)
    a = alpha[part][:, None]
    c[part] = np.clip((c[part] - (1 - a) * MAGENTA) / a, 0, 255)
    known = alpha >= 0.5                                   # under that the division only amplifies noise: such a px
    todo = (alpha > 0) & ~known                            # takes the mean colour of its nearest surer neighbours
    for _ in range(2 * EDGE + 2):
        if not todo.any():
            break
        acc, cnt = np.zeros_like(c), np.zeros(alpha.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                k = np.roll(np.roll(known, dy, 0), dx, 1)
                acc += np.roll(np.roll(c, dy, 0), dx, 1) * k[..., None]
                cnt += k
        got = todo & (cnt > 0)
        c[got] = acc[got] / cnt[got][:, None]
        known, todo = known | got, todo & ~got
    out = np.zeros((*sub.shape[:2], 4), np.uint8)
    out[..., :3] = np.rint(c).astype(np.uint8)
    out[..., 3] = np.rint(alpha * 255).astype(np.uint8)
    # an edge px still pink after the defringe (a purple item on magenta) is dropped: it would read as a fringe
    o = out.astype(np.int32)
    out[(o[..., 3] < 255) & (o[..., 0] > 150) & (o[..., 2] > 150) & (o[..., 1] < 120)] = 0
    out[out[..., 3] == 0] = 0
    ys, xs = np.nonzero(out[..., 3] > 0)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def pixel_rgba(sub: np.ndarray, fg: np.ndarray, k: float) -> np.ndarray:
    """The hard cut: the art-pixel grid, as weapon_cut.cut_shape (one palette per shape, majority colour per px)."""
    from gen import monster_sheet_cut as C
    from gen import pixelize as PX
    from gen import weapon_cut as W
    pal = PX.sheet_palette([sub[fg]], W.SHAPE_COLORS, 0)
    nat = C.native(sub, fg, k, pal)
    ys, xs = np.nonzero(nat[..., 3] > 0)
    return nat[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def cut(rgb: np.ndarray, box, k: float, hard: bool, dot: bool = True) -> np.ndarray:
    """The picture in `box` of the render `rgb` as RGBA; `k`: render px per art px (the hard cut and the dot fill)."""
    sub, fg = crop(rgb, box, hard)
    if not fg.any():
        raise SystemExit("portrait_cut: no figure in the box")
    if dot:
        sub, _ = fill_dot(sub, fg, k, hard)
    return pixel_rgba(sub, fg, k) if hard else soft_rgba(sub, fg)


def pack_pages(items: list[tuple[str, np.ndarray]], width: int, max_h: int) -> list[tuple[np.ndarray, dict[str, tuple[int, int]]]]:
    """Shelves by height then id, GUTTER px round every frame; a shelf that would pass `max_h` starts a new page:
    [(page RGBA, {id: (x, y)}), ...]."""
    order = sorted(items, key=lambda t: (-t[1].shape[0], t[0]))
    pages: list[tuple[int, dict[str, tuple[int, int]]]] = []
    x, y, sh, pos = GUTTER, GUTTER, 0, {}
    for key, img in order:
        h, w = img.shape[:2]
        if x + w + GUTTER > width and x > GUTTER:
            x, y, sh = GUTTER, y + sh + GUTTER, 0
        if y + h + GUTTER > max_h and pos:
            pages.append((y + (sh + GUTTER if x > GUTTER else 0), pos))
            x, y, sh, pos = GUTTER, GUTTER, 0, {}
        pos[key] = (x, y)
        x += w + GUTTER
        sh = max(sh, h)
    pages.append((y + sh + GUTTER, pos))
    imgs = dict(items)
    out = []
    for height, pos in pages:
        page = np.zeros((height, width, 4), np.uint8)
        for key, (px, py) in pos.items():
            page[py:py + imgs[key].shape[0], px:px + imgs[key].shape[1]] = imgs[key]
        out.append((page, pos))
    return out


def frame_faults(key: str, f: dict, page: np.ndarray) -> list[str]:
    """The checks on one built frame: inside its page, cropped to the picture, no pink edge (part-transparent px only:
    opaque purple is the art's own) and, for a battle shape (`src: shape`), no cyan left of the grip dot."""
    if f["x"] < 0 or f["y"] < 0 or f["x"] + f["w"] > page.shape[1] or f["y"] + f["h"] > page.shape[0] or f["w"] < 1 or f["h"] < 1:
        return [f"{key}: its frame leaves the page"]
    fails = []
    img = page[f["y"]:f["y"] + f["h"], f["x"]:f["x"] + f["w"]].astype(int)
    r, g, b, al = (img[..., i] for i in range(4))
    if ((al > 0) & (al < 255) & (r > 150) & (b > 150) & (g < 120)).any():
        fails.append(f"{key}: a pink edge px (magenta fringe)")
    if f.get("src") == "shape" and ((al > 0) & (r < 90) & (g > 180) & (b > 180)).any():
        fails.append(f"{key}: a cyan px (the grip dot)")
    if not (al[0] > 0).any() or not (al[-1] > 0).any() or not (al[:, 0] > 0).any() or not (al[:, -1] > 0).any():
        fails.append(f"{key}: its frame is not cropped to the picture")
    return fails
