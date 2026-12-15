"""Pass HW-S (sword hold, WP8a; design 2026-12-13 section 5, "Native patch layer"): local, hand-authored px patches
of a drawn hero key, applied by the importer, and gate G13's rules on them.

  python3 -I -B assets-src/gen/hero_hw_patch.py check      # G13 on every patch of the recipe (0 patches: OK)
  python3 -I -B assets-src/gen/hero_hw_patch.py selftest   # one seeded failure a G13 clause (hero_hw_patch_selftest)

Recipe gen/hero_hw_patch.yaml: {<class>: {<key>: {file, sha256, region: [x0, y0, x1, y1], src, why}}}. `file` is an
80 x 80 RGBA PNG under gen/user_art/<class>/hw/patch/, in the key's final cell px: an opaque px replaces the cell's
px, a #00FFFF px erases it, a transparent px leaves it. `region` is the inclusive box the patch may touch, `src` says
where the px come from (a hand edit, a donor frame), `why` names the defect; a revised patch lists its earlier
files' sha256 under `was` (the manifest batches that pinned them stay valid). hero_hw.cut applies a class's patches
after `place` and the marker-hole fill and before `fit_hands` (`apply`), so the hand fit, the fist patch and every
bridge, drop and alias (hero_drawn) are made from the patched key. hero_hw.yaml is not edited and no render is
recorded; the approved sheet's battle.json lists the patches (`patches`). A frame manifest batch names the patched
keys with recipe `hero_hw_patch.yaml` and scope `patches: {<class>: {<key>: <sha256>}}` (`scope`); they are `redrawn`.
Fix round 2: a row may say `derived: true`. Its key is then a bridge or a drop of hero_drawn.table (`kneel_in1`,
`slash_b2`, `idle_b` ...), a frame the atlas build derives from the drawn keys, and the patch repairs what the warp
itself loses (the black mage's eye on `kneel_in1`: the squash drops the eye's row). hero_hw.cut leaves such a row
alone; hero_hw_atlas.sheet_frames paints it after hero_drawn.frames (`apply(..., derived=True)`), before the frame's
fist is re-cut, and gives an alias of the frame the patched px. It is named in a manifest batch like a key's patch.

G13 (gen/hero_hw_patch_rules.py `judge`, on the approved sheet; the parts of the design's rejection list that apply to a local patch). `pre` is
the key as the importer cuts it with no patch, `post` the approved sheet's cell (a `derived` row: `pre` is the frame
as hero_hw_atlas.sheet_frames derives it from the approved sheet with no derived patch, `post` the built atlas's cell):
  sha      the file's sha256 is the recipe's
  alpha    the patch has only opaque and fully transparent px
  region   `region` is a box inside the cell, at most 24 x 24 px
  inside   every px the patch paints or erases lies inside `region`
  outside  `post` equals `pre` at every px outside `region`
  applied  `post` is `pre` with the patch applied, px for px
  size     the patch changes at least 1 and at most 200 px
  colour   every patch colour already occurs in the class's sheet as cut with no patch (no new hue)
  box      the figure's bounding box grows by at most 2 px a side and shrinks by at most 8 px a side (ruling R20,
           fix round 1: a patch that erases a stub, often the figure's extreme, moves that side inward)
  foot     the foot row (row 76): its first and last px move by at most 2 px
  eyes     the count of eye px (hero_hw_patch_rules.eye_px) is not lower than before
`check` adds `recipe` (a row's fields, its file's place, a key that is not a drawn key, a `derived` row that is not a
bridge or drop: `place`, an unlisted PNG in a patch directory). That the whole approved sheet is what the importer and the patches give is `hero_hw.py check <class>`
(tests/data/hwPatchLayer.test.ts runs it for every patched class).
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
RECIPE = "hero_hw_patch.yaml"
CELL, FOOT = 80, 76
ERASE = (0, 255, 255)       # a patch px of this colour erases the cell's px
FIELDS = ("file", "sha256", "region", "src", "why")


def recipe(base: Path = HERE) -> dict:
    p = base / RECIPE
    return (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}


def read(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA")).copy()


def marks(patch: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(the px the patch paints, the px it erases)."""
    on = patch[..., 3] > 0
    erase = on & (patch[..., :3] == np.array(ERASE, np.uint8)).all(-1)
    return on & ~erase, erase


def paint(cell: np.ndarray, patch: np.ndarray) -> np.ndarray:
    """The cell with the patch applied: its opaque px replace the cell's, its #00FFFF px erase."""
    out = cell.copy()
    draw, erase = marks(patch)
    out[draw] = patch[draw]
    out[draw, 3] = 255
    out[erase] = 0
    return out


def place(key: str, row: dict, poses: list[str], table: dict) -> str | None:
    """The recipe fault of where a row's key sits, or None: a plain row names a drawn key of the sheet (`poses`); a
    `derived: true` row (fix round 2) names a bridge or a drop of hero_drawn.table(poses), never a drawn key (its
    patch is the importer's) and never an alias (an alias copies its source frame, patch included)."""
    if not row.get("derived"):
        return None if key in poses else "the patched key is not a drawn key of the sheet"
    if key in poses:
        return "a `derived` row names a drawn key (the importer patches a drawn key: drop `derived`)"
    if table.get(key, ("",))[0] not in ("bridge", "drop"):
        return "a `derived` row must name a bridge or a drop of hero_drawn.table (an alias takes its source's patch)"
    return None


def apply(cls: str, frames: dict, log: list[str], base: Path = HERE, derived: bool = False) -> tuple[list[str], dict]:
    """hero_hw.cut's hook: the class's patches painted into `frames` (in place). Returns (errors, {key: {file, sha256,
    region}} for the sheet's battle.json); a file whose sha256 is not the recipe's stops the import (as a render's).
    `derived`: hero_hw_atlas.sheet_frames' hook instead (fix round 2): only the `derived: true` rows, painted into
    the frames hero_drawn derived; the importer's call skips those rows (their frames are not the cut's)."""
    errors, done = [], {}
    for key, row in sorted((recipe(base).get(cls) or {}).items()):
        if bool(isinstance(row, dict) and row.get("derived")) != derived:
            continue                            # the other layer's row (a row that is no mapping is the importer's)
        if key not in frames or not isinstance(row, dict) or any(not row.get(k) for k in FIELDS):
            errors.append(f"{cls}/{key}: {RECIPE} patches a {'frame' if derived else 'key'} the sheet does not"
                          f" {'derive' if derived else 'draw'}" if key not in frames else
                          f"{cls}/{key}: its {RECIPE} row needs {', '.join(FIELDS)}")
            continue
        data = (base / row["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise SystemExit(f"{row['file']}: sha256 does not match {RECIPE}")
        patch = read(base / row["file"])
        if patch.shape != frames[key].shape:
            errors.append(f"{cls}/{key}: the patch is {patch.shape[1]}x{patch.shape[0]}, not the cell's size")
            continue
        new = paint(frames[key], patch)
        n = int((new != frames[key]).any(-1).sum())
        frames[key] = new
        done[key] = {k: row[k] for k in ("file", "sha256", "region")}
        log.append(f"{cls}/{key}: native patch {row['file']} ({n} px in {row['region']}): {row['why']}")
    return errors, done


def derived_on(cls: str, name: str, img: np.ndarray, base: Path = HERE) -> np.ndarray:
    """The derived frame `img` with the class's `derived: true` patch of frame `name` painted on, if it has one
    (hero_hw_grip_propose rebuilds a bridge to carry its key's points and compares it with the atlas frame)."""
    out = {name: img.copy()}
    apply(cls, out, [], base, derived=True)
    return out[name]


def scope(b: dict, base: Path = HERE) -> tuple[dict, list[str]]:
    """The frame manifest's keyed frames of a hero_hw_patch.yaml batch (hero_hw_frames_validate.scoped_keys): its
    `patches` scope {cls: {key: sha256}}, each pinned to the recipe's row (its `sha256`, or one of its `was`: the
    files of an earlier, settled batch that a later batch's patch replaced)."""
    if not isinstance(b.get("patches"), dict) or not b["patches"]:
        return {}, [f"a {RECIPE} batch needs its `patches` scope ({{cls: {{key: sha256}}}})"]
    have, out, errs = recipe(base), {}, []
    for cls, rows in sorted(b["patches"].items()):
        for key, sha in sorted(rows.items()):
            row = (have.get(cls) or {}).get(key)
            if not isinstance(row, dict):
                errs.append(f"{cls}/{key}: no patch in {RECIPE}")
            elif sha != row.get("sha256") and sha not in (row.get("was") or []):   # `was`: a revised patch's old files
                errs.append(f"{cls}/{key}: {RECIPE} sha256 is {str(row.get('sha256'))[:12]}, the batch pins {str(sha)[:12]}")
            out.setdefault(cls, set()).add(key)
    return out, errs


def check(base: Path = HERE) -> tuple[int, list[dict], str]:
    """G13 on every patch of the recipe under `base` (a checkout's assets-src/gen; `gen` must be that checkout's
    package): (checks, [gate fail dicts], note). Reads the approved sheets; cuts each patched class once, unpatched."""
    from gen import hero_hw as H
    from gen import hero_hw_patch_rules as PR
    fails, n = [], 0

    def fail(cls, key, clause, value, limit, why):
        fails.append({"gate": "G13", "cls": cls, "frame": key, "shape": None, "clause": clause, "value": value,
                      "limit": limit, "why": why})
    rec, known = recipe(base), H.recipes()
    for cls, rows in sorted(rec.items()):
        rows = rows if isinstance(rows, dict) else {}
        n += len(rows)
        listed = {row.get("file") for row in rows.values() if isinstance(row, dict)}
        for p in sorted((base / "user_art" / cls / "hw" / "patch").glob("*.png")):
            if str(p.relative_to(base)) not in listed:
                fail(cls, None, "recipe", str(p.relative_to(base)), None, f"a patch file {RECIPE} does not list")
        want = f"user_art/{cls}/hw/patch/"
        bad = {k for k, row in rows.items() if not isinstance(row, dict) or any(not row.get(f) for f in FIELDS)
               or not str(row["file"]).startswith(want) or not (base / row["file"]).is_file()}
        for key in sorted(bad):
            fail(cls, key, "recipe", rows[key], list(FIELDS), f"a patch row needs {', '.join(FIELDS)} and its file under {want}")
        if cls not in known or not rows:        # nothing to cut: the class itself is the fault
            fail(cls, None, "recipe", cls, "a class of hero_hw.yaml with a patch row", "no such class, or no row")
            continue
        if len(bad) == len(rows):
            continue
        frames, info = H.cut(cls, patch=False)
        colours = {tuple(int(v) for v in c) for a in frames.values() for c in np.unique(a[a[..., 3] > 0][:, :3], axis=0)}
        sheet = read(base / "approved" / cls / "hw" / "battle.png")
        from gen import hero_drawn as HD
        table, warped, built = HD.table(info["poses"]), None, None
        for key, row in sorted(rows.items()):
            if key in bad:
                continue
            why = place(key, row, info["poses"], table)
            if why:
                fail(cls, key, "recipe", key, "a derived frame" if row.get("derived") else "a drawn key", why)
                continue
            if row.get("derived"):
                # fix round 2: `pre` is the frame as the atlas build derives it from the approved sheet with no
                # derived patch, `post` the cell of the built atlas (base's checkout: assets/sprites)
                if warped is None:
                    from gen import hero_hw_atlas as HA, hero_hw_frames as HF
                    warped = HA.sheet_frames(base / "approved" / cls / "hw", patch=False)[1]
                    built = HF.cells(base.parent.parent)[0].get(cls, {})
                pre, post = warped[key], built[key][0] if key in built else np.zeros_like(warped[key])
            else:
                i = info["poses"].index(key)
                c, r = i % H.COLS, i // H.COLS
                pre, post = frames[key], sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]
            digest = hashlib.sha256((base / row["file"]).read_bytes()).hexdigest()
            patch = read(base / row["file"])
            if patch.shape != post.shape:
                fail(cls, key, "recipe", list(patch.shape[:2]), [CELL, CELL], "the patch is not the cell's size")
                continue
            for clause, value, limit, why in PR.judge(pre, post, patch, row, digest, colours):
                fail(cls, key, clause, value, limit, why)
    return n, fails, f"{n} patch(es) of {len(rec)} class(es)" if rec else "no patches"


def main(argv: list[str]) -> int:
    if argv == ["check"]:
        n, fails, note = check()
        for x in fails:
            print(f"  {x['cls']} {x['frame'] or ''}: {x['clause']}: measured {x['value']}, limit {x['limit']} ({x['why']})")
        print(f"hero_hw_patch check: {'FAILED' if fails else 'OK'} ({note}; {len(fails)} failure(s))")
        return 1 if fails else 0
    if argv == ["selftest"]:
        from gen import hero_hw_patch_selftest as PS
        fails = PS.run()
        print("\n".join(fails) or "hero_hw_patch selftest: OK")
        return 1 if fails else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
