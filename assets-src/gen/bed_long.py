"""Build the full-length 2-cell bed (PT3 R6, docs/PLAYTEST_PT3_PLAN.md) from the approved bed art, offline.

    python3 -I assets-src/gen/bed_long.py                 # write approved/interior/bed_long.{png,json}
    python3 -I assets-src/gen/bed_long.py --check         # rebuild in memory, exit 1 if the committed files differ
    python3 -I assets-src/gen/bed_long.py --preview DIR   # also write x4 review images into DIR

No AI call of any kind. The approved Gemini bed (approved/interior/furniture.png, cells bed_top / bed_bottom, never
edited) is 32x58 px at the bottom of a 48x96 footprint. Its blanket band is lengthened by whole-row repeats (the kneel
bridge's seam method, gen/kneel_seams.py: the rows most like their neighbour are doubled, spread out first), so the
bed is BED_H px tall and fills both cells: headboard and pillow on the top cell, blanket over the second. No pixel is
blended and no colour is new.

The variant bed_long_prince puts elf_prince's approved down-stand head (approved/elf_prince/field.png, its top rows)
on the pillow, with the sheet's turnover at his chin and the blanket over the rest of him; a body bump under the
blanket is drawn with the blanket's own colour ramp (one step lighter inside, one darker on its lower-right rim).

Both are below-layer art only, inside their two 48 px cells (no lift, no above rows). The sheet is a 2x2 grid of
48 px cells, [[bed_long_top, bed_long_prince_top], [bed_long_bottom, bed_long_prince_bottom]], which tools/kit.py
loads like every approved/interior/*.json sheet (parts by cell name, in the `interior` kit).
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from gen import kneel_seams as KS  # noqa: E402

T = 48
FURNITURE = HERE / "approved" / "interior" / "furniture"
PRINCE = HERE / "approved" / "elf_prince" / "field"
OUT = HERE / "approved" / "interior" / "bed_long"
BED_H = 88                     # the drawn bed's height (the approved one is 58)
BED_BOTTOM = 95                # its last row in the 96-row footprint (as the approved bed)
# rows of the approved bed's 48x96 footprint (the art is rows 38-95)
ART_TOP = 38
PILLOW_END = 57                # 38-56: headboard and pillow
TURN = (57, 62)                # the sheet's turnover above the blanket
BLANKET = (62, 77)             # the red blanket between the turnover and the footboard (repeated rows)
SHEET_ROW = 58                 # a plain cream sheet row (under the prince's neck)
# the prince bed
HEAD_ROWS = (6, 34)            # the down-stand frame's head and collar (frame rows)
HEAD_AT = 11                   # canvas row of the frame's HEAD_ROWS[0]
SHEET_UNDER = 11               # cream sheet rows between the pillow and the turnover (the turnover reaches his chin)
CLIP_X = (10, 38)              # the head is kept inside the bed posts (inclusive start, exclusive end)
# his eyes closed (frame px; PT3-B3 redrew them): the open eye and its brow under skin, then one curved lash line per
# eye, flat along row 23 and turned up at the outer corner (row 22), with no dark pupil; colours sampled from the frame
SKIN_AT, LASH_AT = (20, 25), (18, 22)          # (x, y) of a cheek pixel and an outer lash pixel
EYE_SKIN = [(x, y) for y in (21, 22, 23) for x in (19, 20, 21, 27, 28, 29)]
EYE_LASH = [(18, 22), (19, 23), (20, 23), (21, 23), (30, 22), (29, 23), (28, 23), (27, 23)]
BUMP = {"cx": 23.5, "top": 1, "bottom": 34, "rx": 10.5}   # body bump, rows below the turnover's end


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _cell(meta: dict, name: str) -> tuple[int, int]:
    for r, row in enumerate(meta["cells"]):
        for c, n in enumerate(row):
            if n == name:
                return r, c
    raise ValueError(f"furniture sheet has no cell {name}")


def approved_bed() -> np.ndarray:
    """The approved bed's 48x96 footprint (bed_top over bed_bottom), RGBA."""
    meta = json.loads(FURNITURE.with_suffix(".json").read_text())
    t = meta.get("tile", T)
    img = np.asarray(Image.open(FURNITURE.with_suffix(".png")).convert("RGBA"))
    (r0, c0), (r1, c1) = _cell(meta, "bed_top"), _cell(meta, "bed_bottom")
    if (r1, c1) != (r0 + 1, c0):
        raise ValueError("bed_bottom is not under bed_top")
    return img[r0 * t:(r0 + 2) * t, c0 * t:(c0 + 1) * t].copy()


def prince_stand() -> np.ndarray:
    """elf_prince's down-row stand frame, RGBA."""
    meta = json.loads(PRINCE.with_suffix(".json").read_text())
    gw, gh = meta["grid"]
    r, c = meta["rows"].index("down"), meta["frames"].index("stand")
    img = np.asarray(Image.open(PRINCE.with_suffix(".png")).convert("RGBA"))
    return img[r * gh:(r + 1) * gh, c * gw:(c + 1) * gw].copy()


def doubled(band: np.ndarray, n_new: int) -> list[int]:
    """The band's row indices (relative) as kneel_seams.resize_band repeats them, one entry per output row."""
    dup = KS.pick(KS.seam_cost(band), n_new - band.shape[0])
    return [i for i in range(band.shape[0]) for _ in range(1 + dup.count(i))]


def _place(rows: np.ndarray) -> np.ndarray:
    out = np.zeros((2 * T, T, 4), np.uint8)
    out[BED_BOTTOM + 1 - rows.shape[0]:BED_BOTTOM + 1] = rows
    return out


def plain(bed: np.ndarray) -> tuple[np.ndarray, list[int]]:
    """The long bed: the approved rows with the blanket band at its new length."""
    b0, b1 = BLANKET
    n_new = BED_H - (BED_BOTTOM + 1 - ART_TOP) + (b1 - b0)
    idx = doubled(bed[b0:b1], n_new)
    rows = np.concatenate([bed[ART_TOP:b0], bed[[b0 + i for i in idx]], bed[b1:BED_BOTTOM + 1]])
    return _place(rows), idx


def _ramp(bed: np.ndarray) -> list[tuple[int, int, int]]:
    """The blanket's own reds, darkest first (by luma)."""
    band = bed[BLANKET[0]:BLANKET[1]].reshape(-1, 4).astype(int)
    cols = {tuple(int(v) for v in p[:3]) for p in band if p[3] and p[0] > 2 * p[1] and p[0] > 2 * p[2]}
    return sorted(cols, key=lambda c: (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2], c))


def prince(bed: np.ndarray) -> tuple[np.ndarray, dict]:
    """The long bed with the sleeping prince: pillow, his head, the turnover at his chin, the blanket over him."""
    b0, b1 = BLANKET
    fixed = (PILLOW_END - ART_TOP) + SHEET_UNDER + (TURN[1] - TURN[0]) + (BED_BOTTOM + 1 - b1)
    idx = doubled(bed[b0:b1], BED_H - fixed)
    rows = np.concatenate([bed[ART_TOP:PILLOW_END], bed[[SHEET_ROW] * SHEET_UNDER], bed[TURN[0]:TURN[1]],
                           bed[[b0 + i for i in idx]], bed[b1:BED_BOTTOM + 1]])
    out = _place(rows)
    top = BED_BOTTOM + 1 - BED_H
    turn_at = top + (PILLOW_END - ART_TOP) + SHEET_UNDER          # the turnover's first canvas row
    # the head: frame rows HEAD_ROWS at HEAD_AT, kept above the turnover and inside the posts
    fr = prince_stand()
    skin, lash = fr[SKIN_AT[1], SKIN_AT[0]].copy(), fr[LASH_AT[1], LASH_AT[0]].copy()
    for x, y in EYE_SKIN:
        fr[y, x] = skin
    for x, y in EYE_LASH:
        fr[y, x] = lash
    h0, h1 = HEAD_ROWS
    for fy in range(h0, h1):
        y = HEAD_AT + fy - h0
        if y >= turn_at:
            break
        for x in range(*CLIP_X):
            if fr[fy, x, 3]:
                out[y, x] = fr[fy, x]
    # the body bump: an ellipse under the blanket below the turnover, lit from the top left
    ramp = _ramp(bed)
    step = {c: i for i, c in enumerate(ramp)}
    blanket_top = turn_at + (TURN[1] - TURN[0])
    cy0, cy1 = blanket_top + BUMP["top"], blanket_top + BUMP["bottom"]
    cx, rx = BUMP["cx"], BUMP["rx"]
    ry, cyc = (cy1 - cy0) / 2, (cy0 + cy1) / 2

    def inside(x: int, y: int) -> bool:
        return ((x - cx) / rx) ** 2 + ((y - cyc) / ry) ** 2 <= 1.0

    src = out.copy()
    for y in range(cy0 - 1, cy1 + 2):
        for x in range(T):
            c = tuple(int(v) for v in src[y, x, :3])
            if not src[y, x, 3] or c not in step:
                continue
            if not inside(x, y):
                continue
            if not inside(x + 1, y + 1) or not inside(x + 2, y + 2):   # lower-right rim: the shadow side
                out[y, x, :3] = ramp[max(0, step[c] - 1)]
            elif not inside(x - 1, y - 1) or not inside(x - 2, y - 2):   # upper-left rim: the lit side
                out[y, x, :3] = ramp[min(len(ramp) - 1, step[c] + 1)]
    return out, {"blanket_rows": idx, "turnover_row": turn_at, "bump": {"rows": [cy0, cy1], **BUMP}, "ramp": ramp}


def build() -> tuple[bytes, bytes, Image.Image]:
    bed = approved_bed()
    a, idx = plain(bed)
    p, info = prince(bed)
    sheet = np.zeros((2 * T, 2 * T, 4), np.uint8)
    sheet[:, :T], sheet[:, T:] = a, p
    sheet[sheet[..., 3] == 0] = 0                               # binary alpha, clear pixels black
    img = Image.fromarray(sheet)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=False)
    b0 = BLANKET[0]
    meta = {
        "kit": "interior",
        "sheet": "bed_long",
        "backend": "offline",
        "tool": "assets-src/gen/bed_long.py",
        "pass": "PT3-B1",
        "tile": T,
        "cells": [["bed_long_top", "bed_long_prince_top"], ["bed_long_bottom", "bed_long_prince_bottom"]],
        "sources": {
            "furniture": {"file": "approved/interior/furniture.png", "sha256": sha(FURNITURE.with_suffix(".png")),
                          "json_sha256": sha(FURNITURE.with_suffix(".json")), "cells": ["bed_top", "bed_bottom"]},
            "prince": {"file": "approved/elf_prince/field.png", "sha256": sha(PRINCE.with_suffix(".png")),
                       "json_sha256": sha(PRINCE.with_suffix(".json")), "frame": "down/stand",
                       "rows": list(HEAD_ROWS), "clip_x": list(CLIP_X), "at_row": HEAD_AT},
        },
        "method": ("whole-row repeats of the approved bed's blanket band (kneel_seams.pick: the rows most like their "
                   "neighbour doubled, spread out first); no blending, no new colour, binary alpha; below-layer "
                   "pixels only, inside the two cells. Prince: his down-stand head composited onto the pillow above "
                   "the sheet's turnover, cream sheet rows under his neck, the body bump in the blanket's own ramp."),
        "height": BED_H,
        "rows": [BED_BOTTOM + 1 - BED_H, BED_BOTTOM],
        "bed_long": {"blanket_band": list(BLANKET), "blanket_rows": [b0 + i for i in idx]},
        "bed_long_prince": {"blanket_band": list(BLANKET), "blanket_rows": [b0 + i for i in info["blanket_rows"]],
                            "sheet_row": SHEET_ROW, "sheet_rows": SHEET_UNDER, "turnover_row": info["turnover_row"],
                            "bump": info["bump"], "ramp": [list(c) for c in info["ramp"]],
                            "eyes": {"pass": "PT3-B3", "skin_from": list(SKIN_AT), "lash_from": list(LASH_AT),
                                     "skin": [list(c) for c in EYE_SKIN], "lash": [list(c) for c in EYE_LASH]}},
    }
    return buf.getvalue(), (json.dumps(meta, indent=1) + "\n").encode(), img


def preview(img: Image.Image, d: Path) -> None:
    """x4 nearest: the plain bed, the prince bed, and both beside the approved bed and a standing elf_prince."""
    d.mkdir(parents=True, exist_ok=True)
    x4 = lambda im: im.resize((im.width * 4, im.height * 4), Image.NEAREST)   # noqa: E731
    floor = (96, 80, 64, 255)
    plain_im, prince_im = img.crop((0, 0, T, 2 * T)), img.crop((T, 0, 2 * T, 2 * T))
    for name, im in (("bed_long", plain_im), ("bed_long_prince", prince_im)):
        bg = Image.new("RGBA", im.size, floor)
        bg.alpha_composite(im)
        x4(bg).save(d / f"{name}_x4.png")
    row = Image.new("RGBA", (4 * T, 2 * T), floor)
    row.alpha_composite(Image.fromarray(approved_bed()), (0, 0))
    row.alpha_composite(plain_im, (T, 0))
    row.alpha_composite(prince_im, (2 * T, 0))
    row.alpha_composite(Image.fromarray(prince_stand()), (3 * T, 0))
    x4(row).save(d / "beds_compare_x4.png")


def check() -> bool:
    """The committed bed_long.{png,json} rebuild byte for byte (the --check of the selftests' offline dispatch)."""
    png, js, _ = build()
    return OUT.with_suffix(".png").is_file() and OUT.with_suffix(".png").read_bytes() == png \
        and OUT.with_suffix(".json").is_file() and OUT.with_suffix(".json").read_bytes() == js


def main(argv: list[str]) -> int:
    png, js, img = build()
    if "--preview" in argv:
        preview(img, Path(argv[argv.index("--preview") + 1]))
    if "--check" in argv:
        ok = OUT.with_suffix(".png").is_file() and OUT.with_suffix(".png").read_bytes() == png \
            and OUT.with_suffix(".json").is_file() and OUT.with_suffix(".json").read_bytes() == js
        print(f"bed_long: {'OK' if ok else 'FAIL'} (approved/interior/bed_long.{{png,json}} "
              f"{'rebuild byte for byte' if ok else 'differ from a rebuild'})")
        return 0 if ok else 1
    OUT.with_suffix(".png").write_bytes(png)
    OUT.with_suffix(".json").write_bytes(js)
    print(f"bed_long: wrote {OUT.with_suffix('.png').relative_to(HERE.parent.parent)} and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
