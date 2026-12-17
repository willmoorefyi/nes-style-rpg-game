"""HW-D (docs/HW_DOWEL_PLAN.md 2.3, the edit probe): can ChatGPT itself remove the dowels?

  python3 -I assets-src/gen/hwd/hwd_probe.py pack <render.png> <layout.json> <pack dir>
  python3 -I assets-src/gen/hwd/hwd_probe.py score <render.png> <edited.png> <layout.json> <class>

`pack` writes prompt.txt, 1_sheet.png (the a1 render) and layout.json. `score`: the edited sheet is brought to the
render's size; per key box, the share of px changed (RGB distance > 48) outside the dowel band (the dowel mask grown by
3 render px), and the dowel colour px left. The probe wins on <= 1 % changed on >= 8 of 9 keys and no dowel px left.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GEN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GEN.parent))
from gen import monster_sheet_cut as C          # noqa: E402
from gen.hwd import hwd_cut as H                # noqa: E402

PROMPT = """Image 1 is a finished pixel-art sprite sheet on a flat magenta background (#FF00FF). Every figure holds a
bright green stick (#00FF00) with a cyan tip (#00FFFF).

Edit image 1: remove every green stick and its cyan tip, and nothing else.
- Where a stick crossed the magenta background, fill with the same flat magenta #FF00FF.
- Where a stick crossed a figure, paint what was behind it: the hand, arm, body or clothes, matching the pixels round
  it, the same outline and the same pixel size.
- Keep every hand closed as a fist, as drawn.
- Do not change anything else: no figure, pose, colour, outline, size or position may move or change. No new
  shading, no smoothing, no text.
Return the whole sheet at exactly the same size and layout as image 1.
"""


def pack(render: Path, layout: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "prompt.txt").write_text(PROMPT)
    shutil.copy(render, out / "1_sheet.png")
    shutil.copy(layout, out / "layout.json")


def score(render: Path, edited: Path, layout: Path, cls: str) -> dict:
    meta, _im = H.hw_meta(cls)
    pal = np.array(meta["palette"], np.uint8)
    a = C.render_rgb(Image.open(render))
    b = np.asarray(Image.open(edited).convert("RGB").resize((a.shape[1], a.shape[0]), Image.Resampling.NEAREST))
    lay = json.loads(layout.read_text())
    fg = C.figure_mask(a)
    dm, _ = H.dowel_mask(a, fg, pal, H.tolerances(pal))
    band = H.grow(dm, 3)
    fgb = C.figure_mask(b)
    left, _ = H.dowel_mask(b, fgb, pal, H.tolerances(pal))
    diff = np.sqrt(((a.astype(np.float32) - b.astype(np.float32)) ** 2).sum(-1)) > 48
    boxes = C.scaled_boxes(lay, (a.shape[1], a.shape[0]))
    rows, good = {}, 0
    for k in lay["keys"]:
        x0, y0, x1, y1 = boxes[k]
        sub = (fg | fgb)[y0:y1, x0:x1] & ~band[y0:y1, x0:x1]
        ch = diff[y0:y1, x0:x1] & sub
        share = float(ch.sum() / max(1, sub.sum()))
        lp = int(left[y0:y1, x0:x1].sum())
        rows[k] = {"changed_share": round(share, 4), "dowel_left_px": lp}
        good += share <= 0.01
    win = good >= 8 and all(r["dowel_left_px"] == 0 for r in rows.values())
    return {"keys": rows, "good_keys": good, "win": win}


def main(argv: list[str]) -> int:
    if argv[:1] == ["pack"] and len(argv) == 4:
        pack(Path(argv[1]), Path(argv[2]), Path(argv[3]))
        return 0
    if argv[:1] == ["score"] and len(argv) == 5:
        print(json.dumps(score(Path(argv[1]), Path(argv[2]), Path(argv[3]), argv[4]), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
