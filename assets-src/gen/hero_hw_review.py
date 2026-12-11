"""Pass HW (docs/HERO_WEAPON_PLAN.md 11): a redrawn hero's animations as the game draws them, weapon included.

  python3 -I assets-src/gen/hero_hw_review.py <class> [<class> ...] --out DIR [--pick cls/frame,...]

Reads the built atlases (assets/sprites/battle-characters-ai*.{png,json}, weapons-ai.{png,json}) and composes each
frame the runtime way (HeroWeaponView: a `back` weapon under the body, a `front` one over it with the fist patch over
the weapon). Writes per class and sequence <class>_<seq>.gif (game speed, 60 fps frame counts), _slow.gif (x4) and
_frames.png (every frame side by side, labelled with its name, frames and grip). `--pick` writes DIR/pick.png with the
named frames. `--summary` writes DIR/<class>_summary.png: one row per sequence with its drawn keys only (no bridges), the
one page a person looks at once the gates and the reviewer pass (plan 11, "Review loop"). The sprite-reviewer reads
these composites, not the bare body sheet.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "assets-src") not in sys.path:
    sys.path.insert(0, str(ROOT / "assets-src"))
SPR = ROOT / "assets" / "sprites"
S, CELL, PAD = 4, 80, 40
BG = (255, 0, 255, 255)   # review backgrounds are magenta (user, 2026-12-10): no palette colour hides in it
PROFILES = {"slash": (("wind", "strike", "follow"), (8, 6, 10), "long_sword"),
            "heavy": (("raise", "strike", "follow"), (12, 6, 12), "hammer"),
            "thrust": (("draw", "lunge", "recover"), (8, 6, 8), "rapier"),
            "flail": (("wind", "whirl", "snap"), (8, 12, 8), "iron_nunchaku"),
            "punch": (("chamber", "jab", "recover"), (6, 6, 8), None)}
HELD = "long_sword"


class Atlas:
    def __init__(self) -> None:
        self.a = json.loads((SPR / "battle-characters-ai.json").read_text())
        self.w = json.loads((SPR / "weapons-ai.json").read_text())
        self.wpage = Image.open(SPR / self.w["page"]["file"]).convert("RGBA")
        self.pages: dict[int, Image.Image] = {}

    def entry(self, cls: str) -> dict:
        return self.a["sheets"][f"{cls}@hw"]

    def _page(self, i: int) -> Image.Image:
        if i not in self.pages:
            self.pages[i] = Image.open(SPR / self.a["pages"][i]["file"]).convert("RGBA")
        return self.pages[i]

    def frame(self, cls: str, name: str, weapon: str | None) -> tuple[Image.Image, dict | None]:
        e = self.entry(cls)
        page = self._page(e["page"])
        i = e["poses"].index(name)
        c, r = i % e["cols"], i // e["cols"]
        body = page.crop((c * CELL, (e["row"] + r) * CELL, (c + 1) * CELL, (e["row"] + r + 1) * CELL))
        fist = page.crop((c * CELL, (e["fistRow"] + r) * CELL, (c + 1) * CELL, (e["fistRow"] + r + 1) * CELL))
        g = e["grips"].get(name)
        im = Image.new("RGBA", (CELL + 2 * PAD, CELL + 2 * PAD), BG)
        w = None
        if g and weapon and not g.get("drop"):
            from gen.weapon_cut import atlas_frame
            x, y, ww, hh, gx, gy = atlas_frame(self.w["weapons"][weapon], g, name)
            w = (self.wpage.crop((x, y, x + ww, y + hh)), (round(PAD + g["x"] - gx), round(PAD + g["y"] - gy)))
        if w and g["z"] == "back":
            im.alpha_composite(*w)
        im.alpha_composite(body, (PAD, PAD))
        if w and g["z"] == "front":
            im.alpha_composite(*w)
            im.alpha_composite(fist, (PAD, PAD))
        return im.resize((im.width * S, im.height * S), Image.Resampling.NEAREST), g


def label(im: Image.Image, text: str) -> Image.Image:
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 18], fill=(20, 20, 28, 255))
    d.text((4, 3), text, fill=(240, 240, 240))
    return im


def sequences(poses: list[str]) -> dict[str, tuple[list[tuple[str, int]], str | None]]:
    out: dict[str, tuple[list[tuple[str, int]], str | None]] = {}
    for p, ((k1, k2, k3), (f1, f2, f3), wid) in PROFILES.items():
        out[f"attack_{p}"] = ([("ready", 12), (f"{p}_b1", 4), (f"{p}_{k1}", f1), (f"{p}_{k2}", f2), (f"{p}_b2", 4),
                               (f"{p}_{k3}", f3), (f"{p}_b3", 4)], wid)
    out["idle"] = ([("ready", 30), ("idle_b", 30)], HELD)
    out["cast"] = ([("ready", 12), ("cast_gather", 6), ("cast", 18), ("cast_rise", 6), ("cast_release", 6)], HELD)
    out["kneel"] = ([("ready", 12), ("kneel_in1", 4), ("kneel_in2", 4), ("kneel", 48), ("kneel_b", 48),
                     ("kneel_in2", 3), ("kneel_in1", 3)], HELD)
    out["walk"] = ([("walk_a", 8), ("ready", 8), ("walk_b", 8), ("ready", 8)], HELD)
    out["run"] = ([("run_a", 6), ("run_b", 6)], HELD)
    out["poses"] = ([(n, 40) for n in ("ready_gauge", "defend", "offhand", "chant_b", "item", "evade", "hurt", "down",
                                       "victory", "victory_b")], HELD)
    return {k: v for k, v in out.items() if all(n in poses for n, _ in v[0])}


def _info(name: str, n: int, g: dict | None) -> str:
    if not g:
        return f"{name} ({n}f) no weapon"
    return f"{name} ({n}f) {g['z']} {g['angle']:.0f}deg"


def write(at: Atlas, cls: str, tag: str, steps, wid, out: Path) -> None:
    tiles, durs = [], []
    for name, n in steps:
        im, g = at.frame(cls, name, wid)
        tiles.append(label(im, _info(name, n, g)))
        durs.append(n)
    for slow, suffix in ((1, ""), (4, "_slow")):
        rgb = [t.convert("RGB") for t in tiles]
        ms = [max(20, round(n * 1000 / 60 * slow / 10) * 10) for n in durs]
        rgb[0].save(out / f"{cls}_{tag}{suffix}.gif", save_all=True, append_images=rgb[1:], duration=ms, loop=0)
    strip = Image.new("RGBA", (sum(t.width + 4 for t in tiles), tiles[0].height), (20, 20, 28, 255))
    x = 0
    for t in tiles:
        strip.paste(t, (x, 0))
        x += t.width + 4
    strip.save(out / f"{cls}_{tag}_frames.png")


def summary(at: Atlas, cls: str, out: Path, flags: dict | None = None) -> Path:
    """One row per sequence, its drawn keys only, each labelled (a frame the lint warned about gets its check names)."""
    flags = flags or {}
    keys = set(json.loads((ROOT / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["poses"])
    rows = []
    for tag, (steps, wid) in sequences(at.entry(cls)["poses"]).items():
        names = list(dict.fromkeys(n for n, _ in steps if n in keys and (n != "ready" or tag == "idle")))
        tiles = []
        for n in names:
            im, g = at.frame(cls, n, wid)
            im = im.crop((PAD * S // 2, PAD * S // 2, im.width - PAD * S // 2, im.height - PAD * S // 2))
            lab = n + (" !" + ",".join(sorted({f["check"] for f in flags.get(n, [])})) if n in flags else "")
            tiles.append(label(im, lab))
        for k in range(0, len(tiles), 6):         # long rows wrap
            rows.append((tag if k == 0 else "", tiles[k:k + 6]))
    tw, th = rows[0][1][0].size
    width = max(len(t) for _, t in rows) * (tw + 4) + 120
    sheet = Image.new("RGBA", (width, len(rows) * (th + 4)), (20, 20, 28, 255))
    d = ImageDraw.Draw(sheet)
    for r, (tag, tiles) in enumerate(rows):
        y = r * (th + 4)
        d.text((6, y + th // 2), tag, fill=(240, 240, 240))
        for k, t in enumerate(tiles):
            sheet.paste(t, (120 + k * (tw + 4), y))
    p = out / f"{cls}_summary.png"
    sheet.save(p)
    return p


def pick(at: Atlas, names: list[str], out: Path, cols: int = 6) -> Path:
    tiles = []
    for cn in names:
        cls, n = cn.split("/")
        wid = next((w for p, (_, _, w) in PROFILES.items() if n.startswith(p + "_")), HELD)
        im, g = at.frame(cls, n, wid)
        tiles.append(label(im, f"{cls} " + _info(n, 0, g)))
    w, h = tiles[0].size
    sh = Image.new("RGBA", (w * min(cols, len(tiles)), h * ((len(tiles) + cols - 1) // cols)), (20, 20, 28, 255))
    for k, t in enumerate(tiles):
        sh.paste(t, (k % cols * w, k // cols * h))
    p = out / "pick.png"
    sh.save(p)
    return p


def main(argv: list[str]) -> int:
    if "--out" not in argv:
        print(__doc__)
        return 2
    out = Path(argv[argv.index("--out") + 1])
    out.mkdir(parents=True, exist_ok=True)
    picks = argv[argv.index("--pick") + 1].split(",") if "--pick" in argv else []
    classes = [a for i, a in enumerate(argv)
               if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--out", "--pick"))]
    at = Atlas()
    for cls in classes:
        for tag, (steps, wid) in sequences(at.entry(cls)["poses"]).items():
            write(at, cls, tag, steps, wid, out)
    if picks:
        print(pick(at, picks, out))
    if "--summary" in argv:
        from gen import hero_weapon_lint as WL
        for cls in classes:
            print(summary(at, cls, out, WL.lint_class(cls)))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
