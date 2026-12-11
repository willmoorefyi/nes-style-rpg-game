"""The depth layers under the Duergar Deepmine B2's Gap (playtest fix 2, 2026-12-10, CS-L150; tools/depth_bake.py).

  python3 -I assets-src/gen/depth_art.py            # write assets/sprites/depth/deepmine_{far,mid}.png
  python3 -I assets-src/gen/depth_art.py --check    # the committed layers rebuild byte for byte

The pieces are the user's ChatGPT renders through the Drive pipeline (jobs fix1210-deepmine-depths-a / -b, tracked in
gen/user_art/depth/ with their layout.json boxes and sha256 in recipe.yaml), keyed on magenta and brought to native px
by the majority colour per native pixel (cs2_art_sheets.assign / native). Two tileable 512 x 512 layers are composed
from them with no randomness (fixed placements, wrapped at the tile's edges so the tiling joins):
  - `deepmine_far` (factor 0.4, opaque): the bottom of the old deep workings far below, the mine ceiling texture
    darkened and hazed blue-grey, with the lower galleries, tunnel mouths, ore trains, spoil heaps and a shack at half
    size, dimmed into the haze; their lamps stay warm.
  - `deepmine_mid` (factor 0.65, clear between pieces): scaffold towers, a winch headframe, a derrick, work platforms,
    a rope bridge, ladders and lantern posts at full size, dimmed less, lamps bright.
15-bit colours, binary alpha.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cs2_art_sheets as SH  # noqa: E402

GEN = Path(__file__).resolve().parent
ROOT = GEN.parents[1]
ART = GEN / "user_art" / "depth"
OUT = ROOT / "assets" / "sprites" / "depth"
SIZE = 512
HAZE = np.array((46, 52, 74), np.float32)            # the deep's blue-grey air

# (piece, x, y) on the 512 tile, top-left in native px; a piece crossing an edge wraps round to the other side
FAR = [("gallery_ledge", 20, 30), ("tunnel_portal", 250, 10), ("ore_train", 300, 150), ("spoil_heap", 90, 190),
       ("miners_shack", 400, 260), ("gallery_ledge", 210, 330), ("tunnel_portal", 20, 380), ("ore_train", 120, 470),
       ("spoil_heap", 450, 420), ("lantern_post", 180, 120), ("lantern_post", 470, 90), ("lantern_post", 330, 440)]
MID = [("scaffold_tower", 30, 40), ("lantern_beam", 170, 20), ("winch_headframe", 300, 60), ("rope_bridge", 120, 230),
       ("derrick_crane", 400, 300), ("ladder_flight", 20, 330), ("work_platform", 170, 380),
       ("lantern_post", 340, 430), ("lantern_post", 470, 170)]


def recipe() -> dict:
    return yaml.safe_load((ART / "recipe.yaml").read_text())


def pieces() -> dict[str, np.ndarray]:
    """Every recorded piece, RGBA at native px (the render's sha256 checked first)."""
    out: dict[str, np.ndarray] = {}
    for sheet in recipe()["sheets"]:
        png = ART / sheet["file"]
        digest = hashlib.sha256(png.read_bytes()).hexdigest()
        if digest != sheet["sha256"]:
            raise SystemExit(f"depth_art: {png.name} changed (sha256 {digest[:12]}, recipe {sheet['sha256'][:12]})")
        rgb = np.asarray(Image.open(png).convert("RGB"))
        boxes = yaml.safe_load((ART / sheet["layout"]).read_text())["pieces"]
        masks = SH.assign(rgb, boxes)
        for b in boxes:
            cw, ch = b["cells"]
            out[b["piece"]], _ = SH.native(rgb, masks[b["n"]], b["box"], cw, ch)
    return out


def half(p: np.ndarray) -> np.ndarray:
    """A piece at half size: per 2 x 2 block the majority opaque colour (opaque when two or more px are)."""
    h, w = p.shape[0] // 2, p.shape[1] // 2
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            blk = p[2 * y:2 * y + 2, 2 * x:2 * x + 2].reshape(-1, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) < 2:
                continue
            cols, cnt = np.unique(op[:, :3], axis=0, return_counts=True)
            out[y, x, :3] = cols[int(np.argmax(cnt))]
            out[y, x, 3] = 255
    return out


def lamp(rgb: np.ndarray) -> np.ndarray:
    """The lamp px: bright and warm (lantern glass, a lit window)."""
    r, g, b = (rgb[..., i].astype(np.int32) for i in range(3))
    return (r >= 200) & (g >= 120) & (b <= 120) & (r - b >= 110)


def dim(p: np.ndarray, keep: float, haze: float, lamps: float) -> np.ndarray:
    """A piece faded into the deep: colour x keep, mixed `haze` toward the haze; lamp px only x lamps."""
    out = p.copy()
    rgb = p[..., :3].astype(np.float32)
    faded = rgb * keep * (1 - haze) + HAZE * haze
    lit = lamp(p[..., :3])
    faded[lit] = rgb[lit] * lamps
    out[..., :3] = SH.snap15(faded)
    return out


def paste(tile: np.ndarray, p: np.ndarray, x: int, y: int) -> None:
    """Paste an RGBA piece at (x, y), wrapping round the tile's edges (opaque px only)."""
    ys, xs = np.nonzero(p[..., 3] > 0)
    tile[(ys + y) % SIZE, (xs + x) % SIZE] = p[ys, xs]


def ground() -> np.ndarray:
    """The far floor: the mine ceiling texture (192 px, seamless) scaled 8 / 3 by nearest, so one period spans the
    512 tile and the tiling joins, darkened and hazed, a little lighter toward the tile's top and bottom rows."""
    sheet = np.asarray(Image.open(GEN / "approved" / "town" / "cs3_textures.png").convert("RGB"))
    x, y, w, h = recipe()["ground"]
    tex = sheet[y:y + h, x:x + w].astype(np.float32)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    base = tex[(yy * h // SIZE) % h, (xx * w // SIZE) % w]
    glow = 0.30 + 0.08 * np.cos((yy / SIZE) * 2 * np.pi)[..., None]
    rgb = base * glow * 0.55 + HAZE * 0.45
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[..., :3] = SH.snap15(rgb)
    out[..., 3] = 255
    return out


def compose(ps: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    far = ground()
    for name, x, y in FAR:
        paste(far, dim(half(ps[name]), 0.60, 0.32, 0.90), x, y)
    mid = np.zeros((SIZE, SIZE, 4), np.uint8)
    for name, x, y in MID:
        paste(mid, dim(ps[name], 0.55, 0.25, 1.0), x, y)
    return {"deepmine_far": far, "deepmine_mid": mid}


def png_bytes(a: np.ndarray) -> bytes:
    import io
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, "PNG", optimize=False, compress_level=9)
    return buf.getvalue()


def main(argv: list[str]) -> int:
    layers = compose(pieces())
    bad = 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, a in layers.items():
        path = OUT / f"{name}.png"
        data = png_bytes(a)
        if "--check" in argv:
            ok = path.is_file() and path.read_bytes() == data
            print(f"depth_art: {name} {'OK' if ok else 'DIFFERS'}")
            bad += not ok
        else:
            path.write_bytes(data)
            print(f"depth_art: wrote {path.relative_to(ROOT)} ({a.shape[1]}x{a.shape[0]})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
