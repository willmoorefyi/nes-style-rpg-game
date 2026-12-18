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
  factors and their `CAP` are retired): `apply` writes FF1's `encounterChance` on the world source and every zone, 6
  for a `modes: [ship]` zone (PT3 R5, user ruling 2026-11-30: FF1's 3 doubled), else 10 (the world default 10); no `encounterRate` is left on the world. The balance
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
  `--from-reset` (NW-5, `questReset.ts`) runs proof (c) again from every stage's save-reset state (the party at
  `cornelia` on foot, the vehicles of `worldReset.resetVehicles`) and from 50 seeded mid-stage samples per stage.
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
  <fp12>`; one pool per machine (`/tmp/ff-game-quest-mutate.lock`); `QUEST_MUTATE_JOB_LOG=FILE` writes each job's
  wall time and peak heap; agents may run it when they edit a gate row or `nonLoadBearing`; its test,
  `tests/progression/questMutateWorld.test.ts`, is the heavy tier), `--from-reset`, `--stage S11` (from the stage's
  `entry`, with its ancestors' grants), `--only abc`, `--json FILE`, `--maps DIR` (a scratch compile's maps first),
  `--anchors FILE`, `--worst-canoe` (rows T0-T4 again with the canoe). The search stops at `MAX_STATES` = 3,000,000
  (`questSearch.ts`; the int-classic playtest-fix batch raised it to 4,000,000 while the Waterfall guardian's local
  flag stayed open at every later stage (S30 3,443,040 states, 7.1 GB); CS-L373 made it S21's grant
  `WATERFALL_GUARD_DEFEATED` and restored the cap (`--stage S30` 2,295,360); the state key is compact: flag and item
  bitsets): the full NW2 graph is 835,121 states (NW's was 1,348,366; `--stage S30`'s 2,096,640 at NW); `npm run quest -- --strict` takes about 2 min (115 s, 3.0 GB at
  NW2-INT) and runs with an 8 GB heap.
- **Saves (NW-5, plan 5.3, D-NW8; NW2-S; pass S1).** `SAVE_VERSION` 6 (`STEPS_SAVE_VERSION`, the FF1-scale world of
  pass S1; `NW2_SAVE_VERSION` 5, `NW_SAVE_VERSION` 4 is the first NW world; `ACCEPTED_VERSIONS` v1-v6, a v6 save loads
  as saved). A v1-v5 save that is not reset is relocated first by the pure `revalidateSteps`
  (`src/systems/worldSteps.ts`, data `assets/data/pre-s1-sites.yaml`: the base's entrances, docks and landings; host
  `loadRevalidate.ts`): on the world map the party goes to the new arrival of the pre-S1 entrance nearest its cell, on
  foot; inside a map it keeps its cell if reachable with its own flags, else `arrival`; a parked ship goes to the new
  dock of the nearest pre-S1 dock's id, an airship to the landing nearest its site; the field says "The world has
  changed." once; then the NW2 rules below run as a safety net (`tests/systems/worldSteps.test.ts`). A v1-v3 save is reset by the pure `resetSave` of
  `src/systems/worldReset.ts` (`LoadedSave.reset`): on the world map, or owning the ship (`BIKKE_DEFEATED`) or the
  airship (`AIRSHIP_RAISED`) wherever it is (Q4a), it loads at Cornelia's world entrance on foot (`LoadScene` sets
  `game.pendingEntrance = 'cornelia'`); its world-map vehicles become `resetVehicles(flags)` (the ship at the
  `a1_pravoka` dock spot, the airship at `a1_s_airship`); flags, party, items, gold and the rest are kept; the field
  shows "The world has changed. You stand before Cornelia." once. A save that owns neither and is inside another map
  keeps its place. Tests: `tests/systems/saveWorldReset.test.ts` (the 8 cases), `worldReset.test.ts`,
  `tests/progression/resetStates.test.ts`.
- **NW2 saves (NW2-S, `docs/NW2_EDITS_PLAN.md` 12, D-NW2-11: targeted, not a reset).** A v4 save loads as saved,
  marked `revalidate`; `LoadScene` (async; `busy` while it loads) reads the world map and, for a save inside a map,
  its way out (`wayOutSearch`: a BFS over open transitions to a world-map entrance, chains up to 8 maps) and runs the
  pure `revalidateNw2` (`src/systems/worldRevalidate.ts`, host `src/scenes/save/loadRevalidate.ts`): a ship off open
  water moves to an open dock in the party's component (foot, plus canoe with the canoe item), else the nearest; a
  party inside a map whose way out reaches no ship shore, airship or Cornelia gets its ship at that component's dock;
  an airship on rock or water moves to the nearest landing in the component, else `a1_s_airship`; canoe mode off
  River / Lake walks; a cell that admits neither mode, or a stranded component, takes the D-NW8 reset. `--from-reset`
  adds three relocated v4 saves (`questResetNw2.ts`: S10 in `dwarf-hall`, S16 in `ice-cavern-b1`, S6 at the keep).
  Tests: `tests/systems/worldRevalidate.test.ts`, `tests/scenes/loadRevalidate.test.ts`, `resetStates.test.ts`.
