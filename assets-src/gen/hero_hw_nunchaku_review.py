"""Pass HW, D-HW45: the review page of the two-stick nunchaku (hero_hw_nunchaku.py review): per class and weapon,
every pose "today" (the folded `rest` frame at the fist, as before D-HW45) beside "new", walk / run / flail GIFs, and
one flat sheet per class and weapon. Magenta backgrounds, 4x. Screenshots named shot_*.png in the folder are listed."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

from gen import hero_hw_nunchaku as N
from gen.hero_hw_poses import HoldAtlas
from gen.hero_hw_review import BG, CELL, label

S, PAD = 4, 22
CLASSES = ("monk", "master", "ninja")
WEAPONS = ("wooden_nunchaku", "iron_nunchaku")
STILLS = ("ready", "idle_b", "ready_gauge", "victory", "victory_b", "kneel", "kneel_b", "hurt", "cast", "chant_b",
          "defend", "item", "evade", "offhand")
LOOPS = {"walk": [(f"walk_{c}", 8) for c in "abcd"], "run": [(f"run_{c}", 6) for c in "abcd"],
         "kneel_in": [("ready", 12), ("kneel_in1", 4), ("kneel_in2", 4), ("kneel", 30)],
         "cast_seq": [("ready", 12), ("cast_gather", 6), ("cast", 18), ("cast_rise", 6), ("cast_release", 6)],
         "flail": [("ready", 12), ("flail_b1", 4), ("flail_wind", 8), ("flail_whirl", 3), ("flail_whirl#", 3),
                   ("flail_whirl", 3), ("flail_whirl#", 3), ("flail_b2", 4), ("flail_snap", 8), ("flail_b3", 4)]}


def _old(at: HoldAtlas, cls: str, name: str, weapon: str, tick: int = 0) -> Image.Image:
    """The named-frame composition (every frame before D-HW45; the flail keys still): the frame at the fist."""
    from gen import hero_hw_blade as HB
    from gen.weapon_cut import named_frame
    e = at.entry(cls)
    im = Image.new("RGBA", (CELL + 2 * PAD, CELL + 2 * PAD), (0, 0, 0, 0))
    body = at._layers(cls, name, None)[0]
    row = HB.hold_for(e.get("bladeHold"), "nunchaku", name, None)
    im.alpha_composite(body, (PAD, PAD))
    if row:
        x, y, w, h, gx, gy = at.w["weapons"][weapon]["named"][named_frame(name, tick)]
        piece = at.wpage.crop((x, y, x + w, y + h))
        if row["z"] == "back":
            under = Image.new("RGBA", im.size, (0, 0, 0, 0))
            under.alpha_composite(piece, (round(PAD + row["x"] - gx), round(PAD + row["y"] - gy)))
            under.alpha_composite(im)
            im = under
        else:
            im.alpha_composite(piece, (round(PAD + row["x"] - gx), round(PAD + row["y"] - gy)))
            if row.get("over"):
                im.alpha_composite(at._over(cls, name), (PAD, PAD))
    return im


def tile(at: HoldAtlas, cls: str, name: str, weapon: str, new: bool, text: str | None = None) -> Image.Image:
    tick = 3 if name.endswith("#") else 0
    name = name.rstrip("#")
    im = N.compose(at, cls, name, weapon, pad=PAD) if new else None
    im = im or _old(at, cls, name, weapon, tick)
    bg = Image.new("RGBA", im.size, BG)
    bg.alpha_composite(im)
    return label(bg.resize((bg.width * S, bg.height * S), Image.Resampling.NEAREST), text or name)


def pair(at, cls, name, weapon) -> Image.Image:
    a, b = tile(at, cls, name, weapon, False, f"{name}: today"), tile(at, cls, name, weapon, True, f"{name}: new")
    out = Image.new("RGBA", (a.width * 2 + 4, a.height), (20, 20, 28, 255))
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 4, 0))
    return out


def write(out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    at = HoldAtlas()
    html = ["<html><body style='background:#222;color:#eee;font-family:sans-serif'>",
            "<h1>D-HW45: the two-stick nunchaku (today / new)</h1>",
            "<p>READY and idle_b: the held stick upright in the fist, the chain to the second stick tucked under the "
            "weapon arm, behind the body. Every other frame: the second stick hangs from the chain. The flail keys "
            "(wind, whirl, snap, b2, b3) keep their drawn frames.</p>"]
    shots = sorted(p.name for p in out.glob("shot_*.png"))
    if shots:
        html.append("<h2>In the game (headless screenshots)</h2>" + "".join(f"<div>{s}<br><img src='{s}'></div>" for s in shots))
    for cls in CLASSES:
        poses = at.entry(cls)["poses"]
        for weapon in WEAPONS:
            html.append(f"<h2>{cls}: {weapon}</h2>")
            for tag, steps in LOOPS.items():
                if not all(n.rstrip("#") in poses for n, _ in steps):
                    continue
                for new in (False, True):
                    tiles = [tile(at, cls, n, weapon, new, f"{tag}: {'new' if new else 'today'}").convert("RGB") for n, _ in steps]
                    f = f"{cls}_{weapon}_{tag}_{'new' if new else 'today'}.gif"
                    tiles[0].save(out / f, save_all=True, append_images=tiles[1:], loop=0,
                                  duration=[max(20, round(n * 1000 / 60 * 2 / 10) * 10) for _, n in steps])
                    html.append(f"<img src='{f}'>")
                html.append("<br>")
            names = [n for n in STILLS if n in poses]
            walk = [n for n in poses if n.startswith(("walk_", "run_", "kneel_in", "cast_", "flail_"))]
            for n in names:
                f = f"{cls}_{weapon}_{n}.png"
                pair(at, cls, n, weapon).save(out / f)
                html.append(f"<img src='{f}'>")
            tiles = [tile(at, cls, n, weapon, True) for n in names + walk]
            cols = 7
            sheet = Image.new("RGBA", (cols * (tiles[0].width + 4), -(-len(tiles) // cols) * (tiles[0].height + 4)), (20, 20, 28, 255))
            for k, t in enumerate(tiles):
                sheet.paste(t, (k % cols * (t.width + 4), k // cols * (t.height + 4)))
            sheet.save(out / f"sheet_{cls}_{weapon}.png")
            html.append(f"<h3>every frame, new</h3><img src='sheet_{cls}_{weapon}.png' style='max-width:100%'>")
    html.append("</body></html>")
    (out / "index.html").write_text("\n".join(html) + "\n")
    return out / "index.html"
