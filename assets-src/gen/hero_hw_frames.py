"""Pass HW P2 repair: the committed frame-regression manifest of the battle atlas (docs/HERO_WEAPON_PLAN.md D-HW33,
batch D hardening; the in-repo form of the plan's 4.5 frame-hash gate).

  python3 -I assets-src/gen/hero_hw_frames.py            # selftest, then check the atlas against the manifest
  python3 -I assets-src/gen/hero_hw_frames.py check      # check only
  python3 -I assets-src/gen/hero_hw_frames.py write --batch ID --pre-root DIR   # (re)write the last batch's entries

gen/hero_hw_frames.json holds the pre-batch-D baseline (every frame of every `<cls>@hw` sheet of
assets/sprites/battle-characters-ai.json: per frame `body.fist.grip`, the first 8 hex of the sha1 of its body cell,
its fist-band cell and its grip entry; per sheet the sha1 of the entry without its placement fields and grips; the
sha1 of every non-hw page, of the non-hw entries, of weapons-ai and of the atlas's other fields) and, per batch, the
frames it was allowed to change with their approved post digest and why. `check` fails when:
  - a frame outside every batch's allow list differs from the baseline (named, with the parts that differ);
  - an allowed frame is back at its baseline (reverted) or differs from its approved post digest;
  - a frame is added or removed, a sheet's entry (poses, cell, cols, in-betweens) or any non-hw page, non-hw entry,
    weapons file (against `weapons.files` when the manifest has it, D-HW35) or atlas field changes;
  - the manifest itself does not explain a change: `redrawn` must be exactly the batch recipe's keys, `derived` a
    bridge / drop / alias (hero_drawn.table) with the table's endpoints, one of them changed in the batch,
    `replaced` a pure shift of the key (the batch redrew the class's READY, every key's foot anchor), an RL frame a
    changed frame; or a pinned caveat no longer holds;
  - a batch's `body`, `reverts` or `supersedes` entry does not hold in its own transition (stale, unknown, unchanged
    or mismatched; gen/hero_hw_frames_validate.py `annotations`, the rule `write` applies too).
Frames are keyed by (sheet, frame name), never by page position, so a re-pack is not a false alarm. A later batch
appends its own entry to `batches` (the expected state is the baseline overlaid by every batch in order); `write`
classifies it against that cumulative pre-state (gen/hero_hw_frames_write.py). The OK line is followed by one audit
line per batch, each counted against its own pre-state, so a later batch never moves an earlier batch's figures.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image

from gen.hero_hw_frames_validate import (KEYED, WHY, annotations, earlier_states, scoped_keys, states,  # noqa: F401
                                       validate)  # (re-exported)

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
MANIFEST = HERE / "hero_hw_frames.json"
ATLAS = "assets/sprites/battle-characters-ai.json"
WEAPONS = ("assets/sprites/weapons-ai.json", "assets/sprites/weapons-ai.png")
PARTS = ("body", "fist", "grip")
def _hold(h):
    """A sheet's bladeHold without `overRow` (a page row index: it moves when a class before it gains band rows)."""
    return None if h is None else {k: v for k, v in h.items() if k != "overRow"}


CLASS_KEYED = ("changed", "rows", "jobs", "remarked", "patches")   # a batch's {cls: ...} sections
H8 = 8


def _h(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()


def _canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()


def _cell(a: np.ndarray) -> str:
    return _h(repr(a.shape).encode() + a.tobytes())[:H8]


def cells(root: Path) -> tuple[dict, dict]:
    """({cls: {frame: (body, fist)}}, the atlas json) of every hw sheet under root."""
    atlas = json.loads((root / ATLAS).read_text())
    pages: dict[int, np.ndarray] = {}
    out: dict = {}
    for k, e in sorted(atlas["sheets"].items()):
        if not k.endswith("@hw"):
            continue
        if e["page"] not in pages:
            pages[e["page"]] = np.asarray(Image.open((root / ATLAS).parent / atlas["pages"][e["page"]]["file"]).convert("RGBA"))
        pg, (cw, ch) = pages[e["page"]], e["cell"]
        fr = out.setdefault(k[:-3], {})
        for i, n in enumerate(e["poses"]):
            c, r = i % e["cols"], i // e["cols"]
            fr[n] = tuple(pg[(row + r) * ch:(row + r + 1) * ch, c * cw:(c + 1) * cw] for row in (e["row"], e["fistRow"]))
    return out, atlas


def snapshot(root: Path) -> dict:
    cs, atlas = cells(root)
    sprites = (root / ATLAS).parent
    hw_pages = {e["page"] for k, e in atlas["sheets"].items() if k.endswith("@hw")}
    snap = {"atlas_top": _h(_canon({k: v for k, v in atlas.items() if k not in ("sheets", "pages")})),
            "nonhw_pages": {p["file"]: _h((sprites / p["file"]).read_bytes()) for i, p in enumerate(atlas["pages"])
                            if i not in hw_pages},
            "nonhw_entries": _h(_canon({k: e for k, e in atlas["sheets"].items() if not k.endswith("@hw")})),
            "weapons": {Path(w).name: _h((root / w).read_bytes()) for w in WEAPONS}, "sheets": {}}
    for cls, fr in cs.items():
        e = atlas["sheets"][f"{cls}@hw"]
        rest = {k: v for k, v in e.items() if k not in ("row", "fistRow", "offOverRow", "page", "grips", "bladeHold")}  # HW-S: its own check
        g = e.get("grips", {})
        snap["sheets"][cls] = {"entry": _h(_canon(rest)), "frames": {
            n: f"{_cell(b)}.{_cell(f)}.{_h(_canon(g[n]))[:H8] if n in g else '-'}" for n, (b, f) in fr.items()}}
    return snap


def _parts(a: str, b: str) -> list[str]:
    return [p for p, x, y in zip(PARTS, a.split("."), b.split(".")) if x != y]


def check(man: dict, snap: dict, atlas: dict | None = None) -> list[str]:
    """The current snapshot against the manifest's expected state (baseline + every batch, in order)."""
    fails, base = [], man["baseline"]
    for sect in ("atlas_top", "nonhw_entries"):
        if snap[sect] != base[sect]:
            fails.append(f"{sect} changed (no batch may change it)")
    # D-HW35: the manifest's `weapons.files` (outside the pinned blocks) re-records a reviewed weapon-art change
    want = {**base, "weapons": man.get("weapons", {}).get("files", base["weapons"])}
    for sect in ("nonhw_pages", "weapons"):
        for n in sorted(set(snap[sect]) | set(want[sect])):
            if snap[sect].get(n) != want[sect].get(n):
                fails.append(f"{sect} changed: {n}")
    st = states(man)
    last: dict[tuple[str, str], tuple[int, dict]] = {}
    for i, b in enumerate(man["batches"]):
        for cls, fr in b["changed"].items():
            for n, row in fr.items():
                last[(cls, n)] = (i, row)
    again = man.get("reimport", {})
    for cls in sorted(set(snap["sheets"]) | set(base["sheets"])):
        s, t = snap["sheets"].get(cls), base["sheets"].get(cls)
        if cls in again and s is not None:
            # D-HW42: a class imported anew from rod copies (every frame redrawn, keys added): its expected state is
            # the `reimport` entry alone (pinned in hero_hw_frames_pin.REIMPORT); the baseline and the batches'
            # rows of the class are its history
            t = again[cls]
            if s["entry"] != t["entry"]:
                fails.append(f"{cls}@hw: the sheet entry changed since its reimport {t['id']}")
            if atlas is not None and _h(_canon(_hold(atlas["sheets"][f"{cls}@hw"].get("bladeHold")))) != t["hold"]:
                fails.append(f"{cls}@hw: the hold groups (bladeHold) changed since its reimport {t['id']}")
            for n in sorted(set(s["frames"]) | set(t["frames"])):
                if s["frames"].get(n) != t["frames"].get(n):
                    what = ("removed" if n not in s["frames"] else "added" if n not in t["frames"]
                            else ", ".join(_parts(s["frames"][n], t["frames"][n])))
                    fails.append(f"{cls}/{n}: differs from reimport {t['id']}'s approved frame ({what})")
            continue
        if s is None or t is None:
            fails.append(f"{cls}@hw: sheet {'removed' if s is None else 'added'}")
            continue
        if s["entry"] != t["entry"]:
            fails.append(f"{cls}@hw: the sheet entry (poses, cell, cols, in-betweens) changed")
        for n in sorted(set(s["frames"]) | set(t["frames"])):
            if n not in s["frames"] or n not in t["frames"]:
                fails.append(f"{cls}/{n}: frame {'removed' if n not in s['frames'] else 'added'}")
                continue
            cur, pre = s["frames"][n], t["frames"][n]
            if (cls, n) in last:
                i, row = last[(cls, n)]
                bid = man["batches"][i]["id"]
                if cur == row["post"]:
                    continue
                if cur == st[i][cls][n]:
                    fails.append(f"{cls}/{n}: reverted to the pre-batch-{bid} state (batch {bid} changed it: {row['why']})")
                elif cur == pre:
                    fails.append(f"{cls}/{n}: reverted to the original baseline (batch {bid} changed it: {row['why']})")
                else:
                    fails.append(f"{cls}/{n}: differs from batch {bid}'s approved frame ({', '.join(_parts(cur, row['post']))})")
            elif cur != pre:
                fails.append(f"{cls}/{n}: changed outside every batch's allow list ({', '.join(_parts(cur, pre))})")
    return fails + caveats(man, snap, atlas)


def caveats(man: dict, snap: dict, atlas: dict | None) -> list[str]:
    """Each batch's pinned caveats that no later batch `supersedes`: `same` (frames px- and grip-identical), `grip`
    (an atlas grip field's value)."""
    fails = []
    gone = {c for b in man["batches"] for c in b.get("supersedes", [])}
    again = set(man.get("reimport", {}))        # D-HW42: a reimported class's earlier caveats went with its old sheet
    for b in man["batches"]:
        for cv in b.get("caveats", []):
            if cv["id"] in gone:
                continue
            if any(f.split("/")[0] in again for f in cv.get("same", []) + ([cv["grip"]["frame"]] if "grip" in cv else [])):
                continue
            if "same" in cv:
                ds = {snap["sheets"].get(f.split("/")[0], {}).get("frames", {}).get(f.split("/")[1]) for f in cv["same"]}
                if len(ds) != 1 or None in ds:
                    fails.append(f"caveat {cv['id']}: {' and '.join(cv['same'])} are no longer the same frame; {cv['route']}")
            if "grip" in cv and atlas is not None:
                cls, n = cv["grip"]["frame"].split("/")
                e = atlas["sheets"].get(f"{cls}@hw")
                if e is None or n not in e.get("grips", {}):
                    fails.append(f"caveat {cv['id']}: {cls}/{n} has no grip in the atlas; {cv['route']}")
                    continue
                g = e["grips"][n]
                for k, v in cv["grip"]["fields"].items():
                    if g.get(k) != v:
                        fails.append(f"caveat {cv['id']}: {cls}/{n} grip {k} is {g.get(k)}, pinned {v}; {cv['route']}")
    return fails


def load() -> dict:
    return json.loads(MANIFEST.read_text())


def run_check(root: Path = REPO, man: dict | None = None) -> list[str]:
    """The manifest (the committed one, or `man`: the writer's candidate, checked before it is written) against the
    atlas under root, plus its pins (gen/hero_hw_frames_pin.py)."""
    from gen import hero_drawn as HD
    from gen import hero_hw_frames_pin as PN, hero_hw_frames_remark as RM
    from gen import hero_hw_redraw as RD
    man = load() if man is None else man

    def keys_of(cls):
        return json.loads((root / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())["poses"]

    from gen import hero_hw as H
    redraw, recs = RD.recipe(), H.recipes()

    def recipe_keys(b):
        return scoped_keys(b, redraw, RM.rows_at(man, b, recs))     # R21: the rows as the batch pinned them
    snap = snapshot(root)
    _, atlas = cells(root)
    # D-HW42: a reimported class's rows in the batches are history: the recipe rows and keys they name are gone, so
    # the batch validators run on the manifest without them (the pins still cover the manifest as written)
    again = set(man.get("reimport", {}))
    def without(b):
        out = {k: ({c: v for c, v in d.items() if c not in again} if k in CLASS_KEYED and isinstance(d, dict) else d)
               for k, d in b.items()}
        # D-HW42b: so are its frames in a batch's rejected leads, and a `supersedes` of a caveat that pins them
        if "rejected_leads" in out:
            rl = {k: {**v, "frames": [f for f in v["frames"] if f.split("/")[0] not in again]}
                  for k, v in out["rejected_leads"].items()}
            out["rejected_leads"] = {k: v for k, v in rl.items() if v["frames"]}
        if "supersedes" in out:
            cav = {cv.get("id"): cv for x in man["batches"] for cv in x.get("caveats", [])}
            def gone(cid):
                cv = cav.get(cid, {})
                fs = list(cv.get("same", [])) + ([cv["grip"].get("frame")] if "grip" in cv else [])
                return bool(fs) and all(str(f).split("/")[0] in again for f in fs)
            out["supersedes"] = [c for c in out["supersedes"] if not gone(c)]
        return {k: d for k, d in out.items() if not (k in CLASS_KEYED and k != "changed" and d == {} and b[k])}
    live = man
    if again:
        live = {**man, "batches": [w for b, w in zip(man["batches"], map(without, man["batches"]))
                                   if w["changed"] or not b["changed"]]}
    return validate(live, keys_of, HD.table, recipe_keys) + check(man, snap, atlas) + PN.check(man) + RM.check(live, recs)


def summary(man: dict) -> str:
    """'600 frames, 109 allowed changes (batch D 109), 109 differ from the baseline, 491 untouched': the allowed
    changes are counted per batch (a frame a later batch changes again counts in each), the last two against the
    cumulative expected state."""
    st = states(man)
    per = [(b["id"], sum(len(fr) for fr in b["changed"].values())) for b in man["batches"]]
    total = sum(len(s["frames"]) for s in man["baseline"]["sheets"].values())
    diff = sum(st[-1][c][n] != st[0][c][n] for c in st[0] for n in st[0][c])
    return (f"{total} frames, {sum(k for _, k in per)} allowed changes ({', '.join(f'batch {i} {k}' for i, k in per)}),"
            f" {diff} differ from the baseline, {total - diff} untouched")


def audit(man: dict) -> list[str]:
    """One line per batch, each against its own cumulative pre-state, so a later batch never moves an earlier one's
    figures: 'batch D (hero_hw_redraw.yaml): 600 frames, 109 changed (derived 37, redrawn 28, replaced 44), 491
    untouched'."""
    out = []
    for i, b in enumerate(man["batches"]):
        total = sum(len(fr) for fr in states(man)[i].values())
        rows = [r for fr in b["changed"].values() for r in fr.values()]
        kinds = {w: sum(r.get("why") == w for r in rows) for w in sorted({r.get("why") for r in rows})}
        out.append(f"batch {b['id']} ({b.get('recipe')}): {total} frames, {len(rows)} changed"
                   f" ({', '.join(f'{w} {k}' for w, k in kinds.items())}), {total - len(rows)} untouched")
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["reimport"]:
        # reimport CLS --id ID --doc TEXT: (re)write the class's `reimport` entry from the built atlas (D-HW42)
        cls, opts = argv[1], dict(zip(argv[2::2], argv[3::2]))
        man, snap = load(), snapshot(REPO)
        hold = json.loads((REPO / ATLAS).read_text())["sheets"][f"{cls}@hw"].get("bladeHold")
        man.setdefault("reimport", {})[cls] = {"id": opts["--id"], "doc": opts["--doc"], **snap["sheets"][cls],
                                               "hold": _h(_canon(_hold(hold)))}
        from gen import hero_hw_frames_pin as PN
        from gen import hero_hw_frames_write as FW
        MANIFEST.write_text(FW.dumps(man) + "\n")
        print(f"reimport {cls}: {len(snap['sheets'][cls]['frames'])} frames; pin {PN.reimport_digest(man, cls)}")
        return 0
    if argv[:1] == ["write"]:
        from gen import hero_hw_frames_write as FW
        return FW.main(argv[1:])
    if not argv:
        from gen import hero_hw_frames_selftest_d as FD
        FD.batch_d_selftest()
    if argv[:1] in (["check"], []):
        from gen import hero_hw_frames_selftest as FS
        if not argv:
            from gen import hero_hw_frames_pin as PN, hero_hw_frames_remark as RM
            for mod in (FS, PN, RM):                    # each prints its own OK line
                mod.selftest()
        f = run_check()
        print("\n".join(f) or "\n".join([f"hero_hw_frames check: OK ({summary(load())})"] + audit(load())))
        return 1 if f else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
