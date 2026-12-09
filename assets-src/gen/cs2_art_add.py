"""Recording the CS-2 pack's inputs for gen/cs2_art_cut.py: the user's sprite sheets with the guide's boxes
(`add_sheets`) and the place-type textures with their provenance sidecars (`add_textures`; one file each, so a
texture is swapped by re-adding its file), into gen/user_art/cs2/ and its recipe.yaml."""
from __future__ import annotations

import hashlib
import io
import shutil
from pathlib import Path

import yaml
from PIL import Image

from gen.cs2_art_cut import KEY, RECIPE, SRC, recipe


def add_sheets(folder: Path, layout: Path, date: str) -> list[str]:
    """Record the user's sprite sheets (`<sheet>.png` in `folder`, named as the guide's keys) with the guide's boxes."""
    import json
    SRC.mkdir(parents=True, exist_ok=True)
    r = recipe()
    r.update({"tool": "ChatGPT", "date": date, "key": list(KEY)})
    r.setdefault("sheets", {})
    guide = json.loads(layout.read_text())
    got = []
    for sid, g in guide.items():
        p = folder / f"{sid}.png"
        if not p.is_file():
            continue
        shutil.copyfile(p, SRC / p.name)
        data = (SRC / p.name).read_bytes()
        w, h = Image.open(io.BytesIO(data)).size
        ref = [b["piece"] for b in g["boxes"] if b["piece"].endswith("_copy")]
        r["sheets"][sid] = {"file": p.name, "sha256": hashlib.sha256(data).hexdigest(), "source_size": [w, h],
                            "guide": list(g["size"]), "cell_px": g["cell_px"], "boxes": g["boxes"],
                            "method": "8-connected blobs to the box they overlap most; majority 15-bit colour per "
                                      "native px at the box's scale; pairs realigned to their OFF",
                            **({"reference": ref} if ref else {})}
        got.append(sid)
    _write_recipe(r)
    return got


def add_job(pack: Path, render: Path, sid: str, date: str, rnd: int = 2) -> str:
    """Record one later-round job (the cs_art_fix packs, 2026-12-08: `layout.json` = {job, size, cell_px, boxes} with
    each box's `cells`, `pair_of`, `door`, `tiles`, `behind_rows`) as sheet `sid`, round 2: it replaces the pieces it
    redraws (cs2_art_sheets.sheet_pieces). `rnd` 3 and up (the beacon tower at 2x3, 2026-12-08) replaces round 2's pieces
    the same way."""
    import json
    SRC.mkdir(parents=True, exist_ok=True)
    r = recipe()
    r.setdefault("sheets", {})
    g = json.loads((pack / "layout.json").read_text())
    shutil.copyfile(render, SRC / f"{sid}.png")
    data = (SRC / f"{sid}.png").read_bytes()
    w, h = Image.open(io.BytesIO(data)).size
    r["sheets"][sid] = {"file": f"{sid}.png", "sha256": hashlib.sha256(data).hexdigest(), "source_size": [w, h],
                        "guide": list(g["size"]), "cell_px": g["cell_px"], "boxes": g["boxes"], "round": rnd,
                        "job": g["job"], "render": render.name, "date": date, "tool": "ChatGPT (the user's render)",
                        "method": "8-connected blobs to the box they overlap most; majority 15-bit colour per "
                                  "native px at the box's scale; pairs realigned to their OFF"}
    _write_recipe(r)
    return sid


def add_textures(folder: Path, sidecars: Path | None, origin: str) -> list[str]:
    """Record native place-type textures (`<name>.png`, 192 wide) with their provenance sidecars (the Bedrock renders'
    json, `<name>_*.json` in `sidecars`), copied into gen/user_art/cs2/textures/; one swaps by re-adding its file."""
    import json
    (SRC / "textures").mkdir(parents=True, exist_ok=True)
    r = recipe()
    r.setdefault("textures", {})
    got = []
    for name in TEXTURES:
        p = folder / f"{name}.png"
        if not p.is_file():
            continue
        shutil.copyfile(p, SRC / "textures" / p.name)
        data = p.read_bytes()
        side = []
        for j in sorted(sidecars.glob(f"{name}_*.json")) if sidecars else ():
            shutil.copyfile(j, SRC / "textures" / j.name)
            meta = json.loads(j.read_text())
            side.append({"file": f"textures/{j.name}", "model": meta.get("model"), "seed": meta.get("seed"),
                         "render_sha256": meta.get("render_sha256")})
        r["textures"][name] = {"file": f"textures/{p.name}", "sha256": hashlib.sha256(data).hexdigest(),
                               "origin": origin, "provenance": side}
        got.append(name)
    _write_recipe(r)
    return got


TEXTURES = ("barrow_floor", "barrow_wall_face", "grove_floor", "grove_trunk_face", "wellcave_floor", "wellcave_wall_face",
            "webwood_floor", "webwood_canopy", "webwood_trunk_face", "heartwood_floor", "heartwood_wall_face",
            "gloam_floor", "gloam_wall_face")


def _write_recipe(r: dict) -> None:
    RECIPE.write_text("# CS-2 art pack (docs/CLASSIC_SITES_PLAN.md 9.3): the user's ChatGPT sheets and the place-type "
                      "textures; gen/cs2_art_cut.py\n" + yaml.safe_dump(r, sort_keys=True, width=140))
