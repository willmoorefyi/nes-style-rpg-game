"""Pass MSR selftest (docs/MONSTER_REGEN_PLAN.md 4 P2-P5, P9), run from gen/selftest.py; no AI call, no repo write.

In a sandbox generator tree (selftest_msr_fixture) with synthetic renders of goblin (G-R, plain) and vampire_lord
(G-A, an EF-H sheet):
- the format rejections: an empty box, a figure crossing into a second box, a large piece outside every box;
- the cut: one k holding the idle within 10 % of the parent's, binary alpha, <= 16 colours on the 15-bit grid with
  PX.OUTLINE the darkest, every key's feet on the feet row, the kneel cell;
- approve's gates (no archive: refused; a joint rig left: refused), then the drawn rig, `check` byte for byte (and
  failing on an edited png), the field_user dispatch;
- the drawn rig: every frame of the 2.4 table, the 2.5 checks clean;
- G-A: a key whose colours do not map is refused; the hybrid rig changes only the frames its new keys feed.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

PASS: list[str] = []
FAIL: list[str] = []
_CHECK = None


def check(ok: bool, label: str) -> None:
    if _CHECK is not None:
        return _CHECK(ok, label)
    (PASS if ok else FAIL).append(label)
    print(("  ok   " if ok else "  FAIL ") + label)


def refused(fn, want: str) -> bool:
    try:
        fn()
    except SystemExit as e:
        if want not in str(e):
            print(f"       (refused with: {e})")
        return want in str(e)
    return False


def _formats(C, lay: dict, rgb: np.ndarray) -> None:
    boxes = C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0]))

    def assign(img):
        return C.assign(C.figure_mask(img, C.KEY_TOL, True), boxes, list(lay["keys"]))
    x0, y0, x1, y1 = boxes["HURT"]
    empty = rgb.copy()
    empty[y0:y1, x0:x1] = (255, 0, 255)
    check(refused(lambda: assign(empty), "no figure in box(es) ['HURT']"), "format: an empty box is refused")
    cross = rgb.copy()
    a, b = boxes["IDLE"], boxes["WIND"]
    cy = (a[1] + a[3]) // 2
    cross[cy - 3:cy + 3, (a[0] + a[2]) // 2:(b[0] + b[2]) // 2] = (40, 30, 50)
    check(refused(lambda: assign(cross), "crosses from box"), "format: a figure crossing into a second box is refused")
    out = rgb.copy()
    out[2:80, :] = (40, 30, 50)                       # a ground strip above every box
    check(refused(lambda: assign(out), "outside every box"), "format: a large piece outside every box is refused")
    speck = rgb.copy()
    speck[4:8, 4:8] = (40, 30, 50)
    masks, _ = assign(speck)
    check(sorted(masks) == sorted(lay["keys"]), "format: a speck under 24 px is dropped, not refused")


def _cut(P, frames: dict, info: dict, par: dict) -> None:
    from gen import pixelize as PX
    h = P.opaque_height(frames["idle"])
    hp = P.opaque_height(par["keys"]["idle"])
    check(abs(h - hp) <= 0.1 * hp + 1, f"cut: idle {h} px within 10 % of the parent's {hp}")
    alpha = np.concatenate([f[..., 3].ravel() for f in frames.values()])
    check(set(np.unique(alpha)) <= {0, 255}, "cut: binary alpha")
    cols = np.unique(np.concatenate([f[f[..., 3] > 0][:, :3] for f in frames.values()]), axis=0)
    grid = np.array([c for c in cols if tuple(int(v) for v in c) != tuple(PX.OUTLINE)])
    check(len(cols) <= 16 and np.array_equal(grid, PX.snap15(grid)), f"cut: {len(cols)} colours, 15-bit")
    dark = cols[np.argmin(cols.astype(int).sum(1))]
    check(tuple(int(v) for v in dark) == tuple(PX.OUTLINE), f"cut: the darkest colour is PX.OUTLINE {tuple(dark)}")
    low = {n: int(np.nonzero((f[..., 3] > 0).any(1))[0].max()) for n, f in frames.items()}
    check(all(v == info["foot"] for v in low.values()), f"cut: every key's feet on row {info['foot']} {low}")


def _goblin(gen: Path, tmp: Path) -> None:
    from gen import monster_anim as MA
    from gen import monster_drawn as MD
    from gen import monster_sheet as MS
    from gen import monster_sheet_approve as MSA
    from gen import monster_sheet_cut as C
    from gen import monster_sheet_place as P
    from gen import retire as RT
    from gen import selftest_msr_fixture as F
    pk, par = F.parent_keys(gen, "goblin")
    keys = ["IDLE", "WIND", "ATTACK", "HURT", "KNEEL"]
    lay = F.layout("goblin", keys, [], par["cell"], par["foot"], par["floating"], 4.0)
    rgb = F.render(lay, pk)
    _formats(C, lay, rgb)
    d, png = F.job(tmp, "msr-goblin", lay, rgb)
    MSA.record("goblin", d, png, "a", "2026-01-01", gen)
    rec = MS.recipe("goblin", gen / "monster_sheet.yaml")
    check(rec["mode"] == "redraw" and rec["parent"] == "goblin_v1" and "prompt.txt" in rec["provenance"]["refs"],
          f"record: mode redraw, parent {rec.get('parent')}, provenance sha256s")
    frames, info = MS.cut("goblin", rec, gen)
    check(sorted(frames) == ["attack", "hurt", "idle", "kneel", "wind"], f"cut: keys {sorted(frames)}")
    _cut(P, frames, info, P.parent(gen, "goblin", rec))
    root = gen / "approved"
    check(refused(lambda: MSA.approve("goblin", root, "2026-01-02"), "has no byte-identical copy"),
          "approve: refused before retire.py")
    tree = RT.Tree(gen)
    RT.retire(tree, "goblin", "goblin_v1")
    check(refused(lambda: MSA.approve("goblin", root, "2026-01-02"), "is a joint rig"),
          "approve: refused while the joint rig is live")
    RT.move_rig(tree, "goblin")
    out = MSA.approve("goblin", root, "2026-01-02")
    names = sorted(p.name for p in (root / "goblin").iterdir())
    check(names == ["kneel.json", "kneel.png", "monster_small.json", "monster_small.png"] and len(out) == 4,
          f"approve: the MSR files only {names}")
    rig = MA.load_rig("goblin")
    check(rig.get("mode") == "drawn" and rig["kneel"] == {"source": "user"}, "approve: the drawn rig, kneel source user")
    from gen import field_user as FU
    for n in ("monster_small", "kneel"):
        meta = json.loads((root / "goblin" / f"{n}.json").read_text())
        check(MS.check(meta, gen) is None, f"check: {n} re-imports byte for byte")
    meta = json.loads((root / "goblin" / "monster_small.json").read_text())
    import inspect
    check(meta["tool"] == MS.TOOL and MS.TOOL in inspect.getsource(FU.user_check),
          "check: the approved json names monster_sheet.py and field_user.user_check dispatches on it")
    sheet = Image.open(root / "goblin" / "monster_small.png")
    a = np.asarray(sheet).copy()
    ys, xs = np.nonzero(a[..., 3] > 0)
    a[ys[0], xs[0], :3] = (255, 255, 255)
    Image.fromarray(a, "RGBA").save(root / "goblin" / "monster_small.png")
    check("differs from the re-import" in str(MS.check(meta, gen)), "check: an edited approved png fails")
    sheet.save(root / "goblin" / "monster_small.png")
    ent = {s: (m, k) for s, m, k in MA.load_entries() if s == "goblin"}
    m, kfs = ent["goblin"]
    gen_f = MD.generate("goblin", rig, kfs, m)
    want = set(MD.table(kfs)) | {"kneel_in1", "kneel_in2", "kneel_b"}
    check(want <= set(gen_f), f"drawn: every frame of the 2.4 table ({len(want)})")
    rep = MD.check_sprite("goblin", rig, kfs, m, gen_f, with_lock=False)
    bad = {g: v for g, v in rep.items() if v}
    check(not bad, f"drawn: the 2.5 checks clean {bad if bad else ''}")
    check(MD.table(["idle", "wind", "attack", "hurt", "swing", "follow"])["atk_mid"] == ("key", "swing"),
          "drawn: a boss sheet's atk_mid is its SWING key")


def _vampire_lord(gen: Path, tmp: Path) -> None:
    from gen import monster_anim as MA
    from gen import monster_drawn as MD
    from gen import monster_sheet as MS
    from gen import monster_sheet_approve as MSA
    from gen import selftest_msr_fixture as F
    pk, par = F.parent_keys(gen, "vampire_lord")
    keys = ["IDLE", "ATTACK", "CAST", "SPECIAL", "HURT", "KNEEL"]
    exist = ["IDLE", "ATTACK", "HURT", "KNEEL"]
    lay = F.layout("vampire_lord", keys, exist, par["cell"], par["foot"], par["floating"], 3.0)
    rgb = F.render(lay, pk, 2)
    bad = rgb.copy()
    x0, y0, x1, y1 = lay["boxes"]["SPECIAL"]
    reg = bad[y0:y1, x0:x1]
    fig = ~((np.abs(reg.astype(int) - (255, 0, 255)).sum(-1)) < 90)
    reg[fig] = (20, 200, 40)
    d, png = F.job(tmp, "msr-vampire-lord-bad", lay, bad)
    MSA.record("vampire_lord", d, png, "a", "2026-01-01", gen)
    check(refused(lambda: MS.cut("vampire_lord", MS.recipe("vampire_lord", gen / "monster_sheet.yaml"), gen),
                  "do not map onto the approved palette"), "G-A: a key off the approved palette is refused")
    d, png = F.job(tmp, "msr-vampire-lord", lay, rgb)
    MSA.record("vampire_lord", d, png, "a", "2026-01-01", gen)
    rec = MS.recipe("vampire_lord", gen / "monster_sheet.yaml")
    check(rec["mode"] == "add", "G-A: record takes mode add for an EF-H sheet")
    entries = {s: (m, k) for s, m, k in MA.load_entries() if s == "vampire_lord"}
    rig0 = MA.load_rig("vampire_lord")
    before = MA.generate("vampire_lord", rig0, entries["vampire_lord"][1], entries["vampire_lord"][0])
    MSA.approve("vampire_lord", gen / "approved", "2026-01-02")
    rp = gen / "anim" / "monsters" / "vampire_lord.yaml"
    rp.write_text(rp.read_text().replace("sprite: vampire_lord\n", "sprite: vampire_lord\nmode: hybrid\n", 1))
    rig = MA.load_rig("vampire_lord")
    m, kfs = {s: (mm, k) for s, mm, k in MA.load_entries() if s == "vampire_lord"}["vampire_lord"]
    check({"cast", "special"} <= set(kfs) and m.get("msr_keys") == ["cast", "special"],
          "G-A: load_entries adds the msr keys of a hybrid rig")
    after = MD.generate("vampire_lord", rig, kfs, m)
    diff = sorted(n for n in after if n in before and not np.array_equal(np.asarray(before[n]["img"]),
                                                                          np.asarray(after[n]["img"])))
    check(set(diff) <= set(MD.HYBRID), f"G-A: only the frames the new keys feed change {diff}")
    check({"spc_wind", "spc_release", "spc_recover"} <= set(after), "G-A: the special frames are added")
    rep = MD.check_sprite("vampire_lord", rig, kfs, m, after, with_lock=False)
    bad = {g: v for g, v in rep.items() if v}
    check(not bad, f"G-A: the hybrid checks clean {bad if bad else ''}")


def run_msr(chk=None) -> int:
    """Every check above; `chk(cond, msg)` is selftest.py's (else this module's own tally)."""
    global _CHECK
    from gen import selftest_msr_fixture as F
    _CHECK = chk
    with F.sandbox(["goblin", "vampire_lord"]) as gen, tempfile.TemporaryDirectory() as tmp:
        _goblin(gen, Path(tmp))
        _vampire_lord(gen, Path(tmp))
    _CHECK = None
    if chk is None:
        print(f"selftest_msr: {len(PASS)} ok, {len(FAIL)} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    print("pass MSR (monster_sheet.py cut / approve / check, drawn and hybrid rigs)")
    raise SystemExit(run_msr())
