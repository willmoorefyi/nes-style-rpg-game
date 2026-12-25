"""Pass HW: the review Atlas that places a weapon as the game places it (HeroWeaponView, heldPlacement.ts): the idle
hold, the ground rule, the midpoint and carry grips, the weapon hand rules, the hold rows and the float classes.
Split out of hero_hw_poses.py (which re-exports HoldAtlas) for its line guideline; every review page and the parity
fixtures (hero_hw_ground.py --cases, hero_weapon_visible.py) compose through it.
"""
from __future__ import annotations

from PIL import Image

from gen import hero_hw_blade as HB
from gen import hero_hw_blade_place as HBP
from gen import hero_hw_ground as HG
from gen import hero_hw_hands as HN
from gen import hero_hw_hold as HD
from gen import hero_hw_mid as HM
from gen.hero_hw_review import CELL, PAD, Atlas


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
        # pass RA (bladeHold.ts `HoldVia`): {group, only?}, the fallback hold group the weapon is held by (a class with
        # attack moves; hero_weapon_moves_visible.via_of); None: the family's own table, as a class without moves
        self.via: dict | None = None
        import yaml
        from gen import hero_grip_float as GF     # pass RA3: a `place: float` class's weapon sits at its grip alone
        self.floats = GF.float_classes(yaml.safe_load((HD.DATA / "weapon-motion.yaml").read_text()) or {})

    def blade(self, cls: str, name: str, weapon: str | None, anim: str | None = None) -> dict | None:
        """HW-S: the blade hold row of frame `name` for `weapon` (its family opted in by the sheet), or None.
        HW-F: inside animation `anim` (else self.anim), resolved as `grip` resolves it: a `<frame>@<animation>` row."""
        a = HN.hand_anim_of(self.hands, name, anim if anim is not None else self.anim)
        if cls in self.floats:
            return None
        return HB.hold_for(self.entry(cls).get("bladeHold"), self.families.get(weapon) if weapon else None, name, a, self.via)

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
        held = HB.hold_place(self.entry(cls).get("bladeHold"), self.families.get(weapon), name, a, self.via)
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
