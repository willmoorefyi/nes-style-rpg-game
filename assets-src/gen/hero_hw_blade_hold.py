"""Pass HW-S (sword hold, WP3; design 2026-12-13 section 3 and gate G14): the hold table tool.

  python3 -I -B assets-src/gen/hero_hw_blade_hold.py solve --out DIR [--root R] [--records DIR] [--locks DIR]
                                                           [--classes a,b] [--report FILE] [--group G]
  python3 -I -B assets-src/gen/hero_hw_blade_hold.py check [--root R] [--records DIR] [--tables DIR] [--group G]
  python3 -I -B assets-src/gen/hero_hw_blade_hold.py selftest

(The design calls this tool `hero_hw_hold.py`; that name is the idle hold's twin, D-HW34, so this file is
`hero_hw_blade_hold.py`. The tables' directory is the design's: assets-src/gen/hero_hw_hold/.)

`solve` writes DIR/<class>.json, the sword and katana hold table of each class (per frame {x, y, a, z, over, keep,
body, why?, lock?}: the grip point in cell native px, the hold index, the layer, the fist mask drawn over the weapon,
"this is a placement drawn today", the frame's body digest), and DIR/report.md + report.json (--report FILE moves the
.md). It keeps today's placement wherever it meets the hard limits and re-solves the rest from the grip records and
the intent table (hero_hw_intent.yaml); a `lock: true` row of DIR's own table (or --locks DIR's) is left as it is.
A frame with no record, or drawn today in the fist the record gives the other hand, gets no row and is listed in the
report (hero_hw_solve_inputs: `skipped`); the game draws it as today.
WP5b (rulings R14 to R16, hero_hw_solve_rows.py): a frame whose pick breaks only continuity with a neighbour is
written as a lock row `by: solver`; such a row is the solver's own output, so it is NOT read back as a lock (it is
derived again at every solve and by `check`; a hand-set lock has no `by` and is kept). A row may say `loose_hand`.
A frame that stays infeasible gets no row either (today's placement stands) and is listed with the skipped ones.
  --root R       the checkout whose atlases, data and twins are read (default: this one)
  --records DIR  the grip records (default: R/assets-src/gen/hero_hw_grip)
`check` (G14) rebuilds every committed table of --tables (default: this checkout's assets-src/gen/hero_hw_hold) from
the records, the intent table and its own lock rows and compares it byte for byte; with no table it passes and says
"0 tables". `selftest` runs the synthetic cases (hero_hw_solve_selftest, _wp5, _wp5b and, fix round 1, _fix1: the
`defend` guard rule and a hand-set lock row on another layer than its hand's; HW-F: _groups, _staff). Exit 1 on a failure.
HW-F (the weapon families, hero_hw_solve_groups.py): `--group G` solves or checks the hold group G (haft, staff ...;
default `sword`, the tables above) with its own intent table hero_hw_intent_<G>.yaml; its tables are DIR/<class>.json
of the --out / --tables given, and live in assets-src/gen/hero_hw_hold/<G>/. A class that can equip no weapon of the
group has no table. `check` without --group walks the sword tables and then every group with a table directory
(--tables is then the hold directory itself). A group whose intent table says `stub: true` is not solved.
A hand-set lock row may say `two_hand: true` (fix round 1b, ruling R17: two fists stacked on the hilt, the second
fist an `over_extra` rect of the grip record; gates G8 and G15 read it, hero_hw_gates_blade.two_hand).

REBUILD ORDER when hero art changes under a hold table (a native patch, a redraw; fix round 1b ran it for 59 patches).
A hold row and a grip record carry their frame's `body` digest, so the atlas build, `hero_hw.py approve` (its weapon
gate builds the atlas) and the solver all refuse a re-drawn frame until its record and row are made again. In order:
  1. set the changed classes' tables aside (move assets-src/gen/hero_hw_hold/<cls>.json out of the repo; keep them:
     step 5 needs their hand-set lock rows) and keep a copy of the atlas, the approved sheets and the grip records
     (the manifest's --pre-root, and step 4 compares with them);
  2. `hero_hw.py approve <cls>` for each changed class (never `record`), then `build_assets.py battle_ai`: the atlas
     now has the new art and no `bladeHold` for those classes;
  3. the frame manifest: a batch in hero_hw_frames.json that names exactly the changed keys (`patches` with each
     file's sha256), then `hero_hw_frames.py write --batch ID --pre-root <the copy>` adds the frames derived from them;
  4. the grip records: `hero_hw_grip.py propose` on the new art, then only the frames whose body changed take the new
     candidates, under the box numbers the labellers answered (each old box mapped to the nearest new one; list any
     chosen box that moved over 1 px or has no counterpart, for a person), and `hero_hw_grip.py apply` with the same
     answer files. `apply` drops a re-drawn frame's `over_extra`: put it back by hand after looking at the frame;
  5. put the tables back. A hand-set lock row is never rewritten by the solver: where its frame was re-drawn, look
     at it, move it if the fist moved, and set its `body` to the record's; then `solve --out assets-src/gen/hero_hw_hold`;
  6. `build_assets.py battle_ai` again (the hold and the over band), then `hero_hw_gates.py check --pre DIR`, the
     weapon lint and the hw tests. Gate G11 lists the patched frames and, per ruling R22, every moved grip on them.
Fix round 2 ran it for 8 patches and adds: a `derived: true` patch (hero_hw_patch.py: a bridge or drop, painted by
the atlas build after the warp) needs no `approve` in step 2, only the atlas build; a re-solve can move an unpatched
neighbour of a new lock row or a row whose fist centre moved under a patch (compare the tables with the copies of
step 1 and look at every changed row; pin a placement the judges passed with a hand-set lock row and its `why`).
Fix round 3 ran it for 4 patches and adds: a key that already has a patch takes no second row (one file a key, one
region of at most 24 x 24 px): the file is revised, its row lists the old sha256 under `was` and the new batch pins
the new one. A hand-set lock row whose grip is up to `fist.reach` px off the fist centre (to show a guard past the
fist) makes the solver shift its neighbours by the same offset: pin each neighbour the judges passed, as above.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
TABLES = HERE / "hero_hw_hold"
# the solver's own modules, in import order (WP4: with the rules it shares with the gates, hero_hw_gates_blade / _rules)
# HW-F: with the hold groups (hero_hw_solve_groups, _today) and one rule module a handling model (hero_hw_gates_haft ...)
OWN = ("hero_hw_solve", "hero_hw_solve_today", "hero_hw_gates_blade", "hero_hw_gates_rules", "hero_hw_gates_haft",
       "hero_hw_gates_pole", "hero_hw_gates_named", "hero_hw_solve_intent", "hero_hw_solve_groups", "hero_hw_solve_limits",
       "hero_hw_solve_rows", "hero_hw_solve_layer", "hero_hw_solve_class", "hero_hw_solve_records", "hero_hw_solve_inputs",
       "hero_hw_solve_report", "hero_hw_solve_selftest", "hero_hw_solve_selftest_wp5", "hero_hw_solve_selftest_wp5b",
       "hero_hw_solve_selftest_fix1", "hero_hw_solve_selftest_groups", "hero_hw_solve_selftest_staff")


def bind(root: Path, more: tuple[str, ...] = ()):
    """Make `gen` the package of checkout `root` and load the solver's modules from THIS checkout into it.
    The repo's twins (hero_hw_poses.HoldAtlas and what it imports) find their atlas and data files beside their own
    file, so reading another checkout means importing that checkout's twins; the solver's code must still be this
    file's neighbours, whatever `root` holds under the same names. `more`: further modules of this checkout to load
    the same way, after the solver's (the gates tool's). Returns the `gen` package."""
    sys.path.insert(0, str(root / "assets-src"))
    import gen
    if str(HERE) not in gen.__path__:           # WP5b: the solver reads the mask cutter (hero_hw_blade.fist_piece,
        gen.__path__.append(str(HERE))          # ruling R11); a root without that twin takes this checkout's
    for name in OWN + tuple(more):
        spec = importlib.util.spec_from_file_location(f"gen.{name}", HERE / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[f"gen.{name}"] = mod
        setattr(gen, name, mod)
        spec.loader.exec_module(mod)
    return gen


def _opt(argv: list[str], name: str, default: str | None = None) -> str | None:
    return argv[argv.index(name) + 1] if name in argv else default


def _locks(directory: Path | None, cls: str) -> dict | None:
    """The rows of the class's existing table that the solver may read back as locks: every row but those it wrote
    itself as ruling R14's lock rows (`by: solver`), which are derived again."""
    p = directory / f"{cls}.json" if directory else None
    if not (p and p.exists()):
        return None
    return {n: r for n, r in json.loads(p.read_text())["frames"].items() if r.get("by") != "solver"}


def build(gen, root: Path, records_dir: Path, locks_dir: Path | None, classes: list[str] | None,
          group: str | None = None) -> tuple[dict[str, str], dict[str, dict], list[str]]:
    """({cls: table text}, {cls: result}, faults) of the named classes (default: every class with a record).
    HW-F: of hold group `group` (None: the sword tables); a class that equips none of its weapons is left out."""
    intent = gen.hero_hw_solve_groups.load(group)
    if intent.get("stub"):
        return {}, {}, [f"hold group {group}: its intent table is a stub (parameters only; fill its rules, drop `stub`)"]
    inp = gen.hero_hw_solve_inputs.Inputs(root).use(intent)
    # a group's table header: what hero_hw_blade.sheet_hold copies into the sheet's `bladeHold.groups` entry
    head = None if "group" not in intent else {"group": intent["group"], **{k: v for k, v in (
        ("mid", (intent.get("grip") or {}).get("mid")), ("minHead", (intent.get("plant") or {}).get("minHead"))) if v is not None}}
    tables, results, faults = {}, {}, []
    for cls in classes or inp.classes():
        records = gen.hero_hw_solve_inputs.load_records(records_dir, cls)
        if records is None:
            if classes:
                faults.append(f"{cls}: no grip record in {records_dir}")
            continue
        if head and not inp.shapes(cls, intent["families"]):
            continue                                    # HW-F: the class equips no weapon of the group: no table
        data, bad = inp.class_data(cls, intent, records, _locks(locks_dir, cls))
        faults += bad
        if bad:
            continue
        res = gen.hero_hw_solve_class.solve_class(intent, data)
        res["skipped"] = dict(data.get("skipped", {}))  # WP5: frames with no row (no record; held in the other hand)
        for name in [n for n, r in res["rows"].items() if r.get("skip")]:     # WP5: pinned for its neighbours only
            row = res["rows"].pop(name)
            note = res["frames"].get(name)              # (an alias of a skipped frame has a row but no note)
            if note is None:
                res["skipped"][name] = f"an alias of {data['aliases'][name]['of']}, which has no row"
            elif note["status"] == "infeasible":        # WP5b, R16: today's placement stands, so no row
                res["skipped"][name] = row["skip"]
                note["new"] = None
            else:
                note.update(status="skipped", new=None)
        for name, note in res["frames"].items():        # (infeasible with no weapon drawn today: never had a row)
            if note["status"] == "infeasible" and name not in res["skipped"]:
                res["skipped"][name] = f"R16: no hold row ({note['why']})"
        res["aliases"] = gen.hero_hw_solve_report.alias_notes(data, res["rows"])
        res["sources"] = {}
        for fr in data["frames"].values():
            res["sources"][fr["source"] or "?"] = res["sources"].get(fr["source"] or "?", 0) + 1
        tables[cls] = gen.hero_hw_solve_report.table_text(cls, intent["families"], res["rows"], inp.at.entry(cls)["poses"], head)
        results[cls] = res
    return tables, results, faults


def solve(argv: list[str]) -> int:
    if "--out" not in argv:
        print(__doc__)
        return 2
    root = Path(_opt(argv, "--root", str(REPO))).resolve()
    out = Path(_opt(argv, "--out"))
    records = Path(_opt(argv, "--records", str(root / "assets-src" / "gen" / "hero_hw_grip")))
    classes = _opt(argv, "--classes")
    gen = bind(root)
    group = _opt(argv, "--group")
    tables, results, faults = build(gen, root, records, Path(_opt(argv, "--locks", str(out))),
                                    classes.split(",") if classes else None, group)
    for f in faults:
        print(f"hero_hw_blade_hold solve: {f}")
    if faults:
        return 1
    out.mkdir(parents=True, exist_ok=True)
    for cls, text in tables.items():
        (out / f"{cls}.json").write_text(text)
    rep = gen.hero_hw_solve_report
    head = [f"Root: `{root}`", f"Records: `{records}`", f"Classes: {len(tables)}"] + ([f"Hold group: `{group}`"] if group else [])
    Path(_opt(argv, "--report", str(out / "report.md"))).write_text(rep.markdown(results, head))
    (out / "report.json").write_text(json.dumps(rep.summary(results), indent=1, sort_keys=True) + "\n")
    for cls, c in rep.summary(results)["classes"].items():
        print(f"{cls}: " + ", ".join(f"{k} {n}" for k, n in c["counts"].items()) + f"; {len(c['changed'])} changed"
              + (f"; {len(c['skipped'])} skipped (no row)" if c["skipped"] else ""))
    print(f"hero_hw_blade_hold solve: OK ({len(tables)} tables in {out})")
    return 0


def _check(gen, root: Path, records: Path, tables_dir: Path, group: str | None) -> int:
    """G14 of one hold group's tables under `tables_dir` (None: the sword tables). Prints its line(s); 1 on a fault."""
    of = f" of hold group {group}" if group else ""
    have = sorted(p.stem for p in tables_dir.glob("*.json") if p.name != "report.json") if tables_dir.is_dir() else []
    if not have:
        print(f"hero_hw_blade_hold check: OK (0 tables{of} in {tables_dir}: nothing to rebuild)")
        return 0
    tables, _results, faults = build(gen, root, records, tables_dir, have, group)
    for cls in have:
        if cls in tables and tables[cls] != (tables_dir / f"{cls}.json").read_text():
            faults.append(f"{cls}: the committed table{of} is not what the records, the intent table and its lock rows give")
        elif cls not in tables and not faults:
            faults.append(f"{cls}: a table{of} of a class the solver gives none")
    for f in faults:
        print(f"hero_hw_blade_hold check: {f}")
    if not faults:
        print(f"hero_hw_blade_hold check: OK ({len(have)} tables{of} rebuilt byte for byte)")
    return 1 if faults else 0


def check(argv: list[str]) -> int:
    root = Path(_opt(argv, "--root", str(REPO))).resolve()
    tables_dir = Path(_opt(argv, "--tables", str(TABLES)))
    records = Path(_opt(argv, "--records", str(root / "assets-src" / "gen" / "hero_hw_grip")))
    gen = bind(root)
    SG = gen.hero_hw_solve_groups
    if "--group" in argv:                               # one group: --tables is that group's own directory
        group = _opt(argv, "--group")
        return _check(gen, root, records, tables_dir, None if group == SG.BASE else group)
    # every group: the sword tables first (their line is the one the sword pass printed), then each hold group
    # with a table directory under the hold directory
    code = _check(gen, root, records, tables_dir, None)
    for group in SG.names()[1:]:
        if SG.tables_dir(tables_dir, group).is_dir():
            code |= _check(gen, root, records, SG.tables_dir(tables_dir, group), group)
    return code


def selftest() -> int:
    gen = bind(REPO)
    fails = gen.hero_hw_solve_selftest.run() + gen.hero_hw_solve_selftest_wp5.run()     # WP5: skip, today's stands
    # WP5b: rulings R11 (mask piece), R13-R16; FIX1: `defend`'s guard rule, a hand-set lock on another layer
    fails += gen.hero_hw_solve_selftest_wp5b.run() + gen.hero_hw_solve_selftest_fix1.run()
    fails += gen.hero_hw_solve_selftest_groups.run()    # HW-F: the group overlay, the haft and pole rules, `plant`
    fails += gen.hero_hw_solve_selftest_staff.run()     # HW-F F4: `frontHold` (R24), the pole's cross, second, side
    print("\n".join(fails) or "hero_hw_blade_hold selftest: OK")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else None
    if cmd in ("solve", "check"):
        return (solve if cmd == "solve" else check)(argv[1:])
    if cmd == "selftest":
        return selftest()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
