"""Pass TDU (user ruling 2026-12-06): Onrac's and Gaia's town props from the user's own ChatGPT renders.

The user rendered six prop sheets in ChatGPT from the packs in $TF_WIP_DIR/archive/job-packs/prop_packs/ (one prompt per
sheet; the Bedrock props of pass TD as the numbered layout reference). They are tracked in
gen/user_art/props_td/<pack>.png and read here; no AI call. Each render is true pixel art on an exact grid (PITCH screen
px per art px, every block one colour) on a flat #FF00FF background, drawn at the game's own scale, so a prop is decoded
without resampling:

  - the figures are the 8-connected pieces of non-magenta px, in reading order over the pack's `rows`; their count
    must equal the pack's prop list;
  - the grid pitch is the commonest colour-run length of the sheet, its phase per figure the commonest edge column /
    row mod the pitch; every block must be uniform (one colour), so nothing is guessed;
  - each block's centre px is the art px, snapped to 15 bits; alpha binary (the figure's own mask);
  - the figure is placed in its footprint (cells x 48 px) centred, its bottom on the second-last row (the Bedrock
    cut's `bottom_pad` 1); a figure larger than its footprint is refused.

town_dress_cut.py builds approved/town/props_td from these frames (the Bedrock picks of gen/town_dress_spec.py SPEC keep
only the sheet's layout); `check` re-imports every render and rebuilds the committed sheet byte for byte.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from gen import user_grid as UG

HERE = Path(__file__).resolve().parent
ART = HERE / "user_art" / "props_td"
T = 48
KEY = (255, 0, 255)
APPROVED = "2026-12-06"

# pack -> (sha256 of the tracked render, rows of the layout, the props in reading order)
PACKS: dict[str, tuple[str, int, list[str]]] = {
    "onrac_small": ("b29924d55606f6d7e0154b97ddfa440d61f4946864c9b79a6de8f373ba3d704d", 2,
                    ["onr_crabpots", "onr_ropecoil", "onr_anchor", "onr_buoys",
                     "onr_tarpot", "onr_bollard", "onr_fishbasket", "onr_kelpbarrel"]),
    "onrac_large": ("d578ad725d99fdb7770a0442afc69aafb08ccd81a85450e7daf72bf75111fbe0", 2,
                    ["onr_netframe", "onr_whalebone", "onr_fishstall", "onr_shrine"]),
    "onrac_mixed": ("90f4c42486cf3e54753de19771cff56c0b673ce1b96460dc1b29daa32274ea39", 1,
                    ["onr_codrack", "onr_figurehead", "onr_oars", "onr_rowboat"]),
    "gaia_small": ("2eb83d35cac1abcdbc228ae3301258d183ad4a3a822f3ca5ddaba426cfb3c3ba", 2,
                   ["gai_cairn", "gai_heather", "gai_skep", "gai_wool",
                    "gai_spinwheel", "gai_ropecoil", "gai_millstone", "gai_herbs"]),
    "gaia_tall": ("fe9d7b9eecac34b85d4e8e2841477b20c448ac6f96db06891aace68c6893d213", 1,
                  ["gai_chimes", "gai_vane", "gai_windsock", "gai_barometer"]),
    "gaia_wide": ("5fb45046d82a7080020132f08c6c35d17829a4cd4730c137ea7cbd42eee9d33d", 3,
                  ["gai_drystone", "gai_trough", "gai_flagline"]),
}
PACK_OF = {pid: (pack, i) for pack, (_, _, ids) in PACKS.items() for i, pid in enumerate(ids)}


def decode(pack: str) -> dict[str, dict]:
    """pack -> {prop id: {"frame": RGBA footprint image, "pitch", "art_px": [w, h], "index"}}; raises on a defect
    (gen/user_grid.py; a prop over its footprint is refused, not shrunk)."""
    from gen.town_dress_spec import SPEC
    sha, nrows, ids = PACKS[pack]
    got = UG.decode(ART / f"{pack}.png", sha, nrows, [(pid, SPEC[pid][2]) for pid in ids], tag="town_dress_user")
    return {pid: {k: v for k, v in f.items() if k != "shrink"} for pid, f in got.items()}


def frames() -> dict[str, dict]:
    return {pid: f for pack in PACKS for pid, f in decode(pack).items()}


def record(pid: str, f: dict) -> dict:
    pack, _ = PACK_OF[pid]
    return {"source": "user", "pack": pack, "file": f"assets-src/gen/user_art/props_td/{pack}.png",
            "sha256": PACKS[pack][0], "index": f["index"], "pitch": f["pitch"], "art_px": f["art_px"]}


def check(meta: dict) -> str | None:
    """The style lock of the user prop sheet (selftest dispatch, field_user.user_check): every render matches its
    sha256 and re-imports cleanly, and the committed sheet rebuilds byte for byte. None when it holds, else why."""
    from gen import town_dress_cut as TDC
    try:
        sheet, built = TDC.build()
    except SystemExit as err:
        return str(err)
    if built["props"] != meta.get("props"):
        return "props_td.json differs from a rebuild"
    png = TDC.OUT.with_suffix(".png")
    if not np.array_equal(np.asarray(Image.open(png).convert("RGBA")), np.asarray(sheet)):
        return "props_td.png differs from a rebuild"
    return None
