"""Pass IA (item art; docs/ITEM_ART_PLAN.md): the cut of a card picture from its card-only item sheet
(gen/item_portrait.py), the pages and how a picture is shown.

A picture is cut at the sheet's own resolution: its box grown by GROW px, reduced to the figure pieces that touch the
box (a tip that leaves the box is whole, a neighbour never comes along), the magenta share taken out of the edge px
(alpha). A card-only picture has no grip dot, so its cyan is its own colour and is never touched or flagged.
Also here: the shelf packer of the pages (pack_pages), the checks on one built frame (frame_faults), the display
scale (fit_scale, the twin of src/ui/itemDetail/portraitScale.ts) and the contact sheet (contact).
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GROW = 12                        # render px the box grows by before the cut
MIN_PIECE = 24                   # render px: a smaller piece is noise
A0 = 40.0                        # RGB distance to magenta that is still background
HOLE_MIN, HOLE_SHARE = 150, 100 / 255   # a px this bright in R and B with this magenta share is background showing through
EDGE = 3                         # only px within EDGE of the background are ever part transparent
GUTTER = 2
MAGENTA = np.array([255.0, 0.0, 255.0])
SHOP_AREA, MENU_AREA = (648, 190), (796, 220)   # the picture areas (ShopDetailPanel.ts, ItemMenuCard.ts)
MAX_SCALE = 2.0
WINDOW_BLUE = (0, 0, 128)        # the windows' fill (src/ui/Window.ts)


def _dilate(m: np.ndarray, r: int) -> np.ndarray:
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0


def _dist(rgb: np.ndarray) -> np.ndarray:
    return np.sqrt(((rgb.astype(np.float64) - MAGENTA) ** 2).sum(-1))


def crop(rgb: np.ndarray, box) -> tuple[np.ndarray, np.ndarray]:
    """(the grown box of the render, the mask of the figure pieces that touch the box itself)."""
    from gen import hero_grip as G
    H, Wd = rgb.shape[:2]
    bx0, by0, bx1, by1 = (int(round(v)) for v in box)
    x0, y0, x1, y1 = max(0, bx0 - GROW), max(0, by0 - GROW), min(Wd, bx1 + GROW), min(H, by1 + GROW)
    sub = np.pad(rgb[y0:y1, x0:x1], ((1, 1), (1, 1), (0, 0)), constant_values=0)
    sub[[0, -1]] = sub[:, [0, -1]] = (255, 0, 255)         # a magenta border: the cut never touches the crop's edge
    x0, y0 = x0 - 1, y0 - 1
    fg = _dist(sub) > A0
    inner = np.zeros_like(fg)
    inner[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = True
    keep = np.zeros_like(fg)
    for piece in G._pieces(fg, MIN_PIECE):
        if (piece & inner).any():
            keep |= piece
    return sub, keep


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


def cut(rgb: np.ndarray, box) -> np.ndarray:
    """The picture in `box` of the render `rgb` as RGBA."""
    sub, fg = crop(rgb, box)
    if not fg.any():
        raise SystemExit("portrait_cut: no figure in the box")
    return soft_rgba(sub, fg)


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
    opaque purple is the art's own)."""
    if f["x"] < 0 or f["y"] < 0 or f["x"] + f["w"] > page.shape[1] or f["y"] + f["h"] > page.shape[0] or f["w"] < 1 or f["h"] < 1:
        return [f"{key}: its frame leaves the page"]
    fails = []
    img = page[f["y"]:f["y"] + f["h"], f["x"]:f["x"] + f["w"]].astype(int)
    r, g, b, al = (img[..., i] for i in range(4))
    if ((al > 0) & (al < 255) & (r > 150) & (b > 150) & (g < 120)).any():
        fails.append(f"{key}: a pink edge px (magenta fringe)")
    if not (al[0] > 0).any() or not (al[-1] > 0).any() or not (al[:, 0] > 0).any() or not (al[:, -1] > 0).any():
        fails.append(f"{key}: its frame is not cropped to the picture")
    return fails


def fit_scale(w: int, h: int, area: tuple[int, int]) -> float:
    """The display scale of a picture in `area` (the twin of src/ui/itemDetail/portraitScale.ts): a uniform fit, at
    most MAX_SCALE."""
    return min(MAX_SCALE, area[0] / w, area[1] / h)


def shown(img: np.ndarray, area: tuple[int, int]) -> Image.Image:
    """`img` as the game draws it in `area` (premultiplied bilinear)."""
    s = fit_scale(img.shape[1], img.shape[0], area)
    size = (max(1, round(img.shape[1] * s)), max(1, round(img.shape[0] * s)))
    pm = img.astype(np.float64)                             # premultiplied, as the GPU filters it
    pm[..., :3] *= pm[..., 3:] / 255
    big = np.asarray(Image.fromarray(np.rint(pm).astype(np.uint8)).resize(size, Image.Resampling.BILINEAR)).astype(np.float64)
    big[..., :3] = np.where(big[..., 3:] > 0, big[..., :3] * 255 / np.maximum(big[..., 3:], 1), 0)
    return Image.fromarray(np.clip(np.rint(big), 0, 255).astype(np.uint8))


def contact(frames: dict[str, np.ndarray], order: list[tuple[str, str]], path, bg: tuple[int, int, int] = WINDOW_BLUE):
    """The contact sheet: every frame of `order` ([(key, label)]) at the shop's display size on `bg`, with its label."""
    cols, cw, ch = 3, SHOP_AREA[0] + 16, SHOP_AREA[1] + 30
    sheet = Image.new("RGB", (cols * cw, -(-len(order) // cols) * ch), bg)
    dr = ImageDraw.Draw(sheet)
    for n, (key, label) in enumerate(order):
        img = frames[key]
        big = shown(img, SHOP_AREA)
        x, y = (n % cols) * cw, (n // cols) * ch
        dr.text((x + 6, y + 4), f"{label}  [x{fit_scale(img.shape[1], img.shape[0], SHOP_AREA):.3g}]", fill=(255, 255, 255))
        sheet.paste(big, (x + 8 + (SHOP_AREA[0] - big.width) // 2, y + 22 + (SHOP_AREA[1] - big.height) // 2), big)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return path
