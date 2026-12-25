"""Pass HW rule H9 for a class with attack moves (pass RA; factory task tf-85ju, 2026-12-24): which frames a weapon
really shows in a Fight and which hold group places it there. Pure (no image); hero_weapon_visible.check_class judges
the cases. The twin of src/data/attackMoves.ts `resolveMove` and of the `via` PartySpriteView.show hands the weapon
view (bladeHold.ts `holdTableFor`).

A class with an `attackMoves` row (weapon-motion.yaml) plays, for a weapon, the first move whose `families` list its
family; a family in no move plays the row's `fallback` move, and then the weapon is placed by the rows of the row's
`fallbackGroup` whatever its family (`only`), on every frame it shows, the move's and the rest. A listed family keeps
its own table (the fallback group only where the sheet has no table for it).
Before, the check walked `weaponHands.animations` alone (no `mv_` frame is in them) with each family's own group: the
dragoon's knife went behind the helm on the plunge's key 1 (its fallback group is heavy) and the lint said nothing.

The frames judged are the ones the game shows (moveChoreography.ts): the bridge in `mv_<id>_b1` in the class's `rest`
state, then each step's key in the step's own state. Left out: a `hidden` state (nothing is drawn), every step from
the one a weapon's own sprite leaves the hand on (it flies; a fallback has no projectile), and a frame the sheet does
not draw. The off-hand weapon of a `place: dual` move is not judged, and a two-piece weapon (a nunchaku, a flail:
the game draws its sticks, chain and head apart, hero_hw_chain.py) is judged neither on a move's frames nor on the
fallback group's rows: the count reads the whole sprite, which there called five clearly drawn weapons hidden.
"""
from __future__ import annotations

from gen import hero_hw_moves as M


def resolve(row: dict, family: str | None) -> tuple[str, dict, bool]:
    """resolveMove for a weapon of `family`: (move id, move, fallback)."""
    for mid, mv in row["moves"].items():
        if mv["families"] == "any" or family in mv["families"]:
            return mid, mv, False
    return row["fallback"], row["moves"][row["fallback"]], True


def via_of(row: dict | None, family: str | None) -> dict | None:
    """The `via` of a weapon of `family` held by a class with row `row` (None: a class without moves)."""
    return {"group": row["fallbackGroup"], "only": resolve(row, family)[2]} if row else None


def cases(row: dict, family: str | None, poses) -> list[tuple[str, dict]]:
    """[(frame, style)]: the move frames a weapon of `family` shows in a Fight, each once a state."""
    mid, mv, fallback = resolve(row, family)
    shot = None if fallback else mv.get("projectile")
    gone = max(1, min(len(mv["sequence"]), shot["fromStep"])) if shot and shot["sprite"] == M.WEAPON_SPRITE else None
    out = [(f"mv_{mid}_b1", {"overlay": row.get("rest", "shown"), "named": None})]
    for n, step in enumerate(mv["sequence"], 1):
        if gone is None or n < gone:
            out.append((f"mv_{mid}_k{step['key']}", M.step_style(step)))
    have, seen, res = set(poses), set(), []
    for f, style in out:
        k = (f, style["overlay"], style["named"])
        if f in have and style["overlay"] != "hidden" and k not in seen:
            seen.add(k)
            res.append((f, style))
    return res


def listed(row: dict, families: dict[str, str], atlas_weapons: dict, seen_shapes: set) -> list[tuple[str, str]]:
    """[(weapon id, family)]: for each family a move of the row lists, its first weapon the weapon atlas draws
    (`families` order: the Remix gear and the preview weapons too) whose art shape is not in `seen_shapes` yet."""
    out = []
    want = [f for mv in row["moves"].values() if mv["families"] != "any" for f in mv["families"]]
    for fam in dict.fromkeys(want):
        wid = next((w for w, f in families.items() if f == fam and w in atlas_weapons
                    and atlas_weapons[w]["shape"] not in seen_shapes), None)
        if wid:
            seen_shapes.add(atlas_weapons[wid]["shape"])
            out.append((wid, fam))
    return out


def selftest() -> list[str]:
    plain = {"overlay": "shown", "named": None}
    seq = [{"key": 1, "frames": 8}, {"key": 2, "frames": 6, "overlay": "drawn"}, {"key": 3, "frames": 8}]
    row = {"fallback": "cut", "fallbackGroup": "knife", "rest": "shown", "moves": {
        "shoot": {"families": ["bow"], "sequence": seq, "projectile": {"sprite": "arrow", "fromStep": 3}},
        "throw": {"families": ["spear"], "sequence": seq[:1] + [{"key": 2, "frames": 6}, {"key": 3, "frames": 8, "overlay": "hidden"}],
                  "projectile": {"sprite": "weapon", "fromStep": 2}},
        "cut": {"families": ["knife"], "sequence": [{"key": 1, "frames": 8}, {"key": 2, "frames": 6}, {"key": 1, "frames": 4}]}}}
    poses = [f"mv_{m}_{k}" for m in ("shoot", "throw", "cut") for k in ("b1", "k1", "k2", "k3")]
    checks = [
        ("a listed family plays its move with its own group", resolve(row, "bow")[0] == "shoot" and via_of(row, "bow") == {"group": "knife", "only": False}),
        ("an unlisted family plays the fallback by the fallback group", resolve(row, "axe")[0] == "cut" and via_of(row, "axe") == {"group": "knife", "only": True}),
        ("no row, no via", via_of(None, "axe") is None),
        ("each key once a state", cases(row, "axe", poses) == [("mv_cut_b1", plain), ("mv_cut_k1", plain), ("mv_cut_k2", plain)]),
        ("a drawn step keeps its state", ("mv_shoot_k2", {"overlay": "drawn", "named": None}) in cases(row, "bow", poses)
         and len(cases(row, "bow", poses)) == 4),
        ("a thrown weapon is judged until it leaves", [f for f, _ in cases(row, "spear", poses)] == ["mv_throw_b1", "mv_throw_k1"]),
        ("a frame the sheet lacks is left out", cases(row, "axe", ["mv_cut_k2"]) == [("mv_cut_k2", plain)]),
        ("a hidden rest leaves the bridge out", [f for f, _ in cases({**row, "rest": "hidden"}, "axe", poses)] == ["mv_cut_k1", "mv_cut_k2"]),
        ("the listed families' weapons, a shape once", listed(row, {"a": "bow", "b": "bow", "c": "spear", "d": "knife", "e": "axe"},
                                                               {"a": {"shape": 1}, "b": {"shape": 2}, "c": {"shape": 3}, "d": {"shape": 4}}, {1, 4})
         == [("b", "bow"), ("c", "spear")]),
    ]
    return [what for what, ok in checks if not ok]
