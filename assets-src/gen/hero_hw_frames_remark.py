"""Pass HW-S fix round 1b (the orchestrator's ruling R21 (ii)): a manifest batch that re-marks a hero_hw.yaml grip row
an earlier, settled batch pinned.

A hero_hw.yaml batch pins its grip rows (`rows`: {cls: {key: {field: value}}}) and every batch's scope is checked
against the recipe as it is NOW (hero_hw_frames_validate.scoped_keys), while a settled batch is never rewritten
(hero_hw_frames_pin). So a pinned row could never be marked again. A later batch that does re-mark one says so:

    "remarked": {"<cls>": {"<key>": {"<field>": <the row's value before this batch>}}}

`rows_at(man, b, recs)` gives batch b the grip rows as they were when it was written: today's rows with the
`remarked` fields of every later batch put back, the latest first. `check(man, recs)` holds each entry to its own
transition, failing closed when it is stale: the batch changes the frame's grip, the row no longer says the value
before, and an earlier batch pins exactly that value (else there was nothing to re-mark).
`recs` = hero_hw.recipes(). First use: batch hw-sword-fix1b-stubs, white_wizard slash_follow `at` (the locked mark
sat on a fragment the stub patch erases).
"""
from __future__ import annotations


def rows_at(man: dict, b: dict, recs: dict):
    """cls -> the class's `grips:` rows as batch b pinned them (scoped_keys' `grip_rows`)."""
    ids = [x.get("id") for x in man["batches"]]
    later = man["batches"][ids.index(b.get("id")) + 1:]

    def grips(cls: str) -> dict | None:
        rows = (recs.get(cls) or {}).get("grips")
        for lb in reversed(later):                      # back in time: the latest re-mark is undone first
            for key, fields in ((lb.get("remarked") or {}).get(cls) or {}).items():
                if rows and isinstance(rows.get(key), dict):
                    rows = {**rows, key: {**rows[key], **fields}}
        return rows
    return grips


def check(man: dict, recs: dict) -> list[str]:
    fails = []
    for i, b in enumerate(man["batches"]):
        for cls, keys in sorted((b.get("remarked") or {}).items()):
            now = rows_at(man, b, recs)(cls) or {}
            for key, fields in sorted(keys.items()):
                tag = f"batch {b['id']} remarked {cls}/{key}"
                r = (b.get("changed") or {}).get(cls, {}).get(key)
                if not r or r.get("pre", "").split(".")[-1] == r["post"].split(".")[-1]:
                    fails.append(f"{tag}: the batch does not change the frame's grip (stale `remarked`)")
                for f, was in sorted(fields.items()):
                    if (now.get(key) or {}).get(f) == was:
                        fails.append(f"{tag}: hero_hw.yaml row {f} is still {was!r} (not re-marked)")
                    if not any(((e.get("rows") or {}).get(cls) or {}).get(key, {}).get(f) == was for e in man["batches"][:i]):
                        fails.append(f"{tag}: no earlier batch pins {f} {was!r} (nothing to re-mark)")
    return fails


def selftest() -> None:
    recs = {"c": {"grips": {"a": {"at": [5, 5], "lock": True}}}}
    man = {"batches": [{"id": "one", "rows": {"c": {"a": {"at": [1, 1], "lock": True}}}},
                       {"id": "two", "remarked": {"c": {"a": {"at": [1, 1]}}},
                        "changed": {"c": {"a": {"pre": "b.f.g1", "post": "b2.f.g2"}}}}]}
    assert rows_at(man, man["batches"][0], recs)("c")["a"] == {"at": [1, 1], "lock": True}, "the row as batch one pinned it"
    assert rows_at(man, man["batches"][1], recs)("c")["a"]["at"] == [5, 5] and not check(man, recs)
    for mut in (lambda m: m["batches"][1]["changed"]["c"]["a"].update(post="b2.f.g1"),      # the grip did not change
                lambda m: m["batches"][1]["remarked"]["c"]["a"].update(at=[5, 5]),          # the row still says it
                lambda m: m["batches"][0]["rows"]["c"]["a"].update(at=[2, 2])):              # nobody pinned that value
        bad = {"batches": [{**b, **{k: {c: {a: dict(v) for a, v in d.items()} for c, d in b[k].items()}
                                    for k in ("rows", "remarked", "changed") if k in b}} for b in man["batches"]]}
        mut(bad)
        assert check(bad, recs), "a stale `remarked` entry passed"
    print("hero_hw_frames_remark selftest: OK")
