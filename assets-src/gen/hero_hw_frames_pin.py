"""Pass HW P2 repair: the frame-regression manifest's pins (gen/hero_hw_frames.py; batch F/L, the approved review
suggestion). A settled batch's figures are its whole entry, not its counts: `PINS` holds, per settled batch id, the
sha256 of the canonical JSON (sorted keys, no spaces) of the baseline and every batch up to and including it. An edit
anywhere in that block (a frame's digest, a row, a reason, a caveat, the baseline) fails `check` even when the counts
a test prints (600 / 109 / 491) still hold; only a reviewed re-pin changes it. Settling a new batch adds its pin.
"""
from __future__ import annotations

import hashlib
import json

PINS = {"D": "5830921c6b5074f6d4a3089b7da1e0d6227d28be84b9b1e16c8242551a73b858",
        "G1P": "726775b17fc8deceba00fece9a2a93a0e302c7cfefda805ce9d03bb5041cfa16",   # G1P: HW2-01, 04, 02 grip rows (docs/HERO_WEAPON_PLAN.md D-HW33)
        # hw-weapons-all: the pose review's five grip rows (docs/HERO_WEAPON_PLAN.md D-HW36)
        "hw-weapons-all": "8f343c18a5c30d9dac796ec3c6d28d5e09157b53a12a9baf32b113bf952fe9f3",
        # hw-weapons-v2-ninja: the fix round's ninja grip rows, R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-ninja": "8a3c2c2c4ff96d95efb8118275bcc7eb98c7f5591ec4b1a2107ae714b0f21356",
        # hw-weapons-v2-monk: the fix round's monk grip rows, R3 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-monk": "54fc8920d0fcdcaa4367e80ca865a7f17ffe9cff44dda8e8780da59e8b1c1c30",
        # hw-weapons-v2-master: the fix round's master grip rows, R3 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-master": "727719de193b7d66c92a960c3b422250ce4f5404d445b8069ee0ef837912b95c",
        # hw-weapons-v2-white_wizard: the fix round's white_wizard grip rows, R3 / R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-white_wizard": "2915685f182d4e3c3a71d66fe1d4745125ae36a04bd436aa605a036a22909ff3",
        # hw-weapons-v2-black_wizard: the fix round's black_wizard grip rows, R3 / R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-black_wizard": "f8d8719bd4ab4c2c1d648851bf5518f4c6ecafefda37313031e3640b8cec4f55",
        # hw-weapons-v2-red_wizard: the fix round's red_wizard grip rows, R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-red_wizard": "af4252d9c747207de2ac31583028f657b85c5e753811f77af8d04ef2504dd58a"}


def digest(man: dict, bid: str) -> str | None:
    """The canonical sha256 of the baseline plus the batches up to and including bid; None if bid is absent."""
    ids = [b.get("id") for b in man.get("batches", [])]
    if bid not in ids:
        return None
    block = {"baseline": man.get("baseline"), "batches": man["batches"][:ids.index(bid) + 1]}
    return hashlib.sha256(json.dumps(block, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check(man: dict, pins: dict | None = None) -> list[str]:
    fails = []
    for bid, want in sorted((PINS if pins is None else pins).items()):
        got = digest(man, bid)
        if got is None:
            fails.append(f"pin {bid}: batch {bid} is missing from the manifest")
        elif got != want:
            fails.append(f"pin {bid}: the baseline or a batch up to {bid} changed (canonical sha256 {got[:12]} !="
                         f" pinned {want[:12]}); a settled batch is never rewritten")
    return fails


def selftest() -> None:
    man = {"baseline": {"sheets": {"c": {"frames": {"a": "1.1.1"}}}},
           "batches": [{"id": "D", "changed": {"c": {"a": {"post": "2.1.1", "why": "redrawn"}}}}]}
    pins = {"D": digest(man, "D")}
    assert not check(man, pins)
    later = json.loads(json.dumps(man))
    later["batches"].append({"id": "FL", "changed": {"c": {"a": {"post": "3.1.1", "why": "regripped"}}}})
    assert not check(later, pins), "a later batch must not move an earlier pin"
    for mut in (lambda m: m["batches"][0]["changed"]["c"]["a"].update(post="9.9.9"),   # a digest, same counts
                lambda m: m["batches"][0]["changed"]["c"]["a"].update(why="derived"),  # a reason, same counts
                lambda m: m["baseline"]["sheets"]["c"]["frames"].update(a="0.0.0"),     # the baseline
                lambda m: m["batches"][0].update(doc="x"),                              # any field of the entry
                lambda m: m["batches"].pop(0)):                                         # the batch itself
        bad = json.loads(json.dumps(later))
        mut(bad)
        assert check(bad, pins), "a pinned block edit passed"
    print("hero_hw_frames_pin selftest: OK")
