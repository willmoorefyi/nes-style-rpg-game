"""Pass HW-S (sword hold, WP1): one repo tree's inputs to the grip record's proposal, and the design's seeds of a
frame. A library of hero_hw_grip_propose.py (moved out of it in pass HW-F, F1, when the other attack profiles' seeds
were added; the seeds are listed in that file's docstring).

HW-F F1: a frame of another attack profile (hero_hw_grip_scope.SEEDS) is seeded by that profile's weapon: `weapon`
takes the profile, `seeds` places the weapon it is given. A named-frame weapon (the nunchaku) is never rotated, so
the placement twin gives it no placement: its seed is the frame's grip as the animation gives it, which is where the
game puts the held handle (HeroWeaponView.placeAt). A two-hand key's recorded `second` fist is a seed of its own.
"""
from __future__ import annotations

import json
from pathlib import Path

from gen import hero_hw_frames as HF
from gen import hero_hw_grip_scope as GSC
from gen import hero_hw_poses as HP
from gen import hero_hw_review as HR
from gen import hero_weapon_visible as WV
from gen.wip import wip_dir

# The v3 hand sheets are scratch (the work folder, gen/wip.py), not tracked: only `propose` reads them, never a check.
LABELS = wip_dir("hw", "hw-weapons-v3", "hands")


class Env:
    """One repo tree's inputs: the atlas cells, the placement twin, weaponHands and the v3 label coordinates."""

    def __init__(self, root: Path, labels: Path | None = None, manual: dict | None = None) -> None:
        if HR.ROOT.resolve() != root.resolve():     # the twin reads its own tree: both must be the one asked for
            raise SystemExit(f"hero_hw_grip: gen is loaded from {HR.ROOT}, not from --root {root}")
        self.root = root
        self.at = HP.HoldAtlas()
        # WP5b: "the grip as the game places it today" is the placement BEFORE any blade hold (the recorded grip, the
        # weaponHands override, the ground rule), as the hold solver reads it (hero_hw_solve_inputs.Inputs): ruling
        # R9 names the weapon fist by it. A sheet built with `bladeHold` would give the solver's own output back,
        # so the hold is taken off this in-memory copy of the atlas (no file is touched).
        for entry in self.at.a["sheets"].values():
            entry.pop("bladeHold", None)
        self.cells, self.atlas = HF.cells(root)
        self.hands = self.at.hands
        self.labels = labels or LABELS
        self.manual = manual or {}

    def meta(self, cls: str) -> dict:
        return json.loads((self.root / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())

    def record(self, cls: str) -> dict | None:
        """The class's committed grip record (HW-F F1: a profile set carries <p>_b1 from its `ready`), or None."""
        p = self.root / "assets-src" / "gen" / "hero_hw_grip" / f"{cls}.json"
        return json.loads(p.read_text()) if p.is_file() else None

    def weapon(self, cls: str, profile: str | None = None) -> str | None:
        """The class's first sword, else its first katana (hero_weapon_visible.kit: one weapon an art shape).
        HW-F F1: with a `profile`, that profile's seed weapon (the first of hero_hw_grip_scope.SEEDS' families the
        class holds), or None when the class plays the profile with no weapon."""
        kit = WV.kit(cls, self.at.w["weapons"])
        found = [w for fam in (GSC.SEEDS[profile] if profile else GSC.FAMILIES) for w, f in kit if f == fam]
        if not found and not profile:
            raise SystemExit(f"hero_hw_grip: {cls} holds no {' or '.join(GSC.FAMILIES)}")
        return found[0] if found else None

    def anims(self, frame: str) -> list[str]:
        return [a for a, fr in self.hands["animations"].items() if frame in fr]

    def weapon_hands(self, cls: str, frame: str) -> list[str]:
        """The weaponHands hand of every animation showing the frame (one value unless the data is broken)."""
        spec = self.hands["classes"].get(cls) or {}
        return sorted({spec[a]["weaponHand"] for a in self.anims(frame) if a in spec})

    def seeds(self, cls: str, frame: str, wid: str) -> list[tuple[str, tuple[float, float]]]:
        out = []
        weapon = self.at.w["weapons"][wid]
        frames = weapon["frames"]
        for a in self.anims(frame):
            p = self.at.placement(cls, frame, wid, a)
            if p:                                   # (frame index, top-left): the weapon's grip point lands here
                out.append(("placement", (p[1][0] + frames[p[0]][4], p[1][1] + frames[p[0]][5])))
            elif "named" in weapon:                 # HW-F F1: a named frame's grip point goes on the frame's grip
                g = self.at.grip(cls, frame, a)[0]
                if g and not g.get("drop"):
                    out.append(("placement", (g["x"], g["y"])))
        f = self.labels / f"{cls}_labels.json"
        lab = json.loads(f.read_text()) if f.is_file() else {}
        for k, v in (lab.get("keys") or {}).items():
            if k.split("@")[0] == frame:
                out += [("labels", tuple(v[fld])) for fld in ("recorded_at", "proposed_at") if v.get(fld)]
        out += [("labels", tuple(h["free_fist_at"])) for h in lab.get("hidden_weapon") or []
                if h.get("key") == frame and h.get("free_fist_at")]
        g = self.atlas["sheets"][f"{cls}@hw"]["grips"].get(frame)
        if g and not g.get("drop"):
            out.append(("recorded", (g["x"], g["y"])))
            if g.get("second"):                     # HW-F F1: the other fist of a recorded two-hand grip
                out.append(("second", tuple(g["second"])))
        out += [("manual", tuple(pt)) for pt in (self.manual.get(cls) or {}).get(frame) or []]
        return out
