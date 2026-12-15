"""Pass HW-S test helper (tests/data/hwBladeHoldParity.test.ts): the blade hold mechanism on a fixture, off the tree.

  python3 -I tests/helpers/hw_blade_fixture.py <scratch dir> --cases '[["iron_sword", "cast_gather", "cast"], ...]'

Builds the fixture class's `<class>@hw` sheet alone (gen/hero_hw_atlas.build over a scratch `approved` dir that links
only that class, with the native patch recipe and its files linked beside it: fix round 3, a `derived: true` patch is
part of the committed sheet) three times, all into <scratch dir>, never into the repo:
  1. with no hold table: the entry and the body and fist bands must equal the committed atlas's (`plain`);
  2. with the fixture table and records (tests/fixtures/hwBladeHold: two frames and one alias frame, their `body`
     digests filled in from the built frames): the entry with `bladeHold` and the page with the over band
     (`entry`, `page`);
  3. with a wrong digest in the table: the build must refuse it (`stale`: its message).
Then the review twin (gen/hero_hw_poses.HoldAtlas) reads build 2 in place of the committed sheet and places every
case [weapon, frame, animation or null]: `cases[i]` = {index, x, y, z, hold, over} (cell native px; `hold`: a blade
hold row applied; `over`: the twin draws the over cell) or null. `over.<frame>` measures each over cell (gate G8).
Prints one JSON object.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "assets-src"))
from gen import hero_hw_atlas as HWA          # noqa: E402
from gen import hero_hw_blade as HB           # noqa: E402
from gen.hero_hand import _mask               # noqa: E402
from gen.hero_hw_poses import HoldAtlas       # noqa: E402

CLS = "red_wizard"
FIX = ROOT / "tests" / "fixtures" / "hwBladeHold"
CELL = HWA.CELL


def cell_of(page: np.ndarray, e: dict, row: int, name: str) -> np.ndarray:
    i = e["poses"].index(name)
    c, r = i % e["cols"], row + i // e["cols"]
    return page[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]


def pieces(m: np.ndarray) -> int:
    """8-connected pieces of a bool mask."""
    todo, n = {(int(y), int(x)) for y, x in zip(*np.nonzero(m))}, 0
    while todo:
        n += 1
        stack = [todo.pop()]
        while stack:
            y, x = stack.pop()
            for q in ((y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                if q in todo:
                    todo.remove(q)
                    stack.append(q)
    return n


def main(argv: list[str]) -> int:
    out = Path(argv[0]).resolve()
    cases = json.loads(argv[argv.index("--cases") + 1])
    approved, hold_dir, grip_dir, none = out / "approved", out / "hold", out / "grip", out / "none"
    for d in (approved / CLS, hold_dir, grip_dir, none):
        d.mkdir(parents=True, exist_ok=True)
    link = approved / CLS / "hw"
    if not link.exists():
        link.symlink_to(ROOT / "assets-src" / "gen" / "approved" / CLS / "hw", target_is_directory=True)
    # HW-S fix round 3: the class has a `derived: true` native patch (gen/hero_hw_patch.yaml: red_wizard cast_gather),
    # which the atlas build reads beside the `approved` dir (hero_hw_atlas.sheet_frames: d.parents[2]). The scratch
    # tree links the recipe and the patch files there, so build 1 is the committed sheet, the patch included
    for name in ("hero_hw_patch.yaml", "user_art"):
        if not (out / name).exists():
            (out / name).symlink_to(ROOT / "assets-src" / "gen" / name, target_is_directory=name == "user_art")

    # 1. no table: the sheet as committed
    pages, entries, _log = HWA.build(approved, none, none)
    (plain_img, _ids), = pages
    plain_entry = entries[f"{CLS}@hw"]
    plain = np.asarray(plain_img)
    atlas = json.loads((ROOT / "assets" / "sprites" / "battle-characters-ai.json").read_text())
    have = atlas["sheets"][f"{CLS}@hw"]
    committed = np.asarray(Image.open(ROOT / "assets" / "sprites" / atlas["pages"][have["page"]]["file"]).convert("RGBA"))
    bands = plain.shape[0] // CELL

    def bare(e: dict) -> dict:
        # HW-S WP5: the committed sheet carries its real hold table (`bladeHold`); build 1 has none by construction
        return {k: v for k, v in e.items() if k not in ("row", "fistRow", "page", "hwPage", "bladeHold")}
    top = have["row"] * CELL
    res = {"plain": {"entry_equal": bare(plain_entry) == bare(have), "rows": bands,
                     "bands_equal": bool(np.array_equal(plain, committed[top:top + bands * CELL, :plain.shape[1]]))}}

    # 2. the fixture table and records, their digests from the built frames
    table = json.loads((FIX / "hold" / f"{CLS}.json").read_text())
    record = json.loads((FIX / "grip" / f"{CLS}.json").read_text())
    for src in (table, record):
        for n, row in src["frames"].items():
            row["body"] = HB.body_digest(cell_of(plain, plain_entry, plain_entry["row"], n))
    (hold_dir / f"{CLS}.json").write_text(json.dumps(table))
    (grip_dir / f"{CLS}.json").write_text(json.dumps(record))
    pages, entries, _log = HWA.build(approved, hold_dir, grip_dir)
    (img, _ids), = pages
    entry = {k: v for k, v in entries[f"{CLS}@hw"].items() if k != "hwPage"}
    page_file = out / "page.png"
    img.save(page_file)
    page = np.asarray(img)
    res["entry"] = entry
    res["page"] = {"file": str(page_file), "w": img.width, "h": img.height}
    res["table"] = table["frames"]
    res["record"] = record["frames"]

    # 3. a stale table is refused
    stale = json.loads(json.dumps(table))
    next(iter(stale["frames"].values()))["body"] = "00000000"
    (none / f"{CLS}.json").write_text(json.dumps(stale))
    try:
        HWA.build(approved, none, grip_dir)
        res["stale"] = None
    except SystemExit as e:
        res["stale"] = str(e)
    finally:
        (none / f"{CLS}.json").unlink()

    # the twin over the fixture sheet
    at = HoldAtlas()
    at.a["pages"] = at.a["pages"] + [{"file": str(page_file), "w": img.width, "h": img.height}]
    at.a["sheets"][f"{CLS}@hw"] = {**entry, "page": len(at.a["pages"]) - 1}
    rows = []
    for weapon, name, anim in cases:
        p = at.placement(CLS, name, weapon, anim)
        if p is None:
            rows.append(None)
            continue
        was, at.anim = at.anim, anim
        try:
            _body, fist, g, _w = at._layers(CLS, name, weapon)
        finally:
            at.anim = was
        hold = at.blade(CLS, name, weapon) is not None
        over = bool(hold and g["z"] == "front" and fist.getchannel("A").getbbox())
        rows.append({"index": p[0], "x": p[1][0], "y": p[1][1], "z": p[2], "hold": hold, "over": over})
    res["cases"] = rows

    # gate G8 on each over cell, and G10's digest: the page's over cell = the twin's crop
    hand_cols = json.loads((link / "battle.json").read_text())["hand_colours"]
    res["over"] = {}
    for n, row in entry["bladeHold"]["frames"].items():
        if not row.get("over"):
            continue
        body = cell_of(page, entry, entry["row"], n)
        cell = cell_of(page, entry, entry["bladeHold"]["overRow"], n)
        m = cell[..., 3] > 0
        rec = HB.record_of(record["frames"], n)
        x0, y0, x1, y1 = rec["hands"][rec["weapon"]["hand"]]["box"]
        ys, xs = np.nonzero(m)
        res["over"][n] = {
            "px": int(m.sum()),
            "body_px": bool(np.array_equal(cell[m], body[m])),
            "in_box": bool(((xs >= x0 - 1) & (xs <= x1 + 1) & (ys >= y0 - 1) & (ys <= y1 + 1)).all()),
            "hand_share": float((_mask(body, hand_cols) & m).sum() / max(1, m.sum())),
            "pieces": pieces(m),
            "twin_equal": bool(np.array_equal(np.asarray(at._over(CLS, n)), cell)),
            "digest": HB.body_digest(cell)}
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
