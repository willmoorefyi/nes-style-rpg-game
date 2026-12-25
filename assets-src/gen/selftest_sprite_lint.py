"""sprite_lint self-tests on synthetic figures: a clean attack sequence stays silent; a snapped pose (motion), a prop
that changes sides (side), extra limbs (limbs, info), a stray band (strip) and a speck each fire their check; the
approved-sheet reader slices a grid; the allow list turns a listed error into a note and leaves an unlisted one;
two runs give the same flags; two HW sheet directories in one run keep distinct ids in the table, the JSON and the
strip files.

    python3 -I assets-src/gen/selftest_sprite_lint.py
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
from gen.sprite_lint_allow import ALLOW, apply_allow  # noqa: E402
from gen.sprite_lint_atlas import sequences_of  # noqa: E402
from gen.sprite_lint import main as lint_main  # noqa: E402
from gen.sprite_lint_checks import Sheet, lint  # noqa: E402
from gen.sprite_lint_strips import dir_id, read_sheet_dir, write_strip  # noqa: E402

H, W = 96, 120
INK, BODY, SHADE, BLADE, BAND = (6, 4, 10, 255), (90, 140, 80, 255), (60, 100, 56, 255), (200, 210, 220, 255), (230, 120, 40, 255)


def figure(blade: str = "right", dx: int = 0, spikes: int = 0, flat: bool = False) -> np.ndarray:
    """A green biped (torso, head, two legs, two arms) with an inked outline, a blade in its right or left hand."""
    a = np.zeros((H, W, 4), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    cx = 60 + dx
    m = ((yy - 48) ** 2 / 22 ** 2 + (xx - cx) ** 2 / 16 ** 2 <= 1) | ((yy - 20) ** 2 + (xx - cx) ** 2 <= 9 ** 2)
    m |= (yy >= 60) & (yy <= 90) & (((xx >= cx - 12) & (xx <= cx - 6)) | ((xx >= cx + 6) & (xx <= cx + 12)))
    m |= (yy >= 40) & (yy <= 46) & (xx >= cx - 26) & (xx <= cx + 26)
    if flat:                        # an unrelated pose: lying flat
        m = (xx >= 4) & (xx <= W - 5) & (yy >= 76) & (yy <= 90)
    for k in range(spikes):         # extra limbs: long arms out of the torso's top corners
        y0 = 30 + 6 * k
        m |= (yy >= y0) & (yy <= y0 + 5) & (np.abs(xx - cx) >= 14) & (np.abs(xx - cx) <= 44) & ((xx < cx) == (k % 2 == 0))
    a[m] = BODY
    a[m & (yy > 70)] = SHADE
    if not flat:
        bx = cx + 30 if blade == "right" else cx - 34
        b = (xx >= bx) & (xx <= bx + 3) & (yy >= 24) & (yy <= 46)
        a[b] = BLADE
        m |= b
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    a[edge] = INK
    return a


def sheet(**over: np.ndarray) -> Sheet:
    names = ["idle", "atk_wind1", "atk_wind2", "atk_mid", "attack", "atk_follow", "atk_recover", "hurt_in1", "hurt_in2", "hurt"]
    frames = {n: figure(dx=i % 2) for i, n in enumerate(names)}
    frames.update(over)
    return Sheet("fixture", frames, sequences_of(frames))


def checks(res: dict, sev: tuple[str, ...] = ("error", "warn")) -> set[tuple[str, str]]:
    return {(f, x["check"]) for f, fl in res.items() for x in fl if x["severity"] in sev}


def main() -> int:
    fails = []

    def expect(name: str, ok: bool, got) -> None:
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else f": {got}"))
        if not ok:
            fails.append(name)

    clean = lint(sheet())
    expect("clean sequence: no error / warn", not checks(clean), clean)
    r = lint(sheet(atk_mid=figure(flat=True)))
    expect("snapped pose: motion on atk_mid", ("atk_mid", "motion") in checks(r), r)
    r = lint(sheet(attack=figure(blade="left"), atk_follow=figure(blade="left")))
    expect("prop changes hands: side on attack", ("attack", "side") in checks(r, ("error",)), r)
    expect("prop changes hands: no side on wind2", ("atk_wind2", "side") not in checks(r), r)
    r = lint(sheet(hurt=figure(spikes=3)))
    expect("extra limbs: limbs (info) on hurt", ("hurt", "limbs") in checks(r, ("info",)), r)
    band = figure()
    band[8:10, 20:100] = BAND
    r = lint(sheet(atk_wind2=band))
    expect("stray band: strip on wind2", ("atk_wind2", "strip") in checks(r, ("error",)), r)
    speck = figure()
    speck[4, 4] = BODY
    r = lint(sheet(hurt=speck))
    expect("speck: strip (info) on hurt", ("hurt", "strip") in checks(r, ("info",)), r)
    r = lint(sheet(attack=figure(blade="left"), atk_wind2=band))
    rows = (("fx/hw", "attack", "side", "a test reason"), ("fx/hw", "hurt", "side", "gone"), ("other/hw", "atk_wind2", "strip", "x"))
    unused = apply_allow("fx/hw", r, rows)
    note = [x for x in r["attack"] if x["check"] == "side"][0]
    expect("allow list: the listed error is a note with its reason",
           (note["severity"], note["was"], note["allowed"]) == ("note", "error", "a test reason"), note)
    expect("allow list: an unlisted error still fails", checks(r, ("error",)) == {("atk_wind2", "strip")}, r)
    expect("allow list: a row that matches nothing is unused", unused == [rows[1]], unused)
    r = lint(sheet(attack=figure(blade="left")))
    apply_allow("fixture", r, rows)
    expect("allow list: another sheet's row does not apply", ("attack", "side") in checks(r, ("error",)), r)
    expect("allow list: key of approved/<class>/hw", dir_id(HERE / "approved" / "samurai" / "hw") == "samurai/hw"
           and dir_id(Path("/x/fixture")) == "fixture", dir_id(HERE / "approved" / "samurai" / "hw"))
    bad = [row for row in ALLOW if len(row) != 4 or not all(isinstance(v, str) and v.strip() for v in row)]
    expect("allow list: every row has a sheet, frame, check and reason", not bad and len(set(r_[:3] for r_ in ALLOW)) == len(ALLOW), bad)
    again = lint(sheet(attack=figure(blade="left")))
    expect("deterministic", json.dumps(again) == json.dumps(lint(sheet(attack=figure(blade="left")))), again)
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "fixture"
        d.mkdir()
        row = np.concatenate([figure(), figure(blade="left"), figure(spikes=3)], axis=1)
        Image.fromarray(row).save(d / "monster_small.png")
        (d / "monster_small.json").write_text(json.dumps({"character": "fx", "grid": [W, H], "layout": [3, 1],
                                                          "poses": ["idle", "attack", "hurt"]}))
        sid, frames, _ = read_sheet_dir(d)
        expect("sheet dir: id and frames", sid == "fx" and sorted(frames) == ["attack", "hurt", "idle"], (sid, list(frames)))
        s = Sheet(sid, frames, sequences_of(frames))
        res = lint(s)
        expect("sheet dir: side on attack", ("attack", "side") in checks(res), res)
        p = write_strip(Path(t) / "strip.png", sid, frames, s.sequences, res)
        expect("strip written", p is not None and Image.open(p).size[0] >= 3 * W, p)
        dirs = []
        for cls in ("alpha", "beta"):          # two HW directories with no `character`: one id each, not `hw` twice
            hw = Path(t) / "approved" / cls / "hw"
            hw.mkdir(parents=True)
            Image.fromarray(row).save(hw / "battle.png")
            (hw / "battle.json").write_text(json.dumps({"pass": "HW", "grid": [W, H], "layout": [3, 1],
                                                        "poses": ["ready", "slash_strike", "hurt"]}))
            dirs += ["--sheet", str(hw)]
        dirs += ["--sheet", str(Path(t) / "approved" / "beta" / "hw")]      # the same directory again: `@2`
        out, js, strips = io.StringIO(), Path(t) / "lint.json", Path(t) / "strips"
        with contextlib.redirect_stdout(out):
            lint_main(dirs + ["--json", str(js), "--strips", str(strips)])
        want = ["alpha/hw", "beta/hw", "beta/hw@2"]
        expect("two HW dirs: distinct JSON keys", sorted(json.loads(js.read_text())) == want, js.read_text()[:200])
        rows = {ln.split()[1] for ln in out.getvalue().splitlines() if ln.startswith(("ERROR", "warn", "info"))}
        expect("two HW dirs: both in the table", rows == set(want) and "3 sheets, 3 flagged" in out.getvalue(), rows)
        got = sorted(p.name for p in strips.glob("*.png"))
        expect("two HW dirs: a strip each", got == ["alpha_hw.png", "beta_hw.png", "beta_hw@2.png"], got)
    print(f"selftest_sprite_lint: {'FAIL ' + ', '.join(fails) if fails else 'all ok'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
