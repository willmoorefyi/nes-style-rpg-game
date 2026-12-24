"""Sprite lint: automatic checks for the defects found by eye in redrawn monster sheets (pass MSR, 2026-12-09).

    python3 -I assets-src/gen/sprite_lint.py <id ...> | --all [--atlas JSON] [--json OUT] [--strips DIR]
    python3 -I assets-src/gen/sprite_lint.py --sheet assets-src/gen/approved/<id> [--strips DIR]

Reads the monster atlas (default the working tree's assets/sprites/monsters-ai.json; `--atlas` another copy, e.g. one
exported from git HEAD) or, with `--sheet`, one approved sheet directory (its drawn keys only: monster or hero). Per
sheet and frame it reports flags of four checks (sprite_lint_checks.py): `motion` (a consecutive pair that jumps far
more than the same pair does on other sheets), `side` (a colour, i.e. a prop or arm, that crosses the torso between the
idle and an attack frame: a weapon or shield changing hands), `limbs` (extremities / pieces off from the idle and every
other key) and `strip` (a thin band or specks the idle lacks). Severity `error`, `warn` or `info` (a weak signal, not
counted), or `note`: a known false error or warning of the per-sheet allow list (sprite_lint_allow.py), printed with
its reason and not counted; a sorted table on stdout, `--json` writes {sheet: {frame: [{check, severity, reason, value}]}}, `--strips`
a review PNG per flagged sheet. A sheet directory's id is its `character`, else its path under `approved/`
(`warrior/hw`; strip file `warrior_hw.png`), so several HW directories in one run keep their own results.
Exit 0 always (a lint, not a gate): wire it into an import as a gate by reading the JSON.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:                      # run as a script: make the `gen` package importable
    sys.path.insert(0, str(HERE.parent))
from gen.sprite_lint_allow import apply_allow  # noqa: E402
from gen.sprite_lint_atlas import ATLAS, Atlas, sequences_of  # noqa: E402
from gen.sprite_lint_checks import Sheet, lint  # noqa: E402
from gen.sprite_lint_strips import dir_id, read_sheet_dir, strip_path, unique_id, write_strip  # noqa: E402

QUIET = ("info", "note")           # not counted as a flag: a weak signal, an allowed false error
SKIP = ("idle_", "daze")            # breathing / orbit / daze frames: not part of a checked sequence


def atlas_sheet(atlas: Atlas, sid: str) -> Sheet:
    names = [f for f in atlas.sheets[sid]["frames"] if not f.startswith(SKIP)]
    frames = {f: atlas.frame(sid, f) for f in names}
    return Sheet(sid, frames, atlas.sequences(sid), bool(atlas.sheets[sid].get("floating")))


def dir_sheet(d: Path) -> Sheet:
    sid, frames, floating = read_sheet_dir(d)
    s = Sheet(sid, frames, sequences_of(frames), floating)
    meta = d / "battle.json"
    if meta.exists():                      # pass HW: the measured grips, by the lint's frame names
        import json as _json
        from gen.sprite_lint_strips import HW_FRAME
        m = _json.loads(meta.read_text())
        if m.get("pass") == "HW":
            s.grips = {HW_FRAME.get(k, k): g for k, g in (m.get("grips") or {}).items()}
    return s


def table(results: dict[str, dict[str, list[dict]]]) -> list[str]:
    rows = []
    for sid, frames in results.items():
        for frame, fl in frames.items():
            for f in fl:
                sev = {"error": 0, "warn": 1, "note": 2}.get(f["severity"], 3)
                reason = f["reason"] + (f" [allowed {f['was']}: {f['allowed']}]" if "allowed" in f else "")
                rows.append((sev, sid, frame, f["check"], f["value"], reason))
    rows.sort(key=lambda r: (r[0], r[1], r[3], r[2]))
    out = [f"{'sev':5} {'sheet':18} {'frame':12} {'check':7} {'value':>7}  reason"]
    for sev, sid, frame, check, value, reason in rows:
        out.append(f"{('ERROR', 'warn', 'note', 'info')[sev]:5} {sid:18} {frame:12} {check:7} {value:7.3f}  {reason}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--all", action="store_true", help="every sheet of the atlas")
    ap.add_argument("--atlas", default=str(ATLAS), help="the monster atlas json (its pages beside it)")
    ap.add_argument("--sheet", action="append", default=[], help="an approved sheet directory instead of the atlas")
    ap.add_argument("--json", help="write the flags as JSON")
    ap.add_argument("--strips", help="write a review strip PNG per flagged sheet into this directory")
    a = ap.parse_args(argv)
    t0 = time.time()
    sheets: list[Sheet] = [dir_sheet(Path(d)) for d in a.sheet]
    dir_sheets = list(sheets)
    keys = {id(s): dir_id(Path(d)) for s, d in zip(sheets, a.sheet)}   # the allow list's key: <class>/hw
    if a.ids or a.all:
        atlas = Atlas(a.atlas)
        ids = sorted(atlas.sheets) if a.all else a.ids
        unknown = [i for i in ids if i not in atlas.sheets]
        if unknown:
            raise SystemExit(f"sprite_lint: not in {a.atlas}: {', '.join(unknown)}")
        sheets += [atlas_sheet(atlas, i) for i in ids]
    if not sheets:
        ap.error("name sheet ids, --all or --sheet DIR")
    results: dict[str, dict[str, list[dict]]] = {}
    unused: list[tuple[str, str, str, str]] = []
    for s in sheets:
        s.sid = unique_id(s.sid, results)   # two sheets of one run never share a row, a JSON key or a strip file
        res = lint(s)
        if s in dir_sheets:   # drawn keys only, no in-betweens: a key-to-key jump is expected, the atlas judges motion
            for fl in res.values():
                for f in fl:
                    if f["check"] == "motion" and f["severity"] == "error":
                        f["severity"] = "warn"
        unused += apply_allow(keys.get(id(s), s.sid), res)
        results[s.sid] = res
        if a.strips and any(f["severity"] not in QUIET for fl in res.values() for f in fl):
            shown = {f: [x for x in fl if x["severity"] not in QUIET] for f, fl in res.items()}
            shown = {f: v for f, v in shown.items() if v}
            write_strip(strip_path(Path(a.strips), s.sid), s.sid, s.frames, s.sequences, shown)
    print("\n".join(table(results)))
    for sheet, frame, check, _ in unused:
        print(f"sprite_lint: unused allow row {sheet} {frame} {check} (the flag is gone: drop the row)")
    allowed = sum(f["severity"] == "note" for r in results.values() for fl in r.values() for f in fl)
    flagged = [s for s, r in results.items() if any(f["severity"] not in QUIET for fl in r.values() for f in fl)]
    errors = [s for s, r in results.items() if any(f["severity"] == "error" for fl in r.values() for f in fl)]
    print(f"sprite_lint: {len(sheets)} sheets, {len(flagged)} flagged ({len(errors)} with an error), "
          f"{allowed} allowed, {time.time() - t0:.1f} s")
    if a.json:
        Path(a.json).write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
