"""Pass HW rule H9: the selftest of the visibility check (hero_weapon_visible.py --selftest), split out for the
module's line guideline. The real cases the check once missed, held to fail as they were, the hidden() rule, and a two-piece weapon
counted from its pieces (plainly drawn: passed; behind the body: failed)."""
from __future__ import annotations

from gen import hero_hw_moves as M
from gen import hero_hw_poses as HP
from gen import hero_weapon_moves_visible as MV
from gen.hero_weapon_visible import check_class, hidden, visible

# The two real cases the check missed before the hw-weapons-v4 fix round (pass 1, white_mage-1 and ninja-1), as their
# grips were then: (class, frame, weapon, animation, the override of that frame then, or None for none). Both showed a
# weapon that had all but vanished, yet counted 19 and 18 px (the rim and the hilt under the fist), over MIN_PX.
MISSED = (
    ("white_mage", "slash_wind", "masamune", "attack_slash", {"at": [27, 39]}),   # a 2-3 px hilt nub behind the hood
    ("ninja", "victory", "wooden_nunchaku", "victory", None),                      # a few grey px behind the raised fist
)


# The case of factory task tf-vcd9 (2026-12-24): the dragoon's fallback move is the plunge on the heavy group's rows.
# Key 1 has both fists over the head and the rod down across the helm; its heavy row is hand-set `front`
# (hero_hw.yaml `grips.mv_plunge_k1`). Read `back`, a knife is all but gone behind the helm, and the check, which
# then judged no move frame and placed a knife by the knife group, said nothing.
FALLBACK = ("dragoon", "mv_plunge_k1", "heavy", "small_knife")


def _fallback_case() -> list[str]:
    """V1 passes FALLBACK as committed and fails it with the fallback group's row behind the body (a fresh atlas)."""
    cls, frame, group, weapon = FALLBACK
    at = HP.HoldAtlas()
    hold = at.entry(cls).get("bladeHold") if f"{cls}@hw" in at.a["sheets"] else None
    row = next((g["frames"].get(frame) for g in (hold or {}).get("groups") or [] if g["name"] == group), None)
    if row is None:
        return [f"{cls} {frame}: no row in the {group} group (the case is gone: pick another)"]
    errs = []
    if any(weapon in f["msg"] for f in check_class(cls, at).get(frame, [])):
        errs.append(f"{cls} {frame} {weapon}: flagged as committed")
    was, row["z"] = row["z"], "back"
    try:
        if not any(weapon in f["msg"] and "fallback move" in f["msg"] for f in check_class(cls, at).get(frame, [])):
            errs.append(f"{cls} {frame} {weapon}: behind the body on the {group} group's row and not flagged")
    finally:
        row["z"] = was
    return errs


# The cases of factory task tf-48yd (2026-12-24): a two-piece weapon is counted from the pieces the game draws. Both
# are held at a raised fist behind the body, the far piece clear of it, and the whole-sprite count called them hidden:
# the ranger's nunchaku on its fallback move's key 1 (two sticks and a chain) and the clockmaker's flail on its own
# move's key 1 (a handle, links and a swung head). (class, frame, weapon)
TWO_PIECE = (("ranger", "mv_cut_k1", "wooden_nunchaku"), ("clockmaker", "mv_pendulum_k1", "threshing_flail"))
TORSO = {"x": 40.0, "y": 50.0, "a": 12}    # a grip at the middle of the body, the weapon up along the trunk


def _two_piece_cases() -> list[str]:
    """V1 passes TWO_PIECE as committed and fails each with its row moved behind the middle of the body."""
    errs = []
    at = HP.HoldAtlas()
    motion = M.motion()
    for cls, frame, weapon in TWO_PIECE:
        mrow = (motion.get("attackMoves") or {}).get(cls)
        if f"{cls}@hw" not in at.a["sheets"] or not mrow or "twoStick" not in at.w["weapons"].get(weapon, {}):
            errs.append(f"{cls} {frame} {weapon}: the case is gone: pick another")
            continue
        at.via = MV.via_of(mrow, at.families.get(weapon))
        try:
            row = at.blade(cls, frame, weapon)       # the row the game places it by (the table's own dict)
        finally:
            at.via = None
        if row is None:
            errs.append(f"{cls} {frame} {weapon}: no hold row (the case is gone: pick another)")
            continue
        if any(weapon in f["msg"] for f in check_class(cls, at).get(frame, [])):
            errs.append(f"{cls} {frame} {weapon}: plainly drawn and flagged")
        was = dict(row)
        row.update(TORSO, z="back")
        try:
            if not any(weapon in f["msg"] for f in check_class(cls, at).get(frame, [])):
                errs.append(f"{cls} {frame} {weapon}: behind the body and not flagged")
        finally:
            row.clear()
            row.update(was)
    return errs


def run() -> int:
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
    errs += [f"moves: {what}" for what in MV.selftest()] + _fallback_case() + _two_piece_cases()
    for e in errs:
        print("FAIL", e)
    print(f"hero_weapon_visible selftest: {len(MISSED)} missed cases, {len(errs)} failures")
    return 1 if errs else 0
