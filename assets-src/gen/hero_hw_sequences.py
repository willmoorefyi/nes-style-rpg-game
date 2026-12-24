"""Pass HW: the animations of a redrawn hero's sheet as the review pages play them: each sequence's frames, their
60 fps frame counts and the weapon it is reviewed with. Split out of hero_hw_review.py (which re-exports every name
here) for its line guideline. The twin of src/scenes/battle/weapon/heroCycles.ts (the walk and the run) and of the
profiles' rows; a move's own steps, states and times are hero_hw_moves.py's (weapon-motion.yaml `attackMoves`).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "assets-src") not in sys.path:
    sys.path.insert(0, str(ROOT / "assets-src"))
PROFILES = {"slash": (("wind", "strike", "follow"), (8, 6, 10), "long_sword"),
            "heavy": (("raise", "strike", "follow"), (12, 6, 12), "hammer"),
            "thrust": (("draw", "lunge", "recover"), (8, 6, 8), "rapier"),
            "flail": (("wind", "whirl", "snap"), (8, 12, 8), "iron_nunchaku"),
            "punch": (("chamber", "jab", "recover"), (6, 6, 8), None)}
HELD = "long_sword"


def cycles() -> dict:
    """weapon-motion.yaml `cycles`: the walk's and the run's frame time and `runFromWalk` (D-HW48)."""
    import yaml
    return yaml.safe_load((ROOT / "assets" / "data" / "weapon-motion.yaml").read_text())["cycles"]


def aliased_run_frames(cy: dict) -> int:
    """heroCycles.ts `aliasedRunFrames`: Math.round (half up), at least 1."""
    return max(1, int(cy["walk"] * cy["runFromWalk"] + 0.5))


MOVE_FRAMES = (8, 6, 8)   # a move's key times until the class's `attackMoves` row gives its own (pass RA)


def move_ids(poses: list[str]) -> list[str]:
    """Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): the attack moves a sheet carries (`mv_<id>_k1..k<n>`), in sheet order."""
    from gen import hero_hw_newmoves as NM
    return NM.move_ids(poses)


def weapon_for(name: str) -> str | None:
    """The weapon a frame is reviewed with: its profile's (the punch: none), else the held sword (a move's too)."""
    return next((w for p, (_, _, w) in PROFILES.items() if name.startswith(p + "_")), HELD)


def sequences(poses: list[str]) -> dict[str, tuple[list[tuple[str, int]], str | None]]:
    out: dict[str, tuple[list[tuple[str, int]], str | None]] = {}
    from gen import hero_hw_newmoves as NM
    for mv, n in NM.move_keys(poses).items():  # pass RA: a move plays ready, b1, k1, k2, b2, k3, b3 ... k<n>, b<n>
        t = dict(zip((f"mv_{mv}_k{j}" for j in range(1, n + 1)), NM.key_times(MOVE_FRAMES, n)))
        out[f"attack_mv_{mv}"] = ([("ready", 12)] + [(f, t.get(f, 4)) for f in NM.play(mv, n)], HELD)
    for p, ((k1, k2, k3), (f1, f2, f3), wid) in PROFILES.items():
        out[f"attack_{p}"] = ([("ready", 12), (f"{p}_b1", 4), (f"{p}_{k1}", f1), (f"{p}_{k2}", f2), (f"{p}_b2", 4),
                               (f"{p}_{k3}", f3), (f"{p}_b3", 4)], wid)
    out["idle"] = ([("ready", 30), ("idle_b", 30)], HELD)
    out["cast"] = ([("ready", 12), ("cast_gather", 6), ("cast", 18), ("cast_rise", 6), ("cast_release", 6)], HELD)
    out["kneel"] = ([("ready", 12), ("kneel_in1", 4), ("kneel_in2", 4), ("kneel", 48), ("kneel_b", 48),
                     ("kneel_in2", 3), ("kneel_in1", 3)], HELD)
    cy = cycles()               # D-HW48: the cycles' frame times are weapon-motion.yaml's
    out["walk"] = ([("walk_a", cy["walk"]), ("ready", cy["walk"]), ("walk_b", cy["walk"]), ("ready", cy["walk"])], HELD)
    out["run"] = ([("run_a", cy["run"]), ("run_b", cy["run"])], HELD)
    if "walk_c" in poses:       # D-HW42: the 4-key cycles of a rod-copy sheet
        out["walk"] = ([(f"walk_{c}", cy["walk"]) for c in "abcd"], HELD)
    if "run_c" in poses:
        out["run"] = ([(f"run_{c}", cy["run"]) for c in "abcd"], HELD)
    if not any(p.startswith("run_") for p in poses):
        # D-HW48 (decision N5): a sheet with no run key plays its walk keys for the run, at `runFromWalk` of the
        # walk's frame time (heroCycles.ts `heroCycle`)
        out["run"] = ([(n, aliased_run_frames(cy)) for n, _ in out["walk"][0]], HELD)
    out["poses"] = ([(n, 40) for n in ("ready_gauge", "defend", "offhand", "chant_b", "item", "evade", "hurt", "down",
                                       "victory", "victory_b")], HELD)
    return {k: v for k, v in out.items() if all(n in poses for n, _ in v[0])}
