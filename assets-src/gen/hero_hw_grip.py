"""Pass HW-S (sword hold, WP1): the grip record, where each hero frame's two fists are (oracle design section 2).

  python3 -I assets-src/gen/hero_hw_grip.py selftest
  python3 -I assets-src/gen/hero_hw_grip.py propose [--root R] [--classes a,b] [--labels-dir D] [--seeds FILE] --out DIR
                                                    [--profiles heavy,thrust,flail,punch]
  python3 -I assets-src/gen/hero_hw_grip.py overlay --proposal DIR --out DIR2 [--root R] [--classes a,b]
  python3 -I assets-src/gen/hero_hw_grip.py apply --proposal DIR --labels FILE... [--out assets-src/gen/hero_hw_grip]
                                                  [--flags FILE] [--root R] [--classes a,b] [--add]
  python3 -I assets-src/gen/hero_hw_grip.py check [--root R] [--records DIR]

The record is `assets-src/gen/hero_hw_grip/<class>.json`, written by `apply` only (hero_hw.py, hero_hw_redraw.py and
the atlas build never write there). Mechanics measure, people choose: `propose` finds the fist candidates of every
in-scope frame (hero_hw_grip_propose.py: families sword and katana, the slash set), `overlay` draws them for the
labellers (hero_hw_grip_overlay.py, with LABELLING.md), `apply` merges the labellers' answers into records
(hero_hw_grip_apply.py) and `check` is gate G1 of the design's section 6:
  - every record frame's `body` is the atlas frame's digest (hero_hw_frames._cell), so a redraw forces a re-measure;
    an alias's is its source's;
  - `lead.fist` is left of `rear.fist` unless the frame says `crossed` (ruling R9: also set where the weapon fist is
    the one the answers call the other hand, hero_hw_grip_names.py) or both hands share one box (R10: a two-hand grip);
  - `weapon.hand` is the weaponHands hand of every animation that shows the frame, and `can_hold` is the derived value;
  - a class with a record has every in-scope frame, and each field is in its unit (0.5 px fists, 4 to 9 px boxes,
    `fore` on the 22.5 grid).

Pass HW-F, F1 (the other weapon families; hero_hw_grip_scope.py): `propose --profiles heavy,thrust,flail,punch` (any
of them) proposes, instead of the sword set, only the drawn keys and the bridges of those attack profiles, for the
classes that play them with a weapon (a class that plays none gets no proposal). Without `--profiles` the sword set
is proposed as before, and `check` asks a record for the sword set only (a profile's frames in a record are checked
like any other frame). `apply --add` then adds the labelled frames of such a proposal to the existing records:
no existing frame's bytes change, and a record's own `ready` answers the bridges <p>_b1 carried from it.

The labellers' answer file (one a labeller and class; `apply --labels` takes any number of them):
  {"labeller": "L1", "role": "labeller" | "adjudicator", "class": "red_wizard",
   "frames": {"<frame>": {"lead": HAND, "rear": HAND, "crossed": false, "note": ""}}}
  HAND = {"box": <candidate number> | "none", "closed": true | false, "vis": "full" | "partial" | "hidden",
          "side": "free" | "front" | "behind", "arrow": 1..16 | "unreadable"}
`lead` is the left-most fist in the image, `rear` the other; `crossed: true` (with a note) when the arms cross. `arrow`
is the numbered arrow that runs from the fist BACK along the forearm to the elbow; the record's `fore` is that arrow
+ 180. A hand with `box: "none"` (none drawn, or hidden) needs only `vis`. An adjudicator answers only the hands
it was asked about (the disagreements and flags `apply` listed); its answer for a hand wins over both labellers in
every field, also where they agree, and over a derived frame's carry.

`--root R` reads another checkout: its atlas, data, approved sheets and its `gen` helper modules (the placement twin
and its data must be the same tree's); nothing is written under R. The grip tool's own modules are this file's
siblings (a root that has its own copy runs that copy's modules: run its tool instead).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWN = HERE.parent.parent
RECORDS = HERE / "hero_hw_grip"


def _bootstrap(root: Path) -> None:
    """Put `root`'s assets-src first on the path, so `gen` (hero_hand, the atlas reader, the placement twin, with the
    files they read) is root's, and let `gen` also find this file's siblings. A foreign root is read-only: no
    bytecode is written."""
    if root.resolve() != OWN.resolve():
        sys.dont_write_bytecode = True
    sys.path.insert(0, str(root / "assets-src"))
    import gen
    if str(HERE) not in gen.__path__:
        gen.__path__.append(str(HERE))


def _args(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="hero_hw_grip.py", description="the grip record (see the module docstring)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("selftest", "propose", "overlay", "apply", "check"):
        p = sub.add_parser(name)
        p.add_argument("--root", type=Path, default=OWN, help="the checkout to read (default: this file's)")
        p.add_argument("--classes", default="", help="comma list (default: every class with an @hw sheet; "
                       "overlay: with a proposal; apply: with an answer file)")
        if name == "propose":
            p.add_argument("--labels-dir", type=Path, default=None, help="the v3 hand labels (coordinates only)")
            p.add_argument("--seeds", type=Path, default=None, help='extra points: {"<cls>": {"<frame>": [[x, y]]}}')
            p.add_argument("--profiles", default="", help="comma list of heavy, thrust, flail, punch: only those "
                           "attack profiles' keys and bridges (default: the sword set)")
        if name in ("overlay", "apply"):
            p.add_argument("--proposal", type=Path, required=True)
        if name in ("propose", "overlay"):
            p.add_argument("--out", type=Path, required=True)
        if name == "apply":
            p.add_argument("--labels", type=Path, nargs="+", required=True)
            p.add_argument("--out", type=Path, default=RECORDS)
            p.add_argument("--flags", type=Path, default=None, help="default: <proposal dir>/flags.json")
            p.add_argument("--add", action="store_true", help="add the proposal's frames to the existing records "
                           "(a `propose --profiles` proposal); no existing frame is rewritten")
        if name == "check":
            p.add_argument("--records", type=Path, default=None, help="default: <root>/assets-src/gen/hero_hw_grip")
    return ap.parse_args(argv)


def _classes(a: argparse.Namespace, have: list[str]) -> list[str]:
    want = [c for c in a.classes.split(",") if c] or have
    bad = sorted(set(want) - set(have))
    if bad:
        raise SystemExit(f"hero_hw_grip: unknown class {', '.join(bad)}")
    return want


def main(argv: list[str]) -> int:
    a = _args(argv)
    root = a.root.resolve()
    _bootstrap(root)
    if a.cmd == "selftest":
        from gen import hero_hw_grip_selftest as ST
        fails = ST.selftest()
        for line in fails:
            print("FAIL", line)
        print("hero_hw_grip selftest:", "OK" if not fails else f"{len(fails)} failures")
        return 1 if fails else 0
    if a.cmd == "check":
        from gen import hero_hw_grip_check as GC
        fails, n_cls, n_fr = GC.check(root, a.records or root / "assets-src" / "gen" / "hero_hw_grip")
        for line in fails:
            print("FAIL", line)
        print(f"hero_hw_grip check: {'OK' if not fails else f'{len(fails)} failures'} ({n_cls} records, {n_fr} frames)")
        return 1 if fails else 0
    from gen import hero_hw_grip_propose as GP
    if a.cmd == "propose":
        env = GP.Env(root, a.labels_dir, json.loads(a.seeds.read_text()) if a.seeds else None)
        res = GP.write(env, _classes(a, sorted(env.cells)), a.out, GP.GSC.profiles_arg(a.profiles))
        print(f"{'class':<13} frames  cands  blob-only  rejected  under-2  asked")
        for cls, c in res.items():
            print(f"{cls:<13} {c['frames']:>6} {c['candidates']:>6} {c['blob_only']:>10} {c['rejected']:>9} "
                  f"{c['under2']:>8} {c['ask']:>6}")
        print(f"hero_hw_grip propose: {len(res)} classes -> {a.out}")
        return 0
    have = sorted(p.name[:-len(".proposal.json")] for p in a.proposal.glob("*.proposal.json"))
    if a.cmd == "overlay":
        from gen import hero_hw_grip_overlay as GO
        classes = _classes(a, have)
        n = GO.write(root, a.proposal, classes, a.out)
        print(f"hero_hw_grip overlay: {n} sheets, {len(classes)} classes -> {a.out}")
        return 0
    from gen import hero_hw_grip_apply as GA
    from gen import hero_hw_grip_merge as GM
    labels = GM.read(a.labels)
    # without --classes: the classes the answer files are for (a class nobody labelled keeps its record as it is)
    classes = _classes(a, have) if a.classes else _classes(argparse.Namespace(classes=",".join(sorted(labels))), have)
    flags = GA.write(root, a.proposal, classes, labels, a.out, a.flags or a.proposal / "flags.json", a.add)
    open_items = sum(len(f["unresolved"]) for f in flags.values())
    print(f"hero_hw_grip apply: {len(classes)} classes -> {a.out}; {open_items} unresolved, "
          f"{sum(len(f['flags']) for f in flags.values())} flags")
    return 1 if open_items else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
