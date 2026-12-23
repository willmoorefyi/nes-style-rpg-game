"""Pass HW, rule H9 (docs/HERO_WEAPON_PLAN.md D-HW38, user ruling 2026-12-13: "A weapon should never truly 'disappear' -
especially if both hands are visible"): the visibility check of hero_weapon_lint.py.

For every classic class, every weapon art shape it can hold (one weapon per shape, items.yaml order), every animation of
weapon-motion.yaml `weaponHands` it plays (an attack only when that weapon family plays it, heroProfiles.resolveProfile)
and every frame of it, the weapon is placed by the review twins the sheets use (hero_hw_poses.HoldAtlas: the weapon
hands, the hold, the midpoint grip, the ground rule) and its px counted that are not covered by the body: a weapon drawn
in front is wholly visible; one drawn behind shows only outside the body's opaque px.
  V1 visible  error  a carried weapon shows less than MIN_SHARE of its px and fewer than MIN_PX px, or fewer than
                     MIN_PART of its px (it disappears behind the body: its hand or its layer is wrong)
A px counts as shown only where it reads as the weapon (hw-weapons-v4 fix round): not under the fist (within FIST_R of the
grip: the hand covers the hilt there) and, for a weapon behind the body, not on the 1-px ring round the body's
silhouette (there the weapon's dark outline merges into the body's own outline). Before, a katana showing a 2-3 px hilt
nub counted 19 px (the white mage's slash_wind) and a nunchaku showing a few grey px 18 (the ninja's victory), over
MIN_PX, so both passed; and a 12 px floor let a long weapon vanish but for 7 % of it (MIN_PART).
Exempt: a planted hold, a `drop` grip and a stowed frame (no grip). A staff on `defend` / `offhand` may be half hidden
(the user accepts it) but not fully: there the share is held to STAFF_GUARD_SHARE.
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml

from gen import hero_hw_hold as HD
from gen import hero_hw_poses as HP
from gen.hero_hw_rows import class_row, equip_class

DATA = Path(__file__).resolve().parent.parent.parent / "assets" / "data"
MIN_SHARE = 0.25          # of the weapon's px outside the body ...
MIN_PX = 12               # ... or this many px: either is enough to read it ...
MIN_PART = 0.10           # ... but never less than this share of the weapon (a long blade showing only its hilt)
DARK = 64                 # a weapon px darker than this (max channel) on the body's rim is read as the body's outline
FIST_R = 4.0              # native px round the grip the fist covers (hero_weapon_lint.blade_mask leaves the same out)
STAFF_GUARD_SHARE = 0.10  # a staff on defend / offhand: half hidden is accepted, fully hidden is not
STAFF_GUARD = ("defend", "offhand")
PROFILE_KEYS = {"slash": ("wind", "strike", "follow"), "heavy": ("raise", "strike", "follow"),
                "thrust": ("draw", "lunge", "recover"), "flail": ("wind", "whirl", "snap"),
                "punch": ("chamber", "jab", "recover")}
KEYS_FROM = {"bludgeon": "slash", "throw": "slash", "shoot": "thrust", "lash": "slash"}   # types/weapons.ts KEYS_FROM


def _profiles(poses: list[str]) -> set[str]:
    have = set(poses)
    return {p for p, ks in PROFILE_KEYS.items() if all(f"{p}_{k}" in have for k in ks)
            and all(f"{p}_b{i}" in have for i in (1, 2, 3))}


def attack_of(motion: dict, cls: str, family: str, poses: list[str]) -> str:
    """heroProfiles.resolveProfile: the attack animation the family plays (`attack_<profile>` or `attack_core`)."""
    have = _profiles(poses)
    want = ((motion["classes"].get(cls) or {}).get("override") or {}).get(family, motion["families"][family])
    own = want if isinstance(want, list) else [want]     # D-HW43: a profile or an ordered list, first match wins
    for step in [*own, *motion["fallback"]]:
        if step == "attack":
            return "attack_core"
        k = KEYS_FROM.get(step, step)
        if k in have:
            return f"attack_{k}"
    return "attack_core"


def kit(cls: str, atlas_weapons: dict) -> list[tuple[str, str]]:
    """[(weapon id, family)]: the first weapon of each art shape the class can hold (items.yaml order)."""
    items = yaml.safe_load((DATA / "items.yaml").read_text())
    seen, out = set(), []
    for it in items:
        if it.get("type") != "weapon" or not it.get("family") or equip_class(cls) not in (it.get("usableBy") or []):
            continue
        aw = atlas_weapons.get(it["id"])
        if not aw or aw["shape"] in seen:
            continue
        seen.add(aw["shape"])
        out.append((it["id"], it["family"]))
    return out


def visible(at: HP.HoldAtlas, cls: str, frame: str, weapon: str, anim: str) -> tuple[int, int] | None:
    """(visible px, weapon px) of `weapon` on `frame` inside `anim`, or None when exempt (no grip, drop, planted)."""
    g, _patch, a = at.grip(cls, frame, anim)
    if not g or g.get("drop"):
        return None
    if HD.hold_for(at.hold, at.families, cls, frame, weapon, a):
        return None                                       # a planted hold (idleHold): placed upright on purpose
    was, at.anim = at.anim, anim
    try:
        body, _fist, g2, w = at._layers(cls, frame, weapon)
    finally:
        at.anim = was
    if not w:
        return None
    wim, (wx, wy) = w
    wa = np.asarray(wim.getchannel("A")) > 0
    total = int(wa.sum())
    if not total:
        return None
    yy, xx = np.mgrid[:wa.shape[0], :wa.shape[1]]
    fist = (wx + xx + 0.5 - HP.PAD - g2["x"]) ** 2 + (wy + yy + 0.5 - HP.PAD - g2["y"]) ** 2 <= FIST_R ** 2
    if g2["z"] == "front":
        return int((wa & ~fist).sum()), total
    ba = np.zeros((HP.CELL + 2 * HP.PAD, HP.CELL + 2 * HP.PAD), dtype=bool)
    ba[HP.PAD:HP.PAD + HP.CELL, HP.PAD:HP.PAD + HP.CELL] = np.asarray(body.getchannel("A")) > 0
    ring = ba.copy()                                      # the body and the 1-px ring round its silhouette (8-way)
    ring[1:] |= ba[:-1]
    ring[:-1] |= ba[1:]
    ring[:, 1:] |= ring[:, :-1].copy()
    ring[:, :-1] |= ring[:, 1:].copy()
    h, ww = wa.shape
    x0, y0 = max(0, wx), max(0, wy)
    x1, y1 = min(ba.shape[1], wx + ww), min(ba.shape[0], wy + h)
    cover = np.zeros_like(wa)
    if x1 > x0 and y1 > y0:
        cover[y0 - wy:y1 - wy, x0 - wx:x1 - wx] = ring[y0:y1, x0:x1]
    dark = np.asarray(wim.convert("RGB")).max(axis=2) < DARK      # the weapon's own outline px
    inside = np.zeros_like(wa)
    if x1 > x0 and y1 > y0:
        inside[y0 - wy:y1 - wy, x0 - wx:x1 - wx] = ba[y0:y1, x0:x1]
    return int((wa & ~inside & ~(cover & dark) & ~fist).sum()), total


def hidden(vis: int, tot: int, guard: bool = False) -> bool:
    """V1: does a weapon showing `vis` of its `tot` px disappear? (`guard`: a staff on defend / offhand.)"""
    share = vis / tot
    if guard:
        return share < STAFF_GUARD_SHARE
    return (share < MIN_SHARE and vis < MIN_PX) or share < MIN_PART


def check_class(cls: str, at: HP.HoldAtlas | None = None) -> dict[str, list[dict]]:
    """{frame: [flag]}: V1 errors of class `cls` (every weapon shape, every animation it plays, every frame)."""
    at = at or HP.HoldAtlas()
    motion = yaml.safe_load((DATA / "weapon-motion.yaml").read_text())
    hands = motion["weaponHands"]
    if ((motion.get("attackMoves") or {}).get(cls) or {}).get("rest") == "hidden":
        return {}       # pass RA4 (the ronin line): the weapon is sheathed, not drawn, on every frame outside a move
    e = at.entry(cls)
    poses = e["poses"]
    res: dict[str, list[dict]] = {}
    for weapon, fam in kit(cls, at.w["weapons"]):
        attack = attack_of(motion, cls, fam, poses)
        for anim, frames in hands["animations"].items():
            if anim not in (class_row(hands["classes"], cls) or {}):     # D-HW48: own row, else copyOf's
                continue
            if anim.startswith("attack_") and anim != attack:
                continue                                   # another family's attack: never shown with this weapon
            for f in frames:
                v = visible(at, cls, f, weapon, anim)
                if v is None:
                    continue
                vis, tot = v
                share = vis / tot
                guard = fam == "staff" and f in STAFF_GUARD
                if hidden(vis, tot, guard):
                    res.setdefault(f, []).append({"check": "visible", "sev": "error", "msg":
                        f"{weapon} in {anim}: {vis} of {tot} px ({share:.0%}) show outside the body (H9: a carried "
                        f"weapon never disappears; its hand or its layer is wrong)"})
    return res


# The two real cases the check missed before the hw-weapons-v4 fix round (pass 1, white_mage-1 and ninja-1), as their
# grips were then: (class, frame, weapon, animation, the override of that frame then, or None for none). Both showed a
# weapon that had all but vanished, yet counted 19 and 18 px (the rim and the hilt under the fist), over MIN_PX.
MISSED = (
    ("white_mage", "slash_wind", "masamune", "attack_slash", {"at": [27, 39]}),   # a 2-3 px hilt nub behind the hood
    ("ninja", "victory", "wooden_nunchaku", "victory", None),                      # a few grey px behind the raised fist
)


def selftest() -> int:
    """V1 fails the MISSED cases as they were, and the hidden() rule itself: 0 when it holds, else 1."""
    errs = []
    at = HP.HoldAtlas()
    # HW-S WP5: the missed cases are placements of the weapon hand rules as they were in pass 1. A sheet's blade hold
    # (the atlas entry's `bladeHold`) now places a sword or katana whatever weaponHands says, so the old override
    # could not be rebuilt through it: the hold is taken off this in-memory copy of the atlas (no file is touched)
    # D-HW42b: a class since imported anew from rod copies (its sheet's holds are its drawn rods': no sword table) has
    # other art than in pass 1; its case is history
    rod = {k[:-3] for k, e in at.a["sheets"].items() if k.endswith("@hw") and (e.get("bladeHold") or {}).get("families") == []}
    for entry in at.a["sheets"].values():
        entry.pop("bladeHold", None)
    for cls, frame, weapon, anim, then in MISSED:
        if cls in rod:
            continue
        spec = at.hands["classes"][cls][anim]
        frames = spec.setdefault("frames", {})
        now = frames.get(frame)
        if then is None:
            frames.pop(frame, None)
        else:
            frames[frame] = then
        try:
            v = visible(at, cls, frame, weapon, anim)
        finally:
            if now is None:
                frames.pop(frame, None)
            else:
                frames[frame] = now
        if v is None or not hidden(*v):
            errs.append(f"{cls} {frame} {weapon}: as in pass 1 it shows {v} px and is not flagged")
    for vis, tot, guard, want in ((5, 183, False, True), (18, 183, False, True), (12, 65, False, False),
                                  (20, 183, False, False), (11, 65, False, True), (30, 351, False, True),
                                  (20, 186, True, False), (18, 186, True, True)):
        if hidden(vis, tot, guard) != want:
            errs.append(f"hidden({vis}, {tot}, {guard}) is {not want}")
    for e in errs:
        print("FAIL", e)
    print(f"hero_weapon_visible selftest: {len(MISSED)} missed cases, {len(errs)} failures")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else 2)
