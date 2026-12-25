# Steps and encounters (pass S1)

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### Steps and encounters (pass S1, `docs/STEPS_ORIG_PLAN.md`)

Travel distances and random-battle rates follow the NES original; the curve is re-fitted so every boss is met at the base's
level and gold (`docs/steps_orig_base.json`). The plan's decisions D-S1..D-S13, every tranche's result and the "S1
decisions log" (each guardrail that tripped, with its measured value) are in the plan; its last section is the
end-of-pass findings report.

- **The original's rolls (D-S1, D-S10).** `EncounterSystem` rolls once per counted step: a battle when `rng() < p x multiplier`,
  `p = encounterChance / 256` of the step's zone (else the map's; `encounterProbability`, `src/systems/
  encounterChance.ts`), the multiplier the mode's rate (on foot and canoe 1.0) times the Encounters boost. No
  countdown, no minimum gap. `encounterChance` (integer 0-255) sits on `MapData` and `EncounterZone`; the legacy
  `encounterRate` ({min, max}) is read only for legacy sources (the frozen fixtures, the 1x `assets/maps/*.yaml` world
  and temple) as `p = 1 / mean`; a map or zone gives one or the other (`encounterValidation.ts`).
- **The chances (table 4.3).** World on foot and by canoe 10, by ship 6 (`modes: [ship]` zones; the original's 3 until PT3 R5, ruled 2026-11-30), airship 0; dungeon
  floors 8 (the Giant's tunnel and the Waterfall cave got tables, D-S2); the Sky Castle 5F 24; the Temple of the Past
  9 / 10 / 11 / 12 / 8 (floors 1-5); Cardia Deep's warrens 8 (D-S9); 0 in every town, castle, house, shop, the Western
  Keep, Matoya's, the Sage's and the Dwarves' caves, Sea Shrine B1 and the shrine of Chaos (since S1-5 every map has
  an `encounterChance`, quiet ones 0: `origTravel.test.ts`). A new map sets it in its layout script; a dungeon takes
  its region's `CHANCE` constant.
- **The targets (`assets/data/orig-travel.yaml`).** The original's figures (derived offline from the public disassembly; no ROM
  data): the world legs door to door (steps by mode), every dungeon's walkable cells, chests, story route (entrance
  to boss) and clear tour (every chest, stair and the boss, nearest neighbour + 2-opt), the windows (`tolerance`:
  0.85-1.15x, ±6 steps under 40, cells >= 0.8x, chests >= the original's minus max(1, 10 %)), the ruled exemptions
  (Melmond - Crescent; Cardia Deep) and each map's chance. Every entry is `enforce: true` since S1-5. `npm run travel
  [-- --json FILE] [--only id,...]` prints every row (the original, window, the game's value, battles; exit 1 on an enforced
  row out), measured on the compiled maps by `src/progression/travelMeasure.ts` (legs), `travelDungeon.ts`
  (dungeons) and `travelTargets.ts`; `tests/progression/origTravel.test.ts` gates it. A dungeon edit keeps its figures
  in window (more area, longer story, no chest removed: D-S3).
- **Route rules (D-S13, plan 5.3.5).** Each world leg (but the exempt one) is an `Approach` record in its region's
  spec (`leg`, `site`, `start`, `modes`, `side`, `orig_steps`, `orig_detour`, `barrier`): `world.py`'s `approaches`
  line (`worldgen/gates_route.py`, selftest `selftest_route.py`) checks the shortest path is in its window, its last 8
  steps come from `side` and it is forced by the named impassable barrier; its TS twin
  `tests/progression/origApproaches.test.ts` checks the compiled world (`compiledSide` where the compiled objects turn
  the last steps). `orig_legs` (`worldgen/gates_orig.py`) and `travelMeasure.legSteps` agree within max(6, 5 %)
  (`tests/data/origLegsAgree.test.ts`).
- **The grind fit (`scripts/grind-fit.ts`).** `npm run grind-fit -- --check docs/steps_orig_base.json` (every stage
  within ±0.5 level of the base and ±15 % start gold; part of a tranche's gates), `--fit S5,S6` (each named stage's
  `grind` in 0.5 steps from 1.0, no cap, closest to its base level, earlier stages held; prints every stage),
  `--base FILE` (writes the base) and `--estimate [--variant A|B|M]` (S1-0's feasibility weighting). It runs the curve
  once with a trace (`questCurveTrace.ts`) and replays it per grind vector. After a change to a dungeon, a world
  route or an enemy reward, re-fit the stages it touches and log any stage left at the grind floor 1.0 or outside its
  window (the balance-guardrails rule under Test Patterns).
