"""Pass MSR (docs/MONSTER_REGEN_PLAN.md 5 item 2): gen/monster_sheet.py's identity pre-screen, review page, approved
json shapes and the style-lock re-import check.

palette_de(parent_idle, new_idle): the pixel-count-weighted mean, over the parent idle's colours, of the CIE76 delta E
to the nearest colour of the new idle (sRGB D65 -> Lab). Over 12 flags the sprite for a closer look; it never accepts
or rejects on its own.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from gen.wip import wip_dir

REVIEW = wip_dir("review", "msr")                            # $TF_WIP_DIR/review/msr (gen/wip.py)
DE_FLAG = 12.0
BG = (58, 74, 52, 255)


def lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB (0-255) -> CIE Lab (D65)."""
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def palette_de(parent_idle: np.ndarray, new_idle: np.ndarray) -> float:
    pc, pn = np.unique(parent_idle[parent_idle[..., 3] > 0][:, :3], axis=0, return_counts=True)
    nc = np.unique(new_idle[new_idle[..., 3] > 0][:, :3], axis=0)
    a, b = lab(pc), lab(nc)
    d = np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)).min(1)
    return round(float((d * pn).sum() / pn.sum()), 2)


def _zoom(a: np.ndarray, k: int) -> Image.Image:
    im = Image.fromarray(a, "RGBA")
    return im.resize((im.width * k, im.height * k), Image.Resampling.NEAREST)


def page(parent_idle: np.ndarray, frames: dict[str, np.ndarray], de: float, title: str, k: int = 4) -> Image.Image:
    """The parent idle, then every cut key, each at k x on the battle green, labelled; the delta E in the title."""
    tiles = [("PARENT IDLE", parent_idle)] + [(n.upper(), a) for n, a in frames.items()]
    zs = [(n, _zoom(a, k)) for n, a in tiles]
    w = sum(z.width + 12 for _, z in zs) + 12
    h = max(z.height for _, z in zs) + 56
    out = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(out)
    d.text((12, 4), f"{title}   palette_de {de:.2f}{'  FLAG (> 12)' if de > DE_FLAG else ''}", fill=(255, 255, 255))
    x = 12
    for n, z in zs:
        d.text((x, 22), n, fill=(255, 255, 160) if n == "PARENT IDLE" else (255, 255, 255))
        out.alpha_composite(z, (x, 40))
        d.rectangle([x - 1, 39, x + z.width, 40 + z.height], outline=(30, 30, 30))
        x += z.width + 12
    return out


def write_review(sid: str, parent_idle: np.ndarray, frames: dict[str, np.ndarray], info: dict,
                 out: Path | None = None) -> list[Path]:
    out = out or REVIEW / sid
    out.mkdir(parents=True, exist_ok=True)
    p1 = out / f"{sid}.png"
    page(parent_idle, frames, info["palette_de"], sid).save(p1)
    p2 = out / "info.json"
    p2.write_text(json.dumps(info, indent=2) + "\n")
    return [p1, p2]


def metas(sid: str, rec: dict, info: dict, poses: list[str], today: str, tool: str) -> dict[str, dict]:
    """The approved jsons: monster_<size> (or msr_keys, G-A) and kneel (G-R), `backend: user`."""
    common = {"backend": "user", "tool": tool, "msr": True, "mode": rec.get("mode", "redraw"),
              "sources": [{k: r[k] for k in ("file", "sha256", "job")} for r in rec["renders"]],
              "recipe": f"monster_sheet.yaml#{sid}", "provenance": rec.get("provenance"),
              "rendered": str(rec.get("rendered")), "author": rec.get("author", "user"), "approved": today,
              "grid": [info["cw"], info["ch"]], "bottom_row": info["foot"]}
    cut = {k: info[k] for k in ("k", "k_why", "native_heights", "anchors", "anchor_x", "palette_de", "pieces")
           if k in info}
    if rec.get("mode") == "add":
        return {"msr_keys": {"character": sid, "sheet": "msr_keys", **common, "layout": [len(poses), 1],
                             "poses": poses, "route": "MSR G-A: new keys drawn to match the approved EF-H sheet",
                             "cut": cut}}
    size = rec.get("size") or info["size"]
    sheet = {"character": sid, "sheet": f"monster_{size}", **common, "layout": [len(poses), 1], "size": size,
             "floating": bool(info.get("floating")), "flip_frames": [], "poses": poses,
             **({"points": rec["points"]} if rec.get("points") else {}),
             **({"frame": "tall"} if info.get("frame") == "tall" else {}),
             "route": "MSR G-R: ChatGPT render via Drive, imported by monster_sheet.py (house palette, no AI call)",
             "cut": cut}
    kneel = {"character": sid, "sheet": "kneel", **common, "foot_row": info["foot"],
             "settings": {"route": "MSR: the render's KNEEL key in the idle's cell (monster_sheet.py)"}}
    return {sheet["sheet"]: sheet, "kneel": kneel}


def check(meta: dict, gen: Path | None = None) -> str | None:
    """A monster_sheet.py approved json (sheet, kneel or msr_keys): its recipe's renders match the recorded sha256s and
    re-importing them gives the approved png byte for byte. None when it holds, else the reason."""
    from gen import monster_sheet as MS
    gen = gen or MS.HERE
    sid, name = meta.get("character"), meta.get("sheet")
    try:
        rec = MS.recipe(sid, gen / "monster_sheet.yaml")
        want = [{k: r[k] for k in ("file", "sha256", "job")} for r in rec["renders"]]
        if want != meta.get("sources"):
            return "the recipe's renders / sha256 differ from the approved json"
        frames, info = MS.cut(sid, rec, gen)
    except SystemExit as e:
        return str(e)
    img = MS.images(frames, info, rec).get(name)
    if img is None:
        return f"the re-import makes no {name}"
    path = gen / "approved" / sid / f"{name}.png"
    if not path.is_file():
        return f"approved/{sid}/{name}.png missing"
    have = np.asarray(Image.open(path).convert("RGBA"))
    return None if np.array_equal(np.asarray(img), have) else f"approved/{sid}/{name}.png differs from the re-import"
