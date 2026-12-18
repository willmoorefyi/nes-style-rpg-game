"""Pass HW-S (the sword hold; design 2026-12-13, section 4): the blade hold, the Python twin of
src/scenes/battle/weapon/bladeHold.ts, the fist mask cutter and the atlas side of the over band.

A class's hold table (gen/hero_hw_hold/<cls>.json, written by the solver) gives, per hero frame, where a blade of an
opted-in family (sword, katana) is held: `{x, y, a, z, over?, body, ...}` (native px in the cell, the angle index on the
32-angle grid, the layer, whether the fist is drawn over the hilt, the frame's body digest). The atlas build
(hero_hw_atlas.build) copies it into the sheet entry as

    "bladeHold": {"families": [...], "overRow": N, "frames": {"<frame>": {"x", "y", "a", "z", "over"?: true}}}

and writes each `over` frame's fist mask (`over_mask`, cut from the grip record gen/hero_hw_grip/<cls>.json and the
built frame) into a third band, the over band, at the frame's column. A class with no table (or an empty one) gets no
key and no band: its sheet is built exactly as before.

The hold is keyed by frame, not by animation: every in-scope frame has one weapon hand across the animations that
show it, so the live battle (which passes no animation) and the review sheets resolve the same row.
Twin functions: `hold_for` = bladeHoldFor, `hold_grip` = holdGrip. Read by hero_hw_poses.HoldAtlas.

Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" section 3): several tables a sheet, one a hold
group. The sword and katana table stays gen/hero_hw_hold/<cls>.json and the entry's own `families` / `frames`; a group's
table is gen/hero_hw_hold/<group>/<cls>.json ({class, version, group, families, mid?, minHead?, frames}) and becomes

    "bladeHold": {..., "groups": [{"name", "families", "mid"?, "minHead"?, "frames": {...}}]}       (by group name)

A group row may be keyed `<frame>@<animation>` (it wins inside that animation; its body and over cell are the
frame's) and may say `plant: true` (upright through the point, its foot on the ground: its table needs `minHead`).
`mid` is the fist's place along the weapon from its foot (a pole held at its middle). A frame's over cell is cut when
any table's row of it says `over` (one weapon hand a frame for every family: the cell is the hand's own px). With no
group directory the entry and the bands are exactly the sword pass's. Twins: `table_for` = holdTableFor, `hold_place`
= bladeGrip's `hold`; the placement itself (placeHold) is hero_hw_blade_place.place_hold.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

FAMILIES = ("sword", "katana")      # the families a table opts in unless it names its own
ANGLES = 32
STEP = 360 / ANGLES
HOLD_DIR, GRIP_DIR = "hero_hw_hold", "hero_hw_grip"     # beside gen/approved


def table_for(hold: dict | None, family: str | None) -> dict | None:
    """holdTableFor (HW-F): the table of the sheet that holds a weapon of `family`: the entry itself (sword, katana)
    or one of its `groups`; None when no table names the family."""
    if not hold or family is None:
        return None
    if family in hold["families"]:
        return hold
    return next((g for g in hold.get("groups") or [] if family in g["families"]), None)


def hold_for(hold: dict | None, family: str | None, frame: str, anim: str | None = None) -> dict | None:
    """bladeHoldFor: the sheet's hold row of `frame` for a weapon of `family`, or None (no `bladeHold` on the sheet,
    a family that is not opted in, a frame without a row: the recorded grip and the weapon hand rules apply).
    HW-F: inside animation `anim` a row keyed `<frame>@<anim>` wins over the frame's own."""
    table = table_for(hold, family)
    if table is None:
        return None
    row = table["frames"].get(f"{frame}@{anim}") if anim is not None else None
    return row if row is not None else table["frames"].get(frame)


def hold_place(hold: dict | None, family: str | None, frame: str, anim: str | None = None) -> dict | None:
    """bladeGrip's `hold` (HW-F): how the frame's row is placed, {plant?, mid?, minHead?} (the row's `plant`, its
    table's `mid` and `minHead`), or None when no row applies. An empty dict is the sword table's plain placement."""
    row = hold_for(hold, family, frame, anim)
    if row is None:
        return None
    table = table_for(hold, family)
    return {**({"plant": True} if row.get("plant") else {}), **{k: table[k] for k in ("mid", "minHead") if k in table},
            **({"mid": row["mid"]} if "mid" in row else {})}       # D-HW42: a row's own `mid` wins over its table's


def base_frame(key: str) -> str:
    """The frame of a row key (HW-F): `<frame>@<animation>` is a row of `<frame>` inside that animation."""
    return key.split("@")[0]


def hold_grip(row: dict) -> dict:
    """holdGrip: a hold row as a grip in the atlas form (the angle is the index's, so it is on the grid)."""
    a = int(row["a"]) % ANGLES
    return {"x": row["x"], "y": row["y"], "a": a, "angle": a * STEP, "z": row["z"]}


def body_digest(cell: np.ndarray) -> str:
    """The frame manifest's 8-hex digest of a body cell (hero_hw_frames._cell): a hold row and a grip record carry it,
    so a redrawn frame makes both stale."""
    from gen.hero_hw_frames import _cell
    return _cell(np.ascontiguousarray(cell))


def _grow8(m: np.ndarray) -> np.ndarray:
    """m and its 8-neighbours."""
    out = m.copy()
    out[1:] |= m[:-1]
    out[:-1] |= m[1:]
    side = out.copy()
    out[:, 1:] |= side[:, :-1]
    out[:, :-1] |= side[:, 1:]
    return out


def fist_piece(m: np.ndarray, fist) -> np.ndarray:
    """Ruling R11 (WP5b): of the hand px `m` inside a fist's box, only the 8-connected piece that contains the fist
    centre `fist` ([x, y], a px centre at +0.5), or, when the centre is on no hand px, the piece nearest to it. The
    box is a rectangle round the fist, so its edge also catches stray hand-colour px of a neighbouring part (the other
    hand, a cuff, the face); drawn over the weapon they were a second piece of mask beside the fist. Without a centre
    (or with no px) `m` is returned as it is.
    The piece is grown from the px nearest the centre (ties: the upper, then the left px; the px round a centre that
    sits on a px corner touch each other, so they are one piece whichever is taken)."""
    if fist is None or not m.any():
        return m
    ys, xs = np.nonzero(m)
    d = (xs + 0.5 - fist[0]) ** 2 + (ys + 0.5 - fist[1]) ** 2
    i = int(np.lexsort((xs, ys, d))[0])
    out = np.zeros(m.shape, bool)
    out[ys[i], xs[i]] = True
    while True:                                 # flood the piece: grow by 8-neighbours inside `m` until it stops
        grown = _grow8(out) & m
        if (grown == out).all():
            return out
        out = grown


def over_mask(cell: np.ndarray, rec: dict, hand_cols) -> np.ndarray:
    """The fist mask of one frame (design section 4): a bool array of the cell, True on the body px drawn again over
    the weapon. `cell`: the built frame (80 x 80 RGBA); `rec`: the frame's grip record
    ({"hands": {"lead" | "rear": {"vis", "fist": [x, y], "box": [x0, y0, x1, y1] inclusive}}, "weapon": {"hand"}, "over_extra":
    [{"rect": [x0, y0, x1, y1]}]}); `hand_cols`: the sheet's hand colours (approved battle.json `hand_colours`).

    The mask = the opaque px inside the weapon hand's box grown by 1 px that are hand-colour px or touch one
    (8-neighbour: the hand-colour mask of the whole cell dilated 1 px inside the opaque body, design section 2, so
    dither holes and the outline ring belong to the fist), of which only the fist's own piece is kept (ruling R11,
    `fist_piece`: the piece on the record's fist centre), plus the opaque px inside each `over_extra` rect. A hidden
    hand (or one with no box) has no fist mask. The mask does not depend on the grip point or the angle: it is the
    hand's own art. (The record tool's hero_hw_grip_snap.over_mask is the same rule on a bare box.)"""
    from gen.hero_hand import _mask
    opaque = cell[..., 3] > 0
    out = np.zeros(opaque.shape, bool)
    hand = (rec.get("hands") or {}).get((rec.get("weapon") or {}).get("hand")) or {}
    if hand.get("vis") != "hidden" and hand.get("box"):
        x0, y0, x1, y1 = (int(v) for v in hand["box"])
        grown = np.zeros(opaque.shape, bool)
        grown[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2] = True
        out |= fist_piece(opaque & grown & _grow8(_mask(cell, hand_cols)), hand.get("fist"))
    for extra in rec.get("over_extra") or []:
        x0, y0, x1, y1 = (int(v) for v in extra["rect"])
        out[max(0, y0):y1 + 1, max(0, x0):x1 + 1] |= opaque[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
    return out


def _load(d: Path, cls: str) -> dict | None:
    p = d / f"{cls}.json"
    return json.loads(p.read_text()) if p.exists() else None


def record_of(record: dict, frame: str) -> dict | None:
    """The grip record of `frame` with its hands: an alias record (`source: alias`, `of`: the frame it is a copy of)
    carries only its own `body` digest, so it takes its source's hands, weapon hand and extra regions."""
    rec = record.get(frame)
    if rec and "hands" not in rec and rec.get("of") in record:
        return {**record[rec["of"]], "body": rec.get("body")}
    return rec


def group_tables(hold_dir: Path, cls: str) -> list[tuple[str, dict]]:
    """HW-F: [(group, the class's table of that hold group)]: hold_dir/<group>/<cls>.json, by group name; a group
    with no table of the class, or an empty one, is left out."""
    dirs = sorted(d for d in hold_dir.iterdir() if d.is_dir()) if hold_dir.is_dir() else []
    return [(d.name, t) for d in dirs if (t := _load(d, cls)) and t.get("frames")]


def sheet_hold(cls: str, sheet_dir: Path, names: list[str], frames: dict[str, np.ndarray], hold_dir: Path,
               grip_dir: Path) -> tuple[dict, dict[str, np.ndarray]] | None:
    """The atlas side: (the sheet's `bladeHold` entry without `overRow`, {frame: its fist mask}) from the class's hold
    table and grip record, or None when the class has no table or an empty one. Every row is checked against the
    built frame (its `body` digest: a stale table refuses the build); an `over` row needs a `front` hold, a current
    record and a non-empty mask. `sheet_dir`: approved/<cls>/hw (its battle.json holds the hand colours).
    HW-F: with the class's group tables (`group_tables`) the entry also carries `groups`, each checked the same way;
    a class with group tables alone gets an entry with no sword rows (`families` empty)."""
    table = _load(hold_dir, cls)
    rows = (table or {}).get("frames") or {}
    groups = group_tables(hold_dir, cls)
    if not rows and not groups:
        return None

    def fail(frame: str, msg: str):
        raise SystemExit(f"hero_hw_blade: {cls}: {frame}: {msg}")

    record = (_load(grip_dir, cls) or {}).get("frames") or {}
    hand_cols = json.loads((sheet_dir / "battle.json").read_text()).get("hand_colours")
    masks: dict[str, np.ndarray] = {}

    def checked(rows: dict, planted: bool) -> dict:
        """The entry rows of one table, in the sheet's order (deterministic); their over masks go to `masks`."""
        out = {}
        order = sorted(rows, key=lambda k: (names.index(base_frame(k)) if base_frame(k) in names else -1, k))
        for key in order:
            r, n = rows[key], base_frame(key)           # HW-F: a `<frame>@<animation>` row is checked on its frame
            if n not in names:
                fail(key, "the hold table names a frame the sheet does not have")
            if r.get("z") not in ("front", "back") or not isinstance(r.get("a"), int) or not 0 <= r["a"] < ANGLES:
                fail(key, f"a hold row needs z front | back and an angle index 0..{ANGLES - 1}")
            digest = body_digest(frames[n])
            if r.get("body") != digest:
                fail(key, f"the hold row is stale (body {r.get('body')}, the built frame is {digest}): solve it again")
            e = {"x": r["x"], "y": r["y"], "a": r["a"], "z": r["z"]}
            if r.get("over"):
                # a back hold draws no mask: the whole body is already drawn over the weapon there
                if r["z"] != "front":
                    fail(key, "`over` on a back hold (the body already covers the hilt)")
                rec = record_of(record, n)
                if not rec or rec.get("body") != digest:
                    fail(key, "`over` needs a grip record of the built frame (gen/hero_hw_grip, same body digest)")
                if not hand_cols:
                    fail(key, "the sheet has no hand colours (approved battle.json `hand_colours`)")
                m = over_mask(frames[n], rec, hand_cols)
                if not m.any():
                    fail(key, "`over` on a frame whose fist mask is empty (a hidden hand, or no hand-colour px in its box)")
                masks[n] = m
                e["over"] = True
            if r.get("plant"):                          # HW-F: upright through the point, its foot on the ground
                if not planted:
                    fail(key, "`plant` in a table without `minHead` (the px of weapon a planted row needs above the fist)")
                e["plant"] = True
            out[key] = e
        return out

    entry = {"families": list(table.get("families") or FAMILIES) if rows else [], "frames": checked(rows, False)}
    if groups:
        entry["groups"] = [{"name": name, "families": list(t["families"]),
                            **{k: t[k] for k in ("mid", "minHead") if k in t},
                            "frames": checked(t["frames"], "minHead" in t)} for name, t in groups]
    return entry, masks
