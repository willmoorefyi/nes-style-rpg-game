"""Pass HW (docs/HERO_WEAPON_PLAN.md 3, P1 identity report): the old Gemini keys beside the redrawn ones.

  python3 -I assets-src/gen/hero_identity.py <class> --out DIR

Writes DIR/<class>_identity.png (old | new per shared key, x4) and DIR/<class>_identity.json: per key the silhouette
overlap (IoU after aligning the feet anchors), the height change, and per old palette colour the distance (5-bit
Euclidean) to the nearest new colour. Reported, not gated: the user judges.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CELL = 80
OLD_POSES = ["ready", "attack", "cast", "hurt", "down", "victory"]
NEW_OF = {"attack": "slash_strike"}


def _cells(png: Path, names: list[str], cols: int) -> dict[str, np.ndarray]:
    im = np.asarray(Image.open(png).convert("RGBA"))
    out = {}
    for i, n in enumerate(names):
        c, r = i % cols, i // cols
        if (r + 1) * CELL <= im.shape[0] and (c + 1) * CELL <= im.shape[1]:
            out[n] = im[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]
    return out


def _anchor(a: np.ndarray) -> tuple[int, int]:
    ys, xs = np.nonzero(a[..., 3] > 0)
    low = ys.max()
    return int(round(xs[ys > low - 4].mean())), int(low)


def iou(a: np.ndarray, b: np.ndarray) -> float:
    (ax, ay), (bx, by) = _anchor(a), _anchor(b)
    ma, mb = a[..., 3] > 0, np.roll(np.roll(b[..., 3] > 0, ax - bx, 1), ay - by, 0)
    return round(float((ma & mb).sum() / max(1, (ma | mb).sum())), 3)


def _5(c) -> np.ndarray:
    return np.round(np.asarray(c, np.float64) / 255 * 31)


def palette_report(old: np.ndarray, new: np.ndarray) -> list[dict]:
    oc = np.unique(old[old[..., 3] > 0][:, :3], axis=0)
    nc = np.unique(new[new[..., 3] > 0][:, :3], axis=0)
    out = []
    for c in oc:
        d = np.sqrt(((_5(nc) - _5(c)) ** 2).sum(1))
        out.append({"old": [int(v) for v in c], "nearest": [int(v) for v in nc[int(d.argmin())]], "dist5": round(float(d.min()), 2)})
    return sorted(out, key=lambda r: -r["dist5"])


def report(cls: str, out: Path, s: int = 4) -> Path:
    old = _cells(HERE / "approved" / cls / "battle.png", OLD_POSES, 6)
    meta = json.loads((HERE / "approved" / cls / "hw" / "battle.json").read_text())
    new = _cells(HERE / "approved" / cls / "hw" / "battle.png", meta["poses"], meta["layout"][0])
    # pass RA: a new class's sheet has no slash keys: the old attack key sits beside its first move's second key
    new_of = {**NEW_OF, **({"attack": f"mv_{meta['moves'][0]}_k2"} if meta.get("moves") else {})}
    pairs = [(o, new_of.get(o, o)) for o in OLD_POSES if new_of.get(o, o) in new and o in old]
    out.mkdir(parents=True, exist_ok=True)
    W = CELL * s
    im = Image.new("RGB", (len(pairs) * (2 * W + 24), W + 30), (56, 56, 66))
    dr = ImageDraw.Draw(im)
    rows = {}
    for i, (o, n) in enumerate(pairs):
        x = i * (2 * W + 24) + 8
        for j, a in enumerate((old[o], new[n])):
            big = Image.fromarray(a, "RGBA").resize((W, W), Image.Resampling.NEAREST)
            dr.rectangle([x + j * W, 24, x + (j + 1) * W - 1, 24 + W - 1], fill=(255, 0, 255))   # magenta review bg
            im.paste(big, (x + j * W, 24), big)
        ov = iou(old[o], new[n])
        ho = int(np.ptp(np.nonzero((old[o][..., 3] > 0).any(1))[0])) + 1
        hn = int(np.ptp(np.nonzero((new[n][..., 3] > 0).any(1))[0])) + 1
        dr.text((x, 4), f"{o}: old | new {n}   IoU {ov}  h {ho}->{hn}", fill=(235, 235, 235))
        rows[o] = {"new": n, "iou": ov, "height_old": ho, "height_new": hn}
    p = out / f"{cls}_identity.png"
    im.save(p)
    allold = np.concatenate([a.reshape(-1, 4) for a in old.values()])[None]
    allnew = np.concatenate([a.reshape(-1, 4) for a in new.values()])[None]
    (out / f"{cls}_identity.json").write_text(json.dumps({"class": cls, "keys": rows,
                                                         "palette": palette_report(allold, allnew)}, indent=1))
    return p


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 3 or a[1] != "--out":
        print(__doc__)
        sys.exit(2)
    print(report(a[0], Path(a[2])))
