"""Pass HW P2 repair: the structural and CLI cases of gen/hero_hw_frames_selftest_write.py (split out so both stay
under 250 lines). `structure_cases`: frames and sheets added or removed, a pre-root that is not the cumulative
pre-state, a non-last or unknown batch, each in its own temporary directory; and (HW-S fix round 2, `shift_cases`) a
drop that moves by a whole px with its key is `derived`, while the same move with READY keyed is `replaced`. `cli_cases`: `hero_hw_frames.py write` (gen/
hero_hw_frames_write.py `main`) run end to end with the manifest path and the repo root pointed at a temporary
directory, so no run, refused or written, can touch the committed gen/hero_hw_frames.json; its sha256 and mtime are
compared before and after to prove it.

`main` runs the real relations (hero_drawn.table and the batch's scope in hero_hw.yaml), so this case asserts the two
it depends on first: the drawn key `kneel` has the drop `kneel_b`, and the monk's `kneel` grip row is a `lock`.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_hw_frames as F
from gen.hero_hw_frames_selftest_write import KEYS, S1, _case, _g, _state, build, chain, d_entry, grip_entry, val


@contextlib.contextmanager
def sandbox(manifest: Path, repo: Path):
    """Point gen/hero_hw_frames.py's MANIFEST and REPO (read by `load`, `main` and its write) at temporary paths."""
    saved = F.MANIFEST, F.REPO
    F.MANIFEST, F.REPO = manifest, repo
    try:
        yield
    finally:
        F.MANIFEST, F.REPO = saved


def _stamp(p: Path) -> tuple[str, int]:
    return hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns


def cli_cases() -> None:
    from gen import hero_drawn as HD
    from gen import hero_hw as H
    from gen import hero_hw_frames_write as FW
    assert HD.table(list(KEYS)).get("kneel_b") == ("drop", "kneel"), \
        "the CLI case needs hero_drawn.table's drop kneel_b of kneel"
    row = ((H.recipes().get("monk") or {}).get("grips") or {}).get("kneel") or {}
    if not row:     # D-HW42b: the monk was imported anew from rod copies; the row the case mirrors is its retired recipe's
        import yaml
        old = H.HERE / "approved" / "_retired" / "monk_hw_v1" / "recipe.yaml"
        retired = yaml.safe_load(old.read_text()) if old.exists() else {}
        row = ((retired.get("monk") or {}).get("grips") or {}).get("kneel") or {}
        live = H.recipes
        H.recipes = lambda: {**live(), **retired}       # the case's batch rows are read against that recipe
        try:
            _cli_cases(row)
        finally:
            H.recipes = live
        return
    _cli_cases(row)


def _cli_cases(row: dict) -> None:
    from gen import hero_hw_frames_write as FW
    assert row.get("lock") is True, f"the CLI case needs hero_hw.yaml's monk kneel grip row to be a lock, not {row}"
    committed = F.MANIFEST
    before = _stamp(committed)
    fl = {"id": "FL", "recipe": "hero_hw.yaml", "rows": {"monk": {"kneel": {"lock": True}}}, "changed": {}}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        roots, old = chain(t / "w", [_state(), _state(S1), _state(dict(S1, kneel_b=15), {"kneel": _g(2)})], [d_entry(), fl])
        man_path = t / "hero_hw_frames.json"
        man_path.write_text(FW.dumps(old) + "\n")
        text0 = man_path.read_text()
        with sandbox(man_path, roots[2]), contextlib.redirect_stdout(io.StringIO()) as said:
            for argv in (["--pre-root"], ["--batch", "FL"], ["--pre-root", str(roots[1]), "--bogus", "1"],
                         ["--batch", "FL", "--pre-root", str(t / "nowhere")]):
                assert FW.main(argv) == 2, argv                        # usage errors: exit 2, nothing written
                assert man_path.read_text() == text0, argv
            assert FW.main(["--batch", "FL", "--pre-root", str(roots[0])]) == 1   # refused: the baseline is not FL's pre
            assert man_path.read_text() == text0
            # the candidate is checked before it is written (batch F/L): the synthetic relations, the atlas and pins
            from gen import hero_hw_frames_pin as PN

            def checker(pins):
                return lambda m: val(m) + F.check(m, F.snapshot(roots[2]), F.cells(roots[2])[1]) + PN.check(m, pins(m))
            assert FW.main(["--pre-root", str(roots[1])], lambda m: ["planted fail"]) == 1   # a failing candidate
            assert FW.main(["--pre-root", str(roots[1])], checker(lambda m: {"D": "0" * 64})) == 1   # D re-pinned
            assert man_path.read_text() == text0
            assert FW.main(["--pre-root", str(roots[1])], checker(lambda m: {"D": PN.digest(m, "D")})) == 0   # written
        out = said.getvalue()
        assert "has no assets/sprites/battle-characters-ai.json" in out and "batch FL not written" in out, out
        assert "planted fail" in out and "the candidate fails its check" in out and "pin D: " in out, out
        assert "hero_hw_frames write: batch FL written (4 frames, " in out, out
        ch = json.loads(man_path.read_text())["batches"][1]["changed"]["monk"]
        assert set(ch) == {"kneel", "kneel_b"} and ch["kneel"]["why"] == "regripped", ch
        assert ch["kneel_b"] == dict(ch["kneel_b"], why="derived", kind="drop", **{"from": ["kneel"]}), ch
    assert F.MANIFEST == committed and _stamp(committed) == before, "a write case touched the committed manifest"


def shift_cases() -> None:
    """HW-S fix round 2: a drop whose cell moves 1 px with its key (the key's box changed) is `derived` from that key;
    `replaced` (READY's redraw moving a foot anchor) is kept for a batch that keys READY."""
    a, b = [[[9] * 4, [0] * 4]] * 2, [[[0] * 4, [9] * 4]] * 2          # one 2 x 2 cell, and the same 1 px to the right
    for keys, why in ((["kneel"], "derived"), (["kneel", "ready"], "replaced")):
        post = dict(S1, kneel=40, kneel_b=b, **({"ready": 30} if "ready" in keys else {}))
        fl = grip_entry("FL", keys, body={f"monk/{k}": "fl" for k in keys})
        t, _, _, (man, errs) = _case([_state({"kneel_b": a}), _state(dict(S1, kneel_b=a)),
                                      _state(post, {k: _g(2) for k in keys})], [d_entry(), fl])
        t.cleanup()
        assert errs == [], (why, errs)
        row = man["batches"][1]["changed"]["monk"]["kneel_b"]
        assert row["why"] == why and (row.get("from") == ["kneel"] if why == "derived" else row["shift"] == [1, 0]), row
        assert val(man) == [], (why, val(man))


def structure_cases() -> None:
    """Frames and sheets added or removed, a wrong pre-root, a non-last or unknown batch."""
    shift_cases()
    for name, states, want, twin in (
            ("frame removed", [_state(), _state(S1), {**_state(S1, {"kneel": _g(2)}), "frames": {"kneel": 10, "ready": 20,
                                                                                               "slash": 10}}],
             ["monk/kneel_b: frame removed; a batch may change frames only"], False),
            ("frame added", [_state(), _state(S1), _state(dict(S1, zz=1), {"kneel": _g(2)})],
             ["monk/zz: frame added; a batch may change frames only"], False),
            ("sheet added", [_state(), _state(S1), _state(S1, {"kneel": _g(2)}, twin=True)],
             ["ninja@hw: sheet added; a batch may change frames only"], False),
            ("sheet removed", [_state(twin=True), _state(S1, twin=True), _state(S1, {"kneel": _g(2)})],
             ["ninja@hw: sheet removed; a batch may change frames only"], True)):
        t, _, _, (_, errs) = _case(states, [d_entry(twin), grip_entry("FL", ["kneel"])])
        t.cleanup()
        assert errs == want, (name, errs)
    states = [_state(), _state(S1), _state(S1, {"kneel": _g(2)})]
    for name, pre, cur, bid, want in (
            ("the original baseline is not FL's pre-state", 0, 2, "FL", "--pre-root is not batch FL's cumulative pre-state"),
            ("a non-last batch", 0, 1, "D", "only the last batch (FL) may be rewritten"),
            ("an unknown batch", 1, 2, "G4", "no hand-written entry")):
        with tempfile.TemporaryDirectory() as t:
            roots, old = chain(Path(t), states, [d_entry(), grip_entry("FL", ["kneel"])])
            _, errs = build(roots[pre], roots[cur], old, bid)
        assert errs and any(want in e for e in errs), (name, errs)
