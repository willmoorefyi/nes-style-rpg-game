"""HW-D (docs/HW_DOWEL_PLAN.md 5): blind packets of both arms through the family eval harness
(~/personal/terminal-fantasy-tools/hw/fam_eval: units.py, packets.build_unit, its controls and rubric).

  python3 -I -B assets-src/gen/hwd/hwd_packets.py --arm dowel|baseline --worktree W --units cls:weapon[,...]
        --frames FILE --out DIR [--cuts DIR] [--seed N]

One process per arm (one worktree per process, compose.Composer). `--arm dowel` swaps the Composer's atlas for a
hwd_compose.DowelAtlas over the cut sheets under --cuts (<class>/<set>/battle.json); `--arm baseline` reads the
worktree's built atlas (the family's baseline worktree: D-HWD-8). Each unit's frames are cut down to the poses listed
in --frames (a json {"<cls>:<weapon>": [pose, ...]}: the frames both arms have), so the two arms judge the same
frames. Units are written under opaque names (`u<8 hex>`, seeded from the arm, unit and seed) so a judge cannot tell
the arm; DIR/arms.json maps each opaque name to (arm, unit) and is never copied into a blind folder.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
FAM = Path.home() / "personal/terminal-fantasy-tools/hw/fam_eval"
sys.path.insert(0, str(FAM))
FAMILY_OF = {"long_sword": "sword", "masamune": "katana", "rapier": "rapier", "staff": "staff", "hammer": "hammer"}


MIN_PER_PACKET = 2     # D-HWD-12: every packet carries at least this many controls (round 1: four had none)


def small_unit_controls(PK) -> None:
    """D-HWD-12: the harness deals whole animations to the two control pools, so a unit with one animation (the
    6-frame thrust and heavy units) put every frame in one pool and the other packet had no control, which voids its
    judge. For a unit with fewer than four control groups the frames are dealt one by one instead, and the floor is
    MIN_PER_PACKET controls a packet (the harness's 15 % share, at least 4, is kept for bigger units). Such a unit has
    no strip free of controls in either packet: its strip verdicts are left out of the scores."""
    orig = PK.Unit.plan_controls

    def plan(self):
        anims = self.u["animations"]
        usable = [f for f in self.frames if f != "ready" and self.real[f] is not None and not self.real[f].drop]
        groups = {an for an, ids in anims.items() if any(f in usable for f in ids)}
        if len(groups) >= 4:
            return orig(self)
        was_a, was_min = self.u["animations"], PK.CONTROL_MIN
        self.u["animations"] = {f: [f] for f in self.frames}
        PK.CONTROL_MIN = MIN_PER_PACKET
        try:
            return orig(self)
        finally:
            self.u["animations"], PK.CONTROL_MIN = was_a, was_min

    PK.Unit.plan_controls = plan


def cut_unit(u: dict, keep: set[str]) -> dict:
    frames = [f for f in u["frames"] if f["pose"] in keep]
    ids = {f["id"] for f in frames}
    anims = {an: [i for i in seq if i in ids] for an, seq in u["animations"].items()}
    anims = {an: seq for an, seq in anims.items() if seq}
    for f in frames:
        f["animations"] = [a for a in f["animations"] if a in anims] or [f["id"]]
    aliases = [a for a in u["aliases"] if a["alias"] in keep and a["source"] in ids]
    return {**u, "frames": frames, "animations": anims, "aliases": aliases}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=["dowel", "baseline"])
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--units", required=True)
    ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cuts")
    ap.add_argument("--seed", type=int, default=1987)
    ap.add_argument("--render", action="store_true", help="write each kept frame as <out>/<cls>__<weapon>/<arm>/"
                    "<frame id>.png (native, transparent, PAD 72) and <frame id>__body.png instead of packets")
    ap.add_argument("--blind", help="also write DIR2/<unit>__<A|B>/ (rubric.md + packet/) for the judges")
    a = ap.parse_args(argv)
    import compose as C                               # noqa: E402
    import packets as PK                              # noqa: E402
    import units as U                                 # noqa: E402
    small_unit_controls(PK)
    comp = C.Composer(a.worktree)
    if a.arm == "dowel":
        sys.path.insert(0, str(Path(a.worktree) / "assets-src"))
        from gen.hwd import hwd_compose as HC          # noqa: E402
        sheets = {}
        for j in sorted(Path(a.cuts).glob("*/*/battle.json")):
            m = json.loads(j.read_text())
            fam_ok = {"blade": ("long_sword", "masamune", "rapier"), "staff": ("staff",), "haft": ("hammer", "hand_axe")}
            sheets[(m["class"], m["set"])] = (j.parent, fam_ok.get(m["set"], ()))
    keep = json.loads(Path(a.frames).read_text())
    want = [tuple(x.split(":")) for x in a.units.split(",")]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    arms = json.loads((out / "arms.json").read_text()) if (out / "arms.json").exists() else {}
    head = comp.wt.name
    real_at = comp.at
    built = []
    for cls, weapon in want:
        fam = FAMILY_OF[weapon]
        # the unit (frames, animations) comes from the worktree's own HW sheet in both arms, so both judge the same
        # frames; the dowel arm then swaps the atlas it renders with
        comp.at, comp._cells = real_at, {}
        us = [u for u in U.build(comp, [fam], True)["units"] if u["class"] == cls and u["weapon"] == weapon]
        if us and a.arm == "dowel":
            d = next((p for (c, st), (p, ws) in sheets.items() if c == cls and weapon in ws), None)
            if d is None:
                print(f"{cls}:{weapon}: no cut sheet, skipped")
                continue
            comp.at = HC.DowelAtlas.from_cut(d)
            comp._cells.clear()
        if not us:
            print(f"{cls}:{weapon}: no unit from units.py")
            continue
        u = cut_unit(us[0], set(keep[f"{cls}:{weapon}"]))
        if a.render:
            rd = out / f"{cls}__{weapon}" / a.arm
            rd.mkdir(parents=True, exist_ok=True)
            order = []
            for f in u["frames"]:
                fid = f["id"].replace("@", "-at-")
                comp.render(cls, f["pose"], weapon, f["anim"], tick=f.get("tick", 0)).save(rd / f"{fid}.png")
                comp.render(cls, f["pose"], None).save(rd / f"{fid}__body.png")
                order.append({"id": fid, "pose": f["pose"], "anim": f["anim"]})
            (rd / "frames.json").write_text(json.dumps({"frames": order, "animations": u["animations"]}, indent=1))
            print(f"{cls}:{weapon} ({a.arm}) rendered {len(order)} frames -> {rd}")
            continue
        name = "u" + hashlib.sha256(f"{a.arm}|{cls}|{weapon}|{a.seed}".encode()).hexdigest()[:8]
        arms[name] = {"arm": a.arm, "class": cls, "weapon": weapon, "unit": u["unit"], "frames": len(u["frames"])}
        u = {**u, "unit": name}
        k = PK.build_unit(comp, u, out, a.seed, head)
        few = {sd: len(v["controls"]) for sd, v in k["packets"].items() if len(v["controls"]) < MIN_PER_PACKET}
        if few:
            raise SystemExit(f"{name} ({cls}:{weapon}, {a.arm}): packets with too few controls: {few}")
        built.append(name)
        print(f"{cls}:{weapon} ({a.arm}) -> {name}: {len(u['frames'])} frames")
    (out / "arms.json").write_text(json.dumps(arms, indent=1) + "\n")
    PK.write_index(out)
    if a.blind and built:
        PK.write_blind(out, Path(a.blind), built)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
