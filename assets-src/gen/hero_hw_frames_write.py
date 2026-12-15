"""Pass HW P2 repair: maintenance of the frame-regression manifest (gen/hero_hw_frames.py; its selftests are
gen/hero_hw_frames_selftest*.py).

  python3 -I assets-src/gen/hero_hw_frames.py write --batch ID --pre-root DIR

rebuilds batch ID's `changed` in gen/hero_hw_frames.json from the atlas under DIR (a copy of the repo just before the
batch, laid out like it: assets/sprites/battle-characters-ai.json and its pages, assets-src/gen/approved/<cls>/hw/
battle.json) and the current atlas. The batch's hand-written entry (`id`, `recipe`, its scope `jobs` or `rows`,
`doc`, `reasons`, and optional `rejected_leads`, `caveats`, `supersedes`, `reverts`, `body`, `remarked`: a hero_hw.yaml
grip row an earlier batch pinned, marked again in this batch, gen/hero_hw_frames_remark.py) must already be in the manifest;
only its `changed` is written, and only the last batch may be written (a later batch's pre-state would move under it).
The first batch (D) also rebuilds the baseline from DIR; a later batch instead requires DIR's snapshot to be exactly
the manifest's cumulative pre-state of the batch (the baseline overlaid by every earlier batch), so the batch is
classified against that state, never against the original baseline. Every changed frame is classified: the batch's
keyed frames (`redrawn`: a key of its `jobs`; `regripped`: a key of its grip `rows`), `replaced` (its body and fist
cells are the pre-state's moved by one whole-px shift, and its grip the same moved by it: READY's redraw moved every
key's foot anchor), else `derived` (a bridge, drop or alias of hero_drawn.table). A frame none of these explains, or a
reversion to an earlier state not marked in the batch's `reverts`, stops the write (exit 1): it is a regression to
fix, not an entry to add. So does a stale annotation: a `body`, `reverts` or `supersedes` entry that does not hold in
the batch's own transition (gen/hero_hw_frames_validate.py `annotations`, the rule `check` applies too). RL frames get
their `rl` tag from the batch's `rejected_leads`. The candidate is then run through the full check (`validate`, the
atlas comparison and the pins of gen/hero_hw_frames_pin.py) before it is written; a failing candidate is not written.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from gen import hero_hw_frames as F

SHIFT_MAX = 10


def _shift(a: np.ndarray, dx: int) -> np.ndarray:
    o = np.zeros_like(a)
    if abs(dx) >= a.shape[1]:
        return o
    if dx >= 0:
        o[:, dx:] = a[:, :a.shape[1] - dx]
    else:
        o[:, :dx] = a[:, -dx:]
    return o


def _pure_shift(pre: tuple, post: tuple, gpre: dict | None, gpost: dict | None) -> int | None:
    """The whole-px x shift that maps the pre body and fist cells and grip exactly onto the post ones, if any."""
    for dx in range(-SHIFT_MAX, SHIFT_MAX + 1):
        if dx and all(np.array_equal(_shift(a, dx), b) for a, b in zip(pre, post)):
            if (gpre is None) != (gpost is None):
                return None
            if gpre is None:
                return dx
            want = dict(gpre, x=round(gpre["x"] + dx, 2))
            if "second" in gpre:
                want["second"] = [round(gpre["second"][0] + dx, 2), gpre["second"][1]]
            return dx if want == gpost else None
    return None


def build(pre_root: Path, root: Path, old: dict, bid: str, table_of=None, recipe_keys=None) -> tuple[dict, list[str]]:
    """(the manifest with batch bid's `changed` rebuilt, the errors that refuse the write). table_of(keys) and
    recipe_keys(batch) -> ({cls: {frame}}, errors) default to hero_drawn.table and the batch's scope in the real recipes
    (the selftests inject synthetic ones). `old` is never modified, and the result shares no object with it."""
    if table_of is None:
        from gen import hero_drawn as HD
        table_of = HD.table
    if recipe_keys is None:
        from gen import hero_hw as H
        from gen import hero_hw_redraw as RD
        recipe_keys = lambda b: F.scoped_keys(b, RD.recipe(), lambda cls: (H.recipes().get(cls) or {}).get("grips"))  # noqa: E731
    old = json.loads(json.dumps(old))
    ids = [b["id"] for b in old.get("batches", [])]
    if bid not in ids:
        return old, [f"batch {bid}: no hand-written entry in {F.MANIFEST.name} (add id, recipe, jobs / rows, doc first)"]
    i = ids.index(bid)
    if i != len(ids) - 1:
        return old, [f"batch {bid}: only the last batch ({ids[-1]}) may be rewritten; its successors' pre-states would move"]
    ob = old["batches"][i]
    pre_cells, pre_atlas = F.cells(pre_root)
    cur_cells, cur_atlas = F.cells(root)
    cur = F.snapshot(root)
    pre_snap = F.snapshot(pre_root)
    errs: list[str] = []
    if i == 0:
        baseline = dict(pre_snap, rev=old.get("baseline", {}).get("rev", ""))
    else:
        baseline = old["baseline"]
        want = F.states(old)[i]
        for cls in sorted(set(want) | set(pre_snap["sheets"])):
            got = pre_snap["sheets"].get(cls, {}).get("frames", {})
            for n in sorted(set(want.get(cls, {})) | set(got)):
                if want.get(cls, {}).get(n) != got.get(n):
                    errs.append(f"{cls}/{n}: --pre-root is not batch {bid}'s cumulative pre-state ({got.get(n)} != {want.get(cls, {}).get(n)})")
        # D-HW35: the manifest's `weapons.files` re-records a reviewed weapon-art change (as `check` reads it)
        expect = {**baseline, "weapons": old.get("weapons", {}).get("files", baseline["weapons"])}
        for sect in ("atlas_top", "nonhw_entries", "nonhw_pages", "weapons"):
            if pre_snap[sect] != expect[sect]:
                errs.append(f"{sect}: --pre-root differs from the baseline (no batch may change it)")
        if errs:
            return old, errs
    for cls in sorted(set(pre_snap["sheets"]) ^ set(cur["sheets"])):
        errs.append(f"{cls}@hw: sheet {'added' if cls in cur['sheets'] else 'removed'}; a batch may change frames only")
    for cls in sorted(set(pre_snap["sheets"]) & set(cur["sheets"])):
        a, b = pre_snap["sheets"][cls]["frames"], cur["sheets"][cls]["frames"]
        errs += [f"{cls}/{n}: frame {'added' if n in b else 'removed'}; a batch may change frames only"
                 for n in sorted(set(a) ^ set(b))]
    if errs:
        return old, errs
    man0 = dict(old, baseline=baseline)
    keyed, kerr = recipe_keys(ob)
    errs += [f"batch {bid}: {e}" for e in kerr]
    why_k = F.KEYED.get(ob.get("recipe"), "redrawn")
    earlier = F.earlier_states(man0, i)
    rl_of = {f: rl for rl, v in ob.get("rejected_leads", {}).items() for f in v["frames"]}
    marks = ob.get("reverts") if isinstance(ob.get("reverts"), dict) else {}
    changed: dict = {}
    refused: set = set()                    # frames already refused here: their annotations are not re-reported
    for cls, s in sorted(cur["sheets"].items()):
        keys = json.loads((root / "assets-src/gen/approved" / cls / "hw/battle.json").read_text())["poses"]
        t = table_of(keys)
        for n, d in sorted(s["frames"].items()):
            p = pre_snap["sheets"].get(cls, {}).get("frames", {}).get(n)
            if p == d:
                continue
            g0 = pre_atlas["sheets"][f"{cls}@hw"].get("grips", {}).get(n)
            g1 = cur_atlas["sheets"][f"{cls}@hw"].get("grips", {}).get(n)
            row: dict = {"post": d}
            if i:
                row["pre"] = p
            sh = _pure_shift(pre_cells[cls][n], cur_cells[cls][n], g0, g1) if n in pre_cells.get(cls, {}) else None
            if n in keyed.get(cls, set()):
                row["why"] = why_k
                if why_k == "regripped" and p is not None and d.split(".")[0] != p.split(".")[0]:
                    body = (ob.get("body") if isinstance(ob.get("body"), dict) else {}).get(f"{cls}/{n}")
                    if not body:
                        errs.append(f"{cls}/{n}: regripped, but its body px changed; name the change in the batch's `body`")
                        refused.add(f"{cls}/{n}")
                        continue
                    row["body"] = body
            elif sh is not None and ("ready" in keyed.get(cls, set()) or n not in t):
                # `replaced` is READY's redraw moving a key's foot anchor, so it needs READY keyed in the batch
                # (validate). Without that, a bridge or drop that moved by a whole px did so with its endpoint (fix
                # round 2: a patch erased a stub, the box of master slash_follow shrank and slash_b2, re-timed toward
                # that box, moved 1 px): it is `derived`, below. A frame that is no table relation stays `replaced`
                # and validate refuses it
                row.update(why="replaced", shift=[sh, 0])
            elif n in t:
                spec = t[n]
                row.update(why="derived", kind=spec[0], **{"from": [spec[1]] + ([spec[2]] if spec[0] == "bridge" else [])})
            else:
                errs.append(f"{cls}/{n}: changed, and neither {why_k}, a pure shift nor a bridge / drop / alias")
                refused.add(f"{cls}/{n}")
                continue
            hit = [name for name, sst in earlier if sst.get(cls, {}).get(n) == d]
            if hit:
                if marks.get(f"{cls}/{n}") not in hit:
                    errs.append(f"{cls}/{n}: reverted to the {hit[-1]} state's digest; mark it in the batch's `reverts`"
                                " if intended")
                    refused.add(f"{cls}/{n}")
                    continue
                row["revert_to"] = marks[f"{cls}/{n}"]
            if f"{cls}/{n}" in rl_of:
                row["rl"] = rl_of[f"{cls}/{n}"]
            changed.setdefault(cls, {})[n] = row
    for cls, fr in sorted(changed.items()):
        moved = {n for n, d in cur["sheets"][cls]["frames"].items() if d != pre_snap["sheets"][cls]["frames"][n]}
        for n, row in sorted(fr.items()):
            if row["why"] == "derived" and not moved & set(row["from"]):
                errs.append(f"{cls}/{n}: changed as a {row['kind']} of {row['from']}, none of which batch {bid} changes")
    batch = {k: v for k, v in ob.items() if k != "changed"}
    batch["changed"] = changed
    man = {"about": old.get("about", ""), "baseline": baseline, "batches": old["batches"][:i] + [batch]}
    if "weapons" in old:                    # D-HW35: the re-recorded weapon files are kept, never dropped by a write
        man["weapons"] = old["weapons"]
    # fail closed: a `body`, `reverts` or `supersedes` entry that does not hold in this transition refuses the write
    errs += F.annotations(man, i, frozenset(refused))
    return man, errs


def dumps(o, ind: int = 0) -> str:
    """Sorted JSON, one line per leaf container under 118 chars, so a frame is one line and a diff names it."""
    flat = json.dumps(o, sort_keys=True, separators=(", ", ": "))
    if not isinstance(o, (dict, list)) or len(flat) + ind < 118 or not o:
        return flat
    pad = " " * (ind + 1)
    if isinstance(o, list):
        return "[\n" + ",\n".join(pad + dumps(v, ind + 1) for v in o) + "\n" + " " * ind + "]"
    return ("{\n" + ",\n".join(f"{pad}{json.dumps(k)}: {dumps(o[k], ind + 1)}" for k in sorted(o))
            + "\n" + " " * ind + "}")


def main(argv: list[str], checker=None) -> int:
    """`write --batch ID --pre-root DIR` (no `--batch`: the manifest's last batch, the only one that may be written).
    checker(candidate) -> fail lines defaults to the full hero_hw_frames check of the repo (the selftests inject
    their synthetic relations)."""
    opts = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or set(opts) - {"--batch", "--pre-root"} or "--pre-root" not in opts:
        print(__doc__)
        return 2
    old = F.load()
    bid = opts.get("--batch") or old["batches"][-1]["id"]
    pre = Path(opts["--pre-root"])
    if not (pre / F.ATLAS).is_file():
        print(f"hero_hw_frames write: --pre-root {pre} has no {F.ATLAS}")
        return 2
    man, errs = build(pre, F.REPO, old, bid)
    if errs:
        print("\n".join(errs) + f"\nhero_hw_frames write: batch {bid} not written ({len(errs)} unexplained changes)")
        return 1
    # the candidate is validated and checked against the atlas (and its pins) before it may replace the manifest
    errs = (checker or (lambda m: F.run_check(F.REPO, m)))(man)
    if errs:
        print("\n".join(errs) + f"\nhero_hw_frames write: batch {bid} not written (the candidate fails its check:"
              f" {len(errs)} lines)")
        return 1
    F.MANIFEST.write_text(dumps(man) + "\n")
    print(f"hero_hw_frames write: batch {bid} written ({F.summary(man)})")
    return 0
