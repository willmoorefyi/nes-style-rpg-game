"""Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" sections 2 and 3): a hold group's intent table.

A hold group is the set of weapon families that share one hold table a class (`haft`: hammer and axe; `staff`;
`great`, `rapier`, `knife`, `claw`, `nunchaku`); swords and katanas are the base group `sword`, whose table is
hero_hw_intent.yaml as it always was. A group's file, hero_hw_intent_<group>.yaml beside this module, is an OVERLAY
on a base table (`base:`, the sword file), so what a group does not say is the sword's:

  group, families   its name (the file's) and the weapon families it holds (items.yaml `family`)
  model             its handling model = the rule module the solver and the gates both call
                    (hero_hw_gates_rules.MODELS: hilt, haft, pole, named)
  playback          animations by name. A group's `attack_<profile>` row REPLACES `attack_slash` (the keys its
                    profile draws); any other row replaces the base row of that name (the staff's walk shows
                    `ready@walk`, hero_hw_solve_intent.frame_of)
  aliases           replaces the base's; without it the base aliases whose source the group still plays
  limits, cost      deep-merged over the base's: a mapping is merged key by key, `null` removes a key, anything
                    else (a number, a list) replaces
  rules             the group's rules come FIRST (first match wins), then the base's. A base rule's frames are cut
                    to those the group plays in one animation with every frame the rule reads; a rule left with
                    no frame is dropped
  grip              {mid: f}: the fist's place along the weapon from its foot (the pole's 0.5); none: the art's grip
  plant             {minHead: px}: what a `plant` row needs of the weapon above the fist (rules say `plant: true`)
  twoFist           {frames}: the frames a second fist is on the weapon (the numbers are `limits.twoFist`)
  today             {without: [carryGrip]}: parts of today's placement the solver reads the frame WITHOUT (the hammer
                    carry, D-HW39, is retired for a haft row: "today" is the haft grip, the fallback of the data)
  frontHold         {sides, together}: where a frame with no candidate on its hand's layer may be held in front
                    of the body with the fist mask (ruling R24; hero_hw_solve_layer.py)
  stub: true        parameters only: `load` reads it, the hold tool refuses to solve it until its rules are filled
What a group's rules and limits may say that the sword's do not (hero_hw_solve_intent reads them): a frame key
`<frame>@<animation>` (frame_of: READY inside the walk has its own row); a rule's `plant: true` (its frames stand the
weapon on the ground: a candidate and a row carry `plant`); `near` as a list of {of, within}; `prefer: fists` (the
line through the two recorded fists, else `else`); `limits.continuity.plantFree`: the G5 clauses not judged between a
planted and a carried placement (the weapon is set down or lifted: D-HW40's accepted change).

  names()           the groups that have a file, the base group first
  load(group)       the group's merged table, validated (hero_hw_solve_intent.validate); None or `sword`: the base
  tables_dir(d, g)  where a group's tables live under the hold directory `d`: d itself for the base group (the sword
                    tables stay where they are), d/<group> for every other
"""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

from gen import hero_hw_solve_intent as SI

HERE = Path(__file__).resolve().parent
BASE = "sword"
PREFIX = "hero_hw_intent_"
OVERLAY_KEYS = {"version", "base", "group", "families", "model", "playback", "aliases", "limits", "cost", "rules",
                "grip", "plant", "twoFist", "today", "stub", "frontHold"}
MODEL_LIMITS = {"hilt": set(), "haft": {"head", "twoFist"}, "pole": {"pole", "twoFist"}, "named": {"named"}}


def names() -> list[str]:
    """The hold groups: the base group, then every group with an overlay file, by name."""
    return [BASE] + sorted(p.stem[len(PREFIX):] for p in HERE.glob(f"{PREFIX}*.yaml"))


def path_of(group: str) -> Path:
    return HERE / f"{PREFIX}{group}.yaml"


def tables_dir(hold_dir: Path, group: str | None) -> Path:
    """The directory of a group's hold tables under `hold_dir` (hero_hw_blade.group_tables reads the same layout)."""
    return hold_dir if group in (None, BASE) else hold_dir / group


def merge(base, over):
    """`over` deep-merged on `base` (the module docstring: mappings key by key, None removes, the rest replaces)."""
    if not (isinstance(base, dict) and isinstance(over, dict)):
        return copy.deepcopy(over)
    out = copy.deepcopy(base)
    for k, v in over.items():
        if v is None:
            out.pop(k, None)
        else:
            out[k] = merge(out.get(k), v)
    return out


def _playback(base: dict, over: dict) -> dict:
    """The group's playback: the base's rows, the group's attack row in the place of `attack_slash`."""
    attack = [a for a in over if a.startswith("attack_")]
    out = {}
    for anim, seq in base.items():
        if anim == "attack_slash" and attack:
            out.update({a: list(over[a]) for a in attack})      # the group's profile keys, where the slash keys were
        else:
            out[anim] = list(over.get(anim, seq))
    out.update({a: list(s) for a, s in over.items() if a not in out})
    return out


def _rules(base: list, own: list, playback: dict) -> list:
    """The group's rules, then the base's cut to the frames the group plays (the module docstring): a base rule
    keeps the frames that still play, each in one animation with every frame the rule reads."""
    out = [copy.deepcopy(r) for r in own]
    seqs = [set(seq) for seq in playback.values()]
    for r in base:
        refs = SI._refs_of(r)
        keep = [f for f in r["frames"] if any(f in q for q in seqs)
                and all(any(f in q and x in q for q in seqs) for x in refs)]
        if keep:
            out.append({**copy.deepcopy(r), "frames": keep})
    return out


def overlay(base: dict, over: dict, name: str) -> dict:
    """The merged table of overlay `over` on the base table `base` (not validated)."""
    bad = [f"unknown key {k}" for k in set(over) - OVERLAY_KEYS]
    bad += [f"missing key {k}" for k in ("group", "families", "model") if k not in over]
    if not bad and over["model"] not in MODEL_LIMITS:
        bad.append(f"unknown model {over['model']}")
    if bad:
        raise ValueError(f"{name}: " + "; ".join(bad))
    playback = _playback(base["playback"], over.get("playback") or {})
    frames = {f for seq in playback.values() for f in seq}
    t = {"version": base["version"], "group": over["group"], "families": list(over["families"]), "model": over["model"],
         "playback": playback,
         "aliases": dict(over["aliases"]) if "aliases" in over else {a: s for a, s in base["aliases"].items() if s in frames},
         "limits": merge(base["limits"], over.get("limits") or {}), "cost": merge(base["cost"], over.get("cost") or {}),
         "rules": _rules(base["rules"], over.get("rules") or [], playback)}
    t.update({k: copy.deepcopy(over[k]) for k in ("grip", "plant", "twoFist", "today", "stub", "frontHold") if k in over})
    return t


def load(group: str | None = None) -> dict:
    """The intent table of hold group `group` (None or `sword`: the sword table, exactly as hero_hw_solve_intent.load
    reads it). Raises ValueError with every fault found."""
    if group in (None, BASE):
        return SI.load()
    p = path_of(group)
    if not p.exists():
        raise ValueError(f"no intent table for hold group {group} ({p.name}); the groups: {', '.join(names())}")
    over = yaml.safe_load(p.read_text())
    if over.get("group") != group:
        raise ValueError(f"{p.name}: `group` must be {group}")
    base = yaml.safe_load((HERE / over.get("base", SI.PATH.name)).read_text())
    t = overlay(base, over, p.name)
    return SI.validate(t, p.name, frozenset(MODEL_LIMITS[t["model"]]))
