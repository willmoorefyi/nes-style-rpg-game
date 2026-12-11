"""The depth layers under five of playtest fix 4's boss crossings (docs/CLASSIC_SITES_PLAN.md "Playtest fix 4
(cs-r4-boss)", CS-L164; tools/depth_bake.py): the Star Vaults' well of stars, the Windworks' open sky, the Drowned
Galleon's broken well, Hrimfell's frozen chasm and Castle Nocturne's drop under the rose gallery.

  python3 -I assets-src/gen/r4b_depth_art.py              # write assets/sprites/depth/<site>_{far,mid}.png
  python3 -I assets-src/gen/r4b_depth_art.py --check      # the committed layers rebuild byte for byte
  python3 -I assets-src/gen/r4b_depth_art.py --add PACK   # record each job's render under PACK/renders/<job>/

The pieces are the user's ChatGPT renders through the Drive pipeline (jobs r4depth-sky / -hold / -castle, tracked in
gen/user_art/r4b_depth/ with their layout.json boxes and sha256 in recipe.yaml), keyed on magenta and brought to native
px by the majority colour per native pixel (cs2_art_sheets.assign / native), as gen/depth_art.py does for the Deepmine.
Per site two tileable 512 x 512 layers, with no randomness (fixed placements, wrapped at the tile's edges):
  - `<site>_far` (factor 0.4, opaque): the place's own pit texture (its `water`: stars, sky, the sea, ice, the moat)
    scaled 8 / 3 so one period spans the tile, darkened and mixed toward the site's haze, with its pieces at half size
    faded into it;
  - `<site>_mid` (factor 0.65, clear between pieces): the pieces at full size, dimmed less.
15-bit colours, binary alpha.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cs2_art_sheets as SH  # noqa: E402
from depth_art import SIZE, half, paste, png_bytes  # noqa: E402

GEN = Path(__file__).resolve().parent
ROOT = GEN.parents[1]
ART = GEN / "user_art" / "r4b_depth"
OUT = ROOT / "assets" / "sprites" / "depth"

# site: (texture sheet, its `water` box, haze rgb, ground keep / haze mix, piece dim (keep, haze) far / mid)
SITES = {
    "vaults": ("cs7_textures", (768, 768, 192, 192), (14, 14, 40), (0.85, 0.30), (0.60, 0.35), (0.70, 0.20)),
    "windworks": ("cs7_textures", (768, 1008, 192, 192), (128, 156, 204), (0.80, 0.35), (0.75, 0.40), (0.85, 0.20)),
    "galleon": ("cs6_textures", (768, 288, 192, 192), (10, 24, 26), (0.55, 0.40), (0.65, 0.35), (0.85, 0.15)),
    "hrimfell": ("cs6_textures", (768, 528, 192, 192), (16, 30, 56), (0.50, 0.45), (0.60, 0.35), (0.70, 0.22)),
    "nocturne": ("cs7_textures", (768, 528, 192, 192), (34, 30, 52), (0.85, 0.35), (0.75, 0.30), (0.90, 0.12)),
}
# site: (far placements at half size, mid placements at full size): (piece, x, y) on the 512 tile, top-left native px
PLACE = {
    "vaults": ([("crystal_shards", 30, 40), ("star_cluster", 280, 20), ("ringed_world", 400, 230), ("star_cluster", 90, 300),
                ("crystal_shards", 250, 420), ("ringed_world", 140, 170)],
               [("ringed_world", 40, 60), ("crystal_shards", 300, 120), ("star_cluster", 150, 330), ("crystal_shards", 400, 400)]),
    "windworks": ([("cloud_bank", 20, 30), ("cloud_bank", 300, 120), ("cargo_balloon", 180, 260), ("cloud_bank", 60, 380),
                   ("broken_gantry", 400, 380), ("cloud_bank", 380, 0)],
                  [("cloud_bank", 60, 40), ("broken_gantry", 320, 200), ("cargo_balloon", 120, 330), ("cloud_bank", 380, 420)]),
    "galleon": ([("hull_ribs", 30, 30), ("floating_cargo", 300, 60), ("sunken_anchor", 160, 250), ("floating_cargo", 420, 330),
                 ("hull_ribs", 40, 420), ("sunken_anchor", 380, 180)],
                [("hull_ribs", 60, 50), ("floating_cargo", 330, 170), ("sunken_anchor", 120, 340), ("floating_cargo", 400, 420)]),
    "hrimfell": ([("ice_spires", 30, 40), ("icicle_ledge", 280, 30), ("frozen_ribcage", 160, 230), ("ice_spires", 420, 300),
                  ("icicle_ledge", 60, 420), ("ice_spires", 330, 160)],
                 [("ice_spires", 50, 60), ("frozen_ribcage", 320, 150), ("icicle_ledge", 140, 340), ("ice_spires", 400, 400)]),
    "nocturne": ([("courtyard_well", 40, 40), ("ruined_arch", 300, 40), ("tower_top", 170, 230), ("bat_flock", 420, 260),
                  ("courtyard_well", 60, 420), ("ruined_arch", 360, 400)],
                 [("buttress", 40, 50), ("gargoyle_ledge", 320, 120), ("tower_top", 150, 320), ("bat_flock", 400, 400),
                  ("buttress", 260, 420)]),
}
LAMP = (200, 120, 120, 110)                                    # r >=, g >=, b <=, r - b >=: warm lamp px kept bright


def recipe() -> dict:
    return yaml.safe_load((ART / "recipe.yaml").read_text()) if (ART / "recipe.yaml").is_file() else {"sheets": []}


def pieces() -> dict[str, np.ndarray]:
    """Every recorded piece, `<site>_<name>` -> RGBA at native px (the render's sha256 checked first)."""
    out: dict[str, np.ndarray] = {}
    for sheet in recipe()["sheets"]:
        png = ART / sheet["file"]
        digest = hashlib.sha256(png.read_bytes()).hexdigest()
        if digest != sheet["sha256"]:
            raise SystemExit(f"r4b_depth_art: {png.name} changed (sha256 {digest[:12]}, recipe {sheet['sha256'][:12]})")
        rgb = np.asarray(Image.open(png).convert("RGB"))
        boxes = json.loads((ART / sheet["layout"]).read_text())["pieces"]
        masks = SH.assign(rgb, boxes)
        for b in boxes:
            cw, ch = b["cells"]
            out[b["piece"]], _ = SH.native(rgb, masks[b["n"]], b["box"], cw, ch)
    return out


def dim(p: np.ndarray, keep: float, haze: float, tint: tuple[int, int, int]) -> np.ndarray:
    """A piece faded into the depth: colour x keep, mixed `haze` toward the site's haze; warm lamp px kept bright."""
    out = p.copy()
    rgb = p[..., :3].astype(np.float32)
    faded = rgb * keep * (1 - haze) + np.array(tint, np.float32) * haze
    r, g, b = (p[..., i].astype(np.int32) for i in range(3))
    lit = (r >= LAMP[0]) & (g >= LAMP[1]) & (b <= LAMP[2]) & (r - b >= LAMP[3])
    faded[lit] = rgb[lit]
    out[..., :3] = SH.snap15(faded)
    return out


def ground(site: str) -> np.ndarray:
    """The far floor: the place's pit texture (192 px, seamless) scaled 8 / 3 by nearest, darkened and hazed."""
    sheet, (x, y, w, h), tint, (keep, mix), _, _ = SITES[site]
    tex = np.asarray(Image.open(GEN / "approved" / "town" / f"{sheet}.png").convert("RGB"))[y:y + h, x:x + w]
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    base = tex[(yy * h // SIZE) % h, (xx * w // SIZE) % w].astype(np.float32)
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[..., :3] = SH.snap15(base * keep * (1 - mix) + np.array(tint, np.float32) * mix)
    out[..., 3] = 255
    return out


def compose(ps: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    layers = {}
    for site, (_, _, tint, _, dfar, dmid) in SITES.items():
        far, mid = ground(site), np.zeros((SIZE, SIZE, 4), np.uint8)
        fars, mids = PLACE[site]
        for name, x, y in fars:
            paste(far, dim(half(ps[f"{site}_{name}"]), *dfar, tint), x, y)
        for name, x, y in mids:
            paste(mid, dim(ps[f"{site}_{name}"], *dmid, tint), x, y)
        layers[f"{site}_far"], layers[f"{site}_mid"] = far, mid
    return layers


def add(pack: Path) -> list[str]:
    """Record each job's one render under `pack/renders/<job>/` with its layout (pack/jobs/<job>/layout.json)."""
    ART.mkdir(parents=True, exist_ok=True)
    sheets = []
    for job in sorted(p.name for p in (pack / "renders").iterdir() if p.is_dir()):
        got = sorted(f for f in (pack / "renders" / job).glob("*.png") if re.search(r"-[0-9a-f]{12}\.png$", f.name))
        if len(got) != 1:
            raise SystemExit(f"r4b_depth_art: {job} holds {len(got)} renders, wanted 1")
        shutil.copyfile(got[0], ART / f"{job}.png")
        shutil.copyfile(pack / "jobs" / job / "layout.json", ART / f"{job}.layout.json")
        sheets.append({"job": job, "file": f"{job}.png", "layout": f"{job}.layout.json", "render": got[0].name,
                       "sha256": hashlib.sha256((ART / f"{job}.png").read_bytes()).hexdigest()})
    head = ("# Playtest fix 4 (CS-L164): the depths under five boss crossings. The user's ChatGPT renders through the Drive\n"
            "# pipeline (~/temp/ff-game/tools/gdrive_jobs.py; packs ~/temp/ff-game/r4/cs-r4-boss/depth/jobs/), self-approved.\n"
            "# Cut and composed by gen/r4b_depth_art.py into assets/sprites/depth/<site>_{far,mid}.png.\n")
    (ART / "recipe.yaml").write_text(head + yaml.safe_dump({"date": "2026-12-11", "tool": "chatgpt (Drive pipeline)",
                                                            "key": [255, 0, 255], "sheets": sheets}, sort_keys=False))
    return [s["job"] for s in sheets]


def main(argv: list[str]) -> int:
    if argv[:1] == ["--add"]:
        print("r4b_depth_art: recorded", ", ".join(add(Path(argv[1]).expanduser())))
        return 0
    layers = compose(pieces())
    bad = 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, a in layers.items():
        path = OUT / f"{name}.png"
        data = png_bytes(a)
        if "--check" in argv:
            ok = path.is_file() and path.read_bytes() == data
            print(f"r4b_depth_art: {name} {'OK' if ok else 'DIFFERS'}")
            bad += not ok
        else:
            path.write_bytes(data)
            print(f"r4b_depth_art: wrote {path.relative_to(ROOT)} ({a.shape[1]}x{a.shape[0]})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
