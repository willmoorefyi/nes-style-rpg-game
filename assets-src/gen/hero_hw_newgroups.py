"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 3, 5.1 "Hold group"): the hold groups of a new class's `@hw` sheet (the
recipe form is hero_hw_newclass.py).

The shared rod (the user's ruling, 2026-12-21; recipe `shared_rod: true`, `record --shared`): a class recorded from
then on has one rod, its base group's. Every other group is placed from the base rod's grips by its row of
`weapon-motion.yaml` `sharedRod`; only a copy the rule keeps (`copy`: a staff, a long gun) is recorded, on sheets
A, W and D, when the pack carries it; every other copy file of a pack is ignored.

A sheet's `bladeHold.groups` carry each group's full family list, so the engine finds a weapon's table by its family.
The lists are `weapon-motion.yaml` `holdGroups` (pass RA E1), the one table: the engine's validator reads the same rows.
"""
from __future__ import annotations

import yaml


UPRIGHT, LEVEL = 8, 0      # what `upright` and `level` mean on the 32-angle grid (0: at the enemy, 8: straight up)
SHARED_SHEETS = ("A", "W", "D")     # the sheets a kept copy is read on; sheet C never has one
CLASSIC_GROUPS = ("sword", "knife", "fencing", "heavy", "pole")   # every sheet carries these (a Classic weapon's row)


def families() -> dict[str, list[str]]:
    from gen.hero_hw_rows import DATA
    rows = (yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("holdGroups")
    if not rows:
        raise SystemExit("weapon-motion.yaml has no holdGroups: the hold-group table is read from it")
    return {g: list(f) for g, f in rows.items()}


def shared_rules() -> dict[str, dict]:
    """`weapon-motion.yaml` `sharedRod` (the user's ruling, 2026-12-21): per hold group, how a weapon of the group is
    held at the class's one base rod when the group has no drawn copy: {mid?, upright?: [animations], level?:
    [animations], copy?: [families]}. A group with no row sits on the base rod's grip as it is."""
    from gen.hero_hw_rows import DATA
    return dict((yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("sharedRod") or {})


def rule_frames(rule: dict, base: str | None = None) -> dict[str, int]:
    """{frame: angle index} of a shared-rod rule: the frames of its `upright` animations stand the weapon up (index
    8 of the 32-angle grid, 90 degrees), those of its `level` animations point it at the enemy (index 0). The
    animations are `weaponHands.animations` (the one table of which frames an animation plays). `guard` (ruling
    2026-12-22): on a class whose base group is one of the guard's `base`, the frames of its `angles`' animations
    hold the weapon at the index given (a later animation wins a shared frame)."""
    from gen.hero_hw_rows import DATA
    anims = ((yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("weaponHands") or {}).get("animations") or {}
    out: dict[str, int] = {}
    for key, idx in (("upright", UPRIGHT), ("level", LEVEL)):
        for a in rule.get(key) or []:
            if a not in anims:
                raise SystemExit(f"weapon-motion.yaml sharedRod: `{key}` names no animation `{a}`")
            out.update({f: idx for f in anims[a]})
    guard = rule.get("guard") or {}
    for a, idx in (guard.get("angles") or {}).items() if base in (guard.get("base") or []) else ():
        if a not in anims:
            raise SystemExit(f"weapon-motion.yaml sharedRod: `guard` names no animation `{a}`")
        out.update({f: int(idx) for f in anims[a]})
    return out


def turn_frames(rule: dict, cls: str, names: list[str]) -> dict[str, int]:
    """{frame: angle index} of the base group's own `turn` (the user's choice of 2026-12-23, RA-I-223: an instrument
    lies back across the body): on a class of the turn's `classes`, the class's one rod is held at the index given on
    the frames of its `angles`' animations and on every frame (keys and bridges) of its `moves`, instead of the
    drawn angle. It turns the base rod, so every group placed from it follows, unless the group's own rule turns
    the frame."""
    from gen.hero_hw_rows import DATA
    turn = rule.get("turn") or {}
    if cls not in (turn.get("classes") or []):
        return {}
    anims = ((yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("weaponHands") or {}).get("animations") or {}
    out: dict[str, int] = {}
    for a, idx in (turn.get("angles") or {}).items():
        if a not in anims:
            raise SystemExit(f"weapon-motion.yaml sharedRod: `turn` names no animation `{a}`")
        out.update({f: int(idx) for f in anims[a]})
    for m, idx in (turn.get("moves") or {}).items():
        own = [n for n in names if n.startswith(f"mv_{m}_") and n[len(m) + 4:len(m) + 5] in "kb" and n[len(m) + 5:].isdigit()]
        out.update({f: int(idx) for f in own})
    return out


def copy_groups(base: str) -> list[str]:
    """The groups of a shared-rod class that take a drawn copy on sheets A, W and D when the pack carries one: those
    whose rule has `copy` (a staff, a long gun), never the base group."""
    return [g for g, r in shared_rules().items() if r.get("copy") and g != base]


def kept_copies(want: list[str], base: str, sheet: str, pack) -> tuple[list[str], list[str]]:
    """(the copies of `want` a shared-rod class records on `sheet`: the rule's, on A, W, D, whose file the pack has;
    the ones it does not read)."""
    keep = copy_groups(base) if sheet in SHARED_SHEETS else []
    skip = [g for g in want if g not in keep]
    return [g for g in want if g in keep and (pack / "out" / f"{sheet}-rod_{g}.png").exists()], skip


def derived(scheme: dict) -> set[str]:
    """The groups of a shared-rod class that are placed from the base rod plus the rule: every group but the base,
    the fist and the ones with a recorded copy (`copied`)."""
    if not scheme.get("shared"):
        return set()
    return {n for n, _f, _t in groups_for(scheme)} - {scheme.get("base", "sword"), "fist", *(scheme.get("copied") or [])}


def shared_scheme(rec: dict) -> dict:
    """The scheme fields of a shared-rod class (recipe `shared_rod: true`, the ruling of 2026-12-21): `shared` and
    `copied`, the groups one of its sheets has a recorded copy of (the others are the base rod plus the rule), and
    `group_z`, the recipe's `types_z` rows of the groups with no copy (factory task tf-dhbq), and `group_grip`, its
    `types_grip` rows (factory task tf-mjaj: a derived group's own angle, and point, on a key), and `group_mid`, its
    `types_mid` (factory task tf-5wyq: a kept copy's group `mid`, hand-set)."""
    if not rec.get("shared_rod"):
        return {}
    copied = sorted({g for r in rec["renders"] for g in (r.get("rods") or {})})
    # `types_z` of a group with no recorded copy: the derived group's own layer on a key (hero_hw_types.sheet_types)
    gz = {g: dict(ks) for g, ks in (rec.get("types_z") or {}).items() if g not in copied}
    gg = {g: {k: dict(v) for k, v in ks.items()} for g, ks in (rec.get("types_grip") or {}).items()}
    # `types_mid` (factory task tf-5wyq): a kept copy's group `mid`, hand-set (the place of the fist on its keys that
    # do not show it), where the median of the drawn keys would be pulled off by a carry held elsewhere on the rod
    gm = {g: float(v) for g, v in (rec.get("types_mid") or {}).items()}
    return {"shared": True, "copied": copied, **({"group_z": gz} if gz else {}), **({"group_grip": gg} if gg else {}),
            **({"group_mid": gm} if gm else {})}


def chain_class(cls: str) -> bool:
    """A class whose Classic gear (its `copyOf` class's, items.yaml `usableBy`) holds a weapon of the `nunchaku` hold
    group: its sheet carries that group (the fallback group's rod), as the three classic nunchaku classes' do."""
    from gen.hero_hw_rows import DATA, equip_class
    fams, eq = families().get("nunchaku", []), equip_class(cls)
    return any(i.get("type") == "weapon" and i.get("family") in fams and eq in (i.get("usableBy") or [])
               for i in yaml.safe_load((DATA / "items.yaml").read_text()))


def groups_for(scheme: dict) -> tuple:
    """hero_hw_types.groups_for of a new class: (group, families, rod type | None). The classic five and `fist`
    always (a Classic weapon outside the class's lists still gets a row: the rod of the class's `fallback_group`,
    else the base rod's angle; `nunchaku` too for a `chain` class), then the class's own further groups; a family the recipe regroups moves to its
    group."""
    fam = families()
    for f, g in (scheme.get("regroup") or {}).items():
        for v in fam.values():
            if f in v:
                v.remove(f)
        fam.setdefault(g, []).append(f)
    own, base = list(scheme.get("groups") or []), scheme.get("base", "sword")
    fb = scheme.get("fallback_group")
    # a class whose Classic gear holds a chain weapon (`chain`: the ninja's nunchaku on the ranger) carries its group
    names = (list(CLASSIC_GROUPS) + (["nunchaku"] if scheme.get("chain") and "nunchaku" not in own else [])
             + [g for g in own if g not in CLASSIC_GROUPS and g != "fist"] + ["fist"])
    other = fb if fb in own and fb != base else None       # the rod a group the class does not own is held as
    if scheme.get("shared"):
        # the ruling of 2026-12-21: no group copies; a group is read from a copy only where one was recorded
        # (`copied`), every other group is the base rod's grip plus its `sharedRod` rule (hero_hw_types.sheet_types)
        got = set(scheme.get("copied") or [])
        return tuple((n, tuple(fam.get(n, [])), n if n in got and n != base else None) for n in names)
    return tuple((n, tuple(fam.get(n, [])), (n if n != base else None) if n in own else other) for n in names)


def selftest() -> list[str]:
    bad = []
    gs = groups_for({"base": "sword", "groups": ["sword", "pole", "longgun"], "regroup": {"axe": "sword"}})
    by = {n: (f, t) for n, f, t in gs}
    if [n for n, _f, _t in gs] != ["sword", "knife", "fencing", "heavy", "pole", "longgun", "fist"]:
        bad.append(f"groups_for: names {[n for n, _f, _t in gs]}")
    if "axe" not in by["sword"][0] or "axe" in by["heavy"][0] or "spear" not in by["pole"][0]:
        bad.append("groups_for: regroup / the pole's families")
    if by["sword"][1] is not None or by["pole"][1] != "pole" or by["heavy"][1] is not None or by["longgun"][1] != "longgun":
        bad.append("groups_for: a group is read from a copy only when the class has it and it is not the base")
    gs = {n: t for n, _f, t in groups_for({"base": "bow", "groups": ["bow", "knife", "longgun"], "fallback_group": "knife", "chain": True})}
    if gs != {"sword": "knife", "knife": "knife", "fencing": "knife", "heavy": "knife", "pole": "knife", "nunchaku": "knife",
              "bow": None, "longgun": "longgun", "fist": "knife"}:
        bad.append(f"groups_for: a group the class does not own takes the fallback group's rod ({gs})")
    if "nunchaku" in [n for n, _f, _t in groups_for({"base": "bow", "groups": ["bow"], "fallback_group": "knife"})]:
        bad.append("groups_for: only a chain class carries the nunchaku group")
    sh = {"base": "pole", "groups": ["pole", "knife", "heavy", "longgun"], "shared": True, "copied": ["longgun"],
          "fallback_group": "knife"}
    gs = {n: t for n, _f, t in groups_for(sh)}
    if gs != {"sword": None, "knife": None, "fencing": None, "heavy": None, "pole": None, "longgun": "longgun", "fist": None}:
        bad.append(f"groups_for: a shared-rod class reads a group from a copy only where one was recorded ({gs})")
    if derived(sh) != {"sword", "knife", "fencing", "heavy"} or derived({**sh, "shared": False}):
        bad.append(f"derived: every group but the base, the fist and the copied ones ({derived(sh)})")
    rules = shared_rules()
    if "pole" not in copy_groups("sword") or "pole" in copy_groups("pole") or "knife" in copy_groups("sword"):
        bad.append(f"copy_groups: the rule's `copy` groups, never the base ({copy_groups('sword')})")
    fr = rule_frames(rules.get("pole") or {})
    if fr.get("ready") != UPRIGHT or fr.get("walk_c") != UPRIGHT or "cast" in fr or rule_frames(rules.get("longgun") or {}).get("walk_a") != LEVEL:
        bad.append(f"rule_frames: the pole stands upright on the idle and walk frames, the long gun is level ({fr})")
    import numpy as np
    from gen import hero_hw_types as HT
    grips = {n: {"at": [20.0, 50.0], "angle": a, "z": "back", "frac": fr} for n, a, fr in
             (("ready", 45.0, 0.0), ("cast", 315.0, 0.3), ("walk_a", 330.0, 0.25))}
    cells = {n: np.zeros((80, 80, 4), np.uint8) for n in grips}
    hold, _m = HT.sheet_types("t", list(grips), cells, grips, None, [], base="pole",
                              scheme={"form": "newclass", "base": "pole", "groups": ["pole", "knife", "heavy"], "shared": True, "copied": []})
    by = {g["name"]: g for g in hold["groups"]}
    if by["heavy"].get("mid") != rules["heavy"]["mid"] or "mid" in by["knife"] or by["knife"]["frames"] != by["sword"]["frames"]:
        bad.append("sheet_types: a shared-rod class's heavy group takes the rule's mid, its knife and sword none")
    if by["knife"]["frames"]["ready"] != {"x": 20.0, "y": 50.0, "a": 4, "z": "back"} or by["heavy"]["frames"]["cast"]["a"] != 28:
        bad.append(f"sheet_types: a derived group's row is the base rod's grip ({by['knife']['frames']['ready']})")
    if "mid" in by["pole"]["frames"]["ready"] or by["pole"]["frames"]["cast"].get("mid") != 0.3 or by["pole"].get("mid") != 0.275:
        bad.append(f"sheet_types: a base rod that ends in the fist gives no mid; the group's is the drawn keys' median ({by['pole']})")
    hold, _m = HT.sheet_types("t", list(grips), cells, grips, None, [], base="sword",
                              scheme={"form": "newclass", "base": "sword", "groups": ["sword", "pole"], "shared": True, "copied": []})
    by = {g["name"]: g for g in hold["groups"]}
    if [by["pole"]["frames"][n]["a"] for n in grips] != [UPRIGHT, 28, UPRIGHT] or by["pole"].get("mid") != rules["pole"]["mid"]:
        bad.append(f"sheet_types: a derived pole stands upright on the idle and walk frames, at the rule's mid ({by['pole']})")
    gd = rule_frames(rules.get("sword") or {}, "object")
    if gd.get("ready") != 4 or gd.get("idle_b") != 4 or gd.get("walk_a") != 29 or rule_frames(rules.get("sword") or {}, "sword"):
        bad.append(f"rule_frames: a sword on an object base takes the fencer's guard, on any other base no rule ({gd})")
    tn = turn_frames(rules.get("object") or {}, "bard", ["ready", "mv_strum_k1", "mv_strum_b3", "mv_strum_kx", "mv_flourish_cut_k1"])
    if tn.get("mv_strum_k1") is None or tn.get("mv_strum_k1") != tn.get("mv_strum_b3") or tn.get("ready") is None \
            or "mv_flourish_cut_k1" in tn or "mv_strum_kx" in tn or turn_frames(rules.get("object") or {}, "scholar_hero", ["ready"]):
        bad.append(f"turn_frames: the bard's instrument is turned on READY and every strum frame, no other class's ({tn})")
    old_form, _m = HT.sheet_types("t", list(grips), cells, grips, None, [], base="sword",
                                  scheme={"form": "newclass", "base": "sword", "groups": ["sword", "pole"]})
    if {g["name"]: g for g in old_form["groups"]}["pole"]["frames"]["ready"]["a"] != 4:
        bad.append("sheet_types: a class without `shared` is not touched by the rule")
    # a kept copy (a drawn long gun on a knife base): three keys that show the fist's place give their median, fewer
    # (the copy ends in the fist nearly everywhere, its rest hidden) the rule's mid
    for fracs, want in (((None, None, 0.75), rules["longgun"]["mid"]), ((0.4, 0.5, 0.75), 0.5)):
        kept = {n: {**g, "types": {"longgun": {"angle": g["angle"], "rel": 0.0, "rod_length": 40.0, "frac": f}}}
                for (n, g), f in zip(grips.items(), fracs)}
        hold, _m = HT.sheet_types("t", list(kept), cells, kept, None, [], base="knife",
                                  scheme={"form": "newclass", "base": "knife", "groups": ["knife", "longgun"], "shared": True, "copied": ["longgun"]})
        got = {g["name"]: g for g in hold["groups"]}["longgun"].get("mid")
        if got != want:
            bad.append(f"sheet_types: a kept copy's mid with keys at {fracs} is {got}, not {want}")
    # the bare copy's registration: a rod figure whose crop holds a long rod's reach lies 30 px off the bare figure
    from gen import hero_hw_bare as HB
    rng = np.random.default_rng(7)
    body = np.zeros((60, 40, 4), np.uint8)
    body[..., :3], body[..., 3] = rng.integers(0, 255, (60, 40, 3)), 255
    rodfig = np.zeros((60, 70, 4), np.uint8)
    rodfig[:, 30:] = body
    for wide, want in ((False, None), (True, [-30, 0])):
        g = {"ready": {"at": [35.0, 20.0], "angle": 0.0}}
        row = HB.swap("t", "ready", {"ready": rodfig}, body, g, [], [], wide=wide)
        if (row["shift"] != want) if wide else (max(abs(v) for v in row["shift"]) > HB.REACH or g["ready"]["at"] == [5.0, 20.0]):
            bad.append(f"hero_hw_bare.swap(wide={wide}): shift {row['shift']}, grip {g['ready']['at']}")
        if wide and g["ready"]["at"] != [5.0, 20.0]:
            bad.append(f"hero_hw_bare.swap(wide): the grip moves with the figure ({g['ready']['at']})")
    keys = [HB.wide_key(r, o, "EVADE") for r, o in (({}, {}), ({"shared_rod": True}, {}), ({}, {"wide": ["EVADE"]}),
                                                    ({}, {"wide": ["CAST"]}), ({}, {"wide": True}))]
    if keys != [False, True, True, False, True]:
        bad.append(f"hero_hw_bare.wide_key: a shared-rod class, or the keys a bare row names (RA-I-110): {keys}")
    # a kept copy's registration (RA-I-115): the same figure, one with an erased rod's leftover far out one side
    from gen import hero_hw_types as HT
    fig = np.zeros((120, 400), bool)
    fig[20:100, 200:260], fig[30:50, 180:200] = True, True
    left = np.roll(fig, 12, 1)
    left[58:60, 20:60] = True
    iou, shift = HT.register(fig, left, 4.0)
    if HT._iou(fig, left) >= HT.IOU_MIN or iou < 0.95 or shift != (12, 0):
        bad.append(f"hero_hw_types.register: bbox to bbox {HT._iou(fig, left):.2f}, laid by the wide search {iou} at {shift}")
    other = np.zeros((120, 400), bool)
    other[20:100, 200:230], other[60:100, 230:300] = True, True
    if HT.register(fig, other, 4.0)[0] >= HT.IOU_MIN:
        bad.append("hero_hw_types.register: another figure is not passed by a shift")
    lay = {"form": "newclass", "base": "pole", "groups": ["pole", "knife"], "shared": True, "copied": []}
    body = np.zeros((80, 80, 4), np.uint8)
    body[10:70, 20:60, 3] = 255
    lg = {n: {"at": [56.0, 40.0], "angle": a, "z": "back"} for n, a in (("cast", 0.0), ("defend", 180.0))}
    if not (rules.get("knife") or {}).get("layer"):
        bad.append("sharedRod: the knife group has no `layer` rule (RA-I-102)")
    hold, _m = HT.sheet_types("t", list(lg), {n: body for n in lg}, lg, None, [], base="pole", scheme=lay)
    by = {g["name"]: {n: r["z"] for n, r in g["frames"].items()} for g in hold["groups"]}
    if by["knife"] != {"cast": "front", "defend": "back"} or by["pole"]["cast"] != "back" or by["heavy"]["cast"] != "back":
        bad.append(f"sheet_types: a knife across the body goes in front of it, the pole and a hammer stay behind ({by})")
    # factory task tf-dhbq: the recipe's `types_z` on a group with no copy sets that group's row alone
    rec = {"shared_rod": True, "renders": [{"rods": {"longgun": {}}}], "types_z": {"heavy": {"cast": "front"}, "longgun": {"cast": "back"}}}
    if shared_scheme(rec) != {"shared": True, "copied": ["longgun"], "group_z": {"heavy": {"cast": "front"}}}:
        bad.append(f"shared_scheme: `types_z` of a group with no copy is the scheme's `group_z` ({shared_scheme(rec)})")
    hold, _m = HT.sheet_types("t", list(lg), {n: body for n in lg}, lg, None, [], base="pole",
                              scheme={**lay, "group_z": {"heavy": {"cast": "front"}}})
    by = {g["name"]: {n: r["z"] for n, r in g["frames"].items()} for g in hold["groups"]}
    if by["heavy"] != {"cast": "front", "defend": "back"} or by["pole"]["cast"] != "back":
        bad.append(f"sheet_types: `group_z` holds the heavy group in front on the key, the pole as drawn ({by})")
    # factory task tf-mjaj: the recipe's `types_grip` turns (and moves) that group's row alone
    rec["types_grip"] = {"heavy": {"cast": {"angle": 78.75, "at": [29.5, 28.0]}}}
    if shared_scheme(rec).get("group_grip") != rec["types_grip"]:
        bad.append(f"shared_scheme: `types_grip` is the scheme's `group_grip` ({shared_scheme(rec)})")
    hold, _m = HT.sheet_types("t", list(lg), {n: body for n in lg}, lg, None, [], base="pole",
                              scheme={**lay, "group_grip": rec["types_grip"]})
    by = {g["name"]: {k: g["frames"]["cast"][k] for k in ("x", "y", "a")} for g in hold["groups"]}
    if by["heavy"] != {"x": 29.5, "y": 28.0, "a": 7} or by["pole"] != {"x": 56.0, "y": 40.0, "a": 0}:
        bad.append(f"sheet_types: `group_grip` turns and moves the heavy group's row on the key, the pole as drawn ({by})")
    # factory task tf-5wyq: the recipe's `types_mid` is the scheme's `group_mid`
    if shared_scheme({**rec, "types_mid": {"longgun": 0.4}}).get("group_mid") != {"longgun": 0.4}:
        bad.append("shared_scheme: `types_mid` is the scheme's `group_mid`")
    from gen import hero_hw_newlayer as NL
    bad += NL.selftest()
    if not chain_class("ninja") or chain_class("thief") or chain_class("ranger") != chain_class("ninja"):
        bad.append("chain_class: the ninja holds a nunchaku, the thief none; a copy as its original")
    return bad
