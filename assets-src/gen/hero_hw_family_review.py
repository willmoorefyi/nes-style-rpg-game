"""Pass RG (docs/REMIX_GEAR_PLAN.md 10): the review page of a weapon family on the heroes that can show it.
`hero_hw_family_review.py <out dir> <profile> <class,class> <weapon,weapon>`: per class and weapon the idle, walk, run,
kneel and attack GIFs (the profile's keys of weapon-motion.yaml, e.g. thrust) and one flat sheet of every frame, on
magenta at 4x, composed by HoldAtlas as the game places the weapon. Weapons may be Remix gear (items_family).
Profile `throw` (the chakram) plays the slash keys in place and adds a mock of the flight the game does not draw yet:
from the strike key the hand is empty and the weapon spins out to the left and back (`flight`)."""
from __future__ import annotations

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image

from gen.hero_hw_poses import HoldAtlas
from gen.hero_hw_review import BG, CELL, PAD, S, label

KEYS = {"thrust": ("draw", "lunge", "recover"), "slash": ("wind", "strike", "follow")}   # types/weapons.ts PROFILE_KEYS
KEYS_FROM = {"throw": "slash"}
TIMES = {"thrust": (8, 6, 8), "throw": (8, 6, 10)}                                      # weapon-motion.yaml profiles
REACH = 120      # native px the mock flight travels left of the cell


def loops(profile: str) -> dict[str, tuple[str, list[tuple[str, int]]]]:
    """tag -> (animation, [(frame, 60 fps frames)])."""
    keys = KEYS_FROM.get(profile, profile)
    (k1, k2, k3), (f1, f2, f3) = KEYS[keys], TIMES[profile]
    return {"idle": ("idle", [("ready", 30), ("idle_b", 30)]),
            "walk": ("walk", [(f"walk_{c}", 8) for c in "abcd"]),
            "run": ("run", [(f"run_{c}", 6) for c in "abcd"]),
            "kneel": ("kneel", [("ready", 12), ("kneel_in1", 4), ("kneel_in2", 4), ("kneel", 30), ("kneel_b", 30)]),
            profile: (f"attack_{keys}", [("ready", 14)] + [(f"{keys}_{k}", n) for k, n in
                      (("b1", 4), (k1, f1), (k2, f2), ("b2", 4), (k3, f3), ("b3", 4))])}


def tile(at: HoldAtlas, cls: str, name: str, weapon: str, anim: str | None, text: str) -> Image.Image:
    return label(at.frame(cls, name, weapon, anim)[0], text)


def flight(at: HoldAtlas, cls: str, weapon: str, anim: str, steps: list[tuple[str, int]]) -> tuple[list, list]:
    """The mock throw: (GIF frames, their durations in ms), one frame every 2 ticks. Up to the contact key the weapon
    is in the hand; from it the hand is empty and the weapon spins out REACH px to the left and back to the hand."""
    import math
    keys = [n for n, _ in steps]
    c = next(i for i, n in enumerate(keys) if n.endswith(("_strike", "_lunge")))
    g = at.grip(cls, keys[c], anim, weapon)[0]
    total = sum(n for _, n in steps[c:])
    spin = at.w["weapons"][weapon]["frames"]
    frames, times, t = [], [], 0
    for i, (name, n) in enumerate(steps):
        for u in range(0, n, 2) if i >= c else [0]:
            body = at.frame(cls, name, weapon if i < c else None, anim)[0]
            im = Image.new("RGBA", (body.width + REACH * S, body.height), BG)
            im.alpha_composite(body, (REACH * S, 0))
            if i >= c:
                k = math.sin(math.pi * (t + u) / total)
                x, y, w, h, _gx, _gy = spin[((t + u) * 3) % len(spin)]
                piece = at.wpage.crop((x, y, x + w, y + h)).resize((w * S, h * S), Image.Resampling.NEAREST)
                cx, cy = REACH + PAD + g["x"] - k * (REACH + PAD), PAD + g["y"] - 6 * k
                im.alpha_composite(piece, (max(0, round(cx * S - piece.width / 2)), max(0, round(cy * S - piece.height / 2))))
            frames.append(label(im, "throw (flight mocked)").convert("RGB"))
            times.append(max(20, round((n if i < c else min(2, n - u)) * 1000 / 60 / 10) * 10))
        if i >= c:
            t += n
    return frames, times


def write(out: Path, profile: str, classes: list[str], weapons: list[str]) -> Path:
    if profile not in TIMES:
        raise SystemExit(f"hero_hw_family_review: profiles listed so far: {', '.join(TIMES)}")
    out.mkdir(parents=True, exist_ok=True)
    at = HoldAtlas()
    html = ["<html><body style='background:#222;color:#eee;font-family:sans-serif'>",
            f"<h1>{', '.join(weapons)} on {', '.join(classes)} ({profile})</h1>"]
    for cls in classes:
        poses = at.entry(cls)["poses"]
        for weapon in weapons:
            html.append(f"<h2>{cls}: {weapon}</h2>")
            for tag, (anim, steps) in loops(profile).items():
                if not all(n in poses for n, _ in steps):
                    continue
                tiles = [tile(at, cls, n, weapon, anim, tag).convert("RGB") for n, _ in steps]
                times = [max(20, round(n * 1000 / 60 / 10) * 10) for _, n in steps]
                if tag == "throw":
                    tiles, times = flight(at, cls, weapon, anim, steps)
                f = f"{cls}_{weapon}_{tag}.gif"
                tiles[0].save(out / f, save_all=True, append_images=tiles[1:], loop=0, duration=times)
                html.append(f"<img src='{f}'>")
            names = [n for _a, st in loops(profile).values() for n, _ in st if n in poses]
            names = list(dict.fromkeys(names + [n for n in ("victory", "hurt", "defend", "cast") if n in poses]))
            tiles = [tile(at, cls, n, weapon, None, n) for n in names]
            cols = 8
            sheet = Image.new("RGBA", (cols * (tiles[0].width + 4), -(-len(tiles) // cols) * (tiles[0].height + 4)), (20, 20, 28, 255))
            for k, t in enumerate(tiles):
                sheet.paste(t, (k % cols * (t.width + 4), k // cols * (t.height + 4)))
            sheet.save(out / f"sheet_{cls}_{weapon}.png")
            html.append(f"<h3>every frame</h3><img src='sheet_{cls}_{weapon}.png' style='max-width:100%'>")
    html.append("</body></html>")
    (out / "index.html").write_text("\n".join(html) + "\n")
    return out / "index.html"


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 4:
        raise SystemExit(__doc__)
    print(write(Path(a[0]), a[1], a[2].split(","), a[3].split(",")))
