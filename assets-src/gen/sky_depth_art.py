"""The Sky Castle's cloud sea as parallax depth layers (docs/CLASSIC_SITES_PLAN.md "Classic playtest fix (2026-12-12)",
CS-L352; tools/depth_bake.py, src/rendering/DepthLayers.ts): the open sky beside the walkways of sky-castle-1f, -2f
and -5f is void over three layers that move at different speeds as the camera does.

  python3 -I assets-src/gen/sky_depth_art.py              # write assets/sprites/depth/skycastle_{far,mid,near}.png
  python3 -I assets-src/gen/sky_depth_art.py --check      # the committed layers rebuild byte for byte
  python3 -I assets-src/gen/sky_depth_art.py --add JOBDIR LAYOUT   # record the job's one render and its layout

The cloud pieces are the user's ChatGPT render through the Drive pipeline (job cfb-sky-clouds, tracked in
gen/user_art/sky_depth/ with its layout.json boxes and sha256 in recipe.yaml), keyed on magenta and brought to native
px by the majority colour per native pixel (cs2_art_sheets.assign / native), as gen/r4b_depth_art.py does. Three
tileable 512 x 512 layers, no randomness (fixed placements, wrapped at the tile's edges):
  - `skycastle_far` (factor 0.2, opaque): the castle's own sky texture (clt_sky_tech_water, the old `~` cells) scaled
    8 / 3, hazed toward the sky's blue, with cloud pieces at half size faded into it;
  - `skycastle_mid` (factor 0.45, clear between pieces): cloud banks at full size, lightly hazed;
  - `skycastle_near` (factor 0.7, clear between pieces): a few wisps and puffs at full colour.
15-bit colours, binary alpha.
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cs2_art_sheets as SH  # noqa: E402
from depth_art import SIZE, half, paste, png_bytes  # noqa: E402
from r4b_depth_art import dim  # noqa: E402

GEN = Path(__file__).resolve().parent
ROOT = GEN.parents[1]
ART = GEN / "user_art" / "sky_depth"
OUT = ROOT / "assets" / "sprites" / "depth"

TEX = ("cl_sky_textures", (768, 48, 192, 192))              # clt_sky_tech_water
HAZE = (150, 186, 232)                                        # the sky's pale blue
GROUND = (0.95, 0.30)                                         # far floor: keep, haze mix
DIM = {"far": (1.0, 0.30), "mid": (0.95, 0.18), "near": (1.0, 0.0)}
# layer: (piece, x, y) on the 512 tile, top-left native px; far pieces are at half size
PLACE = {
    "far": [("sky_cloud_bank_large", 20, 30), ("sky_cloud_bank", 300, 90), ("sky_cloud_tower", 170, 250),
            ("sky_cloud_drift", 420, 300), ("sky_cloud_bank_large", 60, 410), ("sky_cloud_bank", 380, 10),
            ("sky_cloud_drift", 250, 160)],
    "mid": [("sky_cloud_bank_large", 40, 40), ("sky_cloud_tower", 320, 180), ("sky_cloud_bank", 110, 300),
            ("sky_cloud_drift", 380, 400)],
    "near": [("sky_cloud_wisp", 60, 150), ("sky_cloud_puff", 330, 60), ("sky_cloud_wisp", 280, 360),
             ("sky_cloud_puff", 40, 440)],
}


def recipe() -> dict:
    return yaml.safe_load((ART / "recipe.yaml").read_text())


def pieces() -> dict[str, np.ndarray]:
    """Every recorded piece -> RGBA at native px (the render's sha256 checked first)."""
    import json
    out: dict[str, np.ndarray] = {}
    for sheet in recipe()["sheets"]:
        png = ART / sheet["file"]
        digest = hashlib.sha256(png.read_bytes()).hexdigest()
        if digest != sheet["sha256"]:
            raise SystemExit(f"sky_depth_art: {png.name} changed (sha256 {digest[:12]}, recipe {sheet['sha256'][:12]})")
        rgb = np.asarray(Image.open(png).convert("RGB"))
        boxes = json.loads((ART / sheet["layout"]).read_text())["pieces"]
        masks = SH.assign(rgb, boxes)
        for b in boxes:
            cw, ch = b["cells"]
            out[b["piece"]], _ = SH.native(rgb, masks[b["n"]], b["box"], cw, ch)
    return out


def ground() -> np.ndarray:
    """The far floor: the castle's sky texture (192 px, seamless) scaled 8 / 3 by nearest, hazed."""
    sheet, (x, y, w, h) = TEX
    tex = np.asarray(Image.open(GEN / "approved" / "town" / f"{sheet}.png").convert("RGB"))[y:y + h, x:x + w]
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    base = tex[(yy * h // SIZE) % h, (xx * w // SIZE) % w].astype(np.float32)
    keep, mix = GROUND
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[..., :3] = SH.snap15(base * keep * (1 - mix) + np.array(HAZE, np.float32) * mix)
    out[..., 3] = 255
    return out


def compose(ps: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    layers = {"far": ground(), "mid": np.zeros((SIZE, SIZE, 4), np.uint8), "near": np.zeros((SIZE, SIZE, 4), np.uint8)}
    for layer, places in PLACE.items():
        for name, x, y in places:
            p = half(ps[name]) if layer == "far" else ps[name]
            paste(layers[layer], dim(p, *DIM[layer], HAZE), x, y)
    return {f"skycastle_{k}": v for k, v in layers.items()}


def add(job_dir: Path, layout: Path) -> str:
    """Record the job's one render (`<job>-<sha12>.png` under job_dir) and its layout."""
    import re
    got = sorted(f for f in job_dir.glob("*.png") if re.search(r"-[0-9a-f]{12}\.png$", f.name))
    if len(got) != 1:
        raise SystemExit(f"sky_depth_art: {job_dir} holds {len(got)} renders, wanted 1")
    job = "cfb-sky-clouds"
    ART.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(got[0], ART / f"{job}.png")
    shutil.copyfile(layout, ART / f"{job}.layout.json")
    sheet = {"job": job, "file": f"{job}.png", "layout": f"{job}.layout.json", "render": got[0].name,
             "sha256": hashlib.sha256((ART / f"{job}.png").read_bytes()).hexdigest()}
    head = ("# Classic playtest fix (CS-L352): the Sky Castle's cloud sea. The user's ChatGPT render through the Drive\n"
            "# pipeline (~/temp/ff-game/tools/gdrive_jobs.py; pack ~/temp/ff-game/classic_fix/art/packs/cfb-sky-clouds/),\n"
            "# self-approved. Cut and composed by gen/sky_depth_art.py into assets/sprites/depth/skycastle_*.png.\n")
    (ART / "recipe.yaml").write_text(head + yaml.safe_dump({"date": "2026-12-12", "tool": "chatgpt (Drive pipeline)",
                                                            "key": [255, 0, 255], "sheets": [sheet]}, sort_keys=False))
    return got[0].name


def main(argv: list[str]) -> int:
    if argv[:1] == ["--add"]:
        print("sky_depth_art: recorded", add(Path(argv[1]).expanduser(), Path(argv[2]).expanduser()))
        return 0
    bad = 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, a in compose(pieces()).items():
        path = OUT / f"{name}.png"
        data = png_bytes(a)
        if "--check" in argv:
            ok = path.is_file() and path.read_bytes() == data
            print(f"sky_depth_art: {name} {'OK' if ok else 'DIFFERS'}")
            bad += not ok
        else:
            path.write_bytes(data)
            print(f"sky_depth_art: wrote {path.relative_to(ROOT)} ({a.shape[1]}x{a.shape[0]})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
