"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.8): the `<class>@hw` rows of the battle atlas, at native scale.

Every approved/<class>/hw/battle.{png,json} (hero_hw.py) becomes two rows on an extra page of
battle-characters-ai: the frames (its drawn keys plus hero_drawn's bridges and aliases, one column each) and the fist
row (each frame's fist patch alone, same column). Frame i sits at column i % cols of band row `row + i // cols`;
its fist at the same column of `fistRow + i // cols`. The sheet entry carries `poses`, `grips` (native px in the cell,
the angle index on the 32-angle grid), `fistRow`, `texScale` 1. The main file and every other page are untouched.

A new class's sheet (pass RA E14, hero_hw_newclass.py) is packed after the classic sheets on pages of its own, and
its entry carries `moves` (the attack moves it draws: frames mv_<id>_k1..k3, b1..b3) and, while its pack is not fully
rendered, `partial`.

Rod copies (D-HW42, hero_hw_types.py): a class imported from rod copies also gets the `bladeHold` key (its hold
groups, one a rod type, from its grips alone) and, when a row draws its fist over the weapon, a third band, the over
band, at `bladeHold.overRow`: each such frame's fist mask (the hand's own px) at the frame's column. Any other class
is built with two bands and no key. (The solver's hold tables, gen/hero_hw_hold/, that used to fill `bladeHold` for
such a class were removed with the solver, D-HW47.)

A dual class (pass RA, hero_hw_dual_over.py) also gets the off-over band: the off hand's fist px of each frame whose
off grip is `front`, at the frame's column of band row `offOverRow + i // cols` (the entry's `offOverRow`; the frame's
`grips.<frame>.off.over`). The band is appended after the last sheet of the class's page.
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


def sheet_frames(d: Path, patch: bool = True) -> tuple[list[str], dict[str, np.ndarray], dict[str, dict], list[str]]:
    """(frame names, frames, grips, log) of the approved sheet under d (gen/approved/<class>/hw). `patch=False`: the
    derived frames with no `derived` native patch (what gate G13 compares the built atlas with)."""
    from gen import hero_drawn as HD
    from gen import hero_hw as HW
    from gen import hero_hw_patch as HPA
    meta = json.loads((d / "battle.json").read_text())
    im = np.asarray(Image.open(d / "battle.png").convert("RGBA"))
    cols = meta["layout"][0]
    keys = {}
    for i, n in enumerate(meta["poses"]):
        c, r = i % cols, i // cols
        keys[n] = im[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL].copy()
    frames, grips, log = HD.frames(keys, meta["grips"], FOOT, hand_cols=meta.get("hand_colours"),
                                   overrides=meta.get("bridgeGrips"))
    if patch:
        # HW-S fix round 2: a `derived: true` native patch (gen/hero_hw_patch.yaml) repairs what the warp itself
        # loses on a bridge or drop; painted here, after hero_drawn and before the frame's fist is re-cut. An alias
        # was copied from its source before the patch, so it is copied again
        bad, done = HPA.apply(d.parent.name, frames, log, d.parents[2], derived=True)
        if bad:
            raise SystemExit("hero_hw_atlas: " + "; ".join(bad))
        for n, spec in HD.table(keys).items():
            if spec[0] == "alias" and spec[1] in done and n in frames:
                frames[n] = frames[spec[1]].copy()
    for n, g in grips.items():
        # a bridge's fist is re-cut on its own frame; so is an overridden one (repair E1), whose angle or z may differ
        # from the key-A grip it copied on the fallback branch
        if (g.get("bridged") or g.get("bridgeOverride")) and "drop" not in g:
            g["fist"] = HW.fist_patch(frames[n], g)
    names = list(meta["poses"]) + [n for n in HD.table(keys) if n in frames and n not in meta["poses"]]
    return names, frames, grips, log


def _grip_entry(g: dict) -> dict:
    from gen import hero_hw_dual as DU
    # pass RA3: a dual class's off-hand grip; `over`: the frame has an off fist patch (hero_hw_dual_over.py)
    off = {"off": {**DU.entry(g), **({"over": True} if g["off"].get("over") else {})}} if g.get("off") else {}
    if "drop" in g:
        x, y = g["drop"]["at"]
        return {"drop": True, "x": x, "y": y, "angle": g["drop"]["angle"], "a": angle_index(g["drop"]["angle"]),
                "z": "front", **off}      # plan 11: a dropped weapon lies on the floor in front of the fallen hero, in view
    e = {"x": g["at"][0], "y": g["at"][1], "angle": g["angle"], "a": angle_index(g["angle"]), "z": g["z"],
         "hand": g.get("hand", "n")}
    if g.get("two_hand"):
        e["twoHand"] = True
        e["second"] = g["second"]
    if g.get("guided"):
        e["guided"] = True
    if (g.get("fit") or {}).get("ok"):
        e["align"] = g["fit"]["align"]      # plan 11: the line the lint holds the blade to
    return {**e, **off}


MAX_ROWS = 4096 // CELL   # band rows per page (battle_atlas.MAX_PAGE_PX)


def build(approved: Path) -> tuple[list[tuple[Image.Image, list[str]]], dict, list[str]]:
    """([(page, its sheet ids)], {"<class>@hw": entry with `hwPage`, the index into the pages}, log); no pages when
    no class has a hw sheet. A class's body and fist bands stay on one page; a page holds whole classes in id order
    up to MAX_ROWS band rows (P2: nine classes overflowed one 4096 px page). A rod class gets `bladeHold` and, for its
    `over` rows, the over band on the same page (so the classes after it move down, or to the next page)."""
    dirs = sorted(p.parent for p in approved.glob("*/hw/battle.json"))
    # pass RA E14: a new class's sheet (recipe form `newclass`) goes after every classic sheet, on pages of their own,
    # so a new class never moves a classic sheet: the classic pages stay byte-identical
    fresh = {d: (json.loads((d / "battle.json").read_text()).get("rod_scheme") or {}).get("form") == "newclass" for d in dirs}
    dirs.sort(key=lambda d: (fresh[d], d))
    pages, entries, log = [], {}, []
    rows: list[np.ndarray] = []
    ids: list[str] = []

    tail: list[tuple[str, list[np.ndarray]]] = []      # pass RA: the page's off-over bands (hero_hw_dual_over.py)

    def flush():
        if not rows:
            return
        for key, bands_ in tail:     # after the page's last sheet, so no sheet's row, fistRow or overRow moves
            entries[key]["offOverRow"] = len(rows)
            rows.extend(bands_)
        tail.clear()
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
        from gen import hero_hw_types as HT
        meta = json.loads((d / "battle.json").read_text())
        hold = None
        if HT.has_types(grips) or meta.get("rod_scheme"):
            # D-HW42: a class imported with type rod copies: its holds are its grips'
            hold = HT.sheet_types(cls, names, frames, grips, meta.get("hand_colours"), log,
                                  base=(meta.get("rod_scheme") or {}).get("base", "sword"), scheme=meta.get("rod_scheme"))
        if hold:
            from gen import hero_hw_over as HOV       # RA-I-229: the fists the over band misses, named by data
            HOV.apply(cls, names, frames, grips, hold, meta.get("hand_colours"), log)
        masks = hold[1] if hold else {}
        from gen import hero_hw_dual_over as DO
        offs = DO.masks(cls, names, frames, grips, meta.get("hand_colours"), log)   # a dual class's off fist patches
        for n in offs:
            grips[n]["off"]["over"] = True
        need = ((3 if masks else 2) + (1 if offs else 0)) * bands   # body, fist, the over band (only with an `over`
        if need > MAX_ROWS:                                         # row) and the off-over band (the page's end)
            raise SystemExit(f"hero_hw_atlas: {cls}: {len(names)} frames need {need} band rows, over {MAX_ROWS}")
        waiting = sum(len(b_) for _k, b_ in tail)
        if len(rows) + waiting + need > MAX_ROWS or (fresh[d] and ids and not fresh[approved / ids[-1][:-3] / "hw"]):
            flush()
        body = [np.zeros((CELL, CELL * COLS, 4), np.uint8) for _ in range(bands)]
        fist = [np.zeros((CELL, CELL * COLS, 4), np.uint8) for _ in range(bands)]
        over = [np.zeros((CELL, CELL * COLS, 4), np.uint8) for _ in range(bands)] if masks else []
        for i, n in enumerate(names):
            b, c = i // COLS, i % COLS
            body[b][:, c * CELL:(c + 1) * CELL] = frames[n]
            for x, y in (grips.get(n) or {}).get("fist", []):
                fist[b][y, c * CELL + x] = frames[n][y, x]
            if n in masks:                           # HW-S: the fist's own px, at the same place as in the body cell
                over[b][:, c * CELL:(c + 1) * CELL][masks[n]] = frames[n][masks[n]]
        key = f"{cls}@hw"
        entries[key] = {"row": len(rows), "fistRow": len(rows) + bands, "cols": COLS, "cell": [CELL, CELL],
                        "footRow": FOOT, "texScale": 1, "inbetweens": True, "poses": names,
                        "grips": {n: _grip_entry(grips[n]) for n in names if n in grips}, "hwPage": len(pages)}
        if meta.get("moves") is not None:     # pass RA: the moves the sheet draws; `partial`: what is not imported yet
            entries[key]["moves"] = meta["moves"]
            if meta.get("partial"):
                entries[key]["partial"] = meta["partial"]
        if hold:
            entries[key]["bladeHold"] = {**hold[0], **({"overRow": len(rows) + 2 * bands} if masks else {})}
        rows += body + fist + over
        ids.append(key)
        if offs:
            tail.append((key, DO.band(names, frames, offs, COLS, CELL)))
    flush()
    return pages, entries, log
