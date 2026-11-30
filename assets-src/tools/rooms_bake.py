"""Rooms with doors (PT3-R1, docs/PLAYTEST_PT3_PLAN.md R1; the runtime is src/scenes/exploration/FieldRooms.ts).

A map source's `rooms: [{id, rects: [[x0, y0, x1, y1], ...], doors: [{x, y, doorArt?: {closed, open}}]}]` is checked
and copied into the compiled map (`compiled`), and baked (`bake`, from `build_hooks.bake_rooms`, after
`build_map.write` cleared the folder):

- one roof overlay per room, `<out>/<map>/roof_<room>.png`: the room's roof cells (its rect cells and the wall-face
  cells `F` straight above each rect column, its back wall) drawn as the map's wall top (`roof_ground`, default `W`),
  in the map's own pixel frame like a patch overlay (a raster compile of the map with those cells walled over and the
  objects on them left out), opaque exactly on the roof cells; the compiled room gets `roof`, the overlay's box;
- the door frames, `<out>/<map>/door_<part>.png`, one cell each: the approved AR dungeon props (pass AR; no new art)
  at half size (2x2 cells -> 1, box-filtered, binary alpha, 15-bit colours): `door_iron` the iron door (a locked
  door: a gate on the cell), `door_plain` the bar gate (an unlocked door) and `door_open` the open arch (the
  portcullis' raised frame, its opening dark), shown while someone stands in the door.

A door without `doorArt` takes `door_iron` / `door_open` when a key-item gate stands on it, else `door_plain` /
`door_open`.
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kit import Kit

# a door frame part -> the AR prop (props_ar sheet, 2x2 cells) it is cut from
DOOR_PROPS = {"door_iron": "iron_door", "door_plain": "bar_gate", "door_open": "portcullis_open"}
LOCKED_ART = {"closed": "door_iron", "open": "door_open"}
PLAIN_ART = {"closed": "door_plain", "open": "door_open"}


def _cells(rect) -> list[tuple[int, int]]:
    x0, y0, x1, y1 = rect
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def _beside(rect, x: int, y: int) -> bool:
    """On the rect's border, or the cell just outside an edge (not a corner diagonal)."""
    x0, y0, x1, y1 = rect
    if x0 <= x <= x1 and y0 <= y <= y1:
        return x in (x0, x1) or y in (y0, y1)
    return (x0 <= x <= x1 and y in (y0 - 1, y1 + 1)) or (y0 <= y <= y1 and x in (x0 - 1, x1 + 1))


def roof_cells(room: dict, rows: list[str]) -> list[tuple[int, int]]:
    """The cells a room's roof covers: its rect cells and, over each rect column, the wall-face cells straight above."""
    out = set()
    for r in room["rects"]:
        out.update(_cells(r))
        x0, y0, x1, _ = r
        for x in range(x0, x1 + 1):
            y = y0 - 1
            while y >= 0 and rows[y][x] == "F":
                out.add((x, y))
                y -= 1
    return sorted(out, key=lambda c: (c[1], c[0]))


def compiled(src: dict) -> list[dict]:
    """The checked compiled `rooms` (a bad room fails the compile): rects on the map, doors on a rect's border or just
    outside it, rooms disjoint, ids unique; each door's `doorArt` filled in and each room's roof box."""
    import build_map as BM  # noqa: PLC0415
    rows = src["ground"].rstrip("\n").split("\n")
    hgt, wid = len(rows), len(rows[0])
    gates = {(g["x"], g["y"]) for g in src.get("keyItemGates") or []}
    owner: dict[tuple[int, int], str] = {}
    out = []
    for i, room in enumerate(src.get("rooms") or []):
        rid = room.get("id")
        if not isinstance(rid, str) or not rid or set(room) - {"id", "rects", "doors"}:
            raise BM.MapError(f"rooms[{i}]: expected {{id, rects, doors}}, got {room!r}")
        rects = [list(r) for r in room.get("rects") or []]
        if not rects or not all(len(r) == 4 and 0 <= r[0] <= r[2] < wid and 0 <= r[1] <= r[3] < hgt for r in rects):
            raise BM.MapError(f"room {rid}: rects {rects} must be [x0, y0, x1, y1] boxes on the {wid}x{hgt} map")
        doors = []
        for d in room.get("doors") or []:
            x, y = d["x"], d["y"]
            if not any(_beside(r, x, y) for r in rects) or \
                    any(r[0] < x < r[2] and r[1] < y < r[3] for r in rects):
                raise BM.MapError(f"room {rid}: door ({x}, {y}) is not on a rect's border or just outside it")
            art = d.get("doorArt") or (LOCKED_ART if (x, y) in gates else PLAIN_ART)
            doors.append({"x": x, "y": y, "doorArt": dict(art)})
        if not doors:
            raise BM.MapError(f"room {rid}: no doors")
        cells = {c for r in rects for c in _cells(r)} | {(d["x"], d["y"]) for d in doors}
        for c in cells:
            if c in owner:
                raise BM.MapError(f"rooms {owner[c]} and {rid} overlap at {c}")
            owner[c] = rid
        roof = roof_cells({"rects": rects}, rows)
        box = [min(x for x, _ in roof), min(y for _, y in roof), max(x for x, _ in roof), max(y for _, y in roof)]
        out.append({"id": rid, "rects": rects, "doors": doors, "roof": box})
    return out


def door_image(kit: "Kit", part: str):
    """A door frame (one cell, T px): its AR prop's 2x2 cells at half size, binary alpha, 15-bit colours."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    import build_map as BM  # noqa: PLC0415
    from waterline import snap15  # noqa: PLC0415
    t = BM.T
    prop = DOOR_PROPS[part]
    full = Image.new("RGBA", (2 * t, 2 * t))
    for r in range(2):
        for c in range(2):
            cell = kit.part(f"ar_{prop}_{r}_{c}").convert("RGBA")
            full.paste(cell, (c * t, r * t), cell)
    # premultiplied box filter: the transparent pixels' colour never bleeds into the edge
    a = np.asarray(full, np.float64)
    pre = np.dstack([a[..., :3] * a[..., 3:4] / 255.0, a[..., 3]])
    small = np.asarray(Image.fromarray(pre.round().astype(np.uint8), "RGBA").resize((t, t), Image.BOX), np.float64)
    alpha = small[..., 3]
    keep = alpha >= 128
    rgb = np.where(keep[..., None], small[..., :3] * 255.0 / np.maximum(alpha, 1)[..., None], 0)
    img = np.zeros((t, t, 4), np.uint8)
    img[..., :3] = np.where(keep[..., None], snap15(np.clip(rgb, 0, 255)), 0)
    img[..., 3] = np.where(keep, 255, 0)
    return Image.fromarray(img, "RGBA")


def bake(map_id: str, src: dict, kit: "Kit", out_dir: Path) -> list[str]:
    """Write each room's roof overlay and every door frame its doors name; returns the written paths in order."""
    rooms = compiled(src)
    if not rooms:
        return []
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    import build_map as BM  # noqa: PLC0415
    rows = src["ground"].rstrip("\n").split("\n")
    hgt, wid = len(rows), len(rows[0])
    wall = src.get("roof_ground", "W")
    d = Path(out_dir) / map_id
    d.mkdir(parents=True, exist_ok=True)
    written = []
    for room in rooms:
        cells = roof_cells(room, rows)
        g = [list(r) for r in rows]
        for x, y in cells:
            g[y][x] = wall
        keep = [o for o in src.get("objects") or [] if not set(BM.footprint(o)) & set(cells)]
        rsrc = {**src, "ground": "\n".join("".join(r) for r in g) + "\n", "objects": keep}
        x0, y0, x1, y1 = room["roof"]
        c0, r0 = x0 // BM.CHUNK * BM.CHUNK, y0 // BM.CHUNK * BM.CHUNK
        c1, r1 = min(wid, (x1 // BM.CHUNK + 1) * BM.CHUNK) - 1, min(hgt, (y1 // BM.CHUNK + 1) * BM.CHUNK) - 1
        validate, BM.validate = BM.validate, (lambda s, c: None)    # art only: the base compile ran the checks
        try:
            c = BM.compile_map(rsrc, kit, check_interiors=False, raster=[(c0, r0, c1, r1)])
        finally:
            BM.validate = validate
        t = BM.T
        img = np.zeros(((y1 - y0 + 1) * t, (x1 - x0 + 1) * t, 4), np.uint8)
        for x, y in cells:
            img[(y - y0) * t:(y - y0 + 1) * t, (x - x0) * t:(x - x0 + 1) * t, :3] = c.below[y * t:(y + 1) * t,
                                                                                            x * t:(x + 1) * t]
            img[(y - y0) * t:(y - y0 + 1) * t, (x - x0) * t:(x - x0 + 1) * t, 3] = 255
        del c
        path = d / f"roof_{room['id']}.png"
        Image.fromarray(img).save(path, optimize=True)
        written.append(path)
    parts = sorted({p for room in rooms for door in room["doors"] for p in door["doorArt"].values()})
    for part in parts:
        if part not in DOOR_PROPS:
            raise BM.MapError(f"door art {part!r}: expected one of {', '.join(DOOR_PROPS)}")
        path = d / f"{part}.png"
        door_image(kit, part).save(path, optimize=True)
        written.append(path)
    return [p.resolve().relative_to(BM.ROOT).as_posix() if p.resolve().is_relative_to(BM.ROOT) else p.resolve().as_posix()
            for p in written]


def passthrough(src: dict, out: dict) -> None:
    """The compiled `rooms` and, beside the chunks, `art.roofs` (room id -> overlay) and `art.doors` (part -> frame)."""
    rooms = compiled(src)
    if not rooms:
        return
    out["rooms"] = rooms
    art = out.get("art")
    if isinstance(art, dict) and art.get("below"):
        folder = art["below"][0].rsplit("/", 1)[0]
        art["roofs"] = {r["id"]: f"{folder}/roof_{r['id']}.png" for r in rooms}
        art["doors"] = {p: f"{folder}/{p}.png"
                        for p in sorted({p for r in rooms for dr in r["doors"] for p in dr["doorArt"].values()})}
