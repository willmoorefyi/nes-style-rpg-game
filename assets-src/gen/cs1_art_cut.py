"""The CS-1 art pack's offline cutter (docs/CLASSIC_SITES_PLAN.md 9.2, pack `cs1`; the user's ChatGPT renders).

  python3 -I assets-src/gen/cs1_art_cut.py            # cut gen/user_art/cs1/*.png -> gen/approved/town/cs1_sites.{png,json}
  python3 -I assets-src/gen/cs1_art_cut.py --check    # rebuild in memory; exit 1 unless the committed sheet matches byte for byte

Each render in `gen/user_art/cs1/` is checked against its recipe (`recipe.yaml`: file, sha256, size in cells, an
optional pad in px), keyed on the exact magenta (255, 0, 255) only (binary alpha: every other pixel is the figure),
snapped to 15-bit colour (the house rule, `pixelize.snap15`) and cut into 48 px cells named `cs1_<piece>_<r>_<c>`.
No pixel is moved but by a recorded pad (the ruined house: 24 px each side, so its door sits on a cell). The sheet
lives under `approved/town/`, so every kit list holding `town` (the site floors, the houses, the world map) loads it
(kit.load_kit).
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / "user_art" / "cs1"
OUT = HERE / "approved" / "town" / "cs1_sites"
T = 48
COLS = 12                                       # sheet width in cells


def snap15(c: np.ndarray) -> np.ndarray:
    v = np.clip(np.round(c / 255.0 * 31.0), 0, 31).astype(np.int32)
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def piece(name: str, rec: dict, key: tuple[int, int, int]) -> Image.Image:
    path = SRC / rec["file"]
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != rec["sha256"]:
        raise SystemExit(f"{name}: {rec['file']} does not match its recipe sha256")
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    l, t, r, b = rec.get("pad") or (0, 0, 0, 0)
    h, w = rgb.shape[:2]
    cw, ch = rec["cells"]
    if (w + l + r, h + t + b) != (cw * T, ch * T):
        raise SystemExit(f"{name}: {w}x{h} (+pad) is not {cw}x{ch} cells")
    out = np.zeros((ch * T, cw * T, 4), np.uint8)
    figure = ~np.all(rgb == np.array(key, np.uint8), axis=2)
    out[t:t + h, l:l + w, :3] = snap15(rgb.astype(np.float32))
    out[t:t + h, l:l + w, 3] = np.where(figure, 255, 0)
    out[out[..., 3] == 0] = 0
    return Image.fromarray(out)


def build() -> tuple[bytes, str]:
    recipe = yaml.safe_load((SRC / "recipe.yaml").read_text())
    key = tuple(recipe["key"])
    pieces = {n: piece(n, rec, key) for n, rec in sorted(recipe["pieces"].items())}
    # shelf packing in name order: each piece at the first column of a shelf where it fits, shelves as tall as their tallest
    shelves, place, x, y, shelf_h = [], {}, 0, 0, 0
    for n, im in pieces.items():
        cw, ch = im.size[0] // T, im.size[1] // T
        if x + cw > COLS:
            y, x, shelf_h = y + shelf_h, 0, 0
        place[n] = (x, y)
        x, shelf_h = x + cw, max(shelf_h, ch)
    rows = y + shelf_h
    sheet = Image.new("RGBA", (COLS * T, rows * T), (0, 0, 0, 0))
    cells = [["" for _ in range(COLS)] for _ in range(rows)]
    for n, im in pieces.items():
        px, py = place[n]
        sheet.paste(im, (px * T, py * T))
        for r in range(im.size[1] // T):
            for c in range(im.size[0] // T):
                cells[py + r][px + c] = f"cs1_{n}_{r}_{c}"
    buf = io.BytesIO()
    sheet.save(buf, "PNG", optimize=True)
    meta = {"kit": "town", "sheet": "cs1_sites", "backend": "user", "tool": "assets-src/gen/cs1_art_cut.py",
            "approved": recipe["date"], "source": "gen/user_art/cs1/recipe.yaml", "tile": T, "cells": cells,
            "pieces": {n: {"at": list(place[n]), "cells": [im.size[0] // T, im.size[1] // T],
                           "sha256": recipe["pieces"][n]["sha256"]} for n, im in pieces.items()},
            "note": "CS-1 art pack (pass CS): the user's ChatGPT renders, keyed on exact magenta, 15-bit colour"}
    return buf.getvalue(), json.dumps(meta, indent=1) + "\n"


def check(_meta: dict | None = None) -> str | None:
    """The style-lock check (field_user.user_check): None when the renders re-cut to the committed sheet byte for byte."""
    try:
        png, meta = build()
    except SystemExit as e:
        return str(e)
    if OUT.with_suffix(".png").read_bytes() != png or OUT.with_suffix(".json").read_text() != meta:
        return "cs1_sites: the committed sheet differs from the re-cut renders (re-run gen/cs1_art_cut.py)"
    return None


def main(argv: list[str]) -> int:
    if "--check" in argv:
        why = check()
        print(f"cs1_art_cut: {why or 'OK'}")
        return 1 if why else 0
    png, meta = build()
    OUT.with_suffix(".png").write_bytes(png)
    OUT.with_suffix(".json").write_text(meta)
    print(OUT.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
