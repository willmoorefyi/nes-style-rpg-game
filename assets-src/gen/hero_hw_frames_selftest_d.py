"""Pass HW P2 repair: the batch-D selftest of gen/hero_hw_frames.py (moved out of gen/hero_hw_frames_write.py, which
had no room left under 250 lines, when the annotations were made fail-closed): check / validate / caveats on a
synthetic one-batch manifest; the good state passes, every drift fails by name. Every case starts from a fresh
`_d_man()` / `_d_state()`. Run first by `python3 -I assets-src/gen/hero_hw_frames.py`.
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from gen import hero_hw_frames as F
from gen.hero_hw_frames_selftest import A, B, C, _has


def _d_man() -> dict:
    snap0 = {"atlas_top": "t", "nonhw_entries": "e", "nonhw_pages": {"p1.png": "1"}, "weapons": {"w.png": "w"},
             "sheets": {"monk": {"entry": "E", "frames": {"ready": A, "slash_strike": A, "slash_b2": A}},
                        "knight": {"entry": "K", "frames": {"ready": A}}}}
    return {"baseline": snap0, "batches": [{"id": "D", "recipe": "hero_hw_redraw.yaml", "changed": {"monk": {
        "slash_strike": {"post": B, "why": "redrawn"},
        "slash_b2": {"post": C, "why": "derived", "kind": "bridge", "from": ["slash_strike", "slash_follow"]}}},
        "rejected_leads": {"RL-99": {"frames": ["monk/slash_strike"]}},
        "caveats": [{"id": "cv", "same": ["monk/ready", "knight/ready"], "route": "r"}]}]}


def _d_state(**chg) -> dict:
    s = _d_man()["baseline"]
    s["sheets"]["monk"]["frames"].update(slash_strike=B, slash_b2=C)
    for k, v in chg.items():
        cls, n = k.split("__")
        s["sheets"][cls]["frames"][n] = v
    return s


def _d_val(m: dict, red: dict) -> list[str]:
    tbl = {"slash_b2": ("bridge", "slash_strike", "slash_follow"), "attack": ("alias", "slash_strike")}
    return F.validate(m, lambda cls: ["ready"], lambda k: tbl, lambda bt: (red, []))


def batch_d_selftest() -> None:
    """check / validate / caveats on a synthetic batch-D manifest: the good state passes, every drift fails by name."""
    from gen.hero_hw_frames_write import _pure_shift, _shift
    assert F.check(_d_man(), _d_state()) == [], F.check(_d_man(), _d_state())
    for name, s, want in (
            ("untouched frame changed", _d_state(knight__ready=B), "knight/ready: changed outside every batch's allow list (body, fist, grip)"),
            ("allowed frame reverted", _d_state(monk__slash_strike=A), "monk/slash_strike: reverted to the pre-batch-D state"),
            ("allowed frame differs", _d_state(monk__slash_b2=B), "monk/slash_b2: differs from batch D's approved frame (body, grip)"),
            ("caveat broken", _d_state(monk__ready=C), "caveat cv: monk/ready and knight/ready are no longer the same frame")):
        _has(F.check(_d_man(), s), want, name)
    for sect, mut in (("entry", lambda s: s["sheets"]["monk"].update(entry="X")),
                      ("page", lambda s: s["nonhw_pages"].update({"p1.png": "2"})),
                      ("weapons", lambda s: s["weapons"].update({"w.png": "x"})),
                      ("added", lambda s: s["sheets"]["monk"]["frames"].update(new=A)),
                      ("top", lambda s: s.update(atlas_top="u"))):
        s = _d_state()
        mut(s)
        assert F.check(_d_man(), s), sect
    ok = {"monk": {"slash_strike"}}
    assert _d_val(_d_man(), ok) == [], _d_val(_d_man(), ok)
    _has(_d_val(_d_man(), {"monk": {"slash_strike", "ready"}}), "redrawn ['slash_strike'] != the recipe's keys", "keys")
    bad = _d_man()
    bad["batches"][0]["changed"]["monk"]["slash_b2"]["from"] = ["ready", "slash_strike"]
    _has(_d_val(bad, ok), "hero_drawn.table gives", "derived from the wrong endpoints")
    bad = _d_man()
    bad["batches"][0]["changed"]["monk"]["ready"] = {"post": B, "why": "replaced", "shift": [-2, 0]}
    _has(_d_val(bad, ok), "replaced needs", "replaced with READY not redrawn")
    bad = _d_man()
    bad["batches"][0]["changed"]["monk"]["ready"] = {"post": A, "why": "replaced", "shift": [-2, 0]}
    _has(_d_val(bad, ok), "its post digest is the pre-batch-D state's", "replaced with no change")
    bad = _d_man()
    bad["batches"][0]["rejected_leads"]["RL-98"] = {"frames": ["knight/ready"]}
    _has(_d_val(bad, ok), "RL-98: knight/ready is listed as changed", "RL frame unchanged")
    bad = _d_man()
    bad["batches"][0]["reverts"] = {"monk/slash_strike": "baseline"}           # the first batch has no earlier state
    _has(_d_val(bad, ok), "reverts monk/slash_strike to 'baseline', not a state before batch D's pre-state (one of [])",
         "reversion in the first batch")
    cell = np.zeros((4, 6, 4), np.uint8)
    cell[1, 2] = 9
    g = {"x": 2.5, "y": 1.0, "angle": 0.0}
    assert _pure_shift((cell, cell), (_shift(cell, -1), _shift(cell, -1)), g, dict(g, x=1.5)) == -1
    assert _pure_shift((cell, cell), (_shift(cell, -1), _shift(cell, -1)), g, dict(g, x=1.5, angle=5.0)) is None
    assert _pure_shift((cell, cell), (_shift(cell, -1), cell), g, dict(g, x=1.5)) is None
    print("hero_hw_frames selftest: OK")
