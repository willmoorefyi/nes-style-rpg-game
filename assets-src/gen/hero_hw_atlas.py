"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.8): the `<class>@hw` rows of the battle atlas, at native scale.

Every approved/<class>/hw/battle.{png,json} (hero_hw.py) becomes two rows on an extra page of
battle-characters-ai: the frames (its drawn keys plus hero_drawn's bridges and aliases, one column each) and the fist
row (each frame's fist patch alone, same column). Frame i sits at column i % cols of band row `row + i // cols`;
its fist at the same column of `fistRow + i // cols`. The sheet entry carries `poses`, `grips` (native px in the cell,
the angle index on the 32-angle grid), `fistRow`, `texScale` 1. The main file and every other page are untouched.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

CELL, FOOT = 80, 76
ANGLES = 32
COLS = 24          # frames per band row (a page stays within MAX_PAGE_PX)


def angle_index(deg: float) -> int:
    return int(round(deg / (360.0 / ANGLES))) % ANGLES


def sheet_frames(d: Path) -> tuple[list[str], dict[str, np.ndarray], dict[str, dict], list[str]]:
    from gen import hero_drawn as HD
    from gen import hero_hw as HW
    meta = json.loads((d / "battle.json").read_text())
    im = np.asarray(Image.open(d / "battle.png").convert("RGBA"))
    cols = meta["layout"][0]
    keys = {}
    for i, n in enumerate(meta["poses"]):
        c, r = i % cols, i // cols
        keys[n] = im[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL].copy()
    frames, grips, log = HD.frames(keys, meta["grips"], FOOT, hand_cols=meta.get("hand_colours"),
                                   overrides=meta.get("bridgeGrips"))
    for n, g in grips.items():
        # a bridge's fist is re-cut on its own frame; so is an overridden one (repair E1), whose angle or z may differ
        # from the key-A grip it copied on the fallback branch
        if (g.get("bridged") or g.get("bridgeOverride")) and "drop" not in g:
            g["fist"] = HW.fist_patch(frames[n], g)
    names = list(meta["poses"]) + [n for n in HD.table(keys) if n in frames and n not in meta["poses"]]
    return names, frames, grips, log


def _grip_entry(g: dict) -> dict:
    if "drop" in g:
        x, y = g["drop"]["at"]
        return {"drop": True, "x": x, "y": y, "angle": g["drop"]["angle"], "a": angle_index(g["drop"]["angle"]),
                "z": "front"}      # plan 11: a dropped weapon lies on the floor in front of the fallen hero, in view
    e = {"x": g["at"][0], "y": g["at"][1], "angle": g["angle"], "a": angle_index(g["angle"]), "z": g["z"],
         "hand": g.get("hand", "n")}
    if g.get("two_hand"):
        e["twoHand"] = True
        e["second"] = g["second"]
    if g.get("guided"):
        e["guided"] = True
    if (g.get("fit") or {}).get("ok"):
        e["align"] = g["fit"]["align"]      # plan 11: the line the lint holds the blade to
    return e


MAX_ROWS = 4096 // CELL   # band rows per page (battle_atlas.MAX_PAGE_PX)


def build(approved: Path) -> tuple[list[tuple[Image.Image, list[str]]], dict, list[str]]:
    """([(page, its sheet ids)], {"<class>@hw": entry with `hwPage`, the index into the pages}, log); no pages when
    no class has a hw sheet. A class's body and fist bands stay on one page; a page holds whole classes in id order
    up to MAX_ROWS band rows (P2: nine classes overflowed one 4096 px page)."""
    dirs = sorted(p.parent for p in approved.glob("*/hw/battle.json"))
    pages, entries, log = [], {}, []
    rows: list[np.ndarray] = []
    ids: list[str] = []

    def flush():
        if not rows:
            return
        w = max(r.shape[1] for r in rows)
        page = np.zeros((CELL * len(rows), w, 4), np.uint8)
        for i, r in enumerate(rows):
            page[i * CELL:(i + 1) * CELL, :r.shape[1]] = r
        pages.append((Image.fromarray(page, "RGBA"), list(ids)))
        rows.clear()
        ids.clear()

    for d in dirs:
        cls = d.parent.name
        names, frames, grips, lg = sheet_frames(d)
        log += [f"{cls}: {x}" for x in lg]
        bands = (len(names) + COLS - 1) // COLS
        if 2 * bands > MAX_ROWS:
            raise SystemExit(f"hero_hw_atlas: {cls}: {len(names)} frames need {2 * bands} band rows, over {MAX_ROWS}")
        if len(rows) + 2 * bands > MAX_ROWS:
            flush()
        body = [np.zeros((CELL, CELL * COLS, 4), np.uint8) for _ in range(bands)]
        fist = [np.zeros((CELL, CELL * COLS, 4), np.uint8) for _ in range(bands)]
        for i, n in enumerate(names):
            b, c = i // COLS, i % COLS
            body[b][:, c * CELL:(c + 1) * CELL] = frames[n]
            for x, y in (grips.get(n) or {}).get("fist", []):
                fist[b][y, c * CELL + x] = frames[n][y, x]
        key = f"{cls}@hw"
        entries[key] = {"row": len(rows), "fistRow": len(rows) + bands, "cols": COLS, "cell": [CELL, CELL],
                        "footRow": FOOT, "texScale": 1, "inbetweens": True, "poses": names,
                        "grips": {n: _grip_entry(grips[n]) for n in names if n in grips}, "hwPage": len(pages)}
        rows += body + fist
        ids.append(key)
    flush()
    return pages, entries, log
