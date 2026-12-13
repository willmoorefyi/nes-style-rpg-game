"""Pass HW P2 repair: the cumulative-manifest selftest of gen/hero_hw_frames.py (the infrastructure later batches such
as F/L append to; run by `python3 -I assets-src/gen/hero_hw_frames.py` before its check, after the batch-D selftest of
gen/hero_hw_frames_selftest_d.py).

`_cases`: synthetic two-batch manifests (D, then a synthetic grip batch FL) on
synthetic snapshots; gen/hero_hw_frames_selftest_annot.py adds the `body` / `reverts` / `supersedes` cases (three
batches) and gen/hero_hw_frames_selftest_write.py the writes on tiny on-disk atlases.
Every cumulative rule passes on the good state and fails by name when broken (an overlap frame back at D's post or at
the original baseline, a stale `pre`, a post equal to the pre-state, an unmarked or mis-marked reversion, a derived
frame whose endpoint changed only in an earlier batch, an invalid `why`, a keyed `why` of the other recipe, a removed
or added frame or sheet, a mutated, removed or gridless grip caveat, a split or missing `same` caveat, an unknown
`supersedes`, a redraw job outside a batch's scope, a pinned grip row that drifted, a pre-root that is not the
cumulative pre-state, a write of a non-last batch).
Every case builds its own manifest, snapshot, atlas and recipe rows from the factories below (no case sees another's
edits, and the cases may run in any order).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_hw_frames as F

A, B, C, D2 = "aaaaaaaa.11111111.-", "bbbbbbbb.22222222.33333333", "cccccccc.22222222.44444444", "aaaaaaaa.11111111.55555555"
TBL = {"slash_b2": ("bridge", "slash_strike", "slash_follow"), "kneel_b": ("drop", "kneel"), "attack": ("alias", "slash_strike")}


def _copy(o):
    return json.loads(json.dumps(o))


def _has(got: list[str], want: str, name: str) -> None:
    assert any(want in g for g in got), (name, want, got)


# ---- D then FL (the cumulative rules) ----

def _man() -> dict:
    """A fresh two-batch manifest (D redraws monk slash_strike; FL regrips monk kneel and slash_strike)."""
    snap0 = {"atlas_top": "t", "nonhw_entries": "e", "nonhw_pages": {"p1.png": "1"}, "weapons": {"w.png": "w"},
             "sheets": {"monk": {"entry": "E", "frames": {n: A for n in ("ready", "slash_strike", "slash_b2", "kneel",
                                                                         "kneel_b", "attack")}},
                        "knight": {"entry": "K", "frames": {"ready": A}}}}
    d = {"id": "D", "recipe": "hero_hw_redraw.yaml", "jobs": {"monk": ["fix3"]}, "changed": {"monk": {
        "slash_strike": {"post": B, "why": "redrawn"},
        "slash_b2": {"post": C, "why": "derived", "kind": "bridge", "from": ["slash_strike", "slash_follow"]}}},
        "caveats": [{"id": "D-5", "grip": {"frame": "monk/slash_strike", "fields": {"a": 3}}, "route": "G3 owns it"}]}
    fl = {"id": "FL", "recipe": "hero_hw.yaml", "rows": {"monk": {"kneel": {"angle": 337.5}, "slash_strike": {"angle": 0}}},
          "changed": {"monk": {
              "kneel": {"post": D2, "pre": A, "why": "regripped"},
              "kneel_b": {"post": D2, "pre": A, "why": "derived", "kind": "drop", "from": ["kneel"]},
              "slash_strike": {"post": "bbbbbbbb.22222222.66666666", "pre": B, "why": "regripped"}}}}
    return {"baseline": snap0, "batches": [d, fl]}


def _atlas(a: int | None = 3) -> dict:
    """A fresh atlas stub for the grip caveat (monk slash_strike's grip field `a`; None: no such field)."""
    return {"sheets": {"monk@hw": {"grips": {"slash_strike": {} if a is None else {"a": a}}}}}


def _rows() -> dict:
    """Fresh hero_hw.yaml grip rows for the scope cases."""
    return {"monk": {"kneel": {"angle": 337.5, "lock": True}, "slash_strike": {"angle": 0, "at": [1, 2]}}}


def _snap(man: dict, **chg) -> dict:
    s = _copy(man["baseline"])
    for cls, fr in F.states(man)[-1].items():
        s["sheets"][cls]["frames"].update(fr)
    for k, v in chg.items():
        cls, n = k.split("__")
        s["sheets"][cls]["frames"][n] = v
    return s


def _val(man: dict, red_of=None) -> list[str]:
    red_of = red_of or {"D": {"monk": {"slash_strike"}}, "FL": {"monk": {"kneel", "slash_strike"}}}
    return F.validate(man, lambda cls: ["ready"], lambda k: TBL, lambda b: (red_of.get(b["id"], {}), []))


def _edited(edit) -> dict:
    """A fresh _man() with edit(FL's monk `changed`, FL's entry) applied."""
    m = _man()
    edit(m["batches"][1]["changed"]["monk"], m["batches"][1])
    return m


def _check_cases() -> None:
    man = _man()
    assert F.check(man, _snap(man), _atlas()) == [], F.check(man, _snap(man), _atlas())
    assert _val(_man()) == [], _val(_man())
    assert F.summary(_man()) == \
        "7 frames, 5 allowed changes (batch D 2, batch FL 3), 4 differ from the baseline, 3 untouched", F.summary(_man())
    assert F.audit(_man()) == ["batch D (hero_hw_redraw.yaml): 7 frames, 2 changed (derived 1, redrawn 1), 5 untouched",
                               "batch FL (hero_hw.yaml): 7 frames, 3 changed (derived 1, regripped 2), 4 untouched"]
    for name, chg, want in (
            ("overlap frame back at D's post", {"monk__slash_strike": B}, "reverted to the pre-batch-FL state"),
            ("overlap frame back at the baseline", {"monk__slash_strike": A}, "reverted to the original baseline"),
            ("D-only frame back at the baseline", {"monk__slash_b2": A}, "reverted to the pre-batch-D state"),
            ("untouched frame changed", {"knight__ready": B}, "knight/ready: changed outside every batch's allow list"),
            ("FL frame off its post", {"monk__kneel": C}, "differs from batch FL's approved frame (body, fist, grip)")):
        m = _man()
        _has(F.check(m, _snap(m, **chg), _atlas()), want, name)
    for name, mut, want in (
            ("frame removed", lambda s: s["sheets"]["monk"]["frames"].pop("attack"), "monk/attack: frame removed"),
            ("frame added", lambda s: s["sheets"]["monk"]["frames"].update(extra=A), "monk/extra: frame added"),
            ("sheet removed", lambda s: s["sheets"].pop("knight"), "knight@hw: sheet removed"),
            ("sheet added", lambda s: s["sheets"].update(ninja={"entry": "N", "frames": {}}), "ninja@hw: sheet added")):
        m = _man()
        s = _snap(m)
        mut(s)
        _has(F.check(m, s, _atlas()), want, name)
    m = _man()
    _has(F.check(m, _snap(m), _atlas(4)), "caveat D-5: monk/slash_strike grip a is 4, pinned 3; G3 owns it", "mutated grip")
    for name, at, want in (
            ("grip caveat field removed", _atlas(None), "grip a is None, pinned 3"),
            ("grip caveat frame lost its grip", {"sheets": {"monk@hw": {"grips": {}}}}, "monk/slash_strike has no grip"),
            ("grip caveat sheet gone", {"sheets": {}}, "caveat D-5: monk/slash_strike has no grip in the atlas; G3 owns it")):
        m = _man()
        _has(F.check(m, _snap(m), at), want, name)

    def same() -> dict:
        m = _man()
        m["batches"][0]["caveats"].append({"id": "D-6", "same": ["monk/kneel", "monk/kneel_b"], "route": "D-6 route"})
        return m
    m = same()
    assert F.check(m, _snap(m), _atlas()) == []                          # FL moves both to D2: still the same frame
    m = same()
    _has(F.check(m, _snap(m, monk__kneel_b=C), _atlas()), "caveat D-6: monk/kneel and monk/kneel_b", "same caveat split")
    m = same()
    s = _snap(m)
    s["sheets"]["monk"]["frames"].pop("kneel_b")
    _has(F.check(m, s, _atlas()), "caveat D-6: monk/kneel and monk/kneel_b", "same caveat frame gone")
    m = _edited(lambda ch, b: b.update(supersedes=["D-5"]))              # FL moves slash_strike's grip: D-5 is replaced
    assert _val(m) == [] and F.check(m, _snap(m), _atlas(4)) == [], (_val(m), F.check(m, _snap(m), _atlas(4)))
    _has(_val(_edited(lambda ch, b: b.update(supersedes=["D-9"]))), "supersedes 'D-9', no caveat of an earlier batch",
         "unknown supersedes")


def _validate_cases() -> None:
    two = {"D": {"monk": {"slash_strike"}}, "FL": {"monk": {"kneel"}}}
    for edit, want, name, red_of in (
            (lambda ch, b: ch["kneel"].update(pre=B), "pre bbbbbbbb.22222222.33333333 is not the frame's digest",
             "stale pre", None),
            (lambda ch, b: ch["kneel"].pop("pre"), "pre None is not the frame's digest", "missing pre", None),
            (lambda ch, b: ch["slash_strike"].update(post=B), "its post digest is the pre-batch-FL state's (not a change)",
             "no change against the cumulative pre-state", None),
            (lambda ch, b: ch["slash_strike"].update(post=A),
             "post equals the baseline state's digest: a reversion must be marked", "unmarked reversion", None),
            (lambda ch, b: ch["slash_strike"].update(post=A, revert_to="D"), "revert_to 'D' does not match",
             "mis-marked reversion", None),
            (lambda ch, b: ch.update(attack={"post": C, "pre": A, "why": "derived", "kind": "alias", "from": ["slash_b2"]}),
             "hero_drawn.table gives ['slash_strike']", "derived from the wrong source", None),
            (lambda ch, b: ch.update(slash_b2={"post": B, "pre": C, "why": "derived", "kind": "bridge",
                                               "from": ["slash_strike", "slash_follow"]}) or ch.pop("slash_strike"),
             "derived, but none of ['slash_strike', 'slash_follow'] changed in batch FL", "derived with no changed endpoint",
             two),
            (lambda ch, b: ch["kneel"].update(why="moved"), "why 'moved' not one of", "invalid why", None),
            (lambda ch, b: ch["kneel"].update(why="redrawn"), "why 'redrawn' in a hero_hw.yaml batch",
             "keyed why of the other recipe", None),
            (lambda ch, b: ch["kneel"].update(post="ffffffff.11111111.55555555"),
             "its body px changed with no `body` reason", "regripped body change", None),
            (lambda ch, b: b.update(reverts={"knight/ready": "baseline"}), "reverts names knight/ready",
             "reverts on an unchanged frame", None)):
        _has(_val(_edited(edit), red_of), want, name)

    def rev() -> dict:
        m = _man()
        reason = "test: D's redraw undone with the regrip"
        m["batches"][1]["changed"]["monk"]["slash_strike"].update(post=A, revert_to="baseline", body=reason)
        m["batches"][1].update(reverts={"monk/slash_strike": "baseline"}, body={"monk/slash_strike": reason})
        return m
    assert _val(rev()) == [], _val(rev())                                # an intentional, marked reversion
    m = rev()
    assert F.check(m, _snap(m), _atlas()) == []
    m = rev()
    _has(F.check(m, _snap(m, monk__slash_strike=B), _atlas()), "reverted to the pre-batch-FL state", "reversion undone")
    _has(F.validate(dict(_man(), batches=[dict(_man()["batches"][0], recipe="x.yaml")]), lambda c: [], lambda k: TBL,
                    lambda b: ({}, [])), "recipe 'x.yaml' is not one of", "unknown recipe")


def _scope_cases() -> None:
    """Recipe scopes: a redraw job outside D's `jobs` never joins D; a pinned grip row that drifted fails."""
    red = {"monk": {"fix3": {"keys": {"SLASH_STRIKE": {}}}, "fix4": {"keys": {"KNEEL": {}}}}}
    k, e = F.scoped_keys(_man()["batches"][0], red, _rows().get)
    assert k == {"monk": {"slash_strike"}} and e == [], (k, e)
    assert F.scoped_keys({"recipe": "hero_hw_redraw.yaml", "jobs": {"monk": ["fix9"]}}, red, _rows().get)[1] == \
        ["job monk/fix9 is not in hero_hw_redraw.yaml"]
    assert F.scoped_keys({"recipe": "hero_hw_redraw.yaml"}, red, _rows().get)[1][0].startswith("a hero_hw_redraw.yaml batch needs")
    k, e = F.scoped_keys(_man()["batches"][1], red, _rows().get)
    assert k == {"monk": {"kneel", "slash_strike"}} and e == [], (k, e)
    rows = _rows()
    rows["monk"]["kneel"]["angle"] = 270.0
    assert F.scoped_keys(_man()["batches"][1], red, rows.get)[1] == \
        ["monk/kneel: hero_hw.yaml row angle is 270.0, the batch pins 337.5"]
    rows = _rows()
    rows["monk"].pop("kneel")
    assert F.scoped_keys(_man()["batches"][1], red, rows.get)[1] == ["monk/kneel: no grip row in hero_hw.yaml"]
    assert F.scoped_keys({"recipe": "x.yaml"}, red, _rows().get) == ({}, [])


def _weapons_files_cases() -> None:
    """D-HW35: `weapons.files` re-records a reviewed weapon-art change. It covers the weapon files only: a changed hero
    frame still fails with it set, and a weapon file off its re-recorded hash fails."""
    def man() -> dict:
        m = _man()
        m["weapons"] = {"files": {"w.png": "w2"}}
        return m
    m = man()
    s = _snap(m)
    s["weapons"] = {"w.png": "w2"}
    assert F.check(m, s, _atlas()) == [], F.check(m, s, _atlas())
    s = _snap(m, knight__ready=B)
    s["weapons"] = {"w.png": "w2"}
    _has(F.check(m, s, _atlas()), "knight/ready: changed outside every batch's allow list", "frame with weapons.files")
    for name, files, got in (("wrong files hash", {"w.png": "w3"}, {"w.png": "w2"}),
                             ("art not re-recorded", None, {"w.png": "w2"})):
        m = man() if files else _man()
        if files:
            m["weapons"]["files"] = files
        s = _snap(m)
        s["weapons"] = got
        _has(F.check(m, s, _atlas()), "weapons changed: w.png", name)


def _cases() -> None:
    _check_cases()
    _weapons_files_cases()
    _validate_cases()
    _scope_cases()


def selftest() -> None:
    from gen.hero_hw_frames_selftest_annot import annot_cases
    from gen.hero_hw_frames_selftest_write import write_cases
    _cases()
    annot_cases()
    write_cases()
    print("hero_hw_frames cumulative selftest: OK")


if __name__ == "__main__":
    selftest()
