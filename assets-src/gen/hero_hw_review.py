"""Pass HW (docs/HERO_WEAPON_PLAN.md 11): a redrawn hero's animations as the game draws them, weapon included.

  python3 -I assets-src/gen/hero_hw_review.py <class> [<class> ...] --out DIR [--pick cls/frame,...] [--summary [--bridges]]

Reads the built atlases (assets/sprites/battle-characters-ai*.{png,json}, weapons-ai.{png,json}) and composes each
frame the runtime way (HeroWeaponView: a `back` weapon under the body, a `front` one over it with the fist patch over
the weapon). Writes per class and sequence <class>_<seq>.gif (game speed, 60 fps frame counts), _slow.gif (x4) and
_frames.png (every frame side by side, labelled with its name, frames and grip). `--pick` writes DIR/pick.png with the
named frames. `--summary` writes DIR/<class>_summary.png: one row per sequence with its drawn keys only (no bridges), the
one page a person looks at once the gates and the reviewer pass (plan 11, "Review loop"). `--bridges` (with --summary)
adds each sequence's bridge and drop frames beside their keys; it is opt-in (off unless passed: plan 11.1 step 4 and
the sprite-reviewer brief run --summary without it). Frames of a row that draw px-identically share one tile, named
after each (`hero_hw_summary.row_tiles`). The summary's crop is one window per class round every tile's body and
weapon (repair E2, HW2-19), so no weapon is cut. The sprite-reviewer reads these composites, not the bare body sheet.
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
from gen.hero_hw_sequences import (HELD, MOVE_FRAMES, PROFILES, aliased_run_frames, cycles, move_ids,  # noqa: E402,F401
                                   sequences, weapon_for)
from gen.hero_hw_strips import _info, label, pick, write  # noqa: E402,F401


class Atlas:
    def __init__(self) -> None:
        self.a = json.loads((SPR / "battle-characters-ai.json").read_text())
        self.w = json.loads((SPR / "weapons-ai.json").read_text())
        self.wpage = Image.open(SPR / self.w["page"]["file"]).convert("RGBA")
        self.pages: dict[int, Image.Image] = {}
        self.offhand: str | None = None   # pass RA3: the weapon id drawn at a frame's `off` grip (a dual class)
        self.rule: dict | None = None     # weapon-motion.yaml `groundRule` (HoldAtlas loads it; none here)

    def off_z(self, cls: str, name: str, g: dict) -> str:
        """The off-hand weapon's layer: the `off` grip's recorded `z` (HoldAtlas: the animation's `offHand` first)."""
        return g["z"]

    def _off(self, cls: str, name: str):
        """Pass RA3 (heldPlacement.ts, place `off`): (the off-hand weapon's image, its top-left on the canvas, its
        layer) at frame `name`'s `off` grip, point and angle alone (no hold; its fist patch is `_off_over`); None without an off-hand
        weapon or an `off` grip. With a ground rule (HoldAtlas) it is rested on the ground as the game rests it
        (heldPlacement.ts `placeApart`, hero_hw_ground.off_place)."""
        rec = self.entry(cls)["grips"].get(name) or {}
        g = rec.get("off")
        if not g or not self.offhand:
            return None
        from gen import hero_hw_ground as HG, hero_hw_hold as HD
        (x, y, ww, hh, _gx, _gy), at, _i = HG.off_place(self.w["weapons"][self.offhand], rec, name,
                                                        HD.foot_row(self.a, self.entry(cls)), self.rule)
        return (self.wpage.crop((x, y, x + ww, y + hh)), (round(PAD + at[0]), round(PAD + at[1])),
                self.off_z(cls, name, g))

    def _off_over(self, cls: str, name: str):
        """Pass RA-F: frame `name`'s cell of the sheet's off-over band (the off fist's own px), drawn over a `front`
        off-hand weapon as the game draws it (heldPlacement.ts `placedGrip`, place `off`); None when the frame's off
        grip has no patch (`grips.<frame>.off.over`). Without it a review page shows the off weapon lying on the hand."""
        e = self.entry(cls)
        if not ((e["grips"].get(name) or {}).get("off") or {}).get("over") or "offOverRow" not in e:
            return None
        i = e["poses"].index(name)
        c, r = i % e["cols"], e["offOverRow"] + i // e["cols"]
        return self._page(e["page"]).crop((c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL))

    def entry(self, cls: str) -> dict:
        return self.a["sheets"][f"{cls}@hw"]

    def _page(self, i: int) -> Image.Image:
        if i not in self.pages:
            self.pages[i] = Image.open(SPR / self.a["pages"][i]["file"]).convert("RGBA")
        return self.pages[i]

    def _layers(self, cls: str, name: str, weapon: str | None):
        """(body cell, fist cell, grip, (weapon image, its top-left on the canvas) or None), before any compositing."""
        e = self.entry(cls)
        page = self._page(e["page"])
        i = e["poses"].index(name)
        c, r = i % e["cols"], i // e["cols"]
        body = page.crop((c * CELL, (e["row"] + r) * CELL, (c + 1) * CELL, (e["row"] + r + 1) * CELL))
        fist = page.crop((c * CELL, (e["fistRow"] + r) * CELL, (c + 1) * CELL, (e["fistRow"] + r + 1) * CELL))
        g = e["grips"].get(name)
        w = None
        if g and weapon and not g.get("drop"):
            from gen.weapon_cut import atlas_frame
            x, y, ww, hh, gx, gy = atlas_frame(self.w["weapons"][weapon], g, name)
            w = (self.wpage.crop((x, y, x + ww, y + hh)), (round(PAD + g["x"] - gx), round(PAD + g["y"] - gy)))
        return body, fist, g, w

    def frame(self, cls: str, name: str, weapon: str | None) -> tuple[Image.Image, dict | None]:
        if weapon and "twoStick" in self.w["weapons"].get(weapon, {}):     # D-HW45: two sticks and a chain
            from gen import hero_hw_chain as CH                            # E8: or a handle, a chain and a head
            two = CH.compose(self, cls, name, weapon, pad=PAD)
            if two is not None:
                im = Image.new("RGBA", two.size, BG)
                im.alpha_composite(two)
                return im.resize((im.width * S, im.height * S), Image.Resampling.NEAREST), self.entry(cls)["grips"].get(name)
        body, fist, g, w = self._layers(cls, name, weapon)
        off = self._off(cls, name)      # RA3: the off-hand weapon is next to the body on its layer (PartySpriteView)
        im = Image.new("RGBA", (CELL + 2 * PAD, CELL + 2 * PAD), BG)
        if w and g["z"] == "back":
            im.alpha_composite(*w)
        if off and off[2] == "back":
            im.alpha_composite(off[0], off[1])
        im.alpha_composite(body, (PAD, PAD))
        if off and off[2] == "front":
            im.alpha_composite(off[0], off[1])
            patch = self._off_over(cls, name)   # RA-F: the off fist's px over the off weapon (heldPlacement.ts `over`)
            if patch:
                im.alpha_composite(patch, (PAD, PAD))
        if w and g["z"] == "front":
            im.alpha_composite(*w)
            im.alpha_composite(fist, (PAD, PAD))
        return im.resize((im.width * S, im.height * S), Image.Resampling.NEAREST), g

    def content_box(self, cls: str, name: str, weapon: str | None) -> tuple[int, int, int, int] | None:
        """Repair E2 (HW2-19): the box (x0, y0, x1, y1; native px of frame()'s canvas, x1 / y1 exclusive) of the body's
        and the weapon's opaque px, measured on the layers before they go on the magenta background (on the composite
        every px is opaque). None when the frame is empty."""
        body, _fist, _g, w = self._layers(cls, name, weapon)
        boxes = []
        b = body.getchannel("A").getbbox()
        if b:
            boxes.append((b[0] + PAD, b[1] + PAD, b[2] + PAD, b[3] + PAD))
        for im, at in ([w] if w else []) + [o[:2] for o in [self._off(cls, name)] if o]:
            wb = im.getchannel("A").getbbox()
            if wb:
                boxes.append((wb[0] + at[0], wb[1] + at[1], wb[2] + at[0], wb[3] + at[1]))
        if not boxes:
            return None
        return min(q[0] for q in boxes), min(q[1] for q in boxes), max(q[2] for q in boxes), max(q[3] for q in boxes)


CROP_MARGIN = 4      # native px kept round the class's content box on the summary (repair E2)
LABEL_H = 19         # 4x px of the label bar label() paints over a tile's top (rows 0..18)


def summary_names(at: Atlas, cls: str, bridges: bool = False) -> list[tuple[str, list[str], str | None]]:
    """[(sequence, its summary frames, weapon)]: per sequence its drawn keys (READY only on idle) in play order, and
    with `bridges` its bridge and drop frames too, each beside the keys it joins."""
    keys = set(json.loads((ROOT / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["poses"])
    out = []
    for tag, (steps, wid) in sequences(at.entry(cls)["poses"]).items():
        names = list(dict.fromkeys(n for n, _ in steps if (bridges or n in keys) and (n != "ready" or tag == "idle")))
        out.append((tag, names, wid))
    return out


def summary_crop(at: Atlas, cls: str, seqs) -> tuple[int, int, int, int]:
    """Repair E2 (HW2-19): one crop window (native px of frame()'s canvas) for every tile of the class's sheet. The
    fixed PAD / 2 crop (20 px of the 40 px margin) cut hammer heads that the runtime draws whole; the window is now
    the union of every tile's content box (body and weapon) plus CROP_MARGIN, never smaller than the body cell, with
    room above for the label bar where the canvas has it (the window is clamped at the canvas edge: content within
    LABEL_H / S rows of its top would sit under the bar). One size per sheet keeps the rows aligned (hero_hw_summary)."""
    full = CELL + 2 * PAD
    x0, y0, x1, y1 = PAD, PAD, PAD + CELL, PAD + CELL           # the body cell: the smallest window
    for _tag, names, wid in seqs:
        for n in names:
            b = at.content_box(cls, n, wid)
            if b:
                x0, y0, x1, y1 = min(x0, b[0]), min(y0, b[1]), max(x1, b[2]), max(y1, b[3])
    top = CROP_MARGIN + -(-LABEL_H // S)                        # ceil: the label bar sits on margin, not on content
    return max(0, x0 - CROP_MARGIN), max(0, y0 - top), min(full, x1 + CROP_MARGIN), min(full, y1 + CROP_MARGIN)


def summary(at: Atlas, cls: str, out: Path, flags: dict | None = None, bridges: bool = False) -> Path:
    """One row per sequence, its drawn keys only (with `bridges`, its bridges and drops too), each labelled (a frame
    the lint warned about gets its check names)."""
    from gen import hero_hw_summary as HS
    flags = flags or {}
    seqs = summary_names(at, cls, bridges)
    cx0, cy0, cx1, cy1 = summary_crop(at, cls, seqs)
    rows = []
    for tag, names, wid in seqs:
        tiles = []
        for group, im in HS.row_tiles(at, cls, names, wid):
            im = im.crop((cx0 * S, cy0 * S, cx1 * S, cy1 * S))
            fl = sorted({f["check"] for n in group for f in flags.get(n, [])})
            tiles.append(label(im, " = ".join(group) + (" !" + ",".join(fl) if any(n in flags for n in group) else "")))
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
        from gen import hero_hw_moves as M, hero_hw_moves_draw as MD
        row = M.class_moves(M.motion(), cls) or {"moves": {}}
        for tag, (steps, wid) in sequences(at.entry(cls)["poses"]).items():
            if tag[len("attack_mv_"):] in row["moves"] and tag.startswith("attack_mv_"):
                MD.write(at, cls, tag[len("attack_mv_"):], wid, out)   # RA-I-118: the move's own steps, times, states
            else:
                write(at, cls, tag, steps, wid, out)
    if picks:
        print(pick(at, picks, out))
    if "--summary" in argv:
        from gen import hero_weapon_lint as WL
        for cls in classes:
            print(summary(at, cls, out, WL.lint_class(cls), bridges="--bridges" in argv))
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
