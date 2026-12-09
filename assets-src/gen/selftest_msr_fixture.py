"""Pass MSR selftest fixtures (gen/selftest_msr.py): a sandbox generator tree and synthetic ChatGPT-like renders.

The sandbox holds copies of a sprite's approved sheet (its pinned fixture source, retire.fixture_source), rig and
lock, monsters.yaml, monster_user.yaml and an empty monster_sheet.yaml; monster_anim's APPROVED / RIGS point at it
while the selftest runs. A render is the parent's own keys, nearest-upscaled into the boxes of a 3x2 guide on
#FF00FF, with mild noise and a 1 px antialias fringe (what a returned render looks like to the importer); a key the
parent lacks stands in with a parent key (WIND the idle, CAST / SPECIAL the attack, CHARGE the hurt).
"""
from __future__ import annotations

import contextlib
import json
import shutil
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
CANVAS = (1536, 1024)
MSR_TOOL = "assets-src/gen/monster_sheet.py"
STAND = {"WIND": ["idle"], "SWING": ["attack"], "FOLLOW": ["attack"], "RAISE": ["attack_raise", "attack"],
         "CAST": ["cast", "attack"], "SPECIAL": ["attack"], "CHARGE": ["hurt"], "IDLE": ["idle"],
         "ATTACK": ["attack"], "HURT": ["hurt"], "KNEEL": ["kneel"]}


@contextlib.contextmanager
def sandbox(sids: list[str]):
    """A temp generator tree with each sprite's approved sheet, rig and lock; yields its gen dir."""
    from gen import monster_anim as MA
    from gen import retire as RT
    real = MA.APPROVED, MA.RIGS
    with tempfile.TemporaryDirectory() as tmp:
        gen = Path(tmp) / "gen"
        (gen / "approved" / "_retired").mkdir(parents=True)
        (gen / "anim" / "monsters" / "_retired").mkdir(parents=True)
        for name in ("monsters.yaml", "monster_user.yaml"):
            shutil.copy2(HERE / name, gen / name)
        (gen / "monster_sheet.yaml").write_text("{}\n")
        for sid in sids:
            src, rig, lock, _ = RT.fixture_source(RT.Tree(HERE), sid)
            dst = gen / "approved" / sid
            dst.mkdir()
            for p in sorted(src.iterdir()):
                if p.is_file() and not p.name.startswith("msr_keys.") and json_tool(p) != MSR_TOOL:
                    shutil.copy2(p, dst / p.name)
            for p, ext in ((rig, ".yaml"), (lock, ".lock.json")):
                if p is not None:
                    shutil.copy2(p, gen / "anim" / "monsters" / f"{sid}{ext}")
        MA.APPROVED, MA.RIGS = gen / "approved", gen / "anim" / "monsters"
        try:
            yield gen
        finally:
            MA.APPROVED, MA.RIGS = real


def json_tool(p: Path) -> str | None:
    j = p.with_suffix(".json")
    return json.loads(j.read_text()).get("tool") if j.is_file() else None


def parent_keys(gen: Path, sid: str) -> tuple[dict[str, Image.Image], dict]:
    from gen import monster_sheet_place as P
    par = P.parent(gen, sid, {"mode": "add"})
    return {k: Image.fromarray(v, "RGBA") for k, v in par["keys"].items()}, par


def layout(sid: str, keys: list[str], existing: list[str], cell, foot: int, floating: bool, s: float) -> dict:
    """A 3x2 guide: each box one cell at scale s, centred in its third / half of the canvas."""
    bw, bh = int(round(cell[0] * s)), int(round(cell[1] * s))
    boxes = {}
    for i, k in enumerate(keys):
        cx, cy = CANVAS[0] * (2 * (i % 3) + 1) // 6, CANVAS[1] * (2 * (i // 3) + 1) // 4
        boxes[k] = [cx - bw // 2, cy - bh // 2, cx - bw // 2 + bw, cy - bh // 2 + bh]
    return {"sprite": sid, "keys": keys, "all_keys": keys, "part": "", "existing": existing, "boxes": boxes,
            "scale": s, "cell": list(cell), "foot": foot, "floating": floating, "canvas": list(CANVAS)}


def render(lay: dict, pk: dict[str, Image.Image], seed: int = 1) -> np.ndarray:
    """The synthetic render (RGB uint8) of a layout."""
    rng = np.random.default_rng(seed)
    w, h = lay["canvas"]
    out = np.zeros((h, w, 3), np.float32)
    out[:] = (255, 0, 255)
    fig = np.zeros((h, w), bool)
    s = lay["scale"]
    for k in lay["keys"]:
        src = next(pk[p] for p in STAND[k] if p in pk)
        big = np.asarray(src.resize((int(round(src.width * s)), int(round(src.height * s))),
                                    Image.Resampling.NEAREST)).astype(np.float32)
        x0, y0 = lay["boxes"][k][:2]
        m = big[..., 3] > 0
        reg = out[y0:y0 + big.shape[0], x0:x0 + big.shape[1]]
        reg[m] = big[..., :3][m]
        fig[y0:y0 + big.shape[0], x0:x0 + big.shape[1]] |= m
    out[fig] += rng.normal(0, 3, out.shape)[fig]
    out[~fig] += rng.normal(0, 2, out.shape)[~fig]
    near = np.zeros_like(fig)
    near[1:] |= fig[:-1]
    near[:-1] |= fig[1:]
    near[:, 1:] |= fig[:, :-1]
    near[:, :-1] |= fig[:, 1:]
    acc, cnt = np.zeros_like(out), np.zeros((h, w, 1), np.float32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        acc += np.roll(np.where(fig[..., None], out, 0), (dy, dx), (0, 1))
        cnt += np.roll(fig, (dy, dx), (0, 1))[..., None]
    edge = near & ~fig
    out[edge] = (0.5 * out + 0.5 * acc / np.maximum(cnt, 1))[edge]
    return np.clip(out, 0, 255).astype(np.uint8)


def job(tmp: Path, name: str, lay: dict, rgb: np.ndarray) -> tuple[Path, Path]:
    """A Drive job dir (layout.json, prompt.txt) and its render png."""
    d = tmp / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "layout.json").write_text(json.dumps(lay, indent=1))
    (d / "prompt.txt").write_text(f"selftest render of {lay['sprite']}\n")
    p = d / "render.png"
    Image.fromarray(rgb, "RGB").save(p)
    return d, p
