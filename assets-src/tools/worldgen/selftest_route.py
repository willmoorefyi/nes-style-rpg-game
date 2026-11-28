"""Pass S1's `approaches` selftest (docs/STEPS_FF1_PLAN.md 5.3.5, checks 1, 3, 4), run by `selftest_gates.py`."""
from __future__ import annotations

import copy

import yaml

from worldgen import gates_ff1


def ff1_case(g, meta, doc, case) -> None:
    """`ff1_legs` fails an enforced leg outside its window and passes it inside."""
    t = yaml.safe_load(gates_ff1.TARGETS.read_text())     # pass S1 (STEPS_FF1_PLAN 3.3): an enforced leg
    leg = next(x for x in t["legs"] if x["id"] == "cornelia-temple")
    leg["enforce"], t["legs"] = True, [leg]
    steps = gates_ff1.ff1_legs(g, meta, doc["transitions"], t)["legs"]["cornelia-temple"]["steps"] or 0
    ok = gates_ff1.ff1_legs(g, meta, doc["transitions"], t)["ok"]   # the composed world: inside its window
    leg["ff1"] = 2 * steps                                          # ... and outside a window twice as long
    r = gates_ff1.ff1_legs(g, meta, doc["transitions"], t)
    case("ff1_legs: an enforced leg outside its window fails, inside it passes", not r["ok"] and ok, f"{r['why'][:1]}")


def approach_cases(g, meta, b, doc, case) -> None:
    """Pass S1 (STEPS_FF1_PLAN 5.3.5): `approaches` passes on the composed world and fails on each mutated record:
    check 1 (a leg's FF1 steps doubled, its window missed), check 3 (the wrong side), check 4 (a barrier that does not
    force the detour: the temple's hollow named for Cornelia - Pravoka)."""
    import dataclasses
    from worldgen import gates_route
    t = yaml.safe_load(gates_ff1.TARGETS.read_text())
    ok = gates_route.approaches(g, meta, b, doc["transitions"], t)["ok"]
    ap = next(a for a in b.approaches if a.leg == "cornelia-pravoka")

    def only(rec, targets=t):
        bb = copy.copy(b)
        bb.approaches = [rec]
        return gates_route.approaches(g, meta, bb, doc["transitions"], targets)
    t2 = copy.deepcopy(t)
    next(x for x in t2["legs"] if x["id"] == ap.leg)["ff1"] = 2 * ap.ff1_steps
    r1 = only(dataclasses.replace(ap, ff1_steps=2 * ap.ff1_steps), t2)
    r3 = only(dataclasses.replace(ap, side="E"))
    r4 = only(dataclasses.replace(ap, barrier=("a1_temple_hollow",)))
    case("approaches: the world passes; a window missed (check 1), the wrong side (check 3) and a barrier that does "
         "not force the detour (check 4) fail", ok and not r1["ok"] and not r3["ok"] and not r4["ok"],
         f"{r1['why'][:1]} {r3['why'][:1]} {r4['why'][:1]}")
