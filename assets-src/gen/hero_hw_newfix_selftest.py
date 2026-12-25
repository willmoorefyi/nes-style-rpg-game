"""The selftest of hero_hw_newfix.py (the feedback plan's 3.3), in two parts (a third, `record` itself on a scratch
pack, is hero_hw_newfix_recordtest.py).

`rows`: the recipe side on made-up rows (what `expand` builds, what it refuses, what it leaves alone). Fast; part of
hero_hw_newclass.py's selftest.

`sheets`: the legionnaire's real sheets cut three times (a minute): as recorded; with a fix of sheet D's CHANT_B and
OFFHAND made of their own cells (two figures side by side: nothing may change); and with those two figures exchanged
plus a one-figure fix of sheet A's KNEEL showing DEFEND's figure. The class's real fixes are left out of the baseline (it is the sheets as first
recorded) and the fix sheets are synthetic: the slots of the recorded renders (rod drawing, bare copy, pole copy) pasted on a small canvas, in a
temporary directory. Checked: every key that is not fixed, and every frame not derived from a fixed key, is the same
px and the same grip; the fixed keys are the fix's figures; KNEEL's derived frames (kneel_in1, kneel_in2, kneel_b)
change; the palette and the hand colours do not; the replaced renders' rows are read as before.
"""
from __future__ import annotations

import copy
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CLS = "legionnaire"
GAP = 6          # guide px between a figure's box and its slot's edge (the pack's guide: 500 px boxes in 512 px slots)


def rows() -> list[str]:
    from gen import hero_hw_newfix as NX
    bad = []
    lay = {"canvas": [1024, 512], "keys": ["B", "C"], "scale": 4.0, "boxes": {"B": [6, 6, 506, 506], "C": [518, 6, 1018, 506]},
           "grips": {"B": "front", "C": "front"}, "model_heights": {"B": 60, "C": 62}}
    fix = {"keys": ["C", "B"], "file": "f.png", "sha256": "1", "bare": {"file": "fb.png", "sha256": "2"},
           "rods": {"pole": {"file": "fp.png", "sha256": "3"}}, "layout": lay, "rod_angles": {"B": 90.0}}
    par = {"job": "d", "sheet": "D", "file": "d.png", "sha256": "0", "tool": "t", "marker": "rod", "copies": ["pole", "bow"],
           "bare": {"file": "db.png", "sha256": "9", "keys": ["A", "B", "C"]}, "rods": {"pole": {"file": "dp.png", "sha256": "8"}},
           "layout": {"keys": ["A", "B", "C"]}, "key_copies": {"A": ["bow"], "B": ["pole"], "C": []},
           "key_groups": {"A": "bow", "C": "pole"}, "rod_angles": {"A": 1.0, "B": 2.0, "C": 3.0},
           "second_rod": {"shaft": "#FFFF00", "tip": "#0000FF", "keys": ["A", "C"]}, "fixes": [fix]}
    rec = {"form": "newclass", "renders": [{"job": "a1", "sheet": "A", "layout": {"keys": ["R"]}}, par,
                                           {"job": "w", "sheet": "W", "layout": {"keys": ["W"]}}]}
    before = copy.deepcopy(rec)
    out = NX.expand("x", rec)
    got = [r["job"] for r in out["renders"]]
    if got != ["a1", "d", "d+fix01", "w"] or sorted(got[1:]) != got[1:] or rec != before:
        bad.append(f"expand: the fix is a job after its sheet's, the recipe itself untouched ({got})")
    else:
        d, f = out["renders"][1], out["renders"][2]
        if d != {k: v for k, v in par.items() if k != "fixes"}:
            bad.append("expand: the sheet's own row is kept whole (the replaced render stays)")
        want = {"job": "d+fix01", "sheet": "D", "fix_of": "d", "file": "f.png", "sha256": "1", "tool": "t", "marker": "rod",
                "copies": ["pole"], "bare": {"file": "fb.png", "sha256": "2", "keys": ["B", "C"]}, "layout": lay,
                "rods": fix["rods"], "rod_angles": {"B": 90.0}, "key_copies": {"B": ["pole"], "C": []},
                "key_groups": {"C": "pole"}, "second_rod": {"shaft": "#FFFF00", "tip": "#0000FF", "keys": ["C"]}}
        if f != want:
            bad.append(f"expand: the fix's row {f}")
    plain = {"form": "newclass", "renders": [{"job": "a1"}]}
    if NX.expand("x", plain) is not plain:
        bad.append("expand: a recipe with no fix is returned as it is")
    if NX.job_of("d", 2) >= "e" or NX.job_of("a1", 1) >= "c" or NX.job_of("d", 9) >= NX.job_of("d", 10):
        bad.append("job_of: a fix sorts after its sheet, before the next sheet, in list order")
    refuse = {"three figures": lambda f: f.update(keys=["A", "B", "C"]),
              "a key of another sheet": lambda f: (f.update(keys=["B", "W"]), f["layout"].update(keys=["B", "W"])),
              "layout keys differ": lambda f: f.update(keys=["B"]),
              "no model heights": lambda f: f["layout"].pop("model_heights"),
              "a key without a model height": lambda f: f["layout"].update(model_heights={"B": 60}),
              "no scale": lambda f: f["layout"].pop("scale"), "no bare copy": lambda f: f.pop("bare"),
              "a rod copy without a sha256": lambda f: f.update(rods={"pole": {"file": "p.png"}}),
              "no sha256": lambda f: f.pop("sha256")}
    for name, mut in refuse.items():
        f2 = copy.deepcopy(fix)
        mut(f2)
        if not NX.problems(par, f2):
            bad.append(f"problems: {name} is refused")
        try:
            NX.expand("x", {**rec, "renders": [{**par, "fixes": [f2]}]})
            bad.append(f"expand: {name} must stop the cut")
        except SystemExit:
            pass
    one = copy.deepcopy(fix)
    one.update(keys=["B"])
    one["layout"].update(keys=["B"])
    if NX.problems(par, one) or NX.problems(par, fix):
        bad.append(f"problems: a one-figure and a two-figure fix are valid ({NX.problems(par, one)}, {NX.problems(par, fix)})")
    # the recorder's row from a fix pack's layout
    pack = {**{k: v for k, v in lay.items() if k != "model_heights"}, "heights": {"B": 60, "C": 62}, "k_groups": [["B", "C"]],
            "newclass": {"figures": {"B": {"rod": "sword", "copies": ["pole"], "angle": 45}, "C": {"rod": "sword", "copies": ["pole"]}}}}
    put = {"": {"file": "f.png", "sha256": "1"}, "-bare": {"file": "fb.png", "sha256": "2"}, "-rod_pole": {"file": "fp.png", "sha256": "3"}}
    e = NX.fix_entry(pack, put)
    if NX.problems(par, e) or e["layout"] != lay or e["rods"] != {"pole": put["-rod_pole"]} or e.get("rod_angles") != {"B": 45.0} \
            or e["key_copies"] != {"B": ["pole"], "C": ["pole"]} or "heights" in e["layout"]:
        bad.append(f"fix_entry: {e}")
    return bad


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def synth(row: dict, pairs: list[tuple[str, str]], out: Path, tag: str) -> dict:
    """A synthetic fix of render row `row`: for each (key, source key) the source key's slot of the row's renders,
    pasted side by side on a canvas of one slot a figure, filed under `out`. The fix names `key` for that figure."""
    from PIL import Image
    lay = row["layout"]
    slot = None
    files = {"": row, "-bare": row["bare"], **{f"-rod_{g}": o for g, o in (row.get("rods") or {}).items()}}
    put = {}
    for suffix, o in files.items():
        im = np.asarray(Image.open(HERE / o["file"]).convert("RGB"))
        sx, sy = im.shape[1] / lay["canvas"][0], im.shape[0] / lay["canvas"][1]
        cut = []
        for _key, src in pairs:
            x0, y0, x1, y1 = lay["boxes"][src]
            cut.append(im[int(round((y0 - GAP) * sy)):int(round((y1 + GAP) * sy)), int(round((x0 - GAP) * sx)):int(round((x1 + GAP) * sx))])
            slot = (x1 - x0 + 2 * GAP, y1 - y0 + 2 * GAP)
        h, w = max(c.shape[0] for c in cut), sum(c.shape[1] for c in cut)
        sheet = np.empty((h, w, 3), np.uint8)
        sheet[:] = im[0, 0]
        x = 0
        for c in cut:
            sheet[:c.shape[0], x:x + c.shape[1]] = c
            x += c.shape[1]
        p = out / f"{tag}{suffix}.png"
        Image.fromarray(sheet, "RGB").save(p)
        put[suffix] = {"file": str(p), "sha256": _sha(p)}
    sw, sh = slot
    keys = [k for k, _s in pairs]
    return {"keys": keys, **put[""], "bare": put["-bare"],
            "rods": {s[5:]: o for s, o in put.items() if s.startswith("-rod_")},
            "layout": {"canvas": [sw * len(pairs), sh], "keys": keys, "scale": lay["scale"],
                       "boxes": {k: [GAP + sw * j, GAP, sw * (j + 1) - GAP, sh - GAP] for j, k in enumerate(keys)},
                       "grips": {k: lay["grips"][s] for k, s in pairs},
                       "model_heights": {k: lay["model_heights"][s] for k, s in pairs}}}


def _derived(frames: dict, info: dict) -> tuple[dict, dict, dict]:
    """(every frame of the sheet, its grips, hero_drawn's table) as hero_hw_atlas builds them from an approved sheet."""
    from gen import hero_drawn as HD
    from gen import hero_hw as H
    grips = json.loads(json.dumps(info["grips"]))
    fr, og, _log = HD.frames({n: frames[n] for n in info["poses"]}, grips, H.FOOT, hand_cols=info["hand_colours"],
                             overrides=info.get("bridge_grips"))
    return fr, og, HD.table(info["poses"])


def _same(a: dict, b: dict, ga: dict, gb: dict, names) -> list[str]:
    return [n for n in names if not np.array_equal(a[n], b[n]) or json.dumps(ga.get(n), sort_keys=True) != json.dumps(gb.get(n), sort_keys=True)]


def sheets() -> list[str]:
    from gen import hero_hw as H
    from gen import hero_hw_newfix as NX
    bad = []
    # the sheets as first recorded: the class's real fixes (and the `types` rows that go with their keys) are left
    # out, so the synthetic fixes below are measured against the renders they are made of
    rec0 = {k: v for k, v in copy.deepcopy(H.recipes()[CLS]).items() if k != "types"}
    for r in rec0["renders"]:
        r.pop("fixes", None)
    f0, i0 = H.cut(CLS, rec=rec0)
    if i0["errors"]:
        return [f"{CLS}: the recorded sheets do not cut: {i0['errors'][:2]}"]
    with tempfile.TemporaryDirectory() as td:
        def with_fixes(fixes: dict[str, list[dict]]) -> dict:
            rec = copy.deepcopy(rec0)
            for r in rec["renders"]:
                if r["job"] in fixes:
                    r["fixes"] = fixes[r["job"]]
            return rec
        rd = next(r for r in rec0["renders"] if r["job"] == "d")
        ra = next(r for r in rec0["renders"] if r["job"] == "a1")
        # 1. a fix made of the keys' own cells, two figures side by side: the sheet is what it was
        rec1 = with_fixes({"d": [synth(rd, [("CHANT_B", "CHANT_B"), ("OFFHAND", "OFFHAND")], Path(td), "own")]})
        f1, i1 = H.cut(CLS, rec=rec1)
        diff = _same(f0, f1, i0["grips"], i1["grips"], i0["poses"])
        if i1["errors"] or i1["poses"] != i0["poses"] or diff:
            bad.append(f"own cells: a fix of a key's own figure changes nothing (errors {i1['errors'][:2]}, differ {diff})")
        if "d+fix01" not in i1["k"] or {k: v for k, v in i1["k"].items() if k != "d+fix01"} != i0["k"]:
            bad.append(f"own cells: the fix is a job of its own, every sheet's scale as before ({i1['k']})")
        # 2. the two figures exchanged, and a one-figure fix of sheet A's KNEEL (DEFEND's figure)
        rec2 = with_fixes({"d": [synth(rd, [("CHANT_B", "OFFHAND"), ("OFFHAND", "CHANT_B")], Path(td), "swap")],
                           "a1": [synth(ra, [("KNEEL", "DEFEND")], Path(td), "kneel")]})
        keep = copy.deepcopy(rec2)
        f2, i2 = H.cut(CLS, rec=rec2)
        fixed = ["chant_b", "offhand", "kneel"]
        if i2["errors"] or i2["poses"] != i0["poses"]:
            bad.append(f"fixes: the fixed sheets cut clean with the same keys (errors {i2['errors'][:3]})")
            return bad
        diff = _same(f0, f2, i0["grips"], i2["grips"], [n for n in i0["poses"] if n not in fixed])
        if diff:
            bad.append(f"fixes: keys that were not fixed changed: {diff}")
        still = [n for n in fixed if np.array_equal(f0[n], f2[n])]
        if still:
            bad.append(f"fixes: fixed keys kept the replaced render's body: {still}")
        # the fix's figure is the key's body, grip and group row: the exchanged pair are each other's, DEFEND's is KNEEL's
        for n, src in (("chant_b", "offhand"), ("offhand", "chant_b"), ("kneel", "defend")):
            g2, g0 = i2["grips"].get(n) or {}, i0["grips"].get(src) or {}
            if (f2[n][..., 3] > 0).sum() != (f0[src][..., 3] > 0).sum() or abs(g2.get("angle", 0) - g0.get("angle", 1e9)) > 0.01 \
                    or g2.get("z") != g0.get("z") or (g2.get("types") or {}).keys() != (g0.get("types") or {}).keys() \
                    or any(abs(v["angle"] - g0["types"][t]["angle"]) > 0.01 for t, v in (g2.get("types") or {}).items()):
                bad.append(f"fixes: {n} is not the fix's figure ({src}'s): body, grip or group rows differ")
        if i2["palette"] != i0["palette"] or i2["hand_colours"] != i0["hand_colours"] or rec2 != keep \
                or rec2.get("palette") != rec0.get("palette") or rec2.get("hand_colours") != rec0.get("hand_colours"):
            bad.append("fixes: a fix does not lock again: the palette and the hand colours are the class's")
        ex = NX.expand(CLS, rec2)
        if [r for r in ex["renders"] if not r.get("fix_of")] != rec0["renders"] or any(not (HERE / r["file"]).exists() for r in rec0["renders"]):
            bad.append("fixes: the replaced renders' rows and files are kept as recorded")
        if [r["job"] for r in ex["renders"] if r.get("fix_of")] != ["a1+fix01", "d+fix01"] \
                or any(not r["layout"].get("model_heights") or not r["layout"].get("scale") for r in ex["renders"] if r.get("fix_of")):
            bad.append("fixes: each fix is read as a job with its layout's scale and model heights")
        # derived frames: those of a fixed key change (by design), every other frame is the same
        d0, g0, tbl = _derived(f0, i0)
        d2, g2, _t = _derived(f2, i2)

        def root(n: str) -> set[str]:
            spec = tbl.get(n)
            return {n} if spec is None else set().union(*(root(x) for x in spec[1:3] if isinstance(x, str)))
        from_fixed = [n for n in d0 if n not in i0["poses"] and root(n) & set(fixed)]
        if sorted(from_fixed) != ["kneel_b", "kneel_in1", "kneel_in2"]:
            bad.append(f"derived: the frames derived from a fixed key are KNEEL's three ({sorted(from_fixed)})")
        if set(d2) != set(d0):
            bad.append(f"derived: the frame set changed ({sorted(set(d0) ^ set(d2))})")
        else:
            diff = _same(d0, d2, g0, g2, [n for n in d0 if n not in fixed and n not in from_fixed])
            if diff:
                bad.append(f"derived: frames not derived from a fixed key changed: {diff}")
            still = [n for n in from_fixed if np.array_equal(d0[n], d2[n])]
            if still:
                bad.append(f"derived: frames derived from a fixed key did not change: {still}")
    return bad
