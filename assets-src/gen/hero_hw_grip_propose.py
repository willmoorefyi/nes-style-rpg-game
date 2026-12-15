"""Pass HW-S (sword hold, WP1): the mechanical fist candidates of every in-scope hero frame (oracle design section 2,
steps 1 to 3 and "Derived frames"). A library of hero_hw_grip.py (`propose`).

Scope: the frames a sword or katana shows on: every drawn key but the heavy, thrust, flail and punch keys, the bridges
and drops hero_drawn.table derives from them, and the aliases (entries that point at their source, never measured).
HW-F F1 (`propose --profiles`, hero_hw_grip_scope.py): instead of that sword set, only the keys and bridges of the
named other attack profiles, for the classes that play them with a weapon; each profile's frames are seeded by its
own weapon (hero_hw_grip_env.py), and <p>_b1 carries from `ready` as the committed record answers it.

Seeds of a frame, each run through hero_hw_grip_snap.candidate (steps 2 and 3):
  placement  the grip of the class's sword as the game places it today (hero_hw_poses.HoldAtlas.placement, in every
             animation that shows the frame): the weapon hand
  labels     the coordinates of $TF_WIP_DIR/hw/hw-weapons-v3/hands/<cls>_labels.json for the key (`recorded_at`,
             `proposed_at`, `free_fist_at`); only the coordinates are read (its layers are wrong)
  recorded   the atlas's recorded grip, where a weaponHands override moved the placement off it (often the other hand)
  carried:n  a bridge or drop: candidate n of its key A, carried through the bridge the way grips are
             (hero_drawn.carry on the coordinate image); a drop re-measures from A's fist itself
  second     HW-F F1: the atlas's recorded second fist of a two-hand grip (the heavy keys)
  record:h   HW-F F1, on the `ready` of a profile set only: hand h (lead, rear) of the committed record, not snapped
  manual     `propose --seeds FILE` ({"<cls>": {"<frame>": [[x, y], ...]}}): a point for a drawn hand no box was on
  blob       not in the design (hero_hw_grip_blobs.py): the most fist-like hand-colour spots fill the frame up to
             MAX_CANDS candidates, so the second hand has a box to choose. A candidate lists its seeds, so a
             blob-only box is always told apart.
Seeds that land within MERGE px of each other are one candidate. Candidates are numbered left to right.

A derived frame is asked of the labellers (`ask`) when a seeded candidate of its key A failed to carry: step 2 fails,
or the fist travelled over hero_hand.BRIDGE_MOVE px from A's (the design's "moves over 5 px" read as the fist's travel
from A's fist: step 2 already refuses a fixed point over 3 px from its carried seed, and a fist that travelled has a
new pose, so A's answers may not hold). A blob candidate of A that fails to carry is asked only if the labellers
choose it (`apply` lists the frame under `needs_label`).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from gen import hero_drawn as HDR
from gen import hero_hw_patch as HPA
from gen import hero_hand as HH
from gen import hero_hw_grip_blobs as GB
from gen import hero_hw_frames as HF
from gen import hero_hw_grip_scope as GSC
from gen import hero_hw_grip_snap as GS
from gen import kneel_bridge as KB
from gen.hero_hw_grip_env import LABELS, Env                                    # noqa: F401  (this module's names)
from gen.hero_hw_grip_scope import FAMILIES, OTHER_PROFILES, scope              # noqa: F401

MERGE = 3.0         # native px: two fixed points closer than this are one fist
MAX_CANDS = 6       # blob candidates fill a frame up to this many boxes (seeded ones are always kept)
VERSION = 1


def gather(cell: np.ndarray, cols, seeds, masks) -> tuple[list[dict], list[dict]]:
    """(the candidates the seeds snap to, the rejected seeds) of one frame; seeds within MERGE px are one candidate."""
    cands: list[dict] = []
    rejected: dict[tuple, dict] = {}
    for src, at in dict.fromkeys(seeds):
        c = GS.candidate(cell, cols, at, masks)
        pt = [round(float(at[0]), 2), round(float(at[1]), 2)]
        if not c.pop("ok"):
            rejected.setdefault(tuple(pt), {"at": pt, "from": [], "why": c["why"]})["from"].append(src)
            continue
        seed = {"from": src, "at": pt, "moved": c.pop("moved")}
        same = next((d for d in cands if math.dist(d["fist"], c["fist"]) < MERGE), None)
        if same is None:
            cands.append({**c, "seeds": [seed]})
        else:
            same["seeds"].append(seed)
    return cands, list(rejected.values())


def _number(cands: list[dict]) -> list[dict]:
    """Left to right, top to bottom: the numbers say nothing of where a box came from."""
    cands.sort(key=lambda c: (c["fist"][0], c["fist"][1]))
    for n, c in enumerate(cands, 1):
        c["n"] = n
    return cands


def carried(spec: tuple, fr: dict, name: str, foot: int, pts: list, patched=None) -> tuple[list, str]:
    """(where key A's points land on the derived frame `name`, how): through the bridge's coordinate image when the
    bridge rebuilds to the atlas frame, as they are on a drop or a bridge that fell back to the whole key A.
    `patched(img)`: the bridge with the frame's `derived: true` native patch on it (fix round 2, hero_hw_patch: the
    atlas build paints it after the warp), so such a frame still counts as rebuilt."""
    src = fr[spec[1]][0]
    if spec[0] == "drop" or np.array_equal(fr[name][0], src):
        return [list(p) for p in pts], "direct"
    o = KB.options(None, "hero_drawn")
    dst = fr[spec[2]][0]
    img = KB.reink(KB.clear_border(KB.toward(src, dst, spec[3], o), foot), src, None)
    if not (np.array_equal(img, fr[name][0]) or (patched and np.array_equal(patched(img), fr[name][0]))):
        # not hero_drawn's frame (a patched or hand-made bridge)
        return [list(p) for p in pts], "direct (the bridge did not rebuild)"
    co = KB.clear_border(KB.toward(HDR._coords(src), dst, spec[3], o), foot)
    sc = HDR._coords(src)
    return [HDR.carry(p, sc, co) or list(p) for p in pts], "bridge"


def _has(c: dict, src: str) -> bool:
    return any(s["from"] == src for s in c["seeds"])


def propose_class(env: Env, cls: str, profiles: list[str] | None = None) -> dict:
    """`profiles` None: the sword set. Else (HW-F F1) the frames of those other attack profiles the class plays
    with a weapon, each seeded by its profile's weapon (`weapons`)."""
    meta = env.meta(cls)
    cols, fr = meta["hand_colours"], env.cells[cls]
    foot = env.atlas["sheets"][f"{cls}@hw"]["footRow"]
    held = {p: w for p in profiles or () if (w := env.weapon(cls, p))}
    sword = env.weapon(cls) if profiles is None else None
    wid_of = lambda n: held.get(GSC.profile_of(n), sword)                                        # noqa: E731
    sc = scope(meta["poses"], None if profiles is None else list(held))
    masks = {n: GS.hand_mask(fr[n][0], cols) for n, spec in sc.items() if spec[0] != "alias"}
    # pass 1, the keys: what the design's seeds snap to; the placement's fists are the class's fist model
    seeded = {}
    for n, spec in sc.items():
        if spec[0] == "key":
            seeds = env.seeds(cls, n, wid_of(n))
            seeded[n] = (seeds, *gather(fr[n][0], cols, seeds, masks[n]))
    # a profile set's bridge from a key outside the set (`ready`): that key as the committed record answers it
    frames: dict[str, dict] = {a: GSC.context(env.record(cls), cls, a, HF._cell(fr[a][0])) for a in dict.fromkeys(
        spec[1] for spec in sc.values() if spec[0] != "key" and spec[1] not in sc)}
    ref = GB.reference([(fr[n][0], c) for n, (_s, cands, _r) in seeded.items() for c in cands if _has(c, "placement")]
                       + [(fr[a][0], c) for a, f in frames.items() for c in f["candidates"]], cols)
    for name, spec in sc.items():
        if spec[0] == "alias":
            frames[name] = {"source": "alias", "of": spec[1], "body": HF._cell(fr[name][0])}
            continue
        cell = fr[name][0]
        f: dict = {"body": HF._cell(cell), "source": "measured" if spec[0] == "key" else "carried",
                   "anims": env.anims(name), "weapon_hand": env.weapon_hands(cls, name)}
        if spec[0] == "key":
            seeds, cands, rej = seeded[name]
        else:                                   # pass 2, a derived frame: key A's numbered candidates carried over
            if spec[0] == "bridge" and spec[3] >= 0.5:  # `apply` copies closed, side and fore from the nearer key: A
                raise SystemExit(f"hero_hw_grip propose: {cls} {name}: a bridge at u {spec[3]} is nearer its key B")
            a = frames[spec[1]]["candidates"]
            fix = lambda im, n=name: HPA.derived_on(cls, n, im, env.root / "assets-src" / "gen")     # noqa: E731
            pts, how = carried(spec, fr, name, foot, [c["fist"] for c in a], fix)
            seeds = [(f"carried:{c['n']}", tuple(p)) for c, p in zip(a, pts)] + env.seeds(cls, name, wid_of(name))
            cands, rej = gather(cell, cols, seeds, masks[name])
            f.update({"of": spec[1], "kind": spec[0], "carry_by": how})
        cands = _number(cands + GB.blobs(cell, cols, masks[name], cands, ref, MAX_CANDS - len(cands), foot))
        g = meta["grips"].get(name) or {}
        fit = g.get("fit") or {}
        f.update({"placement": next((list(at) for src, at in seeds if src == "placement"), None),
                  # the importer's own measure of the recorded grip's hand (step 5 compares `fore` with it)
                  "importer": {"at": g["at"], "forearm": fit["forearm"]} if fit.get("forearm") is not None else None,
                  "weapon_cand": next((c["n"] for c in cands if _has(c, "placement")), None),
                  "candidates": cands, "rejected": rej})
        if spec[0] != "key":
            carry = {}
            for c in frames[spec[1]]["candidates"]:
                to = next((d for d in cands if _has(d, f"carried:{c['n']}")), None)
                travel = round(math.dist(to["fist"], c["fist"]), 2) if to else None
                carry[str(c["n"])] = {"to": to["n"] if to else None, "travel": travel,
                                      "ok": bool(to) and travel <= HH.BRIDGE_MOVE,
                                      "seeded": any(s["from"] != "blob" for s in c["seeds"])}
            f["carry"] = carry
            # asked up front when a fist the design's seeds found does not carry; a blob the labellers choose that
            # does not carry is asked after `apply` (its `needs_label` list)
            f["ask"] = not all(v["ok"] for v in carry.values() if v["seeded"])
        frames[name] = f
    return {"class": cls, "version": VERSION, **({"weapon": sword} if profiles is None else {"weapons": held}),
            "hand_colours": cols, "frames": frames}


def counts(prop: dict) -> dict:
    fs = [f for f in prop["frames"].values() if f["source"] not in ("alias", "record")]
    return {"frames": len(fs), "aliases": sum(f["source"] == "alias" for f in prop["frames"].values()),
            "candidates": sum(len(f["candidates"]) for f in fs),
            "blob_only": sum(all(s["from"] == "blob" for s in c["seeds"]) for f in fs for c in f["candidates"]),
            "rejected": sum(len(f["rejected"]) for f in fs),
            "under2": sum(len(f["candidates"]) < 2 for f in fs),
            "ask": sum(f.get("ask", True) for f in fs)}


def write(env: Env, classes: list[str], out: Path, profiles: list[str] | None = None) -> dict[str, dict]:
    """One `<cls>.proposal.json` a class; a class that plays none of `profiles` with a weapon gets no file."""
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for cls in classes:
        prop = propose_class(env, cls, profiles)
        if not counts(prop)["frames"]:
            continue
        (out / f"{cls}.proposal.json").write_text(json.dumps(prop, indent=1) + "\n")
        res[cls] = counts(prop)
    return res
