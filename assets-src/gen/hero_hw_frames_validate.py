"""Pass HW P2 repair: the frame-regression manifest's self-explanation (gen/hero_hw_frames.py `validate`) and its
cumulative states. Split out of gen/hero_hw_frames.py when the manifest was made cumulative (before batch F/L), so
both stay under 250 lines; gen/hero_hw_frames.py re-exports every name here. The rules are in that module's docstring.
"""
from __future__ import annotations

import json

WHY = ("redrawn", "derived", "replaced", "regripped")
# a batch's recipe -> its keyed frames' why (hero_hw_patch.yaml: HW-S WP8a, the native patch layer)
KEYED = {"hero_hw_redraw.yaml": "redrawn", "hero_hw.yaml": "regripped", "hero_hw_patch.yaml": "redrawn"}


def states(man: dict) -> list[dict]:
    """[pre-state of batch 0, of batch 1, ..., the expected final state]: {cls: {frame: digest}}, each the baseline
    overlaid by the batches before it, in order."""
    cur = {c: dict(s["frames"]) for c, s in man["baseline"]["sheets"].items()}
    out = [json.loads(json.dumps(cur))]
    for b in man["batches"]:
        for cls, fr in b["changed"].items():
            for n, row in fr.items():
                cur.setdefault(cls, {})[n] = row["post"]
        out.append(json.loads(json.dumps(cur)))
    return out


def earlier_states(man: dict, i: int) -> list[tuple[str, dict]]:
    """The named states strictly before batch i's pre-state, oldest first: ('baseline', the baseline) and (batch id,
    its post-state) for every batch but the last before i. A reversion targets one of them; a target equal to the
    pre-state itself would be no change at all."""
    if not i:
        return []
    st = states(man)
    return [("baseline", st[0])] + [(man["batches"][j]["id"], st[j + 1]) for j in range(i - 1)]


def _frame(f) -> tuple[str, str] | None:
    """(cls, frame) of an annotation key 'cls/frame', else None (an unknown key)."""
    p = f.split("/") if isinstance(f, str) else []
    return (p[0], p[1]) if len(p) == 2 and all(p) else None


def annotations(man: dict, i: int, skip: frozenset = frozenset()) -> list[str]:
    """Batch i's hand-written `body`, `reverts` and `supersedes` against its own transition (its cumulative pre-state
    -> its rows' posts). Each must name a frame the batch changes and actually hold there, else it fails as unknown,
    unchanged, mismatched or stale (never ignored):
      - `body` {cls/frame: reason}: the frame is a regripped key whose body px differ between the pre-state and its
        post, and its row carries the same reason; a row's `body` must be the batch's;
      - `reverts` {cls/frame: state}: the state is one before the pre-state (`baseline` or an earlier batch id), the
        frame's post is that state's digest and differs from the pre-state's, and its row's `revert_to` is the state;
      - `supersedes` [caveat id]: a caveat of an earlier batch, not already superseded, not listed twice, and the batch
        replaces what it pins (a `same` caveat: changes one of its frames; a `grip` caveat: changes its frame's grip).
    Used by `validate` and by the writer (gen/hero_hw_frames_write.py, which passes the frames it already refused as
    `skip`)."""
    b = man["batches"][i]
    bid, ch, pre = b["id"], b.get("changed", {}), states(man)[i]
    tag = f"batch {bid}"
    fails: list[str] = []

    def row_of(kind: str, f):
        cn = _frame(f)
        if cn is None:
            fails.append(f"{tag}: {kind} key {f!r} is not a cls/frame name")
            return None
        if f in skip:
            return None
        r = ch.get(cn[0], {}).get(cn[1])
        if r is None:
            fails.append(f"{tag}: {kind} names {f}, which batch {bid} does not change")
            return None
        return cn, r, pre.get(cn[0], {}).get(cn[1])

    def opt(kind: str, want: type):
        v = b.get(kind, want())
        if isinstance(v, want):
            return v
        fails.append(f"{tag}: `{kind}` must be a {want.__name__}, not {type(v).__name__}")
        return want()
    body, marks, sup = opt("body", dict), opt("reverts", dict), opt("supersedes", list)
    for f, why in sorted(body.items()):
        got = row_of("body", f)
        if got is None:
            continue
        (c, n), r, p = got
        if not isinstance(why, str) or not why.strip():
            fails.append(f"{tag}: body {f}: its reason is empty")
        elif r.get("why") != "regripped":
            fails.append(f"{tag}: body names {f}, a {r.get('why')!r} frame (a `body` reason belongs to a regripped key)")
        elif p is None or p.split(".")[0] == r["post"].split(".")[0]:
            fails.append(f"{tag}: body names {f}, but batch {bid} does not change its body px (stale `body`)")
        elif r.get("body") != why:
            fails.append(f"{tag}: body {f}: its row's reason {r.get('body')!r} is not the batch's {why!r}")
    for c, fr in sorted(ch.items()):
        for n, r in sorted(fr.items()):
            if "body" in r and f"{c}/{n}" not in body:
                fails.append(f"{tag} {c}/{n}: its row has a `body` reason the batch's `body` does not name")
    names = earlier_states(man, i)
    by = dict(names)
    for f, target in sorted(marks.items()):
        got = row_of("reverts", f)
        if got is None:
            continue
        (c, n), r, p = got
        if target not in by:
            fails.append(f"{tag}: reverts {f} to {target!r}, not a state before batch {bid}'s pre-state"
                         f" (one of {[k for k, _ in names]})")
        elif by[target].get(c, {}).get(n) != r["post"]:
            fails.append(f"{tag}: reverts {f} to {target!r}, but its post is not the {target} state's digest"
                         " (stale `reverts`)")
        elif r["post"] == p:
            fails.append(f"{tag}: reverts {f} to {target!r}, but that state's digest is the pre-state's (nothing reverted)")
        elif r.get("revert_to") != target:
            fails.append(f"{tag}: reverts {f} to {target!r}, but its row's revert_to is {r.get('revert_to')!r}")
    cav = {cv.get("id"): cv for j in range(i) for cv in man["batches"][j].get("caveats", [])}
    gone = {c: man["batches"][j]["id"] for j in range(i) for c in man["batches"][j].get("supersedes", [])}
    seen: set = set()
    for cid in sup:
        if cid in seen:
            fails.append(f"{tag}: supersedes {cid!r} twice")
            continue
        seen.add(cid)
        if cid not in cav:
            fails.append(f"{tag}: supersedes {cid!r}, no caveat of an earlier batch")
            continue
        if cid in gone:
            fails.append(f"{tag}: supersedes {cid!r}, already superseded by batch {gone[cid]} (stale `supersedes`)")
            continue
        cv = cav[cid]
        if "grip" in cv:
            frames, part, what = [cv["grip"].get("frame")], 2, "its frame's grip"
        elif "same" in cv:
            frames, part, what = list(cv["same"]), None, "any of its frames"
        else:
            fails.append(f"{tag}: supersedes {cid!r}, a caveat that pins no frame")
            continue
        moved = False
        for f in frames:
            cn = _frame(f)
            r = ch.get(cn[0], {}).get(cn[1]) if cn else None
            p = pre.get(cn[0], {}).get(cn[1]) if cn else None
            if r is not None and p is not None:
                moved |= r["post"] != p if part is None else r["post"].split(".")[part] != p.split(".")[part]
        if not moved:
            fails.append(f"{tag}: supersedes {cid!r} ({' and '.join(map(str, frames))}), but batch {bid} does not"
                         f" change {what} (stale `supersedes`)")
    return fails


def validate(man: dict, keys_of, table_of, recipe_keys) -> list[str]:
    """The manifest explains every change, batch by batch against its own pre-state: keys_of(cls) the sheet's drawn
    keys, table_of(keys) hero_drawn.table, recipe_keys(batch) -> ({cls: {frame}} of the batch's scoped recipe, the
    scope's own errors)."""
    fails, base = [], man["baseline"]["sheets"]
    st = states(man)
    ids = [b.get("id") for b in man["batches"]]
    if len(set(ids)) != len(ids):
        fails.append(f"batch ids {ids} are not unique")
    for i, b in enumerate(man["batches"]):
        bid, ch = b["id"], b["changed"]
        keyed_why = KEYED.get(b.get("recipe"))
        if keyed_why is None:
            fails.append(f"batch {bid}: recipe {b.get('recipe')!r} is not one of {sorted(KEYED)}")
        red, errs = recipe_keys(b)
        fails += [f"batch {bid}: {e}" for e in errs]
        for cls in sorted(set(red) | set(ch)):
            got = {n for n, r in ch.get(cls, {}).items() if r.get("why") == keyed_why}
            if got != red.get(cls, set()):
                fails.append(f"batch {bid} {cls}: {keyed_why} {sorted(got)} != the recipe's keys {sorted(red.get(cls, set()))}")
        pre_st = st[i]
        # the states strictly before this batch's pre-state (a post equal to the pre-state is "not a change")
        earlier = earlier_states(man, i)
        marks = b.get("reverts", {}) if isinstance(b.get("reverts", {}), dict) else {}
        for cls, fr in sorted(ch.items()):
            t = table_of(keys_of(cls))
            for n, r in sorted(fr.items()):
                tag = f"batch {bid} {cls}/{n}"
                why = r.get("why")
                if why not in WHY:
                    fails.append(f"{tag}: why {why!r} not one of {list(WHY)}")
                elif why in KEYED.values() and why != keyed_why:
                    fails.append(f"{tag}: why {why!r} in a {b.get('recipe')} batch (its keyed frames are {keyed_why!r})")
                if n not in base.get(cls, {}).get("frames", {}):
                    fails.append(f"{tag}: not a baseline frame")
                    continue
                p = pre_st[cls][n]
                if i and r.get("pre") != p:
                    fails.append(f"{tag}: pre {r.get('pre')} is not the frame's digest {p} in batch {bid}'s pre-state")
                if r["post"] == p:
                    fails.append(f"{tag}: its post digest is the pre-batch-{bid} state's (not a change)")
                hit = [name for name, s in earlier if s[cls][n] == r["post"]]
                want = marks.get(f"{cls}/{n}")
                if hit and r.get("revert_to") not in hit:
                    fails.append(f"{tag}: post equals the {hit[-1]} state's digest: a reversion must be marked revert_to"
                                 f" (in the batch's reverts)")
                if r.get("revert_to") is not None and (r["revert_to"] not in hit or want != r["revert_to"]):
                    fails.append(f"{tag}: revert_to {r['revert_to']!r} does not match its post / the batch's reverts")
                if why == "derived":
                    spec = t.get(n)
                    ends = ([spec[1]] + ([spec[2]] if spec[0] == "bridge" else [])) if spec else None
                    if ends is None or r.get("from") != ends:
                        fails.append(f"{tag}: derived from {r.get('from')}, but hero_drawn.table gives {ends}")
                    elif not any(e in fr for e in ends):
                        fails.append(f"{tag}: derived, but none of {ends} changed in batch {bid}")
                if why == "replaced" and ("ready" not in red.get(cls, set())
                                          or not isinstance(r.get("shift"), list) or r["shift"] == [0, 0]):
                    fails.append(f"{tag}: replaced needs a non-zero shift and READY redrawn in batch {bid}")
                if why == "regripped" and r["post"].split(".")[0] != p.split(".")[0] and not r.get("body"):
                    fails.append(f"{tag}: regripped, but its body px changed with no `body` reason (plan 4.5a)")
        for rl, frames in sorted(b.get("rejected_leads", {}).items()):
            for f in frames["frames"]:
                c, n = f.split("/")
                if n not in ch.get(c, {}):
                    fails.append(f"batch {bid} {rl}: {f} is listed as changed but batch {bid} does not change it")
        # `body`, `reverts` and `supersedes` must each hold in this batch's own transition (fail closed when stale)
        fails += annotations(man, i)
    return fails


def scoped_keys(b: dict, redraw: dict, grip_rows) -> tuple[dict, list[str]]:
    """The keyed frames of batch b from its own recipe scope: `jobs` of hero_hw_redraw.yaml (`redraw` = its parsed
    recipe) or grip `rows` of hero_hw.yaml (`grip_rows(cls)` = the class's `grips:` rows), with the scope's errors."""
    out: dict[str, set] = {}
    errs: list[str] = []
    if b.get("recipe") == "hero_hw_redraw.yaml":
        if not isinstance(b.get("jobs"), dict) or not b["jobs"]:
            return {}, ["a hero_hw_redraw.yaml batch needs its `jobs` scope ({cls: [job]})"]
        for cls, jobs in sorted(b["jobs"].items()):
            for job in jobs:
                spec = redraw.get(cls, {}).get(job)
                if spec is None:
                    errs.append(f"job {cls}/{job} is not in hero_hw_redraw.yaml")
                    continue
                out.setdefault(cls, set()).update(k.lower() for k in spec["keys"])
    elif b.get("recipe") == "hero_hw.yaml":
        if not isinstance(b.get("rows"), dict) or not b["rows"]:
            return {}, ["a hero_hw.yaml batch needs its `rows` scope ({cls: {key: {field: value}}})"]
        for cls, rows in sorted(b["rows"].items()):
            have = grip_rows(cls) or {}
            for key, pin in sorted(rows.items()):
                row = have.get(key)
                if not isinstance(row, dict):
                    errs.append(f"{cls}/{key}: no grip row in hero_hw.yaml")
                    continue
                for f, v in sorted(pin.items()):
                    if row.get(f) != v:
                        errs.append(f"{cls}/{key}: hero_hw.yaml row {f} is {row.get(f)!r}, the batch pins {v!r}")
                out.setdefault(cls, set()).add(key)
    from gen.hero_hw_patch import scope   # HW-S WP8a: a hero_hw_patch.yaml batch's `patches` ({cls: {key: sha256}})
    return scope(b) if b.get("recipe") == "hero_hw_patch.yaml" else (out, errs)
