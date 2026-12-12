"""The depth layers under the Mirage Tower's open shaft (classic pass D, docs/CLASSIC_SITES_PLAN.md "Classic pass
tranche D", CS-L291; tools/depth_bake.py): looking down the hollow tower from 2F's bronze bridge, to the sunlit well.

  python3 -I assets-src/gen/cld_depth_art.py              # write assets/sprites/depth/mirage_{far,mid}.png
  python3 -I assets-src/gen/cld_depth_art.py --check      # the committed layers rebuild byte for byte

Nothing new is rendered: the layers are composed from art already approved, as gen/r4b_depth_art.py composes its own
(no randomness; fixed placements, wrapped at the tile's edges), two tileable 512 x 512 layers:
  - `mirage_far` (factor 0.4, opaque): the Mirage set's fifth piece, the shaft void (`clt_mirage_water`, 192 px,
    seamless) scaled 8 / 3 so one period spans the tile, darkened toward the shaft's sand-gold haze, with the tower's
    own fallen masonry (the pack's `masonry_heap`, `fallen_column`, `sand_drift`) at half size faded into it, the well
    floor far below;
  - `mirage_mid` (factor 0.65, clear between pieces): the same pieces at full size, dimmed less, falling past.
15-bit colours, binary alpha.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cs2_art_sheets as SH  # noqa: E402
from depth_art import SIZE, half, paste, png_bytes  # noqa: E402
from r4b_depth_art import dim  # noqa: E402

GEN = Path(__file__).resolve().parent
ROOT = GEN.parents[1]
OUT = ROOT / "assets" / "sprites" / "depth"
TOWN = GEN / "approved" / "town"
HAZE = (46, 32, 14)                                    # the shaft's sand-gold dark
GROUND = (0.55, 0.40)                                  # the void texture: keep, haze mix
DFAR, DMID = (0.55, 0.40), (0.75, 0.22)                # the pieces: (keep, haze) far / mid
FAR = [("masonry_heap", 30, 40), ("sand_drift", 300, 60), ("fallen_column", 170, 240), ("masonry_heap", 400, 300),
       ("sand_drift", 60, 420), ("fallen_column", 330, 150)]
MID = [("fallen_column", 50, 60), ("masonry_heap", 310, 170), ("sand_drift", 140, 340), ("masonry_heap", 400, 420)]


def piece(name: str) -> np.ndarray:
    """A cut Mirage prop (gen/cld_art_cut.py's `mrg_props` sheet), RGBA at native px."""
    import json
    meta = json.loads((TOWN / "mrg_props.json").read_text())
    p = meta["pieces"][name]
    (cx, cy), (cw, ch) = p["at"], p["cells"]
    sheet = np.asarray(Image.open(TOWN / "mrg_props.png").convert("RGBA"))
    return sheet[cy * 48:(cy + ch) * 48, cx * 48:(cx + cw) * 48].copy()


def ground() -> np.ndarray:
    """The far floor: the set's void texture scaled 8 / 3 by nearest, darkened and hazed."""
    import json
    x, y, w, h = json.loads((TOWN / "cl_mirage_textures.json").read_text())["materials"]["clt_mirage_water"]
    tex = np.asarray(Image.open(TOWN / "cl_mirage_textures.png").convert("RGB"))[y:y + h, x:x + w]
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    base = tex[(yy * h // SIZE) % h, (xx * w // SIZE) % w].astype(np.float32)
    keep, mix = GROUND
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[..., :3] = SH.snap15(base * keep * (1 - mix) + np.array(HAZE, np.float32) * mix)
    out[..., 3] = 255
    return out


def compose() -> dict[str, np.ndarray]:
    far, mid = ground(), np.zeros((SIZE, SIZE, 4), np.uint8)
    for name, x, y in FAR:
        paste(far, dim(half(piece(name)), *DFAR, HAZE), x, y)
    for name, x, y in MID:
        paste(mid, dim(piece(name), *DMID, HAZE), x, y)
    return {"mirage_far": far, "mirage_mid": mid}


def main(argv: list[str]) -> int:
    bad = 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, a in compose().items():
        path = OUT / f"{name}.png"
        data = png_bytes(a)
        if "--check" in argv:
            ok = path.is_file() and path.read_bytes() == data
            print(f"cld_depth_art: {name} {'OK' if ok else 'DIFFERS'}")
            bad += not ok
        else:
            path.write_bytes(data)
            print(f"cld_depth_art: wrote {path.relative_to(ROOT)} ({a.shape[1]}x{a.shape[0]})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
