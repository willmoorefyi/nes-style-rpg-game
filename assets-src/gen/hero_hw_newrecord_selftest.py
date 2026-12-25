"""Pass RA (RA-I-108): the selftest of hero_hw_newrecord.py (run by `hero_hw_newclass.py selftest`): a made-up class is
recorded twice from one pack, with every hand-set field set between the two, and the two recipes are compared field by
field (and the recipe file byte for byte, its comments with it); then once more from a pack with another drawing,
whose hand-sets go, each named."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import yaml

from gen import hero_hw_newcopy as NCP
from gen.hero_hw_newrecord import _split, build, dump


def _diff(a, b, at: str = "") -> list[str]:
    """Where two recipes differ, field by field."""
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted(set(a) | set(b), key=str) for d in (
            [f"{at}.{k}: lost"] if k not in b else [f"{at}.{k}: added"] if k not in a else _diff(a[k], b[k], f"{at}.{k}"))]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in _diff(x, y, f"{at}[{i}]")]
    return [] if a == b else [f"{at}: {a} -> {b}"]


def _pack(pack: Path, tint: int = 0) -> None:
    """A made-up pack of one sheet: two figures, each with the green rod and a second (yellow) rod, a pole copy."""
    import numpy as np
    from PIL import Image
    keys = ["READY", "CAST"]
    lay = {"canvas": [200, 100], "keys": keys, "boxes": {"READY": [0, 0, 100, 100], "CAST": [100, 0, 200, 100]},
           "grips": {"READY": "none", "CAST": "front"}, "scale": 1.0, "heights": {"READY": 60, "CAST": 60},
           "newclass": {"base_group": "sword", "moves": {}, "second_rod": {"shaft": "#FFFF00", "tip": "#0000FF"},
                        "figures": {k: {"source": "model:x", "rod": "sword", "rod2": "sword", "angle": 45.0,
                                        "copies": ["pole"]} for k in keys}}}
    (pack / "out").mkdir(parents=True)
    (pack / "layout_A.json").write_text(json.dumps(lay))
    (pack / "layout_A-fix_cast.json").write_text(json.dumps(lay))      # a fix render's layout is not a sheet
    bare = np.full((100, 200, 3), (255, 0, 255), np.uint8)
    for x in (30, 130):
        bare[20:80, x:x + 30] = (150 + tint, 100, 80)
    rod = bare.copy()
    for x in (30, 130):
        rod[45:49, x - 20:x] = (0, 255, 0)
        rod[45:49, x - 20:x - 14] = (0, 255, 255)
    for name, im in (("A", rod), ("A-bare", bare), ("A-rod_pole", rod)):
        Image.fromarray(im).save(pack / "out" / f"{name}.png")


def selftest() -> list[str]:
    """RA-I-108: a class recorded twice from one pack keeps every hand-set field and its comments."""
    import copy
    import tempfile
    bad = []
    with tempfile.TemporaryDirectory() as td:
        root, path = Path(td) / "gen", Path(td) / "gen" / "hero_hw.yaml"
        _pack(Path(td) / "p1")
        rec = {"renders": []}
        build("zz", Path(td) / "p1", rec, root=root)
        if rec.get("sheets") != ["A"] or [r["job"] for r in rec["renders"]] != ["a1"] or "pole" not in rec["renders"][0].get("rods", {}):
            return [f"record: the made-up pack's sheet A with its pole copy ({rec.get('sheets')}, {rec['renders']})"]
        path.write_text("aa:\n  form: x   # another class's comment\nzzz: {}\n")
        dump("zz", rec, path)
        # every field set by hand, as the live classes' recipes have them (docs/agents/heroes.md, "Hand-set recipe fields")
        rec.update({"grips": {"cast": {"z": "front", "off_z": "back", "at": [1.0, 2.0], "lock": True}},
                    "types": {"pole": {"cast": "sword"}}, "types_z": {"pole": {"ready": "front"}},
                    "palette": [[1, 2, 3]], "hand_colours": [[4, 5, 6]], "regroup": {"axe": "sword"}, "mirror": ["cast"]})
        row = rec["renders"][0]
        row.update({"oversize": ["CAST"], "marker_tol": 125.0, "recolour": [[0, 0, 2, 2, [255, 0, 255]]], "k_lock": 1.0,
                    "key_files": {"CAST": {"file": "f.png", "sha256": "0"}}, "fixes": [{"keys": ["CAST"], "file": "g.png"}]})
        row["rod_angles"]["CAST"] = 100.0
        row["second_rod"]["near"] = 80.0
        row["bare"].update({"key_scale": {"CAST": 1.02}, "palette_skip": [[9, 9, 9]], "wide": ["CAST"]})
        row["layout"].update({"key_scale": {"READY": 1.07}, "ignore": [[0, 0, 4, 4]]})
        row["rods"]["pole"]["marker_tol"] = 140.0
        text = yaml.safe_dump({"zz": rec}, sort_keys=True, width=120, default_flow_style=None)
        marks = {"  grips:": "# hand-set: why the grip", "    marker_tol: 125.0": "# hand-set: a dull rod",
                 "      wide: [CAST]": "# hand-set: 8 px off", "  types_z:": "# hand-set '#1'"}
        lines = [ln + (f"   {marks[ln]}" if ln in marks else "") for ln in text.splitlines()]
        lines.insert(next(i for i, ln in enumerate(lines) if ln.startswith("  types:")), "  # a line of its own")
        if sum(bool(_split(ln)[1]) for ln in lines) != 5:
            return [f"selftest: the comment lines were not placed ({text})"]
        path.write_text("aa:\n  form: x   # another class's comment\n" + "\n".join(lines) + "\nzzz: {}\n")
        want = copy.deepcopy(rec)
        before = path.read_text()
        again = yaml.safe_load(before)["zz"]
        rep = build("zz", Path(td) / "p1", again, root=root)
        bad += [f"record again, the same renders: {d}" for d in _diff(want, again, "zz")]
        if not any("`CAST: 100.0` kept" in ln for ln in rep) or any("dropped" in ln for ln in rep):
            bad.append(f"record again: a hand-set angle is kept and named, nothing is dropped ({rep})")
        lost = dump("zz", again, path)
        if lost or path.read_text() != before:
            bad.append(f"record again: the recipe file is not byte for byte the same ({lost})")
        _pack(Path(td) / "p2", tint=40)                     # another drawing and bare copy: their hand-sets go
        shutil.copyfile(Path(td) / "p1" / "out" / "A-rod_pole.png", Path(td) / "p2" / "out" / "A-rod_pole.png")
        rep = build("zz", Path(td) / "p2", again, root=root)
        row = again["renders"][0]
        gone = [k for k in ("oversize", "marker_tol") if k in row] + [k for k in ("key_scale", "palette_skip", "wide") if k in row["bare"]] \
            + [k for k in ("key_scale", "ignore") if k in row["layout"]] + [k for k in ("near",) if k in row["second_rod"]]
        if gone or row["rod_angles"]["CAST"] != 45.0 or sum("dropped" in ln for ln in rep) != 8:
            bad.append(f"record, a changed render: its hand-sets are dropped, each named ({gone}, {rep})")
        if row["rods"]["pole"].get("marker_tol") != 140.0 or [k for k in NCP.ROW_KEPT if k not in row] or again["grips"] != want["grips"]:
            bad.append("record, a changed render: an unchanged copy's tolerance, the hand-written rows and the class's fields stay")
        lost = dump("zz", again, path)
        now = path.read_text()
        if len(lost) != 2 or "why the grip" not in now or "a line of its own" not in now or not now.startswith("aa:\n  form: x   # another"):
            bad.append(f"dump: a comment stays while its line does; one whose line is gone is named ({lost})")
        if yaml.safe_load(now) != {"aa": {"form": "x"}, "zz": again, "zzz": {}}:
            bad.append("dump: the file reads back as the recipes")
    return bad

