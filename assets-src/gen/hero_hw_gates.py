"""Pass HW-S (sword hold, WP4; design 2026-12-13 section 6 with the WP4 amendments): the mechanical gates G1-G15.

  python3 -I -B assets-src/gen/hero_hw_gates.py check [--root R] [--records DIR] [--tables DIR] [--classes a,b]
                                                      [--only G2,G6] [--json FILE] [--md FILE] [--pre DIR]
                                                      [--engine FILE] [--sprites DIR] [--today] [--weapons a,b]
                                                      [--group G]
  python3 -I -B assets-src/gen/hero_hw_gates.py selftest

`check` judges every class with a hold table under --tables (default: this checkout's assets-src/gen/hero_hw_hold) x
every sword and katana art shape the class can equip x every in-scope frame, and prints per gate its failures: class,
frame, shape, the measured value and the limit. Exit 1 on any failure. With no table it passes and says "0 tables".
Every placement is computed by the checkout's own twin (hero_hw_poses.HoldAtlas), so the gates judge what is drawn.

  G1 record     every hold frame has a current grip record (hero_hw_grip.py check; a stale row or record fails)
  G2 hilt       the grip point inside the fist box, near its centre, on hand px; a hidden hand's weapon on `back`
  G3 wrist      the blade not folded back over the forearm
  G4 intent     the angle inside the frame's window, the strike on the line of the sword arm, or a `lock` with a `why`
  G5 continuity the steps between neighbours in playback, the opening step, the grip's offset in the fist. A step of
                a `lock` row is report-only (ruling R14): listed for the blind judges, never a failure
  G6 visible    enough of the blade shows, in one stretch; the handle under the fist. In front "the guard shows" is
                report-only (ruling R2): measured and listed per gate as `reports`, never a failure
  G7 ground     no shape more than 2 px under the ground line; the kneel's tip near it; the ground rule a no-op
  G8 mask       the over cell: the fist's own px, inside its box, one piece (ruling R11: the cutter keeps the
                piece on the fist centre), mostly hand colour, at most 121 px (ruling R3); none on `back`. A
                `two_hand` row (ruling R17) counts each of its two fists as a piece of that size
  G9 layer      the layer is the weapon hand's, or a stated exception; one weapon hand a frame
  G10 parity    the twin places every shape at the row; the over cell is the cut. The runtime's side is
                tests/data/hwBladeGates.test.ts, which compares HeroWeaponView with `cases` of --json
  G11 others    --pre DIR: nothing outside the hold tables differs from the pre-change snapshot, and a `keep` row
                differs only inside its fist box grown 1 px and the old fist patch's box (ruling R12) (the scratch
                snapshot engine, --engine, default DIR/../tools/snapshot_diff.py; --sprites DIR passes a scratch
                atlas build to it). Skipped without --pre. A frame without a hold row (ruling R16: it stayed
                infeasible) is "outside the hold tables": it must be drawn exactly as in the snapshot.
                Ruling R4: a hold row is one placement for every art shape and animation, so a `keep` row is judged
                on its reference tile (the class's longest blade, the frame's own animation); where another shape
                or animation drew the frame differently before, the difference is allowed and listed. A frame a
                native patch redrew (a manifest batch of recipe hero_hw_patch.yaml) is allowed and listed too;
                a grip outside the hold tables that moved on such a frame is listed apart (`patch grip`, ruling R22)
  G12 manifest  hero_hw_frames.py check passes
  G13 redraw    every native patch of hero_hw_patch.yaml stays in its region, in the class's colours, and keeps the
                figure's box (ruling R20: an erased stub may move a side 8 px inward), foot row and eyes
                (hero_hw_patch.py check); "no patches" without a patch layer
  G14 rebuild   hero_hw_blade_hold.py check: every table rebuilds byte for byte
  G15 depth     the sword starts at the hand: it shows from the fist outward and does not pass behind a limb and out
                (a `two_hand` row, ruling R17: from the outer fist outward; its second fist may cover the weapon)
The rules of one placement (G2, G3, G4's arm, G6, G7, G15) and of a sequence (G4's window, G5) are the functions the
solver refuses a candidate with (hero_hw_gates_rules, hero_hw_gates_blade, hero_hw_solve_intent); their thresholds are
hero_hw_intent.yaml `limits`. The other modules: hero_hw_gates_data (reads a checkout), _table (one class), _ext (G1,
G11-G14), _report (the output), _selftest.

  --root R       the checkout whose atlases, data and twins are read (default: this one)
  --records DIR  the grip records (default: R/assets-src/gen/hero_hw_grip)
  --only         judge these gates only
  --json / --md  the full result (every failure; `cases` for the runtime parity test) / a summary a person reads
  --today        judge the placements the checkout draws NOW, with no hold table (a baseline; G2-G7 and G15), for
                 --classes (default: every class with a record); --weapons a,b: these weapons instead of every
                 equippable art shape
  --group G      (HW-F, hero_hw_solve_groups.py) judge hold group G (haft, staff ...; default `sword`): its intent
                 table hero_hw_intent_<G>.yaml, its families' art shapes, its handling model's rules (G2-G8 and G15
                 read per group: hero_hw_gates_haft, hero_hw_gates_pole), its tables under --tables (default: this
                 checkout's assets-src/gen/hero_hw_hold/<G>). G1, G9 and G12-G13 are the same for every group; G11
                 needs a snapshot taken before the group opted in; G14 rebuilds the group's tables
`selftest` seeds one failure a gate on a synthetic hero and proves each is caught (hero_hw_gates_selftest, _wp5b,
_fix1b; HW-F: _groups, a seeded failure a new rule of the haft and pole models).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OWN = ("hero_hw_gates_table", "hero_hw_gates_data", "hero_hw_gates_ext", "hero_hw_gates_report", "hero_hw_gates_selftest",
       "hero_hw_gates_selftest_wp5b", "hero_hw_gates_selftest_fix1b", "hero_hw_gates_selftest_groups")
GATES = {"G1": "record", "G2": "hilt in fist", "G3": "wrist", "G4": "intent", "G5": "continuity", "G6": "visible",
         "G7": "ground", "G8": "mask", "G9": "layer", "G10": "parity", "G11": "others", "G12": "manifest",
         "G13": "redraw", "G14": "rebuild", "G15": "depth"}


def bind(root: Path):
    """`gen` as the package of checkout `root`, with the solver's and the gates' modules of THIS checkout loaded
    into it (hero_hw_blade_hold.bind) and this directory on its path (the grip record tool's modules, for a root
    that has none)."""
    spec = importlib.util.spec_from_file_location("hero_hw_blade_hold", HERE / "hero_hw_blade_hold.py")
    hold = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hold)
    if root.resolve() != REPO.resolve():
        sys.dont_write_bytecode = True                  # another checkout is read-only
    gen = hold.bind(root, OWN)
    if str(HERE) not in gen.__path__:
        gen.__path__.append(str(HERE))
    return gen


def _opt(argv: list[str], name: str, default: str | None = None) -> str | None:
    return argv[argv.index(name) + 1] if name in argv else default


def check(argv: list[str]) -> int:
    root = Path(_opt(argv, "--root", str(REPO))).resolve()
    records = Path(_opt(argv, "--records", str(root / "assets-src" / "gen" / "hero_hw_grip")))
    group = _opt(argv, "--group")
    today = "--today" in argv
    split = lambda v: v.split(",") if v else None       # noqa: E731
    only = split(_opt(argv, "--only"))
    bad = [g for g in only or [] if g not in GATES]
    if bad:
        print(f"hero_hw_gates check: unknown gate(s) {bad}")
        return 2
    gen = bind(root)
    GD, GT, GX, GP = gen.hero_hw_gates_data, gen.hero_hw_gates_table, gen.hero_hw_gates_ext, gen.hero_hw_gates_report
    SG = gen.hero_hw_solve_groups
    group = None if group == SG.BASE else group         # HW-F: the hold group judged (None: the sword tables)
    tables = Path(_opt(argv, "--tables", str(SG.tables_dir(HERE / "hero_hw_hold", group))))
    sprites = _opt(argv, "--sprites")
    if sprites:                                         # a scratch atlas build: the twins read it from here
        importlib.import_module("gen.hero_hw_review").SPR = Path(sprites).resolve()
    intent = SG.load(group)
    cs, notes, at = GD.load(gen, root, intent, records, tables, split(_opt(argv, "--classes")),
                            split(_opt(argv, "--weapons")), today)
    names = [g for g in GATES if (only is None or g in only) and (not today or g in GT.TODAY_GATES)]
    res = {g: {"name": GATES[g], "checks": 0, "fails": [], "reports": [], "note": ""} for g in names}

    def put(gate: str, got: tuple) -> None:
        """(checks, fails, note[, reports]): `reports` are measured and listed, never failures (R2, R4)."""
        res[gate]["checks"] += got[0]
        res[gate]["fails"] += got[1]
        res[gate]["note"] = got[2]
        res[gate]["reports"] += got[3] if len(got) > 3 else []

    for c in cs:
        for g, r in GT.judge(intent, c).items():
            if g in res:
                put(g, (r["checks"], r["fails"], "", r["reports"]))
    if "G1" in res:
        import gen.hero_hw_grip_check as GC
        lines, files, _n = GC.check(root, records) if cs else ([], 0, 0)
        put("G1", GX.record(lines, files, cs))
    if "G11" in res:
        pre = _opt(argv, "--pre")
        if pre and cs:
            engine = _opt(argv, "--engine")
            put("G11", GX.others(GX.run_snapshot(root, Path(pre), Path(engine) if engine else None,
                                                 Path(sprites) if sprites else None), cs, GX.patched(root)))
        else:
            res["G11"]["note"] = "skipped: no --pre snapshot" if cs else "0 tables"
    if "G12" in res:
        put("G12", GX.manifest(*GX.run([str(root / "assets-src" / "gen" / "hero_hw_frames.py"), "check"])))
    if "G13" in res:
        put("G13", GX.redraw(root))
    if "G14" in res:
        put("G14", GX.rebuild(*GX.run([str(HERE / "hero_hw_blade_hold.py"), "check", "--root", str(root), "--records",
                                       str(records), "--tables", str(tables), "--group", group or SG.BASE])))
    head = {"root": str(root), "records": str(records), "tables": None if today else str(tables), **({"group": group} if group else {}),
            "mode": "today" if today else "table", "classes": [c["cls"] for c in cs], "notes": notes,
            "shapes": {c["cls"]: [s["id"] for s in c["data"]["ctx"]["shapes"]] for c in cs},
            "band": {c["cls"]: c["band"] for c in cs}}
    print(GP.text(head, res))
    if "--json" in argv:
        GP.write_json(Path(_opt(argv, "--json")), head, res, [] if today else GD.cases(gen, at, cs))
    if "--md" in argv:
        Path(_opt(argv, "--md")).write_text(GP.markdown(head, res))
    n = sum(len(r["fails"]) for r in res.values())
    what = f"{len(cs)} class(es), today's placements" if today else f"{len(cs)} tables in {tables}"
    what += f", hold group {group}" if group else ""
    print(f"hero_hw_gates check: {'OK' if not n else 'FAILED'} ({what}; {', '.join(res)}: {n} failure(s))")
    return 1 if n else 0


def selftest() -> int:
    gen = bind(REPO)
    fails = gen.hero_hw_gates_selftest.run() + gen.hero_hw_gates_selftest_wp5b.run()     # WP5b: R11, R12, R14, R16
    fails += gen.hero_hw_gates_selftest_fix1b.run()     # FIX1b: R17 (a two-hand row), R22 (a patched frame's grips)
    fails += gen.hero_hw_gates_selftest_groups.run()    # HW-F: a seeded failure a new rule of the haft and pole models
    print("\n".join(fails) or "hero_hw_gates selftest: OK")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else None
    if cmd == "check":
        return check(argv[1:])
    if cmd == "selftest":
        return selftest()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
