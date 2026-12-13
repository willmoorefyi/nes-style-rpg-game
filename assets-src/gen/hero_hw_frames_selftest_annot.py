"""Pass HW P2 repair: the annotation half of gen/hero_hw_frames_selftest.py (split out so both stay under 250 lines):
`body`, `reverts` and `supersedes` (gen/hero_hw_frames_validate.py `annotations`) on a synthetic three-batch manifest.

D redraws monk ready (A -> B) and pins two caveats; FL regrips monk kneel (grip only), its drop kneel_b, and ready
(body B -> C, with its `body` reason), and supersedes D-6 (it moves kneel); G regrips ready back to D's post (a
reversion to an earlier non-baseline state, marked `reverts: {monk/ready: D}`, with its `body` reason) and slash (grip
only), and supersedes D-5 (it moves slash's grip). The good manifest passes `validate` and `check`; each annotation
that names an unknown key, an unchanged frame, a mismatched row or a transition that does not hold fails by name.
Every case starts from a fresh `_m3()`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_hw_frames as F

A, B, C = "aaaaaaaa.11111111.-", "bbbbbbbb.22222222.33333333", "cccccccc.22222222.33333333"
K2, S2 = "aaaaaaaa.11111111.55555555", "aaaaaaaa.11111111.77777777"         # kneel and slash with a new grip only
TBL = {"kneel_b": ("drop", "kneel")}
RED = {"D": {"monk": {"ready"}}, "FL": {"monk": {"kneel", "ready"}}, "G": {"monk": {"ready", "slash"}}}
WHY_FL, WHY_G = "test: READY's hand re-cut with the regrip", "test: READY's re-cut undone"


def _m3() -> dict:
    snap0 = {"atlas_top": "t", "nonhw_entries": "e", "nonhw_pages": {"p1.png": "1"}, "weapons": {"w.png": "w"},
             "sheets": {"monk": {"entry": "E", "frames": {n: A for n in ("ready", "kneel", "kneel_b", "slash")}},
                        "knight": {"entry": "K", "frames": {"ready": A}}}}
    d = {"id": "D", "recipe": "hero_hw_redraw.yaml", "jobs": {"monk": ["fix3"]},
         "changed": {"monk": {"ready": {"post": B, "why": "redrawn"}}},
         "caveats": [{"id": "D-5", "grip": {"frame": "monk/slash", "fields": {}}, "route": "r5"},
                     {"id": "D-6", "same": ["monk/kneel", "monk/kneel_b"], "route": "r6"},
                     {"id": "D-8", "same": ["knight/ready"], "route": "r8"}, {"id": "D-9", "route": "r9"}]}
    fl = {"id": "FL", "recipe": "hero_hw.yaml", "rows": {"monk": {"kneel": {}, "ready": {}}}, "supersedes": ["D-6"],
          "body": {"monk/ready": WHY_FL}, "changed": {"monk": {
              "kneel": {"post": K2, "pre": A, "why": "regripped"},
              "kneel_b": {"post": K2, "pre": A, "why": "derived", "kind": "drop", "from": ["kneel"]},
              "ready": {"post": C, "pre": B, "why": "regripped", "body": WHY_FL}}}}
    g = {"id": "G", "recipe": "hero_hw.yaml", "rows": {"monk": {"ready": {}, "slash": {}}}, "supersedes": ["D-5"],
         "body": {"monk/ready": WHY_G}, "reverts": {"monk/ready": "D"}, "changed": {"monk": {
             "ready": {"post": B, "pre": C, "why": "regripped", "body": WHY_G, "revert_to": "D"},
             "slash": {"post": S2, "pre": A, "why": "regripped"}}}}
    return {"baseline": snap0, "batches": [d, fl, g]}


def _val(m: dict) -> list[str]:
    return F.validate(m, lambda cls: ["ready"], lambda k: TBL, lambda b: (RED.get(b["id"], {}), []))


def _snap(m: dict) -> dict:
    s = json.loads(json.dumps(m["baseline"]))
    for cls, fr in F.states(m)[-1].items():
        s["sheets"][cls]["frames"].update(fr)
    return s


def _fails(edit) -> list[str]:
    """validate on a fresh _m3() with edit(batches by id) applied."""
    m = _m3()
    edit({b["id"]: b for b in m["batches"]})
    return _val(m)


def annot_cases() -> None:
    m = _m3()
    assert _val(m) == [], _val(m)
    assert F.check(m, _snap(m), {"sheets": {}}) == [], F.check(m, _snap(m), {"sheets": {}})
    assert F.earlier_states(_m3(), 2) == [("baseline", F.states(_m3())[0]), ("D", F.states(_m3())[1])]
    m = _m3()
    s = _snap(m)
    s["sheets"]["monk"]["frames"]["ready"] = C                            # G's reversion lost: back at FL's post
    assert any("monk/ready: reverted to the pre-batch-G state" in x for x in F.check(m, s, {"sheets": {}}))
    for name, edit, want in (
            # body: the batch changes the frame's body px, the frame is a regripped key, its row carries the reason
            ("stale body on a grip-only regrip", lambda b: b["G"]["body"].update({"monk/slash": "x"}),
             "batch G: body names monk/slash, but batch G does not change its body px (stale `body`)"),
            ("body on a derived frame", lambda b: b["FL"]["body"].update({"monk/kneel_b": "x"}),
             "batch FL: body names monk/kneel_b, a 'derived' frame"),
            ("body on an unchanged frame", lambda b: b["G"]["body"].update({"knight/ready": "x"}),
             "batch G: body names knight/ready, which batch G does not change"),
            ("body with an unknown key", lambda b: b["G"]["body"].update({"monk-ready": "x"}),
             "batch G: body key 'monk-ready' is not a cls/frame name"),
            ("body with an empty reason", lambda b: b["G"]["body"].update({"monk/ready": " "}),
             "batch G: body monk/ready: its reason is empty"),
            ("body row mismatched", lambda b: b["G"]["changed"]["monk"]["ready"].update(body="other"),
             "batch G: body monk/ready: its row's reason 'other' is not the batch's"),
            ("row body the batch does not name", lambda b: b["FL"]["changed"]["monk"]["kneel"].update(body="x"),
             "batch FL monk/kneel: its row has a `body` reason the batch's `body` does not name"),
            ("body not a mapping", lambda b: b["G"].update(body=["monk/ready"]), "batch G: `body` must be a dict, not list"),
            # reverts: the post is the named earlier state's digest, differs from the pre-state, and the row says so
            ("stale revert", lambda b: b["G"]["reverts"].update({"monk/slash": "D"}),
             "batch G: reverts monk/slash to 'D', but its post is not the D state's digest (stale `reverts`)"),
            ("revert to the wrong earlier state", lambda b: b["G"]["reverts"].update({"monk/ready": "baseline"}),
             "batch G: reverts monk/ready to 'baseline', but its post is not the baseline state's digest"),
            ("revert to the pre-state", lambda b: b["G"]["reverts"].update({"monk/ready": "FL"}),
             "reverts monk/ready to 'FL', not a state before batch G's pre-state (one of ['baseline', 'D'])"),
            ("revert to an unknown state", lambda b: b["G"]["reverts"].update({"monk/ready": "Z"}),
             "reverts monk/ready to 'Z', not a state before batch G's pre-state"),
            ("revert row unmarked", lambda b: b["G"]["changed"]["monk"]["ready"].pop("revert_to"),
             "batch G: reverts monk/ready to 'D', but its row's revert_to is None"),
            ("revert mark missing", lambda b: b["G"].pop("reverts"),
             "batch G monk/ready: revert_to 'D' does not match its post / the batch's reverts"),
            ("revert on an unchanged frame", lambda b: b["G"]["reverts"].update({"knight/ready": "baseline"}),
             "batch G: reverts names knight/ready, which batch G does not change"),
            ("revert that reverts nothing",
             lambda b: (b["G"]["changed"].update(knight={"ready": {"post": A, "pre": A, "why": "derived"}}),
                        b["G"]["reverts"].update({"knight/ready": "baseline"})),
             "batch G: reverts knight/ready to 'baseline', but that state's digest is the pre-state's (nothing reverted)"),
            ("revert with an unknown key", lambda b: b["G"]["reverts"].update({"ready": "D"}),
             "batch G: reverts key 'ready' is not a cls/frame name"),
            # supersedes: an earlier batch's live caveat whose pinned state this batch replaces
            ("stale supersedes (grip not moved)", lambda b: b["FL"]["supersedes"].append("D-5"),
             "batch FL: supersedes 'D-5' (monk/slash), but batch FL does not change its frame's grip (stale"),
            ("stale supersedes (same frames not moved)", lambda b: b["FL"]["supersedes"].append("D-8"),
             "batch FL: supersedes 'D-8' (knight/ready), but batch FL does not change any of its frames (stale"),
            ("supersedes an already superseded caveat", lambda b: b["G"]["supersedes"].append("D-6"),
             "batch G: supersedes 'D-6', already superseded by batch FL (stale `supersedes`)"),
            ("supersedes twice", lambda b: b["G"]["supersedes"].append("D-5"), "batch G: supersedes 'D-5' twice"),
            ("supersedes its own caveat", lambda b: (b["G"].update(caveats=[{"id": "G-1", "same": ["monk/ready"]}]),
                                                     b["G"]["supersedes"].append("G-1")),
             "batch G: supersedes 'G-1', no caveat of an earlier batch"),
            ("supersedes a caveat that pins nothing", lambda b: b["G"]["supersedes"].append("D-9"),
             "batch G: supersedes 'D-9', a caveat that pins no frame"),
            ("supersedes not a list", lambda b: b["G"].update(supersedes="D-5"),
             "batch G: `supersedes` must be a list, not str")):
        _has(_fails(edit), want, name)


def _has(got: list[str], want: str, name: str) -> None:
    assert any(want in g for g in got), (name, want, got)
