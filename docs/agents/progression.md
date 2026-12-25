# Progression, spots, the verifier, the curve model, saves

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

Part of "The world (pass NW)" (`world.md` holds the geography, the composer and the compile).

- **Progression.** `assets/data/quest.yaml`: the goal CHAOS_DEFEATED, stages S0-S31 (S19 and S31 optional), each with
  `after`, `requires`, `grants`, `boss`, `band`, `kit` (kits.yaml), `maps`, `zones`, `grind`, `walk`, `entry`,
  `milestones` and `nonLoadBearing`, plus the 8 shop `towns` (`opensAfter`, `bandStage`, `kit`).
- **Spots (NW-1, plan 5.2).** World-map places are names, never raw cells: the world source and the compiled map
  carry `spots: {<prefix>_s_<name>: {at: [x, y], kind: land | dock | landing}}` (pins of their regions;
  `map_checks_spots.py` checks the kind). quest.yaml's `entry` and vehicles on `overworld` use `at: <spot>` (the
  schema refuses x / y there) and its `nonLoadBearing` there `ref: <dock | gate | npc | patch id>`
  (`questSpots.resolveQuestPlaces`); scenarios use `spot:` and vehicle `at:`; `set_vehicle` takes `at:`. A new world
  place needs a spot in its region's spec. Tests read places by spot or record (`tests/helpers/worldSpots.ts`:
  `spot(map, name)`, `worldSize(map)`), never by a literal world cell.
- **Encounter chances (pass S1, D-S6).** `layouts/world_balance.py` no longer scales anything (pass NW's step-mean
  factors and their `CAP` are retired): `apply` writes the original's `encounterChance` on the world source and every zone, 6
  for a `modes: [ship]` zone (PT3 R5, user ruling 2026-11-30: the original's 3 doubled), else 10 (the world default 10); no `encounterRate` is left on the world. The balance
  levers are each stage's `grind` and the geometry (see "Steps and encounters (pass S1)").
- **The verifier** (`src/progression/`, CLI `scripts/quest-verify.ts`): a state search over flags, key items,
  vehicles and places, firing the field rules the game runs (`src/systems/fieldRules.ts`). Proofs (a) order, (b) no
  skip, (c) no soft-lock, (d) bands (the curve model's whole-party level at each boss in its `band`, up to the top
  level + 1; kits affordable; (d3) every `takeGold` price at most 80 % of the stage's starting gold), (e) early shops,
  (f) price walls (Crescent, Gaia), (g) geography (the anchors of `assets/data/world-anchors.yaml` within the fitted
  scale [0.95, 1.05] since pass S1 (s* 1.005 at S1-3; `distanceExempt` empty), distance, bearing and detour bands), (h) the travel matrix (rows T0-T10, T6b, the two basin
  rows; the seeds from the map's `world.basins`; T6's landing is a BFS in the anchor's hike mode, bounded by U; WR:
  `WRAP`, `questWrap.wrapInvariant`, the flat and wrapped labellings of walk, walk+canoe and ship equal, the line ends
  `; WRAP OK` on a wrapped world). WR: every neighbour loop steps through `worldWrap.stepTo` / `stepIndex`, so routes
  cross the seams; (g) stays planar; (d)'s line reports each stage's seam crossings and late-sea cells (`seam: ...`).
  `--mutate` adds the no-skip mutation suite (GT-1 to GT-37 + GT-5b and NW2's GT-40 to GT-43, `questMutateRows.ts`,
  and the generic elements); an uncaught element needs a `nonLoadBearing` entry (GT-43, `ice_neck` opened, is one by
  design).
- **The curve model** (`questCurve.ts`, `questExplore.ts`): no battles. It walks the witness of (a); each route cell in
  an encounter zone adds its per-step chance (`encounterChance / 256`, the zone's, else the map's; a legacy
  `encounterRate` as 1 / mean steps) times the mode's rate (canoe 1.0 since pass S1) and the stage's `grind` (>= 1.0
  in 0.5 steps, no upper cap since pass S1, D-S12), and the first time the walk enters a map other than the world map
  it explores it once: every walkable cell once, except the maps of `quest.yaml`'s `exploreTour` (the Marsh Cave, the
  Waterfall cave, the Sea Shrine, Mirage + Sky Castle; D-S5 variant M), whose exploration is their clear tour.
  `tests/balance/questCurve.test.ts` replays its `segments` with seeded battles (each boss in its band, Chaos's door
  in [38, 41], wipes per stage).
- **Commands.** `npm run quest` (assume mode), `npm run quest -- --strict` (every proof), `--mutate` (the mutation
  suite: the integrator's, once per batch; parallel, `--jobs N` (default min(6, cores - 2); `--jobs 1` is the serial
  in-process reference), about 16 min at 6 workers and 11.6 GB; it reads and writes the mutation cache, `--cache
  use|refresh|off`, `--audit N|all`, and prints `mutate: N jobs on W workers, wall S s, cache <hit|stored|miss>
  <fp12>`; one pool per machine (`/tmp/tf-quest-mutate.lock`); `QUEST_MUTATE_JOB_LOG=FILE` writes each job's
  wall time and peak heap; agents may run it when they edit a gate row or `nonLoadBearing`; its test,
  `tests/progression/questMutateWorld.test.ts`, is the heavy tier), `--stage S11` (from the stage's
  `entry`, with its ancestors' grants), `--only abc`, `--json FILE`, `--maps DIR` (a scratch compile's maps first),
  `--anchors FILE`, `--worst-canoe` (rows T0-T4 again with the canoe). The search stops at `MAX_STATES` = 3,000,000
  (`questSearch.ts`; the int-classic playtest-fix batch raised it to 4,000,000 while the Waterfall guardian's local
  flag stayed open at every later stage (S30 3,443,040 states, 7.1 GB); CS-L373 made it S21's grant
  `WATERFALL_GUARD_DEFEATED` and restored the cap (`--stage S30` 2,295,360); the state key is compact: flag and item
  bitsets): the full NW2 graph is 835,121 states (NW's was 1,348,366; `--stage S30`'s 2,096,640 at NW); `npm run quest -- --strict` takes about 2 min (115 s, 3.0 GB at
  NW2-INT) and runs with an 8 GB heap.
- **Saves (pass TD, the user's ruling 2026-12-21).** `SAVE_VERSION` 6 (the original's-scale world of pass S1) is the one
  version `SaveManager.load` reads: a save of any other version is refused with a logged error (the slot shows, it
  does not load). There is no migration, relocation or reset code: the NW-5 world reset, the NW2 and S1 relocations,
  the retired-map and renamed-flag tables and the verifier's `--from-reset` were deleted (their designs are in
  `docs/NATURAL_WORLD_PLAN.md` 5.3, `docs/NW2_EDITS_PLAN.md` 12 and `docs/STEPS_ORIG_PLAN.md` 5.7, as history). No save
  compatibility work is done until the user says the game is ready; a world change that moves places then bumps
  `SAVE_VERSION`. Tests: `tests/scenes/SaveLoadSlots.test.ts`, `tests/systems/boostsSave.test.ts`,
  `SaveCompatT4.test.ts` (the loader's charge clamp and level recompute).
