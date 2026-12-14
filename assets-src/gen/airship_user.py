"""Pass ASU (user ruling 2026-12-07): import the user-rendered airship, all five frames, as the approved airship art.

One render (ChatGPT, through the user's Drive exchange; pack $TF_WIP_DIR/archive/job-packs/airship_pack/): a 768 x 128
canvas of five cells, every view with its nose to the right: SIDE (b_7, x 0-207), BACK (208-319), BACK TURN (320-463),
FRONT TURN (464-607), FRONT (608-719). The import keeps every drawn pixel: each cell's one 8-connected piece, every
colour snapped to 15 bits and then to the render's own shared set (one palette for all five), a 1 px outline in its
darkest colour, binary alpha. The side frame goes into its 192 x 96 frame (centred, bottom on row 94, as the LM2 one
sat) and is the new b_7: its keel anchor and centroid give D7, and each view's anchor follows the centroid rule (its
whole-mask centroid D7 ahead of its foot), so the ship's visual centre stays put when it turns. The views keep
vehicle_view_edit's gates (the centre at both facings within 1 px, the shadow under the hull, the size within 3 px of
SIZES, binary alpha, b_7's colours, a closed outline). Recipe: gen/airship_user.yaml; the render:
gen/user_art/airship_views/.

  python3 -I assets-src/gen/airship_user.py write   # approved/vehicles/airship{,_back,_back_turn,_front_turn,_front}.*
  python3 -I assets-src/gen/airship_user.py check   # the approved files re-import identically; the gates pass
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image

from gen.landmark_pix import components, snap15
from gen.vehicle_view_edit import anchor_of, d7, drawn, gates, outline

HERE = Path(__file__).resolve().parent
RECIPES = HERE / "airship_user.yaml"
OUT = HERE / "approved" / "vehicles"
CELLS = {"airship": (0, 208), "airship_back": (208, 320), "airship_back_turn": (320, 464),
         "airship_front_turn": (464, 608), "airship_front": (608, 720)}
SIDE_FRAME, SIDE_BOTTOM = (192, 96), 94
VIEWS = {"airship": "side (b_7), flying right", "airship_back": "back 3/4, flying away, the nose to the upper right",
         "airship_back_turn": "between the side and the back view, the nose right and a little up",
         "airship_front_turn": "between the side and the front view, the nose right and a little down",
         "airship_front": "front 3/4, flying toward the viewer, the nose to the lower right"}


def recipe(path: Path | None = None) -> dict:
    rec = (yaml.safe_load((path or RECIPES).read_text()) or {}).get("airship_views")
    if not rec:
        raise SystemExit("airship_user: no airship_views recipe")
    return rec


def _pieces(a: np.ndarray) -> dict[str, np.ndarray]:
    fg = ~np.all(a == (255, 0, 255), axis=2)
    out = {}
    for name, (x0, x1) in CELLS.items():
        lab, n = components(fg[:, x0:x1])
        if n != 1:
            raise SystemExit(f"airship_user: cell {name} has {n} pieces, need 1")
        m = np.zeros_like(fg)
        m[:, x0:x1] = lab == 1
        out[name] = m
    if fg[:, 720:].any():
        raise SystemExit("airship_user: art in the empty strip x 720-767")
    return out


def build(rec: dict | None = None, gen: Path = HERE) -> tuple[dict[str, tuple[np.ndarray, str]], list[str]]:
    rec = rec or recipe(gen / "airship_user.yaml")
    data = (gen / rec["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != rec["sha256"]:
        raise SystemExit(f"{rec['file']}: sha256 does not match the recipe")
    a = np.asarray(Image.open(gen / rec["file"]).convert("RGB")).astype(np.float32)
    q = snap15(a).astype(np.uint8)
    masks = _pieces(a.astype(int))
    allm = np.any(np.stack(list(masks.values())), 0)
    pal = np.unique(q[allm], axis=0).astype(np.float32)
    frames = {}
    for name, m in masks.items():
        f = np.zeros((*m.shape, 4), np.uint8)
        f[m, :3], f[m, 3] = q[m], 255
        frames[name] = outline(drawn(f), pal)
    side = frames["airship"]
    sf = np.zeros((SIDE_FRAME[1], SIDE_FRAME[0], 4), np.uint8)
    h, w = side.shape[:2]
    ox, oy = (SIDE_FRAME[0] - w) // 2, SIDE_BOTTOM + 1 - h
    sf[oy:oy + h, ox:ox + w] = side
    dist = d7(sf)
    out, bad = {}, []
    for name, f in frames.items():
        img = sf if name == "airship" else f
        anchor: float | None = None
        if name != "airship":
            anchor = anchor_of(f, dist)
            bad += gates(name, f, anchor, dist, pal)
        meta = {"vehicle": "airship", "frame": name, "pass": "ASU", "backend": "user", "view": VIEWS[name],
                "source": {"file": rec["file"], "sha256": rec["sha256"]}, "recipe": "airship_user.yaml#airship_views",
                "rendered_in": rec.get("tool"), "rendered": str(rec.get("rendered")), "author": rec.get("author", "user"),
                "tool": "assets-src/gen/airship_user.py", "cell": list(CELLS[name]),
                "cut_settings": {"background": "magenta, exact", "snap": "15-bit, then the render's shared set",
                                 "palette_size": int(len(pal)), "outline": "1 px, the darkest colour"},
                "native_size": [int(img.shape[1]), int(img.shape[0])], "d7": round(dist, 4), "faces": "right",
                "mirrored": False, "approved": rec.get("approved"), "user_review": rec.get("user_review")}
        if anchor is not None:
            meta["anchor"] = [anchor, 1.0]
        out[name] = (img, json.dumps(meta, indent=2) + "\n")
    return out, bad


def _png(a: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, "PNG", optimize=False)
    return buf.getvalue()


def check(meta: dict | None = None, gen: Path | None = None) -> str | None:
    """The approved airship frames re-import identically and their gates pass. None when it holds, else why."""
    gen = gen or HERE
    try:
        out, bad = build(gen=gen)
    except SystemExit as e:
        return str(e)
    names = [meta["frame"]] if meta and meta.get("frame") in out else list(out)
    d = gen / "approved" / "vehicles"
    for name in names:
        a, text = out[name]
        if (d / f"{name}.json").read_text() != text or not np.array_equal(
                np.asarray(Image.open(d / f"{name}.png").convert("RGBA")), a):
            return f"approved/vehicles/{name} differs from the re-import"
    return "; ".join(bad) or None


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "check"
    if cmd == "write":
        out, bad = build()
        if bad:
            print("\n".join(bad))
            return 1
        for name, (a, text) in out.items():
            (OUT / f"{name}.png").write_bytes(_png(a))
            (OUT / f"{name}.json").write_text(text)
            print(f"airship_user: wrote approved/vehicles/{name}.png {a.shape[1]}x{a.shape[0]}")
        return 0
    why = check()
    print("airship_user: OK (the five frames re-import identically; the gates pass)" if why is None else why)
    return 0 if why is None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
