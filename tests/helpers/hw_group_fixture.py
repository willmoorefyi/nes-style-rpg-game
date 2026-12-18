"""Pass HW-F test helper (tests/data/hwHoldGroupParity.test.ts): several hold tables a sheet, on a fixture, off the tree.

  python3 -I -B tests/helpers/hw_group_fixture.py <scratch dir> --cases '[["hammer", "ready", "walk"], ...]'

Builds the fixture class's `<class>@hw` sheet alone with the real atlas build (gen/hero_hw_atlas.build over a scratch
`approved` dir that links only that class), into <scratch dir>, never into the repo, from a scratch hold directory:
the class's committed sword table and the fixture's group tables (tests/fixtures/hwHoldGroups/hold/<group>/: a `staff`
table with a planted row, a `ready@walk` row and a front row, a `haft` table; test data only, their `body` digests
filled in from the built frames; the fixture's `staff` table stands in the place of the committed one), with the
committed grip records. Prints one JSON object:
  plain    the same build with the committed tables alone (the sword table and, since F4, the class's committed
           group tables) equals the committed sheet (entry and bands)
  entry, page   the sheet entry with `bladeHold.groups` and the page with the over band
  no_min   the build refuses a `plant` row in a table without `minHead` (its message)
  cases    the review twin (gen/hero_hw_poses.HoldAtlas) over that sheet, per case [weapon, frame, animation or null]:
           {index, x, y, z, hold: a hold row applied, over: the twin draws the over cell} or null
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "assets-src"))
from gen import hero_hw_atlas as HWA          # noqa: E402
from gen import hero_hw_blade as HB           # noqa: E402
from gen.hero_hw_poses import HoldAtlas       # noqa: E402

CLS = "ninja"      # D-HW42b: was white_mage, since imported from rod copies (no hold tables)
FIX = ROOT / "tests" / "fixtures" / "hwHoldGroups" / "hold"
GEN = ROOT / "assets-src" / "gen"
CELL = HWA.CELL


def main(argv: list[str]) -> int:
    out = Path(argv[0]).resolve()
    cases = json.loads(argv[argv.index("--cases") + 1])
    approved, hold, sword = out / "approved", out / "hold", out / "sword"
    for d in (approved / CLS, hold, sword):
        d.mkdir(parents=True, exist_ok=True)
    link = approved / CLS / "hw"
    if not link.exists():
        link.symlink_to(GEN / "approved" / CLS / "hw", target_is_directory=True)
    grip = GEN / HB.GRIP_DIR
    for d in (hold, sword):
        shutil.copy(GEN / HB.HOLD_DIR / f"{CLS}.json", d / f"{CLS}.json")
    # (F4: the staff group is on) the committed build is the sword table and the class's committed group tables
    for g in sorted(q for q in (GEN / HB.HOLD_DIR).iterdir() if q.is_dir() and (q / f"{CLS}.json").exists()):
        (sword / g.name).mkdir(exist_ok=True)
        shutil.copy(g / f"{CLS}.json", sword / g.name / f"{CLS}.json")

    # 1. the committed tables alone (the sword table, the committed groups): the sheet as committed
    pages, entries, _log = HWA.build(approved, sword, grip)
    (plain_img, _ids), = pages
    plain_entry, plain = entries[f"{CLS}@hw"], np.asarray(plain_img)
    atlas = json.loads((ROOT / "assets" / "sprites" / "battle-characters-ai.json").read_text())
    have = atlas["sheets"][f"{CLS}@hw"]
    committed = np.asarray(Image.open(ROOT / "assets" / "sprites" / atlas["pages"][have["page"]]["file"]).convert("RGBA"))
    top, rows = have["row"] * CELL, plain.shape[0]

    def bare(e: dict) -> dict:
        skip = ("row", "fistRow", "page", "hwPage")
        return {k: ({a: b for a, b in v.items() if a != "overRow"} if k == "bladeHold" else v) for k, v in e.items() if k not in skip}
    res = {"plain": {"entry_equal": bare(plain_entry) == bare(have),
                     "bands_equal": bool(np.array_equal(plain, committed[top:top + rows, :plain.shape[1]]))}}

    # 2. with the fixture's group tables, their digests from the built frames
    def cell(name: str) -> np.ndarray:
        i = plain_entry["poses"].index(name)
        c, r = i % plain_entry["cols"], plain_entry["row"] + i // plain_entry["cols"]
        return plain[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]
    tables = {}
    for d in sorted(p for p in FIX.iterdir() if p.is_dir()):
        t = json.loads((d / f"{CLS}.json").read_text())
        for key, row in t["frames"].items():
            row["body"] = HB.body_digest(cell(HB.base_frame(key)))
        (hold / d.name).mkdir(exist_ok=True)
        (hold / d.name / f"{CLS}.json").write_text(json.dumps(t))
        tables[d.name] = t
    pages, entries, _log = HWA.build(approved, hold, grip)
    (img, _ids), = pages
    entry = {k: v for k, v in entries[f"{CLS}@hw"].items() if k != "hwPage"}
    page_file = out / "page.png"
    img.save(page_file)
    res["entry"], res["page"] = entry, {"file": str(page_file), "w": img.width, "h": img.height}

    # 3. a planted row needs its table's `minHead`
    bad = out / "bad"
    (bad / "staff").mkdir(parents=True, exist_ok=True)
    (bad / "staff" / f"{CLS}.json").write_text(json.dumps({k: v for k, v in tables["staff"].items() if k != "minHead"}))
    try:
        HWA.build(approved, bad, grip)
        res["no_min"] = None
    except SystemExit as e:
        res["no_min"] = str(e)

    # the twin over the fixture sheet
    at = HoldAtlas()
    at.a["pages"] = at.a["pages"] + [{"file": str(page_file), "w": img.width, "h": img.height}]
    at.a["sheets"][f"{CLS}@hw"] = {**entry, "page": len(at.a["pages"]) - 1}
    rows_ = []
    for weapon, name, anim in cases:
        p = at.placement(CLS, name, weapon, anim)
        if p is None:
            rows_.append(None)
            continue
        was, at.anim = at.anim, anim
        try:
            _body, fist, g, _w = at._layers(CLS, name, weapon)
            held = at.blade(CLS, name, weapon) is not None
        finally:
            at.anim = was
        rows_.append({"index": p[0], "x": p[1][0], "y": p[1][1], "z": p[2], "hold": held,
                      "over": bool(held and g["z"] == "front" and fist.getchannel("A").getbbox())})
    res["cases"] = rows_
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
