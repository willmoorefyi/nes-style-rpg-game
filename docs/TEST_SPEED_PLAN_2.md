# TS2: test and gate speed-ups, round 2, and the play / verify split (plan and result)

- **Base and branch.** Base is the `mainline` commit in 9d82ecde (qfix landed: the Waterfall guardian as S21's grant, `MAX_STATES`
  3,000,000, the rebuild cache). Branch `tspeed`.
- **What it builds on.** `docs/TEST_SPEED_PLAN.md` (TS: the mutation cache, the parallel mutation suite,
  changed-chunk determinism, the tiers). None of that is redone.
- **The split.** Section 6 is the play / verify split the user asked for on 2026-12-12 and approved the same day, with
  two rulings: `quest --strict` stays in the gate on world, quest or rule changes, and the judgement calls stay as
  drafted. It is implemented in the same batch.
- **Rules (the brief).**
  - No assertion, bound or seed count is weakened.
  - Every cache keys on everything it reads, so a change always runs live.
  - Every proof gives the same result before and after.
  - Decisions are TS2-n.
- **Scratch work.** It stayed in `/tmp/tspeed/` (the probes, profiles and equivalence dumps). None of it is in the
  repository.

## 1. Baseline and result (this machine: 14 cores, 48 GB)

- **How it was measured.** Every figure is `/usr/bin/time -l` wall time and peak RSS, one gate at a time
  (`/tmp/tspeed/measure.sh`), in the `tspeed` worktree.
- **Workers.** "Default" is vitest's own worker count, 13 here. "2 w" is `--maxWorkers=2 --minWorkers=1`.
- **Overlap.** The baseline's `gen/selftest.py` overlapped the start of the after runs by one core.
- **"Same?"** compares the outputs.
  - The quest JSON reports are compared byte for byte (`cmp`).
  - The site solver's stdout is compared with its millisecond timings stripped.
  - The layouts are checked with `git diff --exit-code assets assets-src/maps`.

| Gate | Before (qfix, in 9d82ecde) | After (TS2) | Same? |
|---|---|---|---|
| `tsc` / `vite build` | 6 s, 1.0 GB / 3 s | 7 s / 3 s | |
| `test:fast` cold, default workers | 316 s, **fails**: the 90 s guard on 6 files, 2 `BestiaryScene` timeouts | **215 s** (quiet machine; the final run on the finished branch: 279 s and all 672 files passing, under a load average of 55 from endpoint agents and another session's art checks) | 672 files pass |
| `test:fast` warm, default workers | 297 s, **fails** (same) | **182 s** (final run under that load: 291 s, all passing) | |
| `test:fast`, 2 w | 634 s (file sum 1,179 s) | 310 s (file sum 524 s) | |
| `test:play` (new), default workers | n/a | **21 s**, 431 files, 14,040 tests | |
| `npm run play` (new) | n/a | **135 s** with `quest --strict` (this branch touches `src/progression`); about 80 s without | |
| `npm run quest -- --strict` | 186 s, 4.3 GB | **43 s**, 2.8 GB | JSON identical |
| `--strict --only c --from-reset` | 917 s, 7.0 GB | **159 s**, 6.7 GB | JSON identical |
| `--strict --mutate --jobs 6`, cache miss | 2,767 s, 15.4 GB; pool 2,583 s, 15,404 job-s, slowest job 750 s (G#4 `ert_d_seal`, 5.5 GB) | **1,507 s**, 17.2 GB; pool 1,325 s, 7,788 job-s, slowest 264 s (G#29), 3.3 GB | JSON identical |
| `--strict --mutate`, cache hit | 380 s, 7.0 GB | **161 s**, 3.9 GB | |
| `test:world` | 211 s (a hit) | 895 s (a miss: the code changed; a miss was about 23 min at TS) | |
| `test:full` = `npm test`, default workers | 476 s, **fails** (the guard, `BestiaryScene`) | **320 s, passes**, 674 files, 18,769 tests (world audit 287 s) | |
| `npm run sites` | 33 s | **20 s** | output identical |
| `npm run travel` / `grind-fit --check` | 6 s / 29 s | not re-measured | |
| every layout script, serial | 294 s | **79 s** with `run_layouts.py` (8 jobs) | sources byte-identical |
| `world.py` / one dungeon compile | 7 s / 4 s | unchanged | |
| world compile `build_map.py overworld` | 459 s, 11.5 GB | unchanged | |
| `--check-determinism --changed overworld` / `mode7 --check-determinism` | 5 s / 9 s | unchanged | |
| `--check-determinism overworld` (full) | 937 s, 13.2 GB | unchanged | |
| `gen/selftest.py` | 3,290 s, one core | unchanged | TS2 follow-up (7.2): **638 s** on 6 workers |
| `build_map.py --selftest` | 4 s, **fails** on mainline: "the temple opts in to the contrast check" (`map_selftest.py` 245; `temple-of-fiends.yaml` lost its `contrast` list at classic tranche E) | unchanged (not fixed here, see U1) | TS2 follow-up (7.1): **passes**, 469 s |

What the gates cost now:
- **An agent's handoff.** `npm run play` takes 135 s, against 634 s for `test:fast` at 2 w plus 186 s for `--strict`.
- **An integrator's batch.** It used to be about 90 min (`test:fast`, then the mutate miss and `--from-reset`, then
  `test:full`). It is now `npm run play`, plus the world determinism check when the world changed.
- **The nightly `npm run verify`.** It takes about 1 h 55 min: the test projects with a world miss about 15 min,
  `--strict` 1, `--mutate` 2.7-25, `--from-reset` 3, `grind-fit` 0.5, full determinism 16, mode 7 0.2, layouts 1.5,
  `gen/selftest` 55, `build_map --selftest` 0.1. `gen/selftest.py` is half of it (U2).

## 2. Profiles (what was slow)

- **The verifier** (`--only c` on the real world, 950,128 states; a V8 cpuprofile):
  - `settle` copied the whole flag `Set` on every edge, though most edges add no marker.
  - `stateKey` rebuilt the vehicles key and both bit keys on every edge.
  - `PlaceIndex.component` rebuilt the place signature (a sorted join of the flags and items a map reads) per edge.
  - `stateExits` copied the component's exit list per edge.
  - The curve model's `encounterAt` scanned the world's 34 zones and 5,050 rects for every route cell.
  - `route()` kept its BFS in Maps keyed by strings.
- **YAML.** `yaml` 2.8.3's `parse` takes 1.4 s for the 255 compiled maps (2.4 MB), and the tests parse them again in
  nearly every file, because vitest isolates each file and shares nothing in memory.
  - `sites.test` (31 s), `DebugScenarioField` (28 s) and the Bestiary tests (19 s plus 12 s; they parsed every map
    on enter) were nearly all parsing.
  - That parsing is also why two Bestiary tests timed out at 13 workers.
- **The site solver** (`npm run sites`):
  - `fieldState` was built per state and step.
  - Every ride, slide, gust and sequence probe made a fresh flag `Set`.
  - `mark` scanned the chests linearly per cell.
  - `good()` made spread copies.
- **PNG.** `tests/helpers/pngAlpha.ts` unfiltered byte by byte through a generic predictor. It also decoded the same
  battle atlas again for every pose of every hero-art test: 12 files of about 12 s, nearly all decoding.
- **`ptNpcArt`.** It made one `expect` call per pixel: 20 of its 22 s.
- **The fast tier at default workers.** It failed on mainline. A file's time at 13 workers is about 3x its time at
  2, because the slow files compete for the cores, and six verifier-heavy files crossed the 90 s guard.

## 3. Candidates, ranked by measured saving

| # | Candidate | Saving (measured) | Risk | Changes an assertion? | Done |
|---|---|---|---|---|---|
| TS2-3 | verifier hot paths (no-copy settle, memoised keys and signatures, shared exits, zone grid, array BFS) | mutate miss -1,260 s (-46 %); `--from-reset` -758 s (-83 %); `--strict` -143 s (-77 %); mutate hit -219 s; the verifier test files about -200 s at 2 w | medium: the search's state order and keys must stay exact (checked: every JSON byte-identical, the curve dump identical) | no | yes |
| TS2-7 | play / verify split (section 6) | an agent's handoff from about 820 s to 135 s; the integrator's batch from about 90 min to under 5 min | process: design defects reach `mainline` for up to a day (6.3) | no (every test still runs nightly) | yes (user ruling) |
| TS2-1 | yaml parse cache for tests (keyed on text + `yaml` + V8 versions) | fast-tier file sum about -120 s at 2 w (`sites.test` 31 -> 0.4 s, `DebugScenarioField` 28 -> 0.6, Bestiary 19 -> 1.1); the Bestiary timeouts gone | low: tests only; texts with warnings or errors parse live; options or reviver bypass it | no | yes |
| TS2-5 | `run_layouts.py`: every generator in parallel, `world.py` first | 294 -> 79 s | low: each script is independent and deterministic (checked byte for byte) | no | yes |
| TS2-2 | PNG unfilter per filter type + a per-path memo (size + mtime) returning copies | the hero-art tests about -140 s at 2 w (12.5 -> 0.6 s each) | low | no | yes |
| TS2-6 | `ptNpcArt`: offenders collected, asserted once | 34 -> 1 s | none: every pixel is still checked | no (same predicate, one `expect` per sheet) | yes |
| TS2-4 | site solver memos (field states, flag sets, chest index, push not spread) | `npm run sites` 33 -> 20 s; the site tests about -35 s at 2 w | low (output identical, state counts included) | no | yes |
| U2 | `gen/selftest.py` sections in a process pool | up to about -45 min of the nightly (one core for 55 min) | medium: its sections share caches and write review files; needs per-section timing first | no | no (user) |
| U3 | full determinism's two seeds in parallel | about -7 min of the nightly | high memory: 13.2 GB per compile, 26 GB at once | no | no (user) |
| U4 | `test:verify` with the rebuild cache in `use` (refresh weekly) | about -3 min of the nightly (`siteTexturesCs3` / `-Cs4` / `-Cs2Rebuild` at 100-150 s each live) | low: the cache keys on every file the rebuild reads | no | no (user) |
| U5 | drop `questGraph.test.ts` (it repeats `quest --strict`'s (a)-(c) inside vitest) | about -3 min of the nightly | low: the same proofs run in the `strict` check | moves an assertion | no (user) |
| U6 | `--from-reset` over a worker pool | `--from-reset` is 159 s now | changes the reported state counts: its starts share a growing `known` set | yes (the report) | rejected (TS2-8) |

## 4. Decisions

- **TS2-1, the yaml parse cache (tests only).**
  - Under vitest, `yaml` resolves to `tests/helpers/yamlParseCache.ts` (the `test.alias` of `vite.config.ts`).
  - **Key.** `parse(text)` without options or reviver is keyed by sha256 over `ts2-1`, the `yaml` and V8 versions
    and the text.
  - **Value.** The v8-serialized result, written through a temp file and a rename to
    `<git common dir>/ff-cache/yaml-parse/` (`TF_YAML_CACHE_DIR`), and memoised per worker (256 MB cap).
  - **What bypasses it.** A text whose parse warns or fails parses live every time. `TF_YAML_CACHE=off` turns the
    cache off. The game and the scripts are not touched.
  - Tests: `tests/helpers/yamlParseCache.test.ts`.
- **TS2-2, the PNG reader.**
  - `unfilter(raw, stride, height, bpp)` has one loop per filter type.
  - `readRgbaPng` keeps a per-path memo keyed by file size and mtime, and returns copies so no test can change
    another's pixels.
  - Tests: `tests/helpers/pngAlpha.test.ts`.
- **TS2-3, the verifier.** No result changed; the `--strict`, `--mutate` and `--from-reset` reports are byte-identical
  and the curve dump is identical.
  - **`questStates.ts`.** `bitKey` uses per-namespace Maps; `markOf` and `seenOf` are memoised; `closeMarkersCopy`
    copies a flag set only when a marker would be added.
  - **`questSearch.ts` + `questStateKey.ts`.** `stateKey` memoises each part per object (WeakMaps) and interns
    component ids.
  - **`questPlaces.ts`.** Signatures use `itemsRead`, and a per-search `SignatureMemo` holds them.
  - **`questExits.ts`.** The component's exits are shared, unless a vehicle adds a boarding exit.
  - **`questExplore.ts`.** A per-zones-array Int32 zone grid, with a scan fallback.
  - **`questRoute.ts`.** A queue and parent-array BFS with Int32 visited grids, in the same order as before.
  - **Memory.** The mutate miss's peak RSS rose from 15.4 to 17.2 GB (6 workers); its slowest job's heap fell from
    5.5 to 3.3 GB.
  - **Caches.** The mutation cache fingerprint covers the new files through the code closure, so the first run is a
    miss.
- **TS2-4, the site solver** (`siteGraph.ts` + `siteGraphParts.ts`).
  - A per-graph cache of field states and flag sets, keyed by flag list (`SiteStateCache`).
  - A per-cell chest index.
  - `progressOf` and `withFlags` take fast paths when nothing changes.
  - `push` replaces spread copies.
  - The output is identical, state counts included.
- **TS2-5, `assets-src/tools/layouts/run_layouts.py`.**
  - It runs every script named in a `GENERATED by` header, `world.py` first, then the rest in a thread pool of
    subprocesses (`--jobs`, default min(8, cores - 2)).
  - `--only` filters the scripts and `--list` prints them. It exits 1 if any script fails.
  - It is used by `npm run verify`'s `layouts` check.
- **TS2-6, `ptNpcArt`.** Each sheet's pixels are checked as before. The alpha and 15-bit offenders are collected and
  asserted once per sheet, with their colours in the message.
- **TS2-7, the play / verify split** (section 6; the user's ruling 2026-12-12).
  - `tests/tiers.ts` has `VERIFY_DIRS`, `VERIFY_GROUPS` (each group with its reason) and `HEAVY_TESTS`.
  - `vitest.workspace.ts` has three projects: `play`, `verify` and `world`.
  - The gates are `scripts/play.sh` and `scripts/verify.sh`; the nightly is the tools repo's
    `nightly/nightly-verify.sh` and `nightly-install.sh` (in this repo's `scripts/` until the closeout, 2026-12-13).
  - **The guard.** The 90 s guard now applies to `play` only. It is a speed guard, not an assertion. The verify files
    compete with each other at default workers and run nightly, where no per-file budget applies.
  - **The aliases.** `test:fast` keeps its meaning (play + verify, the old fast set) and `test:full` keeps all three.
- **TS2-8, rejected: `--from-reset` over a pool.** `proofFromReset` runs its starts in turn with a growing `known` set,
  so a pool would change the per-start state counts it reports. It is 159 s now anyway.

## 5. Result

All the safe wins are in (TS2-1 to TS2-7). Every proof gives the same result, and no assertion, bound or seed count
changed. The before and after table is section 1. Left for the user (with saving and risk in section 3):
- **U1.** `build_map.py --selftest` fails on `mainline` (the temple's `contrast` list), so the nightly's `mapsel`
  check is red until it is fixed. Either the temple source gets back a `contrast` entry, or the selftest's real-temple
  case changes. **Done in section 7.**
- **U2.** Parallelise `gen/selftest.py`: up to about 45 min of the nightly. **Done in section 7.**
- **U3.** The full determinism check's two seeds in parallel: about 7 min, at 26 GB.
- **U4.** The nightly's rebuild cache in `use`, refreshed weekly: about 3 min.
- **U5.** Drop `questGraph.test.ts` as a duplicate of `quest --strict`: about 3 min.

## 6. The play / verify split (the user's ruling 2026-12-12; implemented)

The user asked for this on 2026-12-12: "I'd argue 90% of the work I'm doing only needs to ensure the game is playable,
and our 'verify the game works end-to-end' can be moved to a nightly (or similar) job", with a full suite on demand.
They approved it the same day, with two rulings:
1. `quest --strict` runs in the gate when a change touches world or quest data or the rules.
2. The judgement calls stay as drafted ("it doesn't need to be perfect").

### 6.1 The two suites

**`npm run play`** (`scripts/play.sh`) is the per-merge gate, for every agent before a handoff and for the integrator
once per batch. It catches broken play: a crash, a bad id between data files, a missing asset, a map that does not
load or connect, a broken save or load, a scene that throws.
- **What it runs:**
  - `npm run build`;
  - `npm run test:play`, the 431 files of the `play` project;
  - `npm run travel`;
  - `npm run sites`;
  - `npm run quest -- --strict`, when the change since `git merge-base HEAD mainline` (committed, staged, unstaged or
    untracked) touches the quest paths.
- **The quest paths:** `assets-src/maps/`, `assets/maps/`, `assets-src/tools/layouts/`, `assets/data/quest.yaml`,
  `world-anchors.yaml`, `sites.yaml`, `orig-travel.yaml`, `src/progression/` and `src/systems/fieldRules*`.
- **Overrides.** `PLAY_QUEST=always|never` and `PLAY_BASE=<rev>`.
- **Behaviour.** Every step runs, then a summary prints, and the exit is 1 on any failure. Extra arguments go to
  vitest (for example `-- --maxWorkers=2 --minWorkers=1`).
- **Measured:** 135 s with the quest step, about 80 s without.

**`npm run verify`** (`scripts/verify.sh`) is the nightly or on-demand suite. It proves the design properties: the
main quest can be completed and not skipped, the balance bounds, the world-generation geography, the Classic-site
rules, the committed art's pixels, fidelity to the original, and determinism.
- **Checks:**

  | Check | What it runs |
  |---|---|
  | `tests` | `npm run test:verify`: the `verify` and `world` projects, with `REBUILD_CACHE=refresh` |
  | `strict` | `quest --strict` |
  | `mutate` | `quest --strict --mutate --jobs 6` |
  | `reset` | `quest --strict --only c --from-reset` |
  | `grind` | `grind-fit --check docs/steps_orig_base.json` |
  | `detfull` | `build_map.py --check-determinism overworld` |
  | `m7` | `mode7_atlas.py --check-determinism overworld` |
  | `layouts` | `run_layouts.py`, then `git diff --exit-code assets assets-src/maps` |
  | `gensel` | `gen/selftest.py` |
  | `mapsel` | `build_map.py --selftest` |
  | `walk` (only with `--walk`) | `npm run sites:walk`, on its own port 5199 |
- **Options:** `--only <checks>`, `--walk`, `--jobs N`, `--out DIR`.
- **Output:** `$TF_WIP_DIR/verify/<yyyy-mm-dd>T<hhmm>-<sha8>/` (default root `$HOME/personal/terminal-fantasy-wip`):
  - `report.md`: per check its status, wall time, peak RSS and first failure lines, plus the range since the last
    green run;
  - a log per check, and the quest JSON reports;
  - a line appended to `$TF_WIP_DIR/verify/latest.txt`;
  - `last-green`, rewritten after a full green run.
- **Exit status.** 1 on a failure, so `git bisect run scripts/verify.sh --only <check>` works.
- **Time:** about 1 h 55 min (section 1), half of it `gen/selftest.py`.

### 6.2 Every file and gate, classified

The per-file table is `docs/TEST_SPEED_PLAN_2_FILES.md`: all 674 files, with each file's time, its old project, its
suite and why. By group, with the summed file time at 2 workers before and after the speed-ups:

| Directory | Suite | Files | s before (2 w) | s after (2 w) |
|---|---|---|---|---|
| `scenes` | play | 168 | 90 | 51 |
| `data` | play | 68 | 87 | 14 |
| `systems` | play | 68 | 20 | 13 |
| `battle` | play | 37 | 12 | 6 |
| `rendering` | play | 24 | 7 | 6 |
| `ui`, `entities`, `core`, `integration`, `scripts`, the root and co-located tests | play | 64 | 10 | 7 |
| `progression` (world tier) | verify (`world` project) | 2 | 358 | (world) |
| `quest` | verify | 50 | 267 | 170 |
| `progression` | verify | 20 | 184 | 104 |
| `rendering` (hero and monster art) | verify | 29 | 183 | 15 |
| `data` (site rules, world geography, art, the original's tables, balance) | verify | 79 | 142 | 55 |
| `sites` | verify | 38 | 65 | 30 |
| `balance` | verify | 17 | 48 | 21 |
| `scenes` (battle-art geometry, bestiary content), `systems` (debug scenarios), `helpers` (the rebuild cache) | verify | 8 | 64 | 28 |
| **total** | play / verify | 431 (2 new) / 243 | 226 / 1,310 | 97 / 421 |

The rules, in order (`tests/tiers.ts`):
1. **The four whole directories** are verify: `tests/progression/`, `tests/quest/`, `tests/balance/` and
   `tests/sites/`. `npm run sites` stays in play.
2. **The listed files of `VERIFY_GROUPS`** are verify. The groups are:
   - committed hero and monster art pixels;
   - committed sheet properties (palettes, cuts, sizes);
   - Classic-site construction rules;
   - world-generation geography;
   - Fidelity to the original's tables;
   - story and hint content;
   - balance;
   - battle-art geometry;
   - design pins;
   - the rebuild cache.
3. **The heavy files** are the `world` project.
4. **Everything else** is play, so a new file is play unless it is placed.

The gates:

| Gate | Wall | Suite | Why |
|---|---|---|---|
| `npm run build` | 7 s + 3 s | play | type errors, a bundle that does not build |
| `npm run travel` | 6 s | play | a broken compiled map fails it at once |
| `npm run sites` | 20 s | play | a site that cannot be entered or left (the user named it) |
| `npm run quest -- --strict` | 43 s | play when the quest paths changed, else verify | completability proofs (a)-(h) |
| the touched map's compile and its layout diff | 4 s a dungeon | play (agent, after a map edit) | the compiler's reachability and collision checks |
| `--check-determinism --changed overworld`, `mode7 --check-determinism` | 5 s / 9 s | play (after a world edit) | a non-deterministic world compile makes every later diff noise |
| `--mutate` | 161 s hit / 1,507 s miss | verify | the no-skip mutation suite |
| `--from-reset` | 159 s | verify | proof (c) from every reset and sample state |
| `test:verify` (verify + world projects) | about 15 min on a world miss | verify | the design-property tests |
| `--check-determinism overworld` (full) | 937 s | verify | the full two-seed compile |
| every layout script + `git diff` | 79 s | verify | the generators are deterministic |
| `gen/selftest.py`, `build_map.py --selftest` | 3,290 s, 4 s | verify | the art and map pipelines |
| `grind-fit --check` | 29 s | verify | the curve against the base |

The 21 judgement calls, kept as drafted (marked "judgement" in the appendix):
- **Battle-art geometry over every atlas sheet** (`lungeClearance`, `meleeContact`, `enemyTravel`, `tierHTravel`):
  verify. A bad frame looks wrong but does not break a fight.
- **`DebugScenarioField`**: verify. It checks the debug scenarios, not the game.
- **`bestiaryReach`, `bestiaryHabitats`**: verify. They check content; the scene's own tests stay in play.
- **`walkBehind`, `encounterChance`, `deepmineRift`, `bossSpans`, `crystalExits`**: play. Each is collision, an
  encounter roll or a way out.
- **`mode7Atlas`**: verify. A stale atlas draws an old world in flight, but nothing breaks.
- **`overworldZoneCoverage`, `kitSources`, `gearBands`, `actOneBalance`**: verify. They are balance checks.
- **`classicPins`, `dungeonNpcs`, `siteFlagsItems`, `efSizes`, `worldPatchBeacon`**: verify. They are design rules.

### 6.3 What is lost

These kinds of defect now reach `mainline` and stay there until the next nightly, for at most a day of merges:
1. **A soft-lock or skip in the main quest.** Only when the change avoids the quest paths. With them, `quest --strict`
   still runs in `play`.
2. **An uncaught mutation element** (a gate that no longer gates). This was always the integrator's check only; now
   it is caught one night later.
3. **Balance drift** outside a bound: the boss bands, Chaos's win rate, the grind fit.
4. **Art regressions:** a palette off the 15-bit grid, soft alpha, a bad cut, a hero's facing. The game still draws
   something, and `assetCoverage` (play) still catches missing art.
5. **Classic-site design rules** (hints, bypassable bosses, state pairs) and **world geography** (fords, ranges,
   harbours, hikes).
6. **Determinism of the full world compile.** The changed-chunk check stays in play for world edits.
7. **Fidelity to the original's tables:** shops, chests, learn lists.

**Tracing a nightly failure to a commit:**
- Every batch is one fast-forward of `mainline`, so a day is a few first-parent commits.
- `report.md` names the range since `last-green` and the failing checks.
- `git bisect start <sha> <last green>; git bisect run scripts/verify.sh --only <check>` finds the batch. The mutation
  cache keeps the unchanged steps cheap.
- The integrator then reverts or fixes forward within a day.
- So the rule "`mainline` never holds a failing batch" becomes "never a failing `play` batch".

### 6.4 The nightly on this Mac

- **Install.** `terminal-fantasy-tools/nightly/nightly-install.sh install` (the tools repo, since the closeout)
  writes and loads the launchd user agent `dev.terminalfantasy.verify`
  (`~/Library/LaunchAgents/dev.terminalfantasy.verify.plist`).
  - It fires at 02:30, and launchd starts a missed run at the next wake.
  - Its `PATH` is captured at install time (mise's node and python).
  - Logs go to `$TF_WIP_DIR/verify/launchd.*.log`.
- **What it starts.** The tools repo's `nightly/nightly-verify.sh`, which:
  1. Skips on battery (`pmset -g ps`).
  2. Re-executes itself under `caffeinate -i -s`.
  3. Takes a lock, `$TF_WIP_DIR/verify/.nightly.lock.d`, with stale-pid takeover.
  4. Keeps its own worktree, `.claude/worktrees/nightly`, detached at `mainline` (reset and cleaned each night).
  5. Keeps its own `node_modules` (`npm ci` when `package-lock.json` changes).
  6. Exports `TF_WIP_DIR` to `scripts/verify.sh`. (It cloned the main checkout's untracked `assets-src/gen/cache` and
     `gen/refs` until the closeout; everything the gates read is tracked now.)
  7. Skips a `mainline` that is already green.
  8. Runs `scripts/verify.sh`, once more on exit 144 (the Mac slept).
  9. Logs to `nightly.log` and posts a macOS notification: green, or red with the report path.
- **What it never touches:** the main checkout's files, its `node_modules/.vite`, and port 5173. It starts no dev
  server; `--walk` is not used. The mutation pool's own lock keeps it from overlapping an integrator's `--mutate`.
- **Turn it off.** `nightly/nightly-install.sh uninstall` (the tools repo), then
  `git worktree remove .claude/worktrees/nightly` to free the disk.
  - `status` shows whether it is loaded and the last results.
  - `run` starts it now.
  - `nightly/nightly-verify.sh --now` runs it by hand without the power check.

### 6.5 AGENTS.md

- **Quick Reference.**
  - `npm run play` is the handoff check.
  - `npm run verify` is the nightly and on-demand suite.
  - `test:play` and `test:verify` are the projects. `test:fast` and `test:full` stay as aliases.
- **"Test tiers (TST, TS2)".**
  - It has the three projects, the two gates and the new "Who runs what".
  - **The agent's gates.** `npm run play` and the touched tests. A map edit adds its compile and layout diff; a world
    edit adds the changed-chunk determinism check.
  - **The integrator's batch** is (1) merge and re-run the layouts, (2) the world determinism check when the world
    changed, (3) `npm run play`, (4) fast-forward.
  - The nightly, the yaml cache, and the guard on play.
- **The "run `test:fast`" steps** of "How to Add" now say `npm run play`.

## 7. TS2 follow-up: the map selftest fixed, `gen/selftest.py` in a process pool (the user's request 2026-12-12)

"Fix the map self-test failure, and implement the art self-test's sections in parallel" (U1, U2).

### 7.1 The map selftest (U1)

- **The cause.** Classic pass E rewrote `layouts/a1/temple.py` on `ClassicFloor` and dropped pass S1's opt-in
  `contrast: [{W, -, 0.2}, {W, _, 0.2}]`, so `map_selftest.py` 245 ("the temple opts in to the contrast check")
  failed and the check no longer ran on the real temple.
- **The fix, in the layout script (the real source).** `temple.py` passes `CONTRAST` through `write_classic`'s
  `extra`; the generated `temple-of-fiends.yaml` carries it again. The compiled map is unchanged (the check reads the
  source; `git diff --exit-code assets` clean, a second run of the script leaves `assets-src/maps` clean,
  `--check-determinism temple-of-fiends` deterministic).
- **The entries changed: one entry, `W` / `-` at 0.06.** The old entries were tuned for pass S1's shaded slab
  (`in_wall_top` at shade 0.35). On the `fiend_ruin` set, measured at the cell centres (`contrast_pairs`,
  `cell_luma`): the ceiling `W` 0.238 against the floor `-` 0.323 (0.085 apart), against the path `_` (the set's
  ground2) 0.259 (0.025); the selftest's old one-slab list (`temple_wall_top` over `temple_floor`) is 0.007 apart.
  So `W` / `-` at 0.2 would fail the approved set and `W` / `_` cannot tell the set from one texture at any useful
  bound; `W` / `-` at 0.06 still checks the same thing (the playable floor reads apart from its walls) and still
  fails the one-slab list, so the selftest's real-temple case is unchanged. (Other ClassicFloor sets measure
  0.12-0.21 for `W` / `-`: the fiend ruin's ceiling is the closest of them to its floor. Darkening it would be an art
  change for the user's eye, not done here.)
- **Time.** `build_map.py --selftest` now runs to the end: 160 checks, 469 s (it was 4 s because it stopped at the
  failure).

### 7.2 `gen/selftest.py` in a process pool (U2)

- **Sections.** `selftest.sections()`: the 11 top-level tests, then the 54 rows of `gen/selftest_anim_suite.py`
  (the old `test_monster_anim` body as a table; titles, calls, the `pre_msr_tree` wrappers and the order checked
  equal to the old body). `--list` names them, `--only` picks them, `--anim` keeps only the rows.
- **The runner (`gen/selftest_par.py`).** Each section runs with fd 1 and 2 sent to a temp file and is printed in
  table order as soon as the sections before it are done. `--jobs N` (default min(6, cores - 2)): a
  `ProcessPoolExecutor` of spawned workers with `max_tasks_per_child=1` (a fresh process per section, so no import or
  monkeypatch leaks between sections), the longest sections submitted first (`SLOW_FIRST`). `--jobs 1` runs every
  section in one process, one after another: the serial reference. A raising section is one FAIL with its traceback
  (it used to stop the run); exit 1 on any FAIL. Per-section timing: the summary line (wall, section time, the 8
  slowest) and `--report FILE` (output with temp paths masked, FAILs, ok count, seconds). `scripts/verify.sh` passes
  its `--jobs` (6) to `gensel`.
- **Inside the two slowest sections.** The style lock and FW-9's `_approved_keys` spent nearly all their time in
  `field_user.user_check` (531 user-sheet re-imports, 1,029 s; the largest `cs2_textures` 92 s). Both now compute
  those answers first through `selftest_par.pmap` (a pool of `GEN_SELFTEST_INNER_JOBS` = `--jobs` spawned
  processes, in this process with `--jobs 1`) and their loops read them in the same order, so every check and line
  is unchanged. Each item's output is replayed in order and its warnings through the parent's registry (shown once
  per place). `build_locks` runs its two `PYTHONHASHSEED` builds at once (two threads, each a subprocess into its own
  temp dir); the comparison of their outputs is unchanged.
- **What is shared, and the decisions** (read from the code, then a serial run listed every file written under the
  worktree, `/tmp` and `~/temp/ff-game`):

  | Shared thing | Who | Decision |
  |---|---|---|
  | the repo (`approved/`, `gen/cache`, the ledgers, `assets/sprites`) | read by all; no section writes it (no file changed in either run) | parallel |
  | module paths patched in-process (`GEN.OUT`, `AP.APPROVED`, `B.CACHE`, `B.BR_LEDGER`, `MA.APPROVED` ...) | sandboxes, `pre_msr_tree` | parallel: a worker's patches never leave its process |
  | temp dirs (`TemporaryDirectory`, fake gen roots) | most sections | parallel: unique per call |
  | `/tmp/class-barbarian/approve/syn` (`hero_user.approve` stages there and reads the files back) | `hero_user`, `hero_lance` | **one unit** (`GROUPS`): one worker, in table order |
  | `/tmp/efH/approve/syn`, `/tmp/playtest-art/approve/on_grid` | `monster_user`, `field_user` (one each) | parallel |
  | the approved monster sheets and party atlases hashed before and after a build | `build_locks` | parallel: nobody writes them |

- **The proof.** `selftest.py --compare A B` (`gen/selftest_compare.py`): the same sections in the same order, each
  with the same output, FAIL lines and ok count; masked: the ledger rows' wall clock and temp dir names; not compared:
  Python warning lines, listed. The serial run (before the pmap and build_locks changes) against the 6-worker run:
  65 sections, 2,653 ok, 0 FAIL, every other output line equal; one note, `style_lock: Python warnings 3 vs 0`: numpy's
  "divide by zero / overflow / invalid value encountered in matmul" at `monster_sheet_review.py:27`, which a probe
  showed appear in a long-lived process and not in fresh ones for the same 120 MSR sheets with the same answers (the
  macOS Accelerate matmul's spurious FP flags; `msr` shows its three in both runs). Files written: none in the repo
  in either run; the three `/tmp` staging dirs above, byte-identical at the end of both runs.
  The serial reference again on the final code (`--jobs 1`, the re-imports through `pmap` in-process, the two builds
  at once): 2,482 s, equal to both the first serial run (warnings included) and the 6-worker run (the same note).
- **Per section** (serial = `--jobs 1` before the changes, one core; 6 workers = the default on this 14-core machine,
  where each section shares the machine, so its own time grows):

  | Section | Serial | 6 workers |
  |---|---|---|
  | `style_lock` | 963 s | 637 s (its re-imports over its pool) |
  | `prompts` (FW-9) | 894 s | 400 s (the same) |
  | `build_locks` | 603 s | 608 s (two builds at once, under load; 284 s at `--jobs 1`) |
  | `monster_hr` | 143 s | 368 s |
  | `pages` | 104 s | 298 s |
  | `fixmeasure` | 87 s | 188 s |
  | `efix` | 79 s | 211 s |
  | `kneel_ai` | 78 s | 158 s |
  | `match` | 54 s | 64 s |
  | `field_user` | 47 s | 78 s |
  | the other 55 | 321 s | 506 s |
  | **wall** | **3,374 s** (3,290 s at TS2) | **638 s**, 5,121 s CPU, peak RSS 3.7 GB (one process) |

- **Gates.** `npm run play` passes (its `quest --strict` ran: the temple source changed); `npm run verify -- --only
  gensel,mapsel`: green, `gensel` 647 s at 3.7 GB, `mapsel` 502 s at 2.1 GB.
- **The nightly.** About 1 h 55 min -> about 1 h 20 min: `gensel` 55 -> 11 min, `mapsel` 0.1 -> 8 min (it now runs).
- **Not done.** The style lock and FW-9 still re-import the same user sheets twice (in two sections); sharing the
  answers would save about 400 s of CPU but couple two sections, so it is left. `build_locks` (two atlas builds,
  about 600 s under load) is now the floor of the wall time with `style_lock`.

