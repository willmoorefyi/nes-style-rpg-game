"""The selftest of hero_hw_newfix.py's `record`, end to end on a scratch pack (the third part of the fix selftest;
hero_hw_newfix_selftest.py holds `rows` and `sheets`, which build their fix rows themselves and so never ran the
recorder: `record` once crashed on a helper that had moved to another module, and both passed).

`recorded`: a synthetic two-figure fix of the legionnaire's sheet D (CHANT_B and OFFHAND, their own cells, as `sheets`
makes it) is laid out as a fix pack (out/<stem>.png, -bare, -rod_pole and layout_<stem>.json) in a temporary
directory and recorded twice with `record` itself. The recorder is pointed at a scratch root for the run (a copy of
hero_hw.yaml and an empty user_art/<class>/hw/ in the same temporary directory; the modules' paths are put back
after), so the repo's recipe and renders are never written: that is checked too. Checked: `record` does not raise; the
three renders are filed under the scratch root with the pack's bytes; the scratch recipe is the real one plus one fix
on sheet D's row, with the files' own sha256 (hashed here, not by the recorder's helper), the fix sheet's layout and
model heights, and no problem `expand` would refuse; a second `record` of the same stem replaces the fix.
"""
from __future__ import annotations

import copy
import json
import shutil
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLS = "legionnaire"
SHEET, NAME, KEYS = "D", "selftest", ["CHANT_B", "OFFHAND"]


def _tree(root: Path) -> dict[str, tuple[int, int]]:
    return {str(p.relative_to(root)): (p.stat().st_size, p.stat().st_mtime_ns) for p in sorted(root.rglob("*")) if p.is_file()}


def _pack(row: dict, pack: Path, stem: str) -> dict:
    """The fix pack of a synthetic fix of `row` (its KEYS' own cells) under `pack`; returns the synthetic fix."""
    from gen import hero_hw_newfix_selftest as S
    (pack / "out").mkdir(parents=True)
    fix = S.synth(row, [(k, k) for k in KEYS], pack / "out", stem)
    lay = fix["layout"]
    groups = sorted(fix["rods"])
    (pack / f"layout_{stem}.json").write_text(json.dumps({
        **{k: v for k, v in lay.items() if k != "model_heights"}, "heights": lay["model_heights"],
        "newclass": {"figures": {k: {"rod": "sword", "copies": groups} for k in KEYS}}}))
    return fix


def recorded() -> list[str]:
    import yaml
    from gen import hero_hw as H
    from gen import hero_hw_newfix as NX
    from gen import hero_hw_newfix_selftest as S
    bad = []
    stem = f"{SHEET}-fix_{NAME}"
    real = H.RECIPES
    art = HERE / "user_art" / CLS / "hw"
    before = (real.read_bytes(), _tree(art))
    rec0 = copy.deepcopy(H.recipes()[CLS])
    row0 = next(r for r in rec0["renders"] if r.get("sheet") == SHEET)
    with tempfile.TemporaryDirectory() as td:
        root, pack = Path(td) / "root", Path(td) / "pack"
        (root / "user_art" / CLS / "hw").mkdir(parents=True)
        shutil.copyfile(real, root / real.name)
        fix = _pack(row0, pack, stem)
        keep = (NX.HERE, H.RECIPES)
        NX.HERE, H.RECIPES = root, root / real.name          # the recorder's root, for this run only
        try:
            for turn in ("record", "record again"):
                try:
                    NX.record(CLS, pack, stem)
                except (Exception, SystemExit) as e:          # noqa: BLE001  (any failure of `record` is the finding)
                    return [f"{turn}: `record` failed on a scratch fix pack: {type(e).__name__}: {e}"]
            got = H.recipes()
        finally:
            NX.HERE, H.RECIPES = keep
        if (real.read_bytes(), _tree(art)) != before:
            return ["record: the selftest wrote to the repo's hero_hw.yaml or user_art (it must only write its scratch root)"]
        rel = f"user_art/{CLS}/hw/hw-{CLS}-{row0['job']}-fix_{NAME}"
        filed = {s: root / f"{rel}{s}.png" for s in ("", "-bare", *(f"-rod_{g}" for g in fix["rods"]))}
        src = {"": fix, "-bare": fix["bare"], **{f"-rod_{g}": o for g, o in fix["rods"].items()}}
        lost = [s for s, p in filed.items() if not p.exists() or p.read_bytes() != Path(src[s]["file"]).read_bytes()]
        if lost:
            return [f"record: the pack's renders are filed under user_art/{CLS}/hw/ ({lost} missing or different)"]
        row = next(r for r in got[CLS]["renders"] if r.get("sheet") == SHEET)
        mine = [f for f in row.get("fixes") or [] if f["file"] == f"{rel}.png"]
        if len(mine) != 1 or [f for f in row["fixes"] if f not in mine] != (row0.get("fixes") or []):
            return [f"record: one fix is added to sheet {SHEET}'s row, after the row's own, and replaced when recorded again ({len(mine)})"]
        e = mine[0]
        row["fixes"] = [f for f in row["fixes"] if f is not e]
        if not row["fixes"]:
            del row["fixes"]
        if got != {**H.recipes(), CLS: rec0}:
            bad.append("record: only the sheet's `fixes` change: its own row, the other rows and the other classes stay")
        want = {s: {"file": f"{rel}{s}.png", "sha256": S._sha(p)} for s, p in filed.items()}
        have = {"": e, "-bare": e["bare"], **{f"-rod_{g}": o for g, o in (e.get("rods") or {}).items()}}
        diff = [s for s in want if s not in have or any(have[s].get(k) != v for k, v in want[s].items())]
        if diff or set(have) != set(want):
            bad.append(f"record: each filed render is named with its own sha256 ({diff or sorted(set(have) ^ set(want))})")
        lay = fix["layout"]
        if e["keys"] != KEYS or any(e["layout"].get(k) != lay[k] for k in ("canvas", "keys", "scale", "boxes", "model_heights")) \
                or e.get("key_copies") != {k: sorted(fix["rods"]) for k in KEYS}:
            bad.append(f"record: the fix row holds the pack's keys, layout, model heights and copies ({e['keys']}, {e['layout']})")
        if NX.problems(row0, e):
            bad.append(f"record: the recorded fix is one `expand` takes ({NX.problems(row0, e)})")
    return bad
