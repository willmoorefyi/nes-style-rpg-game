"""Pass ID / pass IA: the card pictures that are cut from the battle weapon shapes (gen/user_art/weapons,
gen/weapon_shapes.yaml, gen/weapons.yaml), and how a card picture is shown. A weapon has such a picture until its
card-only picture is recorded in gen/item_art.yaml; the pages, the build and the checks are gen/item_portrait.py.

  python3 -I assets-src/gen/weapon_portrait.py selftest    # the grip-dot fill, the hard cut, fit_scale

Two kinds, because one texture has one scale mode:
  px    the hard-edged sheets (PIXEL_SHEETS): the art-pixel grid as weapon_cut cuts it (one px per art px, binary
        alpha), drawn by the game at a whole-number scale; the recolours (weapons.yaml `ramp`) as the battle atlas
  soft  the soft renders, at source size
Both nunchaku show the `nunchaku_snap` frame; a staff the battle atlas lengthens (`length:`) is shown as it was drawn.
The cyan grip dot is redrawn from the handle (portrait_cut.fill_dot); only these frames are checked for cyan.
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter

from gen import portrait_cut as P
from gen import weapon_cut as W

HERE = Path(__file__).resolve().parent
ITEMS = HERE.parent.parent / "assets" / "data" / "items.yaml"
PIXEL_SHEETS = ("w1", "w2", "w3", "w4")
NUNCHAKU_FRAME = "snap"          # the user's ruling (Q5): both sticks and the chain laid out straight
SHOP_AREA, MENU_AREA = (648, 150), (796, 220)
WINDOW_BLUE = (0, 0, 128)        # the windows' fill (src/ui/Window.ts)


def page_of(sheet: str) -> str:
    return "px" if sheet in PIXEL_SHEETS else "soft"


def weapon_ids() -> list[str]:
    return [i["id"] for i in yaml.safe_load(ITEMS.read_text()) if i.get("type") == "weapon"]


def portraits(only: set[str] | None = None, extra: tuple[str, ...] = ()) -> dict[str, tuple[str, np.ndarray, int]]:
    """{weapon id: (mode, RGBA, artPx)} for the weapons of weapons.yaml (`only`: just these ids); `extra` adds shapes
    by name (the review's `nunchaku_rest`), keyed by the shape's name."""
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
        mode = page_of(sheet)
        try:
            img = P.cut(renders[sheet], [v * rs for v in lay["boxes"][row["box"]]], k, mode == "px")
        except SystemExit as e:
            raise SystemExit(f"{e} ({shape})") from None
        return mode, img, int(round(k))

    out = {}
    for wid, w in sorted(cfg.items()):
        if only is not None and wid not in only:
            continue
        shape = f"nunchaku_{NUNCHAKU_FRAME}" if w["shape"] == "nunchaku" else w["shape"]
        mode, img, k = one(shape)
        ramp = W.RAMPS.get(w.get("ramp")) if w.get("ramp") else None
        if ramp and mode == "px":
            img = W.recolour_all(img, ramp) if w.get("metal") else W.recolour(img, ramp)
        out[wid] = (mode, img, k)
    for shape in extra:
        out[shape] = one(shape)
    return out


def fit_scale(mode: str, w: int, h: int, art_px: int, area: tuple[int, int]) -> float:
    """The display scale of a frame in `area` (the twin of src/ui/itemDetail/portraitScale.ts): a px frame a whole
    number of display px per art px, at most twice the sheet's; a soft frame a uniform fit, at most 2."""
    fit = min(area[0] / w, area[1] / h)
    if mode == "px":
        return float(max(1, min(2 * art_px, int(fit))))
    return min(2.0, fit)


def shown(mode: str, img: np.ndarray, art_px: int, area: tuple[int, int]) -> Image.Image:
    """`img` as the game draws it in `area` (nearest for px, premultiplied bilinear for soft)."""
    s = fit_scale(mode, img.shape[1], img.shape[0], art_px, area)
    size = (max(1, round(img.shape[1] * s)), max(1, round(img.shape[0] * s)))
    im = Image.fromarray(img)
    if mode == "px":
        return im.resize(size, Image.Resampling.NEAREST)
    pm = np.asarray(im).astype(np.float64)                 # premultiplied, as the GPU filters it
    pm[..., :3] *= pm[..., 3:] / 255
    big = np.asarray(Image.fromarray(np.rint(pm).astype(np.uint8)).resize(size, Image.Resampling.BILINEAR)).astype(np.float64)
    big[..., :3] = np.where(big[..., 3:] > 0, big[..., :3] * 255 / np.maximum(big[..., 3:], 1), 0)
    return Image.fromarray(np.clip(np.rint(big), 0, 255).astype(np.uint8))


def contact(frames: dict[str, tuple[str, np.ndarray, int]], order: list[tuple[str, str]], path: Path,
            bg: tuple[int, int, int] = WINDOW_BLUE) -> Path:
    """The contact sheet: every frame of `order` ([(key, label)]) at the shop's display size on `bg`, with its label."""
    cols, cw, ch = 3, SHOP_AREA[0] + 16, SHOP_AREA[1] + 30
    sheet = Image.new("RGB", (cols * cw, -(-len(order) // cols) * ch), bg)
    dr = ImageDraw.Draw(sheet)
    for n, (key, label) in enumerate(order):
        mode, img, k = frames[key]
        big = shown(mode, img, k, SHOP_AREA)
        x, y = (n % cols) * cw, (n // cols) * ch
        s = fit_scale(mode, img.shape[1], img.shape[0], k, SHOP_AREA)
        dr.text((x + 6, y + 4), f"{label}  [{mode} x{s:g}]", fill=(255, 255, 255))
        sheet.paste(big, (x + 8 + (SHOP_AREA[0] - big.width) // 2, y + 22 + (SHOP_AREA[1] - big.height) // 2), big)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return path


def selftest() -> list[str]:
    fails = []
    # a soft-edged bar with a cyan dot in the handle, a tip that leaves the box, and a neighbour 8 px under the box
    rgb = np.zeros((120, 200, 3), np.float64) + P.MAGENTA
    rgb[40:52, 20:150] = (200, 200, 210)
    rgb[40:52, 150:180] = (120, 70, 30)
    rgb[42:50, 160:168] = (0, 255, 255)
    rgb[30:40, 60:66] = (200, 200, 210)                    # the tip, above the box top (36)
    rgb[66:74, 20:180] = (10, 200, 10)                     # the neighbour
    soft = np.asarray(Image.fromarray(rgb.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    box = (16, 36, 184, 58)
    img = P.cut(soft, box, 8.0, False)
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
    nat = P.cut(hard, (16, 32, 200, 72), 8.0, True)
    if nat.shape[:2] != (3, 20) or np.abs(nat[1, 14:16, :3].astype(int) - (120, 70, 30)).max() > 6:
        fails.append(f"hard cut: {nat.shape[1]} x {nat.shape[0]} art px, the dot's two px {nat[1, 14:16, :3].tolist()}")
    # a dot at a stick's end: the outline cap is not smeared into the stick
    end = hard.copy()
    end[48:56, 136:152] = (120, 70, 30)
    end[48:56, 160:176] = (0, 255, 255)
    nat = P.cut(end, (16, 32, 200, 72), 8.0, True)
    if np.abs(nat[1, 17:19, :3].astype(int) - (120, 70, 30)).max() > 6:
        fails.append(f"dot at the end: {nat[1, 17:19, :3].tolist()}, want the stick's colour")
    if fit_scale("px", 51, 11, 8, SHOP_AREA) != 12 or fit_scale("px", 20, 3, 8, SHOP_AREA) != 16 \
            or fit_scale("soft", 446, 100, 8, SHOP_AREA) != 648 / 446 or fit_scale("soft", 100, 40, 8, SHOP_AREA) != 2:
        fails.append("fit_scale: whole numbers up to 2 x artPx for px frames, at most 2 for soft frames")
    return fails


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        _f = selftest()
        print("\n".join(_f) or "weapon_portrait selftest: OK")
        sys.exit(1 if _f else 0)
    print(__doc__)
    sys.exit(2)
