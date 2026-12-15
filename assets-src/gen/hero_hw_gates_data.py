"""Pass HW-S (sword hold, WP4): what the gates judge, read from a checkout through its own placement twin.

`load(gen, root, intent, records_dir, tables_dir, classes, weapons, today)` gives one dict a class for
hero_hw_gates_table.judge (which never opens a file):

  cls, mode   `table`: a hold table is judged; `today`: the placements the checkout draws now, no table
  families    the families the table opts in
  data        hero_hw_solve_inputs.class_data: the solver's own view of the class (ctx with the limits and the art
              shapes, the frames with their record, masks and today's placements, the aliases, idle's hand)
  rows        {frame: the hold row}. `today`: a row made of what the twin draws for the longest shape
  placed      {frame: {weapon id: {x, y, a, z, moved} or None}}: where the twin (hero_hw_poses.HoldAtlas.placement, with
              the table as the sheet's `bladeHold`) puts each art shape: the grip point the weapon frame's own grip
              lands on, the frame index, the layer; `moved`: the ground rule moved it. So the gates judge what is drawn
  over        {frame: the px drawn over a `front` weapon}: the atlas's over cell when the sheet is built with the over
              band (`band`; `over_rgba`: the cell itself), else the cell the build would cut
              (hero_hw_blade.over_mask) for an `over` row; `today`: the fist patch the twin draws now
  cut         {frame: hero_hw_blade.over_mask of a front, drawn hand} (None: back or hidden): what the cell must be
  cells, raw  {frame: the body cell (RGBA)}, {frame: its hand-colour px, not grown}
  layer       {frame: {hand, hand_z, exc, why, hands, r5}}: the weapon hand, its layer, the frame's weaponHands `z`
              exception and whether it has a `why`, the hands of every animation that shows the frame, ruling R5's
              one layer (hero_hw_solve_inputs.Inputs.r5) or None
  bodies      {frame: the atlas digest of its body cell}; faults: what makes a frame unusable (no or stale record)
  old_patch   (G11, ruling R12) {frame: the px box [x0, y0, x1, y1] of the fist patch the game drew over the weapon
              BEFORE any blade hold (the fist band's patch at today's placement), or None where it drew none}
  shape_of, own, shows  (G11, ruling R4) {weapon id: its art shape}, {frame: its own animation
              (hero_hw_hands.hand_anim_of)}, {frame: the weaponHands animations that list it}

`weapons`: judge these weapon ids instead of every sword and katana art shape the class can equip (a baseline run).
A table is judged on a twin that knows the blade hold (WP2). A sheet already built with `bladeHold` is judged as built
(its rows must be the table's: G10); otherwise the table is set on the in-memory sheet entry, no file is touched.
HW-F (the weapon families): `intent` may be a hold group's table (hero_hw_solve_groups.load). Its tables are then the
sheet's `bladeHold.groups` entry of that name (built, or set in memory); a row key may be `<frame>@<animation>` (its
frame's cell and record inside that animation); a planted row is `placed` at its own point when the twin stands the
weapon where hero_hw_gates_rules.plant_top does; `over_other` = the frames whose over cell another table of the sheet
also cuts (G8 `empty`: the cell may hold px for another group's row); `group_rows` = {family: the row keys} of the
sheet's other built tables (G11: a tile of such a row is that group's check's to judge).
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

import numpy as np

CELL = 80


def _shapes_of(inp, weapons: list[str]) -> list[dict]:
    """The art shapes of the named weapons, whoever can equip them (hero_hw_solve_inputs.Inputs.shapes' form)."""
    page = np.asarray(inp.at.wpage)[..., 3] > 0
    out = []
    for wid in weapons:
        w = inp.at.w["weapons"][wid]
        px = [np.nonzero(page[y:y + h, x:x + ww]) for x, y, ww, h, _gx, _gy in w["frames"]]
        out.append({"id": wid, "shape": w["shape"], "frames": w["frames"], "px": px})
    return sorted(out, key=lambda s: -s["frames"][0][4])


def _anim(at, hands_mod, name: str) -> tuple[str, str | None]:
    """(hero frame, the animation it is judged in) of a row key (HW-F: `<frame>@<animation>`, else its own)."""
    pose, own = name.partition("@")[::2]
    return pose, own or hands_mod.hand_anim_of(at.hands, pose, None)


def _placed(gen, at, hands_mod, cls: str, name: str, shape: dict, row: dict | None = None, ctx: dict | None = None) -> dict | None:
    """Where the twin puts `shape` on the row key's frame. `row`: the table's row (None in `today` mode: the placement
    is read as the solver reads today's, hero_hw_solve_today.today, planted or not)."""
    pose, anim = _anim(at, hands_mod, name)
    p = at.placement(cls, pose, shape["id"], anim)
    if p is None:
        return None
    if row is None:
        t = gen.hero_hw_solve_today.today(at, cls, pose, anim, shape)
        return t and {**t, "moved": bool(p[4])}
    if row.get("plant"):
        # HW-F: a planted row is not drawn with a grip point on its point; the twin agrees with it when it stands
        # the weapon exactly where the rules do (plant_top). `moved` False: a mismatch is the twin's (G10)
        top = gen.hero_hw_gates_rules.plant_top(ctx, shape, row["x"], row["y"], row["a"])
        ok = top is not None and int(p[0]) == row["a"] and (p[1][0], p[1][1]) == top
        return {"a": int(p[0]), "x": row["x"] if ok else None, "y": row["y"] if ok else None, "z": p[2], "moved": False}
    f = shape["frames"][p[0]]
    moved = bool(p[4])
    if (ctx or {}).get("model"):
        # HW-F: a group's row may be drawn off the art's own grip point (`mid`), which the twin also calls moved;
        # G7 asks whether the GROUND RULE moved it: the same placement with the rule off
        rule, at.rule = at.rule, None
        try:
            q = at.placement(cls, pose, shape["id"], anim)
        finally:
            at.rule = rule
        moved = (q[0], q[1]) != (p[0], p[1])
    return {"a": int(p[0]), "x": round(p[1][0] + f[4], 2), "y": round(p[1][1] + f[5], 2), "z": p[2], "moved": moved}


def _drawn_fist(at, hands_mod, cls: str, name: str, weapon: str) -> np.ndarray:
    """The alpha of the fist layer the twin draws over the weapon on this frame (its `_layers`)."""
    name, anim = _anim(at, hands_mod, name)
    was, at.anim = at.anim, anim
    try:
        _body, fist, g, _w = at._layers(cls, name, weapon)
    finally:
        at.anim = was
    m = np.asarray(fist)[..., 3] > 0
    return m if g and g.get("z") == "front" else np.zeros_like(m)


def load(gen, root: Path, intent: dict, records_dir: Path, tables_dir: Path | None, classes: list[str] | None,
         weapons: list[str] | None = None, today: bool = False) -> tuple[list[dict], list[str], object]:
    """([one dict a class], notes, the judged twin). `today`: every class of `classes` (default: every class with a record); else
    every class with a table under `tables_dir`."""
    SI = gen.hero_hw_solve_inputs
    group = intent.get("group")                        # HW-F: the hold group judged (None: the sword tables)
    inp = SI.Inputs(root).use(intent)                  # today's twin: the placements before any blade hold
    if weapons:
        inp.shapes = lambda cls, families: gen.hero_hw_solve_today.shaped(_shapes_of(inp, weapons), inp.mid)
    HN = importlib.import_module("gen.hero_hw_hands")
    at = importlib.import_module("gen.hero_hw_poses").HoldAtlas()      # the judged twin
    have = sorted(p.stem for p in tables_dir.glob("*.json") if p.name != "report.json") \
        if tables_dir and tables_dir.is_dir() and not today else []
    names = [c for c in (classes or inp.classes()) if today or c in have] if (today or classes) else have
    out, notes = [], []
    for cls in names:
        records = SI.load_records(records_dir, cls)
        if records is None:
            notes.append(f"{cls}: no grip record in {records_dir}")
            continue
        table = None if today else json.loads((tables_dir / f"{cls}.json").read_text())
        if group and not inp.shapes(cls, intent["families"]):
            continue                                   # HW-F: the class equips no weapon of the group
        data, faults = inp.class_data(cls, intent, records)
        e = at.entry(cls)
        band, over_other, group_rows = False, set(), {}
        if table is not None:
            if not hasattr(at, "blade"):
                raise SystemExit(f"hero_hw_gates: the twin of {root} has no blade hold (WP2): judge the table against "
                                 "a checkout that has it")
            hold = e.get("bladeHold")
            built = hold if not group else next((g for g in (hold or {}).get("groups") or [] if g["name"] == group), None)
            band = bool(built and "overRow" in hold)
            if not built:                              # not built into the atlas yet: the table on the in-memory entry
                mem = {"families": table["families"], "frames": {
                    n: {k: r[k] for k in ("x", "y", "a", "z") + tuple(k for k in ("over", "plant") if r.get(k))}
                    for n, r in table["frames"].items()}}
                if group:                              # HW-F: as one more group of the sheet's hold
                    hold = e.setdefault("bladeHold", {"families": [], "frames": {}})
                    built = {"name": group, **{k: table[k] for k in ("mid", "minHead") if k in table}, **mem}
                    hold["groups"] = (hold.get("groups") or []) + [built]
                    built = None
                else:
                    e["bladeHold"] = mem
            else:                                      # G8 `empty`: the over cells another table of the sheet cuts too
                rest = [t for t in [hold] + (hold.get("groups") or []) if t is not built]
                over_other = {k.split("@")[0] for t in rest for k, r in t["frames"].items() if r.get("over")}
                group_rows = {fam: set(t["frames"]) for t in rest for fam in t["families"]}     # G11: theirs to judge
        elif "bladeHold" in e:
            del e["bladeHold"]                         # `today`: the placement without any hold (in memory only)
        colours = json.loads((root / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["hand_colours"]
        c = {"cls": cls, "mode": "today" if today else "table", "data": data, "faults": faults, "band": band,
             "families": (table or intent)["families"],
             "rows": {}, "placed": {}, "over": {}, "over_rgba": {}, "cut": {}, "cells": {}, "raw": {}, "layer": {},
             "bodies": {}, "shape_of": {wid: w.get("shape") for wid, w in at.w["weapons"].items()}, "own": {}, "shows": {},
             "old_patch": {}, "over_other": over_other, "group_rows": group_rows,
             "built": None if table is None or not band else built["frames"]}
        shapes = data["ctx"]["shapes"]
        spec = at.hands["classes"][cls]
        every = list(data["frames"]) + list(data["aliases"])
        for name in every:
            pose, anim = _anim(at, HN, name)           # HW-F: a key `<frame>@<animation>` is that frame in that animation
            cell = inp.cell(cls, pose)
            c["cells"][name], c["bodies"][name] = cell, SI.body_digest(cell)
            row = None if table is None else table["frames"].get(name) or {}
            c["placed"][name] = {s["id"]: _placed(gen, at, HN, cls, name, s, row, data["ctx"]) for s in shapes}
            col = np.asarray(colours, np.uint8).reshape(-1, 3)
            c["raw"][name] = (cell[..., 3] > 0) & (cell[..., :3][..., None, :] == col[None, None]).all(-1).any(-1)
            # (a plain key is not drawn in an animation that shows its frame under a key of its own)
            c["own"][name], c["shows"][name] = anim, [anim] if "@" in name else [
                a for a, fr in at.hands["animations"].items() if name in fr and f"{name}@{a}" not in every]
            o = ((spec.get(anim) or {}).get("frames") or {}).get(pose) or {}
            hand = (spec.get(anim) or {}).get("weaponHand")
            c["layer"][name] = {"hand": hand, "hand_z": "back" if o.get("inferred") or not hand else HN.layer_of_hand(hand),
                                "exc": o.get("z"), "why": bool(o.get("why")), "r5": inp.r5(cls, name),
                                "hands": sorted({spec[a]["weaponHand"] for a, fr in at.hands["animations"].items()
                                                 if pose in fr and a in spec})}
        for name in every:
            src = data["aliases"][name]["of"] if name in data["aliases"] else name
            fr = data["frames"][src]
            first = next((p for p in c["placed"][name].values() if p), None)
            if table is not None:
                row = table["frames"].get(name)
            else:                                      # `today`: the row is what the twin draws for the longest shape
                row = first and {**{k: first[k] for k in ("x", "y", "a", "z")}, "keep": True, "body": c["bodies"][name],
                                 "over": bool(first["z"] == "front" and not fr["hidden"]),
                                 **({"plant": True} if first.get("plant") else {})}
            if row is None:
                continue
            c["rows"][name] = row
            front = row["z"] == "front" and not fr["hidden"]
            if today:
                c["over"][name] = _drawn_fist(at, HN, cls, name, shapes[0]["id"])
                continue
            if row.get("keep") and front:              # R12: the old patch's box (inp.at: the twin without the hold)
                ys, xs = np.nonzero(_drawn_fist(inp.at, HN, cls, name, shapes[0]["id"]))
                c["old_patch"][name] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
            HB = importlib.import_module("gen.hero_hw_blade")
            rec = HB.record_of(records["frames"], name.split("@")[0])
            c["cut"][name] = HB.over_mask(c["cells"][name], rec, colours) if front and rec else None
            if band:
                i = e["poses"].index(name.split("@")[0])
                col_, r_ = i % e["cols"], e["bladeHold"]["overRow"] + i // e["cols"]
                page = np.asarray(at._page(e["page"]))
                c["over_rgba"][name] = page[r_ * CELL:(r_ + 1) * CELL, col_ * CELL:(col_ + 1) * CELL]
                c["over"][name] = c["over_rgba"][name][..., 3] > 0
            else:
                cut = c["cut"][name]
                c["over"][name] = cut if cut is not None and row.get("over") else np.zeros((CELL, CELL), bool)
        out.append(c)
    if not today and tables_dir and classes:
        notes += [f"{c}: no hold table in {tables_dir}" for c in classes if c not in have]
    return out, notes, at


def cases(gen, at, cs: list[dict]) -> list[dict]:
    """G10's cases for the runtime's side (tests/data/hwBladeGates.test.ts): every class x art shape x hold row, with
    no animation and inside each animation that shows the frame, as the twin places it: {cls, weapon, frame, anim,
    index, x, y (the weapon image's top-left, cell native px), z, over (the twin draws the over cell)}."""
    out = []
    for c in cs:
        for key in c["rows"]:
            # HW-F: a key `<frame>@<animation>` is judged inside that animation alone, and its frame's plain row not
            name, own = key.partition("@")[::2]
            anims = [own] if own else [None] + [a for a, fr in at.hands["animations"].items()
                                              if name in fr and f"{name}@{a}" not in c["rows"]]
            for s in c["data"]["ctx"]["shapes"]:
                for anim in anims:
                    p = at.placement(c["cls"], name, s["id"], anim)
                    if p is not None:
                        out.append({"cls": c["cls"], "weapon": s["id"], "frame": name, "anim": anim, "index": int(p[0]),
                                    "x": p[1][0], "y": p[1][1], "z": p[2],
                                    "over": bool(p[2] == "front" and c["over"][key].any())})
    return out
