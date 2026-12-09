"""Pass MSR drawn rigs (docs/MONSTER_REGEN_PLAN.md 2.5): the checks of a `mode: drawn` or `mode: hybrid` rig.

alpha, palette, magenta, the bridge frame checks, feet (the lowest opaque row kept), clipping, every drawn sequence's
continuity (a step between two keys is the approved art itself; a step from bridge(A -> B) on to B takes
monster_drawn.SWAP_SHARE, every other 0.5, the kneel steps kneel_checks.continuity_share), holds, the kneel K-checks
and the lock (monster_check.lock_frames). A hybrid rig also runs the joint rig's checks on its joint frames.
"""
from __future__ import annotations

import json

import numpy as np

from gen import monster_drawn as MD


def _key_like(n: str, kfs: dict, gen: dict) -> bool:
    return n in kfs or (n in gen and gen[n].get("drawn") in ("key", "bright"))


def step_fails(seq: str, names: list[str], imgs: dict, arrs: dict, gen: dict, sid: str, cell_h: int) -> list[tuple]:
    """[(a, b, failure, frame entry)] of a sequence's steps that fail continuity."""
    from gen import anim_checks as C
    from gen import kneel_checks as KC
    from gen import monster_anim as MA
    out = []
    for a, b in zip(names, names[1:]):
        ra, rb = MA.resolve(a, imgs), MA.resolve(b, imgs)
        if _key_like(ra, arrs, gen) and _key_like(rb, arrs, gen):
            continue                                   # two drawn keys: the approved art itself
        f = gen[rb] if not _key_like(rb, arrs, gen) else gen[ra]
        span = (imgs[f["src"]], imgs[f["toward"]])
        shown = gen[rb]["src"] if rb in gen and gen[rb].get("drawn") == "key" else rb
        swap = ra in gen and gen[ra].get("drawn") == "bridge" and gen[ra]["toward"] == shown
        share = KC.continuity_share(seq, a, b, gen, sid) if seq == "kneel" else MD.SWAP_SHARE if swap else 0.5
        out += [(a, b, e, f) for e in C.continuity(imgs[ra], imgs[rb], span, cell_h, share)]
    return out


def check_sprite(sid: str, cfg: dict, kfs: dict, meta: dict, gen: dict | None = None,
                 with_lock: bool = True) -> dict[str, list[str]]:
    """{group: failures}."""
    from gen import anim_checks as C
    from gen import kneel_checks as KC
    from gen import monster_anim as MA
    from gen import monster_check as MC
    gen = gen if gen is not None else MD.generate(sid, cfg, kfs, meta)
    arrs = {k: np.asarray(v.convert("RGBA")) for k, v in kfs.items()}
    allowed = MC.palette(kfs)
    rep: dict[str, list[str]] = {}
    drawn = {n: f for n, f in gen.items() if "drawn" in f}
    hybrid = MD.mode(cfg) == "hybrid"
    if hybrid:
        joint = {k: v for k, v in cfg.items() if k != "mode"}
        jgen = {n: f for n, f in gen.items() if n not in drawn}
        rep.update(MC.check_sprite(sid, joint, MD.base(kfs, meta), meta, jgen, with_lock=False))
    imgs = {**arrs, **{n: f["img"] for n, f in gen.items()}}
    bottom, floating = int(meta["bottom_row"]), bool(meta.get("floating") or cfg.get("floating"))
    for n, f in drawn.items():
        a = f["img"]
        out = C.binary_alpha(a) + C.palette_lock(a, allowed) + C.clipping(a)
        if f["drawn"] in ("bridge", "drop"):
            out += MD.frame_fail(n, a, imgs[f["src"]], imgs[f["toward"]], f["u"], bottom, allowed, sid, floating)
        rep[n] = out
    if not hybrid:
        if "kneel" in arrs:
            rep.update(KC.ai_checks(sid, cfg, kfs, meta, gen, allowed, arrs["idle"], arrs["kneel"], bottom, floating))
        for n in ("kneel_in1", "kneel_in2", "kneel_b"):
            if n in gen:
                f = gen[n]
                rep[n] = rep.get(n, []) + KC.bridge_frame(n, f["img"], imgs[f["src"]], imgs[f["toward"]], f["u"],
                                                          f["img"].shape[0], allowed)
    cell_h = arrs["idle"].shape[0]
    for seq, names in MD.SEQUENCES.items():
        if MD.NEEDS.get(seq, "idle") not in arrs or (hybrid and not any(n in drawn for n in names)):
            continue
        rep[f"sequence:{seq}"] = [f"{a}->{b}: {e}" for a, b, e, _ in step_fails(seq, names, imgs, arrs, gen, sid,
                                                                              cell_h)]
    if not hybrid:
        from gen import monster_drawn_orbit as MDO        # MSR K6: the orbit frames' checks
        rep.update(MDO.checks(gen, cfg, allowed))
    rep["holds"] = C.holds_cap([h["frame"] for h in cfg.get("holds") or []])
    if with_lock:
        lp = MA.lock_path(sid)
        lock = json.loads(lp.read_text()) if lp.exists() else {}
        rep["lock"] = C.lock_match(MC.lock_frames(gen, kfs, meta), lock) if lock else [f"no lock file {lp.name}"]
    return rep
