"""Pass HW P2 repair: the on-disk half of gen/hero_hw_frames_selftest.py (split out so both stay under 250 lines):
`hero_hw_frames.py write` (gen/hero_hw_frames_write.py `build`) on tiny synthetic atlases under a temporary directory.

Every case writes its own chain of roots (baseline, then the state after each batch) into its own temporary directory
and builds its own manifest: the earlier batches through the writer itself, then the batch under test. The relations
are injected (a synthetic hero_drawn.table and recipe scope), so no case depends on the real recipes; the one CLI case
that runs the real ones (gen/hero_hw_frames_selftest_cli.py, with the structural cases) asserts the relations it uses. A later batch is
classified against its cumulative pre-state, never the original baseline; a regripped key whose body moved needs its
`body` reason and a grip-only regrip none; a stale `body`, `reverts` or `supersedes` entry, an unexplained frame, an
unmarked reversion (to the baseline or to an earlier batch's state, three batches), a derived frame whose endpoint did
not move, an added or removed frame or sheet, a pre-root that is not the cumulative pre-state and a non-last or
unknown batch each stop the write; the writer's result is accepted by `validate`, and the stale annotations added to
it by hand are rejected by `validate` too.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image

from gen import hero_hw_frames as F

KEYS = ["kneel", "ready", "slash"]                    # the sheet's drawn keys (approved battle.json `poses`)
TBL = {"kneel_b": ("drop", "kneel")}                  # the synthetic hero_drawn.table
BASE = {"kneel": 10, "kneel_b": 10, "ready": 10, "slash": 10}


def _g(x: float) -> dict:
    return {"x": float(x), "y": 1.0, "angle": 0.0}


def _state(frames: dict | None = None, grips: dict | None = None, twin: bool = False) -> dict:
    """One on-disk state: the base body values and grips with the given ones laid over them."""
    return {"frames": dict(BASE, **(frames or {})), "grips": dict({n: _g(1) for n in KEYS}, **(grips or {})),
            "twin": twin}


def disk(root: Path, st: dict) -> None:
    """A monk@hw atlas (2 x 2 cells, one fist-band row of zeros) whose body cells are each frame's value, with its
    grips; `twin` adds ninja@hw, a copy of the monk's entry."""
    spr = root / "assets/sprites"
    spr.mkdir(parents=True, exist_ok=True)
    names = sorted(st["frames"])
    page = np.zeros((4, 2 * len(names), 4), np.uint8)
    for i, n in enumerate(names):
        page[0:2, 2 * i:2 * i + 2] = st["frames"][n]
    Image.fromarray(page).save(spr / "p0.png")
    e = {"page": 0, "row": 0, "fistRow": 1, "cols": len(names), "cell": [2, 2], "poses": names,
         "grips": {n: g for n, g in st["grips"].items() if n in st["frames"]}}
    sheets = {"monk@hw": e, **({"ninja@hw": json.loads(json.dumps(e))} if st["twin"] else {})}
    (spr / "battle-characters-ai.json").write_text(json.dumps({"pages": [{"file": "p0.png"}], "sheets": sheets}))
    for w in F.WEAPONS:
        (root / w).write_bytes(b"w")
    for cls in ("monk", "ninja") if st["twin"] else ("monk",):
        d = root / "assets-src/gen/approved" / cls / "hw"
        d.mkdir(parents=True, exist_ok=True)
        (d / "battle.json").write_text(json.dumps({"poses": KEYS}))


def _red(b: dict) -> tuple[dict, list]:
    """The synthetic recipe scope: a batch's keyed frames are its `rows` (grip batches) or `keys` (redraw batches)."""
    return {cls: set(v) for cls, v in (b.get("rows") or b.get("keys") or {}).items()}, []


def build(pre: Path, cur: Path, old: dict, bid: str) -> tuple[dict, list[str]]:
    from gen import hero_hw_frames_write as FW
    return FW.build(pre, cur, old, bid, table_of=lambda keys: dict(TBL), recipe_keys=_red)


def val(man: dict) -> list[str]:
    return F.validate(man, lambda cls: list(KEYS), lambda keys: dict(TBL), _red)


def d_entry(twin: bool = False) -> dict:
    """Batch D: redraws ready (10 -> 20; the monk's, and the ninja's twin when there is one); pins slash's grip (D-5).
    `keys` is the synthetic redraw scope `_red` reads (a real redraw batch scopes by `jobs`)."""
    return {"id": "D", "recipe": "hero_hw_redraw.yaml", "jobs": {"monk": ["fix3"]},
            "keys": {"monk": ["ready"], **({"ninja": ["ready"]} if twin else {})}, "changed": {},
            "caveats": [{"id": "D-5", "grip": {"frame": "monk/slash", "fields": {"x": 1.0}}, "route": "r5"}]}


def grip_entry(bid: str, rows: list[str], **extra) -> dict:
    return dict({"id": bid, "recipe": "hero_hw.yaml", "rows": {"monk": {k: {} for k in rows}}, "changed": {}}, **extra)


def chain(tmp: Path, states: list[dict], entries: list[dict]) -> tuple[list[Path], dict]:
    """Roots r0..rk of the states (k = len(entries)) and the manifest with every batch but the last built by the
    writer (each must build clean) and the last one's hand-written entry appended, ready for build(r[k-1], r[k])."""
    roots = [tmp / f"r{j}" for j in range(len(states))]
    for r, st in zip(roots, states):
        disk(r, st)
    man: dict = {"about": "", "baseline": {}, "batches": []}
    for j, e in enumerate(entries):
        man["batches"].append(json.loads(json.dumps(e)))
        if j < len(entries) - 1:
            man, errs = build(roots[j], roots[j + 1], man, e["id"])
            assert errs == [], (e["id"], errs)
    return roots, man


S1 = {"ready": 20}                                    # the state after D


def _case(states: list[dict], entries: list[dict]):
    """(roots, the manifest before the last write, the last write's (man, errs)) in a fresh temporary directory."""
    t = tempfile.TemporaryDirectory()
    roots, old = chain(Path(t.name), states, entries)
    k = len(entries)
    got = build(roots[k - 1], roots[k], old, entries[-1]["id"])
    return t, roots, old, got


def _two(fl_frames: dict, fl_grips: dict, fl: dict, **kw):
    return _case([_state(), _state(S1), _state(dict(S1, **fl_frames), fl_grips, **kw)], [d_entry(), fl])


def _errs(*a, **kw) -> list[str]:
    t, _, _, (_, errs) = _two(*a, **kw)
    t.cleanup()
    return errs


def _grip_only_ok() -> dict:
    """The clean grip-only regrip of monk kneel (FL), built and validated."""
    t, _, _, (man, errs) = _two({}, {"kneel": _g(2)}, grip_entry("FL", ["kneel"]))
    t.cleanup()
    assert errs == [], errs
    ch = man["batches"][1]["changed"]["monk"]
    assert set(ch) == {"kneel"} and ch["kneel"]["why"] == "regripped" and "body" not in ch["kneel"], ch
    assert val(man) == [], val(man)
    return man


def _weapons_files() -> None:
    """D-HW35: the writer reads `weapons.files` as check does (a re-recorded weapon change in the pre-root is no
    error) and keeps it in the manifest it writes; without it, the same pre-root is refused."""
    t = tempfile.TemporaryDirectory()
    roots, old = chain(Path(t.name), [_state(), _state(S1), _state(S1, {"kneel": _g(2)})],
                       [d_entry(), grip_entry("FL", ["kneel"])])
    for r in roots[1:]:
        (r / F.WEAPONS[1]).write_bytes(b"w2")
    old["weapons"] = {"files": dict(F.snapshot(roots[1])["weapons"])}
    man, errs = build(roots[1], roots[2], old, "FL")
    assert errs == [] and man["weapons"] == old["weapons"], (errs, man.get("weapons"))
    old.pop("weapons")
    assert "weapons: --pre-root differs from the baseline (no batch may change it)" in build(roots[1], roots[2], old, "FL")[1]
    t.cleanup()


def write_cases() -> None:
    from gen.hero_hw_frames_selftest_cli import cli_cases, structure_cases
    # a regrip with a body change, its body reason, a derived drop and a live supersedes: all explained
    why = "test: slash's fist re-cut with the grip"
    fl = grip_entry("FL", ["kneel", "slash"], body={"monk/slash": why}, supersedes=["D-5"])
    t, roots, old, (man, errs) = _two({"kneel_b": 15, "slash": 40}, {"kneel": _g(2), "slash": _g(3)}, fl)
    assert errs == [], errs
    ch = man["batches"][1]["changed"]["monk"]
    assert set(ch) == {"kneel", "kneel_b", "slash"}, ch                  # D's ready is the pre-state, not FL's
    assert ch["slash"]["body"] == why and "body" not in ch["kneel"] and ch["kneel_b"]["from"] == ["kneel"], ch
    pre = F.snapshot(roots[1])["sheets"]["monk"]["frames"]
    assert all(ch[n]["pre"] == pre[n] for n in ch), ch
    assert val(man) == [], val(man)
    snap_old = json.dumps(old, sort_keys=True)
    man["batches"][0]["changed"]["monk"]["ready"]["post"] = "x"          # the result shares no object with its input
    man["batches"][1]["body"]["monk/slash"] = "y"
    assert json.dumps(old, sort_keys=True) == snap_old and old["batches"][1]["changed"] == {}
    t.cleanup()
    # the same body change with no `body` reason
    assert _errs({"slash": 40}, {"slash": _g(3)}, grip_entry("FL", ["slash"])) == \
        ["monk/slash: regripped, but its body px changed; name the change in the batch's `body`"]
    good = _grip_only_ok()                                               # grip-only regrip: no `body` needed
    # stale annotations on the grip-only regrip: the writer refuses them, and validate refuses them on its result
    for name, extra, want in (
            ("stale body", {"body": {"monk/kneel": "x"}},
             "batch FL: body names monk/kneel, but batch FL does not change its body px (stale `body`)"),
            ("body on an unchanged frame", {"body": {"monk/ready": "x"}},
             "batch FL: body names monk/ready, which batch FL does not change"),
            ("stale revert", {"reverts": {"monk/kneel": "baseline"}},
             "batch FL: reverts monk/kneel to 'baseline', but its post is not the baseline state's digest (stale `reverts`)"),
            ("revert on an unchanged frame", {"reverts": {"monk/slash": "baseline"}},
             "batch FL: reverts names monk/slash, which batch FL does not change"),
            ("stale supersedes", {"supersedes": ["D-5"]},
             "batch FL: supersedes 'D-5' (monk/slash), but batch FL does not change its frame's grip (stale `supersedes`)"),
            ("unknown supersedes", {"supersedes": ["D-7"]}, "batch FL: supersedes 'D-7', no caveat of an earlier batch")):
        assert _errs({}, {"kneel": _g(2)}, grip_entry("FL", ["kneel"], **extra)) == [want], name
        m = json.loads(json.dumps(good))
        m["batches"][1].update(json.loads(json.dumps(extra)))
        assert want in val(m), (name, val(m))
    # an unexplained frame: ready moves in FL but is neither a key, a pure shift nor a table relation
    assert _errs({"ready": 25}, {"kneel": _g(2)}, grip_entry("FL", ["kneel"])) == \
        ["monk/ready: changed, and neither regripped, a pure shift nor a bridge / drop / alias"]
    # a drop moved while its endpoint did not
    assert _errs({"kneel_b": 40}, {}, grip_entry("FL", ["kneel"])) == \
        ["monk/kneel_b: changed as a drop of ['kneel'], none of which batch FL changes"]
    _three()
    _weapons_files()
    structure_cases()
    cli_cases()


def _three() -> None:
    """Three batches: FL re-cuts ready (20 -> 30) and slash (10 -> 40); G puts ready back at D's post (an earlier,
    non-baseline state) and slash back at the baseline. Each reversion must be marked with the state it returns to."""
    states = [_state(), _state(S1), _state({"ready": 30, "slash": 40}, {"ready": _g(2), "slash": _g(3)}),
              _state(S1)]
    fl = grip_entry("FL", ["ready", "slash"], body={"monk/ready": "fl", "monk/slash": "fl"})

    def g(**extra):
        return grip_entry("G", ["ready", "slash"], body={"monk/ready": "g", "monk/slash": "g"}, **extra)
    t, roots, _, (man, errs) = _case(states, [d_entry(), fl, g(reverts={"monk/ready": "D", "monk/slash": "baseline"})])
    t.cleanup()
    assert errs == [], errs
    ch = man["batches"][2]["changed"]["monk"]
    assert ch["ready"]["revert_to"] == "D" and ch["slash"]["revert_to"] == "baseline", ch
    assert val(man) == [], val(man)
    assert F.check(man, _snap_of(states[-1])) == [] and F.audit(man)[2] == \
        "batch G (hero_hw.yaml): 4 frames, 2 changed (regripped 2), 2 untouched", F.audit(man)
    for name, entry, want in (
            ("unmarked revert to D", g(reverts={"monk/slash": "baseline"}),
             ["monk/ready: reverted to the D state's digest; mark it in the batch's `reverts` if intended"]),
            ("revert to D marked baseline", g(reverts={"monk/ready": "baseline", "monk/slash": "baseline"}),
             ["monk/ready: reverted to the D state's digest; mark it in the batch's `reverts` if intended"]),
            # slash is also at the D state's digest (D left it alone): the error names the latest matching state
            ("unmarked revert to the baseline", g(reverts={"monk/ready": "D"}),
             ["monk/slash: reverted to the D state's digest; mark it in the batch's `reverts` if intended"]),
            ("revert marked to the pre-state", g(reverts={"monk/ready": "FL", "monk/slash": "baseline"}),
             ["monk/ready: reverted to the D state's digest; mark it in the batch's `reverts` if intended"])):
        t, _, _, (_, errs) = _case(states, [d_entry(), fl, entry])
        t.cleanup()
        assert errs == want, (name, errs)


def _snap_of(st: dict) -> dict:
    with tempfile.TemporaryDirectory() as t:
        disk(Path(t), st)
        return F.snapshot(Path(t))
