"""HW-D (docs/HW_DOWEL_PLAN.md 5): the side-by-side sheets and GIFs the user compares.

  python3 -I -B assets-src/gen/hwd/hwd_side.py <render dir> <cut dir> <out dir>

<render dir> = hwd_packets.py --render's <out>/<cls>__<weapon> (baseline/ and dowel/ frames). Writes
<out>/<cls>__<weapon>__SIDE.png: one row per frame, columns baseline | dowel | body only | the render's key crop (the
drawn dowel, keys only), 4x nearest-neighbour on magenta, every row on one crop window; and
<out>/<cls>__<weapon>__<animation>.gif per animation (baseline left, dowel right, at the game's frame counts).
Columns: baseline | the render's key crop with its dowel | dowel arm | body only, and with --edit the D' edit
probe's key crop.
A unit with no baseline/ folder (dowel-only) writes <cls>__<weapon>__DOWEL.png with the baseline column left out.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

S = 4
BG = (255, 0, 255, 255)
WIP = Path(os.environ.get("TF_WIP_DIR", Path.home() / "personal/terminal-fantasy-wip")) / "hw/dowel"
HOLD = {"wind": 8, "strike": 6, "follow": 10, "raise": 12, "draw": 8, "lunge": 6, "recover": 8, "b1": 4, "b2": 4,
        "b3": 4}


def bbox(im: Image.Image):
    return im.getchannel("A").getbbox()


def on_bg(im: Image.Image, box) -> Image.Image:
    c = im.crop(box)
    bg = Image.new("RGBA", c.size, BG)
    bg.alpha_composite(c)
    return bg.resize((c.width * S, c.height * S), Image.Resampling.NEAREST)


def key_crop(cut: dict, pose: str, h: int, suffix: str = "") -> Image.Image | None:
    """The render's crop of key `pose` (its layout box), scaled to height h; None for a bridge. `suffix` names a
    derived job of the key's own job (``-edit``: the D' edit probe), None when there is none."""
    job = (cut["counts"].get(pose) or {}).get("job")
    if not job:
        return None
    if suffix:
        job = job.split("-fix")[0] + suffix
    jname = f"hwd-{cut['class']}-{cut['set']}-{job}"
    rp = WIP / "renders" / jname / "render.png"
    lp = WIP / "packs" / jname / "layout.json"
    if not rp.exists() or not lp.exists():
        return None
    lay = json.loads(lp.read_text())
    im = Image.open(rp).convert("RGBA")
    rs = im.width / lay["canvas"][0]
    k = next((x for x in lay["keys"] if x.lower() == pose), None)
    if k is None:
        return None
    x0, y0, x1, y1 = (int(round(v * rs)) for v in lay["boxes"][k])
    c = im.crop((x0, y0, x1, y1))
    return c.resize((max(1, int(c.width * h / c.height)), h), Image.Resampling.LANCZOS)


def label(im: Image.Image, text: str) -> Image.Image:
    out = Image.new("RGBA", (im.width, im.height + 16), (40, 40, 40, 255))
    out.alpha_composite(im, (0, 16))
    fail = "CUT FAIL" in text
    ImageDraw.Draw(out).text((4, 2), text, fill=(255, 80, 80, 255) if fail else (255, 255, 255, 255))
    return out


def main(argv: list[str]) -> int:
    rdir, cdir, odir = (Path(x) for x in argv[:3])
    odir.mkdir(parents=True, exist_ok=True)
    unit = rdir.name
    cut = json.loads((cdir / "battle.json").read_text())
    arms = [a for a in ("baseline", "dowel") if (rdir / a / "frames.json").exists()]
    fr = json.loads((rdir / "dowel" / "frames.json").read_text())
    frames = fr["frames"]
    if "baseline" in arms:
        have = {f["id"] for f in json.loads((rdir / "baseline" / "frames.json").read_text())["frames"]}
        frames = [f for f in frames if f["id"] in have]
    imgs = {}
    boxes = []
    for f in frames:
        row = {}
        for a in arms:
            row[a] = Image.open(rdir / a / f"{f['id']}.png").convert("RGBA")
        row["body"] = Image.open(rdir / "dowel" / f"{f['id']}__body.png").convert("RGBA")
        imgs[f["id"]] = row
        boxes += [b for b in (bbox(v) for v in row.values()) if b]
    box = (min(b[0] for b in boxes) - 2, min(b[1] for b in boxes) - 2, max(b[2] for b in boxes) + 2,
           max(b[3] for b in boxes) + 2)
    edit = "--edit" in argv
    tiles = []
    for f in frames:
        fails = cut.get("checks", {}).get(f["pose"], {})
        why = "; ".join(f"{k} {v[5:]}" for k, v in fails.items() if str(v).startswith("FAIL"))
        tile = {c: label(on_bg(imgs[f["id"]][c], box), f"{f['id']}  {'body only' if c == 'body' else c}"
                         + (f"  CUT FAIL: {why}" if why and c == "dowel" else "")) for c in arms + ["body"]}
        h = tile["body"].height - 16
        blank = Image.new("RGBA", (h, h), (60, 60, 60, 255))
        kc = key_crop(cut, f["pose"], h)
        rk = label(kc.convert("RGBA"), "render with dowel (key)") if kc else label(blank, "(bridge: no render)")
        t = ([tile["baseline"]] if "baseline" in arms else []) + [rk, tile["dowel"], tile["body"]]
        if edit:
            ec = key_crop(cut, f["pose"], h, "-edit")
            t.append(label(ec.convert("RGBA"), "D' edit probe (key)") if ec else label(blank, "(no D' frame)"))
        tiles.append(t)
    cw = [max(r[i].width for r in tiles) for i in range(len(tiles[0]))]
    rh = max(r[0].height for r in tiles)
    sheet = Image.new("RGBA", (sum(cw) + 8 * len(cw), rh * len(tiles) + 4 * len(tiles)), (20, 20, 20, 255))
    for j, r in enumerate(tiles):
        x = 0
        for i, t in enumerate(r):
            sheet.alpha_composite(t, (x, j * (rh + 4)))
            x += cw[i] + 8
    tag = "SIDE" if "baseline" in arms else "DOWEL"
    sheet.save(odir / f"{unit}__{tag}.png")
    # the attack GIF: the animation named attack_*, the arms side by side
    for an in fr["animations"]:
        seq = [i.replace("@", "-at-") for i in fr["animations"][an]]
        seq = [i for i in seq if i in imgs]
        gif, dur = [], []
        for i in seq:
            parts = [on_bg(imgs[i][a], box) for a in arms]
            w = sum(p.width for p in parts) + 8 * (len(parts) - 1)
            fr_im = Image.new("RGBA", (w, parts[0].height), (20, 20, 20, 255))
            x = 0
            for p in parts:
                fr_im.alpha_composite(p, (x, 0))
                x += p.width + 8
            gif.append(fr_im.convert("RGB"))
            step = i.split("_")[-1]
            dur.append(int(1000 * HOLD.get(step, 8) / 60 * 2))
        if gif:
            gif[0].save(odir / f"{unit}__{an}.gif", save_all=True, append_images=gif[1:], duration=dur, loop=0)
    print(f"{unit}: {len(frames)} rows -> {odir / (unit + '__' + tag + '.png')}")
    _ = np
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
