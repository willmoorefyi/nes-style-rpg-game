"""Pass HW-S (sword hold, WP1): the labellers' sheets of the grip record (oracle design section 2, step 4). A library
of hero_hw_grip.py (`overlay`).

Per class and frame one PNG, `<cls>__<frame>.png`, on magenta, at most MAX_PX on its longer side:
  left   the hero-only frame at ZOOM (8x nearest-neighbour), every candidate fist box outlined in its own colour, its
         number beside it on a leader line that points away from the body, so no number lies on a hand;
  right  one inset a candidate: the 36 px round its fist at INSET zoom with the box outline and a ring of 16 numbered
         arrows (22.5 degree steps; 1 = screen-left, 5 = up, 9 = right, 13 = down). The ring starts RING[0] px out, past
         the hand, so the hand and the forearm stay clear; the labeller names the arrow that runs from the fist BACK
         along the forearm to the elbow.
Per class `<cls>.index.json` (frame, file, candidates, whether to label it, the questions per hand) and once
LABELLING.md (hero_hw_grip_labelling.TEXT: the questions and the answer file). Nothing in these files says which box
the mechanics took for the weapon hand or where a box came from: the labellers work blind.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from gen import hero_hw_frames as HF
from gen import hero_hw_grip_labelling as GL
from gen import hero_hw_grip_snap as GS

ZOOM = 8            # the frame, as the design asks
INSET = 10          # the fist close-ups
WIN = 36            # native px a close-up shows (the fist +- 18)
RING = (11.0, 14.5, 16.4)   # native px from the fist: an arrow's tail, its head, its number
MAX_PX = 1400
BAR, GAP = 26, 8
BG = (255, 0, 255, 255)     # review backgrounds are magenta (AGENTS.md "Sprite review files")
INK, PAPER = (16, 16, 24, 255), (245, 245, 245, 255)
COLOURS = [(0, 255, 255), (255, 255, 0), (255, 255, 255), (0, 255, 0), (255, 160, 0), (120, 160, 255),
           (255, 120, 200), (160, 255, 200)]


def _font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:               # Pillow before 10.1: the fixed bitmap font
        return ImageFont.load_default()


def _tag(d: ImageDraw.ImageDraw, xy, text: str, font, fill=PAPER, back=INK) -> None:
    """`text` centred on xy over a small dark plate, so it reads on any colour."""
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font)
    w, h = x1 - x0, y1 - y0
    cx, cy = xy
    d.rectangle([cx - w / 2 - 2, cy - h / 2 - 2, cx + w / 2 + 2, cy + h / 2 + 2], fill=back)
    d.text((cx - w / 2 - x0, cy - h / 2 - y0), text, font=font, fill=fill)


def _outline(d: ImageDraw.ImageDraw, box, ox: float, oy: float, z: int, colour) -> None:
    """The box's outline, drawn in the px ring just outside it (2 screen px), so the fist's own px stay visible."""
    x0, y0, x1, y1 = box
    r = [ox + x0 * z - 3, oy + y0 * z - 3, ox + (x1 + 1) * z + 2, oy + (y1 + 1) * z + 2]
    d.rectangle(r, outline=INK, width=3)
    d.rectangle([r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1], outline=colour, width=1)
    d.rectangle([r[0] - 1, r[1] - 1, r[2] + 1, r[3] + 1], outline=colour, width=1)


def _spot(hero_a, boxes: list, used: list, fist, centre) -> tuple[float, float]:
    """Where a box's number goes (native px): on empty background, off every box and earlier number, as near the
    line from the body's middle through the fist as that allows."""
    out = math.atan2(fist[1] - centre[1], fist[0] - centre[0])
    best, cost = (fist[0], fist[1]), float("inf")
    for r in (8.5, 11.0, 13.5):
        for k in range(16):
            t = out + k * math.pi / 8
            x, y = fist[0] + math.cos(t) * r, fist[1] + math.sin(t) * r
            if not (2 <= x <= hero_a.width - 2 and 2 <= y <= hero_a.height - 2):
                continue
            body = sum(hero_a.getpixel((int(x + dx), int(y + dy))) > 0 for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            hit = sum(b[0] - 2 <= x <= b[2] + 3 and b[1] - 2 <= y <= b[3] + 3 for b in boxes)
            hit += sum(math.dist((x, y), u) < 4 for u in used)
            c = body * 10 + hit * 100 + min(k, 16 - k) * 3 + r
            if c < cost:
                best, cost = (x, y), c
    return best


def _main(hero: Image.Image, cands: list[dict], centre) -> Image.Image:
    im = Image.new("RGBA", (hero.width * ZOOM, hero.height * ZOOM), BG)
    im.alpha_composite(hero.resize(im.size, Image.Resampling.NEAREST))
    d = ImageDraw.Draw(im)
    font = _font(20)
    alpha, used = hero.getchannel("A"), []
    for c in cands:
        _outline(d, c["box"], 0, 0, ZOOM, COLOURS[(c["n"] - 1) % len(COLOURS)])
    for c in cands:
        col = COLOURS[(c["n"] - 1) % len(COLOURS)]
        fx, fy = c["fist"]
        tx, ty = _spot(alpha, [k["box"] for k in cands], used, (fx, fy), centre)
        used.append((tx, ty))
        x0, y0, x1, y1 = c["box"]                       # the leader starts at the box's edge, not on the fist
        ex, ey = min(max(tx, x0 - 0.4), x1 + 1.4), min(max(ty, y0 - 0.4), y1 + 1.4)
        d.line([ex * ZOOM, ey * ZOOM, tx * ZOOM, ty * ZOOM], fill=col, width=2)
        _tag(d, (tx * ZOOM, ty * ZOOM), str(c["n"]), font, fill=col)
    return im


def _inset(hero: Image.Image, c: dict) -> Image.Image:
    z, half = INSET, WIN // 2
    fx, fy = c["fist"]
    x0, y0 = int(round(fx)) - half, int(round(fy)) - half          # the window's top-left, native px
    tile = Image.new("RGBA", (WIN, WIN), BG)
    tile.alpha_composite(hero, (-x0, -y0))
    im = Image.new("RGBA", (WIN * z, WIN * z + BAR), INK)
    im.paste(tile.resize((WIN * z, WIN * z), Image.Resampling.NEAREST), (0, BAR))
    d = ImageDraw.Draw(im)
    col = COLOURS[(c["n"] - 1) % len(COLOURS)]
    d.text((6, 4), f"box {c['n']}: the arrow from the fist back to the elbow?", font=_font(15), fill=col)
    ox, oy = -x0 * z, BAR - y0 * z                                  # native (0, 0) in the inset
    _outline(d, c["box"], ox, oy, z, col)
    cx, cy = ox + fx * z, oy + fy * z
    font = _font(13)
    for k in range(1, GS.ARROWS + 1):
        vx, vy = GS.arrow_vec(k)
        a = (cx + vx * RING[0] * z, cy + vy * RING[0] * z)
        b = (cx + vx * RING[1] * z, cy + vy * RING[1] * z)
        d.line([a, b], fill=INK, width=4)
        d.line([a, b], fill=PAPER, width=2)
        px, py = -vy, vx                                            # the head: two barbs back from the tip
        for s in (-1, 1):
            q = (b[0] - vx * 9 + px * 5 * s, b[1] - vy * 9 + py * 5 * s)
            d.line([b, q], fill=INK, width=4)
            d.line([b, q], fill=PAPER, width=2)
        _tag(d, (cx + vx * RING[2] * z, cy + vy * RING[2] * z), str(k), font)
    return im


def sheet(hero: Image.Image, cands: list[dict], title: str) -> Image.Image:
    """One frame's sheet: the title bar, the frame with its boxes, the close-ups in a grid that keeps it in MAX_PX."""
    a = hero.getchannel("A")
    bb = a.getbbox() or (0, 0, hero.width, hero.height)
    main = _main(hero, cands, ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2))
    insets = [_inset(hero, c) for c in cands]
    iw, ih = (insets[0].size if insets else (0, 0))
    cols = next((k for k in range(1, 5) if -(-len(insets) // k) * (ih + GAP) + BAR <= MAX_PX), 4) if insets else 0
    rows = -(-len(insets) // cols) if cols else 0
    w = main.width + cols * (iw + GAP)
    h = BAR + max(main.height, rows * (ih + GAP) - GAP if rows else 0)
    im = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, BAR - 1], fill=INK)
    d.text((6, 3), title, font=_font(17), fill=PAPER)
    im.paste(main, (0, BAR))
    for i, t in enumerate(insets):
        im.paste(t, (main.width + GAP + i % cols * (iw + GAP), BAR + i // cols * (ih + GAP)))
    if max(im.size) > MAX_PX:           # more boxes than the grid holds at full size: the whole sheet, smaller
        k = MAX_PX / max(im.size)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS)
    return im


def write(root: Path, proposal: Path, classes: list[str], out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    cells, _atlas = HF.cells(root)
    n = 0
    for cls in classes:
        prop = json.loads((proposal / f"{cls}.proposal.json").read_text())
        rows = []
        for name, f in prop["frames"].items():
            if f["source"] in ("alias", "record"):      # HW-F F1: `record` is a profile set's `ready`, answered already
                continue
            cell = cells[cls][name][0]
            if HF._cell(cell) != f["body"]:
                raise SystemExit(f"hero_hw_grip overlay: {cls} {name}: the frame changed since the proposal (re-propose)")
            cands = f["candidates"]
            ask = f.get("ask", True)
            title = (f"{cls}  {name}   boxes 1..{len(cands)}" if cands else f"{cls}  {name}   no box found")
            file = f"{cls}__{name}.png"
            title += "" if ask else "   (carried: no label needed)"
            sheet(Image.fromarray(cell, "RGBA"), cands, title).save(out / file)
            rows.append({"frame": name, "file": file, "label": ask, "candidates": [c["n"] for c in cands]})
            n += 1
        index = {"class": cls, "version": prop["version"], "zoom": ZOOM, "answer_file": f"{cls}.<labeller>.json",
                 "questions": GL.QUESTIONS, "frames": rows}
        (out / f"{cls}.index.json").write_text(json.dumps(index, indent=1) + "\n")
    (out / "LABELLING.md").write_text(GL.TEXT)
    return n
