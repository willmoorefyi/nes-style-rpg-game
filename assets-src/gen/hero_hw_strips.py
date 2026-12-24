"""Pass HW: the review pages' labelled tiles, GIFs and frame strips. Split out of hero_hw_review.py (which re-exports
every name here) for its line guideline. `write`: one sequence as <class>_<tag>.gif (game speed), _slow.gif (x4) and
_frames.png; `pick`: named frames on one page.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from gen.hero_hw_sequences import weapon_for


def label(im: Image.Image, text: str) -> Image.Image:
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 18], fill=(20, 20, 28, 255))
    d.text((4, 3), text, fill=(240, 240, 240))
    return im


def _info(name: str, n: int, g: dict | None) -> str:
    if not g:
        return f"{name} ({n}f) no weapon"
    return f"{name} ({n}f) {g['z']} {g['angle']:.0f}deg"


def save(tiles: list, durs: list[int], out: Path, stem: str) -> None:
    """`tiles` (each shown `durs` 60 fps frames) as <stem>.gif, <stem>_slow.gif (x4) and <stem>_frames.png."""
    for slow, suffix in ((1, ""), (4, "_slow")):
        rgb = [t.convert("RGB") for t in tiles]
        ms = [max(20, round(n * 1000 / 60 * slow / 10) * 10) for n in durs]
        rgb[0].save(out / f"{stem}{suffix}.gif", save_all=True, append_images=rgb[1:], duration=ms, loop=0)
    strip = Image.new("RGBA", (sum(t.width + 4 for t in tiles), tiles[0].height), (20, 20, 28, 255))
    x = 0
    for t in tiles:
        strip.paste(t, (x, 0))
        x += t.width + 4
    strip.save(out / f"{stem}_frames.png")


def write(at, cls: str, tag: str, steps, wid, out: Path) -> None:
    tiles, durs = [], []
    for name, n in steps:
        im, g = at.frame(cls, name, wid)
        tiles.append(label(im, _info(name, n, g)))
        durs.append(n)
    save(tiles, durs, out, f"{cls}_{tag}")


def pick(at, names: list[str], out: Path, cols: int = 6) -> Path:
    tiles = []
    for cn in names:
        cls, n = cn.split("/")
        im, g = at.frame(cls, n, weapon_for(n))
        tiles.append(label(im, f"{cls} " + _info(n, 0, g)))
    w, h = tiles[0].size
    sh = Image.new("RGBA", (w * min(cols, len(tiles)), h * ((len(tiles) + cols - 1) // cols)), (20, 20, 28, 255))
    for k, t in enumerate(tiles):
        sh.paste(t, (k % cols * w, k // cols * h))
    p = out / "pick.png"
    sh.save(p)
    return p
