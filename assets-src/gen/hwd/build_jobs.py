"""HW-D (docs/HW_DOWEL_PLAN.md 2.2): ChatGPT Drive job packs for the dowel renders.

  python3 -I assets-src/gen/hwd/build_jobs.py <out_dir> <class> <set> <job> [<job> ...]
    set: blade | staff | haft | flail;  job: a1 | a2 | b  (flail: f)

Each pack: prompt.txt, 1_this_hero.png (the class's HW sheet), 2_partner.png, 3_style.png (barbarian, style only),
4_layout_guide.png (boxes, ground line, the green dowel ruler), layout.json (boxes, keys, grips, scale, set).
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
os.environ["TF_GAME_REPO"] = str(REPO)       # build_hero_jobs fixes REPO when it loads
TOOLS = Path(os.environ.get("TF_TOOLS", Path.home() / "personal/terminal-fantasy-tools"))
_spec = importlib.util.spec_from_file_location("build_hero_jobs", TOOLS / "packs/build_hero_jobs.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

APP = REPO / "assets-src/gen/approved"
MAG = (255, 0, 255)
GREEN, CYAN = (0, 255, 0), (0, 255, 255)
CELL = 80
PROFILES = json.loads((Path(os.environ.get("TF_WIP_DIR", Path.home() / "personal/terminal-fantasy-wip"))
                       / "hw/p1/profiles.json").read_text())

# native px of each set's dowel (weapons-ai.json level frames)
RULER = {"blade": 34, "staff": 57, "haft": 45, "flail": 10}
SET_PROFILES = {"blade": ["slash", "thrust", "punch"], "staff": ["slash"], "haft": ["heavy"], "flail": ["flail"]}
FLAIL_KEYS = ["FLAIL_WIND", "FLAIL_WHIRL", "FLAIL_SNAP", "READY", "VICTORY", "KNEEL", "WALK_A", "RUN_A", "DEFEND"]
TAGS = {"two_hand": "one dowel, both fists", "drop": "dowel on the ground", "guided": "bare fist, no dowel"}
IMG1_KEYS = ["ready", "cast", "hurt", "victory", "kneel", "defend"]

DOWEL = {
    "blade": "a dowel the length of a long sword (about 34 sprite pixels: the green ruler beside each box), held at "
             "ONE end like a sword's hilt: the fist round that end, a short 3-pixel stub of the dowel showing past the "
             "fist on the handle side, the rest of the dowel (the 'blade') pointing away from the hand",
    "staff": "a long dowel the length of a mage's staff (about 57 sprite pixels: the green ruler beside each box). "
             "It is a full-length staff, never a short rod. In the battle idle (READY) and when kneeling it stands "
             "UPRIGHT with its lower end planted on the ground line, the hand gripping it about two thirds of the way "
             "up; in every other pose it is gripped at its MIDDLE, the pole showing clearly on both sides of the fist, "
             "and it is never hidden behind the body",
    "haft": "a dowel the length of an axe or hammer haft (about 45 sprite pixels: the green ruler beside each box), "
            "held near its LOWER end (the butt) like an axe handle; the far, capped end is where the axe or hammer "
            "head would be, pointing away from the hand. In the battle idle it is a ready hold (head end up and "
            "forward), never held by the head end",
    "flail": "a nunchaku made of dowels: two short dowels (about 10 sprite pixels each: the green ruler) joined end to "
             "end by a short green cord (about 6 pixels); ONE dowel is held in the fist, the other swings free on the "
             "cord as the pose's motion would swing it",
}

RULE = """WEAPON RULE (important): this hero holds a plain practice DOWEL instead of a weapon, so a weapon can be added later.
- The held object is {dowel}.
- The dowel is a straight round stick, 2 pixels thick (at the sprite's pixel scale), painted FLAT PURE GREEN #00FF00 with no outline, no shading and no highlight. Its far end (the {far}) has a 2-pixel cap of PURE CYAN #00FFFF. Use #00FF00 and #00FFFF nowhere else in the picture.
- The hand really GRIPS the dowel IN EVERY BOX: the fingers close round it and are drawn OVER it, and the dowel comes out of both sides of the fist. A dowel that only touches a hand, runs beside, under or along a hand or forearm, or lies across the chest or the lap is WRONG: even in a victory or resting pose the dowel stays in the closed fist.
- The cyan cap is always on the far end (the {far}), never at the hand end.
- Where the dowel crosses the body, draw it straight onto the body's own pixels: no magenta, background-coloured or light line beside it.
- Draw the dowel WHOLE, exactly as a real weapon in that pose would be held: where the pose holds it behind the body or a limb, the body hides that part; where it is in front, draw it over the body. Never cut a gap into the body, the legs or the background to make room for it.
- "one dowel, both fists": both fists close on the same dowel, one behind the other along it (like holding a bat).
- "dowel on the ground": the hero has dropped it: the dowel lies flat on the ground line in front of the hero, cyan cap toward the enemies (left), no hand on it.
- "bare fist, no dowel": no dowel at all in that pose; a bare closed fist.
The label under some boxes of image 4 names one of these cases; every other box: hold the dowel as described.
The shield (if the hero has one) is NOT a weapon: draw it as in image 1."""
# D-HWD-1: pass HW's pose texts speak of a blade; the staff and haft sets name their own far end, and the staff's
# READY / KNEEL take R24's planted upright hold (the set's hold clause, plan 2.2).
WORD = {"blade": "blade", "staff": "staff's top end", "haft": "head end", "flail": "free stick"}
STAFF_POSE = {
    "READY": "the battle idle: standing, knees slightly bent, facing left toward the enemies, the staff dowel standing "
             "UPRIGHT beside the near foot, its lower end planted on the ground line, the near hand gripping it about "
             "two thirds of the way up",
    "KNEEL": "exhausted (a status effect, not defeat): down on one knee, head low, panting, leaning on the staff dowel "
             "which stands UPRIGHT in front, its lower end planted on the ground, the near hand gripping it about two "
             "thirds of the way up",
}
FAR = {"blade": "blade's tip", "staff": "staff's top", "haft": "head end", "flail": "free end of each stick"}


def hw_sheet(cls: str) -> tuple[Image.Image, dict]:
    d = APP / cls / "hw"
    return Image.open(d / "battle.png").convert("RGBA"), json.loads((d / "battle.json").read_text())


def hw_keys(cls: str, names: list[str]) -> dict[str, Image.Image]:
    im, meta = hw_sheet(cls)
    cols = meta["layout"][0]
    out = {}
    for n in names:
        if n in meta["poses"]:
            i = meta["poses"].index(n)
            out[n.upper()] = im.crop(((i % cols) * CELL, (i // cols) * CELL, (i % cols + 1) * CELL, (i // cols + 1) * CELL))
    return out


def labelled(keys: dict[str, Image.Image], title: str, s: int = 4) -> Image.Image:
    gap, top = 16, 70
    order = list(keys)
    W = len(order) * (CELL * s + gap) + gap
    out = Image.new("RGB", (W, CELL * s + top + gap), MAG)
    dr = ImageDraw.Draw(out)
    dr.text((gap, 6), title, fill=(0, 0, 0), font=B.font(26))
    for i, k in enumerate(order):
        x = gap + i * (CELL * s + gap)
        big = keys[k].resize((CELL * s, CELL * s), Image.Resampling.NEAREST)
        out.paste(big, (x, top), big)
        dr.text((x, 38), k.replace("_", " "), fill=(0, 0, 0), font=B.font(22))
    return out


def job_keys(cls: str, st: str, job: str) -> list[str]:
    if ":" in job:                       # E5 fix job: "<job>-fix<n>:KEY,KEY" redraws only the named keys
        return job.split(":", 1)[1].split(",")
    if st == "flail":
        return FLAIL_KEYS
    if job in B.A_JOBS:
        return B.A_JOBS[job]
    drawn = PROFILES[cls]["drawn"]
    return [k for p in SET_PROFILES[st] if p in drawn for k in B.PROFILE_KEYS[p]]


def grip(cls: str, k: str) -> str:
    return B.pose(cls, k)[1]


def guide(keys: list[str], cls: str, ruler: int):
    cols, rows, bw, lab, gap = 3, 3, 276, 48, 30
    out = Image.new("RGB", B.CANVAS, MAG)
    dr = ImageDraw.Draw(out)
    ox = (B.CANVAS[0] - (cols * bw + (cols - 1) * gap)) // 2
    oy = (B.CANVAS[1] - (rows * (bw + lab) + (rows - 1) * 12)) // 2
    s = bw / CELL
    boxes = {}
    for i, k in enumerate(keys):
        c, r = i % cols, i // cols
        x0, y0 = ox + c * (bw + gap), oy + r * (bw + lab + 12) + lab
        boxes[k] = [x0, y0, x0 + bw, y0 + bw]
        dr.rectangle([x0, y0, x0 + bw - 1, y0 + bw - 1], outline=(150, 150, 150), width=2)
        gy = y0 + int((B.FOOT + 0.5) * s)
        dr.line([x0 + 4, gy, x0 + bw - 5, gy], fill=(170, 0, 170), width=2)
        L = int(ruler * s)                                     # the dowel ruler, top-left inside the box
        dr.line([x0 + 8, y0 + 10, x0 + 8 + L, y0 + 10], fill=GREEN, width=max(2, int(2 * s)))
        dr.line([x0 + 8 + L - int(2 * s), y0 + 10, x0 + 8 + L, y0 + 10], fill=CYAN, width=max(2, int(2 * s)))
        dr.text((x0 + 2, y0 - lab + 2), k.replace("_", " "), fill=(0, 0, 0), font=B.font(20))
        t = TAGS.get(grip(cls, k))
        if t:
            dr.text((x0 + 2, y0 - lab + 24), t, fill=(40, 40, 40), font=B.font(15))
    return out, boxes, s


def prompt(cls: str, st: str, keys: list[str], pal: str) -> str:  # noqa: C901
    partner = B.PAIRS[cls]
    def text(k):
        t = STAFF_POSE[k] if st == "staff" and k in STAFF_POSE else B.pose(cls, k)[0]
        t = t.replace("the weapon's", "the dowel's").replace("weapon", "dowel")
        if st != "blade":
            t = t.replace("its hilt", "its grip").replace("blade", WORD[st])
        tag = TAGS.get(grip(cls, k))
        return f"- {k.replace('_', ' ')}: {t}" + (f" [{tag}]" if tag else "")
    poses = "\n".join(text(k) for k in keys)
    rule = RULE.format(dowel=DOWEL[st], far=FAR[st])
    return f"""Pixel-art hero battle sprites for an SNES-style 16-bit RPG battle screen.

Image 1 shows THIS hero ({cls.replace('_', ' ')}) as it looks today, in its labelled poses, empty-handed: {B.LOOK[cls]}.
Image 2 shows its partner class ({partner.replace('_', ' ')}) for reference only: the two must read as the same person / the same family of design.
Image 3 is a STYLE reference only (another hero of this game, drawn the way the new sprites should be drawn: line weight, shading, palette depth, proportions). Do not copy its character, costume or colours.

Redraw THIS SAME hero from image 1, faithfully: same face, hair, costume, armour, colours, shield (if any), proportions and silhouette, in the crisp style of image 3. This is a careful redraw of an existing character, not a new design. Every pose faces LEFT toward the enemies, except where a pose says otherwise.

Image 4 is the layout guide: draw one figure inside each labelled box, in that box only, standing with its feet on the box's thin dark-magenta ground line. Every figure is the same size as image 1's figures relative to their boxes (the figure about 85-90 % of the box height when standing), and figures (and their dowels) never touch or cross their box. The green line with a cyan end at the top of each box shows the dowel's length at this scale.

COLOURS: use image 1's colours exactly; its READY pose is drawn with these colours (hex), keep the hair, skin, costume and trim on the same colours in every pose: {pal}.

{rule}

Poses (one per box, each clearly different from the others):
{poses}

Format rules:
- background: flat pure magenta #FF00FF everywhere outside the figures and dowels (no gradient, no texture);
- crisp pixel art, a dark outline, light from the top left, a limited SNES palette matching image 1;
- no text, labels, box outlines, ground lines, rulers, shadows or borders in the output: remove all of image 4's guides and keep only the figures (and their dowels) on magenta at the same positions;
- no effects: no magic, glows, sparks, motion lines or dust;
- output one square image of the same size and layout as image 4."""


def build(out_dir: Path, cls: str, st: str, jobs: list[str]) -> None:
    me = hw_keys(cls, IMG1_KEYS)
    partner = hw_keys(B.PAIRS[cls], IMG1_KEYS)
    pal = B.palette_hex(me["READY"])
    style = Image.open(APP / "barbarian/battle.png").convert("RGBA")
    style_keys = {k: style.crop((i * CELL, 0, (i + 1) * CELL, CELL)) for i, k in enumerate(B.CORE)}
    for job in jobs:
        keys = job_keys(cls, st, job)
        job = job.split(":", 1)[0]
        name = f"hwd-{cls}-{st}-{job}"
        d = out_dir / name
        d.mkdir(parents=True, exist_ok=True)
        labelled(me, f"IMAGE 1: THIS HERO ({cls.upper()}) TODAY, empty-handed").save(d / "1_this_hero.png")
        labelled(partner, f"IMAGE 2: PARTNER ({B.PAIRS[cls].upper()}), reference only").save(d / "2_partner.png")
        labelled(style_keys, "IMAGE 3: STYLE REFERENCE ONLY (another hero)").save(d / "3_style.png")
        g, boxes, s = guide(keys, cls, RULER[st])
        g.save(d / "4_layout_guide.png")
        (d / "prompt.txt").write_text(prompt(cls, st, keys, pal) + "\n")
        (d / "layout.json").write_text(json.dumps({
            "class": cls, "set": st, "job": job, "keys": keys, "boxes": boxes,
            "grips": {k: grip(cls, k) for k in keys}, "scale": s, "cell": [CELL, CELL], "foot": B.FOOT,
            "canvas": list(B.CANVAS), "ruler": RULER[st]}, indent=1))
        print(d)


if __name__ == "__main__":
    a = sys.argv[1:]
    build(Path(a[0]), a[1], a[2], a[3:])
