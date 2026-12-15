"""Pass HW-S (sword hold, WP4): the gates that read more than one class's table: G1, G11, G12, G13, G14.

Each gate is a pure reader of something another tool produced, plus the call that produces it, so the selftest can
seed a failure without a checkout:

  G1 record    record(lines, classes, cs): the grip record tool's own check (hero_hw_grip_check.check: digests,
               lead left of rear, the weaponHands hand, can_hold, every in-scope frame, the units), the frames the
               solver's reader refuses (a stale one, another hand), the frames it skips as drawn today in the fist
               the record gives the other hand (WP5) and every hold row whose `body` is not the atlas frame's digest
  G11 others   others(diff, cs): the snapshot engine's differences against a pre-change snapshot
               (run_snapshot: `snapshot_diff.py --worktree R --pre DIR --json F`, a scratch tool beside the snapshot).
               A tile that differs must be an opted family's frame with a hold row; on a `keep` row the placement is
               unchanged and the px that differ lie inside the fist box grown 1 px (the mask replaces the old patch).
               Ruling R12 (WP5b): the old patch was cut round the recorded grip and reached past the fist, so the
               allowed region is the union of the fist box grown 1 px and the old patch's box (hero_hw_gates_data
               `old_patch`). The engine gives the box of the px that differ, not the px, so the test is that box
               inside the box of the union (the px that differ are old patch px or new mask px: all in the union).
               Ruling R4 (2026-12-13): a hold row is ONE placement for every art shape and every animation that
               shows the frame, so `keep` is judged on the frame's reference tile only (the shape of the class's
               longest blade, in the frame's own animation: idle for `ready`). Where another shape (the ground rule)
               or another animation (monk and master `ready`: back in the walk, front in idle) drew the frame
               differently before, the difference is allowed and listed (`reports`, clause `shape` / `animation`).
               A frame a native patch redrew (`patched`: the manifest's hero_hw_patch.yaml batches; G12 and G13 hold
               it) differs in every family: allowed and listed (clause `patch`). Ruling R22 (fix round 1b): where
               the patch also moved the recorded grip of a family outside the hold tables (the stub the grip sat on
               was erased, so the hand fit found the fist), the placement's move is listed apart, old -> new
               (clause `patch grip`), for a person to check against the erased stub; on any other frame a moved
               grip fails as before (clause `other`).
               HW-F (the weapon families): a sheet may hold one table a hold group, each judged by its own run of
               the gates against ONE snapshot taken before the newest group opted in. A tile of a family another
               built group of the sheet holds, on a frame with a row in that group's table (`group_rows`), is that
               group's run's to judge: listed here (clause `group`), never failed; a frame without such a row still
               fails `other`. A solver-written `two_hand` keep row (the pole through two fists) may also differ
               inside its second fist's `over_extra` rect (the mask now drawn over the weapon there)
  G12 manifest manifest(code, out): `hero_hw_frames.py check` of the checkout passes
  G13 redraw   redraw(root): "no patches" without a patch layer (design section 5: hero_hw_patch.yaml); with one
               (WP8a), the parts of the rejection list that apply to a local patch, run on the approved sheets by
               the checkout's own gen/hero_hw_patch.py `check` (its docstring lists the clauses: sha, alpha, region,
               inside, outside, applied, size, colour, box, foot, eyes, recipe)
  G14 rebuild  rebuild(code, out): `hero_hw_blade_hold.py check` rebuilds every table byte for byte
Every function returns (checks, [fail dicts], note); `others` adds its [report dicts] (allowed, listed).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

PLACED = ("index", "x", "y", "z")           # the snapshot's placement fields a `keep` row must not change
ROW_ANIM = {"core": "attack_core"}          # the snapshot's sheet rows that are not named as their animation
PATCH_RECIPE = "hero_hw_patch.yaml"


def _fail(gate: str, cls, frame, clause: str, value, limit, why: str, shape=None) -> dict:
    return {"gate": gate, "cls": cls, "frame": frame, "shape": shape, "clause": clause, "value": value, "limit": limit, "why": why}


def run(args: list[str]) -> tuple[int, str]:
    """(exit code, stdout + stderr) of a Python tool, run as the repo runs its tools (-I -B)."""
    r = subprocess.run([sys.executable, "-I", "-B", *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def record(lines: list[str], files: int, cs: list[dict]) -> tuple[int, list[dict], str]:
    """G1. `lines`: hero_hw_grip_check's failure lines ("<class> <frame>: <why>") of the record directory."""
    names = {c["cls"] for c in cs}
    fails, n = [], 0
    for line in lines:
        head, _, why = line.partition(": ")
        cls, _, frame = head.partition(" ")
        if cls in names or cls.endswith(".json"):
            fails.append(_fail("G1", cls, frame or None, "record", None, None, why))
    for c in cs:
        for f in c["faults"]:                           # hero_hw_solve_inputs.class_data: "<class> <frame>: <why>"
            head, _, why = f.partition(": ")
            fails.append(_fail("G1", c["cls"], head.partition(" ")[2], "reader", None, None, why))
        for name, why in c["data"].get("skipped", {}).items():    # WP5: no hold row; "no record" is the record check's
            if why != "no record":
                fails.append(_fail("G1", c["cls"], name, "other hand", None, None, why + ": no hold row, drawn as today"))
        for name, row in c["rows"].items():
            n += 1
            if c["mode"] == "table" and row.get("body") != c["bodies"].get(name):
                fails.append(_fail("G1", c["cls"], name, "stale", row.get("body"), c["bodies"].get(name),
                                   f"the hold row's body {row.get('body')} is not the atlas frame's {c['bodies'].get(name)}"))
            if name not in c["data"]["frames"] and name not in c["data"].get("aliases", {}):
                fails.append(_fail("G1", c["cls"], name, "scope", None, None, "a hold row of a frame with no usable record"))
    return n, fails, f"{files} record file(s)"


def run_record(gen, root: Path, records: Path) -> tuple[list[str], int]:
    lines, files, _frames = gen.hero_hw_grip_check.check(root, records)
    return lines, files


def patched(root: Path) -> set[tuple[str, str]]:
    """(class, frame) of every frame a native patch changed: the `changed` frames (the patched keys and what is
    derived from them) of the frame manifest's batches of recipe hero_hw_patch.yaml."""
    p = root / "assets-src" / "gen" / "hero_hw_frames.json"
    batches = json.loads(p.read_text()).get("batches", []) if p.exists() else []
    return {(cls, frame) for b in batches if b.get("recipe") == PATCH_RECIPE
            for cls, frames in (b.get("changed") or {}).items() for frame in frames}


def reference(c: dict, d: dict) -> str | None:
    """R4: None when the tile is its frame's reference tile (the shape of the class's longest blade, in the frame's
    own animation), else what it is instead: `shape` or `animation`. A sheet row that is no animation showing the
    frame (the ATB poses; `ready` opening the cast row) draws the frame as its own animation does."""
    shapes = c["data"]["ctx"]["shapes"]
    if c.get("shape_of", {}).get(d["weapon"], shapes[0]["shape"]) != shapes[0]["shape"]:
        return "shape"
    anim = ROW_ANIM.get(d.get("row"), d.get("row"))
    if anim in c.get("shows", {}).get(d["frame"], ()) and anim != c.get("own", {}).get(d["frame"]):
        return "animation"
    return None


def others(diff: dict, cs: list[dict], redrawn: set | frozenset = frozenset()) -> tuple[int, list[dict], str, list[dict]]:
    """G11. `diff`: the snapshot engine's JSON ({tiles, differences: [{class, family, weapon, frame, placement?:
    {field: [old, new]}, tile?: {px, box: [x0, y0, x1, y1] cell px}, what?}]}); `redrawn`: `patched`'s frames."""
    by = {c["cls"]: c for c in cs}
    fails, reports = [], []
    for d in diff["differences"]:
        c = by.get(d["class"])
        row = c["rows"].get(d["frame"]) if c and d["family"] in c["families"] else None
        if c and d["family"] in c["families"] and d.get("row"):     # HW-F: the frame's row inside the tile's animation
            row = c["rows"].get(f"{d['frame']}@{ROW_ANIM.get(d['row'], d['row'])}", row)
        at = dict(cls=d["class"], frame=d["frame"], shape=d["weapon"])
        row_id = f"in the `{d['row']}` row: " if d.get("row") else ""     # the sheet row (the animation) of the tile
        if (d["class"], d["frame"]) in redrawn:
            moved = {k: v for k, v in (d.get("placement") or {}).items() if k in PLACED}
            if moved and row is None:                   # R22: a recorded grip outside the hold tables moved
                reports.append(_fail("G11", clause="patch grip", value=moved, limit="identical", why=row_id + f"{d['family']}: the "
                                     "recorded grip moved with a native patch of the frame (R22: only off an erased stub): "
                                     + ", ".join(f"{k} {v[0]} -> {v[1]}" for k, v in moved.items()), **at))
                continue
            reports.append(_fail("G11", clause="patch", value=d.get("placement") or d.get("tile") or d.get("what"), limit="identical",
                                 why=row_id + f"{d['family']}: the frame's art was changed by a native patch (G12, G13)", **at))
            continue
        theirs = (c or {}).get("group_rows", {}).get(d["family"], ())      # HW-F: another hold group's table of the sheet
        if row is None and (d["frame"] in theirs or f"{d['frame']}@{ROW_ANIM.get(d.get('row'), d.get('row'))}" in theirs):
            reports.append(_fail("G11", clause="group", value=d.get("placement") or d.get("tile") or d.get("what"), limit="identical",
                                 why=row_id + f"{d['family']}: a hold row of another hold group of the sheet (its own check judges it)", **at))
            continue
        if row is None:
            fails.append(_fail("G11", clause="other", value=d.get("placement") or d.get("tile") or d.get("what"), limit="identical",
                               why=row_id + f"{d['family']}: a placement or tile outside the hold tables differs from the snapshot", **at))
            continue
        if not row.get("keep"):
            continue                                    # a solved row: the change is the point
        moved = {k: v for k, v in (d.get("placement") or {}).items() if k in PLACED}
        src = c["data"].get("aliases", {}).get(d["frame"], {}).get("of", d["frame"])
        box = ((c["data"]["frames"].get(src) or {}).get("rec") or {}).get("box")
        tb = (d.get("tile") or {}).get("box")
        ok = box and [box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1]      # the fist box grown 1 px ...
        old = c.get("old_patch", {}).get(d["frame"])
        if ok and old:                                  # ... and, R12, the old fist patch's box: the box of both
            ok = [min(ok[0], old[0]), min(ok[1], old[1]), max(ok[2], old[2]), max(ok[3], old[3])]
        for e in ((c["data"]["frames"].get(src) or {}).get("extra") or []) if ok and row.get("two_hand") else []:
            r = e["rect"]                               # HW-F (R17): a `two_hand` row draws its second fist's rect too
            ok = [min(ok[0], r[0]), min(ok[1], r[1]), max(ok[2], r[2]), max(ok[3], r[3])]
        inside = not tb or bool(ok and row["z"] == "front" and tb[0] >= ok[0] and tb[1] >= ok[1]
                                and tb[2] <= ok[2] and tb[3] <= ok[3])
        other = reference(c, d)
        if other and (moved or not inside):
            # R4: one row a frame; this shape or animation drew the frame differently before: allowed, listed
            reports.append(_fail("G11", clause=other, value=moved or tb, limit="the reference tile's placement",
                                 why=row_id + f"a `keep` row: this {other} drew the frame differently before the hold row"
                                 + ("" if not moved else ": " + ", ".join(f"{k} {v[0]} -> {v[1]}" for k, v in moved.items())), **at))
            continue
        if moved:
            fails.append(_fail("G11", clause="keep", value=moved, limit="unchanged", why=row_id + "a `keep` row's placement differs "
                               "from the snapshot: " + ", ".join(f"{k} {v[0]} -> {v[1]}" for k, v in moved.items()), **at))
        if not inside:
            fails.append(_fail("G11", clause="keep", value=tb, limit=ok or box, why=row_id + f"a `keep` row's tile differs in the px box {tb}, "
                               f"outside its fist box {box} grown 1 px" + (f" and the old fist patch's box {old}" if old else "")
                               + ("" if row["z"] == "front" else " (a back hold draws no mask)"), **at))
    return (diff["tiles"], fails, f"{len(diff['differences'])} tile(s) differ from the snapshot; {len(reports)} allowed "
            "and listed (R4: another shape or animation of a `keep` row; a patched frame; R22: "
            f"{sum(1 for r in reports if r['clause'] == 'patch grip')} of them a moved grip of a patched frame)", reports)


def run_snapshot(root: Path, pre: Path, engine: Path | None, sprites: Path | None) -> dict:
    """The snapshot engine's differences of checkout `root` against the snapshot in `pre`."""
    engine = engine or pre.parent / "tools" / "snapshot_diff.py"
    if not engine.exists():
        raise SystemExit(f"hero_hw_gates: no snapshot engine at {engine} (pass --engine)")
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "diff.json"
        code, text = run([str(engine), "--worktree", str(root), "--pre", str(pre), "--json", str(out)]
                         + (["--sprites", str(sprites)] if sprites else []))
        if not out.exists():
            raise SystemExit(f"hero_hw_gates: the snapshot engine failed (exit {code}):\n{text[-2000:]}")
        return json.loads(out.read_text())


def manifest(code: int, out: str) -> tuple[int, list[dict], str]:
    """G12. (WP2-WP5 write no batch: the hold and the over band are outside the manifest's hashes.)"""
    tail = [ln for ln in out.strip().splitlines() if ln.strip()]
    fails = [] if code == 0 else [_fail("G12", None, None, "check", code, 0, "hero_hw_frames.py check fails: " + " | ".join(tail[-3:]))]
    return 1, fails, f"{sum(1 for ln in tail if ln.startswith('batch '))} batch(es) in the manifest"


def redraw(root: Path) -> tuple[int, list[dict], str]:
    """G13."""
    base = root / "assets-src" / "gen"
    if not (base / "hero_hw_patch.yaml").exists():
        return 0, [], "no patches"
    from gen import hero_hw_patch as HPA                # the checkout's patch layer (WP8a): its rules, its sheets
    return HPA.check(base)


def rebuild(code: int, out: str) -> tuple[int, list[dict], str]:
    """G14."""
    lines = [ln for ln in out.strip().splitlines() if ln.startswith("hero_hw_blade_hold check:")]
    said = lines or [f"hero_hw_blade_hold check: exit {code}: {out[-300:]}"]      # "<tool>: <class>: <why>" a table
    fails = [] if code == 0 else [_fail("G14", ln.split(": ", 2)[1] if ln.count(": ") > 1 else None, None, "rebuild", None,
                                        "byte for byte", ln.split(": ", 1)[1]) for ln in said]
    return max(1, len(lines)), fails, (lines[-1].split(": ", 1)[1] if lines and code == 0 else "the tables do not rebuild")
