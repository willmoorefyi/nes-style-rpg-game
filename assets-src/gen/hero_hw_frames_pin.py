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
        "hw-weapons-v2-red_wizard": "af4252d9c747207de2ac31583028f657b85c5e753811f77af8d04ef2504dd58a",
        # hw-weapons-v3-warrior: the weapon hand rules' warrior grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-warrior": "ff74f8ca0cd0a24a33faa1436b8dd260553d9bc80804250341b4fb8eaf55aec1",
        # hw-weapons-v3-knight: the weapon hand rules' knight grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-knight": "823bd74c660a4e3ce0ecd559101475722634c401ffe4619b5e6bde81e5171c35",
        # hw-weapons-v3-thief: the weapon hand rules' thief grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-thief": "b94b866e6e50f42627e16ec6330e7e6cab401bde190bfe053aed55b225ab36dd",
        # hw-weapons-v3-ninja: the weapon hand rules' ninja grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-ninja": "fe0636a7adbdf051e0ef8e628eeefd48c40870fed52edc938d9c67de795ff24b",
        # hw-weapons-v3-monk: the weapon hand rules' monk grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-monk": "35e52607c7c4a87e398413d2de0c0be63a60ed08a5775a184865f803f56ea869",
        # hw-weapons-v3-master: the weapon hand rules' master grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-master": "3056919e5d2f9b339a68080de3860409bf147da99509656210fc061b60a0a43d",
        # hw-weapons-v3-white_mage: the weapon hand rules' white_mage grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-white_mage": "e26afa9ec3872d3eda55817222310060e3e68d30637e2cc9392eb2665639b547",
        # hw-weapons-v3-white_wizard: the weapon hand rules' white_wizard grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-white_wizard": "4a19983e642e5a946149b6242359a209423ce7be7c0df4af3d173f4305b7e818",
        # hw-weapons-v3-black_mage: the weapon hand rules' black_mage grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-black_mage": "4bbaea636469d346f55bca341af144666c32222f018d493865ba3bd90a5db1f1",
        # hw-weapons-v3-black_wizard: the weapon hand rules' black_wizard grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-black_wizard": "3b0e1b9f920af710d5fdbf4e05a621e1a4916e1dc74db3e765adb3236025817e",
        # hw-weapons-v3-red_mage: the weapon hand rules' red_mage grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-red_mage": "8f39af5d0b29944070e27d182e21f413cb93b430f6d68299cd0b1871b94d58f6",
        # hw-weapons-v3-red_wizard: the weapon hand rules' red_wizard grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-red_wizard": "f956d18027115913836f4ce80ec258febfece4d3f6813c8b979f4ad5c51eb399"}


def digest(man: dict, bid: str) -> str | None:
    """The canonical sha256 of the baseline plus the batches up to and including bid; None if bid is absent."""
    ids = [b.get("id") for b in man.get("batches", [])]
    if bid not in ids:
        return None
    block = {"baseline": man.get("baseline"), "batches": man["batches"][:ids.index(bid) + 1]}
    return hashlib.sha256(json.dumps(block, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# D-HW42: a class imported anew from rod copies; its `reimport` entry of the manifest (id, doc, entry, frames)
REIMPORT: dict[str, str] = {"knight": "1018666b52c33830b99068f15ec6fb94232968bc2334979a30ea9f550bd92233", "monk": "18798e12ea9c7156b4216bf4bc6e44e9e0d4f8ae84da0bf4daa54df0ab005b0b", "master": "5188b5f4082811aeb8c94c47911dd204b1ebe1a4d6de2e9f3602b547c1e9d165", "white_mage": "58842b6f3fb714d29bcf1f7977ab46f92efeaeb92184489371c2ba95471e44c7", "white_wizard": "0c4c923890f9167011e1fcca5efe4230914d5786ec3a87b77dab1470e93620ac", "red_mage": "4ee50a385891cc14af04c1a3ba48eea7538a23b4547dd78f08e397b3bb621f08", "red_wizard": "7c0c754358e0a65d73b55bb474d1675f3dd0e662fe48ab5d34f05cc03ba9822b", "ninja": "a0b39bb29030e23793c6a815095b1cd58e5424fcacb1304177e0d465b60c0b9b", "thief": "fb2ae7f7b01514851c898a0c03f643137b8b72bf61191085c304edb536f688c1", "black_wizard": "5f0dcdf2369ccf524fa8e2c4ad29ce43500d47765abdc5634524f53d68be274c", "warrior": "cd47aabedacdb3b8541ec09b8e88da9b97af4278cb80ccc6185de37a2273f7aa", "black_mage": "3604d1f9d9009ed228fc1f253980aec603697eb4b127e4f382355926ec76d728"}


def reimport_digest(man: dict, cls: str) -> str | None:
    e = man.get("reimport", {}).get(cls)
    return None if e is None else hashlib.sha256(json.dumps(e, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check(man: dict, pins: dict | None = None) -> list[str]:
    fails = []
    if pins is None:
        for cls in sorted(set(REIMPORT) | set(man.get("reimport", {}))):
            if reimport_digest(man, cls) != REIMPORT.get(cls):
                fails.append(f"pin reimport {cls}: the manifest's entry is {str(reimport_digest(man, cls))[:12]}, "
                             f"pinned {str(REIMPORT.get(cls))[:12]}; a reimport is re-pinned only on review")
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
