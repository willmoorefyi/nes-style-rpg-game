"""Pass HW: flat review sheets in the user's review format (AGENTS.md "Sprite review files", 2026-12-12).

  python3 -I assets-src/gen/hero_hw_poses.py <class> [<class> ...] --out DIR [--weapon ID] [--before-after]
                                             [--name SUFFIX] [--moves] [--offhand ID]

Writes DIR/<class>.png: every drawn key of the class's `<class>@hw` sheet (approved/<cls>/hw/battle.json `poses`) at
once, each tile labelled with its key name, 4x nearest-neighbour on magenta, composed the runtime way
(hero_hw_review.Atlas) with weapon ID held (default: each key's sequence weapon) and the idle hold applied
(hero_hw_hold, D-HW34). `--before-after` writes DIR/idle_before_after.png instead: each class's `ready` with the
weapon, the old hold over the idle hold, and the ground line (the soles' bottom edge) in cyan.
`--name SUFFIX` writes DIR/<class>_<SUFFIX>.png (one page a weapon). `--moves` (pass RA, docs/REMIX_ATTACK_PLAN.md 6)
also writes each attack move of the sheet as the game plays it with the weapon: DIR/<class>_attack_mv_<id>[_SUFFIX].gif,
_slow.gif and _frames.png. `--offhand ID` (pass RA3, a dual class): weapon ID is drawn in the off hand too, at each
frame's `off` grip (hero atlas, written by gen/hero_hw_dual.py), on that grip's layer, under its fist patch (the
off-over band, hero_hw_review.Atlas._off_over) on a `front` grip.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "assets-src") not in sys.path:
    sys.path.insert(0, str(ROOT / "assets-src"))
from gen import hero_hw_blade as HB                                  # noqa: E402
from gen import hero_hw_blade_place as HBP                           # noqa: E402
from gen import hero_hw_ground as HG                                 # noqa: E402
from gen import hero_hw_hands as HN                                  # noqa: E402
from gen import hero_hw_hold as HD                                   # noqa: E402
from gen import hero_hw_mid as HM                                    # noqa: E402
from gen.hero_hw_review import BG, CELL, PAD, S, Atlas, label, weapon_for   # noqa: E402

COLS = 8
GROUND = (0, 255, 255, 255)


class HoldAtlas(Atlas):
    """The review Atlas with the idle hold: a held weapon on an idle frame is placed as the game places it.
    D-HW36: then the ground rule (hero_hw_ground), as HeroWeaponView.placeAngled: every angled weapon but a planted
    hold is rested on the ground. `exempt` is set by a caller that composes a `drop` grip as drawn (the runtime draws
    it with no ground rule; the base Atlas skips drop grips, so it never meets one itself).
    D-HW37: a staff with no hold on the frame (and not `exempt`) is held at its midpoint (hero_hw_mid), as
    HeroWeaponView.placeAngled; the ground rule reads the moved frames.
    D-HW38: the weapon hand rules (hero_hw_hands): a frame's grip inside animation `anim` (frame(..., anim=)), the
    hold and the staff angle of that animation, and no fist patch where an override moved the point or hid the hand.
    HW-S (the sword hold, hero_hw_blade): a weapon of a family the sheet's `bladeHold` opts in (sword, katana) takes
    the hold row of the frame first, as HeroWeaponView.gripAt: its point, angle and layer replace the recorded grip
    and the weapon hand override, and on a `front` hold the over band's fist mask is drawn over the weapon instead of
    the fist band's patch. Every other family, and a frame without a row, is placed as before.
    HW-F (the weapon families): the sheet may hold one table a hold group; a frame with a row is placed by the row
    alone (hero_hw_blade_place.place_hold = placeHold): no idle hold, midpoint grip or carry grip."""

    def __init__(self, hold: bool = True, ground: bool = True) -> None:
        super().__init__()
        self.hold, self.families = HD.load()
        self.rule = HD.load_rule() if ground else None
        self.mid = HM.load()
        self.carry = HM.load_carry()          # D-HW39: the hammer carry (near the head on the idle and walk frames)
        self.on = hold
        self.exempt = False
        self.hands = HN.load()
        self.anim: str | None = None          # the animation frame() composes in (None: unknown, the recorded grip)
        import yaml
        from gen import hero_grip_float as GF     # pass RA3: a `place: float` class's weapon sits at its grip alone
        self.floats = GF.float_classes(yaml.safe_load((HD.DATA / "weapon-motion.yaml").read_text()) or {})

    def blade(self, cls: str, name: str, weapon: str | None, anim: str | None = None) -> dict | None:
        """HW-S: the blade hold row of frame `name` for `weapon` (its family opted in by the sheet), or None.
        HW-F: inside animation `anim` (else self.anim), resolved as `grip` resolves it: a `<frame>@<animation>` row."""
        a = HN.hand_anim_of(self.hands, name, anim if anim is not None else self.anim)
        if cls in self.floats:
            return None
        return HB.hold_for(self.entry(cls).get("bladeHold"), self.families.get(weapon) if weapon else None, name, a)

    def grip(self, cls: str, name: str, anim: str | None = None,
             weapon: str | None = None) -> tuple[dict | None, bool, str | None]:
        """(grip, patch, animation) of frame `name` inside `anim` (else self.anim): HeroWeaponView.gripAt.
        HW-S: with `weapon`, its blade hold row first (keyed by frame, so the animation only names itself); the fist
        band's patch never belongs to a hold (`patch` False: `_layers` draws the over band's mask instead)."""
        anim = anim if anim is not None else self.anim
        if cls in self.floats:       # heldPlacement.ts placedGrip: the recorded grip, in front, no fist patch
            rec = self.entry(cls)["grips"].get(name)
            return ({**rec, "z": "front"} if rec else None), False, HN.hand_anim_of(self.hands, name, anim)
        row = self.blade(cls, name, weapon, anim)
        if row:
            return HB.hold_grip(row), False, HN.hand_anim_of(self.hands, name, anim)
        return HN.hand_grip(self.hands, cls, name, anim, self.entry(cls)["grips"].get(name))

    def off_z(self, cls: str, name: str, g: dict) -> str:
        """Pass RA3 (heldPlacement.ts): the animation's `offHand` layer when the class's row names one, else the
        `off` grip's recorded `z`."""
        a = HN.hand_anim_of(self.hands, name, self.anim)
        hand = (((self.hands or {}).get("classes") or {}).get(cls, {}).get(a) or {}).get("offHand") if a else None
        return HN.layer_of_hand(hand) if hand else g["z"]

    def frame(self, cls: str, name: str, weapon: str | None, anim: str | None = None):
        """Atlas.frame inside animation `anim` (D-HW38)."""
        was, self.anim = self.anim, anim
        try:
            return super().frame(cls, name, weapon)
        finally:
            self.anim = was

    def placement(self, cls: str, name: str, weapon: str | None, anim: str | None = None):
        """(frame index, top-left in cell native px, z, own fist, moved) as the game places weapon on frame `name`,
        or None (no grip, no weapon, a drop grip, a named-frame weapon). `moved`: the hold or the ground rule placed
        it, not the recorded grip. D-HW38: inside animation `anim` (else self.anim), its grip override applied."""
        g, _patch, a = self.grip(cls, name, anim, weapon)
        if not g or not weapon or g.get("drop") or "named" in self.w["weapons"][weapon]:
            return None
        frames = self.w["weapons"][weapon]["frames"]
        if cls in self.floats:       # placeApart: the weapon's own anchor on the point; no hold, no ground rule
            return g["a"], (g["x"] - frames[g["a"]][4], g["y"] - frames[g["a"]][5]), "front", False, False
        foot = HD.foot_row(self.a, self.entry(cls))
        held = HB.hold_place(self.entry(cls).get("bladeHold"), self.families.get(weapon), name, a)
        if held is not None:                           # HW-F: a hold row is placed by the row alone (placeHold)
            i, pos, moved = HBP.place_hold(g, held, frames, foot, None if self.exempt else self.rule)
            return i, pos, g["z"], False, moved
        h = HD.hold_for(self.hold, self.families, cls, name, weapon, a) if self.on else None
        r = HD.place(h, (g["x"], g["y"]), frames, foot) if h else None
        z = h["z"] if h and h.get("z") else g["z"]
        own = bool(h and h.get("fist") is not None)
        if r and r[2]:
            return r[0], r[1], z, own, True             # planted: the ground rule leaves it
        m = HM.mid_for(self.mid, cls, name, self.families.get(weapon), a) if not h and not self.exempt else None
        if m is None and not h and not self.exempt:      # D-HW39: the carry grip slides the weapon the same way
            m = HM.carry_for(self.carry, cls, name, self.families.get(weapon), a)
        if m:                                          # D-HW37: the midpoint grip (the moved frames, the flipped grip)
            frames = HM.mid_frames(frames, m["fraction"])
            g = HM.mid_grip(g, m)
        i, pos = (r[0], r[1]) if r else (g["a"], (g["x"] - frames[g["a"]][4], g["y"] - frames[g["a"]][5]))
        if m and not r:
            rr = HG.rest(i, pos, frames, foot, self.rule)
            return (rr[0], rr[1], z, own, True) if rr else (i, pos, z, own, True)
        rr = None if self.exempt else HG.rest(i, pos, frames, foot, self.rule)
        if rr:
            return rr[0], rr[1], z, own, True
        return i, pos, z, own, bool(r)

    def _layers(self, cls: str, name: str, weapon: str | None):
        e = self.entry(cls)
        rec = e["grips"].get(name)
        row = self.blade(cls, name, weapon)            # HW-S: the blade hold of this frame, if the weapon takes one
        g0, patch, _a = self.grip(cls, name, weapon=weapon)
        if g0 is not rec:                              # D-HW38: the animation's override is the grip the Atlas places
            e["grips"][name] = g0
        try:
            body, fist, g, w = super()._layers(cls, name, weapon)
        finally:
            if rec is None:
                e["grips"].pop(name, None)
            else:
                e["grips"][name] = rec
        # the runtime's fist patch exists for a recorded front grip only (heroSheet.sliceHeroSheet) and is drawn for
        # the grip it was cut round only (HeroWeaponView.show: no patch at a moved point or a hidden hand)
        if row:
            # HW-S: a hold draws the over band's fist mask (the hand's own px, whatever the grip point and angle),
            # and only on a `front` hold: on `back` the whole body is already over the weapon, so nothing is drawn
            on = row.get("over") and row["z"] == "front"
            fist = self._over(cls, name) if on else Image.new("RGBA", fist.size, (0, 0, 0, 0))
        elif not patch or not rec or rec.get("drop") or rec.get("z") != "front":
            fist = Image.new("RGBA", fist.size, (0, 0, 0, 0))
        p = self.placement(cls, name, weapon) if w and g else None
        if p and p[4]:
            i, (x, y), z, own, _moved = p
            fx, fy, ww, hh = self.w["weapons"][weapon]["frames"][i][:4]
            w = (self.wpage.crop((fx, fy, fx + ww, fy + hh)), (round(PAD + x), round(PAD + y)))
            if z != g["z"]:                            # D-HW35: an override's z-order (frame() reads the grip's)
                g = {**g, "z": z}
            if own:                                    # D-HW36: the patch is the recorded hand's; the hold's is another
                fist = Image.new("RGBA", fist.size, (0, 0, 0, 0))
        return body, fist, g, w

    def _over(self, cls: str, name: str) -> Image.Image:
        """HW-S: frame `name`'s cell of the over band (`bladeHold.overRow`), the same column as its body cell."""
        e = self.entry(cls)
        i = e["poses"].index(name)
        c, r = i % e["cols"], e["bladeHold"]["overRow"] + i // e["cols"]
        return self._page(e["page"]).crop((c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL))


def weapon_of(name: str, forced: str | None) -> str | None:
    return forced or weapon_for(name)


def crop_box(at: Atlas, cls: str, names: list[str], forced: str | None) -> tuple[int, int, int, int]:
    """One window (native px of the frame canvas) round every tile's body and weapon, 4 px margin, label room on top."""
    x0, y0, x1, y1 = PAD, PAD, PAD + CELL, PAD + CELL
    for n in names:
        b = at.content_box(cls, n, weapon_of(n, forced))
        if b:
            x0, y0, x1, y1 = min(x0, b[0]), min(y0, b[1]), max(x1, b[2]), max(y1, b[3])
    full = CELL + 2 * PAD
    return max(0, x0 - 4), max(0, y0 - 9), min(full, x1 + 4), min(full, y1 + 4)


def poses_sheet(at: Atlas, cls: str, out: Path, forced: str | None, suffix: str = "") -> Path:
    names = json.loads((ROOT / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["poses"]
    cx0, cy0, cx1, cy1 = crop_box(at, cls, names, forced)
    tiles = [label(at.frame(cls, n, weapon_of(n, forced))[0].crop((cx0 * S, cy0 * S, cx1 * S, cy1 * S)), n)
             for n in names]
    tw, th = tiles[0].size
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (min(COLS, len(tiles)) * (tw + 4), rows * (th + 4)), BG)
    for k, t in enumerate(tiles):
        sheet.paste(t, (k % COLS * (tw + 4), k // COLS * (th + 4)))
    p = out / f"{cls}{suffix}.png"
    sheet.save(p)
    return p


def moves(at: Atlas, cls: str, out: Path, forced: str | None, suffix: str = "") -> list[Path]:
    """Pass RA: every attack move of the sheet, composed with the hold groups (the weapon's own group's grips)."""
    from gen import hero_hw_review as R
    done = []
    for tag, (steps, wid) in R.sequences(at.entry(cls)["poses"]).items():
        if tag.startswith("attack_mv_"):
            R.write(at, cls, f"{tag}{suffix}", steps, forced or wid, out)
            done.append(out / f"{cls}_{tag}{suffix}.gif")
    return done


def before_after(classes: list[str], out: Path, forced: str | None) -> Path:
    old, new = HoldAtlas(hold=False), HoldAtlas()
    tiles = []
    for at in (old, new):
        row = []
        for cls in classes:
            im = at.frame(cls, "ready", weapon_of("ready", forced))[0]
            d = ImageDraw.Draw(im)
            gy = (PAD + HD.foot_row(at.a, at.entry(cls)) + 1) * S   # the soles' bottom edge (footRowOf's page rule)
            d.line([(0, gy), (im.width, gy)], fill=GROUND, width=2)
            row.append(label(im.crop((PAD // 2 * S, PAD // 4 * S, (CELL + PAD * 3 // 2) * S, (CELL + PAD * 3 // 2) * S)),
                             f"{cls} {'after' if at is new else 'before'}"))
        tiles.append(row)
    tw, th = tiles[0][0].size
    sheet = Image.new("RGBA", (len(classes) * (tw + 4), 2 * (th + 4)), BG)
    for r, row in enumerate(tiles):
        for k, t in enumerate(row):
            sheet.paste(t, (k * (tw + 4), r * (th + 4)))
    p = out / "idle_before_after.png"
    sheet.save(p)
    return p


def main(argv: list[str]) -> int:
    if "--out" not in argv:
        print(__doc__)
        return 2
    out = Path(argv[argv.index("--out") + 1])
    out.mkdir(parents=True, exist_ok=True)
    forced = argv[argv.index("--weapon") + 1] if "--weapon" in argv else None
    suffix = "_" + argv[argv.index("--name") + 1] if "--name" in argv else ""
    classes = [a for i, a in enumerate(argv)
               if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--out", "--weapon", "--name", "--offhand"))]
    if "--before-after" in argv:
        print(before_after(classes, out, forced))
        return 0
    at = HoldAtlas()
    if "--offhand" in argv:      # pass RA3: a dual class's second weapon, at each frame's `off` grip
        at.offhand = argv[argv.index("--offhand") + 1]
    for cls in classes:
        print(poses_sheet(at, cls, out, forced, suffix))
        if "--moves" in argv:
            for p in moves(at, cls, out, forced, suffix):
                print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
