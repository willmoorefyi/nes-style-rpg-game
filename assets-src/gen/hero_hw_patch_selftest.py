"""Pass HW-S (sword hold, WP8a): the native patch layer's selftest, on a synthetic hero (no atlas, no recipe).

Run by `hero_hw_patch.py selftest` and by the gates' selftest (hero_hw_gates_selftest: G13). The hero is a block
figure with a black face shadow holding two 1 x 2 px gold eyes, a slot of background cut through one leg, soles on
the foot row. The clean patch fills the slot with the leg's own colours and must pass every clause; then one fault a
clause is seeded and each must be caught, by that clause:

  sha      the recipe row names another sha256
  alpha    a half-transparent patch px
  region   a 25 x 6 px region; a region that is not a box
  inside   a patch px outside its region
  outside  the approved cell differs from the unpatched cell outside the region
  applied  the approved cell is not the unpatched cell with the patch applied (a px inside the region)
  size     a patch that changes nothing (stale); a patch that changes 201 px
  colour   a patch colour the class's sheet does not have
  box      a patch that grows the figure 3 px to the side; a patch that erases a 9 px stub off the figure's top
           (ruling R20: the box may shrink 8 px a side)
  foot     a patch that lengthens the sole on the foot row by 3 px
  eyes     a patch that paints an eye out
(passing: a 2 px growth of the box and of the foot row; a patch that adds an eye; an erasing #00FFFF px; a patch
that erases an 8 px stub off the figure's top, R20)
Then the importer's hook (`apply`: paints, erases, logs; refuses another file, an unknown key, a row without its
fields), the manifest scope (`scope`) and `check` on a recipe it cannot read as patches (an unknown class, a bad row).
Fix round 2, a `derived: true` row (a patch on a bridge or drop, painted by the atlas build after the warp): the
importer's `apply` leaves it alone and the atlas build's `apply(derived=True)` paints it and nothing else, refusing a
frame that is not derived; `place` accepts it on a bridge and a drop and refuses it on a drawn key, on an alias and
on an unknown frame, and refuses a plain row on a frame the sheet does not draw.
"""
from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from gen import hero_hw_patch as HPA
from gen import hero_hw_patch_rules as PR

K, G, D, E = (6, 4, 10), (60, 70, 80), (40, 40, 50), (230, 200, 110)     # outline, cloth, shade, eye
COLOURS = {K, G, D, E}
REGION = [30, 60, 33, 66]


def hero() -> np.ndarray:
    a = np.zeros((80, 80, 4), np.uint8)

    def box(x0, y0, x1, y1, c):
        a[y0:y1 + 1, x0:x1 + 1] = (*c, 255)
    box(24, 20, 50, 76, G)                  # the body, soles on the foot row
    box(28, 24, 46, 36, K)                  # the face shadow
    box(32, 28, 32, 29, E)                  # two eyes
    box(40, 28, 40, 29, E)
    a[60:67, 30:34] = 0                     # the slot through the leg
    return a


def patch(px: dict) -> np.ndarray:
    """{(x, y): rgb | (r, g, b, a)} as a patch image."""
    p = np.zeros((80, 80, 4), np.uint8)
    for (x, y), c in px.items():
        p[y, x] = c if len(c) == 4 else (*c, 255)
    return p


def fill() -> dict:
    return {(x, y): (G if x < 33 else D) for x in range(30, 34) for y in range(60, 67)}


def case(px: dict | None = None, region=None, post=None, sha: str = "s", stub: int = 0) -> list[str]:
    """The failed clauses of one patch on the synthetic hero (`post`: a function editing the approved cell; `stub`:
    the hero holds a leftover stick of that many px above its top, column 36)."""
    pre, p = hero(), patch(fill() if px is None else px)
    pre[20 - stub:20, 36] = (*D, 255)
    out = HPA.paint(pre, p)
    if post:
        post(out)
    row = {"sha256": "s", "region": REGION if region is None else region}
    return [c for c, *_ in PR.judge(pre, out, p, row, sha, COLOURS)]


def _put(x, y, c):
    def edit(a):
        a[y, x] = (*c, 255)
    return edit


def _erase(y0: int, y1: int) -> dict:
    """A patch that erases the stub's px of rows y0 .. y1."""
    return {(36, y): (*HPA.ERASE, 255) for y in range(y0, y1 + 1)}


SEEDS = [
    ("sha", dict(sha="t")),
    ("alpha", dict(px={**fill(), (31, 61): (*G, 128)})),
    ("region", dict(region=[20, 60, 44, 66])),
    ("region", dict(region=[30, 60, 33])),
    ("inside", dict(px={**fill(), (40, 50): D})),
    ("outside", dict(post=_put(45, 50, D))),
    ("applied", dict(post=_put(31, 62, D))),
    ("size", dict(px={(40, 50): G})),                                   # the cell's own px: nothing changes
    ("size", dict(px={(x, y): D for x in range(26, 50) for y in range(40, 49)}, region=[26, 40, 49, 63])),
    ("colour", dict(px={**fill(), (31, 61): (200, 30, 30)})),
    ("box", dict(px={(x, 70): G for x in range(51, 54)}, region=[51, 70, 53, 70])),
    ("box", dict(px=_erase(11, 19), region=[36, 11, 36, 19], stub=9)),  # R20: the top moves 9 px inward
    ("foot", dict(px={(x, 76): K for x in range(51, 54)}, region=[51, 76, 53, 76])),
    ("eyes", dict(px={(32, 28): K, (32, 29): K}, region=[32, 28, 32, 29])),
]
PASSING = [
    ("the clean fill", {}),
    ("a 2 px growth of the box", dict(px={(x, 70): G for x in range(51, 53)}, region=[51, 70, 52, 70])),
    ("a 2 px longer sole", dict(px={(x, 76): K for x in range(51, 53)}, region=[51, 76, 52, 76])),
    ("an added eye", dict(px={(36, 28): E}, region=[36, 28, 36, 28])),
    ("an erased px", dict(px={(40, 50): (*HPA.ERASE, 255)}, region=[40, 50, 40, 50])),
    ("an erased 8 px stub (R20)", dict(px=_erase(12, 19), region=[36, 12, 36, 19], stub=8)),
]


def _hook() -> list[str]:
    """`apply` and `scope` on a recipe in a temporary directory."""
    f = []
    with tempfile.TemporaryDirectory() as t:
        base = Path(t)
        d = base / "user_art" / "c" / "hw" / "patch"
        d.mkdir(parents=True)
        Image.fromarray(patch({**fill(), (40, 50): (*HPA.ERASE, 255)})).save(d / "kneel.png")
        sha = hashlib.sha256((d / "kneel.png").read_bytes()).hexdigest()
        row = {"file": "user_art/c/hw/patch/kneel.png", "sha256": sha, "region": REGION, "src": "s", "why": "w"}

        def recipe(rows: dict) -> None:
            import yaml
            (base / HPA.RECIPE).write_text(yaml.safe_dump({"c": rows}))
        recipe({"kneel": row})
        frames, log = {"kneel": hero(), "ready": hero()}, []
        errs, done = HPA.apply("c", frames, log, base)
        got = frames["kneel"]
        if errs or list(done) != ["kneel"] or len(log) != 1 or not np.array_equal(frames["ready"], hero()):
            f.append(f"apply: the clean patch gave {errs}, {done}, {log}")
        if got[50, 40, 3] != 0 or tuple(got[62, 31]) != (*G, 255) or (got != hero()).any(-1).sum() != 29:
            f.append("apply: the patch must fill the 28 px slot and erase its #00FFFF px")
        if HPA.apply("d", {"kneel": hero()}, [], base) != ([], {}):
            f.append("apply: a class without a patch must be left alone")
        recipe({"walk_a": row, "kneel": {"file": row["file"]}})
        errs, done = HPA.apply("c", {"kneel": hero()}, [], base)
        if len(errs) != 2 or done:
            f.append(f"apply: an unknown key and a row without its fields must both be errors: {errs}")
        recipe({"kneel": {**row, "sha256": "0" * 64}})
        try:
            HPA.apply("c", {"kneel": hero()}, [], base)
            f.append("apply: a file whose sha256 is not the recipe's must stop the import")
        except SystemExit:
            pass
        recipe({"kneel": row})
        if HPA.scope({"recipe": HPA.RECIPE, "patches": {"c": {"kneel": sha}}}, base) != ({"c": {"kneel"}}, []):
            f.append("scope: a batch that pins the recipe's sha256 must give its key and no error")
        for bad in ({}, {"patches": {"c": {"kneel": "0" * 64}}}, {"patches": {"c": {"walk_a": sha}}}):
            if not HPA.scope(bad, base)[1]:
                f.append(f"scope: {bad} must be an error")
        recipe({"kneel": {**row, "sha256": "1" * 64, "was": [sha]}})            # the patch was revised since
        if HPA.scope({"patches": {"c": {"kneel": sha}}}, base)[1]:
            f.append("scope: a batch that pinned a revised patch's earlier file (`was`) must stay valid")
        # fix round 2: a `derived: true` row is the atlas build's (after the warp), never the importer's
        recipe({"kneel": row, "kneel_in1": {**row, "derived": True}})
        cut, built = {"kneel": hero(), "ready": hero()}, {"kneel": hero(), "kneel_in1": hero()}
        errs, done = HPA.apply("c", cut, [], base)
        if errs or list(done) != ["kneel"]:
            f.append(f"apply: the importer must leave a `derived` row alone: {errs}, {list(done)}")
        errs, done = HPA.apply("c", built, [], base, derived=True)
        if errs or list(done) != ["kneel_in1"] or not np.array_equal(built["kneel"], hero()) \
                or not np.array_equal(built["kneel_in1"], cut["kneel"]):
            f.append(f"apply: the atlas build must paint the `derived` row and no other: {errs}, {list(done)}")
        if len(HPA.apply("c", {"kneel": hero()}, [], base, derived=True)[0]) != 1:
            f.append("apply: a `derived` row on a frame the sheet does not derive must be an error")
        table = {"kneel_in1": ("bridge", "ready", "kneel", 0.35), "kneel_b": ("drop", "kneel"), "attack": ("alias", "kneel")}
        want = [("kneel", {}, True), ("kneel_in1", {}, False), ("kneel_in1", {"derived": True}, True),
                ("kneel_b", {"derived": True}, True), ("kneel", {"derived": True}, False),
                ("attack", {"derived": True}, False), ("nowhere", {"derived": True}, False)]
        for key, r, ok in want:
            if (HPA.place(key, r, ["ready", "kneel"], table) is None) != ok:
                f.append(f"place: {key} {r} must {'pass' if ok else 'be refused'}")
        # `check` reads the layer rather than pass it unread: a class the importer does not know, a row without fields
        (base / HPA.RECIPE).write_text("no_such_class:\n  kneel: {file: x.png}\n")
        n, fails, _ = HPA.check(base)
        if n != 1 or sorted({x["clause"] for x in fails}) != ["recipe"] or len(fails) != 2:
            f.append(f"check: an unknown class with a bad row gave {n}, {fails}")
        (base / HPA.RECIPE).write_text("{}\n")
        if HPA.check(base) != (0, [], "no patches"):
            f.append("check: an empty recipe must read `no patches`")
    return f


def run() -> list[str]:
    fails = []
    if PR.eye_px(hero()) != 4:
        fails.append(f"eye_px: the synthetic hero has 4 eye px, counted {PR.eye_px(hero())}")
    for name, kw in PASSING:
        got = case(**kw)
        if got:
            fails.append(f"clean: {name} fails {got}")
    for clause, kw in SEEDS:
        got = case(**kw)
        if clause not in got:
            fails.append(f"G13 {clause}: not caught ({kw.keys()}); gave {got}")
    return fails + _hook()
