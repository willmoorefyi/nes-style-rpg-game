"""Pass RA, first feedback round (docs/REMIX_ATTACK_PLAN.md; the feedback plan's 3.3): one-figure fix renders of a
new class (the recipe form is hero_hw_newclass.py).

A sheet is not rendered again for one or two bad figures. The tools repo's `hw/webui/newclass/fix.py` renders a small
sheet that holds only those keys (one figure, or two side by side), the same three ways as a whole sheet: the rod
drawing, its bare copy and one copy per hold group. The sheet's recipe row then carries

    fixes:
    - keys: [CHANT_B, OFFHAND]            # the keys this render replaces (keys of the row's own layout)
      file: user_art/<class>/hw/hw-<class>-<job>-fix_<name>.png          # the rod drawing
      sha256: ...
      bare: {file: ...-fix_<name>-bare.png, sha256: ...}
      rods: {pole: {file: ...-fix_<name>-rod_pole.png, sha256: ...}}      # one per hold group the keys are copied in
      layout: {canvas, keys, boxes, grips, scale, model_heights}          # the fix sheet's own; scale and heights required
      (optional, as on a render row: marker_tol, rod_angles, key_groups, key_copies, second_rod)

`expand` turns each fix into a render row of its own, job `<job>+fix<NN>`, read after its sheet's (hero_hw.cut: "a key
a later job redrew is read from that job only"), so a fix replaces its keys' body, grips and group rows and nothing
else. What a fix does not do:

- it does not lock: the palette and the hand colours stay the class's (sheet A's); `lock` leaves fixes out;
- it does not size the sheet: its figures are sized against the model's heights as any sheet's keys are (the layout's
  `scale` and `model_heights`: within 6 % of sheet A's size the class's scale stands, hero_hw_newfit.sheet_scale), not
  from the replaced figures' heights (a fixed pose may be a different pose);
- it does not touch the replaced render: the sheet's row and files stay as they are, and a later fix of the same key
  is one more row (the last in the list wins).

A fix row without `key_copies`, `key_groups` or `second_rod` takes its sheet row's, for its own keys; `rod_angles`
(where a rod with no cyan tip was asked to point) is the fix's own or none: the pose may have changed.

  python3 -I assets-src/gen/hero_hw_newfix.py record <class> <pack dir> <stem> [--layout FILE]
        # <stem>: `D-fix_chant_b` reads out/<stem>.png, out/<stem>-bare.png, out/<stem>-rod_<group>.png and
        # layout_<stem>.json (or FILE), and adds the fix to sheet D's row
  python3 -I assets-src/gen/hero_hw_newfix.py selftest      # the legionnaire's sheets with synthetic fixes, and `record`
        # itself on a scratch pack and a scratch copy of the recipe (hero_hw_newfix_recordtest.py) (a minute)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

HERE = Path(__file__).resolve().parent
LAYOUT = ("canvas", "keys", "boxes", "grips", "scale", "model_heights")
MAX_FIGURES = 2
OWN = ("marker_tol", "rod_angles")                 # a fix's own fields, never its sheet row's


def job_of(parent: str, i: int) -> str:
    """The job name of a row's i-th fix (1-based): after its sheet's job and before the next sheet's in job order."""
    return f"{parent}+fix{i:02d}"


def problems(r: dict, f: dict) -> list[str]:
    """What is wrong with fix `f` of render row `r` (empty: a valid fix)."""
    lay = f.get("layout") or {}
    keys = list(f.get("keys") or [])
    bad = [f"no `{x}`" for x in ("keys", "file", "sha256", "bare", "layout") if not f.get(x)]
    bad += [f"layout has no `{x}`" for x in LAYOUT if lay and not lay.get(x)]
    if bad:
        return bad
    if not 1 <= len(keys) <= MAX_FIGURES or len(set(keys)) != len(keys):
        bad.append(f"a fix sheet holds one figure, or two side by side, not {keys}")
    if sorted(lay["keys"]) != sorted(keys):
        bad.append(f"its layout's keys {lay['keys']} are not its keys {keys}")
    bad += [f"{x} is not a key of sheet {r.get('sheet')}" for x in keys if x not in r["layout"]["keys"]]
    bad += [f"layout `{part}` has no {x}" for part in ("boxes", "grips", "model_heights") for x in keys
            if x not in lay[part]]
    bad += [f"`{part}` has no file or sha256" for part, o in [("bare", f["bare"]), *(f.get("rods") or {}).items()]
            if not (isinstance(o, dict) and o.get("file") and o.get("sha256"))]
    return bad


def _row(r: dict, f: dict, i: int) -> dict:
    keys = list(f["layout"]["keys"])

    def mine(name: str):
        if name in f:
            return f[name]
        o = r.get(name)
        return {x: o[x] for x in keys if x in o} if isinstance(o, dict) else None
    kc = mine("key_copies")
    row = {"job": job_of(r["job"], i), "sheet": r.get("sheet"), "fix_of": r["job"], "file": f["file"],
           "sha256": f["sha256"], "tool": r.get("tool"), "marker": "rod",
           "copies": sorted({g for x in keys for g in kc.get(x, [])}) if kc else list(r.get("copies") or []),
           "bare": {**f["bare"], "keys": keys},
           # (`key_scale`, hand-set: a fix figure drawn larger than its sheet's is sized down, as on a D-HW42b layout)
           "layout": {x: f["layout"][x] for x in LAYOUT + ("key_scale",) if x in f["layout"]}}
    row.update({x: f[x] for x in OWN if f.get(x)})
    if f.get("rods"):
        row["rods"] = f["rods"]
    for name in ("key_copies", "key_groups"):
        if mine(name):
            row[name] = mine(name)
    sr = f.get("second_rod") or r.get("second_rod")
    if sr and [x for x in sr["keys"] if x in keys]:      # a dual class: the keys of the fix that hold a second rod
        row["second_rod"] = {**sr, "keys": [x for x in sr["keys"] if x in keys]}
    return row


def expand(cls: str, rec: dict) -> dict:
    """The recipe with every fix as a render row of its own, after its sheet's (which is kept whole, less `fixes`).
    A recipe with no fix is returned as it is."""
    if not any(r.get("fixes") for r in rec.get("renders") or []):
        return rec
    rows = []
    for r in rec["renders"]:
        rows.append({k: v for k, v in r.items() if k != "fixes"})
        for i, f in enumerate(r.get("fixes") or [], 1):
            bad = problems(r, f)
            if bad:
                raise SystemExit(f"{cls}: sheet {r.get('sheet')}, fix {i}: " + "; ".join(bad))
            rows.append(_row(r, f, i))
    return {**rec, "renders": rows}


def fix_entry(lay: dict, put: dict[str, dict]) -> dict:
    """The recipe's fix row from a fix pack's layout and its filed renders ({"", "-bare", "-rod_<group>": {file,
    sha256[, marker_tol]}})."""
    from gen import hero_hw_newcopy as NCP
    extras = {k: v for k, v in NCP.row_extras(lay).items() if v and (k != "key_copies" or any(v.values()))}
    rods = {s[5:]: o for s, o in put.items() if s.startswith("-rod_")}
    return {"keys": list(lay["keys"]), **put[""], "bare": put["-bare"], **({"rods": rods} if rods else {}),
            "layout": {**{k: lay[k] for k in LAYOUT if k in lay}, "grips": NCP.layout_grips(lay),
                       "model_heights": NCP.guide_heights(lay)}, **extras}


def record(cls: str, pack: Path, stem: str, layout: Path | None = None) -> list[str]:
    """File a fix pack's renders under user_art/<class>/hw/ and add the fix to its sheet's recipe row. The sheet's
    own render and row are not touched; a fix of the same name is replaced by the new filing."""
    from PIL import Image
    from gen import hero_hw as H
    from gen import hero_hw_newclass as NC
    from gen import hero_hw_newcopy as NCP
    from gen import monster_sheet_cut as C
    from gen.hero_hw_newrecord import _sha   # the record module holds it since the recorder was split out of hero_hw_newclass
    sheet, _, name = stem.partition("-fix_")
    lay = json.loads((layout or pack / f"layout_{stem}.json").read_text())
    rec = H.recipes().get(cls)
    row = next((r for r in (rec or {}).get("renders", []) if r.get("sheet") == sheet), None)
    if not NC.is_new(rec) or row is None or not name:
        raise SystemExit(f"{cls}: no new-class render row for sheet {sheet!r} (stem `<sheet>-fix_<name>`)")
    figs = (lay.get("newclass") or {}).get("figures") or {}
    want = sorted({g for f in figs.values() for g in f.get("copies") or []})
    files = {"": pack / "out" / f"{stem}.png", "-bare": pack / "out" / f"{stem}-bare.png",
             **{f"-rod_{g}": pack / "out" / f"{stem}-rod_{g}.png" for g in want}}
    missing = [str(p.name) for p in files.values() if not p.exists()]
    if missing:
        raise SystemExit(f"{cls}: fix {stem}: not rendered yet: {missing}")
    dest = HERE / "user_art" / cls / "hw"
    put = {}
    for suffix, p in files.items():
        d = dest / f"hw-{cls}-{row['job']}-fix_{name}{suffix}.png"
        shutil.copyfile(p, d)
        put[suffix] = {"file": str(d.relative_to(HERE)), "sha256": _sha(d)}
    out = [f"{cls}: sheet {sheet}: fix {name} of {lay['keys']}: rod drawing, bare copy" + "".join(f", {g} copy" for g in want)]
    for suffix in [x for x in put if x != "-bare"]:
        tol = NCP.marker_tol(*(C.render_rgb(Image.open(HERE / put[x]["file"])) for x in (suffix, "-bare")))
        if tol:
            put[suffix]["marker_tol"] = tol
            out.append(f"{cls}: fix {stem}{suffix}: dull rod colours, read with marker_tol {tol:g}")
    entry = fix_entry(lay, put)
    bad = problems(row, entry)
    if bad:
        raise SystemExit(f"{cls}: fix {stem}: " + "; ".join(bad))
    was = next((f for f in row.get("fixes") or [] if f["file"] == entry["file"]), {})
    out += NCP.carry_hand_set(was, entry, f"{cls}: fix {stem}")      # the fix recorded again: its hand-sets stay
    row["fixes"] = [f for f in row.get("fixes") or [] if f["file"] != entry["file"]] + [entry]
    return out + NC._dump(cls, rec)


def selftest(full: bool = True) -> list[str]:
    from gen import hero_hw_newfix_recordtest as R
    from gen import hero_hw_newfix_selftest as S
    return S.rows() + (R.recorded() + S.sheets() if full else [])


def main(argv: list[str]) -> int:
    if argv[:1] == ["record"] and len(argv) in (4, 6) and (len(argv) == 4 or argv[4] == "--layout"):
        print("\n".join(record(argv[1], Path(argv[2]).expanduser(), argv[3], Path(argv[5]) if len(argv) == 6 else None)))
    elif argv == ["selftest"]:
        bad = selftest()
        print("\n".join(bad) if bad else "hero_hw_newfix selftest: OK")
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
