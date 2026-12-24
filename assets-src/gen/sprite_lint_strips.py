"""sprite_lint's review strips (one PNG per flagged sheet: a row per flagged sequence, frames side by side, labelled,
flagged frames outlined red for an error and orange for a warning) and its approved-sheet reader (`--sheet DIR`: the
drawn keys of an approved monster or hero sheet before the atlas build)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BG, LABEL = (58, 58, 76, 255), (235, 235, 235, 255)
EDGE = {"error": (230, 40, 40, 255), "warn": (245, 160, 30, 255)}
LABEL_H = 14

# approved-sheet pose names -> atlas frame names (monster_sheet.py's MSR poses, the hero sheets' battle poses)
POSE_FRAME = {"idle": "idle", "ready": "idle", "wind": "atk_wind2", "swing": "atk_mid", "attack": "attack",
              "follow": "atk_follow", "raise": "attack_raise", "hurt": "hurt", "cast": "cast", "special": "special",
              "charge": "charge", "kneel": "kneel", "down": "kneel"}
# pass HW sheets (approved/<class>/hw): the drawn profile keys stand in the attack slots; every other key by its name
HW_FRAME = {"ready": "idle", "slash_wind": "atk_wind2", "slash_strike": "attack", "slash_follow": "atk_follow",
            "heavy_raise": "attack_raise", "heavy_strike": "atk_swing", "punch_jab": "special"}


def write_strip(path: Path, sid: str, frames: dict[str, np.ndarray], sequences: dict[str, list[str]],
                flags: dict[str, list[dict]]) -> Path | None:
    rows = [seq for seq, names in sequences.items() if any(n in flags for n in names[1:])]
    if not rows:
        rows = [seq for seq in sequences if any(n in flags for n in sequences[seq])][:1]
    extra = [f for f in flags if not any(f in sequences[r] for r in rows)]
    lines = [sequences[r] for r in rows] + ([["idle"] + extra] if extra else [])
    if not lines:
        return None
    h, w = next(iter(frames.values())).shape[:2]
    sc = 3 if h <= 128 else 2
    cw, ch = w * sc + 4, h * sc + LABEL_H + 4
    im = Image.new("RGBA", (cw * max(len(x) for x in lines), ch * len(lines) + LABEL_H), BG)
    d = ImageDraw.Draw(im)
    d.text((2, 1), sid, fill=LABEL)
    for r, names in enumerate(lines):
        for c, name in enumerate(names):
            x, y = c * cw, LABEL_H + r * ch
            fr = Image.fromarray(frames[name]).resize((w * sc, h * sc), Image.NEAREST)
            im.alpha_composite(fr, (x + 2, y + LABEL_H + 2))
            fl = flags.get(name, [])
            sev = "error" if any(f["severity"] == "error" for f in fl) else ("warn" if fl else None)
            tag = name + (" " + ",".join(sorted({f["check"] for f in fl})) if fl else "")
            d.text((x + 3, y + 1), tag, fill=EDGE[sev] if sev else LABEL)
            if sev:
                d.rectangle([x + 1, y + LABEL_H + 1, x + cw - 2, y + ch - 2], outline=EDGE[sev], width=2)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    return path


def dir_id(d: Path) -> str:
    """The id of a sheet directory with no `character`: its path under `approved/` (`warrior/hw`, the allow list's
    key), else its name. A bare `hw` for every class made several HW sheets of one run share one result."""
    parts = d.resolve().parts
    if "approved" in parts:
        i = len(parts) - 1 - parts[::-1].index("approved")
        if i + 1 < len(parts):
            return "/".join(parts[i + 1:])
    return d.name


def unique_id(sid: str, taken) -> str:
    """`sid`, or `sid@2`, `sid@3` ... when a sheet of this run already has it (results are keyed by the id)."""
    n, out = 1, sid
    while out in taken:
        n += 1
        out = f"{sid}@{n}"
    return out


def strip_path(root: Path, sid: str) -> Path:
    """The strip file of a sheet id: flat in `root`, a directory id's `/` written `_` (`warrior_hw.png`)."""
    return root / f"{sid.replace('/', '_')}.png"


def read_sheet_dir(d: Path) -> tuple[str, dict[str, np.ndarray], bool]:
    """(id, {frame: native RGBA}, floating) from an approved sheet directory (the id: its sheets' `character`, else
    `dir_id`): every `<sheet>.json` with `grid`,
    `layout` and `poses` (and a single-cell `kneel.png` / `battle_kneel.png`) next to its PNG."""
    frames: dict[str, np.ndarray] = {}
    floating, sid = False, dir_id(d)
    for js in sorted(d.glob("*.json")):
        meta = json.loads(js.read_text())
        png = js.with_suffix(".png")
        if not png.exists() or "grid" not in meta:
            continue
        sid = meta.get("character", sid)
        floating = floating or bool(meta.get("floating"))
        a = np.asarray(Image.open(png).convert("RGBA"))
        gw, gh = meta["grid"]
        poses = meta.get("poses") or (["kneel"] if "kneel" in js.stem else [])
        # pass RA (docs/REMIX_ATTACK_PLAN.md 6): a new class's sheet has move keys, no profile keys: its first move's
        # first three keys stand in the attack slots, a longer move's keys 4 to 6 in the `attack_tail` sequence's
        mv = (meta.get("moves") or [None])[0]
        hw = {**HW_FRAME, **({f"mv_{mv}_k1": "atk_wind2", f"mv_{mv}_k2": "attack", f"mv_{mv}_k3": "atk_follow",
                              **{f"mv_{mv}_k{j}": f"atk_k{j}" for j in (4, 5, 6)}} if mv else {})}
        cols = (meta.get("layout") or [1, 1])[0]
        for i, pose in enumerate(poses):
            name = hw.get(pose, pose) if meta.get("pass") == "HW" else POSE_FRAME.get(pose)
            x, y = (i % cols) * gw, (i // cols) * gh
            if name and name not in frames and y + gh <= a.shape[0] and x + gw <= a.shape[1]:
                frames[name] = a[y:y + gh, x:x + gw].copy()
    if "idle" not in frames:
        raise SystemExit(f"sprite_lint: {d} has no idle / ready cell")
    h, w = frames["idle"].shape[:2]
    out = {}
    for k, v in frames.items():   # pad every cell to the idle's size (bottom-centre), a kneel cell may differ
        c = np.zeros((max(h, v.shape[0]), max(w, v.shape[1]), 4), np.uint8)
        c[c.shape[0] - v.shape[0]:, (c.shape[1] - v.shape[1]) // 2:][:v.shape[0], :v.shape[1]] = v
        out[k] = c[c.shape[0] - h:, (c.shape[1] - w) // 2:][:h, :w] if c.shape[:2] != (h, w) else c
    return sid, out, floating
