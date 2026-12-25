# Steps and encounters to the original (pass S1) — plan, rev 6 (user rulings 2026-11-28)

Status: **Momus OKAY (rev 6 amendment; rev 5 4/5)**; its three minor notes applied. Rev 4 folded in the user's rulings of 2026-11-28 (section 10) and adds the route rules (5.3.5); rev 3 was **Momus OKAY (4/5)** after rev 1 (REJECT, 7 blocking) and rev 2 (REJECT, 1 blocking); every finding fixed, lists at the end; rev 3's two notes applied. The pass S1 branch, re-cut from `mainline` f191ba48 (`class-copynote` in). S1-0 (no game
change) runs on it; S1-1 onward is based on `mainline` after the pass EQ branch lands (the integrator names the commit), and
S1-0's figures are re-measured on that base before S1-1.

The measurement this plan rests on is `~/temp/ff-game/steps/steps_report.md` (phase 1) and its raw data
(`world_pairs.json`, `dungeons.json`, `game_dungeons.json`, `anchors_cmp.json`, `curve.json`,
`curve_by_stage.json`, `grind_estimate.txt`, scripts in `scripts/`). The original's figures were derived in scratch from the
public disassembly and the randomizer's vanilla tables (both named in the bibliography,
`docs/orig-facts/README.md`, the row of `steps_report.md`); only derived numbers (step counts, cell and chest counts, rates,
entrance offsets) enter the repo (3.1). No ROM data, no AI image calls.

## 0. Summary and success criteria

The user's request: travel distance and the random-encounter rate should mirror the NES original (story routes and full
clears: every chest, every cave), and the game must stay balanced. Phase 1 found overworld legs at 0.73x the original's steps
(Cornelia - Temple of Fiends 0.38x), combat dungeons at 0.60x the original's floor area, 0.60x its chests and 0.61-0.64x its
steps, and encounters per step at 1.5-2.8x the original's, so battles per route are about the original's (1.07x overworld, 0.93x / 1.05x
dungeons). This pass makes the steps the original's and the rates the original's, and re-fits the curve so every boss is met at the same
level and gold as today.

Success (all measured by committed tools, section 3):

- **S-1 Travel.** Every leg of table 4.1 and every dungeon figure of table 4.2 within its window.
- **S-2 Rates.** Every map and zone rolls a per-step chance equal to the original's for its kind (table 4.3); the fixed
  countdown is gone.
- **S-3 Balance.** `npm run quest -- --strict` OK; each boss's curve level (and each boss-less stage's end level)
  within its band and within ±0.5 of its base level (`docs/steps_orig_base.json`, 4.4); every stage's start gold within
  ±15 % of the base and (d3), (e), (f) OK; every `grind` >= 1.0 in 0.5 steps, no upper cap (ruled 2026-11-28, D-S12);
  the balance tests re-measured or kept per 5.6.
- **S-4 Gates.** The world-change gates of AGENTS.md in S1-3, every tranche's agent gates, and the integrator gates
  once per merge batch (section 6).

## 1. Decisions (D-S*)

**(user)** marks a decision that needs the user's ruling; S1-0 ends by collecting these rulings (section 10) before
S1-2 or S1-3 starts. The rest are the plan's, open to veto at review.

| Id | Decision |
|---|---|
| D-S1 | The original's encounter mechanics: one independent roll per counted step, battle when `rng() < p`. Data field `encounterChance` (integer 0-255, the chance out of 256) on `MapData` and `EncounterZone`; `encounterRate` ({min, max}) is retired from the data and still read for legacy sources (the frozen `tests/fixtures/passW/overworld.yaml`; maps not yet re-authored) with `p = 1 / mean` exactly (5.1). |
| D-S2 | The original's chances (table 4.3): world on foot and by canoe 10, by ship 3, airship 0; dungeon floors 8; Sky Castle 5F 24; the Temple of the Past fiend floors 9 / 10 / 11 / 12; no battles in the Western Keep (the original's Northwest Castle), towns, castles, Sea Shrine B1, the Chaos floor, Matoya's, the Sage's and the Dwarves' caves; the Waterfall cave and the Giant's tunnel get battles (8). The canoe's mode multiplier goes from 0.5 to 1.0 (the original rolls rivers at the land chance); the ship's sea zones carry 3. **Ruled 2026-11-28**: the Western Keep has no random battles. **Amended 2026-11-30 (PT3 R5, user ruling; docs/PLAYTEST_PT3_PLAN.md item 4)**: the ship's sea zones carry 6, twice the original's 3 (at 3 the Pravoka -> Elfheim voyage of 133 sea steps averaged 1.6 battles and was calm about 1 time in 5; at 6, 3.1 and about 1 in 25); `world_balance.SHIP_CHANCE`, `orig-travel.yaml` `chances.world.ship`, the grind re-fit of the stages with ship steps (S1 decisions log). |
| D-S3 | Travel targets are the original's steps: legs and dungeon story / full-clear routes within 0.85-1.15x the original (±6 steps for a figure of the original under 40); dungeon walkable cells at least 0.8x the original; chests at least the original's count minus max(1, 10 %). No dungeon's cell count shrinks and no chest is removed (the Temple of the Past keeps its 20, the Western Keep its 4): a dungeon whose story is too long (Western Keep 59 against 17-29, Mirage + Sky 397 against 292-394) shortens its story path by re-layout at equal or larger area. **Ruled 2026-11-28**: this replaces act 1's "walks within ±10 % of pass W" promise (`TODAY_WALKS`) and the pass-W act-1 pin comparisons with the original's figures. |
| D-S4 | The world moves to the original's scale and offsets (5.3): `S_STAR` 0.86 -> 1.0; every region spec's Cornelia-relative geometry is scaled by k = 1 / 0.86 about Cornelia (5.3.1); the anchors take the original's real offsets (table 5.3.2) except those ruled otherwise (the NW2 rulings D-NW2-5 for the dwarves and the Ice Cavern; Bahamut / Cardia and Sarda keep their places, ruled 2026-11-28; Lufenia moves to the original's offset, ruled 2026-11-28). Fit band [0.75, 0.95] -> [0.95, 1.05]; `distanceExempt` cornelia-temple removed. |
| D-S5 | **Ruled 2026-11-28 (variant M)**: exploration in the curve model is "each walkable cell of a map once, the first time it is entered" (INT-W2c), except for the maps of the Marsh Cave, the Waterfall cave, the Sea Shrine and Mirage + Sky Castle, whose exploration is their clear tour (3.2: every chest, stair and the goal, per section): `quest.yaml` gets a top-level `exploreTour: [map globs]` read by `questExplore` (the tour's steps x the cell's chance instead of the cell count). S1-1 adds the mechanism with an empty list (neutral); S1-4a (the Marsh Cave), S1-4e (the Waterfall cave, the Sea Shrine) and S1-4f (Mirage + Sky) add their maps when they re-author them. |
| D-S6 | `world_balance.py`'s step-mean factors are retired: `STEP_FACTOR` and `CAP` go; `apply` writes each zone's `encounterChance` (3 for a `modes: [ship]` zone, else 10; the world default 10). The balance levers are `grind` and geometry, plus the ruled fallbacks of 5.5. |
| D-S7 | Saves: a new `SAVE_VERSION` = the base's + 1, appended to `ACCEPTED_VERSIONS`; earlier versions are relocated by 5.7 (world-map party, every parked vehicle, interior cells), after the NW2 revalidation for v4 and the D-NW8 reset for v1-v3 as today. |
| D-S8 | Step time unchanged (walk 200 ms per cell; the original's is 267 ms; ship and airship already match the original's 133 / 67 ms). **Ruled 2026-11-28**: no walk-speed change. |
| D-S9 | Cardia Deep (pass CD, user-approved village) keeps its layout; its warrens roll the dungeon chance 8 (the original's Bahamut cave has no battles; the warrens are this game's own). Exempt from the dungeon windows. |
| D-S10 | No minimum gap after a battle (the original has none; option O-6). |
| D-S11 | The `land` band of `world.py` moves from [26,000, 31,800] to [33,000, 40,000] (scaling the land by k gives about 27,000 x k² = 36,500 cells). **Ruled 2026-11-28**: the land may grow, and classic-style routing (mountains, rivers and other impassable ground forcing detours round landmarks) is added as gated route rules (D-S13, 5.3.5). |
| D-S12 | **Ruled 2026-11-28: no grind cap for now** ("lift all grinding caps for now"). S1-1 removes the 7.0 upper bound from `src/core/schemaValidationQuest.ts`, proof (d)'s `GRIND_RANGE` (`src/progression/questProofsLate.ts`) and `tests/progression/questLate.test.ts` (grind >= 1.0 and the 0.5-step grid stay); no `grindCap` field. The fitter picks whatever each stage needs (S1-0: S6 about 13.5, S10 about 12) and every tranche reports every grind it sets. |
| D-S13 | **Route rules (ruled 2026-11-28)**: every leg of table 4.1 except Melmond - Crescent (exempt, ruled) and each approach of the original named in 5.3.5 is a recorded `Approach` in its region's spec, gated by `world.py`'s `approaches` line and its verifier twin: the shortest path is original-length, enters the site from the original's side (or the game's own side where 5.3.5 records it), and is forced by the named impassable barrier. |

## 2. Baseline (phase 1, at mainline 9b07bab7; re-measured on the base in S1-0)

- Legs and dungeons: tables 4.1 and 4.2 ("today").
- Rates: world default 10-22 (mean 16) with `world_balance.py` factors 0.67-2.25 (zone means 11-36.5;
  `temple_approach` 13, `a1_aldi` 11.5 at sea); canoe x0.5; dungeons 12-22 (ToF, mean 17) to 18-30 (mean 24); Cardia
  warrens 24-36.
- Curve (`curve.json`): 1,272.8 fights to Chaos (route 241.9, exploration 718.2, the rest grind); boss levels in 4.4.
  S20 (Onrac, grind 7.0) has no witness segment today (its walk is charged to neighbouring stages), so its
  grind is inert; S1-0 records which stage each world-map segment is charged to.

## 3. Tools (S1-0; committed, none of the original's data)

### 3.1 `assets/data/orig-travel.yaml` (new)

The targets, with their source line. Shape:

```yaml
source: "derived in scratch from the disassembly and the randomizer's vanilla tables (STEPS_ORIG_PLAN 0; docs/orig-facts/README.md)"
tolerance: {ratio: [0.85, 1.15], shortSteps: 6, shortBelow: 40, cellsMin: 0.8, chestsSlack: {ratio: 0.1, min: 1}}
legs:      # door cell to door cell, BFS in the leg's modes, every patch open (the late state)
  - {id: cornelia-temple, from: cornelia, to: temple, modes: [walking], orig: 65, enforce: false}
dungeons:  # entrance arrival to the boss (story); every chest, stair and the boss (clear)
  - {id: temple_of_fiends, maps: [temple-of-fiends], boss: {map: temple-of-fiends}, orig: {cells: 591, chests: 6, story: 8, clear: 184}, enforce: false}
chances:   # the original's chance x/256 per map kind (table 4.3); kinds per map id
  world: {walking: 10, canoe: 10, ship: 3}
  maps: {temple-of-fiends: 8, western-keep-1f: 0, sky-castle-5f: 24}   # every map with a table, listed
exceptions:      # window exceptions by user ruling
  - {leg: melmond-crescent, ruling: "2026-11-28: the current Melmond - Crescent route is fine", today: 284}
```

`enforce` is flipped to `true` by the tranche that brings an entry into its window (its failing-first commit). Places
are names: `from` / `to` are world entrance names (`world-anchors.yaml` `entrance`), dungeon `maps` are map ids, a boss
is the map's `isBoss` scripted encounter or a named NPC.

### 3.2 `src/progression/travelMeasure.ts` (new, < 250 lines) and `npm run travel`

Pure, reads the compiled maps through the verifier's `QuestWorld`:

- `legSteps(ctx, leg)`: the verifier's `route()` from the origin door's arrival to the target door cell, in the leg's
  modes, in a late state (every stage's grants, the ship parked at the origin's dock spot); returns steps by mode and
  the expected battles (sum over stepped cells of the cell's chance / 256 x the mode multiplier).
- `dungeonFigures(ctx, d)`: per map, the walkable cells reachable from its arrivals (fieldStep rules, every flag and
  item held, `hideIf` NPCs gone); the story route (BFS through the stairs to the boss); the clear tour per section
  (arrival, the open cell of every chest, every stair, the boss) by nearest neighbour then 2-opt on BFS distances,
  deterministic (ties by cell index); expected battles on both.
- `scripts/travel-report.ts` (`npm run travel [-- --json FILE]`): every row of tables 4.1 / 4.2 with the original, today, ratio
  and OK / OUT.

Tests (fast tier, budget < 30 s, measured in S1-0): `tests/progression/origTravel.test.ts` (every `enforce: true`
entry in its window; every map's and zone's chance equals its kind's), and a fixture world
(`tests/fixtures/quest/travel.yaml`: a world leg forced round a rock column and a two-floor site, with hand-computed
steps, cells, chests, story, clear and battle sums). The tour is the same nearest neighbour + 2-opt that measured
The original's figures (phase 1's `tour.py`), so both sides are measured alike; the test checks it within 10 % of the brute-force
optimum on seeded grids. As built in S1-0: `travelMeasure.ts` (legs), `travelDungeon.ts` (dungeons, the tour),
`travelTargets.ts` (the yaml and the rows), `scripts/travel-report.ts`; dungeons are measured on foot (a dungeon's
water is not crossed by the canoe ability).

### 3.3 Python twin for the world source: `worldgen/gates_orig.py`

`world.py` prints a line `orig_legs` (each leg's BFS steps on the source's ground with `gates.with_patches`, the docks
rule) and fails on an enforced leg out of its window, so S1-3 iterates on the specs with `world.py --check` (seconds)
and compiles once. `selftest_gates.py` gets a mutated-fixture case. `tests/data/origLegsAgree.test.ts` checks that
`world.py --json`'s `orig_legs` and `travelMeasure.legSteps` agree within max(6, 5 %) steps on the committed world (they differ
where the compile blocks cells the source ground leaves open, objects with `collide: alpha`, and where the verifier
steps across the seam; measured at S1-0: at most 6 steps, Melmond - Crescent and Melmond - the giant).

### 3.4 The feasibility estimate and the re-fit (`scripts/grind-fit.ts`)

S1-0 commits `scripts/grind-fit.ts` (`npm run grind-fit`; per-stage `grind` solving, 5.5) and its `--estimate` mode.
It runs the curve once with a trace (`curveOf(ctx, { trace })`, `src/progression/questCurveTrace.ts`; the trace only
records, the default call is unchanged) and replays the trace for each grind vector and weighting
(`replayCurve`; `tests/progression/curveReplay.test.ts`: the identity replay equals `curveOf`). `--estimate` weighs
today's walk with these scalings instead of new geometry:

- **World steps**: each witness route cell on `overworld` is weighted by its owner region's factor = Σ the original's steps /
  Σ today's steps over that region's legs in table 4.1 (measured at S1-0 with `legSteps`: a1 1.44, elf 1.49, earth 1.72,
  fire 1.83 (Crescent's two canoe legs; Melmond - Crescent is exempt and its sea zones `ert_sea`, `fir_sea` keep factor
  1.0), water 1.48; ordeal and wind, which have no leg: k = 1.16, the scale change); a cell's region is its zone id's
  prefix (act 1's fields and the map default: a1); airship cells 1.0 (no battles either way).
- **Interior story steps**: each route cell in a dungeon map weighted by its dungeon's story in the original / today's story
  (table 4.2); towns and castles 1.0.
- **Exploration**: each map's explored cells weighted by its dungeon's cells in the original / today's cells (table 4.2; never
  below 1.0, D-S3); towns 1.0.
- **Chances**: table 4.3; the canoe multiplier 1.0.
- **New tables**: a map that gains a table (the Waterfall cave, the Giant's tunnel) counts its explored cells at
  chance 8 (about 1,069 x 8 / 256 = 33 fights for the Waterfall at the original's size); a map that loses its table (the
  Western Keep) counts none. (Phase 1's rough script missed the new tables: its S21 shows no exploration.)
- S3 and S4 have no witness segment today (like S20), so their `grind` is inert; S1-2's re-fit of S3 changes nothing
  unless S1-0 finds a segment charged to it.

Phase 1's rough version (uniform factors 1/0.73, 1/0.61, 1/0.60, no carry-over: `~/temp/ff-game/steps/scripts/
grind_estimate.py`, output `grind_estimate.txt`) needs grind over 7 in S6 (13.2: the Western Keep without battles),
S10 (21.8: the dwarves' voyage at 3/256) and S14 (8.2: the north-sea voyage), and under 1.0 from S15 on (S15 0.59,
S18 0.23, S24 0.72, S27 0.14, S28 0.21, S30 0.21, S31 below 0). S20 is not in the witness (2). The carried fit of 5.5
on `--estimate` replaces these figures in S1-0.

## 4. Targets

### 4.1 Overworld legs (door to door; the original's BFS on its decoded map with the bridge and canal open)

| Leg | Modes | The original | Window | Today |
|---|---|---|---|---|
| cornelia - temple | walk | 65 | 55-75 | 25 |
| cornelia - pravoka | walk | 104 | 88-120 | 83 |
| cornelia - matoya | walk | 83 | 71-95 | 63 |
| pravoka - matoya | walk | 109 | 93-125 | 84 |
| pravoka - elfheim | ship+walk | 156 | 133-179 | 108 |
| elfheim - marsh | walk | 102 | 87-117 | 60 |
| elfheim - keep | walk | 77 | 65-89 | 49 |
| elfheim - dwarf | ship+walk | 155 | 132-178 | 115 |
| dwarf - melmond | ship+walk | 116 | 99-133 | 71 |
| melmond - earth_cave | walk | 67 | 57-77 | 32 |
| melmond - giant_east | walk | 57 | 48-66 | 22 |
| giant_west - sarda | walk | 43 | 37-49 | 44 |
| melmond - crescent | ship+walk | 214 | exempt (ruled 2026-11-28) | 284 |
| crescent - volcano | canoe+walk | 118 | 100-136 | 68 |
| crescent - ice | canoe+ship+walk | 229 | 195-263 | 124 |
| onrac - waterfall | canoe+walk | 59 | 50-68 | 41 |

The act-1 rows are `a1/world_a1_checks.py`'s `ORIG_WALKS` (keys `cornelia south gate -> temple door`, `cornelia south
gate -> pravoka gate`, `cornelia south gate -> matoya door`, `pravoka gate -> matoya door`, measured with the bridge
patch open), replacing `TODAY_WALKS`' bridge-relative keys.

Airship hikes stay governed by the NW2 rules (K 25 floor, U 50 cap); report-only (the original: Ordeals 96, Lufenia 83,
Waterfall 82, Onrac 49, Mirage 25, Caravan 17, Gaia 1, Bahamut 5). O-3 raises the Citadel's hike (1 today).

### 4.2 Dungeons

Story and clear within the window; cells at least the min; chests at least the min (D-S3).

| Dungeon (maps; owning tranche) | Cells: the original (min) / today | Chests: the original (min) / today | Story: the original (window) / today | Clear: the original (window) / today |
|---|---|---|---|---|
| Temple of Fiends (`temple-of-fiends`; S1-2) | 591 (473) / 228 | 6 (5) / 4 | 8 (2-14) / 14 | 184 (156-212) / 70 |
| Matoya's cave (S1-2) | 182 (146) / 91 | 3 (2) / 0 | 22 (16-28) / 11 | 34 (28-40) / 13 |
| Western Keep (`western-keep-1f/2f`; S1-4a) | 511 (409) / 807 | 3 (2) / 4 | 23 (17-29) / 59 | 227 (193-261) / 205 |
| Marsh Cave (b1-b3; S1-4a) | 3,638 (2,910) / 1,197 | 18 (16) / 9 | 165 (140-190) / 103 | 782 (665-899) / 361 |
| Dwarf hall (re-layout; S1-4b) | 465 (372) / 600 | 10 (9) / 0 | 69 (59-79) / 22 | 127 (108-146) / 24 |
| Cavern of Earth to the Vampire (b1-b3; S1-4b) | 1,443 (1,154) / 951 | 16 (14) / 10 | 235 (200-270) / 107 | 752 (639-865) / 313 |
| Cavern of Earth to the Lich (b1-b5; S1-4b) | 2,680 (2,144) / 1,610 | 24 (22) / 16 | 433 (368-498) / 186 | 1,065 (905-1,225) / 483 |
| Giant's tunnel (S1-4b) | 107 (86) / 264 | 4 (3) / 1 | 31 (25-37) / 33 | 66 (56-76) / 46 |
| Sage's cave (re-layout; S1-4b) | 155 (124) / 73 | 0 / 0 | 48 (41-55) / 5 | 48 (41-55) / 9 |
| Gurgu (b1-b5; S1-4c) | 3,502 (2,802) / 1,961 | 37 (33) / 17 | 355 (302-408) / 159 | 1,093 (929-1,257) / 548 |
| Ice Cavern (b1-b3; S1-4c) | 1,271 (1,017) / 1,574 | 16 (14) / 10 | 278 (236-320) / 144 | 443 (377-509) / 430 |
| Citadel of Trials (1f-3f; S1-4d) | 854 (683) / 1,234 | 10 (9) / 10 | 175 (149-201) / 87 | 295 (251-339) / 309 |
| Waterfall cave (S1-4e) | 1,069 (855) / 220 | 6 (5) / 2 | 169 (144-194) / 15 | 172 (146-198) / 86 |
| Sea Shrine (b1-b5; S1-4e) | 4,197 (3,358) / 1,795 | 32 (29) / 14 | 362 (308-416) / 109 | 1,159 (985-1,333) / 519 |
| Mirage + Sky Castle (8 maps; S1-4f) | 5,144 (4,115) / 3,158 | 52 (47) / 23 | 343 (292-394) / 397 | 1,078 (916-1,240) / 967 |
| Temple of the Past (6 maps; S1-4g) | 4,695 (3,756) / 2,836 | 7 / 20 | 559 (475-643) / 461 | 933 (793-1,073) / 781 |

Cardia Deep is exempt (D-S9).

### 4.3 Chances (x/256; mean steps = 256 / chance)

| Where | Chance | Maps / zones |
|---|---|---|
| World, walking and canoe | 10 | every walking / canoe zone and the world default |
| World, ship | 3 | every `modes: [ship]` zone |
| Dungeon floors | 8 | every map with an encounter table, unless below |
| Sky Castle 5F | 24 | `sky-castle-5f` |
| Temple of the Past | 9 / 10 / 11 / 12 / 8 | `past-temple-1` (Lich) / `-2` (Ashen Queen) / `-3` (Drowned Sovereign) / `-4` (Hollow Seraph) / `-5` and any added floor |
| None | 0 | towns, castles, houses, `western-keep-*`, `sea-shrine-b1`, `past-chaos`, `matoya-cave`, `sage-cave`, `dwarf-hall` |
| New tables | 8 | `waterfall-cave` (WATER's `wat_isles` table), `giant-tunnel` (EARTH's `ert_badlands` table) |
| Cardia Deep warrens | 8 | zone `ord_deep_warrens` (D-S9) |

The new tables reuse existing region rosters; no enemy is added.

### 4.4 Balance base (`docs/steps_orig_base.json`, written by S1-0 on the base)

Every stage's curve point (boss level, or end level for a boss-less stage), fights and start gold. Phase 1's boss
levels: Garland 2.71, Pirate 3.60, Piscodemon 8.57, Astos 10.54, Vampire 14.37, Lich 17.07, Ashen Queen 22.03, Evil
Eye 24.59, Dragon Zombie 26.39, Drowned Sovereign 28.90, Hollow Seraph 34.28, Lich 2 35.69.

## 5. Design

### 5.1 Encounter engine (`src/systems/EncounterSystem.ts`)

- State: the map's probability `p0`, `rateMultiplier` (mode x boost), the zones (each with its own probability),
  the step filter and the step-mode resolver as today. The countdown, `resetCounter`, `stepsRemaining` and the W4
  door clamp go. `setRate` is replaced by `setChance(p)`; `restart()` is removed with its callers
  (`ExplorationScene`; `tests/systems/EncounterSystem.test.ts:192`; the spy in `ExplorationReentry.test.ts`).
- Probability of a map or zone: `encounterChance / 256` when present, else `1 / ((min + max) / 2)` of the legacy
  `encounterRate` (exactly the curve's figure today), else no battles. One helper, `encounterProbability(m)` in
  `src/systems/EncounterTable.ts` (or a new `encounterChance.ts`), used by the scene, the verifier and the tests.
- `handleMove`: the table and filter checks as today; then `p = zoneP ?? p0` times the multiplier (capped at 1); if
  `this.rng() < p`, select from the table with the same rng and fire. One draw per counted step, then the table's draws
  on a battle: deterministic for an injected rng.
- `MovementMode.getEncounterRateMultiplier()`: walking 1, canoe 1.0 (set in S1-3 with the world's data, so S1-1 is
  neutral), ship 1, airship 0. Boosts: x0.5 / x2 multiply `p`; Off rolls nothing.
- Tests use a scripted rng (`seq(...values)`): with chance 10, draws `[0.04, 0.03]` miss then fire (10/256 = 0.039);
  seeded suites use `mulberry32`.
- The verifier: `questExplore.encounterAt` returns `{table, p}`; `questCurve` adds `grind x MODE_RATE[mode] x p` per
  route cell and `p` per explored cell; `MODE_RATE.canoe` 0.5 -> 1.0 in S1-3. On the legacy path the curve keeps
  today's expression (`grind * MODE_RATE / mean`, a division, not a reciprocal product), so S1-1's `quest --strict
  --json` is byte-equal to S1-0's; the comparison script also accepts a difference of at most 1e-9 per figure and
  reports it.

### 5.2 Data and pipeline

- Types: `MapData.encounterChance?`, `EncounterZone.encounterChance?` (integer 0-255); `EncounterRate` stays for
  legacy. Validators (`encounterValidation.ts`, `map_checks_encounters.py` `ZONE_KEYS`): integer 0-255, never both
  fields on one map or zone.
- `build_map.py` passes `encounterChance` through. The 39 layout files that write `encounterRate` (`grep -rln
  encounterRate assets-src/tools`) write `encounterChance` through one helper, `layouts/common.py`
  `orig_chance(kind)` (planned under the old token's name) (kinds of table 4.3), in the tranche that owns their maps (S1-2 act-1 interiors, S1-3 the world
  and every town, castle and house map (their 999 rates become `encounterChance: 0`, a data-only recompile of each),
  S1-4a-g their dungeons).
- `world_balance.py` (D-S6) writes zone chances. `world.py`'s `gorges` (E_canoe >= 1.0) and `hikes` (E_hike >= 1.0)
  read the chance: E = steps x 10 / 256 (Cinder 54 -> 2.11, Rime 47 -> 1.84; a hike at d >= 26 -> >= 1.02).
  `canoeGorges.test.ts`, `northHikes.test.ts` re-derive them.

### 5.3 The world (S1-3, one compile)

#### 5.3.1 The transform

Every region spec point is a Cornelia-relative offset in world cells, made absolute by `worldgen/spec.py` `world()`
(cells) and `poly()` (polylines and polygons); only anchor targets go through `target(ref, S_STAR)`.

- The scale is explicit, never a global: `spec.py` keeps `world()` / `poly()` unscaled (act 1, absolute uses) and
  gets `GEOM_K = 1 / 0.86` with `world_k(p)` / `poly_k(pts)` (= `world` / `poly` of `p x GEOM_K`). Every non-act-1
  call site that converts a Cornelia-relative offset switches to the `_k` form, at spec time and at content, compose
  and check time alike. Known content-time callers (Momus rev 2): `world_source.py:30` and `:130` and `world.py:132`
  are act 1 (stay unscaled: objects, `TOMB_END`, `KEEP_RECTS`); `fire/world_fire_nw.py:119` (`PROMONTORY`),
  `:135-136` (`NECK_BOX`), `fire/world_fire_nw_zones.py:67` (`TIP_Y`), `wind/world_nw.py:97` (`SPEC.RING`) and
  `worldgen/owners.py:45` (isle centres) switch to `_k`. `owners.py:30` `CARDIA_NORTH = 60` is a distance in rows north of
  Cornelia (used at `:47` as `y < CORNELIA_NW[1] - CARDIA_NORTH`, today y < 95); it becomes the scaled distance
  `round(60 * GEOM_K)` = 70 (threshold y < 85). `world_specs/ordeal.py` and `wind.py`
  convert absolute cells to relative ones by hand (`CX, CY = 146, 155` / `S.CORNELIA_NW`: `ISLETS`, `MEADOW`); those
  offsets go through `world_k` and are scaled, as intended. S1-3 starts by listing every caller (`grep -rn
  "S\.world(\|S\.poly(\|spec\.world(\|spec\.poly(" assets-src/tools`) with its form (`_k` or unscaled) in the
  commit message.
- S1-3's first commit is the `world_k` / `poly_k` refactor alone, with no data change: with `GEOM_K` forced to 1.0
  the world source is byte-equal to the base's (no call converted twice or missed), checked once in that commit. The
  lasting selftest (`worldgen/selftest_scale.py`, run by `selftest.py`) keeps only the act-1 assertion: with the real
  `GEOM_K` every act-1 cell (pins, objects, `KEEP_RECTS`, `TOMB_END`, spots) equals `world()` of the hand-drawn source
  (act 1 never scaled).
- Radii, widths, band thicknesses and every other length that is not an offset stay (features keep their size; the
  spaces between them grow).
- Explicit cell sets (a `Route`'s `cells`, a `Stamp`'s `cells`, `HOLLOW`, `ICE_NECK`-style cell runs, the gorges'
  route cells) would break into gaps if each cell were scaled. `spec.py` gets `cells_scaled(cells)`: the set's cells
  are scaled, then each 4-neighbour pair of the original set is re-joined by its scaled segment (`worldgen/roads.py`'s
  line rasteriser), so a route stays one connected run. Files touched: `world_specs/{elf,earth,fire,ordeal,water,
  wind}.py`, `world_specs/later_doors.py`, and the region libraries that build cells from offsets (`elf/world_nw.py`,
  `elf/world_nw_road.py`, `elf/world_nw_zones.py`, `earth/world_earth_nw.py`, `earth/world_earth_nw_ground.py`,
  `fire/world_fire_nw.py`, `fire/world_fire_nw_zones.py`, `ordeal/world_ordeal_nw.py`, `water/world_water_nw.py`,
  `water/world_water_nw_zones.py`, `wind/world_nw.py`, `wind/world_nw_objects.py`, and the `*_sites.py` /
  `*_zones.py` libraries where they hold offsets; the exact list is `grep -ln "spec.world\|spec.poly\|world(" assets-src/tools/layouts`
  at S1-3's start, recorded in the commit). `today_doors_data.py` (frozen door offsets from each anchor) is
  anchor-relative and unchanged.
- **The seam**: scaled outlines reach past the seam band (rough extents from the specs at k: FIRE's `SOUTHEAST`
  about x 245-255, WATER's north coast about y -5 to 2). Every continent polygon is clipped to [SEAM_MARGIN + 2,
  W - SEAM_MARGIN - 3] on both axes before shaping, and the clipped coasts of FIRE (east) and WATER (north and west) are
  re-drawn by hand where the clip leaves a straight edge (G-NW1: no straight coast run over 6). The `wrap` gate (every
  edge cell Water, no land within 4) must pass.
- **Land**: about 36,500 cells (D-S11); `land` band per D-S11 or O-7.

#### 5.3.2 Anchors (`assets/data/world-anchors.yaml`)

The original's offsets (from Coneria town's door; the original's map wraps, so the wrapped offsets of the Waterfall and Gaia are
written unwrapped, north of Cornelia). Targets = `CORNELIA_NW + ref` at s 1.0 (±2 window as today).

| Anchor | Ref today | New ref | Change (after the k scale) | Why |
|---|---|---|---|---|
| cornelia | (0, 0) | (0, 0) | - | origin |
| temple | (-20, -36) | (-22, -39) | act-1 redraw | The original (leg 0.38x today) |
| matoya | (-40, -36) | (16, -45) | act-1 redraw | The original: north-east of Cornelia, across the bridge |
| pravoka | (56, -12) | (58, -12) | act-1 redraw | The original |
| dwarf | (-54, -40) | (-54, -40) | keep | ruling D-NW2-5 |
| keep | (-48, 24) | (-49, 24) | within ±3 | The original |
| elfheim | (-16, 48) | (-16, 60) | local move (0, +12) | The original |
| marsh | (-56, 76) | (-50, 74) | local move (+6, -2) | The original |
| melmond | (-72, 4) | (-71, -2) | local move (+1, -6) | The original |
| earth_cave | (-88, 24) | (-87, 25) | within ±3 | The original |
| giant | (-92, 4) | (-110, 12) | local move (-18, +8) | The original (leg 0.39x today) |
| sarda | (-109, 44) | (-109, 44) | keep (QW2; ruled again 2026-11-28) | the giant's local move carries its `extra` west entrance `ert_giant_west` (`earth.py:58`) and the tunnel `Corridor` (-88, 30); the west mouth lands at about (-87, 3) x k + (-18, 8) = (-119, 12), about 33 cells straight from Sarda, so the leg's window 37-49 is met by the cape's coast path (checked by `orig_legs`) |
| crescent | (68, 20) | (67, 56) | local move (-1, +36) | The original (FIRE re-layout: the ring, the lake and the dock move south) |
| volcano | (36, 56) | (36, 43) | local move (0, -13) | The original (the Cinder Gorge is re-routed from the new lake) |
| ice | (79, -55) | (79, -55) | keep | ruling D-NW2-5 (its leg takes the original's steps through the Rime Gorge) |
| desert | (56, 60) | (69, 75) | local move (+13, +15) | The original; kept at (56, 60) it would sit about 11 cells from Crescent's new gate, where the moved ring and lake land. At (69, 75) it lies south of the lake, outside `crescent_ring`, on the southern lands reached on foot from Crescent's dock; the pairs [ice, desert], [desert, citadel], [desert, onrac] are re-checked by proof (g) |
| citadel | (-24, -116) | (-22, -117) | within ±3 | The original |
| bahamut | (20, -80) | (20, -80) | keep (ruled 2026-11-28) | pass CD's isles and Cardia Deep's several underground mouths (the original (-56, -111)) |
| onrac | (-92, -100) | (-90, -106) | local move (+2, -6) | The original |
| waterfall | (-88, -140) | (-98, -133) | local move (-10, +7) | The original (unwrapped) |
| caravan | (-120, -116) | (-123, -113) | within ±3 | The original |
| gaia | (72, -132) | (69, -134) | within ±3 | The original (unwrapped) |
| mirage | (40, -104) | (42, -103) | within ±3 | The original |
| lufenia | (84, -92) | (83, -63) | local move (-1, +29) | The original (ruled 2026-11-28); WIND's east coast, its moor zone and the hike landing `wnd_s_lufenia_airship` move with it (K 25 / U 50 re-checked) |

"Local move" means that after the k scale the site's pins, doors, spots and its immediate ground (town site, the
dock, the landing) are translated by the difference between the new and old refs, and the region's geometry around it
is re-edited until its legs and checks pass. "Within ±3" sites get the same translation of their pins, doors, spots
and site stamp (so the door never leaves its own stamp), without further region edits. The pair bands and `detours`
stay; `distanceExempt` is empty.

#### 5.3.3 Act 1 (`a1/world_a1_pins.py`, hand-edited under review)

`TEMPLATE` is redrawn at the original's offsets with the original's topology: the temple north-west on Cornelia's own land (reachable
without the bridge, as today), the bridge at about (0, -10), the mainland north of the sound with Matoya north-east
and Pravoka east. The promises kept: the bridge the only way off Cornelia's land before `BRIDGE_BUILT`, the tomb only
over the east footbridge, Pravoka's channel, the 2 key-item gates; `ORIG_WALKS` (4.1) replaces `TODAY_WALKS` (D-S3).
Act 1's zones re-cover the new cells (`coverage` line). Act 1 is not scaled but borders scaled regions (FIRE's rock
neck to Pravoka's range, the Aldi basin and its docks, the canal, the walls `W_*`): the redraw is drawn against the
k-scaled neighbours, and its acceptance is `world.py`'s `walls`, `basins`, `barriers`, `docks`, `act1` and `prewalk`
lines passing together with `walks` and `approaches` (5.3.5).

#### 5.3.4 Checks, spots, tests

- Re-run and adjusted only where a constant encodes today's scale: `walks` (ORIG_WALKS), `land` (D-S11), the hike /
  gorge E formulas (5.2); unchanged: `detours`, K / U, `dock_towns` (12), `gorges` M 26 / N 12, the barriers and walls
  (their minimal cuts are re-measured, never weakened).
- Spots move with their pins (tests read spots by name); scenarios use `spot:`.
- `tests/fixtures/passW/` stays frozen. The 10 tests that read it (`tests/quest/a1/a1Pins.test.ts`, `nwA1.ts`,
  `tests/quest/earth/ert_o_world.test.ts`, `tests/quest/fire/fireWorld.test.ts`, `tests/quest/ordeal/ord_o_world.test.ts`,
  `tests/progression/worldAnchors.test.ts`, `questSpots.test.ts`, `tests/data/worldSpots.test.ts`,
  `landmarkArt.test.ts`, `overworldLayout.test.ts`) keep their id and roster comparisons; those that compare cells,
  offsets or walks with pass W compare with `orig-travel.yaml` and the new anchors instead (D-S3). S1-3's commit
  message lists each changed assertion.
- Mutation suite: S1-3 runs `npm run quest -- --strict --mutate` only if it edits a gate-table row or a
  `nonLoadBearing` entry (AGENTS); otherwise the integrator's batch run covers it.

#### 5.3.5 Route rules: the original's approaches (D-S13)

The original lengthens its walks with impassable ground round its landmarks: phase 1's paths of the original run 1.07-4.83 times their
Manhattan distance and touch 10-71 mountain or water cells on the way, where this game's run 1.02-1.25 (except the
north-sea voyage). Each rule below is recorded and gated, so the shortest path is the original-length one.

**The record.** A region spec gets `Approach` records (`worldgen/spec.py`, beside `Gorge`, `Hike`, `Relation`):

```python
Approach(leg="elfheim-marsh", site="elf_marsh", start="elf_elfheim", modes=("walking",),
         side="W", orig_steps=102, orig_detour=2.12, barrier=("elf_marsh_range",),
         about="round the mountains south of Elfland, entering the fens from the west")
```

`start` / `site` are entrance names, `side` the compass side the path's last 8 steps come from, `orig_detour` the original's
steps over Manhattan distance (torus), and `barrier` the names of the spec's ridges, walls, rings, rivers or lakes that
force the detour (impassable in the leg's modes: mountain, rock, water without the canoe; forest is walkable in both
games, so it never counts as a barrier).

**The gate** (`worldgen/gates_route.py`, `world.py` line `approaches`; the verifier twin is `travelMeasure`'s legs plus
`tests/progression/origApproaches.test.ts` on the compiled world):

1. the shortest path in the leg's modes is within the leg's window (table 4.1);
2. report only: its steps over the game's Manhattan distance, beside the original's `orig_detour` (Manhattan depends on where
   the anchors sit, so a leg whose ends are off the original's offsets, such as Crescent - Ice (the Ice Cavern kept by
   D-NW2-5) or the giant's west mouth - Sarda (Sarda kept), cannot match the original's ratio and its window together; the
   window of check 1 is the gate);
3. its last 8 steps come from `side` (the larger of the x and y displacement, as phase 1's `approach.py` measures);
   where a site's position makes the original's side unreachable (S1-3 checks Crescent - Ice and giant west - Sarda first), the
   record's `side` is the game's own, with an `about` note saying why;
4. the barrier is load-bearing: with every cell of the named barriers made passable in the leg's modes (the leg's
   other patches and gates unchanged, so no quest gate opens with it), the shortest path is at most Manhattan + 0.5 x
   (steps - Manhattan), i.e. it removes at least half the detour; a leg whose window's upper end is within 10 % of
   its Manhattan distance (giant west - Sarda today) has no detour to force and takes check 4 as report only;
5. a mutated fixture for each of checks 1, 3 and 4 fails in `selftest_gates.py`.

`detours` (`world-anchors.yaml`, steps <= 2.5 x Euclidean) is superseded for a pair that has an approach rule (Crescent
- Ice is 4.0x Manhattan in the original); the other pairs keep it.

**The rules** (the original's detour and side from phase 1's `approach.py` on the decoded map; the barrier is this game's own
ground, named in the spec):

| Leg | The original's steps | The original's detour (steps / Manhattan) | Side | Barrier to build (own design, the original's idea) | Today (detour, side) |
|---|---|---|---|---|---|
| cornelia - temple | 65 | 1.07 | S | the temple's forest-and-rock hollow, opened to the south | 1.19, S |
| cornelia - pravoka | 104 | 1.49 | W | the bridge and the mainland's hills, Pravoka's range | 1.69, W |
| cornelia - matoya | 83 | 1.36 | S | the ridge east of the north shore; Matoya's cave under its cliff | 1.19, E |
| pravoka - matoya | 109 | 1.45 | S | Pravoka's range, crossed by its saddle | 1.02, E |
| pravoka - elfheim | 156 | 1.07 | N | (sea leg: steps only) | 1.04, N |
| elfheim - marsh | 102 | 2.12 | W | **the mountains south of Elfland**: the fens reached round their west end | 1.03, N |
| elfheim - keep | 77 | 1.12 | S | the keep's moor walled on its east and north | 1.04, E |
| elfheim - dwarf | 155 | 1.50 | E | (ship+walk: steps and side) Mount Duergar's range, the dwarves' door on its east | 1.07, E |
| dwarf - melmond | 116 | 4.83 | S | (ship+walk through the canal: steps and side) | 1.25, E |
| melmond - earth_cave | 67 | 1.56 | W | the badlands' ridge: the cave's mouth faces west | 1.14, N |
| melmond - giant_east | 57 | 1.08 | E | the giant's ridge, its east mouth | 1.57, E |
| giant_west - sarda | 43 | 2.87 | E | the cape's cliffs: Sarda's cave reached round their east side | 1.05, N |
| crescent - volcano | 118 | 2.68 | N | **the volcano's ring**: reached by canoe round it, entering from the north (the Cinder Gorge) | 1.13, E |
| crescent - ice | 229 | 4.02 | S | the Rime Hollow's ring and `ice_neck` (the Rime Gorge) | 1.72, S |
| onrac - waterfall | 59 | 1.69 | S | the river valley's walls: the falls reached up the stream | 1.11, S |

For the sea legs (Pravoka - Elfheim, Elfheim - dwarves, dwarves - Melmond) check 4 is skipped (the ship's
water is not a barrier we shape); checks 1 and 3 hold. The act-1 rules are part of act 1's redraw (5.3.3) and its
acceptance; the rest are part of each region's edits in S1-3. A rule whose barrier would cut a quest gate or a promised
wall (the `walls`, `barriers`, `canoe_gates` lines) is re-designed, never relaxed; a rule that cannot be met is a stop
with its figures (5.5 step 3's form).

### 5.4 Dungeons (S1-2, S1-4a-g)

Each floor is re-authored in its layout script toward table 4.2, in the script's own style (the 2x kits and AR props;
no new art): larger maps (the original's floors are 64x64 maps; a floor may grow to 64x64), more branches and dead ends ending
at the new chests, the original's floor count only where the steps need it (the Temple of the Past may add `past-temple-6` /
`-7`; new ids, nothing retired). New chests hold items already in the game, chosen from the owning stage's `kit` and
the region's drops; no gold chests (gold moves only by battles). Per floor: `props_ar_maps.DRESS` and flame ambients
re-placed (`arProps.test.ts`), `map_checks` pass, each script under 250 lines (a floor splits into two files if it
grows), debug scenarios that start on a dungeon cell updated, region tests that assert literal dungeon cells moved to
entrance names or updated.

The **Temple of Fiends** (S1-2) is first-class. It is hand-written today (`assets-src/maps/temple-of-fiends.yaml`);
S1-2 creates `layouts/a1/temple.py` (writing the source with a `GENERATED by` header, listed in AGENTS' table) and
replaces the YAML with its output: a 64x64-class map with the original's shape in our own words (a long entry hall, Garland
close inside with the princess behind him, four corner rooms through doors, 6 chests); story 2-14, clear 156-212,
cells >= 473; the hour-keeper's `time_gate` to the past, the scripted Garland encounter cells and the princess stay.

### 5.5 Balance re-fit (`scripts/grind-fit.ts`; every tranche, closed in S1-5)

1. Run the curve on the tranche's data. For each stage in witness order, choose the `grind` in {1.0, 1.5, ..., cap}
   (no upper cap, D-S12)
   that puts its point (boss level, or end level) closest to the base level; recompute and continue (earlier stages
   held).
2. The tranche is accepted when, for every stage it owns (section 6) and every stage before them, the point is within
   ±0.5 of the base and the start gold within ±15 %, and `quest --strict` passes for every stage (bands, (d3), (e),
   (f)). Stages after the tranche's own may drift inside their bands; a later stage that leaves its band stops the
   tranche (step 3). S1-3 and S1-5 restore ±0.5 everywhere.
3. **Stop** (report the figures, wait for a ruling) when a stage's best grind leaves it outside ±0.5 (surplus: even
   1.0 is too high, or one 0.5 step jumps across the window; a short stage raises its grind, D-S12), or its gold leaves ±15 %. The
   options, each a deviation from the original or a ruling, chosen per stage by the user:
   - short: the grind rises as far as needed (D-S12: no cap), so no short stop remains; (a) the Western Keep keeping
     battles and (b) the voyages keeping a chance above 3 are ruled out (fidelity to the original);
   - surplus: (e) a dungeon chance below 8 for the named maps; (f) variant B exploration (the clear tour, D-S5) for
     the named maps;
   - either: (d) a band and base shift for the bosses after the gap (the user accepts the new level).

S1-0 runs the procedure on `--estimate` (3.4), on both variants, before any data change, and stops there with the
carried figures if any stage would need a ruling: for each short stage the cap it needs and the extra fights over
today's (grind x route fights), reported with every grind (D-S12).

### 5.6 Balance tests

Measured bounds are re-measured under per-step rolls and the new chances (each bound 3 points from its new value,
rounds 2, the value in the test name): `tests/balance/zones.test.ts` (trip battles on the real EncounterSystem),
`questCurve.test.ts` (seeded replays: bands, Chaos's door [38, 41], wipes per stage), `fieldPacing.test.ts` and its
`fieldCampaign.ts` (battle-count campaign), `economy.test.ts`, `garland.test.ts`, `chaos.test.ts` (no field data:
re-run only), the curve-pinning tests (`tests/progression/questCurve*`, `questLate`). Bounds that encode a user ruling
are kept, not re-measured (FB-1's act-1 gold, passes R and U's temple-trip targets, U-3's Chaos figures); a ruled bound
that fails stops the tranche for a ruling.

### 5.7 Saves (S1-3)

`SAVE_VERSION` = base + 1 (`STEPS_SAVE_VERSION`), appended to `ACCEPTED_VERSIONS`. A save of an earlier version runs,
after the existing v1-v3 reset and v4 revalidation, the pure `revalidateSteps` (`src/systems/worldSteps.ts`, host
`src/scenes/save/loadRevalidate.ts`):

- **Data**: `assets/data/pre-s1-sites.yaml` (as `retiredMaps` keeps its data, a YAML table, not TS data): every world
  entrance's pre-S1 door cell, every pre-S1 dock and landing spot, written by S1-3 from the base's compiled overworld.
- **Party on the world map**: its cell maps to the nearest pre-S1 entrance (torus distance); the party is placed at
  that entrance's new arrival cell, on foot.
- **Party inside a map**: kept if its cell is in the map's reachable set from `arrival` under the save's own flags and
  items (fieldStep; closed gates, present NPCs and the cells of scripted encounters whose flag is unset block), else
  moved to `arrival`.
- **Parked vehicles (both cases)**: the ship goes to the new dock with the same id as the pre-S1 dock nearest its old
  cell, if that dock is in a basin the party can reach (NW2's way-out search from the party's map, then the component
  rule); else the NW2 rule (the dock of the party's component, else `resetVehicles`). The airship goes to the new
  landing nearest the new position of the pre-S1 site nearest its old cell (BFS in the party's component, else
  `a1_s_airship`). A spawned canoe, if any, is dropped (the canoe item is an ability).
- **Messages**: "The world has changed." once, as NW2.

Tests: `tests/systems/worldSteps.test.ts` (world-map party near 4 sites; interior kept / moved / behind an unfought
boss moved; ship by dock id, by component, by reset; airship to landing, to `a1_s_airship`; a v4 save through both
passes; `ACCEPTED_VERSIONS`), `tests/scenes/loadRevalidate.test.ts` extended; the integrator's `--from-reset` gets two
relocated pre-S1 saves (world map, re-authored dungeon) in `questResetNw2.ts`'s list.

## 6. Tranches (each passes its own gates; failing-first tests in its first commit)

Agent gates for every tranche (AGENTS): `npm run build`, `npm run test:fast`, the touched tests (`npx vitest run
<paths>`), and after world or quest data / `src/progression/**` / field-rule changes `npm run quest -- --strict`; every
changed map's layout script re-run twice with `git diff --exit-code assets-src/maps` clean, its compile, and
`build_map.py --check-determinism <id>` for each changed map. `--mutate` only when the tranche edits a gate-table row
or `nonLoadBearing`. `--from-reset`, `test:full` and the full world determinism check are the integrator's.

| Tranche | Content | Owns stages | Failing-first test |
|---|---|---|---|
| **S1-0** Tools, base, feasibility | 3.1-3.4; `docs/steps_orig_base.json`; the feasibility fit (5.5) on `--estimate`, its table appended here; ends by collecting the rulings of section 10 | - | `origTravel.test.ts` fixture cases; `selftest_gates.py` orig case |
| **S1-1** Encounter engine | 5.1; 5.2 types, validators, compiler pass-through; the grind cap removed (D-S12); the `exploreTour` mechanism, empty (D-S5: its type in `src/types/quest.ts`, its schema in `schemaValidationQuest.ts`, a list of map globs each matching a map); no data change | - | `EncounterSystem.test.ts` per-step cases; the countdown-coupled assertions (about 54 lines: `stepsRemaining`, `setRate`, `restart`) rewritten; gate: `quest --strict --json` byte-equal to S1-0's |
| **S1-2** Act-1 interiors | Temple of Fiends (`layouts/a1/temple.py`), Matoya's cave; chances 8 / 0 | S0, S3 | both dungeons' `enforce: true` |
| **S1-3** The world (one compile) | 5.3 (transform, anchors, act 1, checks, the route rules 5.3.5), world and town chances, canoe 1.0, `world_balance` retired, saves 5.7, every leg of 4.1 enforced; grind re-fit of every stage to ±0.5 | S0-S31 (route) | `orig_legs`, `approaches` and `walks` enforced (fail on the base world); `origApproaches.test.ts`; `worldSteps.test.ts`; `origLegsAgree.test.ts` |
| **S1-4a** ELF | Western Keep (chance 0, story shortened at equal area), Marsh Cave B1-B3 (its maps into `exploreTour`) | S5, S6 | their `enforce` |
| **S1-4b** EARTH | Cavern of Earth B1-B5, Giant's tunnel (+ table), Sage's cave (re-layout), Dwarf hall (re-layout, chests) | S10, S11, S12, S13 | idem |
| **S1-4c** FIRE | Gurgu B1-B5, Ice Cavern B1-B3 | S15, S16 | idem |
| **S1-4d** ORDEAL | Citadel 1F-3F; Cardia warrens chance 8 | S18, S19 | idem |
| **S1-4e** WATER | Waterfall cave (+ table), Sea Shrine B1-B5 (both into `exploreTour`) | S21, S24 | idem |
| **S1-4f** WIND | Mirage 1F-3F, Sky Castle 1F-5F (5F 24; the story path shortened, the clear grown; all into `exploreTour`) | S27, S28 | idem |
| **S1-4g** PAST | Temple of the Past (9-12, 8; floors added if the steps need them) | S30 | idem |
| **S1-5** Close-out | the cumulative re-fit (5.5) on the merged data; balance tests 5.6; AGENTS.md (encounters, the world scale, `orig-travel.yaml`, `npm run travel`, the temple script), `docs/PROGRESS.md` | all (±0.5 everywhere) | every entry `enforce: true` |

S1-3's world gates, in order: `world.py --check` iterations until every line passes, then `python3 -I
assets-src/tools/layouts/world.py`, the one compile `build_map.py overworld` (under its lock, nothing else heavy
running), `build_map.py --check-determinism --changed overworld`, `mode7_atlas.py --check-determinism overworld`, a
second `world.py` run with `git diff --exit-code assets-src/maps`, `quest --strict` (and `--mutate` if a gate row or
`nonLoadBearing` changed). No scratch compile: if the compile or a post-compile gate fails, the fix is made in the
specs and the compile is repeated (each repeat recorded in the result; the budget is 3).

Order: S1-0, S1-1, S1-2, S1-3, then S1-4a-g (independent worktrees; each re-fits only its own stages, which are
disjoint, so their `quest.yaml` `grind` edits touch disjoint lines), then S1-5. S1-4 tranches never re-fit a later
stage (5.5 step 2); S1-5 does. The integrator merges each as a batch (or neighbours together) with the integrator gates
(TS 7.1): the changed-chunk and Mode 7 determinism checks after S1-3, `quest --strict --mutate --jobs 6`, `--only c
--from-reset`, `test:full`.

## 7. Risks

| Id | Risk | Mitigation |
|---|---|---|
| R1 | The balance cannot reach ±0.5 within grind >= 1.0 (phase 1 estimate: S6, S10, S14 short; S15+ surplus) | S1-0's carried feasibility fit on `--estimate` before any data change; the stop-and-rule options 5.5 (a)-(f) |
| R2 | Act 1's redraw breaks play-tested act-1 content (scripted battles, spots, cutscene warps, the bridge cutscene) | names not cells everywhere (AGENTS rule); act-1 suites (`tests/quest/a1/`, the peninsula tests) in S1-3's touched tests; a browser walk of the act-1 previews (`act1_overworld`, the `r_*` field starts) with `?mute=1` |
| R3 | The world compile fails late (determinism, seam, land band, art coverage, G-NW1 on clipped coasts) | `world.py --check` and `orig_legs` first; the compile budget of 3 (section 6) |
| R4 | The countdown-coupled assertions and seeded suites change numbers | S1-1 rewrites them with scripted rngs; seeded bounds re-measured or kept (5.6) |
| R5 | Per-step rolls feel streakier than the countdown (D-S10) | The original's behaviour; the Encounters boost stays; O-6 if the user's play-test asks |
| R6 | Saves land in the wrong place or with a stranded vehicle | 5.7's pure function and its tests; the integrator's `--from-reset` relocated saves |
| R7 | Bigger dungeons exceed file ceilings or break prop dressing (`arProps`, art coverage) | split floors per file; DRESS re-placed in the same tranche |
| R8 | Extra chests shift the economy (price walls (f), (d3)) | no gold chests; S-3's gold check per tranche |
| R9 | The pass EQ branch and `class-copynote` change chest items and classes | S1-0 re-measures on the merged base; S1-4* rebase before re-authoring |
| R10 | Melmond - Crescent cannot shorten without breaking the NW2 basins or gorges | resolved: exempt by the 2026-11-28 ruling (`orig-travel.yaml` `exceptions`) |
| R11 | Memory and time: the world compile (about 6 min, 15 GB), `--mutate` (about 16 min, 11.6 GB), and S1-3's `--check-determinism --changed`, which falls back to the full check because every chunk is repainted (about 7 min, 13 GB; AGENTS allows the fallback) | one at a time under their locks |
| R12 | The k scale moves FIRE's east coast and WATER's north coast into the seam band | the clip and the hand re-draw (5.3.1); the `wrap` gate |

## 8. Verification per success criterion

- S-1: `npm run travel` all rows OK; `origTravel.test.ts` with every entry `enforce: true`; `world.py`'s `orig_legs`.
- S-2: `origTravel.test.ts`'s chance section; `EncounterSystem.test.ts`.
- S-3: `npm run quest -- --strict`; `scripts/grind-fit.ts --check` (every point within ±0.5 of
  `docs/steps_orig_base.json`, gold within ±15 %); `tests/balance/**`.
- S-4: the gates of section 6.

## 9. Options for the user (not in the default scope)

| Id | Option | Cost |
|---|---|---|
| O-3 | The Citadel's hike to the original's length (96) | removes NW2's stamped meadow; S18's walk |
| O-6 | A minimum gap of N steps after a battle | a deviation from the original; one constant in EncounterSystem |

## 10. Rulings (user, 2026-11-28)

1. D-S3: yes, the original's figures replace act 1's pass-W walk promise and the pass-W pin comparisons.
2. D-S2: yes, the Western Keep has no random battles; D-S12: the grind cap is lifted (2026-11-28, "lift all grinding caps for now"); D-S5: variant M
   ("yes count it").
3. D-S8: no walk-speed change (200 ms kept).
4. D-S11: yes, the land may grow (about 36,500 cells); and D-S13, classic-style routing round landmarks as gated rules
   (5.3.5).
5. Bahamut / Cardia stays; Lufenia moves to the original's position; Sarda keeps his cave; Melmond - Crescent stays at 1.33x
   (exempt).
6. Still open: O-3 (the Citadel's hike), O-6 (a minimum gap), and any stop of S1-0's feasibility fit.

## Momus rev 1 fixes

1. The world transform (5.3.1): spec points scaled through `world()` / `poly()`, explicit cell sets re-joined, files
   named, the seam clip, the land figure and band (D-S11).
2. The anchor table (5.3.2): one row per anchor with old, new, change and reason; the wrap cases; the giant / Sarda pair.
3. The feasibility method (3.4): the scalings per world region, dungeon story and exploration; the phase-1 script and
   output committed to the report folder; S20 noted (2).
4. The surplus case (5.5): the stop in both directions and on gold, the 0.5-step jump, the surplus options (e), (f).
5. Saves (5.7): parked vehicles relocated for both cases, connectivity under the save's own state, `ACCEPTED_VERSIONS`,
   the site table as YAML.
6. Tranche ownership (section 6): the stage lists from `quest.yaml` (S1-4e owns S21 and S24; S20 and S22 are
   world-only, re-fitted in S1-3 and S1-5), the letters a-g, later stages only in S1-5.
7. Gates (section 6): `--mutate` conditional, `--from-reset` the integrator's, no scratch compile (a budget of 3).

Notes also taken: the exact legacy probability (5.1), the temple script (5.4), `ORIG_WALKS` keys (4.1), the Dwarf hall
and the Sage's cave re-layouts and the Western Keep's shortened story (4.2, D-S3), the rulings gated at S1-0's end
(10), `economy.test.ts` and ruled bounds (5.6), the TS / Python leg agreement test (3.3), end levels for boss-less
stages (4.4), the Waterfall's unwrapped offset (5.3.2).

## Momus rev 2 fixes

- B1 (the scale mechanism, 5.3.1): explicit `world_k` / `poly_k` instead of a global region switch; the content-time
  callers named with their form; `CARDIA_NORTH` re-derived; `selftest_scale.py` (k = 1 byte-equality, act 1 never
  scaled).
- Notes: the legacy curve keeps its division (5.1); `restart()`'s callers corrected; the airship desert moves to the original's
  offset by default with its pairs re-checked (5.3.2; O-8 is Lufenia only); "within ±3" sites translate their stamp;
  act 1's redraw accepted by the neighbour checks (5.3.3); the giant's west entrance and corridor move with it; the
  estimate counts new tables and notes the inert S3 / S4 (3.4); the full determinism fallback in R11; a later stage
  leaving its band stops the tranche (5.5).

## Rev 4 (user rulings 2026-11-28)

D-S2, D-S3, D-S8, D-S11 ruled; D-S12 (grind cap raise for short stages) and D-S13 with section 5.3.5 (route rules) new;
the anchor table updated (Lufenia moves; Bahamut and Sarda ruled to stay); Melmond - Crescent exempt; options O-1, O-2,
O-4, O-5, O-7, O-8 resolved and removed; the branch re-cut from f191ba48.

## Momus rev 4 fixes

- B1: the raised cap is a per-stage `grindCap` with a `grindCapRuling`, changed in the validator, proof (d) and
  `questLate.test.ts` by S1-1; the caps are confirmed once by the user with their cost from S1-0's fit; S-3 reads
  [1.0, cap].
- B2: route rule check 2 is report-only (the window of check 1 gates); check 3's side may be the game's own where the original's
  is unreachable, noted per record.
- Notes: R10 points to the ruled exception; check 4 keeps the leg's other gates; act 1's acceptance includes
  `approaches`; S1-0 reports each cap's extra fights.

## S1-0 result: the feasibility fit (2026-11-28, base f191ba48; re-measured on a192fe00 after the pass EQ branch)

`npm run grind-fit -- --base docs/steps_orig_base.json` wrote the base (32 points). `npm run grind-fit -- --estimate
--variant A|B|M` gave (full tables: `docs/steps_orig_feasibility.md`):

- **Variant A** (exploration every cell, D-S5's default): the short stages fit with raised caps (S6 6.5, S10 12), but
  the original-size dungeons over-level the party from the Marsh Cave on even at grind 1.0: S5 +1.10, S21 +1.45, S24 +0.86,
  S28 +3.14, S30 +3.52 levels over the base, and start gold up to +39 % (S5, S6) and +24 % (S29, S30). Not feasible
  without a surplus ruling.
- **Variant B** (exploration = the clear tour everywhere): every banded stage within ±0.5 and gold within ±10 %, with
  caps S6 13.5, S10 11.5, S14 7.5 and S30 11.5 (S30: +178 fights over today's model).
- **Variant M** (B for the Marsh Cave, the Waterfall cave, the Sea Shrine and Mirage + Sky; A elsewhere): every banded
  stage within ±0.5 (largest +0.45 at the Ashen Queen) and every start gold within ±10 %; grinds stay in [1.0, 7.0]
  except **S6 13.5** (the Western Keep without battles: 5.4 route fights x 13.5 = 73 fights on Elfland's moor before
  Astos, 4 more than today's model's 69 with the keep) and **S10 12** (the dwarves' voyage at 3/256: 30 fights, 20
  fewer than today's model's 50). S14 lands at 7.0, the cap. S31 (optional, no band) ends 1.5 levels under its base,
  reported only.

Re-measured on mainline a192fe00 (the pass EQ branch merged): `npm run travel` unchanged (80 rows, 17 in window); the base's
levels unchanged, start gold 10,000 G lower from S19 on (one price of the equipment overhaul); every variant's fit
table unchanged (same grinds, levels, gold deltas within rounding).

This is 5.5 step 3's stop: it needs the user's rulings on (1) the caps S6 13.5 and S10 12 (D-S12), and (2) variant
B exploration for the four named dungeons (option (f)). The estimate's scalings are uniform per region and dungeon;
S1-3 and S1-4 re-fit on the real geometry.

## Rev 6 (user rulings 2026-11-28, after S1-0)

"1. lift all grinding caps for now. 2. yes count it." D-S12 becomes no cap (the `grindCap` / `grindCapRuling`
machinery of rev 5 is dropped: S1-1 removes the 7.0 bound instead); D-S5 becomes variant M (`exploreTour` in
`quest.yaml`, filled by S1-4a / S1-4e / S1-4f). 5.5 step 3's short branch no longer stops; the surplus branch and the
gold check still do.

## S1-3 implementation note (found while starting S1-3; re-check 5.3.1 with Momus before the refactor commit)

The region specs (`world_specs/*.py`) do not call `S.world` / `S.poly` themselves: their records keep Cornelia-relative
offsets, and the worldgen modules convert them (`worldgen/compose.py:27,44,54`, `climate.py:37`, `gorges.py:58`,
`owners.py:45`, `relief.py:30,33,40`, `shape.py:51,75,78,80,85,94,109,117,124,127`, `stamps.py:47,92,98,101`), next to
the content-time callers 5.3.1 lists. Two ways to apply k: (1) the `_k` forms at those worldgen call sites, which need
each record's region (the merged `bundle` lists carry it only on `Continent.region`), or (2) one transform at
`world_specs.load()` that scales the offset fields of every non-act-1 `RegionSpec` (polygons, `owner_line`, ridge /
barrier / wall / sea-line points, pass / cone / dock `at` and `toward`, disc / lake / isle centres, inland-sea
polygons, `routes`, climate-hint points, corridor and road points; never radii, widths, spot `offset`s (site-relative)
or `sites` (absolute, from `target(ref)`)), plus the content-time `_k` callers. (2) keeps worldgen unchanged and is the
recommended form; its k = 1 byte-equality commit stays as 5.3.1 says.

### The note after Momus' review (REJECT, 4 blocking; fixed)

Option (2) as built (`layouts/world_specs/scale.py`, called by `world_specs.load()`):

1. `common.sites`' `extra` sites (EARTH's `ert_giant_west`, ORDEAL's `ord_meadow` and the five islets, which centre
   their `isle_sites` islets) are Cornelia-relative offsets: converted with `spec.world_k`, so they scale. Anchored
   sites (`target(ref)`) are absolute and never scaled again.
2. `RegionSpec.canal` (relative rows and x range) is translated by its centre's scaled offset, its size kept (a
   feature keeps its size, 5.3.1); `Relation.value` scales for `north_of` / `min_dist` (distances between sites),
   not for `bearing` (degrees).
3. Literal world cells in non-act-1 content modules (inventory: `grep -nE "\([0-9]{2,3}, [0-9]{2,3}\)"` over the
   region `world_*.py` libraries): `wind/world_nw.py` `PAN` (196, 53) and `wind/world_nw_objects.py` `CAIRN` (224, 51)
   become Cornelia-relative offsets through `world_k`; `elf/world_sites.py` and `wind/world_sites.py` hold pass W's
   cells, read only as differences (site-relative), unchanged. The other content-time callers (`PROMONTORY`,
   `NECK_BOX`, `TIP_Y`, `SPEC.RING`) use `world_k` / `poly_k`; `owners.py`'s isle centres come from the already-scaled
   bundle (plain `S.poly`, not `_k`), its `CARDIA_NORTH` becomes `round(60 x GEOM_K)`.
4. The proof is not only k = 1 byte-equality. `worldgen/selftest_scale.py` (run by `selftest.py`): (a) every field of
   every record type is classified in `scale.FIELDS` (an unclassified field or RegionSpec field fails, at the
   transform too); (b) a synthetic spec holding every scaled field, and the real specs through `load()`, at k = 2:
   every offset exactly doubled, every other field unchanged, act 1 identical; (c) the grep gate: every plain
   `S.world(` / `S.poly(` outside act 1's modules is in an allowlist (the generator reading scaled records, act-1
   pins), the rest of the region modules use `_k`; (d) act 1 never scaled at the real `GEOM_K`.

`Route` / `Stamp` / `Pin` have no spec producers (the spec's `routes` are polylines, rasterised after the transform),
so `cells_scaled` is not needed; gorge indices count from the route's ends and survive. WIND's `_unwarp` vertices and
the seam spot offsets (`fir_s_seam_e`, `wat_s_seam_nw`, `wnd_s_seam_landing`) drift with the scale and are re-placed
in the seam work.

## S1-3 result (2026-11-28, on 69a0f84e)

**The scale.** `GEOM_K` = 1 / 0.86 and `S_STAR` 1.0 (`world_specs/scale.py`, the k = 1 refactor 69a0f84e proven
byte-identical first); continents clamped off the seam; `world-anchors.yaml` at the original's refs (Lufenia moved; dwarf, ice,
Sarda, Bahamut kept), fit band [0.95, 1.05], `distanceExempt` empty; proof (g) s* = 1.005. Land 33,126 in the new band
[33,000, 40,000] (per-continent `grow` knob, 7.0-9.0, on EARTH's Melmond land, FIRE, ELF, WATER, WIND's arm, ORDEAL);
G-NW1 6, G-NW2 30.7, G-NW3 6 (NW-0's measure 6), exempt 444, every `world.py` line OK, 0 ford cuts.

**Act 1** redrawn at the original's offsets (`a1/world_a1_pins.py`, `TEMPLATE_AT` (-34, -58)): the temple (-22, -39) on an arm of
Cornelia's land west of a channel cut from the bridge bay to the north sea; Matoya (16, -45) in a cliff horseshoe
behind the north shore ridge (its pass the junction of the three mainland ways), Pravoka (58, -10) on the Aldi's new
north-east arm, W_east moved east to FIRE's coast (the outer fjord dropped), W_south carried north to the Aldi's south
shore. `ORIG_WALKS` replace `TODAY_WALKS` (the `walks` line).

**Legs** (`npm run travel`, compiled; window): cornelia-temple 68 (55-75), cornelia-pravoka 111 (88-120),
cornelia-matoya 86 (71-95), pravoka-matoya 100 (93-125), pravoka-elfheim 147 (133-179), elfheim-marsh 103 (87-117),
elfheim-keep 76 (65-89), elfheim-dwarf 143 (132-178), dwarf-melmond 101 (99-133), melmond-earth_cave 65 (57-77),
melmond-giant_east 56 (48-66), giant_west-sarda 46 (37-49), crescent-volcano 123 (100-136), crescent-ice 260
(195-263), onrac-waterfall 62 (50-68); melmond-crescent 192 (exempt, ruled). Every leg `enforce: true` but the
exemption.

**Route rules** (`Approach` records, `worldgen/gates_route.py`, `world.py` `approaches`, 15 records; selftest cases in
`selftest_route.py`; the TS twin `tests/progression/origApproaches.test.ts`): the temple hollow opened to the
south-west; the spine + the north-shore spur + Pravoka's south scarp (Pravoka from the west); the ridge's pass, the
vale wall and Matoya's cliffs (Matoya from the south, both ways); ELF's fen wall and fen spur (the marsh from the
west), the moor scarp under the moved W_arm (the keep from the south); EARTH's badlands ridge (the cave from the
west), the giant's spur (the east mouth from the east), Sarda's cliffs; FIRE's Cinder Gorge looped north of
Crescent's basin (the volcano from the north) and the Rime Gorge from the tip's west coast (the ice from the south);
WATER's stream walled from the falls to the downs (a new `Gorge`, S21: the falls from the south). Sea legs check steps
and side only. The game's own sides: giant_west-sarda N (Sarda kept, ruled); on the compiled world the objects turn
the keep's and Sarda's last steps from the west (`compiledSide`, orig-travel.yaml). `detours` keeps only the pairs
without a rule; ice-desert's factor 2.5 -> 3.5 (the Cinder Gorge's long canoe way). New spec records: `Approach`,
`DryDisc` (no generated river or tarn; `fill` makes ponds land), `Template.named`, the `grow` knob.

**Chances.** `world_balance.py` writes the original's chances (10, ship zones 3; `STEP_FACTOR` / `CAP` retired); the canoe's
rate 1.0 (`CanoeMode`, `MODE_RATE`, `world_api.MODE_RATE`). Not done in S1-3: the 120 town, castle and house maps'
`encounterRate 999` -> `encounterChance: 0` (no encounter tables, so no battles either way; left for S1-5).

**Saves.** `SAVE_VERSION` 6 (`STEPS_SAVE_VERSION`), `ACCEPTED_VERSIONS` [1, 2, 3, 4, 5, 6]; `revalidateSteps`
(`src/systems/worldSteps.ts`) with `assets/data/pre-s1-sites.yaml` (the base's entrances, docks, landings), run by
`loadRevalidate.ts` before the NW2 rules; tests `tests/systems/worldSteps.test.ts`; the NW2 tests pinned on the NW2
world (`tests/fixtures/nw2/overworld.yaml`).

**Compile.** 3 of 3: #1 failed (`no_unreachable_walkable` at Lufenia's icon corner, fixed by a nudge), #2 passed, #3
passed after moving the cairn back into Pravoka's kept block (its inspect cell had dropped out of the source); a
dry-run of the compile's collision checks (no painting) caught #1's failure before #2 and #3. `--check-determinism
--changed` (full fallback) and `mode7_atlas.py --check-determinism` pass; `world.py` re-runs byte-equal.

**Grind re-fit** (`npm run grind-fit -- --fit <all>`, no cap): S7 1.0 -> 1.5, S8 1.0 -> 1.5, S10 6.0 -> 16.5, S12 5.0 ->
4.0, S11 7.0 -> 6.5, S13 4.0 -> 3.5, S17 3.0 -> 1.5, S14 6.0 -> 12.5, S15 3.0 -> 2.5, S19 2.0 -> 1.0, S21 2.0 -> 1.0,
S22 2.0 -> 2.5, S24 2.0 -> 2.5, S26 2.0 -> 1.0, S23 2.0 -> 9.5; the rest unchanged. Every point within 0.15 of the
base (largest S0 / S29 / S30 +0.15), start gold within +8.5 % (S1) / -3.3 % (S11); `--check` OK; `quest --strict`
OK (c: 928,695 states).

## S1-4a result (2026-11-28, on 913f2c9f)

**Western Keep** (`layouts/elf/keep.py`): chance 0, no table (D-S2); the grand stair in the courtyard's north wall
(1F `up_centre` / 2F `arrival_centre`) climbs straight into the throne room, the twin wing stairs, galleries, chests
and NPCs kept, the map sizes unchanged. Cells 803 (>= 409), chests 4 (>= 2), story 25 (17-29; was 59), clear 220
(193-261).

**Marsh Cave** (`layouts/elf/marsh_b1.py` .. `marsh_b3.py`, chance 8): B1 64x50 (the banks and ring of boardwalks at
about 1.6x, the sunken shrine isle, two more chest spurs), B2 64x46 (the two halves kept apart, the eel-keepers' cell,
the boat hall, three more chests), B3 60x56 (the bier hall and the bier kept at (7, 4), the gallery, crypt, passage,
antechamber and fallen gallery enlarged, the vault, the embalmers' room and the ossuary added; four more chests).
Every old chest, NPC, stair, pit and inspect cell kept (moved with the geometry; the iron sword C1 now at B1 (7, 13)),
the props of `props_ar_maps.DRESS` re-placed on the new floors (same props, same counts). Cells 3,238 (>= 2,911),
chests 18 (>= 16), story 167 (140-190), clear 733 (665-899). `exploreTour: [marsh-cave-*]` in `quest.yaml` (variant M).
Both dungeons `enforce: true`; `npm run travel`: 43 rows in window, 0 enforced OUT.

**Grind re-fit** (`grind-fit --fit S5,S6`, no cap): S5 2.0 -> 5.5 (Piscodemon L8.55, base 8.57; start gold -2.2 %),
S6 4.0 -> 13.5 (Astos L10.56, base 10.54; start gold -2.2 %; the plan's estimate was 13.5). `--check` OK; every
later stage unchanged within 0.15 of its base. `quest --strict` OK (c: 934,509 states). No gate row or
`nonLoadBearing` changed (no `--mutate`).

## S1-4b result (2026-11-28, on S1-4a)

**Cavern of Earth** (`layouts/earth/cavern_upper.py`, `cavern_lower.py`, chance 8 through `cavern_common.CHANCE`):
B1 48x42 (the west arm now winds north in a serpentine to the stair room, the east arm runs north to the annex stair,
six blind drifts), B2 52x46 (a drift down to the lake loop, the south cut round to the stair chamber; the slide and the
walled-off ore annex kept), B3 48x40 (a bone stair winds down from the arrival to the hall of niches; the vampire and
his bier kept at (34, 14); the rod seal (gate (28, 33)) and its chamber with the stair down now south of the hall),
B4 52x44 (a frost drift up to a larger ring; the false stair, the pit, the pocket and the crack kept), B5 40x46 (the
approach doubles back west, east and west; the Sovereign (15, 6), the throne and the altar shade (24, 6) kept, so the
`nonLoadBearing` cells of S11 and S13 are unchanged). Every old chest, NPC, stair, gate and slide kept and moved with
the geometry; 12 new chests (consumables only): 6 / 6 / 6 / 6 / 4 per floor. Props of `props_ar_maps.DRESS`
re-placed (same props, same counts). To the vampire: cells 1,544 (>= 1,155), chests 18 (>= 14), story 233 (200-270),
clear 699 (639-865). To the Lich: cells 2,561 (>= 2,144), chests 28 (>= 22), story 406 (368-498), clear 1,065
(905-1,225).

**Giant's tunnel** (`layouts/earth/giant.py`): chance 8 with the `ert_badlands` table (`world_earth_sites.TABLES`,
no new enemy), backdrop `cave`; the geometry kept (a spoil nook added so no cell is lost), three new chests (the bore,
the east cavern's dig, the west gallery's spoil); the Great Axe (C2) kept at (4, 18). Cells 265, chests 4, story 32
(25-37), clear 70 (56-76).

**Sarda's cave** (`layouts/earth/sage.py`, chance 0): 20x28, the room kept with Sarda at (7, 5) (S12's
`nonLoadBearing` cell), a winding tide passage from the south mouth. Cells 151 (>= 124), story 45 (41-55), clear 51
(41-55).

**Dwarf hall** (`layouts/earth/dwarf.py`, chance 0): 44x44, the hall and its north rooms kept (the DW scenario spawns
stay valid), a long adit from the south mouth, a strongroom with ten chests (consumables) off the hall's east end.
Cells 720, chests 10 (>= 9), story 67 (59-79), clear 118 (108-146).

All five dungeons `enforce: true`; `npm run travel`: 80 rows, 59 in window, 0 enforced OUT.

**Grind re-fit** (`grind-fit --fit S10,S11,S12,S13`, no cap): S10 16.5 -> 16.0 (L11.36, base 11.37; start gold
-9.7 %), S11 6.5 -> 4.0 (the Vampire L14.32, base 14.37; -9.9 %), S12 4.0 -> 2.0 (L15.09, base 15.06; -4.8 %), S13
3.5 -> 2.0 (the Lich L17.06, base 17.07; -2.7 %). Every later stage within 0.12 of its base. `--check` OK;
`quest --strict` OK (c: 934,509 states). No gate row or `nonLoadBearing` changed (no `--mutate`).

**Tests and data**: `ert_d_cavern` chest counts, `dwNpcArt` counts the hall's dwarves without the chests; the
`ar_earth` scenario spawn moved; scenarios `s1_earth_b1`, `s1_dwarf_adit` added.

**Gates**: the five layout scripts re-run byte-equal; `build_map.py` and `--check-determinism` on the 8 maps;
`npm run travel` 0 enforced OUT; `quest --strict` OK; `grind-fit --check` OK; `npm run build` OK; `test:fast` 509
files, 12,125 tests pass. Browser (`?mute=1`): `s1_earth_b1` (the mouth, the hall, a B1 battle of wights at 8/256),
`s1_dwarf_adit` and `w_dw_hall` (the adit, the strongroom's ten chests); screenshots in `~/temp/ff-game/steps/s1-4b/`.

## S1-4c result (2026-11-29, on ba3b8ced)

**Gurgu Volcano** (`layouts/fire/gurgu_upper.py`, `gurgu_lower.py`, chance 8 through `gurgu_common.CHANCE`): B1 58x46
(the caldera rim round its crater, 4 wide, entered up a doubling flank passage; the stairs on opposite sides), B2 64x34
(the upper gallery as a hairpin: the north reach west from the east landing, the bend with the forge stair, the south
reach back east to the stair down; four lava streams with one ford each), B3 42x46 (three reaches snaking east, west,
east; the walled-off forge kept), B4 52x44 (the lava field's short way 74 steps, the dry way 91; two basalt shelves
trim the open lava), B5 34x32 (a gallery east and back west along the court's north wall; the queen (14, 22), her
altar and the `nonLoadBearing` cell unchanged). Every old chest, stair, NPC, inspect cell and hazard kept and moved with
its room; 22 new chests (consumables only), 7 / 7 / 10 / 10 / 5 per floor. Cells 3,165 (>= 2,802), chests 39 (>= 33),
story 358 (302-408), clear 1,094 (929-1,257).

**Ice Cavern** (`layouts/fire/ice_b1.py` .. `ice_b3.py`, chance 8 through `ice_common.CHANCE`): B1 48x40 (the cutters'
road winds from the pillar hall to the stair chamber, the pool branch off the road, the grotto west of the hall; both
pockets kept), B2 44x38 (the safe necks at opposite ends, the south ridge's west and the north ridge's east, so the safe
way snakes the field; 16 neck and 7 loose cracks; the shelf patch (20, 7) and Hesk kept), B3 40x44 (a new south-west
landing and the rime steps up to the old hub; the stone (33, 4) kept). 5 new chests (6 / 5 / 4). Cells 1,704
(>= 1,017), chests 15 (>= 14), story 274 (236-320), clear 477 (377-509). The original's chest rows C3 and C13 moved with
their rooms (`origChests.test.ts`). Props of `props_ar_maps.DRESS` re-placed on all 8 floors (same props, same counts).
Both dungeons `enforce: true`; `npm run travel`: 80 rows, 65 in window, 0 enforced OUT.

**Grind re-fit** (`grind-fit --fit S15,S16`): S15 2.5 -> 1.0 (the Ashen Queen L22.17, base 22.03; start gold -2.3 %;
1.0 is the floor, so the queen sits +0.13 over the base), S16 1.5 -> 2.5 (the Evil Eye L24.60, base 24.59; -2.3 %).
Every later stage within 0.11 of its base. `--check` OK.

**Price wall (user ruling 2026-11-29, "option 2")**: the rushing curve walks the story only, so the original's longer Gurgu
and Ice Cavern walks raised the gold at Gaia from 110,284 (base) to 119,560, over 40 % of Gaia's kit (116,396).
Gaia's share in proof (f) is now 50 % (`questShops.WALL_SHARES`, noted in `quest.yaml`); Crescent keeps 40 % (9,883 of
78,670). Re-measured at S1-5. `quest --strict` OK (c: 934,509 states; (f) `gaia 119560/290990`). No gate row or
`nonLoadBearing` changed (no `--mutate`).

**Tests and data**: chest counts in `fir_d1_sites` / `fir_d2_ice`, B1's ring cells, the B4 hazard figures (91 vs 74),
`origChests` C3 / C13; the `ar_gurgu` spawn; scenarios `s1_gurgu_b1`, `s1_ice_b1`.

**Gates**: the five layout scripts re-run byte-equal; `build_map.py` and `--check-determinism` on the 8 maps (B1 and B4
again after the trims); `npm run travel` 0 enforced OUT; `quest --strict` OK; `grind-fit --check` OK; `npm run build`
OK; the touched tests (14 files, 251 tests) and `nonLoadBearingCells`; `test:fast` 510 files, 12,236 tests pass (2
workers). Browser (`?mute=1`): `s1_gurgu_b1` (the mouth, the flank passage, its lit brazier and niche chest) and
`s1_ice_b1` (the pillar hall, Brannoc); screenshots in `~/temp/ff-game/steps/s1-4c/`. AGENTS.md: the balance-guardrails
standing rule (user, 2026-11-29) under Test Patterns.

## S1-4d result (2026-11-29, on 70fce34b)

**Citadel of Trials** (`layouts/ordeal/citadel.py`, chance 8): 1F 36x44 (the approach from the meadow gate runs east
under the court and climbs into the east hall from the south; the old gate passage is the court's south porch, the
store nooks shortened, the cistern niche moved beside the wing's stair), 2F (the north hall drawn in to x 8-31, the ring's
alcoves beside the stair down; the pad lattice unchanged), 3F 56x22 (the landing beyond an east gallery that doubles
back to the hall's south-east corner). The throne arch (7, 14-15), the guardian (8, 10) and the stair behind the dais
(2-3, 10) stay where they were, so S18's `nonLoadBearing` cells are unchanged. No chest added (10, 3 / 4 / 3); every
chest, NPC, pad, stair, gate and inspect cell kept and moved with its room (`origChests` C8 now (30, 5)); props
re-placed (same props, same counts). Cells 1,342 (>= 684), chests 10 (>= 9), story 176 (149-201; was 87), clear 323
(251-339). `enforce: true`; `npm run travel`: 80 rows, 66 in window, 0 enforced OUT.

**Cardia Deep** (`layouts/ordeal/cardia_deep.py`, D-S9): the warrens' zone `ord_deep_warrens` and the map roll
`encounterChance: 8` instead of the old 24-36 rate (the village has no table, so it stays quiet).

**Grind re-fit** (`grind-fit --fit S18,S19`): S18 2.0 -> 2.5 (the dragon zombie L26.36, base 26.39; start gold
-3.2 %), S19 1.0 -> 2.0 (L26.66, base 26.67; -2.4 %). Every later stage within 0.15 of its base; `--check` OK.
`quest --strict` OK (c: 934,509 states; (f) `gaia 119560/290990`, measured first: the Citadel comes after Gaia's first
visit). No gate row or `nonLoadBearing` changed (no `--mutate`).

**Tests and data**: Cardia's chance in `ord_o_sites`; `origChests` C8; scenarios `s1_citadel_1f`, `s1_citadel_3f`.

**Gates**: the two layout scripts re-run byte-equal; `build_map.py` and `--check-determinism` on `citadel-1f` .. `-3f`
and `cardia-deep`; `npm run travel` 0 enforced OUT; `quest --strict` OK; `grind-fit --check` OK; `npm run build` OK;
the touched tests (11 files, 223 tests) and `nonLoadBearingCells`; `test:fast` 510 files, 12,240 tests pass (2
workers). Browser (`?mute=1`): `s1_citadel_1f` (a minotaur zombie on the approach at 8/256) and `s1_citadel_3f` (the
landing, the Aegis chest, the gallery); screenshots in `~/temp/ff-game/steps/s1-4d/`.

## S1-4e result (2026-11-29, on 919fe8cb)

**Waterfall cave** (`layouts/water/waterfall.py`, chance 8 with the Onrac coast's roster `wat_isles`, backdrop
`waterfall`, D-S2): 56x44, three long halls stacked behind the falls (the curtain hall west, the drip gallery east with
two tide pools, the spray hall west over the channel's footbridge), then the passage up to the vault, whose automaton
stays at (14, 4) (S21's `nonLoadBearing` cell unchanged). Six chests in wall nooks beside the way (the Ether and the
Rune Knife kept, `origChests` C5 now (44, 18); four new consumables). Cells 957 (>= 856), chests 6 (>= 5), story 167
(144-194; was 15), clear 175 (146-198).

**Sea Shrine** (`layouts/water/shrine_b1.py` .. `shrine_b5.py`, `shrine_common.CHANCE` 8, B1 0): B1 38x26 (the drying
cave), B2 48x40 (the infirmary, the ossuary, the refectory), B3 60x40 (the east transept opens on the drowned aisle,
two walks either side of a long pool, the stairwell down at the east walk's head), B4 64x60 (the halls run on through
the tide hall, the sluice, the deep gallery and the rising passage to the lantern room's stairwell; the library through
four winding aisles to its stairwell; the routes still meet only in the stair room), B5 48x58 (the south corridor and
the sea-walk, the west passage and the cistern; the king (15, 7) and the throne terrace kept, S24's `nonLoadBearing`
cell unchanged). Every old chest, NPC, stair and inspect cell kept; 16 new chests (consumables), 3 / 6 / 6 / 10 / 5 per
floor; B5's props re-placed (same props, same counts). Cells 3,716 (>= 3,358), chests 30 (>= 29), story 316 (308-416;
was 109), clear 1,226 (985-1,333). `exploreTour` gains `waterfall-cave` and `sea-shrine-*` (variant M). Both dungeons
`enforce: true`; `npm run travel`: 80 rows, 74 in window, 0 enforced OUT.

**Grind re-fit** (`grind-fit --fit S21,S24`): S21 1.0 kept (L29.51, base 29.22, +0.29; start gold -3.1 %; 1.0 is the
floor), S24 2.5 -> 4.5 (the Drowned Sovereign L28.97, base 28.90; -2.2 %). Later stages drift inside ±0.5 until S1-4f
re-fits them (S27 +0.44, S28 +0.46, S29 +0.47, S30 +0.47, S31 +0.45). `--check` OK. `quest --strict` OK (c: 937,893
states; (f) `crescent 9883/78670`, `gaia 119560/290990`, measured first). No gate row or `nonLoadBearing` changed (no
`--mutate`).

**Tests and data**: the shrine's chest counts (`wat_d_shrine`), the cave's chests and chance (`wat_o_sites`), `origChests`
C5; `questCurve`'s Chaos-door median bound 41 -> 42 (decisions log); the `ar_shrine` spawn; scenarios `s1_waterfall`,
`s1_shrine_b4`.

**Gates**: the six layout scripts re-run byte-equal; `build_map.py` and `--check-determinism` on the 6 maps; `npm run
travel` 0 enforced OUT; `quest --strict` OK; `grind-fit --check` OK; `npm run build` OK; the touched tests (12 files,
289 tests) and `nonLoadBearingCells`; `test:fast` 510 files, 12,293 tests pass (2 workers; the one failure, the Chaos
door median, fixed as logged). Browser (`?mute=1`): `s1_waterfall` (the curtain hall, the pool chest, a weretiger
battle at 8/256 on the waterfall backdrop) and `s1_shrine_b4` (the deep gallery and its niche chest); screenshots in
`~/temp/ff-game/steps/s1-4e/`.

## S1-4f result (2026-11-29, on 7ad05c40)

**Mirage Tower** (`layouts/wind/mirage_floors.py`, `mirage_common.CHANCE` 8): 1F 52x40 (the outer ring open both ways
from the chime door to a stair-cut at its north side, the inner ring blocked just east of it so the walker winds the
long way to the core: one turn shorter than before, the original's story; the bronze store off the east side, the lamp room off
the vestibule), 2F 52x40 (the windlass room east of the east hall, the gallery of winds under the west half; the two
half-floors still meet only on the bridge), 3F 28x30 (two orrery rooms off the stairwell's bay). 14 new chests
(consumables), 8 / 8 / 6 per floor; `origChests` C4 unchanged.

**Sky Castle** (`layouts/wind/sky_lower.py`, `sky_upper.py`, `sky_common.CHANCE` 8, 5F `SPIRE_CHANCE` 24, the engine
zone 8): 1F 40x44 (two dock stairs off the ring's south side to the chandlery and the sail loft), 2F (G, the lantern
island, by a bridge east off E), 3F (the copy room and the instrument room off the landing), 4F 44x38 (the boiler room
under the south hall; the engine zone covers the whole floor), 5F unchanged (the seraph and S28's cells kept). 12 new
chests, 7 / 5 / 7 / 6 / 2 per floor; `origChests` C6, C15, C16 unchanged. Every old chest, NPC, stair, belt, gate and
inspect cell kept; the props of `props_ar_maps.DRESS` stand where they were.

Mirage + Sky: cells 4,390 (>= 4,116), chests 49 (>= 47), story 325 (292-394; was 397), clear 1,217 (916-1,240).
`exploreTour` gains `mirage-*` and `sky-castle-*` (variant M). `enforce: true`; `npm run travel`: 80 rows, 77 in
window, 0 enforced OUT.

**Grind re-fit** (`grind-fit --fit S27,S28`, S31 by hand): S27 1.0 -> 2.5 (L30.80, base 30.72; start gold +1.7 %), S28
1.0 -> 3.0 (the Hollow Seraph L34.31, base 34.28; -1.7 %), S31 1.0 -> 13.0 (L32.98, base 33.41, -0.43; -1.7 %;
decisions log). S29 L34.48 (+0.08), S30 (Lich 2) L35.77 (+0.08). `--check` OK. `quest --strict` OK (c: 937,893 states;
(f) `crescent 9883/78670`, `gaia 119560/290990`). No gate row or `nonLoadBearing` changed (no `--mutate`).

**Tests and data**: the chest counts in `wnd_d1_tower` / `wnd_d2_sites`; the 1F spiral's walk bound 150 -> 100
(measured 110: one turn shorter, the original's story); `questCurve`'s Chaos-door median back to [38, 41] (S1-4e's relaxation
undone); scenarios `s1_mirage_1f`, `s1_sky_1f`.

**Gates**: the three layout scripts re-run byte-equal; `build_map.py` and `--check-determinism` on the 8 maps; `npm run
travel` 0 enforced OUT; `quest --strict` OK; `grind-fit --check` OK; `npm run build` OK; the touched tests (19 files,
257 tests) and `nonLoadBearingCells`; `test:fast` 510 files, 12,349 tests pass (2 workers). Browser (`?mute=1`): `s1_mirage_1f` (a guardian
on the outer ring at 8/256) and `s1_sky_1f` (the chandlery's chests); screenshots in `~/temp/ff-game/steps/s1-4f/`.

## S1-4g result (2026-11-29, on 9f8b8aa4)

**Temple of the Past** (`layouts/past/past_upper.py`, `past_lower.py`; `past_common.CHANCE`: floors 1-5 at 9 / 10 /
11 / 12 / 8, the shrine 0, D-S2, replacing the old 16-28 rate): 1F 40x55 (the time gate's stair now lands at the east
end of a two-hall undercroft, walked west, north and back east up to the old vestibule), 2F 44x53 (an ossuary below
the south vestibule, a dead end), 3F 32x58 (floor 2's stair lands at the west end of a crypt of piers under the
narthex, which climbs to the narthex's east end), 4F unchanged (the spiral), 5F 46x46 (floor 4's stair lands at the
west end of a lower hall of piers, which climbs to the south hall's east end; the two routes to the landing
unchanged), the shrine 30x42 (the fiends' vault below the vestibule, four plinths and an inspect line, a dead end
with no battles). Only the arrival stairs moved (1F, 3F, 5F); every chest, NPC, boss, gate, inspect cell and prop
stands where it was, so S30's `nonLoadBearing` cells are unchanged (no `--mutate`). No chest added (20, the original 7).
Cells 3,874 (>= 3,756; was 2,836), chests 20, story 572 (475-643; was 461), clear 916 (793-1,073; was 785).
`enforce: true`; `npm run travel`: 80 rows, 80 in window, 0 enforced OUT.

**Grind re-fit** (`grind-fit --fit S30`): S30 1.0 kept (the Lich's refight L35.89, base 35.69, +0.20; start gold
-1.8 %; 1.0 is the floor). A first cut with a 6-row undercroft on 1F put the Lich at +0.48 (its 370 cells are
explored before the refight); the undercroft was cut to 3 rows and the cells moved to the shrine's vault (chance 0)
and the ossuary (after the Lich). S29 +0.08, S31 -0.43 unchanged. `--check` OK.

**Tests and data**: scenarios `s1_past_1`, `s1_past_5`.

## S1-5 result (2026-11-29, on 6305297f): close-out

**Quiet maps.** The 114 generated town, castle, house, shop and inn sources (`interiors_common.QUIET`, `castle.py`,
the town scripts of every region, `stubs.py`) and Cornelia itself write `encounterChance: 0` instead of
`encounterRate 999`; so do the six hand-written 1x Cornelia shop maps. All recompiled (58 old RGB chunk PNGs came out
palette-indexed, pixel-identical; they had not been recompiled since `save_chunk` changed). Every one of the 163 maps
now carries an `encounterChance` and none an `encounterRate` (`origTravel.test.ts`, new case); `orig-travel.yaml`'s
`chances` are `enforce: true` (0 mismatches), so every entry is enforced but the ruled Melmond - Crescent exemption.

**The enemy retune (folded in from pass EQ, D-EQ17).** Stats and boss-phase overrides only, no new mechanic, no reward
changed (so the curve model, which reads XP and gold, is unchanged). The original's numbers guided the direction where the
game had drifted above them (Garland, the Vampire, the Lich, the zombie dragon move toward the original); the late bosses
already sat at the original's numbers and the original's gear made them easy, so they move past the original (defense, the lever that holds a
fight's length against the late weapons' hit counts):

| enemy | before | after | The original |
|---|---|---|---|
| garland | HP 360 | HP 305 | HP 106 |
| vampire | HP 280, phase attack 90 (4 hits) | HP 240, phase attack 72 | HP 156, ATK 76 |
| lich (Rime Sovereign) | phase attack 90 (4 hits) | phase attack 74 | HP 400, ATK 40 |
| ashen_queen | phase attack 61 (6 hits) | phase attack 73 | Kary: HP 600, ATK 40 x6 |
| evil_eye | phase attack 100 (3 hits) | phase attack 108 | Eye: HP 162, ATK 30 |
| dragon_zombie (trial guardian) | phase attack 95 (3 hits) | phase attack 88 | ZombieD: ATK 56 |
| drowned_sovereign | DEF 90 | DEF 105 | Kraken: DEF 50 |
| hollow_seraph | HP 1000, DEF 80, phase attack 82 (13 hits) | HP 1100, DEF 112, phase attack 100 | Tiamat: HP 1000, DEF 80 |
| warmech | DEF 80 | DEF 145 | DEF 80 |
| lich_2 | DEF 25, phase attack 110 | DEF 95, phase attack 125 | |
| ashen_queen_2 | DEF 60, phase attack 80 | DEF 130, phase attack 95 | |
| drowned_sovereign_2 | DEF 70, phase attack 82 | DEF 140, phase attack 97 | |
| hollow_seraph_2 | DEF 90, phase attack 92 | DEF 160, phase attack 107 | |
| death_eye | DEF 60, phase attack 125 | DEF 130, phase attack 140 | (not in the original) |
| chaos F1-F4 | DEF 100 / 160 / 140 / 110, ATK 50 / 50 / 35 / 45 | DEF 140 / 200 / 180 / 150, ATK 60 / 60 / 45 / 55 | Chaos: HP 2000, DEF 50 |

Vitality and strength follow the roster rule where it applies (`rosterData.test.ts`; its rematch rows now pin the
new defenses). Chaos's pool stays 20000 (U-3).

**Balance tests (400 seeds; pre-EQ -> EQ -> S1-5; every bound re-measured, at least 3 points from its value; the
INTENT bounds restored to their pre-EQ targets but one):**

| test | pre-EQ | EQ | S1-5 | bound now |
|---|---|---|---|---|
| Garland, sensible Lv2 lv2 kit | 70 | 55.75 | 74.75 | 60-80 |
| Garland, careless Lv3 400 G kit | 64.75 | 45.5 | 69.5 | 55-75 (restored) |
| Garland, careless Lv2 400 G kit | 13.75 | 6.5 | 22 | 2-25 (was 2-15) |
| Garland, sensible Lv2 400 G kit | 74 | 62 | 76.75 | 60-85 (was 55-75) |
| Garland after 2 temple battles, 400 G kit | 60 | 39 | 59 | 55-70 (restored) |
| Garland after 2 temple battles, lv2 kit | 50.5 | 31.5 | 50.75 | 40-58 (restored) |
| Garland after 3 temple battles, arrival kit | 61.5 | 34.25 | 54 | 50-70 (restored) |
| Vampire Lv12 / Lv14 / Lv16 | 50.8 / 79.3 / 90.5 | 22 / 53 / 77.75 | 50 / 78.25 / 93.75 | <= 60 / 75-95 / >= 85 (restored) |
| Rime Sovereign Lv15 / Lv17 / Lv19 | 14.8 / 69.8 / 91.3 | 24.75 / 48.25 / 70.5 | 39 / 67.5 / 90.25 | <= 45 / 60-80 / >= 85 (restored) |
| Ashen Queen Lv21 / Lv23 / Lv24 | 40.8 / 64 / 70 | 78.25 / 89.5 / 89.75 | 48.5 / 66 / 70 | <= 52 (was 45) / 60-80 / >= 65 |
| Evil Eye Lv20 / Lv22 / Lv24 | 60.3 / 80 / 88.8 | 66.75 / 79.5 / 92.5 | 60.75 / 71.5 / 89.5 | <= 64 (restored) / 65-90 (was 70-90) / >= 85 |
| Trial guardian Lv23 / Lv25 / Lv27 | 74.5 / 86.5 / 99 | 55.5 / 74.25 / 91.75 | 66.25 / 84 / 96.75 | <= 80 / 75-95 (restored) / >= 85 |
| Drowned Sovereign Lv26 / Lv28 / Lv32 | 36.3 / 68 / 91.5 | 59.75 / 81.5 / 99.25 | 42 / 65.75 / 96.25 | <= 45 / 60-80 (restored) / >= 85 |
| Hollow Seraph Lv30 / Lv32 / Lv34 / careless | 44.3 / 65 / 85.3 / 65.8 | 91 / 97.25 / 99.75 / 97.5 | 44.75 / 64.25 / 84.25 / 66.25 | <= 50 / 60-80 / >= 80 / <= 80 (restored) |
| Warmech Lv30 / Lv32 / careless | 46.5 / 60.3 / 57.5 | 86.25 / 93 / 91.5 | 43.25 / 62.25 / 52.75 | <= 50 / 55-80 / <= 80 (restored) |
| Temple of the Past: 4 refights L37 / L34; alone; floor 5 | 78.5 / 17.8; 100 x4; 82.5 | 97.25 / 95.25; 100 x4; 97.25 | 68.25 / 24.25; 100 / 100 / 99 / 97; 76.25 | 60-85 / <= 40; >= 85; 70-90 (restored) |
| Chaos L40 typical (aggressive): all forms act twice | 99.5 | 31.8 | 98.4 (98.1) | >= 90 (restored) |
| Chaos: rounds in 10-16 / median | about 100 / 12 | 71.8 / 10 | 97.3 (94) / 13 | >= 91 / [10, 15] (restored) |
| Chaos: win | 96.5 (91.8) | 100 (100) | 94.8 (91.8) | [85, 99.5] ([75, 97]) (restored) |
| Chaos: median party hit (U-3 >= 500) / command phase | 577 / >= 97 | 766 / 99.3 | 554 (540) / 100 | >= 500 / >= 97 (restored) |

`questCurve.test.ts` (the seeded replay of the witness): every boss median in its band (Garland L2.8 ... the Lich's
refight L35.8), Chaos's door L39.8 in [38, 41], wipes at most 0.03 per run (S28 and the optional S31). The other
balance files (`zones`, `fieldPacing`, `economy`, `w_a1_t`, `w_elf_d`, `w_elf_o`, `bossForms`) pass unchanged.

**Chaos's door and the Temple of the Past.** S1-4g's new halls on floors 2-5 put the seeded door at L41.8 (over 41)
when explored cell by cell (with the old enemies too: the retune does not move it). Floors 2 and 5, whose new halls
are the dead-end ossuary and the lower hall of piers, join `exploreTour` (variant M, as the four big dungeons): the
door is L39.8. All four floors on the tour put it at L38.2, too near the floor; floor 1 stays cell by cell, so the
Lich's point (S30) is unchanged.

**The cumulative re-fit.** `grind-fit --fit` over every stage, in witness order, moves early stages toward their base
by hundredths and pushes S28-S30 up (S30 L36.30, +0.61, out); fitting S31 alone (13.0 -> 17.5, L33.43) pushes S29 and
S30 out the same way (the optional S31 comes before S25 in the witness and carries its levels on). So every grind is
kept as the tranches set it: every stage within 0.29 of its base but S31 (-0.43, optional), every start gold within
+8.5 % / -9.9 %; `--check` OK.

**Price wall.** Re-measured: Gaia 119,560 of 290,990 (41.1 %) at its first keeper, Crescent 9,883 of 78,670 (12.6 %).
Gaia's share 50 % -> 45 % (the minimal relaxation of the original's 40 % with a 3.9-point margin); Crescent keeps 40 %.

**Gates**: `npm run build` OK; `quest --strict` OK (c: 937,893 states; (f) `crescent 9883/78670 gaia 119560/290990`);
`grind-fit --check` OK; `npm run travel` 80 rows, 80 in window, 0 enforced OUT; the 115 changed maps' scripts re-run
byte-equal and `--check-determinism` on every one of them; `test:fast` 510 files, 12,354 tests pass (2 workers; the
stat pins of `actOneBalance`, `bestiaryModel`, `bestiarySceneForms` and `rosterData` follow the retune); `quest --strict
--mutate --jobs 6` OK (68 gate rows, 114 elements; 117 jobs, wall 1,499 s, cache stored `904d5cd74219`).

## The end-of-pass findings report (pass S1, for the user)

**What the pass did.** Every overworld leg and dungeon now has the original's step count (80 of 80 rows of `npm run travel` in
window; Melmond - Crescent exempt by ruling) and every map and zone rolls the original's per-step chance (world 10, ship 3,
dungeons 8, Sky Castle 5F 24, Temple of the Past 9-12, towns and the keep 0). The curve was re-fitted so every boss
is met at its base level (within 0.29; the optional S31 -0.43) with its base gold (within +8.5 / -9.9 %), and the
enemies were re-tuned so the balance tests' targets of before pass EQ hold again under the original's gear.

**Every decisions-log entry, in short** (the table below has the numbers):
1. Gaia's price wall: 40 % tripped at S1-4c (119,560 vs 116,396); ruled 50 %; re-measured here at 41.1 %: 45 %.
2. Grind floor 1.0: S15 (+0.13), S21 (+0.29), S30 (+0.20) sit at the floor with a small surplus: original-size dungeons
   give more fights than the old model; no grind below 1.0 exists, so the surplus is kept (all inside ±0.5).
3. S31 (optional, the Warmech) grind 13.0, L32.98 (-0.43): raising it pushes the required S28-S30 out, so it stays.
4. Chaos's door: relaxed to 42 at S1-4e, restored at S1-4f; at S1-5 two Temple of the Past floors joined the clear
   tour to keep it at L39.8.
5. The Mirage 1F spiral bound 150 -> 100 (110): the original's shorter story.
6. Enemy retune bounds: all INTENT bounds back to their pre-EQ targets except the Ashen Queen at Lv21 (<= 52, was 45:
   48.5; one curve cannot give the pre-EQ 41 at Lv21 and 64 at Lv23 under the original's gear), and three non-INTENT bounds
   re-measured (Garland careless Lv2 2-25, Garland sensible Lv2 400 G 60-85, the Evil Eye at Lv22 65-90).

**What we learned about grinding, levelling, gold, loot and XP.**
- **Grinding is the lever, and the original needs a lot of it where it has no battles.** The stages that cross quiet ground
  need large grinds to meet the old levels: S6 13.5 (the Western Keep has no battles in the original, so Elfland's moor
  carries Astos's level), S10 16.0 (the dwarves' voyage at the ship's 3/256), S14 12.5 (the north-sea voyage), S23
  9.5, S31 13.0. These are the stages a player of this game will grind on the world map, as in the original. With no cap
  (D-S12) the fitter never stops; a cap of 7 would have left S6, S10, S14, S23 and S31 1-3 levels short.
- **original-size dungeons are surplus, not short.** Exploring every cell of a 3,000-5,000-cell the original's dungeon at 8/256
  over-levels the party by 1-3.5 levels (S1-0's variant A); the clear tour (the walk a player takes to open every
  chest, D-S5 variant M) is the right model for the five largest (now also two Temple of the Past floors). Stages
  right after a big dungeon sit at the grind floor (2 above).
- **Levels match the base; the curve's shape held.** Every boss is met at the base's level within 0.29 (required
  stages); the questCurve replay puts every boss inside its band and Chaos's door at L39.8 (was 40.4-40.7).
- **Gold is slightly lower mid-game, higher in act 1.** Start gold runs -9.9 % (S11, Melmond) to +8.5 % (S1): the original's
  longer act-1 walks pay a little more, the grinds that restore levels in S7-S11 earn a little less gold per level
  (the moor's and the sea's foes pay less than the old keep's). Every town's kit stays affordable ((d), (d3)); the
  rusher reaches Gaia with 41 % of its kit, so the wall is 45 %.
- **Loot.** No chest was removed; the re-authored dungeons gained about 110 chests of consumables (no gold chests,
  so gold moves only by battles); the Temple of the Past keeps its 20 (the original 7). Loot did not move the curve (the model
  reads no items) but makes the original's long dungeons self-supplying.
- **XP.** No enemy's XP or gold changed in the retune, so the curve, the grinds and the bands are independent of
  it; the retune moved only the boss fights' difficulty. The original's equipment (pass EQ) is what made the late game easy:
  its late weapons' hit counts (Masamune 50 %) roughly double the party's damage, so the late bosses needed more
  defense than the original's (the Warmech 145 against the original's 80); act 1 and Melmond got harder with the original's shops, so their
  bosses moved toward the original's own, lower numbers (Garland 305 HP against the original's 106 would be far too easy here: this
  game's party and formulas are not the original's).

## S1 decisions log

Standing rule (user, 2026-11-29): balance guardrails never block a tranche; each one that trips is relaxed minimally or
re-baselined with its measured value, logged here and reported at the end.

| Tranche | What tripped | Measured | Done | Why |
|---|---|---|---|---|
| S1-4c | proof (f), Gaia's price wall (40 %) | 119,560 G vs 116,396 | share 50 % (user ruling, option 2) | The original's story walks in Gurgu and the Ice Cavern; the rushing curve walks the story only |
| S1-4c | S15 at the grind floor 1.0 | the queen L22.17 (base 22.03, +0.13) | kept | inside ±0.5; Gurgu at the original's size is surplus, no grind below 1.0 |
| S1-4d | none | S18 L26.36 (-0.04), S19 L26.66 (-0.01), gold -3.2 / -2.4 %, Gaia 119,560 (50 % wall 145,495) | - | every guardrail held |
| S1-4e | S21 at the grind floor 1.0 | L29.51 (base 29.22, +0.29), gold -3.1 % | kept | inside ±0.5; the Waterfall cave's new battles are surplus, no grind below 1.0 |
| S1-4e | `questCurve.test.ts` Chaos-door median [38, 41] | 41.23 (S27-S30 +0.45 until S1-4f re-fits them) | top 41 -> 42 | later stages may drift inside their bands (5.5 step 2); re-checked at S1-4f |
| S1-4f | S31 (optional, no band) under ±0.5 | L32.03 at grind 1.0 (base 33.41, -1.38): the Sky Castle's tour no longer charges 1F-3F's every cell to its walk | grind 1.0 -> 13.0 (L32.98, -0.43), S28 re-fit to 3.0 | `--check` covers S31; no cap (D-S12); S28, S29, S30 stay within 0.08 |
| S1-4f | `wnd_d1_tower` 1F spiral walk > 150 | 110 | bound 100 | the story cut the original asks for (397 -> 325) is the spiral's second turn |
| S1-4f | S1-4e's Chaos-door relaxation | back within [38, 41] | bound restored to 41 | S27-S30 re-fit |
| S1-4g | S30 at the grind floor 1.0 | the Lich's refight L35.89 (base 35.69, +0.20), gold -1.8 % | kept | inside ±0.5; the temple's original-size floors are surplus before the first refight, no grind below 1.0 |
| S1-5 | Chaos's door in `questCurve.test.ts` [38, 41] | L41.76 after S1-4g's new halls (unchanged by the retune) | floors 2 and 5 of the Temple of the Past join `exploreTour`: L39.84 | variant M, as the big dungeons; all four floors gave L38.24; floor 1 (the S30 point) stays cell by cell |
| S1-5 | the cumulative re-fit | greedy over every stage: S30 +0.61 (out); S31 alone 13 -> 17.5: S29, S30 out | every grind kept as the tranches set it | every stage already within ±0.5 (largest S31 -0.43, required S21 +0.29) |
| S1-5 | proof (f), Gaia's wall (50 % since S1-4c) | 119,560 of 290,990 (41.1 %) | 45 % | the minimal relaxation of 40 % with a 3.9-point margin |
| S1-5 | the enemy retune's Ashen Queen at Lv21 (pre-EQ <= 45) | 48.5 at the attack that restores Lv23 (66) | bound <= 52 | the Lv21-Lv23 slope under the original's gear is flatter than before EQ |
| S1-5 | Garland careless Lv2 (2-15), sensible Lv2 400 G (55-75), the Evil Eye Lv22 (70-90) | 22 / 76.75 / 71.5 | 2-25 / 60-85 / 65-90 | re-measured by the 3-point rule after the retune restored the INTENT bounds |
| S1-5 | the rematch spec rows in `rosterData.test.ts` (the original's numbers) | ashen_queen_2 / drowned_sovereign_2 / lich_2 defense 60 / 70 / 25 | 130 / 140 / 95 | the refights at L37 won 97 % (pre-EQ 78.5); defense restores 68.25 |
| PT3-W2 | the sea at 6/256 (D-S2 amended 2026-11-30): S7 at the grind floor 1.0 | re-fit of the 8 stages with ship steps (S5, S7, S8, S10, S11, S14, S16, S17): S7 L10.83 (base 10.86, -0.03), gold -8.7 % | grind S5 5.5 -> 5.0, S7 1.5 -> 1.0, S8 1.5 -> 2.0, S10 16.0 -> 11.0, S14 12.5 -> 11.5 (S11, S16, S17 kept); `--check` OK | inside ±0.5; the extra sea battles are surplus for S7, no grind below 1.0 |
