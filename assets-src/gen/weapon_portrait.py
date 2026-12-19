"""Pass ID (the item detail view, 2026-12-18): every weapon's large picture for the shop and item-menu cards, cut from
the same user sheets as the battle overlay (gen/user_art/weapons, gen/weapon_shapes.yaml, gen/weapons.yaml).

  python3 -I assets-src/gen/weapon_portrait.py check       # the pages rebuild byte for byte; every weapon has a frame
  python3 -I assets-src/gen/weapon_portrait.py selftest
  python3 -I assets-src/gen/weapon_portrait.py review      # the contact sheet under $TF_WIP_DIR/review/item-detail/
  (the build: `build_assets.py weapon_portraits` calls build())

Each weapon is cut at the sheet's own resolution: its box grown by GROW px, reduced to the figure pieces that touch the
box (a tip that leaves the box is whole, a neighbour never comes along), the cyan grip dot replaced by the handle's own
cross-section from either side of it. Two pages, because one texture has one scale mode:
  weapon-portraits-px.png    the hard-edged sheets (PIXEL_SHEETS): brought to the art-pixel grid as weapon_cut does
                             (one px per art px, binary alpha), so the game draws them at a whole-number scale;
                             the recolours (weapons.yaml `ramp`) as the battle atlas recolours them
  weapon-portraits-soft.png  the soft renders, at source size: the magenta share taken out of the edge px (alpha)
weapon-portraits.json: frames.<item id> = {page, x, y, w, h, artPx} (artPx: the sheet's render px per art px).
A staff the battle atlas lengthens (`length:`) is shown as it was drawn.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter

from gen import weapon_cut as W
from gen.wip import wip_dir

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ITEMS = ROOT / "assets" / "data" / "items.yaml"
LIVE = ROOT / "assets" / "sprites"
PIXEL_SHEETS = ("w1", "w2", "w3", "w4")
PAGES = {"px": "weapon-portraits-px.png", "soft": "weapon-portraits-soft.png"}
META = "weapon-portraits.json"
NUNCHAKU_FRAME = "snap"          # the user's ruling (Q5): both sticks and the chain laid out straight
GROW = 12                        # render px the box grows by before the cut
MIN_PIECE = 24                   # render px: a smaller piece is noise
A0 = 40.0                        # RGB distance to magenta that is still background
HOLE_MIN, HOLE_SHARE = 150, 100 / 255   # a px this bright in R and B with this magenta share is background showing through
EDGE = 3                         # only px within EDGE of the background are ever part transparent
DOT_RING = {"px": 2, "soft": 4}  # px round the cyan core that are replaced with it (the soft dots have a blurred rim)
GUTTER = 2
PAGE_W = {"px": 256, "soft": 1024}
SHOP_AREA, MENU_AREA = (648, 150), (832, 220)
MAGENTA = np.array([255.0, 0.0, 255.0])


def _dilate(m: np.ndarray, r: int) -> np.ndarray:
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0


def _dist(rgb: np.ndarray) -> np.ndarray:
    return np.sqrt(((rgb.astype(np.float64) - MAGENTA) ** 2).sum(-1))


def page_of(sheet: str) -> str:
    return "px" if sheet in PIXEL_SHEETS else "soft"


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
    out[out[..., 3] == 0] = 0
    ys, xs = np.nonzero(out[..., 3] > 0)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def pixel_rgba(sub: np.ndarray, fg: np.ndarray, k: float) -> np.ndarray:
    """The hard cut: the art-pixel grid, as weapon_cut.cut_shape (one palette per shape, majority colour per px)."""
    from gen import monster_sheet_cut as C
    from gen import pixelize as PX
    pal = PX.sheet_palette([sub[fg]], W.SHAPE_COLORS, 0)
    nat = C.native(sub, fg, k, pal)
    ys, xs = np.nonzero(nat[..., 3] > 0)
    return nat[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def cut(rgb: np.ndarray, box, k: float, hard: bool) -> np.ndarray:
    sub, fg = crop(rgb, box, hard)
    if not fg.any():
        raise SystemExit("weapon_portrait: no figure in the box")
    sub, _ = fill_dot(sub, fg, k, hard)
    return pixel_rgba(sub, fg, k) if hard else soft_rgba(sub, fg)


def weapon_ids() -> list[str]:
    d = yaml.safe_load(ITEMS.read_text())
    return [i["id"] for i in (d if isinstance(d, list) else d["items"]) if i.get("type") == "weapon"]


def portraits(extra: tuple[str, ...] = ()) -> dict[str, tuple[str, np.ndarray, int]]:
    """{weapon id: (page, RGBA, artPx)} for every weapon of weapons.yaml; `extra` adds shapes by name (the review's
    `nunchaku_rest`), keyed by the shape's name."""
    d = W._load(W.SHAPES)
    cfg = W._load(W.WEAPONS)["weapons"]
    renders: dict[str, np.ndarray] = {}

    def one(shape: str) -> tuple[str, np.ndarray, int]:
        if shape not in d["shapes"]:
            raise SystemExit(f"weapon_portrait: shape {shape} is not drawn (weapon_shapes.yaml)")
        row = d["shapes"][shape]
        sheet = row["sheet"]
        if sheet not in renders:
            renders[sheet] = W._render(d["sheets"][sheet])
        lay = d["sheets"][sheet]["layout"]
        rs = renders[sheet].shape[1] / lay["canvas"][0]
        k = float(lay["guide_px_per_art_px"]) * rs
        page = page_of(sheet)
        try:
            img = cut(renders[sheet], [v * rs for v in lay["boxes"][row["box"]]], k, page == "px")
        except SystemExit as e:
            raise SystemExit(f"{e} ({shape})") from None
        return page, img, int(round(k))

    out = {}
    for wid, w in sorted(cfg.items()):
        shape = f"nunchaku_{NUNCHAKU_FRAME}" if w["shape"] == "nunchaku" else w["shape"]
        page, img, k = one(shape)
        ramp = W.RAMPS.get(w.get("ramp")) if w.get("ramp") else None
        if ramp and page == "px":
            img = W.recolour_all(img, ramp) if w.get("metal") else W.recolour(img, ramp)
        out[wid] = (page, img, k)
    for shape in extra:
        out[shape] = one(shape)
    return out


def pack(items: list[tuple[str, np.ndarray]], width: int) -> tuple[np.ndarray, dict[str, tuple[int, int]]]:
    """Shelves by height then id, GUTTER px round every frame: (page RGBA, {id: (x, y)})."""
    order = sorted(items, key=lambda t: (-t[1].shape[0], t[0]))
    x, y, sh, pos = GUTTER, GUTTER, 0, {}
    for key, img in order:
        h, w = img.shape[:2]
        if x + w + GUTTER > width and x > GUTTER:
            x, y, sh = GUTTER, y + sh + GUTTER, 0
        pos[key] = (x, y)
        x += w + GUTTER
        sh = max(sh, h)
    page = np.zeros((y + sh + GUTTER, width, 4), np.uint8)
    for key, img in order:
        px, py = pos[key]
        page[py:py + img.shape[0], px:px + img.shape[1]] = img
    return page, pos


def build(out_dir: Path) -> list[str]:
    ps = portraits()
    frames, log = {}, []
    out_dir.mkdir(parents=True, exist_ok=True)
    for page, file in PAGES.items():
        items = [(wid, img) for wid, (p, img, _) in ps.items() if p == page]
        width = max(PAGE_W[page], max(img.shape[1] for _, img in items) + 2 * GUTTER)
        sheet, pos = pack(items, width)
        Image.fromarray(sheet).save(out_dir / file, optimize=False)
        for wid, img in items:
            frames[wid] = {"page": page, "x": pos[wid][0], "y": pos[wid][1], "w": int(img.shape[1]),
                           "h": int(img.shape[0]), "artPx": ps[wid][2]}
        log.append(f"{file}: {len(items)} weapons, {sheet.shape[1]} x {sheet.shape[0]}")
    (out_dir / META).write_text(json.dumps({"version": 1, "pages": PAGES, "frames": dict(sorted(frames.items()))},
                                           indent=1) + "\n")
    return log


def page_faults(meta: dict, pages: dict[str, np.ndarray]) -> list[str]:
    """The checks on built pages: every weapon of items.yaml has a frame and no other id does; every frame inside its
    page; no pink edge (part-transparent px only: opaque purple is the art's own); no cyan left of a grip dot."""
    fails = []
    ids, have = set(weapon_ids()), set(meta["frames"])
    fails += [f"{i}: a weapon of items.yaml without a portrait" for i in sorted(ids - have)]
    fails += [f"{i}: a portrait without a weapon in items.yaml" for i in sorted(have - ids)]
    for wid, f in sorted(meta["frames"].items()):
        a = pages[f["page"]]
        if f["x"] < 0 or f["y"] < 0 or f["x"] + f["w"] > a.shape[1] or f["y"] + f["h"] > a.shape[0] or f["w"] < 1 or f["h"] < 1:
            fails.append(f"{wid}: its frame leaves the page")
            continue
        img = a[f["y"]:f["y"] + f["h"], f["x"]:f["x"] + f["w"]].astype(int)
        r, g, b, al = (img[..., i] for i in range(4))
        if ((al > 0) & (al < 255) & (r > 150) & (b > 150) & (g < 120)).any():
            fails.append(f"{wid}: a pink edge px (magenta fringe)")
        if ((al > 0) & (r < 90) & (g > 180) & (b > 180)).any():
            fails.append(f"{wid}: a cyan px (the grip dot)")
        if not (al[0] > 0).any() or not (al[-1] > 0).any() or not (al[:, 0] > 0).any() or not (al[:, -1] > 0).any():
            fails.append(f"{wid}: its frame is not cropped to the weapon")
    return fails


def check() -> list[str]:
    fails = []
    with tempfile.TemporaryDirectory() as t:
        build(Path(t))
        for f in (*PAGES.values(), META):
            if not (LIVE / f).exists() or (Path(t) / f).read_bytes() != (LIVE / f).read_bytes():
                fails.append(f"{f}: does not rebuild byte for byte (build_assets.py weapon_portraits)")
    if (LIVE / META).exists():
        meta = json.loads((LIVE / META).read_text())
        fails += page_faults(meta, {p: np.asarray(Image.open(LIVE / f).convert("RGBA")) for p, f in PAGES.items()})
    return fails


def fit_scale(page: str, w: int, h: int, art_px: int, area: tuple[int, int]) -> float:
    """The display scale of a frame in `area` (the twin of src/ui/itemDetail/portraitScale.ts): the pixel page a whole
    number of display px per art px, at most twice the sheet's; the soft page a uniform fit, at most 2."""
    fit = min(area[0] / w, area[1] / h)
    if page == "px":
        return float(max(1, min(2 * art_px, int(fit))))
    return min(2.0, fit)


def _shown(page: str, img: np.ndarray, art_px: int, area: tuple[int, int]) -> Image.Image:
    s = fit_scale(page, img.shape[1], img.shape[0], art_px, area)
    size = (max(1, round(img.shape[1] * s)), max(1, round(img.shape[0] * s)))
    im = Image.fromarray(img)
    if page == "px":
        return im.resize(size, Image.Resampling.NEAREST)
    pm = np.asarray(im).astype(np.float64)                 # premultiplied, as the GPU filters it
    pm[..., :3] *= pm[..., 3:] / 255
    big = np.asarray(Image.fromarray(np.rint(pm).astype(np.uint8)).resize(size, Image.Resampling.BILINEAR)).astype(np.float64)
    big[..., :3] = np.where(big[..., 3:] > 0, big[..., :3] * 255 / np.maximum(big[..., 3:], 1), 0)
    return Image.fromarray(np.clip(np.rint(big), 0, 255).astype(np.uint8))


def review(out: Path | None = None) -> Path:
    """The contact sheet: every portrait at the shop's display size on magenta, with the `nunchaku_rest` alternative."""
    out = out or wip_dir("review", "item-detail")
    out.mkdir(parents=True, exist_ok=True)
    ps = portraits(extra=("nunchaku_rest",))
    order = [i for i in weapon_ids() if i in ps] + ["nunchaku_rest"]
    cols, cw, ch = 3, SHOP_AREA[0] + 16, SHOP_AREA[1] + 30
    rows = -(-len(order) // cols)
    sheet = Image.new("RGB", (cols * cw, rows * ch), (255, 0, 255))
    dr = ImageDraw.Draw(sheet)
    for n, wid in enumerate(order):
        page, img, k = ps[wid]
        big = _shown(page, img, k, SHOP_AREA)
        x, y = (n % cols) * cw, (n // cols) * ch
        s = fit_scale(page, img.shape[1], img.shape[0], k, SHOP_AREA)
        dr.text((x + 6, y + 4), f"{wid}{' (alternative)' if wid == 'nunchaku_rest' else ''}  [{page} x{s:g}]", fill=(255, 255, 255))
        sheet.paste(big, (x + 8 + (SHOP_AREA[0] - big.width) // 2, y + 22 + (SHOP_AREA[1] - big.height) // 2), big)
    p = out / "weapon_portraits_contact.png"
    sheet.save(p)
    return p


def selftest() -> list[str]:
    fails = []
    # a soft-edged bar with a cyan dot in the handle, a tip that leaves the box, and a neighbour 8 px under the box
    rgb = np.zeros((120, 200, 3), np.float64) + MAGENTA
    rgb[40:52, 20:150] = (200, 200, 210)
    rgb[40:52, 150:180] = (120, 70, 30)
    rgb[42:50, 160:168] = (0, 255, 255)
    rgb[30:40, 60:66] = (200, 200, 210)                    # the tip, above the box top (36)
    rgb[66:74, 20:180] = (10, 200, 10)                     # the neighbour
    soft = np.asarray(Image.fromarray(rgb.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    box = (16, 36, 184, 58)
    img = cut(soft, box, 8.0, False)
    al = img[..., 3]
    if img.shape[0] > 30 or img.shape[0] < 20:
        fails.append(f"crop: the cut is {img.shape[0]} px tall (the tip whole, the neighbour left out: 22 to 26)")
    if ((al > 0) & (img[..., 1] > 150) & (img[..., 0] < 60)).any():
        fails.append("crop: the neighbour came along")
    if ((al > 0) & (img[..., 0] < 90) & (img[..., 1] > 180) & (img[..., 2] > 180)).any():
        fails.append("dot: cyan left")
    part = (al > 0) & (al < 255)
    if not part.any() or (part & (img[..., 0] > 150) & (img[..., 2] > 150) & (img[..., 1] < 120)).any():
        fails.append("soft edge: a part-transparent edge with no pink px")
    hy, hx = img.shape[0] - 8, img.shape[1] - 20            # the middle of where the dot was: the handle's brown
    if np.abs(img[hy, hx, :3].astype(int) - (120, 70, 30)).max() > 12:
        fails.append(f"dot: the handle is {tuple(img[hy, hx, :3])} where the dot was, want about (120, 70, 30)")
    # the hard cut: an 8 px grid bar comes back at one px per art px, the dot gone
    hard = np.zeros((96, 240, 3), np.uint8) + np.array([255, 0, 255], np.uint8)
    hard[40:64, 24:184] = (16, 16, 16)
    hard[48:56, 32:120] = (200, 200, 210)
    hard[48:56, 120:176] = (120, 70, 30)
    hard[48:56, 136:152] = (0, 255, 255)
    nat = cut(hard, (16, 32, 200, 72), 8.0, True)
    if nat.shape[:2] != (3, 20) or np.abs(nat[1, 14:16, :3].astype(int) - (120, 70, 30)).max() > 6:
        fails.append(f"hard cut: {nat.shape[1]} x {nat.shape[0]} art px, the dot's two px {nat[1, 14:16, :3].tolist()}")
    # a dot at a stick's end: the outline cap is not smeared into the stick
    end = hard.copy()
    end[48:56, 136:152] = (120, 70, 30)
    end[48:56, 160:176] = (0, 255, 255)
    nat = cut(end, (16, 32, 200, 72), 8.0, True)
    if np.abs(nat[1, 17:19, :3].astype(int) - (120, 70, 30)).max() > 6:
        fails.append(f"dot at the end: {nat[1, 17:19, :3].tolist()}, want the stick's colour")
    if fit_scale("px", 51, 11, 8, SHOP_AREA) != 12 or fit_scale("px", 20, 3, 8, SHOP_AREA) != 16 \
            or fit_scale("soft", 446, 100, 8, SHOP_AREA) != 648 / 446 or fit_scale("soft", 100, 40, 8, SHOP_AREA) != 2:
        fails.append("fit_scale: whole numbers up to 2 x artPx on the pixel page, at most 2 on the soft page")
    page, pos = pack([("a", np.full((4, 6, 4), 255, np.uint8)), ("b", np.full((9, 5, 4), 255, np.uint8))], 20)
    if pos != {"b": (2, 2), "a": (9, 2)} or page.shape[:2] != (13, 20) or page[:, 7:9].any():
        fails.append(f"pack: {pos}, page {page.shape[:2]}")
    meta = {"frames": {"x": {"page": "px", "x": 0, "y": 0, "w": 40, "h": 4, "artPx": 8}}}
    import unittest.mock as M
    with M.patch(f"{__name__}.weapon_ids", return_value=["x", "y"]):
        got = page_faults(meta, {"px": np.zeros((8, 16, 4), np.uint8)})
    if got != ["y: a weapon of items.yaml without a portrait", "x: its frame leaves the page"]:
        fails.append(f"page_faults: {got}")
    return fails


def main(argv: list[str]) -> int:
    if argv[:1] == ["check"]:
        f = check()
        print("\n".join(f) or "weapon_portraits: OK")
        return 1 if f else 0
    if argv[:1] == ["selftest"]:
        f = selftest()
        print("\n".join(f) or "weapon_portrait selftest: OK")
        return 1 if f else 0
    if argv[:1] == ["review"]:
        print(review(Path(argv[1]) if len(argv) > 1 else None))
        return 0
    if argv[:1] == ["build"]:
        print("\n".join(build(Path(argv[1]) if len(argv) > 1 else LIVE)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
