"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 3, 5.1 "Hold group"): the hold groups of a new class's `@hw` sheet (the
recipe form is hero_hw_newclass.py).

A sheet's `bladeHold.groups` carry each group's full family list, so the engine finds a weapon's table by its family.
The lists are `weapon-motion.yaml` `holdGroups`; GROUP_FAMILIES is the same table (plan section 3) for a checkout
whose data file has no `holdGroups` yet, and goes when it has.
"""
from __future__ import annotations

import yaml


GROUP_FAMILIES = {"knife": ["knife", "pistol", "fan", "chakram", "tool", "flask"], "sword": ["sword", "katana", "mace"],
                  "fencing": ["rapier"], "heavy": ["great_sword", "hammer", "axe", "scythe"],
                  "pole": ["staff", "spear", "polearm", "harpoon"], "nunchaku": ["nunchaku", "flail", "whip", "kusarigama"],
                  "fist": ["claw"], "longgun": ["gun", "crossbow"], "bow": ["bow"], "object": ["tome", "orb", "instrument"],
                  "float": [], "mount": []}
CLASSIC_GROUPS = ("sword", "knife", "fencing", "heavy", "pole")   # every sheet carries these (a Classic weapon's row)


def families() -> dict[str, list[str]]:
    from gen.hero_hw_rows import DATA
    rows = (yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("holdGroups")
    return {g: list(f) for g, f in (rows or GROUP_FAMILIES).items()}


def groups_for(scheme: dict) -> tuple:
    """hero_hw_types.groups_for of a new class: (group, families, rod type | None). The classic five and `fist`
    always (a Classic weapon outside the class's lists still gets a row: the base rod's angle), then the class's own
    further groups; a family the recipe regroups moves to its group."""
    fam = families()
    for f, g in (scheme.get("regroup") or {}).items():
        for v in fam.values():
            if f in v:
                v.remove(f)
        fam.setdefault(g, []).append(f)
    own, base = list(scheme.get("groups") or []), scheme.get("base", "sword")
    names = list(CLASSIC_GROUPS) + [g for g in own if g not in CLASSIC_GROUPS and g != "fist"] + ["fist"]
    return tuple((n, tuple(fam.get(n, [])), n if n in own and n != base else None) for n in names)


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
    return bad
