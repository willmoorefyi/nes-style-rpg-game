"""Pass RG (docs/REMIX_GEAR_PLAN.md 10): the review page of a weapon family on the heroes that can show it.
`hero_hw_family_review.py <out dir> <profile> <class,class> <weapon,weapon>`: per class and weapon the idle, walk, run,
kneel and attack GIFs (the profile's keys of weapon-motion.yaml, e.g. thrust) and one flat sheet of every frame, on
magenta at 4x, composed by HoldAtlas as the game places the weapon. Weapons may be Remix gear (items_family)."""
from __future__ import annotations

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image

from gen.hero_hw_poses import HoldAtlas
from gen.hero_hw_review import label


def loops(profile: str) -> dict[str, tuple[str, list[tuple[str, int]]]]:
    """tag -> (animation, [(frame, 60 fps frames)])."""
    return {"idle": ("idle", [("ready", 30), ("idle_b", 30)]),
            "walk": ("walk", [(f"walk_{c}", 8) for c in "abcd"]),
            "run": ("run", [(f"run_{c}", 6) for c in "abcd"]),
            "kneel": ("kneel", [("ready", 12), ("kneel_in1", 4), ("kneel_in2", 4), ("kneel", 30), ("kneel_b", 30)]),
            profile: (f"attack_{profile}", [("ready", 14)] + [(f"{profile}_{k}", n) for k, n in
                      (("b1", 4), ("draw", 8), ("lunge", 6), ("b2", 4), ("recover", 8), ("b3", 4))])}


def tile(at: HoldAtlas, cls: str, name: str, weapon: str, anim: str | None, text: str) -> Image.Image:
    return label(at.frame(cls, name, weapon, anim)[0], text)


def write(out: Path, profile: str, classes: list[str], weapons: list[str]) -> Path:
    if profile != "thrust":
        raise SystemExit("hero_hw_family_review: only the thrust keys are listed so far")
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
                f = f"{cls}_{weapon}_{tag}.gif"
                tiles[0].save(out / f, save_all=True, append_images=tiles[1:], loop=0,
                              duration=[max(20, round(n * 1000 / 60 / 10) * 10) for _, n in steps])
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
