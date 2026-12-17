"""HW-D (docs/HW_DOWEL_PLAN.md 4): compose a dowel-cut hero frame the way the game draws a HW frame, from the measured
hold only: no hold table, no hand override, no idle hold, no carry; the staff's mid grip at the MEASURED fraction; the
ground rule kept (HG.rest), as HeroWeaponView.placeAngled.

  python3 -I -B assets-src/gen/hwd/hwd_compose.py parity [<class> ...]     parity 1 (blade, the real HW atlas) + 2
  python3 -I -B assets-src/gen/hwd/hwd_compose.py frame <cut dir> <frame> <weapon> <out.png>

Library: `DowelAtlas.from_cut(cut_dir)` -> an atlas whose `render(cls, frame, weapon)` returns the frame on a transparent
(80 + 2 PAD) canvas, PAD 72 (fam_eval compose.PAD), native px.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np                                    # noqa: E402
from PIL import Image                                 # noqa: E402

GEN = Path(__file__).resolve().parents[1]
if str(GEN.parent) not in sys.path:
    sys.path.insert(0, str(GEN.parent))
from gen import hero_hw_atlas as HA                   # noqa: E402
from gen import hero_hw_ground as HG                  # noqa: E402
from gen import hero_hw_mid as HM                     # noqa: E402
from gen import hero_hw_review as HR                  # noqa: E402
from gen.hero_hw_poses import HoldAtlas               # noqa: E402

CELL, PAD, COLS = 80, 72, HA.COLS


GROUND_TOL = 1     # D-HWD-12: the dowel arm's ground tolerance (native px; the game's rule says 4)


def sheet_frames(cut_dir: Path) -> tuple[list[str], dict, dict, list[str], dict]:
    """hero_hw_atlas.sheet_frames for a cut sheet, with two D-HWD-12 changes: hero_drawn builds the bridges with NO
    hand colours, so a bridge's angle is key A's turned the shorter way toward key B's (hero_drawn._turn) and never
    re-solved by pass HW's hand solver (E5); and a bridge's fist is re-cut by hwd_cut.fist_px (the whole fist)."""
    from gen import hero_drawn as HD
    from gen.hwd import hwd_cut as HC
    meta = json.loads((cut_dir / "battle.json").read_text())
    im = np.asarray(Image.open(cut_dir / "battle.png").convert("RGBA"))
    cols = meta["layout"][0]
    keys = {}
    for i, n in enumerate(meta["poses"]):
        c, r = i % cols, i // cols
        keys[n] = im[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL].copy()
    grips = {n: g for n, g in meta["grips"].items()}
    frames, og, log = HD.frames(keys, grips, HA.FOOT, hand_cols=None, overrides=None)
    pal = [tuple(int(v) for v in c) for c in meta["palette"]]
    hand_set = {tuple(int(v) for v in c) for c in meta["hand_colours"]} | {min(pal, key=sum)}
    for n, g in og.items():
        if (g.get("bridged") or n not in meta["poses"]) and "drop" not in g:
            g["fist"], _ = HC.fist_px(frames[n], g, hand_set, float(meta.get("fist_r", 4.0)))
    names = list(meta["poses"]) + [n for n in HD.table(keys) if n in frames and n not in meta["poses"]]
    return names, frames, og, log, meta


def build_entry(cut_dir: Path) -> tuple[dict, Image.Image, list[str]]:
    """(atlas entry, page image, log) of a cut sheet: body band(s) then fist band(s), as hero_hw_atlas.build lays a
    class out, from sheet_frames above and _grip_entry (never build()). A frame bridged from a borrowed key
    (D-HWD-10) has no dowel grip of its own: it is listed in `entry["borrowedFrames"]` and never judged."""
    from gen import hero_drawn as HD
    names, frames, grips, log, meta = sheet_frames(cut_dir)
    bands = (len(names) + COLS - 1) // COLS
    page = np.zeros((2 * bands * CELL, COLS * CELL, 4), np.uint8)
    for i, n in enumerate(names):
        b, c = i // COLS, i % COLS
        page[b * CELL:(b + 1) * CELL, c * CELL:(c + 1) * CELL] = frames[n]
        for x, y in (grips.get(n) or {}).get("fist", []):
            page[(bands + b) * CELL + y, c * CELL + x] = frames[n][y, x]
    entry = {"page": 1, "row": 0, "fistRow": bands, "cols": COLS, "cell": [CELL, CELL], "footRow": HA.FOOT,
             "texScale": 1, "poses": names, "grips": {n: HA._grip_entry(grips[n]) for n in names if n in grips}}
    # the measured hold along the stick (3.2, D-HWD-12): `foot`, native px from the plain end to the grip; a bridge
    # interpolates its keys' (at its u), a drop or alias copies its key's
    for n, g in meta["grips"].items():
        if n in entry["grips"] and "foot" in g:
            entry["grips"][n]["foot"] = g["foot"]
    borrowed = set(meta.get("borrowed", []))
    bad = set(borrowed)
    for n, spec in HD.table(list(meta["poses"])).items():
        if any(x in borrowed for x in spec[1:3] if isinstance(x, str)):
            bad.add(n)
        e = entry["grips"].get(n)
        if not e or "foot" in e:
            continue
        fa = (meta["grips"].get(spec[1]) or {}).get("foot")
        fb = (meta["grips"].get(spec[2]) or {}).get("foot") if spec[0] == "bridge" else None
        if fa is not None and fb is not None:
            e["foot"] = fa + (fb - fa) * float(spec[3])
        elif fa is not None or fb is not None:
            e["foot"] = fa if fa is not None else fb
    entry["borrowedFrames"] = sorted(bad)
    entry["cutFails"] = {n: [f"{k} {v[5:]}" for k, v in ck.items() if str(v).startswith("FAIL")]
                         for n, ck in meta["checks"].items() if any(str(v).startswith("FAIL") for v in ck.values())}
    entry["set"] = meta.get("set")
    return entry, Image.fromarray(page, "RGBA"), log


class DowelAtlas(HoldAtlas):
    """HoldAtlas with every table off (hold off, no mid table, no carry, no hand rules, no blade hold rows): a frame's
    weapon goes where the cut measured it, then the ground rule. `sheets`: {cls: (entry, page)} replaces the built
    atlas's `<cls>@hw` rows; a class not in it reads the real atlas (parity 1)."""

    def __init__(self, sheets: dict[str, tuple[dict, Image.Image]] | None = None) -> None:
        super().__init__(hold=False, ground=True)
        if self.rule:
            self.rule = {**self.rule, "tolerance": GROUND_TOL}
        self.mid = None
        self.carry = None
        self.hands = None
        self.own = sheets or {}
        for c in sorted(self.own):                    # each cut sheet on its own page, after the real pages
            pid = len(self.a["pages"])
            self.a["pages"].append({"file": f"(hwd scratch page: {c})"})
            self.own[c][0]["page"] = pid
            self.pages[pid] = self.own[c][1]

    @classmethod
    def from_cut(cls, cut_dir: Path) -> "DowelAtlas":
        meta = json.loads((cut_dir / "battle.json").read_text())
        e, page, _log = build_entry(cut_dir)
        return cls({meta["class"]: (e, page)})

    def entry(self, c: str) -> dict:
        if c in self.own:
            return self.own[c][0]
        return super().entry(c)

    def placement(self, c, name, weapon, anim=None):
        """Plan 4: a staff (family `staff`) is held at the measured fraction (HM.mid_frames / mid_grip), then the
        ground rule; every other weapon goes through HoldAtlas.placement with its tables empty."""
        g = self.entry(c)["grips"].get(name)
        fam = self.families.get(weapon) if weapon else None
        if not g or not weapon or g.get("drop") or fam != "staff" or ("foot" not in g and "frac" not in g) \
                or "named" in self.w["weapons"][weapon]:
            return super().placement(c, name, weapon, anim)
        wf = self.w["weapons"][weapon]["frames"]
        # D-HWD-12: the hand sits `foot` native px up from the staff's foot, as measured on the drawn dowel (round 1
        # took the drawn dowel's fraction, so a 57 px staff over a 49 px dowel pushed its foot 6 px into the ground)
        frac = float(g["foot"]) / float(wf[0][2]) if "foot" in g else float(g["frac"])
        frames = HM.mid_frames(wf, min(1.0, max(0.0, frac)))
        gg = HM.mid_grip(g, {"angle": None})
        i = gg["a"]
        pos = (gg["x"] - frames[i][4], gg["y"] - frames[i][5])
        rr = HG.rest(i, pos, frames, HA.FOOT, self.rule)
        if rr:
            return rr[0], rr[1], gg["z"], False, True
        return i, pos, gg["z"], False, True

    def _weapon_image(self, weapon, c, name, p):
        """The weapon picture of placement p: a staff's mid-moved frames share the atlas pictures (only the grip
        point moves), so the picture is the atlas frame at index p[0]."""
        fx, fy, ww, hh = self.w["weapons"][weapon]["frames"][p[0]][:4]
        return self.wpage.crop((fx, fy, fx + ww, fy + hh))

    def render(self, c: str, name: str, weapon: str | None) -> Image.Image:
        """The frame on a transparent (CELL + 2 PAD) canvas: back weapon, body, front weapon, cover (fam_eval order)."""
        body, fist, g, w = self._layers(c, name, weapon)
        p = self.placement(c, name, weapon) if (w and g) else None
        if p and p[4]:
            w = (self._weapon_image(weapon, c, name, p), (round(HR.PAD + p[1][0]), round(HR.PAD + p[1][1])))
            g = {**g, "z": p[2]}
        im = Image.new("RGBA", (CELL + 2 * PAD, CELL + 2 * PAD), (0, 0, 0, 0))
        off = PAD - HR.PAD
        if w and g["z"] == "back":
            im.alpha_composite(w[0], (w[1][0] + off, w[1][1] + off))
        im.alpha_composite(body, (PAD, PAD))
        if w and g["z"] == "front":
            im.alpha_composite(w[0], (w[1][0] + off, w[1][1] + off))
            im.alpha_composite(fist, (PAD, PAD))
        return im


def parity(classes: list[str]) -> int:
    """Parity 1: on the real HW atlas, every blade frame with no hold-table row, no hand override and no idle hold
    (and not `down`) composes px for px as fam_eval's Composer (>= 10 frames). Parity 2: the staff placement override
    equals HoldAtlas.placement with a mid table of the same fraction, and the ground rule is applied."""
    sys.path.insert(0, str(Path.home() / "personal/terminal-fantasy-tools/hw/fam_eval"))
    import compose as FC                              # noqa: E402
    from gen import hero_hw_hands as HN               # noqa: E402
    from gen import hero_hw_hold as HD                # noqa: E402
    wt = GEN.parents[1]
    comp = FC.Composer(wt)
    da = DowelAtlas()
    real = comp.at
    # D-HWD-9: every blade frame of the HW atlas has a hold-table row or a hand rule, so no frame qualifies as worded;
    # the twin is switched to the same empty tables instead (bladeHold dropped, hold off, no mid / carry / hand
    # rules) and parity 1 then proves the compositing (layer order, offsets, fist cover, ground rule) px for px
    real.on, real.mid, real.carry, real.hands = False, None, None, None
    da.rule = real.rule                               # the compositing is compared, at the game's tolerance
    for at in (real, da):
        for c in classes:
            at.a["sheets"][f"{c}@hw"].pop("bladeHold", None)
    n = bad = 0
    for c in classes:
        e = real.entry(c)
        for name in e["poses"]:
            if name.startswith("down") or name not in e["grips"] or e["grips"][name].get("drop"):
                continue
            mine = np.asarray(da.render(c, name, "long_sword"))
            theirs = np.asarray(comp.render(c, name, "long_sword"))
            n += 1
            if not np.array_equal(mine, theirs):
                bad += 1
                print(f"parity 1 FAIL {c}/{name}: {int((mine != theirs).any(-1).sum())} px differ")
    print(f"parity 1: {n} frames, {bad} differ")
    ok = n >= 10 and bad == 0
    # parity 2: a synthetic staff grip at fraction f through our override == HoldAtlas.placement with mid {f}
    c = classes[0]
    e = {k: v for k, v in real.entry(c).items() if k != "bladeHold"}     # no hold rows: the mid grip alone

    class Plain(HoldAtlas):
        def entry(self, cc):
            return e

    ha = Plain(hold=False, ground=True)
    ha.hands, ha.carry = None, None
    bad2 = 0
    for f in (0.3, 0.5, 0.62):
        for name in [p for p in e["poses"] if p in e["grips"] and not e["grips"][p].get("drop")][:8]:
            ha.mid = {"families": ["staff"], "fraction": f, "classes": {}}
            want = ha.placement(c, name, "staff")
            e2 = json.loads(json.dumps(e))
            e2["grips"][name]["frac"] = f
            da2 = DowelAtlas({c: (e2, real._page(e["page"]))})
            da2.rule = ha.rule
            got = da2.placement(c, name, "staff")
            if want is None or got is None or (want[0], tuple(want[1]), want[2]) != (got[0], tuple(got[1]), got[2]):
                bad2 += 1
                print(f"parity 2 FAIL {c}/{name} f {f}: want {want} got {got}")
    print(f"parity 2: {bad2} differ")
    _ = HN
    return 0 if ok and bad2 == 0 else 1


def selftest() -> int:
    """D-HWD-12's four fixes on synthetic data: (1) a staff measured `foot` px up its drawn dowel stands on the ground
    whatever the art's length; (2) the fist patch is the whole fist; (3) a bridge turns the shorter way and is never
    re-solved; (4) frames bridged from a borrowed key are listed, never judged."""
    import tempfile
    from gen import hero_drawn as HD
    from gen.hwd import hwd_cut as HC
    fails = 0

    def check(name, ok, msg=""):
        nonlocal fails
        print(("ok   " if ok else "FAIL ") + name + (f"  {msg}" if msg else ""))
        fails += 0 if ok else 1

    hand, ink, robe = (189, 123, 82), (6, 4, 10), (49, 70, 120)
    body = np.zeros((80, 80, 4), np.uint8)
    body[30:77, 30:46] = robe + (255,)
    body[30:77, 30] = body[30:77, 45] = ink + (255,)
    body[35:42, 22:29] = hand + (255,)          # a 7 x 7 fist beside the body
    body[35, 22:29] = ink + (255,)
    # (2) the whole fist
    px, pieces = HC.fist_px(body, {"at": [25.5, 38.5], "angle": 90, "z": "front"}, {hand, ink}, 5.0)
    check("fist patch is the whole fist", len(px) >= 45 and pieces == 1, f"{len(px)} px, {pieces} pieces")
    # (3) + (4) a tiny cut sheet: ready (borrowed) and cast keys
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        sheet = np.zeros((80, 160, 4), np.uint8)
        sheet[:, :80] = body
        sheet[:, 80:] = body
        Image.fromarray(sheet, "RGBA").save(d / "battle.png")
        pal = [list(robe), list(hand), list(ink)]
        meta = {"class": "selftest", "set": "staff", "layout": [8, 1], "poses": ["ready", "cast"],
                "grips": {"ready": {"at": [25.5, 38.5], "angle": 350.0, "z": "front", "hand": "n", "foot": 40.0},
                          "cast": {"at": [25.5, 38.5], "angle": 30.0, "z": "front", "hand": "n", "foot": 20.0}},
                "palette": pal, "hand_colours": [list(hand)], "checks": {}, "borrowed": [], "fist_r": 5.0}
        (d / "battle.json").write_text(json.dumps(meta))
        names, frames, grips, _log, _m = sheet_frames(d)
        g = grips.get("cast_gather")
        want = HD._turn(350.0, 30.0, 0.35)
        check("bridge turns the shorter way", g is not None and abs(g["angle"] - want) < 0.01 and 0 <= want < 30,
              f"{g and g['angle']} want {want}")
        e, _p, _l = build_entry(d)
        check("bridge interpolates the measured foot", abs(e["grips"]["cast_gather"]["foot"] - 33.0) < 0.01,
              str(e["grips"]["cast_gather"].get("foot")))
        meta["borrowed"] = ["ready"]
        (d / "battle.json").write_text(json.dumps(meta))
        e, _p, _l = build_entry(d)
        check("frames bridged from a borrowed key are listed",
              {"ready", "idle_b", "cast_gather", "cast_rise", "cast_release"} <= set(e["borrowedFrames"]),
              str(e["borrowedFrames"]))
        # (1) the staff on the ground: upright, the hand 40 px up the dowel, foot row 76
        meta["grips"]["ready"] = {"at": [25.5, 36.0], "angle": 90.0, "z": "front", "hand": "n", "foot": 40.0}
        meta["borrowed"] = []
        (d / "battle.json").write_text(json.dumps(meta))
        da = DowelAtlas.from_cut(d)
        p = da.placement("selftest", "ready", "staff")
        f = da.w["weapons"]["staff"]["frames"][p[0]]
        low = round(p[1][1]) + f[3] - 1
        check("planted staff stands on the ground", HA.FOOT - 2 <= low <= HA.FOOT + GROUND_TOL,
              f"lowest row {low}, ground {HA.FOOT}")
    print(f"{fails} failures")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "selftest":
        return selftest()
    if argv and argv[0] == "parity":
        return parity(argv[1:] or ["warrior", "knight", "thief"])
    if len(argv) == 5 and argv[0] == "frame":
        da = DowelAtlas.from_cut(Path(argv[1]))
        c = next(iter(da.own))
        im = da.render(c, argv[2], argv[3])
        bg = Image.new("RGBA", im.size, HR.BG)
        bg.alpha_composite(im)
        bg.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST).save(argv[4])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
