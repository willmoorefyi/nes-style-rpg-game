"""The section runner of gen/selftest.py (TS2 follow-up, docs/TEST_SPEED_PLAN_2.md "TS2 follow-up: the selftests").

  python3 -I assets-src/gen/selftest.py [--jobs N] [--only key,...] [--report FILE] [--list] [--anim]

Every section (a top-level test, or one row of `selftest_anim_suite.ANIM_SECTIONS`) runs with its file descriptors
1 and 2 sent to a temp file, so its output (prints, warnings, subprocesses) is one block, printed in the table's
order whatever order the sections finish in. `--jobs 1` runs them in this process one after another, the serial
reference (the old run, plus the capture); `--jobs N` (default min(6, cores - 2)) runs each in a fresh spawned
process of a pool (`max_tasks_per_child=1`, so no section sees another's imports or monkeypatches). A section that
raises is one FAIL with its traceback (the serial run used to stop there); the run exits 1 on any FAIL.

Shared state (read from the code, and checked by a serial run that listed every file written in the worktree, /tmp
and the old scratch folder; each decision is also in docs/TEST_SPEED_PLAN_2.md "TS2 follow-up"):
  - the repo: no section writes into it. Every section that writes, writes under its own
    tempfile.TemporaryDirectory or a temp root it builds (`pre_msr_tree`, the colossus and Gemini sandboxes, the
    fake gen roots), and module paths (GEN.OUT, AP.APPROVED, B.CACHE, the ledgers) are patched in-process, so a
    worker's patches never reach another. The render cache, the ledgers and `approved/` are only read.
  - fixed staging dirs outside the repo: `hero_user.approve` stages in /tmp/class-barbarian/approve/<id> and reads the
    files back, and both `hero_user` and `hero_lance` approve the synthetic id `syn` there, so they are one unit of
    `GROUPS` (one worker, in table order). `monster_user.approve` (/tmp/efH/approve/syn) and `field_user.approve`
    (/tmp/playtest-art/approve/on_grid) are each used by one section only.
  - `build_locks` hashes the approved monster sheets and the party atlases before and after its builds; no section
    writes them, so the hashes cannot move under it.
`--report FILE` writes the per-section results (output with temp paths masked, the FAIL lines, the ok count, the
wall time) as JSON; `--compare A B` diffs two reports without the times (the serial vs parallel proof) and exits 1
on any difference (`selftest_compare.py`).
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

# sections that share a fixed staging dir run as one unit: one worker, one after another, in table order
GROUPS: list[tuple[str, ...]] = [("hero_user", "hero_lance")]
# submitted first (longest first, measured at the TS2 follow-up's serial run); the report order stays the table's
SLOW_FIRST = ("style_lock", "prompts", "build_locks", "monster_hr", "pages", "fixmeasure", "efix", "kneel_ai")

_TMP = re.compile(r"(/private)?(/var/folders/[^\s'\")]+?/T|/tmp)/tmp[\w.-]+")


_REG: dict = {}                   # the warning registry of replayed warnings whose module this process never imported
INNER_ENV = "GEN_SELFTEST_INNER_JOBS"


def _pmap_item(fn, item):
    """One item of `pmap` in a pool process: its output captured, its warnings recorded (replayed by the parent)."""
    import warnings
    sys.stdout.flush()
    sys.stderr.flush()
    saved = os.dup(1), os.dup(2)
    with tempfile.TemporaryFile("w+b") as cap, warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        os.dup2(cap.fileno(), 1)
        os.dup2(cap.fileno(), 2)
        try:
            res = fn(item)
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)
            os.close(saved[0])
            os.close(saved[1])
        cap.seek(0)
        out = cap.read().decode("utf-8", "replace")
    return res, out, [(str(w.message), w.category, w.filename, w.lineno) for w in rec]


def _replay(out: str, recs: list) -> None:
    import warnings
    sys.stdout.write(out)
    sys.stdout.flush()
    for text, cat, filename, lineno in recs:
        mod = next((m for m in list(sys.modules.values()) if getattr(m, "__file__", None) == filename), None)
        reg = mod.__dict__.setdefault("__warningregistry__", {}) if mod else _REG
        warnings.warn_explicit(text, cat, filename, lineno, module=mod.__name__ if mod else None, registry=reg)


def pmap(fn, items: list) -> list:
    """`[fn(x) for x in items]`, over a pool of $GEN_SELFTEST_INNER_JOBS spawned processes when it is over 1 (the
    runner sets it to --jobs for its sections), else in this process. `fn` must be a pure, picklable module function
    (it writes nothing shared); each item's output and warnings are replayed here in item order, so a section's report
    reads as if the calls ran in turn (a warning shown once per place, as in one process)."""
    jobs = int(os.environ.get(INNER_ENV, "1") or 1)
    if jobs <= 1 or len(items) <= 1:
        return [fn(x) for x in items]
    with ProcessPoolExecutor(max_workers=min(jobs, len(items)), mp_context=get_context("spawn")) as ex:
        futs = [ex.submit(_pmap_item, fn, x) for x in items]
        out = []
        for f in futs:
            res, text, recs = f.result()
            _replay(text, recs)
            out.append(res)
    return out


def default_jobs() -> int:
    return max(1, min(6, (os.cpu_count() or 2) - 2))


def run_section(key: str) -> dict:
    """Run one section in this process with fd 1 / 2 captured; returns its result record."""
    from gen import selftest as ST
    fn = dict(ST.sections())[key]
    sys.stdout.flush()
    sys.stderr.flush()
    saved = os.dup(1), os.dup(2)
    before = len(ST.FAILS)
    oks = ST.OKS[0]
    t0 = time.monotonic()
    with tempfile.TemporaryFile("w+b") as cap:
        os.dup2(cap.fileno(), 1)
        os.dup2(cap.fileno(), 2)
        try:
            fn()
        except BaseException as e:   # noqa: BLE001 - a raising section is one FAIL, shown with its traceback
            traceback.print_exc()
            ST.check(False, f"{key}: raised {type(e).__name__}: {e}")
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)
            os.close(saved[0])
            os.close(saved[1])
        cap.seek(0)
        out = cap.read().decode("utf-8", "replace")
    return {"key": key, "secs": round(time.monotonic() - t0, 2), "out": out, "fails": ST.FAILS[before:],
            "oks": ST.OKS[0] - oks}


def run_unit(keys: tuple[str, ...]) -> list[dict]:
    return [run_section(k) for k in keys]


def units(keys: list[str]) -> list[tuple[str, ...]]:
    """The pool's work items: each GROUPS entry (its present keys) once, at its first key, else one key each."""
    out, seen = [], set()
    for k in keys:
        if k in seen:
            continue
        grp = next((tuple(x for x in g if x in keys) for g in GROUPS if k in g), (k,))
        out.append(grp)
        seen.update(grp)
    return out


def _print_block(r: dict) -> None:
    sys.stdout.write(r["out"])
    sys.stdout.flush()


def run(sections: list[tuple[str, object]], jobs: int, report: str | None) -> int:
    keys = [k for k, _ in sections]
    os.environ[INNER_ENV] = str(jobs)          # pmap's pool size in the sections (spawned workers inherit it)
    t0 = time.monotonic()
    results: dict[str, dict] = {}
    if jobs <= 1:
        for k in keys:
            results[k] = run_section(k)
            _print_block(results[k])
    else:
        ctx = get_context("spawn")
        nxt = 0
        work = units(keys)
        with ProcessPoolExecutor(max_workers=jobs, mp_context=ctx, max_tasks_per_child=1) as ex:
            order = sorted(work, key=lambda u: min((SLOW_FIRST.index(k) for k in u if k in SLOW_FIRST),
                                                   default=len(SLOW_FIRST)))
            subs = {u: ex.submit(run_unit, u) for u in order}
            futs = [(u, subs[u]) for u in work]
            for u, fut in futs:
                try:
                    for r in fut.result():
                        results[r["key"]] = r
                except BaseException as e:   # noqa: BLE001 - a dead worker is one FAIL for each of its sections
                    for k in u:
                        results[k] = {"key": k, "secs": 0.0, "out": f"  FAIL {k}: worker died: {e!r}\n",
                                      "fails": [f"{k}: worker died: {e!r}"], "oks": 0}
                while nxt < len(keys) and keys[nxt] in results:
                    _print_block(results[keys[nxt]])
                    nxt += 1
    wall = time.monotonic() - t0
    fails = [f for k in keys for f in results[k]["fails"]]
    total = sum(results[k]["secs"] for k in keys)
    slow = sorted(keys, key=lambda k: -results[k]["secs"])
    print(f"\nsections: {len(keys)} on {jobs} worker{'s' if jobs != 1 else ''}, wall {wall:.0f} s, "
          f"section time {total:.0f} s; slowest: "
          + ", ".join(f"{k} {results[k]['secs']:.0f} s" for k in slow[:8]))
    if report:
        rows = [{**results[k], "out": _TMP.sub("<tmp>", results[k]["out"])} for k in keys]
        with open(report, "w") as f:
            json.dump({"jobs": jobs, "wall": round(wall, 1), "sections": rows}, f, indent=1)
    print(f"\n{'ALL PASSED' if not fails else f'{len(fails)} FAILED'}")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    from gen import selftest as ST
    args = list(argv)
    if args[:1] == ["--compare"]:
        from gen.selftest_compare import compare
        return compare(args[1], args[2])

    def opt(name: str) -> str | None:
        if name in args:
            i = args.index(name)
            val = args[i + 1]
            del args[i:i + 2]
            return val
        return None
    jobs = int(opt("--jobs") or default_jobs())
    only = opt("--only")
    report = opt("--report")
    anim = "--anim" in args
    secs = ST.sections(anim_only=anim)
    if "--list" in args:
        print("\n".join(k for k, _ in secs))
        return 0
    if only:
        want = only.split(",")
        unknown = [k for k in want if k not in dict(secs)]
        if unknown:
            print(f"selftest: unknown section {', '.join(unknown)} (--list names them)", file=sys.stderr)
            return 2
        secs = [s for s in secs if s[0] in want]
    return run(secs, jobs, report)
