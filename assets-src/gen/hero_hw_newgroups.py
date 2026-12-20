"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 3, 5.1 "Hold group"): the hold groups of a new class's `@hw` sheet (the
recipe form is hero_hw_newclass.py).

A sheet's `bladeHold.groups` carry each group's full family list, so the engine finds a weapon's table by its family.
The lists are `weapon-motion.yaml` `holdGroups` (pass RA E1), the one table: the engine's validator reads the same rows.
"""
from __future__ import annotations

import yaml


CLASSIC_GROUPS = ("sword", "knife", "fencing", "heavy", "pole")   # every sheet carries these (a Classic weapon's row)


def families() -> dict[str, list[str]]:
    from gen.hero_hw_rows import DATA
    rows = (yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("holdGroups")
    if not rows:
        raise SystemExit("weapon-motion.yaml has no holdGroups: the hold-group table is read from it")
    return {g: list(f) for g, f in rows.items()}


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
    if not chain_class("ninja") or chain_class("thief") or chain_class("ranger") != chain_class("ninja"):
        bad.append("chain_class: the ninja holds a nunchaku, the thief none; a copy as its original")
    return bad
