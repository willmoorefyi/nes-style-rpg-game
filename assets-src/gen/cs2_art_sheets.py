"""The CS-2 pack's sheet import (gen/cs2_art_cut.py; the coordinator's rules 2026-12-07): the user's ChatGPT sprite
sheets (1536 x 1024 RGB on exact magenta) laid out by the pack's guide (`guides/layout.json`: numbered boxes, each
with its piece name). Every 8-connected non-magenta blob goes to the box it overlaps most (a piece may be several
blobs; magenta seen through a web's holes is transparency). A box's scale is its size over the piece's cell
footprint (48 native px a cell); the blobs are sampled on that grid, shifted into the box where they spill out (and
shrunk if larger), each native pixel taking the majority 15-bit colour of the render pixels it covers (transparent
when they are mostly background). Then every ON frame of an OFF / ON pair is realigned to its OFF: the best whole-px
shift, then the OFF's pixel wherever the two differ only slightly, so a pair is identical outside its changed part.
"""
from __future__ import annotations

import numpy as np

T = 48
KEY = np.array((255, 0, 255), np.int32)
# OFF -> ON (the brief's state pairs; the sconces are a lit / cold pair of the same lamp)
PAIRS = {"lamp_stand_full": "lamp_stand_taken", "lamp_seam_closed": "lamp_seam_open", "king_door_closed": "king_door_open",
         "moonstones_dormant": "moonstones_awake", "moonstep_plain": "moonstep_lit", "moonwell_sealed": "moonwell_open",
         "torch_rack_full": "torch_rack_taken", "web_whole": "web_burned", "great_web_whole": "great_web_burned",
         "brood_web_whole": "brood_web_burned", "elven_sconce_cold": "elven_sconce_lit",
         "beacon_tower": "beacon_tower_lit", "grotto_chain": "grotto_chain_taut"}
# floor props drawn high in their box: set on the cell's foot (2 px margin), as the house cutter's bottom alignment
FOOT = {"barrow_mound", "brood_nest", "woodcutter_tent", "guano_heap"}
# CS-2 fix (L13): secret doors drawn on the real wall: OFF piece -> (ON piece, the wall-face texture they sit on). The
# ON becomes an overlay of only its doorway (the pixels that differ from the OFF), the OFF only the doorway's seam (its
# outline, in the wall texture's darkest colour), so the map's own wall face shows through at its own texture phase
SECRET = {"lamp_seam_closed": ("lamp_seam_open", "barrow_wall_face")}
KEY_TOL = 60     # ChatGPT's anti-aliased magenta fringe: within this of (255, 0, 255) on every channel is background
NEAR = 40        # max per-channel difference that counts as "the same pixel, redrawn" (5 steps of 15-bit)
SHIFT = 4        # the realignment search, native px


def snap15(c: np.ndarray) -> np.ndarray:
    v = np.clip(np.round(c / 255.0 * 31.0), 0, 31).astype(np.int32)
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def label8(fg: np.ndarray) -> tuple[np.ndarray, int]:
    """8-connected components of a boolean mask by row runs and union-find; (labels 1..n, n)."""
    h, w = fg.shape
    parent: list[int] = [0]

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    runs: list[list[tuple[int, int, int]]] = []
    for y in range(h):
        row = fg[y]
        d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        cur = []
        prev = runs[-1] if runs else []
        j = 0
        for s, e in zip(starts, ends):
            parent.append(len(parent))
            rid = len(parent) - 1
            while j < len(prev) and prev[j][1] < s:           # previous runs ending before column s - 1
                j += 1
            k = j
            while k < len(prev) and prev[k][0] <= e:           # [ps, pe) and [s, e) touch 8-wise: ps <= e, pe >= s
                ra, rb = find(rid), find(prev[k][2])
                if ra != rb:
                    parent[max(ra, rb)] = min(ra, rb)
                k += 1
            cur.append((int(s), int(e), rid))
        runs.append(cur)
    lab = np.zeros((h, w), np.int32)
    roots: dict[int, int] = {}
    for y, cur in enumerate(runs):
        for s, e, rid in cur:
            r = find(rid)
            lab[y, s:e] = roots.setdefault(r, len(roots) + 1)
    return lab, len(roots)


def assign(rgb: np.ndarray, boxes: list[dict]) -> dict[int, np.ndarray]:
    """Box number -> the mask of the blobs that overlap it most (blobs touching no box are dropped)."""
    fg = ~np.all(np.abs(rgb.astype(np.int32) - KEY) <= KEY_TOL, axis=2)     # CS-2 fix: the fringe is background
    lab, n = label8(fg)
    inbox = np.zeros(rgb.shape[:2], np.int32)
    for b in boxes:
        x, y, w, h = b["box"]
        inbox[y:y + h, x:x + w] = b["n"]
    pair = np.stack([lab.ravel(), inbox.ravel()], 1)[fg.ravel()]
    counts: dict[int, dict[int, int]] = {}
    for (l, bn), c in zip(*np.unique(pair, axis=0, return_counts=True)):
        if bn:
            counts.setdefault(int(l), {})[int(bn)] = int(c)
    owner = np.zeros(n + 1, np.int32)
    for l, by in counts.items():
        owner[l] = max(by.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    own = owner[lab]
    return {b["n"]: (own == b["n"]) & fg for b in boxes}


def native(rgb: np.ndarray, mask: np.ndarray, box: list[int], cw: int, ch: int) -> tuple[np.ndarray, str]:
    """The box's blobs as an RGBA piece of cw x ch cells: sampled on the box's grid (shifted into the box, shrunk if
    larger), the majority 15-bit colour per native pixel."""
    bx, by, bw, bh = box
    s = max(bw / (cw * T), bh / (ch * T))
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    s = max(s, (x1 - x0) / (cw * T), (y1 - y0) / (ch * T))
    span_w, span_h = cw * T * s, ch * T * s
    ox = min(max(bx, x1 - span_w), x0) if x1 - x0 <= span_w else x0
    oy = min(max(by, y1 - span_h), y0) if y1 - y0 <= span_h else y0
    sn = snap15(rgb.astype(np.float32))
    out = np.zeros((ch * T, cw * T, 4), np.uint8)
    for ny in range(ch * T):
        sy0, sy1 = int(oy + ny * s), int(oy + (ny + 1) * s)
        if sy1 <= sy0:
            sy1 = sy0 + 1
        for nx in range(cw * T):
            sx0, sx1 = int(ox + nx * s), int(ox + (nx + 1) * s)
            if sx1 <= sx0:
                sx1 = sx0 + 1
            if sy0 < 0 or sx0 < 0:
                continue
            m = mask[sy0:sy1, sx0:sx1].reshape(-1)
            if not m.size or m.sum() * 2 <= m.size:
                continue
            cols, cnt = np.unique(sn[sy0:sy1, sx0:sx1].reshape(-1, 3)[m], axis=0, return_counts=True)
            out[ny, nx, :3] = cols[int(np.argmax(cnt))]
            out[ny, nx, 3] = 255
    moved = abs(ox - bx) > 0.5 or abs(oy - by) > 0.5
    return out, f"majority x{s:.3f}{' shifted into the box' if moved else ''}"


def realign(off: np.ndarray, on: np.ndarray) -> tuple[np.ndarray, float, tuple[int, int]]:
    """The ON frame shifted onto its OFF (the best whole-px shift) and given the OFF's pixel wherever the two differ
    only slightly; (ON, the share of the pair's opaque pixels that still differ, the shift)."""
    h, w = off.shape[:2]
    best = None
    for dy in range(-SHIFT, SHIFT + 1):
        for dx in range(-SHIFT, SHIFT + 1):
            sh = np.zeros_like(on)
            ys0, ys1, xs0, xs1 = max(0, dy), min(h, h + dy), max(0, dx), min(w, w + dx)
            sh[ys0:ys1, xs0:xs1] = on[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            a, b = off[..., 3] > 0, sh[..., 3] > 0
            diff = (a != b) | (a & b & (np.abs(off[..., :3].astype(int) - sh[..., :3]).max(-1) > NEAR))
            score = int(diff.sum()) + abs(dx) + abs(dy)
            if best is None or score < best[0]:
                best = (score, sh, (dx, dy))
    _, sh, shift = best
    a, b = off[..., 3] > 0, sh[..., 3] > 0
    near = a & b & (np.abs(off[..., :3].astype(int) - sh[..., :3]).max(-1) <= NEAR)
    sh[near] = off[near]
    changed = (a != b) | (a & b & np.any(off[..., :3] != sh[..., :3], axis=-1))
    union = int((a | b).sum()) or 1
    return sh, float(changed.sum()) / union, shift


def cs1_piece(name: str, approved) -> np.ndarray:
    """A CS-1 pack piece as RGBA (the OFF frame of the A1 leftover: false_wall_cracked)."""
    import json
    from PIL import Image
    meta = json.loads((approved / "town" / "cs1_sites.json").read_text())
    (x, y), (cw, ch) = meta["pieces"][name]["at"], meta["pieces"][name]["cells"]
    sheet = np.asarray(Image.open(approved / "town" / "cs1_sites.png").convert("RGBA"))
    return sheet[y * T:(y + ch) * T, x * T:(x + cw) * T].copy()


def secret(off: np.ndarray, on: np.ndarray, wall: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """L13: (the seam overlay, the doorway overlay) of a secret door whose OFF / ON renders are `off` / `on` (aligned)."""
    door = (off[..., 3] > 0) != (on[..., 3] > 0)
    door |= (on[..., 3] > 0) & np.any(np.abs(off[..., :3].astype(int) - on[..., :3]) > NEAR, axis=-1)
    opened = np.zeros_like(on)
    opened[door] = on[door]
    p = np.pad(door, 1)
    inner = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    rows = np.nonzero(door.any(1))[0]
    edge = door & ~inner
    if len(rows):
        edge[rows.max()] = False                      # no seam along the floor
    flat = wall.reshape(-1, 3)
    dark = flat[np.argmin(flat.astype(int).sum(1))]
    seam = np.zeros_like(off)
    seam[edge, :3] = dark
    seam[edge, 3] = 255
    return seam, opened


def sheet_pieces(recipe: dict, src, cells_of, approved, walls: dict | None = None) -> dict[str, tuple[np.ndarray, dict]]:
    """Every piece the recipe's sheets hold: name -> (RGBA at native size, its record), the pairs realigned."""
    import hashlib
    import io
    from PIL import Image
    out: dict[str, tuple[np.ndarray, dict]] = {}
    # CS art (2026-12-08): a later round's sheet (`round: 2`, the cs_art_fix jobs) replaces the pieces it redraws; the
    # earlier box stays recorded and is named in the piece's `replaces`
    for sid, rec in sorted((recipe.get("sheets") or {}).items(), key=lambda kv: (kv[1].get("round", 1), kv[0])):
        data = (src / rec["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != rec["sha256"]:
            raise SystemExit(f"{sid}: {rec['file']} does not match its recipe sha256")
        rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        masks = assign(rgb, rec["boxes"])
        for b in rec["boxes"]:
            ref = b["piece"] in (rec.get("reference") or ())    # a reference box (s2's copy of the CS-1 false wall)
            # a later round's box names its own footprint (the beacon tower: 1x2 in r2_icons, 2x3 in r3_beacon)
            cw, ch = (1, 1) if ref else tuple(b["cells"]) if rec.get("round", 1) >= 2 and b.get("cells") \
                else cells_of(b["piece"])
            if not masks[b["n"]].any():
                raise SystemExit(f"{sid} box {b['n']} ({b['piece']}): no blob")
            arr, method = native(rgb, masks[b["n"]], b["box"], cw, ch)
            if b["piece"] in FOOT:
                rows = np.nonzero(arr[..., 3].any(1))[0]
                drop = arr.shape[0] - 3 - int(rows.max())
                if drop > 0:
                    arr = np.concatenate([np.zeros((drop, *arr.shape[1:]), np.uint8), arr[:-drop]])
                    method += f"; set on its foot ({drop} px down)"
            key = ("_ref_" if ref else "") + b["piece"]
            prev = out.get(key)
            out[key] = (arr, {"source": "render", "cells": [cw, ch], "sheet": sid, "box": b["n"],
                              "sha256": rec["sha256"], "size": [rgb.shape[1], rgb.shape[0]], "method": method,
                              **({"replaces": f"{prev[1]['sheet']} box {prev[1]['box']}"} if prev else {})})
    pairs = dict(PAIRS)
    if "false_wall_stone_pressed" in out and "_ref_false_wall_cracked_copy" in out:
        # the A1 leftover: the pressed stone is the user's change against their own copy of the CS-1 wall, so only the
        # pixels where it differs from that copy (after the best shift) are laid onto the CS-1 piece itself
        base = cs1_piece("false_wall_cracked", approved)
        pressed, _, shift = realign(out["_ref_false_wall_cracked_copy"][0], out["false_wall_stone_pressed"][0])
        refc = out["_ref_false_wall_cracked_copy"][0]
        a, b = refc[..., 3] > 0, pressed[..., 3] > 0
        delta = (a != b) | (a & b & np.any(refc[..., :3] != pressed[..., :3], axis=-1))
        merged = base.copy()
        merged[delta] = pressed[delta]
        out["false_wall_stone_pressed"] = (merged, {**out["false_wall_stone_pressed"][1], "pair": "cs1 false_wall_cracked",
                                                    "changed": round(float(delta.sum()) / (48 * 48), 4),
                                                    "shift": list(shift), "method": out["false_wall_stone_pressed"][1]["method"]
                                                    + "; the change against the sheet's copy laid onto the CS-1 piece"})
    out.pop("_ref_false_wall_cracked_copy", None)
    for off, on in pairs.items():
        if off in out and on in out:
            arr, share, shift = realign(out[off][0], out[on][0])
            out[on] = (arr, {**out[on][1], "pair": off.lstrip("_").replace("cs1_", "cs1 "),
                             "changed": round(share, 4), "shift": list(shift)})
    for off, (on, wall) in SECRET.items():
        if off in out and on in out and walls and wall in walls:
            seam, opened = secret(out[off][0], out[on][0], walls[wall])
            out[off] = (seam, {**out[off][1], "method": out[off][1]["method"] + f"; a secret door: its seam only, on {wall}"})
            out[on] = (opened, {**out[on][1], "method": out[on][1]["method"] + f"; a secret door: its doorway only, on {wall}"})
    return out


def textures(recipe: dict, src) -> dict[str, tuple[np.ndarray, dict]]:
    """The recipe's place-type textures (floors 192 x 192, wall faces 192 x 96): name -> (RGB, record); each a file
    of its own, so one can be swapped by replacing its file and re-recording it."""
    import hashlib
    from PIL import Image
    out = {}
    for name, rec in sorted((recipe.get("textures") or {}).items()):
        data = (src / rec["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != rec["sha256"]:
            raise SystemExit(f"texture {name}: {rec['file']} does not match its recipe sha256")
        rgb = np.asarray(Image.open(src / rec["file"]).convert("RGB"))
        if rgb.shape[1] != 192 or rgb.shape[0] not in (96, 192):
            raise SystemExit(f"texture {name}: {rgb.shape[1]}x{rgb.shape[0]}, not 192 x 192 or 192 x 96")
        out[name] = (snap15(rgb.astype(np.float32)), {k: rec[k] for k in rec if k != "file"} | {"file": rec["file"]})
    return out
