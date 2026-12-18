# Agent Instructions — FF1-Style NES RPG

This document provides concrete instructions for AI agents working on this codebase. Read this before making any changes.

---

## Quick Reference

```bash
npm install          # Install dependencies
npm run dev          # Dev server at http://localhost:5173
npm run build        # TypeScript check + production build (tsc && vite build)
npm run play         # THE per-merge gate (TS2): build + the `play` tests + travel + sites, and `quest --strict` when the change touches world or quest data or the rules (scripts/play.sh; 135 s at TS2 with the quest step, about 80 s without)
npm run test:play    # The `play` test project alone: the tests that catch broken play (21 s, 432 files, 14,044 tests)
npm run verify       # The design-property suite, nightly or on demand (scripts/verify.sh; `-- --only <checks>`, `--walk`); report under `$TF_WIP_DIR/verify/` (about 1 h 20 min after the TS2 follow-up (gen/selftest.py 11 min on 6 workers, `build_map.py --selftest` 8 min; at TS2 it was 1 h 55 min, half of it gen/selftest.py))
npm run test:verify  # The `verify` and `world` test projects (part of npm run verify)
npm run test:fast    # Kept: play + verify projects (the old fast tier; test:fast 215 s cold, 182 s warm, 310 s at 2 workers)
npm run test:full    # Kept: every project (= npm test; part of nothing now: verify runs test:verify)
npm run test:world   # The heavy tier alone (tests/tiers.ts): the real-world mutation suite through its cache and questGraph
npm test             # = test:full (all tests)
npm run travel       # pass S1: every leg and dungeon of assets/data/ff1-travel.yaml against FF1's steps (seconds)
npm run grind-fit -- --check docs/steps_ff1_base.json   # pass S1: every stage within ±0.5 level / ±15 % gold of the base
npm run sites        # pass CS: the per-site solver (S1-S6) over every Classic site of assets/data/sites.yaml (seconds)
npm run sites:walk   # CS-1L (L8): the fresh-save browser walkthrough of every site (its own dev server on 5199, Playwright; about a minute a site; not in vitest)
```

**Always run `npm run play` after making changes** (TS2, `docs/TEST_SPEED_PLAN_2.md` 6), plus the tests of what you touched (`npx vitest run <paths>`, any project); it must pass clean before any work is considered complete. `npm run play` runs `npm run quest -- --strict` by itself when the change since `git merge-base HEAD mainline` (committed or not) touches world or quest data (`assets-src/maps/`, `assets/maps/`, the layout scripts, `quest.yaml`, `world-anchors.yaml`, `sites.yaml`, `ff1-travel.yaml`), `src/progression/**` or the field rules (`src/systems/fieldRules*`) (the user's ruling, 2026-12-12; `PLAY_QUEST=always|never` overrides). `--mutate`, `--from-reset`, `test:full`, the verify tests and the full determinism check are `npm run verify`'s, nightly; an agent may run `npm run quest -- --strict --mutate` when it edits a gate-table row or `nonLoadBearing` (its result lands in the shared mutation cache). Times: measured at TS2 on this machine (14 cores), default workers unless said, see "Test tiers" under Testing.

---

## Where things live (three places)

| Place | Holds |
|-------|-------|
| **This repo** (the game) | Code, data, assets and the source renders of live art, all tracked. A clean checkout passes every gate (`npm run play`, `npm run verify`) with no untracked input. |
| **The tools repo** `~/personal/terminal-fantasy-tools` | The tools round the game: the art-job tool `jobs/gdrive_jobs.py` (manifest `jobs/jobs.json`), the pack builders `packs/`, MSR `msr/`, HW `hw/`, the nightly `nightly/`, the specs `specs/`, old-pass tools `deprecated/`. `TF_GAME_REPO` points it at this checkout (its README). |
| **The work folder** `~/personal/terminal-fantasy-wip` (`TF_WIP_DIR`) | Verify reports (`verify/`), review pages (`review/<pipeline>/`), in-flight packs and renders (`packs/<pipeline>/`, `renders/<pipeline>/`), parked material (`archive/`). Nothing there is a source of truth; never commit from it. |

- Every tool of this repo writes its untracked output under `$TF_WIP_DIR` (default `$HOME/personal/terminal-fantasy-wip`, overridable by the environment): `scripts/verify.sh`, and the Python tools through `assets-src/gen/wip.py` (`wip_dir("review", "<pipeline>", ...)`). Never build a path under the home directory in code; `tests/data/wipDir.test.ts` fails on the old scratch folder's name.
- `~/temp/ff-game` (the old scratch folder) is retired. Paths under it in the pass notes below and in older plan documents are historical: a tool that was `~/temp/ff-game/tools/<x>` is in the tools repo, a job pack is parked under `$TF_WIP_DIR/archive/job-packs/<same path>` (deletable), the FF1 fact references are `docs/ff1-facts/` and the site design sheets `docs/sites/design/`.

---

## Project Overview

A Final Fantasy I (1987) homage built with PixiJS 8 + TypeScript 5.3 + Vite 5. Turn-based RPG with 4-member party, 6 base classes (upgradeable to 12), spell charge system, tile-based exploration, boss battles, vehicles, and data-driven content in YAML.

**All 18 phases are complete.** See `docs/PHASE_PLAN.md` for detailed plans and `docs/PROGRESS.md` for post-phase-18 improvements (battle decomposition, lazy loading, FEAR spell, battle UX).

---

## Architecture

### Core Design Principles

1. **Decoupled systems** — Battle logic has zero rendering dependencies. `BattleSceneDeps` interface lets the battle engine run without PixiJS.
2. **Injectable RNG** — `EncounterRng` and battle systems accept RNG functions for deterministic testing.
3. **EventBus** — Loose coupling between systems. Audio reacts to game events, not direct calls.
4. **Data-driven content** — All game content (items, spells, enemies, classes, shops, maps) loaded from YAML at runtime via `DataLoader`.
5. **Scene stack** — Push/pop architecture with `onPause()`/`onResume()` lifecycle hooks for layered UI. A scene with `transparent = true` (the inn) leaves the scene below it visible when pushed.
6. **Lazy scene loading** — `SceneManager.registerLazy()` with dynamic `import()` and factory caching. Only `TitleScene` is eagerly loaded; 10 other scenes are lazy-loaded, reducing the main bundle from 551KB to 430KB (−22%).

### Directory Map

```
src/
├── core/           # Engine: Game, SceneManager, AssetLoader, DataLoader, EventBus,
│                   #   InputManager, AudioManager, GameFlags, schemaValidation
├── battle/         # Combat: BattleStateMachine, SpellExecutor, DamageFormula, Elements,
│                   #   StatusEffects, BattleCommands, TurnOrder, EnemyAI, AIBehavior,
│                   #   BossAI
├── scenes/         # All scenes: Exploration, Battle, FieldMenu, Status, Equip, Item,
│                   #   Shop, MagicShop, Inn, Save, Load, GameOver, FieldMagic, FieldOrder
│   └── battle/     # Decomposed battle scene modules:
│                   #   BattleSceneTypes, BattleLayoutEngine, BattleDisplayManager,
│                   #   BattleFieldTargeting, BattleAnimationController, battleMessageUtils
├── systems/        # Game systems: EncounterSystem, EncounterTable, MapLoader,
│                   #   MapTransition, DialogManager, BattleTrigger, SaveManager,
│                   #   NPCInteraction, ItemEffects,
│                   #   ClassUpgradeSystem, VehicleManager, CutsceneManager,
│                   #   CutsceneRegistry
├── entities/       # Game objects: Character, Inventory, PartyManager, PlayerController,
│                   #   NPC, MovementMode
├── rendering/      # PixiJS: TilemapRenderer, Camera, SpriteAnimation, CollisionMap,
│                   #   PlaceholderTextures, CharacterAtlas, BattleArt
├── ui/             # UI: Window, Menu (with scrolling), DialogBox, TextRenderer,
│                   #   ErrorDisplay, SpellSelectionUI, ItemSelectionUI, QuantitySelector
├── data/           # Registries: ItemRegistry, SpellRegistry, ClassRegistry, ShopRegistry
├── types/          # Shared TypeScript interfaces (types/index.ts)
└── main.ts         # Entry point
```

### Key Interfaces & Types

All shared types live in `src/types/index.ts`. Key ones:

- `CharacterData` — character stats, class, equipment, spell charges
- `EnemyData` / `EnemyInstance` — enemy definitions and battle instances
- `SpellData` — spell definitions (level, type, effect, targeting, element)
- `ItemData` — items (weapons, armor, consumables, key items)
- `MapData` — tile maps with layers, NPCs, transitions (`effect: door` zooms into shop/house doors, `effect: whiteout` blows snow to white and back (CS-L184), `effect: warp` a teleport pad's pillar of light (CS-L205), otherwise fade), encounters (`encounters`, `encounterZones`, `encounterChance`: FF1's per-step chance out of 256, see "Steps and encounters (pass S1)"), `inspect` cells, `name` (the HUD label; no label when missing), `camp` (Tent/Cabin allowed; world map only) and `battleBackgrounds` (`default`, `terrain`, and per-encounter-zone `zones`)
- `ItemData.description` — the one-line text shown in the help bar (`src/ui/HelpWindow.ts`) of the item, equip, field-magic and shop screens. Shared UI: `HelpWindow`, the field menu's `PartyPanel` (`src/ui/PartyPanel.ts`) and the battle's `BattlePartyPanel` (`src/scenes/battle/`)
- `ItemData.prompt` — the confirm question before a party item (Tent, Cabin) is used; missing means "Use <name>?"
- `CharacterClassData.abbr` — the short class label (WAR, THF, WHM …) for tight UI; read it through `classLabel()` (`src/data/classLabel.ts`: slot strip, magic shop, save slots), which falls back to the full name
- `CharacterClassData.copyOf` — the classic class a copy class is an exact copy of (every class but the 12 classic ones; `docs/CLASS_BARBARIAN_PLAN.md` 17); the new-game pick screen shows "Plays as: <name>" on the class preview. `validateClassCopies` (`src/core/schemaValidationClasses.ts`, run by `DataLoader.loadClasses`) refuses an unknown, self, copy-of-a-copy, cross-tier or mismatched upgrade copy
- `ScriptedEncounter.npc` — the id of an NPC on the same map; talking to it starts the fight (Garland). `BossPhase.hits` / `attack` override the boss's hits and attack once its `hpThreshold` is crossed
- `KeyItemGate.message` — plain text, or a `ConditionalDialog[]` resolved on the story flags like NPC dialog (the bridge gate's line changes after the King's order)
- `MapData.rooms` (PT3-R, `src/types/rooms.ts`) — FF1 door rooms: `RoomDef = {id, rects: [x0,y0,x1,y1][], doors: {x, y, doorArt?}[], roof?}`; see "Rooms with doors" under Field engine notes
- `PartyManager.fieldLeader` (QOL leader) — the member the player chose (field menu > **Leader**, `src/scenes/FieldLeaderScene.ts`, after Order: one pick, no swap) to walk the field, a `Character` reference, so a later reorder keeps the same hero in front; `setFieldLeader(index)` (an index off the party clears it; removing the member clears it). The field sprite wears `fieldLeadMember(party)` (`src/scenes/exploration/FieldPlayer.ts`): the chosen leader while alive and not stone, else FF1's rule (the first living member, member 0 when all are down). The field menu's party panel marks that member `LEADER`; `ExplorationScene.refreshLeader` (E10) re-skins on resume. Saved as the optional `SaveData.party.fieldLeader` slot (no `SAVE_VERSION` change; a save without it loads with none chosen); the battle retry snapshot keeps it through `party.toJSON`; a new game has none. Vehicles and Mode 7 do not read it. Scenario `?mute=1&scenario=qol_leader`
- `SaveData.location` — the map's display name at save time; `SaveManager.getSaveSlots()` returns `SlotSummary` rows (location, members, gold, play time) for the Save/Load lists, with a label made from the map id for older saves
- `BattleSceneDeps` — decoupled battle scene dependencies
- `BattleCommand` — fight/magic/item/run commands
- `ElementalProfile` — per-enemy elemental weaknesses and resistances
- `EquipmentSlot` — weapon, armor, shield, helmet, hands (pass EQ: FF1's glove slot, gloves / gauntlets / ProRing; label "Hands"; a save from before it loads with Hands empty, no `SAVE_VERSION` change)
- Equipment (pass EQ, `docs/EQUIP_FF1_PLAN.md`): every gear item has NES FF1 stats, prices and job lists. `usableBy` names only FF1's 12 classic classes (warrior, knight, thief, ninja, monk, master, red_mage, red_wizard, white_mage, white_wizard, black_mage, black_wizard); a copy class equips as its `copyOf` source (`EquipmentRules.equipClassOf`, used by `Character.canEquip`), so never add a copy id to `usableBy`. FF1 effects: `bonusVsFamily` (a family or `all`) and `element` give attack +4 / hit% +40 (`PhysicalAttack.strongAgainst`); `resist` (elements or protection categories) works through `Character.hasTempResist`; `battleSpell` is cast free from the battle Item command while worn (`src/battle/itemCast.ts`, "<name> (worn)" rows)
- Shops (pass EQ, user ruling 2026-11-27): every shop sells exactly NES FF1's inventory, pinned by `tests/data/ff1Shops.test.ts` / `ff1Tables.ts`; the shops FF1 lacks (`melmond_item`, `dwarf_item`, `onrac_weapon`, `onrac_armor`) are `closed: true` with an empty inventory (the keeper talks, nothing opens). `tests/data/obtainability.test.ts` fails on any item no shop, chest, gift or cutscene gives. Kit rows are `{ gear, found?, spells }`: `gear` is bought (priced by `kitPrice`), `found` is chest gear equipped after it (`tests/data/kitSources.test.ts`)

### Data Flow

```
YAML files (assets/data/*.yaml, assets/maps/*.yaml)
  → AssetLoader.loadYaml() (fetch + yaml.parse)
    → DataLoader (typed loaders with schema validation)
      → Registries (ItemRegistry, SpellRegistry, ClassRegistry, ShopRegistry)
        → Game systems consume via registry lookups
```

---

## Coding Standards

### TypeScript Rules (Enforced)

- `strict: true` in tsconfig — no implicit any
- **Zero `as any`** in source code. Use proper types or specific type assertions.
- **No `@ts-ignore` or `@ts-expect-error`** — fix the types instead.
- **No silent catches** — every `catch` block must log or handle the error. This project had a critical white-screen bug caused by `catch { /* ignore */ }`. Never repeat this pattern.

### Naming Conventions

- PascalCase: classes, interfaces, types, enums (`BattleStateMachine`, `SpellData`)
- camelCase: methods, properties, local variables (`executeCommand`, `spellCharges`)
- UPPER_CASE: constants (`TILE_SIZE`, `NES_WIDTH`)

### Import Style

- Relative imports with `.js` extension: `import { Character } from '../entities/Character.js'`
- Type-only imports where possible: `import type { SpellData } from '../types/index.js'`

### File Size Guidelines

- Source files should stay under 250 lines. If a file grows beyond this, decompose it.
- Known exceptions being monitored (current lines / ceiling, measured at pass W INT; the TS ceilings are pinned by `tests/data/fileCeilings.test.ts`): `ExplorationScene.ts` 581 / 590 (at WR) (pass W moved its vehicles and NPC actions into `src/scenes/exploration/FieldVehicles.ts` and `FieldNpcActions.ts`), `BattleStateMachine.ts` 566 / 592, `BattleScene.ts` 541 / 594, `src/types/index.ts` 441 / 442 (pass EQ), `SpellExecutor.ts` 302 / 314 (pass EQ), `BattleAnimationController.ts` 304 / 308, `Character.ts` 270, and the Python `layouts/castle.py` 342 / 360 (PT3-B0 moved its barracks and treasury dressing to `layouts/castle_rooms.py`; the ceiling is pinned in `fileCeilings.test.ts`) and `layouts/cornelia.py` 323 / 355.
- Pass W: every file of `src/progression/`, the field rules (`src/systems/fieldRules*.ts`), `src/types/quest.ts`, `src/core/schemaValidationQuest.ts`, `FieldVehicles.ts`, `FieldNpcActions.ts`, the `layouts/world*.py` files and every `.py` under the region directories (`a1`, `elf`, `earth`, `fire`, `ordeal`, `water`, `wind`, `past`) stay under 250 lines, with no exceptions (`tests/data/questCeilings.test.ts`, which finds new files as they land).
- Also over 250 and not split: `src/core/schemaValidation.ts` (379; pass EQ moved `validateItemData` to `schemaValidationItems.ts`), and the tools `build_map.py`, `kit.py`, `map_selftest.py` and `stage_backgrounds.py` (255).
- `BattleScene.ts` was decomposed from 1,169 lines to ~508 lines by extracting 6 modules into `src/scenes/battle/`. This is the model for future decomposition.

---

## Data Files (YAML)

All game content is in YAML. **Never hardcode game data in TypeScript.**

### File Locations

| File | Contents |
|------|----------|
| `assets/data/items.yaml` | Weapons, armor, consumables, key items |
| `assets/data/spells.yaml` | White and black magic spells |
| `assets/data/enemies.yaml` | Enemy stats, rewards, elemental profiles |
| `assets/data/classes.yaml` | Character class definitions and stat growth |
| `assets/data/shops.yaml` | Per-town shop inventories |
| `assets/maps/*.yaml` | Tile maps, NPCs, transitions, encounter tables |
| `assets/data/audio-manifest.json` | Audio file paths (JSON, not YAML) |
| `assets/backgrounds/` | Battle background images (optional per encounter) |

### Cross-File Validation

`tests/data/crossFileValidation.test.ts` validates all cross-file ID references at test time:

- Shop item IDs → must exist in items.yaml
- Magic shop spell IDs → must exist in spells.yaml
- Encounter enemy IDs → must exist in enemies.yaml
- Item `usableBy` class IDs → must exist in classes.yaml
- Spell `element` values → must be valid ElementType
- Spell status effects → must be valid StatusEffect

**If you add/rename/remove any ID in a data file, run `npm run play` to catch broken references.** The validation suite will pinpoint exactly which reference is broken.

### YAML Gotchas

When editing YAML data files, watch for these pitfalls:

| Gotcha | Problem | Fix |
|--------|---------|-----|
| Norway problem | `no` parses as `false` | Quote it: `"no"` |
| Boolean coercion | `yes`, `true`, `on` → boolean | Quote strings: `"yes"` |
| Colons in strings | `name: Sword: Fire` breaks | Quote: `name: "Sword: Fire"` |
| Hash in strings | `name: Item #5` breaks | Quote: `name: "Item #5"` |
| Numeric strings | `id: 123` becomes number | Quote: `id: "123"` |

---

## Testing

### Test Structure

```
tests/
├── battle/         # Combat mechanics (damage, turns, AI, elements, status, magic)
├── core/           # Engine systems (scenes, input, events, data loading, audio, flags)
├── data/           # Cross-file data validation
├── entities/       # Characters, inventory, party, player controller
├── helpers/        # Shared test utilities (testUtils.ts with createMockGame)
├── integration/    # End-to-end battle flow tests
├── rendering/      # Camera, collision, tilemaps, sprites, placeholders
├── scenes/         # Scene-specific tests (exploration, battle, shop, equip, inn)
├── systems/        # Encounters, map loading, dialog, save, battle trigger
└── ui/             # Menus, dialogs, text, windows, quantity selector
```

Some tests are co-located with source:
- `src/ui/__tests__/textUtils.test.ts`
- `src/systems/__tests__/ItemEffects.test.ts`
- `src/systems/__tests__/EncounterRng.test.ts`
- `src/data/__tests__/ItemRegistry.test.ts`

### Test Patterns

- **Injectable RNG**: Battle tests pass deterministic RNG functions. Use `() => 0.5` or similar for predictable results.
- **Shared mocks**: `tests/helpers/testUtils.ts` exports `createMockGame()` and `createMapData()`. Use these instead of creating ad-hoc mocks. Their input mocks have `holdOff: vi.fn()`.
- **Balance bounds**: `tests/balance/` (`garland.test.ts`, `zones.test.ts`, `fieldPacing.test.ts`, `chaos.test.ts`) drive the real `BattleStateMachine` over seeded runs (`tests/helpers/battlePolicies.ts`, `balanceData.ts`; Chaos: `tests/helpers/chaosBattle.ts`, 400 seeds per policy, the level-40 `chaos_forms` party asserted first). Each bound sits at least 3 points from its measured value, given in the test name; re-measure after any enemy, item or formula change. **D-C7-19:** a round-count bound keeps a margin of at least 2 rounds instead (the 3-point rule cannot apply when the bound is the target itself, e.g. Chaos's median rounds in [10, 15] at 12). Invariants are asserted exactly and labelled "invariant" in the test name.
- **Balance guardrails (standing rule, user 2026-11-29)**: balance guardrails (boss level bands, start gold, price walls, grind values, loot / XP / gold bounds) never block a build. When one trips, re-baseline it with its measured value or relax it minimally, with a note (in the test name or a comment), log it in the pass's decisions log (pass S1: "S1 decisions log" in `docs/STEPS_FF1_PLAN.md`) and report it at the end. Real defects (broken behaviour, determinism, soft-locks, unreachable content, uncaught mutation elements) are still fixed, never relaxed.
- **Scratch code stays out of the repo**: measurement sims, probes and browser scripts run from a copy outside the worktree (e.g. `/tmp/<agent>/sim/`, a copy of `src/` with symlinks to `node_modules` and `assets`, run with `vite-node`); `git status` must show no scratch file before a commit.
- **No private member access**: Don't use `as unknown as` to access private fields. Test through public API.
- **Schema validation tests**: `tests/core/schemaValidation.test.ts` tests the data validators.

### Test tiers (TST, TS2)

Three vitest projects (`vitest.workspace.ts`) built from one list, `tests/tiers.ts`, and two gates (TS2, `docs/TEST_SPEED_PLAN_2.md` 6; every file's suite and why: `docs/TEST_SPEED_PLAN_2_FILES.md`):

| Tier | Command | What | Time (at TS2, default workers) |
|------|---------|------|------|
| play | `npm run test:play` | every test file not matched by `VERIFY_DIRS`, `VERIFY_GROUPS` or `HEAVY_TESTS`: the tests that catch broken play (a crash, a bad reference, a missing asset, a map that does not load or connect, a broken save) | 21 s, 432 files, 14,044 tests |
| verify | `npm run test:verify` (with world) | `VERIFY_DIRS` (`tests/progression/`, `tests/quest/`, `tests/balance/`, `tests/sites/`) and the files of `VERIFY_GROUPS`, each group with its reason (art pixels, site and world rules, FF1 fidelity, balance, art geometry) | about 15 min with the world tier on a mutation-cache miss |
| world | `npm run test:world` | the files in `HEAVY_TESTS`: `tests/progression/questMutateWorld.test.ts` (through the mutation cache) and `questGraph.test.ts`; forks with an 8 GB heap | a cache hit: the audit 287 s (inside test:full); a miss 895 s |
| (aliases) | `npm run test:fast` = play + verify; `npm run test:full` = `npm test` = `vitest run` = all three | | test:fast 215 s cold, 182 s warm, 310 s at 2 workers; test:full 320 s with a mutation-cache hit |

| Gate | Command | What | Time |
|------|---------|------|------|
| play | `npm run play` (`scripts/play.sh`; extra args go to vitest, e.g. `-- --maxWorkers=2 --minWorkers=1`) | `npm run build`, `test:play`, `npm run travel`, `npm run sites`, and `npm run quest -- --strict` when `git diff --name-only $(git merge-base HEAD mainline)` plus the untracked files touch the quest paths (`QUEST_PATHS` in the script: `assets-src/maps/`, `assets/maps/`, `assets-src/tools/layouts/`, `assets/data/{quest,world-anchors,sites,ff1-travel}.yaml`, `src/progression/`, `src/systems/fieldRules*`; `PLAY_QUEST=always|never`, `PLAY_BASE=<rev>`); every step runs, then a summary | 135 s at TS2 with the quest step, about 80 s without |
| verify | `npm run verify` (`scripts/verify.sh`; `-- --only tests,strict,mutate,reset,grind,detfull,m7,layouts,gensel,mapsel`, `--walk` adds `sites:walk`, `--jobs N`, `--out DIR`) | `test:verify` (with `REBUILD_CACHE=refresh`), `quest --strict`, `--strict --mutate --jobs 6`, `--strict --only c --from-reset`, `grind-fit --check`, `build_map.py --check-determinism overworld` (full), `mode7_atlas.py --check-determinism overworld`, every layout script (`run_layouts.py`) and `git diff --exit-code assets assets-src/maps`, `gen/selftest.py --jobs <N>` (its sections in a process pool, below), `build_map.py --selftest`; writes `$TF_WIP_DIR/verify/<date>T<time>-<sha8>/report.md` (status, wall, peak RSS, first failure lines per check; the range since `last-green`) and a log per check, appends to `latest.txt`; exit 1 on a failure | about 1 h 20 min after the TS2 follow-up (gen/selftest.py 11 min on 6 workers, `build_map.py --selftest` 8 min; at TS2 it was 1 h 55 min, half of it gen/selftest.py) |

- **Who runs what (TS2, the user's ruling 2026-12-12).** **An agent**, before a handoff: `npm run play` and the tests of what it touched (`npx vitest run <paths>`, whatever project they are in). After a map or layout edit also that map's compile and `git diff --exit-code assets-src/maps` for its script; after a world change `world.py`, the compile and `build_map.py --check-determinism --changed overworld` (TS-D; it falls back to the full check by itself). `npm run play` adds `quest --strict` on a world, quest or rule change; for `--stage` work run the stage gate too. An agent may run `npm run quest -- --strict --mutate` when it edits a gate-table row or `nonLoadBearing`, or any `npm run verify -- --only <check>` its change is likely to break. **The integrator, once per merge batch** (every merge into `mainline` is a batch, a single branch or a hotfix too), on an integration branch `int-<batch>` cut from `mainline`: (1) merge the branches, re-run `world.py` and the touched layouts, full-compile the world if it changed; (2) when the world changed, `build_map.py --check-determinism --changed --base <batch base> overworld` and `mode7_atlas.py --check-determinism overworld`, `git diff --exit-code assets assets-src/maps`; (3) `npm run play` (its quest rule sees the whole batch: the merge base is the old `mainline`); (4) fast-forward `mainline` to `int-<batch>` and record the figures. `--mutate`, `--from-reset`, `test:full`, the verify tests and the full determinism check are no longer batch steps: **the nightly** runs `npm run verify` on `mainline` (below). When a play step fails, find the branch, drop it from the batch, send it back and re-run; `mainline` never holds a failing `play` batch. A red nightly is fixed or reverted within a day: the report names the range since the last green run, and `git bisect start <sha> <last green>; git bisect run scripts/verify.sh --only <check>` finds the batch (each batch is one fast-forward, so a day has a few). Pass `-- --maxWorkers=2 --minWorkers=1` to `npm run play` when other heavy processes share the machine.
- **The nightly (TS2).** The tools repo's `nightly/nightly-install.sh install` (`~/personal/terminal-fantasy-tools`; the scripts left this repo at the closeout) loads the launchd user agent `dev.ffgame.verify` (`~/Library/LaunchAgents/dev.ffgame.verify.plist`, 02:30; a missed run starts at the next wake). It runs that repo's `nightly/nightly-verify.sh`, which skips on battery, re-executes itself under `caffeinate -i -s`, takes `$TF_WIP_DIR/verify/.nightly.lock.d`, keeps its own worktree `.claude/worktrees/nightly` detached at `mainline` (reset and cleaned each night) with its own `node_modules` (`npm ci` when `package-lock.json` changes; it no longer clones `assets-src/gen/cache` or `gen/refs`: everything the gates read is tracked), exports `TF_WIP_DIR` to `scripts/verify.sh`, skips a `mainline` that is already green, runs `scripts/verify.sh` (once more on exit 144) and posts a macOS notification (green, or red with the report). It never touches the main checkout's files, its `node_modules/.vite` or port 5173 (no dev server; `--walk` is not used). Logs: `$TF_WIP_DIR/verify/nightly.log`, `launchd.*.log`. **Turn it off:** `nightly/nightly-install.sh uninstall` (then `git worktree remove .claude/worktrees/nightly` to free the disk); `status` shows it and the last results, `run` starts it now. Manual run without the power check: `nightly/nightly-verify.sh --now`.
- **The guard.** `tests/timingReporter.ts` fails a run when a `play` file is over `FAST_FILE_BUDGET_S` (90 s; `TEST_FILE_BUDGET_S=<s>` overrides, `0` turns it off): move its heavy part into a verify or heavy file. A new verify file goes into a `VERIFY_GROUPS` entry (or under a `VERIFY_DIRS` directory), a new heavy file into `HEAVY_TESTS`, each with its reason; anything else is `play`. `tests/tiers.test.ts` checks every listed file exists, sits outside the verify directories and is listed once. `TEST_TIMINGS=/tmp/<agent>/t.json` writes every file's timings, slowest first, with the tasks' `meta`. A run that includes `questMutateWorld.test.ts` prints `questMutateWorld: cache hit <fp12> (audit S s)` or `cache MISS <fp12> (live run S s on W workers)`.
- **The yaml parse cache (TS2-1).** Under vitest, `import ... from 'yaml'` resolves to `tests/helpers/yamlParseCache.ts` (the `test.alias` of `vite.config.ts`): `parse(text)` without options or reviver is keyed by sha256 over the text, the `yaml` version and the V8 version, and its value (v8-serialized) is stored in `<git common dir>/ff-cache/yaml-parse/` (shared by every worktree, `FF_YAML_CACHE_DIR`) and memoised per worker (256 MB cap); a text with an error or warning always parses live, `FF_YAML_CACHE=off` turns it off. The game, the scripts and the verifier outside vitest are unchanged. Every other `yaml` export is the library's own. Test `tests/helpers/yamlParseCache.test.ts`.
- **Why one file is heavy.** Before TST, a full run took 58 min (3507 s with 2 workers), and one file was 57 of them: `questMutate.test.ts` ran the real-world mutation suite (`quest --mutate`) twice, plain at collect time and `--strict` in a test, about 28 min each (69 s of gate-table rows, the rest the generic elements, each re-proving (a), (b) for every stage, (c) and (e) on the 192x192 world). Every other file is small: the next slowest are `questGraph.test.ts` 35 s (the real world's (a)-(c)), `questLate.test.ts` 10 s, `questCurve.test.ts` 8 s, then nothing over 6 s; the region walks (`tests/quest/**`) take 1-4 s each and the balance suites (`chaos.test.ts`, 400 seeds per policy, included) under 1 s each. So the whole-world proofs, the region walks and the balance bounds stayed in the fast tier (TST); since TS2 they are `verify`.
- **What changed (TST).** The mini-world half of the mutation tests stays in `questMutate.test.ts` (verify since TS2); the real-world half moved to `questMutateWorld.test.ts` (world). The `--strict` variant reuses the plain variant's mutated checks inside one run (a mutated context is never strict and is built only from the base world, late data, stage and state cap), and since TS also across runs: the **mutation cache** (`questMutateCache.ts`, `<git common dir>/ff-cache/quest-mutate/<fp>.json`, shared by every worktree) keys the raw check outputs by a fingerprint of every file the verifier reads (recorded where read, `questInputs.ts`), its esbuild code closure, the options, Node / yaml / esbuild and a salt. A hit re-derives both variants from the cached raw runs with the current code, checks them against the stored results, and re-runs every light job plus one heavy job picked by the fingerprint live (`QUEST_MUTATE_AUDIT=<n>|all`); a miss runs the suite live and stores it. The raw runs are computed by a pool of `worker_threads` (`questMutatePool.ts`; 4 workers inside vitest, `QUEST_MUTATE_JOBS`), the derivation stays serial (`questMutateSuite.ts`: plan, compute, derive). `QUEST_MUTATE_CACHE=refresh` forces a live run that overwrites, `off` neither reads nor writes. No assertion, bound or seed count changed.
- **The rebuild cache (CS-L374).** A test that runs a Python `--check` rebuild (a cutter re-cutting a committed sheet from its tracked renders and comparing it byte for byte: `siteTexturesCs2Rebuild`, `-Cs3`, `-Cs4`, `-Ice` (two checks), `-Classic` (twelve packs, in parallel), `classicPropsA`) calls `rebuildCheck` / `rebuildCheckAsync` (`tests/helpers/rebuildCache.ts`) instead of `execFileSync`. A miss runs the check through `tests/helpers/rebuild_trace.py`, an audit hook that records every file it opened for reading and every directory it listed under the worktree and the home directory (the script, every repo-local module it imports, the recipe, the renders, the pack json and layout, the committed png and json it compares against; the interpreter's own prefix and site-packages, `__pycache__` and writes left out), and only on exit 0 with `OK` in its output stores `<git common dir>/ff-cache/rebuild/<cmd>.json` (shared by every worktree): a sha256 over the command, every recorded file's contents, every recorded directory's listing, Python / Pillow / numpy / PyYAML, the tracer's source and `REBUILD_CACHE_VERSION`. A lookup recomputes that key from the recorded files as they are now (one memoised Python version probe per worker): equal is a hit, `rebuild cache hit <key12> (<cmd>)` on the console and no Python run; any edit to a render, recipe, cutter, shared module or committed sheet, a new file in a listed directory or a new library is a miss. `REBUILD_CACHE=off` always runs and stores nothing, `refresh` runs and overwrites; `npm test` / `npm run test:full` set `REBUILD_CACHE=refresh` (`npm run verify` and `npm run test:verify` too: the nightly's run is always live, and warms the cache for the agents' runs). Measured at CS-L374 (2 workers on a loaded machine): fast tier 597 s cold, 511 s warm; the six files' time 136 s -> 1.9 s. Test `tests/helpers/rebuildCache.test.ts`. A new `--check` rebuild test should use the helper.
- **Pools.** The default `threads` pool with isolation is kept, and no script forces a worker count. `--no-isolate` was measured on the fast tier: 98 s instead of 128 s, but 15 tests in 6 files fail on state shared between files, so it is not used.

### Sprite review files (user ruling 2026-12-12)

- Review sprites as flat PNGs: one PNG per character showing all its poses at once, each labelled, nearest-neighbour upscaled.
- Background black or magenta (#FF00FF).
- All of a batch's review files go in ONE folder, `$TF_WIP_DIR/review/<batch>/` (the work folder), with no subfolders.
- No GIF-only reviews (a GIF may sit beside the PNGs). For `<class>@hw` heroes: `python3 -I assets-src/gen/hero_hw_poses.py <classes> --out "$TF_WIP_DIR/review/<batch>" [--weapon ID] [--before-after]`.
- Weapon-holding pose batches (how each `<class>@hw` hero holds every weapon family it can equip) follow
  `docs/sop/hw-weapon-pose-review.sop.md`: a scripted matrix and sheets, at most two adversarial review passes and
  one data-only fix round, and the run always publishes its previews to `$TF_WIP_DIR/review/<batch>/`.
- Weapon placement follows "Weapon placement rules: the current set (consolidated 2026-12-13)", D-HW40 in
  `docs/HERO_WEAPON_PLAN.md`; it wins over every earlier entry. The data is `assets/data/weapon-motion.yaml`
  (`weaponHands`, `midGrip`, `idleHold`, `groundRule`, the hammer carry hold `carryGrip`). The checks are the weapon
  lint's visibility error (`hero_weapon_lint.py` V1) and the tests under `tests/scenes/battle/weapon/`. Review batches
  follow `docs/sop/hw-weapon-pose-review.sop.md`.
- Rod copies per weapon type (D-HW42 in `docs/HERO_WEAPON_PLAN.md`): a class whose recipe jobs carry `rods:` has no hold table; its body comes from the sword rod copy, each type copy gives only angle and fist place (`gen/hero_hw_types.py`), and its atlas `bladeHold` is groups only. The knight is the first; after a change to its frames re-record `hero_hw_frames.py reimport knight`.

### Running Tests

```bash
npm run play                                # The per-merge gate (before a handoff)
npm run test:play                           # Just the play tests
npm test                                    # All tests (= test:full)
npx vitest run tests/battle/               # Just battle tests
npx vitest run tests/data/crossFileValidation.test.ts  # Just data validation
npx vitest --watch                          # Watch mode
```

---

## How to Add Common Things

### New Item

1. Add entry to `assets/data/items.yaml`
2. If sold in a shop, add the item ID to the shop's `inventory` in `assets/data/shops.yaml`
3. Run `npm run play` — cross-file validation will catch any broken references

### New Spell

1. Add entry to `assets/data/spells.yaml` with `id`, `name`, `level`, `type` (white/black), `effect`, `targeting`, `power`, `element`
2. If sold in a magic shop, add the spell ID to the shop's `inventory` in `assets/data/shops.yaml`
3. Run `npm run play`

### New Enemy

1. Add entry to `assets/data/enemies.yaml` with stats, rewards, elemental profile
2. Add the enemy ID to encounter tables in the relevant map YAML (`assets/maps/*.yaml`)
3. Run `npm run play`

### Editing a 2x Map (generated sources)

Most compiled maps come from Python layout scripts, not hand-written YAML. Each script writes its sources into `assets-src/maps/` with a `GENERATED by ...` header; edit the script, never the generated YAML:

| Script (under `assets-src/tools/layouts/`) | Writes |
|--------|--------|
| `world.py` | `overworld.yaml`, the whole 256x256 world (see "The world (pass NW)" below): the region specs `world_specs/<region>.py` (with each region's `content` hook, `world_content.py`) through the generator `tools/worldgen/`, the content and the writer (`world_source.py`), the checks (`world_checks.py`, `worldgen/gates*.py`, `prewalk.py`, `a1/world_a1_checks.py`) and the step-mean scaling (`world_balance.py`); the only writer of the world source. `overworld.py` is a shim that runs it |
| `cornelia.py` | `cornelia.yaml` (the walled royal city, its gates and edge exits) |
| `interiors.py` | the ten house interiors `cornelia-house-<name>.yaml` (scholar, fisher, farm, knight, weaver, gardener, family, apprentice, tavern, shrine) and the six shop and inn maps (`cornelia-weapon-shop`, `-armor-shop`, `-item-shop`, `-white-magic`, `-black-magic`, `-inn`) |
| `castle.py` | `cornelia-castle.yaml`, `-2f`, `-tower`, `-cellar` |
| `cornelia_gates.py` | nothing on its own: the gate dressing `cornelia.py` places (turrets on the wall bends and beside every gate, the `town/gates` arches over the south gate, the inner gatehouse and the north postern) |
| `stubs.py` | the stub maps of canon ids no tranche has built yet (`stubs.py --check all` must print `stubs: 0 left`; since INT none are left) |
| `a1/town_pravoka.py`, `a1/town_pravoka_rooms.py` | A1: `pravoka` and its 6 houses and 6 shop / inn maps (`pravoka-house-*`, `pravoka-*-shop`, `-white-magic`, `-black-magic`, `-inn`); `a1/matoya.py`: `matoya-cave` |
| `elf/town_elfheim.py`, `elf/town_elfheim_rooms.py` | ELF: `elfheim`, its castle (`elfheim-castle`, `-castle-chamber`), the vault, 6 houses and the shops; `elf/keep.py`: `western-keep-1f`, `-2f`; `elf/marsh_b1.py` .. `marsh_b3.py`: `marsh-cave-b1` .. `-b3` |
| `earth/dwarf.py`, `earth/giant.py`, `earth/sage.py` | EARTH: `dwarf-hall` (Nerrick's canal, Smyth's forge for S31), `giant-tunnel`, `sage-cave`; `earth/town_melmond.py`, `earth/town_melmond_interiors.py`: `melmond` and its houses (Dr. Unne's among them) and shops; `earth/cavern_upper.py`, `cavern_lower.py`: `cavern-earth-b1` .. `-b5` |
| `fire/town_crescent.py`, `fire/town_crescent_rooms.py` (+ the library `fire/town_crescent_circle.py`) | FIRE: `crescent` (54x64; since playtest 2026-12-03 the Circle of Sages stands in the town's Sages' Grove, through a turreted gap in the north wall up a signposted lane from the Star Walk; entrance `grove`; the islet map `crescent-circle` is retired: `src/systems/retiredMaps.ts`; scenarios `w_cre_lane`, `w_cre_grove`), its houses and shops; `fire/gurgu_upper.py`, `gurgu_lower.py`: `gurgu-b1` .. `-b5`; `fire/ice_b1.py` .. `ice_b3.py` (+ `ice_common.py`, a `ClassicFloor`; playtest fix 4, below "Classic dungeons on the site path"): `ice-cavern-b1` .. `-b3` |
| `ordeal/citadel.py`, `ordeal/cardia_deep.py` (+ `cardia_people.py`) | ORDEAL: `citadel-1f` .. `-3f`; `cardia-deep` (pass CD: the dragon great village; `bahamut-cave` / `-lair` retired) |
| `water/town_onrac.py`, `water/town_onrac_interiors.py` | WATER: `onrac`, its houses and shops; `water/caravan.py`: `caravan-camp` (the bottle, 40000 G); `water/waterfall.py`: `waterfall-cave`; `water/shrine_b1.py` .. `shrine_b5.py`: `sea-shrine-b1` .. `-b5` |
| `wind/town_gaia.py`, `wind/town_gaia_interiors.py` | WIND: `gaia`, its houses, shops and `gaia-spring`; `wind/lufenia_town.py`, `lufenia_interiors.py`, `lufenia_homes.py`: `lufenia` (48x44 since LUFENIA, 2026-12-04: the star-court, the senate forum, the scholars' quarter, the sky-watch garden, the terraces; streets in sky-marble) and its 7 houses and shops; `wind/mirage_floors.py`: `mirage-1f` .. `-3f`; `wind/sky_lower.py`, `sky_upper.py`: `sky-castle-1f` .. `-5f` |
| `past/past_upper.py`, `past/past_lower.py` | PAST: `past-temple-1` .. `-5` and `past-chaos` (the Chaos door) |

The `*_common.py`, `*_people.py`, `*_homes.py`, `*_shops.py` and `*_site.py` files of a region are libraries of those scripts (a town's `town_<t>_site.py` is its overworld site, pasted by its region's world module). Each generated source names its script in its `GENERATED by ...` header.

`temple-of-fiends.yaml` is generated by `a1/temple.py` (since pass S1; CG-2 added FF1's Mystic Key room). Object
options added in R and U:
- deco `behind_rows: k` (QOL walk-behind, `tools/walk_behind.py`; the **default** since pass TDR, user ruling 2026-12-04: "any standing sprite that is multiple rows tall should allow the main character to walk 'behind' it on the 2nd+ row") — every deco two or more rows tall on a non-world map draws its rows but the last over characters and keeps them walkable, the base row blocks (a house ridge's behaviour), unless it sets `behind_rows` itself (`behind_rows: 0` is the opt-out), sets a layer option (`above`, `above_rows`, `walkable_rows`, `on_wall`, `on_water`, `passage`, `waterline`, `offset`), is `block: false`, or its family is in `walk_behind.EXCEPT` (not standing, each with its reason: beds, the dragon nest, the mine cart, ice floes, cave mouths) or `walk_behind.ROWS` (fewer rows: Cornelia's market hall, a building's facade). A `fountain` object takes 1. World maps take no default (every object there is a landmark symbol at map scale). A top cell stays solid where its ground blocks, on an NPC / inspect / entrance / transition cell, where no entrance reaches it, or where opening it would join cells over 8 steps apart (`walk_behind.settle`). Test: `tests/data/walkBehind.test.ts` (any 2+-row standing object without an opt-out has walkable upper rows); previews `?mute=1&scenario=qol_wb_fountain | qol_wb_pillar`.
- deco `passage: true` — the deco's above rows may cover a walkable cell (a gate arch over a road); only the arch's drawn opening is walkable, the jambs block.
- deco `style` — a `RECOLOR` entry in `build_map.py`, e.g. `pale_stone` (the bridge debris), `bright`, `brighter` (value x1.5, the temple icon).
- deco `waterline: n` (WL) — a moored boat partly under water: on an `on_water` deco with no above rows, the art below native px row n (from the top of its parts grid) is baked as a 4x4 ordered dither (8 of 16 pixels kept, thinning to 4 of 16 by 24 px down) of the art mixed toward its shape in the water's hue, with a 1 px light ripple on row n; 15-bit colours, binary alpha (`tools/waterline.py`, its selftest also runs in `build_map.py --selftest`). Set on the Onrac submarine (62 of 96: the conning tower and upper hull above), the Onrac fishing boat (84 of 96) and the Pravoka brig (134 of 144); the frigate vehicle is its own sprite.
- patch `art_ground` (FX-R) — the patch overlay is painted as this legend char instead of `ground` (same terrain only), e.g. the canal's stone-banked `~` over Water `o`.
- `layouts/world_dress.py` (FX-R) — `scatter()` dresses a town icon with seeded 1x1 copses, bushes and stones (offsets, gaps, `collide: alpha`; the door's sides stay solid, the gate stays reachable): Melmond, Onrac.
- A peak drawn near a chunk border reaches into the next chunk, so editing mountains in a chunk beside another region's chunk can repaint it. Check the changed chunk files against `world.py --owned-chunks <region>` after a compile.
- **Dungeon props (DPU, user ruling 2026-12-07).** All 51 props of `props_ar` are now the user's ChatGPT renders (`gen/user_art/dungeon/`, seven sheets from `~/temp/ff-game/dungeon_packs/`, decoded by `gen/dungeon_user.py` over `gen/user_grid.py`, which since DPU lets a figure of its footprint's full height sit on the bottom row instead of shrinking it; `CLEAN` clears a render's solid background behind a prop, the crystal cluster's); same cells and footprints, each lit prop's flame mask re-derived from the new art by `prop_cut.flame`, the room doors re-cut from the new doorways by the compiler; collision unchanged on every map (cell collision). The Bedrock sheet is `_retired/props_ar_v1/`; what follows describes its picks.
- **Dungeon props (AR, AR-P2).** 51 Bedrock props of art pass AR (50, plus pass CD's `drake_brazier`, purpose `ar_dragon`, approved 2026-11-22: a prop's `approved` / `purpose` options go to its record only) (user rulings 2026-11-21: AR-P's usable picks, the weak-but-usable chains, bog lantern, fire idol, robot husk, gold skull, 2x2 bookshelf and the ice block, and the re-rolls of the wall torch (a sconce on stone, `torch_ultra_11`) and the cobweb (thick threads, `web_ultra_23_k`)) in `gen/approved/dungeon/props_ar.{png,json}`, re-cut offline from the render cache by `python3 -I assets-src/gen/prop_cut.py` (`--check`: the committed sheet rebuilds; `--native DIR`; the picks, cut options and flame rects are `gen/prop_spec.py`; its cache renders are tracked, so it runs in any worktree). Cells `ar_<id>_<r>_<c>`; `tools/kit_props.py` loads them into every kit (code-drawn placeholders while the sheet is missing) and bakes a torch-like prop without its flame's tongue pixels (the runtime draws them). The maps are dressed by one table, `layouts/props_ar_maps.py` (`DRESS`: map id -> (prop, x, y)), which `common.Room.write` applies through `layouts/props_ar.py` `place`: a wall prop (torch, chains, cobweb, portcullis, iron door, bar gate) on two-row wall-face cells (`on_wall`), a tall floor prop with its upper rows on the face behind it (else `above_rows`), and every lit prop also gets its `flame` ambient entry. 321 props on 40 dungeon maps (playtest fix 4 took the Ice Cavern's 14 out of `DRESS`: its layouts place theirs) (PT3-R2 dropped the keep 2F's fake iron door beside the reliquary's real door; KEEP redressed the Western Keep as a ruin) (Cardia Deep's 50 since pass CD; every floor of Marsh Cave, the Western Keep, the Cavern of Earth, the Giant's Tunnel, Gurgu, the Sea Shrine, the Waterfall Cave, the Sky Castle, the Mirage Tower, the Temple of the Past, the Citadel and Cardia Deep). As dressing the portcullis, iron door and bar gate swap no art; the room doors (below, "Rooms with doors") are cut from the same three props at half size. Tests: `tests/data/arProps.test.ts`.
- **Beds (PT3-B, `docs/PLAYTEST_PT3_PLAN.md` R6).** Every bed is the full-length 2-cell bed: `Room.long_bed(x, y)` (`layouts/common.py`) puts `bed_long_top` at (x, y) over `bed_long_bottom` at (x, y + 1), below-layer art inside its two cells (no lift, no above rows), and blocks both cells (85 beds on 42 maps; `tall("bed", ...)` and `TALL_TOP["bed"]` are gone). The parts are `gen/approved/interior/bed_long.{png,json}`, built offline from the approved bed in `furniture.png` (never edited) and `elf_prince`'s head by `python3 -I assets-src/gen/bed_long.py` (`--check` rebuilds byte for byte; whole-row blanket repeats, source colours only), with the variant `bed_long_prince_top` / `_bottom` (the prince asleep, eyes closed). The Elfheim chamber's bed is `bed_long_prince` while `PRINCE_AWAKE` is unset and the patch `elf_prince_bed` (art: the plain bed; terrain Wall, so both cells block set and unset) once it is. Tests: `tests/data/longBeds.test.ts`, `bedLong.test.ts`. A ChatGPT pack for real art (single, double, sick bed, the prince asleep) is in the tools repo's `specs/pt3_packs/beds/`.

After an edit:

```bash
python3 -I assets-src/tools/layouts/world.py              # regenerate the source(s) (the world: world.py; a map: its script)
python3 -I assets-src/tools/build_map.py overworld        # compile (validates; fails on any map-check error; takes the world-compile lock itself)
python3 -I assets-src/tools/build_map.py --preview overworld 20 30 40 45 /tmp/crop.png --grid --collision
```

Re-running every layout script must leave `git diff --exit-code assets-src/maps` clean (the scripts are deterministic), and `build_map.py --check-determinism --changed overworld` must pass (TS-D, `det_changed.py`: only the chunks whose digest differs from the base commit's, `git merge-base HEAD mainline` or `--base REV`, under both seeds at once, plus the working-tree files of those chunks and every other chunk file byte-equal to the base's; it falls back to the full check by itself on a compiler-closure, kit-art, runtime or size change or 120+ painted chunks, and `--full` forces it; `--serial` runs the two seeds in turn). A map without chunk digests takes the plain `--check-determinism <id>`.

### The world (pass NW)

Plans: `docs/NATURAL_WORLD_PLAN.md` (pass NW, rev 3.2; every tranche's result in its sections 11-16) and its edits
`docs/NW2_EDITS_PLAN.md` (pass NW2, rev 3: the gorges, Mount Duergar, the dock audit, the northern hikes, taiga, save
v5; the tranche results and the INT result at its end), on `docs/WORLD_PLAN.md` (pass W: the progression S0-S31, the
gates, the verifier proofs) and `docs/QUEST_PLAN.md`. Pass PT3's world work (the stray ford, natural ranges, the
sea rate 6/256, harbours; rev 2.1 and its "PT3-W result") is `docs/PLAYTEST_PT3_PLAN.md`.

- **Size.** The world map `overworld` is 256x256 cells (`layouts/world_api.py`: `WORLD_W`, `WORLD_H`, `CHUNK` 16, so
  256 chunks), one whole-world generator, no region boxes and no act-1 frame (NW-5 removed `A1_ORIGIN`,
  `world.frames`, `shiftA1`, `Game.pendingFrame` and `worldOffsetOf`). Cornelia's south-gate arrival is
  `CORNELIA_NW` (146, 155); every other anchor's target is `CORNELIA_NW + S_STAR x ref` (s* 1.0 since pass S1: FF1's
  scale; the reference offsets of `assets/data/world-anchors.yaml` are FF1's real offsets, but for the ruled dwarves,
  Ice Cavern, Sarda and Bahamut). The region specs keep their Cornelia-relative geometry and are scaled by `GEOM_K` =
  1 / 0.86 in one transform at `world_specs.load()` (`world_specs/scale.py`; every record field classified in
  `scale.FIELDS`, `worldgen/selftest_scale.py`); act 1 is never scaled.
- **The wrap (pass WR, `docs/WORLD_WRAP_PLAN.md`; its result at the end).** The world map is a torus, as FF1's: every
  mode steps from x 255 to 0 and y 255 to 0 (and back). `MapData.wrap: true` is written by `world.py`
  (`world_source.py`) and passed through by the compiler; the schema allows it only on a streamed baked map of whole
  chunks, so every other map (and the legacy 64x64 overworld) stays flat. One pure module, `src/systems/worldWrap.ts`
  (`canonCell`, `canonOf`, `cellIndex`, `stepTo`, `stepIndex`, `isStep`, `wrapDelta`, `nearestImage`, `SEAM_MARGIN`),
  does the maths for the game, the field rules and the verifier. Cells are canonical everywhere but in drawing:
  `fieldStep`, `canEnter`, `cellReader` and `modeAfterStep` canonicalise at the top, the lookups (`baseTerrain`,
  `gateAt`, ...) stay strict. The seam is open ocean (D-WR-2): `world.py`'s gated `wrap` line (`worldgen/gates_wrap.py`:
  every edge cell Water, no land within `SEAM_MARGIN` 4 of an edge, the components on foot, by canoe and by ship equal
  with and without the seam, patches off and on) and `seam_zones` (the ship zones on both sides of each seam of one
  `SEA_CLASS`, report-only: a sea cell keeps its zone, Q4 (b)); the compile's `check_seam` (`map_checks_wrap.py`: `wrap`
  needs `sealed_edges`; the seam's 1-px colour step against the interior chunk lines, `seam: x 5.7 (interior max 6.7),
  y 7.3 (7.7)`). The user's ruling (2026-11-22): S21's band is [25, 29] (the wrapped witnesses reach L29.2) and the
  plan's fallback seam zones (F-WR) are not used. Relocation (`worldRevalidate`, `worldReset`, `MapTransition.safeSpawn`) and
  proof (g) stay planar. `build_map.py --preview` reads a wrapped map mod W (`--preview overworld 240 90 272 120 ...`)
  and `--grid` marks the seam in magenta. Seam spots `fir_s_seam_e`, `elf_s_seam_s`, `wat_s_seam_nw` (docks at sea) and
  `wnd_s_seam_landing`; previews `?mute=1&scenario=wr_ship_east | wr_ship_south | wr_air_corner | wr_air_land |
  wr_parked`. Tests: `tests/systems/worldWrap.test.ts`, `tests/entities/playerWrap.test.ts`,
  `tests/rendering/wrapImages.test.ts`, `tests/scenes/wrapField.test.ts`, `tests/scenes/mode7/mode7Wrap.test.ts`,
  `tests/progression/wrapWorld.test.ts`, `tests/data/worldWrap.test.ts`; `python3 -I assets-src/tools/worldgen/selftest_wrap.py`.
- **Act 1** is generated with the rest round its pins: `layouts/a1/world_a1_pins.py` (the source since NW-5; derived
  by NW-3 from pass W's world) holds every act-1 site, door, gate, patch cell, spot, object, inspect cell and road
  point **Cornelia-relative** (world = CORNELIA_NW + rel; pass W's cell + (54, 44)), and `a1/world_a1_checks.py` its
  promises (the bridge the only way off the peninsula, the tomb only over the east footbridge, Pravoka's channel, 2
  key-item gates, the walks at FF1's steps: `FF1_WALKS` 65 / 104 / 83 / 109 within 0.85-1.15x, measured 68 / 111 / 86 /
  100 at S1-3, 68 / 105 / 88 / 102 at PT3-W; D-S3 replaced pass W's walks). Act 1's encounter tables stay in
  `overworld_zones.py` (the fields, the map default) and `a1/world_a1_zones.py`; its zones' cells are
  `a1/world_a1_nw.py`'s.
- **Regions** (`world_api.REGIONS`; prefix): `a1`, `elf`, `ert` (EARTH), `fir`, `ord`, `wat`, `wnd`. A region owns
  content, not ground: its spec `world_specs/<region>.py` (continent polygons, ridges, wall lines, passes, corridors,
  roads, climate hints, islands, pins, spots) and its `content(g, meta, ctx)` hook (objects, inspect, NPCs, zones,
  backdrops; `world_content.py`). Each land cell belongs to its continent's region, each sea cell to the nearest
  land's (`worldgen/owners.py`); the source carries `regions.<r>.raster` (the chunks holding r's cells) and
  `world.py --owned-chunks <r>` lists them. Pass W's door offsets of the regions outside act 1 are frozen in
  `world_specs/today_doors_data.py`. Two seas: the inland `aldi` (docks `a1_pravoka`, `elf_port`, `ert_dwarf`) and the
  `ocean` (`ert_melmond`, `fir_crescent`, `fir_ice`), joined by the `canal` patch (CANAL_OPEN, a saddle across the
  isthmus).
- **The composer.** `python3 -I assets-src/tools/layouts/world.py` (`--metrics`, `--json FILE`, `--check`, `--out
  FILE`, `--owned-chunks <r>`) merges the specs, runs `tools/worldgen/compose.py` (shape, relief, hydro, climate,
  stamps, roads, finish (seal, jogs), owners) at preset B, seed 1987, places the content, resolves the spots, writes
  FF1's encounter chances (`world_balance.py`, below) and writes `assets-src/maps/overworld.yaml`. It prints one line per
  check of plan 3.8 and exits 1 on a failure: `world`, `basins` (aldi .., ocean ..; canal joins), `docks`, `walls`
  (W_west, W_isthmus, W_arm, W_south, W_east with their minimal water cuts), `barriers` (`spine`, `western_range`,
  `duergar_range` and `ice_neck` by foot and canoe, `crescent_ring` and `ice_ring` by foot; minimal cuts >= 3),
  `routes` (the pinned canoe rivers; no unpinned river crosses a foot-only ring), `north` (the north continents are
  their own walk+canoe components), `landings` (grass only; every airship-only anchor has one within U 50 steps in its
  mode), `straits`, `prewalk` (S0-S14: every required entrance on foot from the stage's starts), `act1`, `walks`,
  `detours`, `pins`, `coverage` (every walkable / canoe cell in a zone of its owner region; act 1's fields are the map
  default), NW2's `canoe_gates`, `gorges`, `relations`, `duergar_south`, `hikes`, `dock_towns` and `taiga_share`
  (below), pass S1's `ff1_legs` (each leg of `ff1-travel.yaml` on the source's ground, `worldgen/gates_ff1.py`) and
  `approaches` (the route rules, below), PT3's `fords` (`worldgen/gates_fords.py`: every `=` cell has water on both flanks of its crossing, but the `world.fordExempt` cells (the act-1 bridge patch, jetty, footbridges, Pravoka's quay, the harbour piers of `meta["piers"]`); `hydro.crossing` bridges a river only where every flank is river, else the crossing is filled as grass, a `dry tail` ford cut; `tests/data/worldFords.test.ts`), PT3's `ranges` (`worldgen/gates_ranges.py`: over every range's cells, `meta["range_zone"]`, no straight `m` / non-`m` edge along a row or column over 8 cells (edges facing a pinned route's river exempt) and no range of one width over 10 cells; `tests/data/worldRanges.test.ts` checks act 1's mainland), PT3's `berths` (`worldgen/gates_berths.py`, below), then G-NW1 (no straight coast run over 6), G-NW2 (coast index >= 30), G-NW3 (no land-class run over 6 on a
  chunk line), land (in [33,000, 40,000] since pass S1, D-S11; 33,126 at S1-3; 33,005 at PT3-W, 5 above the floor), the
  exemptions (cap 600; 440 at S1-3, 465 at PT3-W) and the jogs. A failure names its rule, region and cells. Selftests:
  `python3 -I assets-src/tools/worldgen/selftest.py` (synthetic specs, locality, determinism, two composes in one
  process independent (the shared `Template` is never mutated: act 1's walls and the ranges' cells, an `Approach`'s
  barriers, are `meta["named"]`), NW-0's gates on the world) and `selftest_gates.py` (each check fails on its mutated
  fixture; PT3's `fords`, `ranges` and `berths` fixtures in `selftest_pt3.py`; `selftest_route.py`, the
  `approaches` cases, also runs on its own). Snow `n` and taiga `t` (TerrainType 13 / 12; D-NW9, D-NW2-4):
  walkable (taiga at forest's speed), no ship or canoe, the airship lands on grass only (`fieldRulesVehicles.ts`).
  NW2-T: taiga where `cold > T_TAIGA` (0.25, `worldgen/climate.py`) plus `cold` hints (WATER, WIND); `world.py`'s
  `taiga_share` gates it at >= 30 % of WATER / ORDEAL / WIND walkable non-snow land (`TAIGA_MIN`). Art (AR-T2): the
  AR sheet's `taiga` (lifted out of the near-black) and `snow`, with `conifer_clump` edges (the build_map fallbacks
  and `_speckle` are retired); 1x `tiles_cold.taiga`; battle backdrop `dark_forest`; a `tundra` backdrop key is refused.
  Taiga's share at NW2-INT: 34.5 % (1,903 of 5,514 cells).
- **Massif ranges (PT3 R3, `docs/PLAYTEST_PT3_PLAN.md` item 3).** `worldgen/massif.py` (called by `relief.massifs`
  after `carve`; seed `1987 ^ 0x4D41`) draws every wall line, barrier ridge, act-1 range and gorge bank as a natural
  massif: a centreline warped by 2-octave value noise (peak 1.5 cells, wavelength 14), a 2-cell impassable core (a
  wall's or barrier's own forced band, moved by the warp, never clipped by a corridor: it never was), flanks of
  0-3 cells per side (wavelength 18, 40 % bare, the edge sampled at a cell-scale jitter), spurs every 12-20 cells
  (3-6 long, 45-80 deg), ends tapering over 3 cells into scattered peaks, forest skirts at 35 % on grass. Flanks,
  spurs and tapers never paint the keep mask (act 1's kept cells, corridors, sites and doors, docks, spots), act 1's
  `KEEP_RECTS`, routes, passes, lakes or water. Act 1's former straight walls are `A1_RANGES` polylines in
  `a1/world_a1_pins.py` (Matoya's cliffs a horseshoe open to the south; only Pravoka's scarp and the temple hollow's
  floor stay kept in `TEMPLATE`, `A1_WALLS`); an `Approach` names them like any barrier. The fallback for a failing
  window, approach, walk or track is a `spec.Shrink(line, points, steps)` (flanks narrower, no spur, core untouched;
  in use: `ert_giant_spur` along Melmond's track, `bank:R-ice` along the Frost Shore's walk, Matoya's hollow); decisions D-W3-1..10 in the plan's "PT3 decisions log".
- **Harbours (PT3 R4, `docs/PLAYTEST_PT3_PLAN.md` item 7, Rev 2.1 "R4 berth invariant").** Every dock has a harbour:
  `worldgen/harbour.py` stamps the table `layouts/world_harbours.py` (`HARBOURS`, one `Harbour` record per dock,
  relative to its stamped cell) right after `stamps.docks`: a 3x4 bay of Water carved into the coast, open on the sea
  by a short mouth, a cobble quay `:` round its head (and the side-wall cells nearest it), a 2-cell plank pier `=`
  (`meta["piers"]`, exempt from `fords`). A record that would touch a kept cell, a site or its door, a pinned route or
  the canal, or carve a bay / pave Water in a wall line, massif or gorge bank, raises (the table is fixed). Pravoka's
  (`hand`) is drawn in act 1's template (`a1/world_a1_pins.py`, inside `KEEP_RECTS`); only its quay is paved. A
  dock stays `{id, x, y, basin}`: (x, y) is now the bay's **canonical berth** beside the head quay (where the ship is
  parked and every verifier reader looks; spots of kind `dock` follow), and the optional `berths` (`Dock.berths`,
  `src/types/quest.ts`, schema in `schemaValidationQuest.ts`) are the bay's other Water cells beside the quay or the
  pier. Only `fieldRules.dockFor` reads `berths`: the ship disembarks from any berth and stays parked there. The
  gated `berths` line (`worldgen/gates_berths.py`; TS twin `tests/systems/fieldRulesBerths.test.ts`) keeps the
  verifier's canonical-only model honest: with the patches off and on, each berth is in its canonical berth's ship
  component and faces only the canonical berth's walking component, never a gate, transition or patch cell (the
  source's patch records). Berths per dock at PT3-W: a1_pravoka 6, elf_port 5, ert_dwarf 5, ert_melmond 6,
  fir_crescent 5, fir_ice 5 (canonical included). Dressing (`world_harbours.content`): a non-blocking mooring post at
  each end of a mouth and a moored fishing boat where a 3x2 box of open water fits (not by elf_port; Pravoka has the
  brig). A harbour's cells are its dock's region (`owners.claim`; Pravoka's kept rectangle is a1's), its quay edges
  beside the bay exempt (at most 20 per dock), every cell frozen against the jogs; `straits` measures a harbour's
  lane from just off its mouth (`r["lane"]`). Saves: no `SAVE_VERSION` change (a ship on a paved cell moves to the
  canonical berth by `worldRevalidate`'s rule 1). Tests: `tests/data/harbours.test.ts`,
  `tests/systems/fieldRulesBerths.test.ts`, `tests/systems/harbourRevalidate.test.ts` (all six quays). Preview:
  `?mute=1&scenario=pt3_harbour_pravoka` (the brig at a quay berth, `a1_s_pravoka_berth`). Decisions D-W4-1..6.
- **NW2 geography (`docs/NW2_EDITS_PLAN.md` 4-7; the checks run only over the records the specs declare: `Gorge`,
  `Hike`, `Relation`, the barrier seeds).**
  - **Gorges (D-NW2-2, -3).** Gurgu `fir_volcano` (177, 203) is reached only by canoe from Crescent's dock: Crescent
    Lake, then the **Cinder Gorge** (R-volcano, 51 route cells, walled by the Cinder Wall ridge; 54 forced canoe steps,
    39 pass cells, E_canoe 2.16). The Ice Cavern `fir_ice` moved to the tip of Crescent's peninsula (214, 108), inside
    the foot-only `ice_ring` (the Rime Hollow, snow floor); the ship sails up the western channel to the new ocean dock
    `fir_ice` (205, 119) on the Frost Shore (zone `fir_tundra`), then the canoe climbs the **Rime Gorge** (R-ice, 47
    cells; 47 forced canoe steps, 32 pass cells, E 1.88) to the Rime Tarn. `ice_neck` closes the peninsula south of the
    tip on foot and canoe. `gorges` needs >= 26 forced canoe steps (M), >= 12 pass cells (N) and E_canoe >= 1.0 (the
    canoe's 0.5 rate counted, so `fir_rivers` is capped at 0.75); `canoe_gates`: neither site on foot from any start,
    both by foot+canoe, `fir_ice` not without its dock.
  - **Mount Duergar (R3).** The dwarves `ert_dwarf` moved north of the canal into the mainland's west lobe
    (door (92, 114), spot `ert_s_dwarf` (92, 115)); its Aldi dock `ert_dwarf` is the harbour east of it (canonical
    berth (96, 114), berths (97, 114), (98, 115), (96, 116), (97, 116), the bay's mouth east; PT3-W4). `duergar_range`
    (a massif since PT3-W3 on the centreline x about 109-112, y 95-122, `earth.DUERGAR_RANGE`, the north coast to the
    Aldi) walls the lobe off from Matoya on foot and canoe; `duergar_south` proves the lobe and the keep
    apart with the canal patch off. The old south isthmus is empty EARTH land; its cove is closed. S4's and S10's dock
    `nonLoadBearing` entries are gone (both docks are load-bearing); GT-42 proves the range (proof (e)).
  - **Dock audit (R4).** `dock_towns`: each town that needs a dock (no airship by its `bandStage`, its gate not on foot
    from Cornelia) has one in a basin the ship reaches then, its gate within 12 steps (PT3-W, from the harbours' canonical
    berths): elfheim `elf_port` 6, dwarf `ert_dwarf` 4, melmond `ert_melmond` 10, crescent `fir_crescent` 2.
  - **Hikes (R5, D-NW2-1/9/12).** Five northern sites have no landing within K 25 steps (foot+canoe) and one within
    U 50 in their mode (`world-anchors.yaml` `hike:`, read by both sides): Onrac and the caravan share the south-coast
    meadow (`wat_s_onrac_airship` (53, 85), `wat_s_caravan_airship` (52, 85); d 27 / 34 and 26 / 35), the waterfall the
    east downs (`wat_s_waterfall_airship` (85, 55), canoe mode, 26 / 35), the Mirage a north oasis in the sands
    (`wnd_s_mirage_airship` = `wnd_s_sky_airship` (191, 43), 32 / 34), Lufenia the east coast (`wnd_s_lufenia_airship`
    (243, 70), 27 / 31). `worldgen/hikes.py` fills the grass inside the floor (taiga, sand, swamp or forest by climate)
    and stamps the landing meadow; `hikes` checks d and E_hike >= 1.0. Gaia and Bahamut keep their landings. **The
    Citadel of Trials is the sixth hike** (CS-L360, classic playtest fix 2026-12-12: FF1's walk in, no parking at the
    door): `ord_citadel: walking` in `hike:`, `Hike("ord_citadel", "ord_s_citadel_airship")` in `world_specs/ordeal.py`;
    the heath round the gate is the hike's forest, the meadow (`ord_meadow` (110, 53), landing (110, 52), d 26 / 28) is
    on the heath's west edge, and the Roc's Eyrie (cs17) moved beside it (door (108, 50), `ord_s_eyrie_airship` = the
    Citadel's landing; it was 11 steps from the gate, which no floor of 25 allows). Scenario `w_cfb_citadel_air`.
- **Compile.** `python3 -I assets-src/tools/build_map.py overworld` (under the world-compile lock, one at a time;
  NW2-INT: 236 s, peak footprint 14.6 GB; AR-T2 (the ecotone painter): 335 s, 15.0 GB) writes the 256 chunks
  (palette-indexed PNGs, `build_map.save_chunk`: 38.8 MB at AR-T2, 43.9 MB of RGB before), the patch overlays and
  the Mode 7 atlas (`mode7.png` 3072x3072 at 12 px per cell, `mode7_low.png` 2048x2048 at 8 since WR, a power of two; the runtime and the dev pilot read `cellPx` from `mode7.json`).
  A map over 192x192 cells is painted in bands of 64 rows (`build_map.BAND_*`, byte-equal by chunk locality). Gates:
  `build_map.py --check-determinism --changed overworld` (TS-D; the full `--check-determinism overworld`, about 7 min
  and 13 GB, is the fallback and the integrator's `--full`), `mode7_atlas.py --check-determinism overworld`, and re-running
  `world.py` leaves `git diff --exit-code assets-src/maps` clean. A source with rasters compiles in **chunk-digest
  mode** (`terrain/region_chunks.py`): `build.chunks` per chunk; `--region r` repaints r's raster plus every chunk
  whose digest differs from the base's (at most `PAINT_LIMIT` 160 painted chunks, ring included). The compiled map's
  `build` also holds `runtime` (Python, Pillow, numpy) and `compiler`, the digest of the **compiler closure**
  (`terrain/closure.py`: every module under `assets-src/` a compile loads, with the lazily imported ones of
  `LAZY_IMPORTS`; a compile that loads a module outside the pre-compile closure fails, so add it there), the runtime
  and the kit art. Since OWA-D the kit art in that digest is only the art the compile **looked at**: `kit.Kit.track()` records every part / material / approved lookup (found or not) and the compiled map stores them as `build.art_reads`; `compiler_digest(kit, reads)` hashes just those, so a town-kit image the world never reads (TDU's props) no longer marks the world stale. A compile that walks a whole kit table falls back to hashing the whole kit and prints where (`art reads: a compile walked ...`). `art_reads_selftest.py` (in `build_map.py --selftest`) proves the reads complete: the organic selftest world and four real maps recompile byte for byte with a kit cut down to their recorded names. A new memo over kit art must key on everything it looks up (see `terrain/peaks.py`).
- **Terrain painting (AR-T2).** `tools/terrain/` paints the organic ground from the AR sheet (`kit.AR_SHEET`;
  `ecotone.tex_name` prefers `ar_<m>`, then the kit's own, then a fallback such as `beach` -> sand, so placeholder
  kits still compile). The partition is unchanged except the clamped cell core, now a disc of `CORE_R` 9 px
  (`base._core`; the metrics still read the 28 px square). On top: `@b` macro textures by low-frequency noise
  (`ecotone.macro`); water by depth (`water.depth`: shallows -> deep in clustered steps, foam at 2.2 px, a 3 px bank
  shadow under N / W shores; the sea draws `shallows` / `ar_ocean`, rivers and lakes the calm `water_calm_shallow` /
  `water_calm`, handing over to the sea's colours within 2 cells of it); a beach on grass / sand / swamp meeting the
  sea (none on snow); the land ecotones of `bands.py` (dry grass and tufts at the desert, drifts at snow and taiga,
  scree at the mountain foot lifted to the ground's luma (W14), a mud fringe at swamps), 4 px earth banks; cold
  ranges (mountain cells within `bands.COLD` 6 cells of snow or taiga) in `mountain_cold` and `_cold` peak variants
  (`kit.RECOLORS["cold_rock"]`); `conifer_clump` taiga edges, `ar_tree_clump` forest edges; the lit NW rim and the SE
  shadow on mountain and taiga; every px snapped to 15 bits. Band noise is evaluated on each band's bounding box
  (`ecotone.band`), so the painter stays local (the region and chunk-digest selftests pass unchanged). Retunes: the
  selftest's `classify` / `foothill_share` take `organic` (the classic comparison reads the kit's own textures) and
  read every texture the organic painter uses (`metrics.textures`); the W14 dark-px case runs on the scree band (the
  Bayer foothill haze, `sand_band` and the old beach / bank / shallows code are gone); no threshold changed.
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
- **Cardia Deep (pass CD, `docs/CARDIA_PLAN.md`; brief `docs/DRAGON_CITY_BRIEF.md`).** Cardia works as in classic
  FF1: a cave on Bahamut's isle and on the north, east, stack and west islets (`ordeal/world_ordeal_nw.py` `_mouth`,
  `DOOR_ISLES`; the hermit's islet has none, ruling R1), each a door one step north of its entrance into **one** map,
  `cardia-deep` (72x60, `layouts/ordeal/cardia_deep.py` + `cardia_people.py`): five wild warrens (zone
  `ord_deep_warrens`, the old cave's `CAVE_FIGHTS` at 24-36 on 198 walkable `%` cells) through ward arches into a
  quiet village of nine districts round the Wyrmhall, Bahamut's Court at the top of the Processional; every stair
  leads back to its own islet, and the Sea Gate stair to `ord_bahamut` is the map's first transition (NW2's
  `wayOutSearch` takes the first). The doors come from `world_specs/later_doors.py` (`DOORS`, and `RETARGET` re-points
  pass W's frozen Bahamut door; `today_doors_data.py` stays frozen), the landings are the spots
  `ord_s_{north,east,stack,west}_airship`. `bahamut-cave` and `bahamut-lair` are retired: a save inside one loads at
  `cardia-deep` `bahamut_gate` / `court` (`src/systems/retiredMaps.ts`, applied first in `SaveManager.load`; a v1-v3
  save that owns the airship still takes the D-NW8 reset). S19 is unchanged but for `maps` / `walk`. Airship only (S17
  on). Previews: `?mute=1&scenario=cd_court | cd_isles | cd_warren` (and `w_ar_lair`, `w_ar_ember`). Tests:
  `tests/quest/ordeal/ord_o_sites.test.ts`, `ord_o_world.test.ts`, `tests/systems/retiredMaps.test.ts`.
- **The Western Keep as a ruin (KEEP, playtest 2026-12-03).** FF1's keep is a ruined castle whose only residents are
  bats and Astos: `elf/keep.py` has no courtiers, guards or mirror king; 1F holds only its two chests, 2F its chests,
  the false king and Astos (one cell, the boss set-up unchanged). Cracked mossy flags (`ar_temple_floor`), fallen
  masonry `%` (walkable `ar_temple_rubble`), broken and toppled columns (the temple kit's `tpillar_broken`, `fallen_l` /
  `_r`), gargoyle plinths (`fiend_statue`), cobwebs, chains, bones; lit torches only by the throne; the second throne
  is a broken grey one with an inspect cell. Since CS-L340 / CS-L342 the crown cutscene's `fight: astos` starts the battle
  at once, and since CS-L331 / CS-L342 no line after Astos names Matoya (no next-step hints after a boss); the eye ->
  Matoya pointers are Elfheim's `elfheim_matoya_hint` and Matoya's own stolen eye (`tests/data/herbChainHints.test.ts`).
  Bats are to come (keep.py's docstring names their spots; no bat sprite yet).
  Preview: `?mute=1&scenario=ar_keep | pt3_keep_ruin`.
- **Tests of the world.** Act 1: `tests/quest/a1/` (`a1Pins`, `a1Sites`, `a1Walks`, `nwA1.ts`), the regions
  `tests/quest/<r>/<r>_o_world.test.ts` (FIRE's `fireWorld.test.ts`) on the committed source and its owner grid,
  `tests/data/worldSource.test.ts`, `worldGates.test.ts`, `tests/progression/worldAnchors.test.ts`; NW2's
  `tests/data/canoeGorges.test.ts` (the gorge figures with the canoe's rate) and the hike d / E checks in
  `tests/quest/water/wat_o_world.test.ts` and `tests/quest/wind/wnd_o_world.test.ts`; FX-S's
  `tests/data/northHikes.test.ts` (`world.py`'s `hikes` line: K 25 / U 50 from `world-anchors.yaml`'s `hike:`, the
  five sites' floor and cap) and `tests/data/dockTowns.test.ts` (`dock_towns`, re-derived from quest.yaml, plus plan
  6's other dock sites, `fir_ice` canoe-only through its own dock), both over `tests/helpers/worldGrid.ts` (the
  source's ground with `gates.with_patches`' patches, BFS) and each failing on a mutated world or input. Pass W's world
  source and anchors are frozen in `tests/fixtures/passW/` (never edit them): the act-1 pins and the regions' kept ids
  and rosters are compared with them.
- **Landmark art** below gives pass W's cells for the icons; on the NW world each icon is placed by its door offset.
- **Landmark art (OWA, user ruling 2026-12-06).** Every icon of the three landmark sheets is now the user's own ChatGPT render: seven sheets from the packs in `~/temp/ff-game/ow_packs/` (tile grid and door tiles marked in each reference), tracked in `gen/user_art/landmarks/<pack>.png` and decoded on their exact pixel grid by `gen/landmark_user.py` over the shared `gen/user_grid.py` (piece count, uniform blocks, footprint fit, an integer shrink if drawn too big; the props of TDU use the same decoder), into the same cells and footprints (`landmark_cut.py` builds them, `--check` and the gen selftest re-import byte for byte). Doors, `walk_cells`, the boats' waterlines (134 / 62 / 84) are unchanged; the volcano smoke moved to the new crater, art px (28, 18) (`fire/fire_tables.py` `SMOKE_AT`). The Bedrock sheets are `_retired/landmarks_lm*_v1/`; what follows describes them and their placement.
- **Landmark art (LM-INT, LM4-INT, LM5-INT).** Every `kit.py` LANDMARKS entry has approved Bedrock art, from three
  sheets (`kit.LANDMARK_SHEETS`): `gen/approved/overworld/landmarks_lm.{png,json}` (passes LM / LM2),
  `landmarks_lm4.*` (pass LM4) and `landmarks_lm5.*` (pass LM5: the Western Keep and the Citadel of Trials); cells
  `<name>_icon_<r>_<c>`, 48 px; per landmark the render's cache key, model, seed, pass and the cut and pixelize
  settings. All are re-cut offline from the render cache by `python3 -I assets-src/gen/landmark_cut.py`
  (`SPEC` / `SPEC4` / `SPEC5`; `--check`: every committed sheet rebuilds; `landmark_pix.py` holds the cutter, with LM4-INT's
  `sea_y` (the painted sea round a town's walls) and `drop` (fractional rects cut away, Pravoka's pier), and WL's
  `oval` / `oval_top` (the ground outside an ellipse round a walled town, below a row, is cut away: Melmond's and
  Crescent's renders run their ground off the frame, which left the icons flat-cut; `tests/data/wlArtFixes.test.ts`
  fails on a straight edge over a quarter of a town icon's height)). The renders
  of live art are tracked (`assets-src/gen/cache/<key>.png`); superseded and never-picked renders are parked in
  `$TF_WIP_DIR/archive/render-cache-unused/`.
  `kit.load_kit` puts their cells over the code-drawn placeholders in **every** kit; the placeholders remain only as
  the fallback while a sheet is missing. LM-INT added the 1x1 `tuft` (Gaia's fold; the `tuft` part stays the
  compiler's grass speckle). LM4-INT added the town icons `town_melmond` 4x3 (x 38-41, y 111-113), `town_onrac` 5x3
  (26-30, 36-38), `town_pravoka` 3x3 (130-132, 98-100; user ruling 2026-11-19, WORLD 2.5), `town_elfheim` 3x3,
  `town_crescent` 3x3, `town_gaia` 3x2 (150-152, 12-13) and `lufenia` 4x2 (150-153, 44-45; it replaced the two
  domes), the boats `brig` 4x3 (Pravoka (34, 35)), `fishing_boat` 3x2 and `submarine` 4x2 (Onrac (14, 37), (39, 26)),
  and `bell_tower` (Onrac), `lighthouse` (the world (138, 98) and Pravoka (41, 10)), `mirage_tower`,
  `standing_stones` (the Circle's islet) and `hermit_hut`. A town icon covers its whole ICON box with
  `collide: alpha` and its door as a `walk_cells` cell; where the art's cell beside a door is near-empty sky, a
  `tree_clump` part stands in it (Elfheim's top corners, Melmond's top-right) so the door keeps one way in (OW-2).
  WL dropped the two windmill decos beside Gaia's icon (it draws its own windmill); a `tree_clump` deco
  `gaia_door_west` (149, 13) blocks the door's west side.
  QW (playtest 2026-11-22): Melmond's door is the icon's east cell [3, 1] while its art's wall gate faces south, so
  `earth/world_earth_nw.roads` lays worn dirt tracks (ELF's router `elf/world_nw_road.route`, round the objects;
  `ROAD_CHAINS`): from the east gate (82, 158) south to (82, 161), west under the south wall to the giant's east mouth
  (68, 158), and south-west to the Cavern's mouth (70, 176); a `signpost` deco at (81, 160) points east to the gate
  (inspect: "MELMOND. The way in is the east gate, by the harbour."). The tracks are EARTH's own road network
  (`road_islands`: the gate cell); the door keeps its single way in.
  The generic `town_icon` is no longer placed anywhere, and `buried_hull` is only FIRE's airship hull. Recolours
  kept: tent `dune` (the caravan camp), windmill `stone` (Melmond), cave_mouth
  `snow` (the Ice Cavern); LM4-INT dropped tower `bright` / `stone`, buried_hull `slate`, shrine `pale_stone`, the
  hermit's tent `dune` and Elfheim's `elf` roofs (each item has its own art now). The approved icons leave their top
  rows mostly sky, so tall landmarks use `collide: alpha` (the overworld's `art_coverage` check fails on a blocked
  cell with under 25 % art).
- **Ambient effects (LM-INT).** A map source's `ambient: [{kind: smoke, x, y, ox, oy}]` (cell, art px 0-47 inside it;
  `build_hooks.ambient` checks and copies it, `schemaValidationAmbient.ts` validates it) is drawn by
  `src/scenes/exploration/FieldAmbient.ts` over the map and the characters: `smoke` is the steam billows of the
  Field engine notes ("Ambient smoke"). X  `ambient`).
- **Mode 7 far atlas (M7-1, `docs/MODE7_PLAN.md` 3.1).** Every full and `--region` world compile re-bakes
  `assets/maps/ai/overworld/mode7.png` (3072x3072 RGB, 12 px per cell on the 256-cell world since NW-5: `cellPx = 3072 // width`), `mode7_low.png` (2048x2048, 8 px per cell since WR: `POT_LOW // width`, a power of two that repeats and mips under WebGL1)
  and `mode7.json` (`version`, `cellPx`, `size`, `lowCellPx`, `lowSize`, `inputs` = the sha256 over the 256 chunk
  files in `art.below` order) through `build_hooks.bake_mode7`, called in `build_map.write()` right after
  `bake_patches` (only for `MODE7_MAPS` = `overworld`, so the selftest worlds bake none). The baker,
  `assets-src/tools/mode7_atlas.py`, box-averages the below chunks (4x4, 8x8 at 12 px per cell; integers, round half up), adds no
  border and refuses a world whose 4 edges are not all Water; the patches stay out (the runtime `WorldAtlas`,
  `src/scenes/exploration/mode7/WorldAtlas.ts`, draws them over it while their flags are set, builds the mips when
  `atlasMips` (WebGL2, or a power of two under WebGL1), samples it with `REPEAT` on a wrapped map (clamp-to-edge on a
  flat one; `atlasSize` rejects an NPOT atlas of a wrapped map under WebGL1 into the `failed` path), and frees the
  source image after the compose). Gates: `mode7_atlas.py --check-determinism overworld`
  (two bakes under PYTHONHASHSEED 0 / 1 into temp dirs) and `build_map.py overworld && git diff --exit-code assets
  assets-src/maps`; `tests/data/mode7Atlas.test.ts` fails on a stale atlas. Never hand-merge `mode7*.png`:
  recompile the world at the merge (risk R13). A by-hand bake: `mode7_atlas.py overworld [--maps DIR] [--out DIR]`
  (it takes the world-compile lock when it writes into the map folder).
- **Mode 7 flight view (M7-2, `docs/MODE7_PLAN.md` 4, 7, 8).** On `overworld` in the airship, `FlightView`
  (`src/scenes/exploration/mode7/`, no PixiJS) follows `game.fieldMode` through the states of `mode7Tilt.ts` (`off`,
  `loading` with its `takeoff` / `restore` reason, `tiltIn`, `flying`, `tiltOut`; the tilts since M7-4) and draws
  through the lazily imported `FlightRenderer` (far atlas strips, sky, ship, shadow, landing marker). The profile is
  `mode7Toggle.mode7Enabled`: `?mode7=0` / `?mode7=1`, then the GPU caps (`capsOf(game.app.renderer)`; a mock game has
  none, so older scene tests never load the renderer), then Config's "Airship view" (`Settings.airshipView`, default
  `mode7` since M7-3, D-M8; `?mode7=low` forces the low profile). A missing atlas logs one `console.error` and the
  flight stays top-down. `window.__mode7` reports the state, history, shadowCell, marker, GL string, the resident
  textures (`textures`: atlas, near detail, chunks, recentres, late draws, split row) and the steady-flight p95s (the
  upload frames left out, reported in `heavy`). Rules are unchanged: scene tests
  `tests/scenes/mode7/mode7Parity.test.ts`, `mode7Activation.test.ts` (harness `flightHarness.ts`, which `vi.mock`s
  `FlightRenderer.js`).
- **Mode 7 near detail (M7-3, `docs/MODE7_PLAN.md` 3.2, 3.3).** `NearDetail` draws the flight window (4x4 chunks at
  48 px per cell, 3072²; low 3x3 at 32 px, 1536²) into a render texture: the far atlas square as the underlay, the
  streamed chunks, the set patches; a recentre (the ship kept in the window's middle 16 cells, `flightWindow` in
  `chunkStreaming.ts`) or a patch flag change redraws it, a late chunk (`StreamedChunks.onChunkLoaded`) only its
  square. `GroundStrips` draws the far mesh down to the split (`D_SPLIT` 25, low 16; moved down past any row the
  window does not cover), 8 one-row seam meshes at alpha 1/9..8/9, and the near mesh; `FlightSky` adds the fog sprite
  (haze, alpha 0.6 to 0 over 120 rows under the horizon). While the view shows, `FlightStream` sets the streamer's
  window (`StreamedChunks.setWindow`: the window plus 1 chunk ahead, at most 25 / 16) and cap (`ChunkStreamer.setCap`,
  36 / 16, trimmed least recently wanted first), and the step hold reads the flight window of the target cell
  (D-M11); hiding the view restores the top-down window and the cap of 60. Tests: `tests/rendering/streamWindow.test.ts`,
  `tests/scenes/mode7/nearDetail.test.ts`, `flightStats.test.ts`, and the streamed parity variant.
- **Mode 7 tilt (M7-4, `docs/MODE7_PLAN.md` 4.3).** A take-off and a landing tilt for 42 frames of `dt` (700 ms,
  `TILT_FRAMES`; `t += dt / 42`, the first frame drawn at t 0 in, 1 out): `tiltParams(t, start, tileSize)`
  (`mode7Tilt.ts`, eased in-out) takes theta 90 deg to 18, kappa 0 to 1/600, h `f / tileSize` to 6, `back` 0 to 11.3,
  (cx, cy) from the hero's screen point in the live `Camera` (clamped at the map edges too) to the flight values, and
  the ship from its top-down foot to (960, 750); at t 0 the projection is the top-down camera's mapping, so the switch
  is pixel-identical (browser: 100 % of the field above the HUD band at the meadow and two clamped edges). While a
  tilt plays `FlightView.busy` holds the field (the one behavioural change; a held direction moves on the frame it
  ends), the marker hides, the shadow check holds; at its end `holdOff(TILT_HOLDOFF_FRAMES)` (8). The near mesh's
  square is open on the map's edges and rows wholly off the map are the far atlas's (`rowFits(..., map)`,
  `rowOffMap`), so the near detail draws by a clamped edge too; on a wrapped map (WR) there is no edge: no open side,
  no off-map row, the near window's rect is canonical with its image origin `ix0` / `iy0` nearest the ship (no recentre
  at a seam step), `NearDetail.wrapBoxes` splits its underlay at the seams, billboards stand at their image nearest P
  and the clouds read an odometer; the camera never clamps, so a tilt starts centred. Tests: `tests/scenes/mode7/mode7Tilt.test.ts` (the
  t 0 match corner by corner against a real `Camera`), `mode7TiltScene.test.ts`, the parity tests (each tilt 42 held
  frames, the end state equal).
- **Mode 7 billboards and clouds (M7-5, `docs/MODE7_PLAN.md` 5).** In flight the parked vehicles (the field's
  `vehicle:*` sprites but the airship's) and the map's NPCs (`FlightViewDeps.npcs`) stand up as billboards:
  `propMath.propSources` / `placeProps` (pure) put each field sprite at `cellToScreen` of its ground point, scaled by
  that row's px per cell over `TILE_SIZE` (so at a tilt's t = 0 it is exactly the top-down sprite), cull it beyond
  `PROP_RANGE` 40 cells of P (fading over the last 4) and haze it through the fog; `FlightProps` keeps the sprites and
  `FlightBillboards` sorts them with the airship by depth (nearer than P in front of the hull). `FlightSky.clouds`: the
  4 clouds of `cloudMath.ts` (15-bit, binary alpha, a fixed height over the horizon, drifting and sliding with the
  ship's x), behind the ground. `window.__mode7.textures.props` counts the billboards drawn. Preview:
  `?mute=1&scenario=m7_parked` (the ship at Pravoka's dock, the tomb's chest and the bridge workers). Tests:
  `tests/scenes/mode7/propMath.test.ts`, `cloudMath.test.ts`, `flightBillboards.test.ts`, `mode7Props.test.ts`.
- **Airship art (ASU, user ruling 2026-12-07).** All five airship frames (the side b_7, back, back turn, front turn, front) are the user's ChatGPT render, one 768 x 128 sheet (`gen/user_art/airship_views/`, recipe `gen/airship_user.yaml`), imported by `gen/airship_user.py` (`write` / `check`: one shared 15-bit palette, a 1 px outline, the side in its 192 x 96 frame, the views anchored by the centroid rule from the new b_7, D7 9.83; vehicle_view_edit's gates). The Bedrock frames are `approved/_retired/airship_v1/`, which `vehicle_view_cut.py --check` now rebuilds; the AV notes below describe the heading model, unchanged.
- **Airship views (AV, `docs/AIRSHIP_VIEWS_PLAN.md`; T-2 done).** The airship has a back 3/4 view (flying up / north, away from the camera), a front 3/4 view (down / south, toward it) and two turn in-betweens, besides b_7 (left / right). `src/scenes/exploration/airshipHeading.ts` is the pure model (`boardHeading`, `nextHeading`, `headingFrame`; `TURN_MS` 100: the turn frame shows between the side and an end view that lean the same way; a left / right flip and a back / front swap are instant; the end views lean toward the last side facing, mirrored for left). Its one owner is `FieldVehicleSprites` (`noteHeading()` per frame from the ridden hero; `FieldVehicles.airshipHeading()` / `noteHeading()` forward it): the top-down view and the Mode 7 flight (`FlightBillboards`, `ShipDraw.heading`) draw the same frame, so a tilt's t 0 matches. D-AV10: the heading takes the hero's direction only when it changes or a step starts, so boarding (a confirm on the airship's cell) keeps the parked heading; a landed airship keeps its heading for the session (not saved). The shadow follows the drawn frame (w 0.6 of it, h 8 side / 10 ends). A sheet without the frames shows b_7 for every heading. `window.__mode7.ship` = `{frame, flip, turning, end, side}` (`FlightRenderer.shipPick`). This supersedes D-M9. Previews: `?mute=1&scenario=av_flight` (in flight north of Cornelia), `av_headings` (parked by the south gate; `&mode7=0` for top-down). Tests: `tests/scenes/airshipHeading.test.ts`, `fieldVehicleArt.test.ts`, `mode7/mode7Heading.test.ts`, `flightBillboards.test.ts`, `mode7TiltScene.test.ts`. `fieldStateOf` now lives in `src/scenes/exploration/fieldState.ts`.
- **Mode 7 fallbacks (M7-6, `docs/MODE7_PLAN.md` 7).** Context loss: `FlightRenderer` watches the canvas
  (`watchFlightContext`, `FlightContext.ts`); while the context is lost or the restore runs, `FlightView` hides the
  view and the top-down world shows; on `webglcontextrestored` the atlas reloads its freed source and recomposes
  (`WorldAtlas.restore`, which rejects on a failure) and the near detail redraws its window; a failed restore logs one
  `console.error`, sets `failed` and the airship flies top-down. The frame-time switch (`SlowRule` in `mode7Toggle.ts`,
  fed by `FlightStats`'s steady frames): the p95 of the last 120 steady frames above 20 ms for 120 steady frames in a
  row sets `slow` for the session (`slowThisSession`) with `console.warn`, and the view ends and frees its textures;
  `?mode7=1` / `?mode7=low` keep the view (they still warn), and choosing Mode 7 again in Config clears it. Tests:
  `tests/scenes/mode7/mode7Fallback.test.ts`. Browser check: `WEBGL_lose_context` (`loseContext`, `restoreContext`)
  on `app.renderer.gl`; a slow GPU can be faked from the page with a busy-wait `requestAnimationFrame` callback.
- **Mode 7 teardown (FX-S).** Pixi 8 draws every unbatched mesh without a shader of its own (the ground strips)
  through one shared shader of the mesh pipe, whose bind group destroys itself when the last texture source bound in
  it is destroyed; the next such mesh then throws "Cannot read properties of null (reading '0')" in
  `BindGroup.setResource` every frame (the crash on a scene change or a teleport mid-flight). So
  `FlightRenderer.destroy` (and `Mode7PilotScene.exit`) destroy the meshes, then call `releaseMeshTextures(renderer)`
  (`mode7/meshRelease.ts`: one unbatched `Texture.EMPTY` quad drawn into a 1x1 target), and only then free the atlas
  and the near detail. Any new unbatched mesh over a texture it frees must do the same. Tests:
  `tests/scenes/mode7/mode7Teardown.test.ts` (the real renderer over a stub that binds like `GlMeshAdaptor`),
  `mode7Activation.test.ts` (exit and enter mid-flight).
- **LM5-INT.** A third sheet `landmarks_lm5.*` (SPEC5, pass LM5): `western_keep` 2x3 at (59, 122) (door (60, 124),
  the stair foot at the bottom right; anchor `elf_keep` (60, 125); its top two rows on the crag's rock `m` (KEEP, playtest 2026-12-03: the slate watchtower beside it is gone), the
  moat at x 61) and `citadel` 3x3 at (74, 25) (door (75, 27) bottom centre; anchor `ord_citadel` (75, 28); the broken
  pillars at (73, 26) and (77, 26); its top row on the crag, rows 26-27 grass), both `collide: alpha`; the shared
  `castle_icon` is no longer placed on the world map. The keep is re-cut on a solid rock plinth: `landmark_pix`'s
  `solid_y` (below that row the figure is closed and its holes filled, then cut to the `oval` again), with a wide flat
  oval under the stair foot and `apron` 0.3. The NPC field sheets `approved/fairy/field.*` and
  `approved/mermaid/field.*` are LM5 Bedrock control-structure renders re-cut offline by
  `python3 -I assets-src/gen/npc_field_cut.py` (`--check`; LM5's sheetcut, then the post steps: the fairy pixelized
  at 2/3 scale, about 62 of a hero's 90 px, the down row's step_right = its step_left mirrored; the mermaid's back row
  remapped onto the front rows' teal ramp by nearest value); both walk with the default puppet boxes (no
  `gen/anim/<id>.yaml`: that directory is the hero classes', and the kneel tools read every file in it). The gen
  selftests check a `backend: bedrock` (or vehicle) approved json against the BR ledger
  instead of re-planning a Gemini request. Field previews: `?mute=1&scenario=w_lm5_keep | w_lm5_citadel | w_lm5_fairy
  | w_lm5_mermaids`.
- No placeholder NPCs left: the fairy (`sprite: fairy`, Gaia's spring) and the sea-shrine mermaids (`sprite:
  mermaid`, all four on `sea-shrine-b1`, the elder included) have their own sheets, untinted.
- **The Western Keep's bats (2026-12-03).** The keep is FF1's ruin: no residents but the false king / Astos and four
  wandering bats (`elf/keep.py` `bat()`, two per floor). Their sheet `bat` is the user's ChatGPT render (pack
  `~/temp/ff-game/playtest/art/packs/bat/`), imported by `gen/field_user.py` with `band: bat` (20-32 px) and the
  recipe key `hover: true`: each frame keeps its drawn height in its cell (a flier, never on row 93; it needs an on-grid
  render at s = 1.0), with `walk: hop` (it flaps through its three frames). 1x Look: `characters.bat_cell`. Test:
  `tests/data/keepBats.test.ts`.
- **NPC sheets of 2026-12-04.** The user's ChatGPT field sheets `luf_scholar`, `luf_youth` (the apprentice) and
  `luf_matron` (packs `~/temp/ff-game/playtest/art/packs/luf_*`) share Lufenia's people out with `luf_citizen_m` / `_f` and
  `luf_senator` (no sheet on more than 3 of a town's people, the PT-5 rule), and `queen` is Queen Jane. Test:
  `tests/data/npcSheets202612.test.ts`. The 1x legacy atlas `characters.png` is laid out near square like the 2x one.
- **NPC sheets redrawn (NPU, user ruling 2026-12-07).** The 26 Bedrock NPC field sheets below (the AR-N / AR-N2 / CD Lufenians, sages, robots, Dr. Unne and dragon-kin, the DW dwarves, LM5's fairy and mermaid, Bahamut) are now the user's ChatGPT walk sheets, two per 336 x 288 render (packs `~/temp/ff-game/npc_packs/`), each half cut to `gen/user_art/<id>/field_2026-12-07.png` and imported by `gen/field_user.py` (recipes in `field_user.yaml`; new bands `dwarf` 64-74, `small` 58-68, `tall` 86-95). Their Bedrock side rows faced right, so those NPCs walked backwards sideways; the new ones face left. The Bedrock sheets are archived as `approved/_retired/<id>_v1/` and `npc_field_cut.py` (`--check`) rebuilds them there; the notes below describe those Bedrock picks. Tests: `tests/data/ptNpcArt.test.ts` (the live sheets), the AR / DW / LM5 tests (the archives).
- **AR NPC sheets (AR-N, AR-N2; user rulings 2026-11-21).** 11 more field sheets from AR Stability
  control-structure renders (purpose `ar_npc`), re-cut offline by `npc_field_cut.py` (`--check` rebuilds all 13 with
  the fairy and the mermaid; `--only id[,id]`; `--raw DIR` writes each sheet before and after its edits): Lufenia's
  `luf_citizen_m`, `luf_citizen_f` (A's down / up rows, B's side row, one palette) and `luf_senator` (the elder, the
  archivist, the orrery tender), the lair's `dragon_guard` / `dragon_elder` / `dragon_youth` (two each), the Circle's
  `sage_star` (`sage_east`), `sage_earth` (`sage_moss`), `sage_flame` (`sage_ash`), `dr_unne` (`ert_unne`, Melmond)
  and `robot_sentry` (two flavour-only NPCs on `sky-castle-1f` / `-2f`), all untinted, each with a 1x `Look` in
  `characters.py`. **`sage_star`'s side row turns the head but does not walk: never give it `wander`** unless the
  side row is regenerated (`tests/data/arNpcArt.test.ts` checks it). The AR entries live in `gen/npc_field_ar.py`
  (`AR_SPEC`, merged into SPEC) in the `cells` format of `gen/npc_field_edit.py`: per-cell picks with a mirror flag,
  per-row pre-quantize hue shifts, per-render `cut` (`tol` flood tolerance, `holes`: enclosed background areas of
  >= 400 render px cut away), and post edit steps `erase` (rects, re-outlined), `ramp` (recolour the colours that
  pass a hue / sat / value predicate onto a target ramp of the sheet's own colours, `nearest` or `rank`), `fill`
  (see-through holes) and `patch` (15-bit pixels); each step's colour map is logged in the sheet's json `edits`.
  **AR-N3 (user ruling 2026-11-22):** the ancient robot `robot_ancient` is AR-N2's candidate C2: A's down row and
  back strip (green shifted to verdigris) with a true-profile walking side strip (`robot_ancient3_v1_d65_3`, flood tol
  34, holes 40; its orange accents shifted to rusty bronze, hue 32 -> 24, val x0.62); an entry's own `approved` date
  overrides `APPROVED_AR`. Two flavour-only robots (a line each, no action, flag or `wander`): `wnd_ancient_archive`
  on `sky-castle-3f` (30, 19) and `wnd_ancient_stoker` on `sky-castle-4f` (31, 13), both off the required path; the
  sentries stay on 1F / 2F. The lair's dragon-kin lines fit their dragon-kin sprites (no "man's shape"). Previews: `?mute=1&scenario=w_ar_sky3 | w_ar_sky4 | w_ar_ember`.
- **Dwarf NPC sheets (pass DW, user feedback 2026-11-22: "dwarf NPCs needed for dwarf cave").** Eight sheets from
  AR Stability control-structure renders (purpose `ar_dwarf`, 33 of 40 used), in `gen/npc_field_dw.py` (`DW_SPEC`,
  merged into SPEC; the `cells` format): `dwarf_miner` (bronze helmet, teal), `dwarf_smith` (Smyth: bald, apron),
  `dwarf_elder` (white beard, blue robe), `dwarf_guard` (bronze helm, blue), `dwarf_woman` (copper plaits, green
  dress), `dwarf_child` (the woman's cells at 0.75 scale), `dwarf_trader` (green cap, backpack) and `dwarf_nerrick`
  (the canal foreman: wide hat, leather vest). Their guides are approved field sheets squashed to a dwarf's build
  (height x0.76, width x1.12) with a drawn beard hint, so the adults stand 65-73 px (about 3/4 of the hero's 86-90),
  the child 53-55. A cut option `scale` per render (`npc_field_edit`) cuts a 3x1 strip or a large front at the 3x3
  render's height. The flaws are fixed by recorded `ramp` / `erase` steps (helmets and hats matched across facings,
  the back strips' green moved onto the front's colours). Placed untinted (the ruddy `DWARF` tint is gone): all 14
  NPCs of `dwarf-hall` (Nerrick, Smyth, the elder and the scribe, two guards, four miners, the cook, the child, the
  Melmond hint and the store keeper as traders), `melmond_dwarf_trader` (Melmond) and `elfheim_dwarf_peddler`
  (Elfheim). Only the miner and the child `wander`; the smith's and the elder's side / back steps repeat their stand,
  so do not give those `wander`. Test: `tests/data/dwNpcArt.test.ts`. Previews: `?mute=1&scenario=w_dw_hall |
  w_dw_rooms | w_dw_forge`.

### Steps and encounters (pass S1, `docs/STEPS_FF1_PLAN.md`)

Travel distances and random-battle rates follow NES FF1; the curve is re-fitted so every boss is met at the base's
level and gold (`docs/steps_ff1_base.json`). The plan's decisions D-S1..D-S13, every tranche's result and the "S1
decisions log" (each guardrail that tripped, with its measured value) are in the plan; its last section is the
end-of-pass findings report.

- **FF1's rolls (D-S1, D-S10).** `EncounterSystem` rolls once per counted step: a battle when `rng() < p x multiplier`,
  `p = encounterChance / 256` of the step's zone (else the map's; `encounterProbability`, `src/systems/
  encounterChance.ts`), the multiplier the mode's rate (on foot and canoe 1.0) times the Encounters boost. No
  countdown, no minimum gap. `encounterChance` (integer 0-255) sits on `MapData` and `EncounterZone`; the legacy
  `encounterRate` ({min, max}) is read only for legacy sources (the frozen fixtures, the 1x `assets/maps/*.yaml` world
  and temple) as `p = 1 / mean`; a map or zone gives one or the other (`encounterValidation.ts`).
- **The chances (table 4.3).** World on foot and by canoe 10, by ship 6 (`modes: [ship]` zones; FF1's 3 until PT3 R5, ruled 2026-11-30), airship 0; dungeon
  floors 8 (the Giant's tunnel and the Waterfall cave got tables, D-S2); the Sky Castle 5F 24; the Temple of the Past
  9 / 10 / 11 / 12 / 8 (floors 1-5); Cardia Deep's warrens 8 (D-S9); 0 in every town, castle, house, shop, the Western
  Keep, Matoya's, the Sage's and the Dwarves' caves, Sea Shrine B1 and the shrine of Chaos (since S1-5 every map has
  an `encounterChance`, quiet ones 0: `ff1Travel.test.ts`). A new map sets it in its layout script; a dungeon takes
  its region's `CHANCE` constant.
- **The targets (`assets/data/ff1-travel.yaml`).** FF1's figures (derived offline from the public disassembly; no ROM
  data): the world legs door to door (steps by mode), every dungeon's walkable cells, chests, story route (entrance
  to boss) and clear tour (every chest, stair and the boss, nearest neighbour + 2-opt), the windows (`tolerance`:
  0.85-1.15x, ±6 steps under 40, cells >= 0.8x, chests >= FF1's minus max(1, 10 %)), the ruled exemptions
  (Melmond - Crescent; Cardia Deep) and each map's chance. Every entry is `enforce: true` since S1-5. `npm run travel
  [-- --json FILE] [--only id,...]` prints every row (FF1, window, the game's value, battles; exit 1 on an enforced
  row out), measured on the compiled maps by `src/progression/travelMeasure.ts` (legs), `travelDungeon.ts`
  (dungeons) and `travelTargets.ts`; `tests/progression/ff1Travel.test.ts` gates it. A dungeon edit keeps its figures
  in window (more area, longer story, no chest removed: D-S3).
- **Route rules (D-S13, plan 5.3.5).** Each world leg (but the exempt one) is an `Approach` record in its region's
  spec (`leg`, `site`, `start`, `modes`, `side`, `ff1_steps`, `ff1_detour`, `barrier`): `world.py`'s `approaches`
  line (`worldgen/gates_route.py`, selftest `selftest_route.py`) checks the shortest path is in its window, its last 8
  steps come from `side` and it is forced by the named impassable barrier; its TS twin
  `tests/progression/ff1Approaches.test.ts` checks the compiled world (`compiledSide` where the compiled objects turn
  the last steps). `ff1_legs` (`worldgen/gates_ff1.py`) and `travelMeasure.legSteps` agree within max(6, 5 %)
  (`tests/data/ff1LegsAgree.test.ts`).
- **The grind fit (`scripts/grind-fit.ts`).** `npm run grind-fit -- --check docs/steps_ff1_base.json` (every stage
  within ±0.5 level of the base and ±15 % start gold; part of a tranche's gates), `--fit S5,S6` (each named stage's
  `grind` in 0.5 steps from 1.0, no cap, closest to its base level, earlier stages held; prints every stage),
  `--base FILE` (writes the base) and `--estimate [--variant A|B|M]` (S1-0's feasibility weighting). It runs the curve
  once with a trace (`questCurveTrace.ts`) and replays it per grind vector. After a change to a dungeon, a world
  route or an enemy reward, re-fit the stages it touches and log any stage left at the grind floor 1.0 or outside its
  window (the balance-guardrails rule under Test Patterns).

### Classic sites (pass CS, `docs/CLASSIC_SITES_PLAN.md`)

28 optional Classic dungeons from the Remix atlas (`docs/REMIX_ATLAS_PLAN.md`), built in waves by region; the plan's
"CS-0/CS-1 implementation log" records the build's decisions.
- **Data.** `assets/data/sites.yaml` is the one source (D-CS3): the treasure bands, and per site its maps (each with a
  band and, CS-1L, its `place` type), every door (`kind: world | town`, the entrance its way out arrives at,
  `reachNeeds`), `clues` (CS-1L, L5), `worldElements` (a site
  patch on a non-site map, with its `pocket`), `needs`, `shortcuts`, the boss flag, the chest count, the Remix anchors
  (named entrances `cs<nn>_anchor_<role>`) and `tableExceptions`. Validated by `src/core/schemaValidationSites.ts`.
- **Ids (D-CS2).** Site `cs<nn>`; map ids `<rp>-<slug>[-bN | -Nf | -N]` (`rp` in a1 elf ert fir ord wat wnd, never a
  stage or town glob); flags `CS<nn>_<NAME>` / `CHEST_CS<nn>_<NAME>` (`GameFlags.SITE_FLAG`, known to `isKnownFlag`),
  the boss `CS<nn>_BOSS`; a site map sets only its own site's flags and gives no key or verifier-read item (D-CS21).
- **Mechanics** (pure rules in `src/systems/fieldRulesSites.ts`, scene side `src/scenes/exploration/FieldSites.ts`,
  types `src/types/sites.ts`, allowed on site maps only, D-CS18): M1 gold chests (`MapNPC.chestGold`, `goldFoundText`),
  M2 levers on inspect cells (`setFlag | clearFlag | toggleFlag`, `requiredFlag`, `blockedText`, `onText`, `offText`,
  `once`; `GameFlags.delete`), M3 plates and ordered stones (`MapData.sequences`, progress in memory), M4 one-way drops
  and M8 same-map transitions (layout only), M13 a world patch set from inside a site (the beacon causeway); CS-2: M7
  dark halls (`MapData.dark: {rects | all, lightFlag, radius, radiusUnlit}`, the pure `darkView`, the overlay
  `src/scenes/exploration/FieldDark.ts` owned by `FieldSites`: a round light, radius 4 with the lamp and 1 without,
  drawing only) and a sequence's `stepText` / `resetText` (a line per correct step and per reset); CS-3 (CS-3-M,
  `src/systems/fieldRulesRails.ts`, validators `src/core/schemaValidationRails.ts`): M5 rail lines
  (`MapData.conveyors: [{id, path, requiredFlag?, ride?: cart, back?}]`: a step onto `path[0]`, the parked cart,
  boards the first line there whose flag holds (shared boarding cells: the points); the hero rolls every cell with
  input held (`PlayerController.ride`), rail-only cells included (a trestle over a chasm, a line over clay); a
  transition on the path ends the ride and is taken (`FieldSites.rideDone`); one encounter roll at the end; the cart
  drawn under and over the hero, `FieldRide.ts`, `assets/sprites/cs3_cart_ride.*`; int-beacon: `ride: slide` is a chute,
  no cart and faster, the Gloam B1's gaolers' chute (head to the passage below its lip, its other cells ride-only), with
  a one-cell push line off the lip (`keepFacing`, `back`, `text` shown once a map load at the ride's end through
  `FieldSitesDeps.say`): the chute is never climbed; preview `cs_08_chute`, `cs0_maze` the push), flag-switched hazards
  (`Hazard.requiredFlag`) on the wardens' real-time blinks (`MapData.blinks: [{flag, eyesFlag, openMs, shutMs,
  warnMs, phaseMs, text?}]`, derived flags in `FieldSites.has`, the one flag view the patches and the collision read;
  never saved, never a gate: S4 skips them, `siteFlagsItems.test.ts` keeps them out of gates and levers), the water
  shimmer following its patches (`MapData.water.patches`, written by the compiler, `site_paint.water_patches`), the
  rot mist's drift (`MapData.mist`, `src/scenes/exploration/mist/`), a 0.5 s crossfade on every lever-driven patch
  (`BakedMapRenderer`, `PATCH_FADE_MS`). The solver rides the lines; S6 treats a flagged line as a gate and fails a
  line whose far end is reached without riding it unless some state then has no way out (`linesNeeded`, a return line
  `back` excepted; the Gloam's chute is the gallery's only way off); the compiler's
  reachability follows rides (`map_graph.RIDES`). CS-4: M5 glare ice (`MapData.slick: [x0, y0, x1, y1][]`, the pure
  `fieldRulesIce.slideFrom`: a step ending on slick carries on in its direction until the next cell blocks or is not
  slick; `FieldSites` plays it as a `slide` ride keeping the facing; the solver follows it) and `MapData.noCanoe`
  (every site map, written by `SiteFloor.write_floor`: `stepMode` refuses the canoe there, so lava and sand channels
  stay gates for a canoe-owning party; CS-L70; since CS-L330 the field rule refuses the canoe on every map but the
  world map, `fieldRulesVehicles.canoeAllowedOn`, so `noCanoe` is belt and braces). CS-5 (`src/systems/fieldRulesWind.ts`, validators
  `schemaValidationWind.ts`): M5 gusts (`MapData.gusts: [{id, rects, dir, cells, requiredFlag?, calmFlag?}]`: a step
  ending in a blowing gust drifts the party `cells` cells (1 or 2, `MAX_GUST_CELLS`, CS-L180) along `dir` as a `drift`
  ride, no battle roll on its cells and one at its end; a step against a 1-cell drift is blown straight back, so a gust
  out of a passage is a real gate; a wheel flag that calms one gust and is `requiredFlag` of another is a swap) and M9
  cracks (`MapData.cracks: [{id, cells, drop: {map, entrance}, flags?, once?, brokenFlag?, text?}]`, at most 6 cells a
  map: the first step marks a cell and sets its display flag, the second drops the party to `drop`; marks clear on a
  new map; the solver keeps them in its progress and S2 fails a drop with no way out; CS-L181: `once: true` gives way
  at the first step, sets the saved display flag `brokenFlag` (the hole's patch, excluded from S4 like a display
  flag), shakes the camera `CRACK_SHAKE_MS`, says `text` and drops when the line is read (`FieldSitesDeps.sayThen`),
  and the hole drops again later; a `once` crack takes no `flags`); a world door may say `vehicle: airship` (reached by a grass
  landing within 12 steps, `worldgen/gates_sites_air.py`); a site may have no boss (cs18). CS-6: M11 step counters
  (`src/systems/fieldRulesTide.ts`, types `src/types/sitesTide.ts`; per map, in memory, reset on every map load):
  `MapData.tide {period, highFlag}` (the lagoon's tide, `highFlag` while floor(steps / period) is odd) and
  `MapData.timers [{id, startFlag, litFlag, steps}]` (Hrimfell's braziers: a lever's `startFlag` is never a game flag,
  it restarts the timer; `litFlag` holds for `steps` steps); the solver keeps the counters (`#tide`, `#timer:<id>`) in
  its progress list (CS-L106); a band whose first stage owns the airship (B6, B7) reaches its doors from any grass
  landing (`gates_sites_air.air_reach`, CS-L100). CS-7: M10 herd NPCs (`MapNPC.placements`, its own cell first; each
  map entry picks a seeded placement, skipping the hero's load cell and the other beasts'; `src/systems/fieldRulesHerd.ts`,
  `FieldSites.placeHerd`; in memory, never saved; the solver blocks every placement, `siteLoad.herdBlocked`) and M12
  linked levers (an inspect lever's `requiredFlags`, all must hold, else `blockedText`; read by the field, the solver and
  `map_checks.INSPECT_KEYS`; Cairnmoor's capstone, Castle Nocturne's moon doors, CS-L133); a gate on a lever's own cell keeps only its open line, a conditional message that is empty while shut, and `FieldGateRefusal` refuses it silently so the press reaches the lever, CS-L138). Later waves add their
  mechanics at their start (D-CS7).
- **Verifier scope (plan 4).** `src/progression/questSites.ts` loads sites.yaml (in the mutation-cache fingerprint);
  `buildQuestWorld` leaves the site maps out of `QuestWorld.maps` (they are `siteMaps`), so a door into one is a dead
  end. Each `worldElements` entry is a `CS-W` row (questMutateRows.ts, inverted polarity: forced on, a new failure
  fails the run); `questMutateGeneric.siteExcuse` is the excuse rule. Tests: `tests/progression/siteScope.test.ts`.
- **The solver.** `src/sites/siteSolver.ts` (outside the verifier's closure; loader `siteLoad.ts`), `npm run sites`:
  S1 every chest, boss and anchor from each door, S2 / S2' a way out (no EXIT spell) from every state and from its
  reload, S3 transitions, S4 every site flag read is load-bearing or a `shortcut`, S5 floors reach a door, S6 (L3,
  below) every mechanic is a real gate, S7 (playtest fix 4, CS-L160, `src/sites/siteBoss.ts`; the loader sets
  `bossCheck`) the boss can never be walked past: with its flag never set and its trigger cells shut, something must be
  lost (a cell, chest or way out), every trigger needs a walkable neighbour that is lost without the fight, exactly one
  near-side neighbour (the approach cell P) and no walkable side cell beside P (single file); guard-chest bosses and
  quiet sites are skipped. The state graph is `siteGraph.ts` (`blocked`: cells shut for a probe). Tests:
  `tests/sites/` (one per site, plus `siteSolver.test.ts`'s fixtures and `siteBoss.test.ts`'s RED cases).
- **Boss approaches (playtest fix 4, CS-L161, fix round 1 CS-L163..166).** A boss whose hall was walked past now waits
  on a one-cell span, 8 cells long (an anchor on the floor at each end, six middles over the pit), crossing a ragged
  pit (`layouts/sites/site_span.py`: `pit(f, x, y0, y1, left, right, kind="water" | "void", seed=, keep=)` before the
  faces, then `span(f, piece, x, y0, y1, approach)` after them, which returns the trigger partway along with the cell
  before it a span cell too; every row walkable, `on_water` / `on_void`). `pit`'s sides widen to a seeded row and narrow
  again, its rims bite into the rooms, `keep` (a stair and its face, props) is never taken, and each column's pit rows
  are one run with 0 rows or a wall top and a 2-row face left over or under it (no loose face). A `water` pit is the
  place's `≈`; a `void` pit is `x` over the map's depth layers (`depth(f, far, mid)` gives the map's `depth` entry; the
  layers `assets/sprites/depth/<site>_{far,mid}.png` are composed by `python3 -I assets-src/gen/r4b_depth_art.py`
  (`--add PACK`, `--check`) from the user's pieces in `gen/user_art/r4b_depth/`). Each site has its own piece (hanging
  rope bridge, gangway, fallen column, ice bridge, log trackway, star span, tusk bridge, catwalk, Castle Nocturne's
  balcony runner), drawn with posts at both ends, side rails or ropes and end caps, cells `r4b_<piece>_<n|a|b|s>_0_0`
  (north end, middles repeating a, b, a ..., south end) on `gen/approved/town/r4b_sites`, cut from the user's renders
  by `python3 -I assets-src/gen/r4b_art_cut.py` (`--add PACK [date]`, `--check`, `--selftest`; one column per
  crossing, cut whole, its repeat seam recorded; a `-fix<n>` job replaces the columns it redraws). Test:
  `tests/data/bossSpans.test.ts`.
- **Layouts.** `assets-src/tools/layouts/sites/` (`site_floor.SiteFloor`, `site_loot` the seeded treasure draw,
  `site_tables` the band pools, `site_ids`, `world_pin`); a site's floor scripts live in its region directory
  (A1: `a1/crypt_b1.py`, `crypt_b2.py`, `rotting_row.py`, `rotting_row_b1.py`, `lighthouse.py` (three floors),
  `cove_b1.py`, `cove_b2.py`, `hollow.py`, `hollow_b1.py`, shared `a1/cs_a1_common.py`). A1's world doors, icons, spots,
  the cove islet and the causeway patch are `a1/world_a1_sites.py` (never `world_a1_pins.py`); Pravoka's ruin is
  `a1/town_pravoka_row.py`. ELF (CS-2): `elf/barrow_b1.py` .. `barrow_b3.py` (+ `barrow_common.py`), `moonwell.py`,
  `moonwell_b1.py`, `webwood.py`, `webwood_b1.py`, `gloam_b1.py` .. `gloam_b3.py`, shared `elf/cs_elf_common.py`;
  the world doors (hand-pinned, no ground stamped, CS-L38) `elf/world_sites_cs.py`, joined to act 1's in `world.py`'s
  `CSW` (since CS-3 `layouts/world_sites_all.py`). EARTH (CS-3): `earth/deepmine_b1.py` .. `_b4.py` (+
  `deepmine_common.py`: the rail drawing, the falls, the powder cache), `millrace_b1.py` .. `_b3.py` (+
  `millrace_common.py`: the lock chamber), `undercroft_b1.py`, `_b2.py` (+ `undercroft_common.py`: the fonts, gutters
  and mist banks), `mire.py`, `mire_temple.py` (+ `mire_common.py`: the gaze lanes), shared `earth/cs_ert_common.py`;
  the world doors `earth/world_sites_cs.py` (their spots added after the compose, `LATE_SPOTS`: a composer spot is a
  kept cell that would shave the Duergar range's flank); Melmond's two hatches `earth/town_melmond_undercroft.py`. The
  `sites` line walks through the Giant's Tunnel between its mouths (`gates_sites.PASSES`) and reaches a canal-era
  band's doors with the canal cut (`canal_bands`) and a canoe band's doors by canoe (CS-L64). FIRE (CS-4):
  `fire/keel_1.py` .. `keel_3.py`, `mistwood.py`, `shadow_glen.py`, `ember_b1.py`, `ember_b2.py`, `frost_b1.py`,
  `frost_b2.py` (+ `frost_common.py`: the ice fields), shared `fire/cs_fir_common.py` (`swap`: an M2 toggle with its
  M6 patch pair and its OFF / ON props; `plan`: a room from an ASCII plan); the world doors `fire/world_sites_cs.py`;
  Crescent's clue lines `fire/town_crescent_people.py`. Elfheim's barrow mound `elf/town_elfheim_barrow.py`; the Elfheim clue lines `town_elfheim_people.CS_CLUES`.
  The `sites` line reaches a ship band's doors by sea from Pravoka's dock (CS-L39). World checks: `world.py`'s `sites` and `sites_basins` lines (`worldgen/gates_sites.py`,
  `selftest_sites.py`), TS twin `tests/data/siteWorld.test.ts`. Other tests: `tests/data/sites.test.ts`,
  `siteTreasure.test.ts`, `siteFlagsItems.test.ts`, `siteTables.test.ts`, `worldPatchBeacon.test.ts`.
- **Every site map**: `encounterChance` 8 (0 quiet), FF1's five-row table, `canSave`, no `camp`, an `exit`, its door
  as the ground floor's first transition, an `ff1-travel.yaml` `exempt` row and `chances.maps` entry.
- **The CS-1 lessons' checks (CS-1L, plan 18 and 9.2a; run them in every wave).**
  - **L1** every interactive prop answers: `layouts/sites/site_props.json` gives each interactive prop kind (graves,
    coffins, levers, stones, plates, braziers, barrels, kegs, shelves, crates, doors, stands, altars, cages ...) one
    shared line; `SiteFloor.prop_looks` puts it on the foot of every such prop without its own inspect cell (on one of
    its cells, or a blocked cell beside it). A new interactive kind needs an entry. Test `tests/data/siteProps.test.ts`.
  - **L3** gates are real gates: the solver's S6 (`src/sites/siteGates.ts`) holds every mechanic's flag (a lever's
    `setFlag` / `toggleFlag`, a sequence's `flag`) off and fails when it gates nothing (no cell, chest, boss or way out
    lost) or when one of its gates (cells it opens, a transition or a door's `reachNeeds` on it) is bypassed. Part of
    `npm run sites`; fixtures `tests/sites/siteGates.test.ts`.
  - **L4** every flag-driven prop (lever, plate, patch prop, lamp) has off and on art: `src/sites/statePairs.ts`,
    `npm run sites:pairs [-- --missing] [--only cs01]` prints the table for the wave's art pack brief (L6). Test
    `tests/data/siteStatePairs.test.ts`. A missing pair gets a code-made placeholder (A1: Rotting Row's pressed stones,
    the cracked stone `style: ashen`) and a row in the user's next pack (`$TF_WIP_DIR/archive/job-packs/cs1l/art_needed.md`).
  - **L5** a site with `worldElements` lists `clues` in sites.yaml (`{map, npc | near: <spot or entrance>, from?,
    says}`): one speaks from the band's start, one stands in a town, each speaks on its flags; and a hint stands
    within 6 cells of the first mechanic on the walkthrough route (and, in `siteMechanicsVisible.test.ts`, of every
    lever, plate and drop). Test `tests/data/siteClues.test.ts`.
  - **L8** the fresh-save browser walkthrough: `npm run sites:walk [-- --only cs01,cs03] [--port 5199] [--url URL]
    [--shots DIR]` (`scripts/sites-walk.ts`, `sitesWalkBrowser.ts`; not a vitest test, about a minute a site). It
    starts its own dev server on port 5199 (never 5173) unless `--url` names one, and needs Playwright's Chromium (the
    project's `playwright` if installed, else `PLAYWRIGHT_MODULE`, else the npx cache; `npx playwright install
    chromium` once; `CHROME_PATH` overrides the browser). Per site: the door scenario (a field start at the door with
    no site flag, checked), the party raised and random fights off, then the solver's witness route
    (`src/sites/siteRoute.ts`, `tests/sites/siteRoute.test.ts`) key by key, each step checked: in at the door, every
    lever and plate, the boss fight; save in slot 1, reload the page, load from the title, same cell and flags; the
    route out through a door; back in and EXIT lands on the map's `exit`. One line per site; exit 1 on a failure.
  - **L10** materials by place type: every sites.yaml map names its `place` (crypt, cellar, house, tower, sea_cave,
    den ...), `SiteFloor(place=...)` takes that type's materials and kits (`site_floor.PLACES`), and
    `layouts/sites/site_places.json` lists the floors, walls and props each type may use. Test
    `tests/data/siteMaterials.test.ts`.
- **Art (CS-2).** The CS-2 pack (`~/temp/ff-game/cs2_art_pack/README.md`; the user's 7 ChatGPT sheets and 13 Bedrock
  textures, imported 2026-12-07, CS-L51) is cut by `python3 -I assets-src/gen/cs2_art_cut.py` (`--add-sheets DIR
  LAYOUT` records the sheets with the guide's boxes, each blob to the box it overlaps most and each ON realigned to its
  OFF; `--add-textures DIR SIDECARS` the textures, one file each, swappable; `--add DIR` single renders; `--check`;
  `--selftest`; recipe `gen/user_art/cs2/recipe.yaml`) into `gen/approved/town/cs2_sites` (cells
  `cs2_<piece>_<r>_<c>`): a render of any size is keyed on magenta and brought to native px by the majority colour per
  native pixel (never rejected for its size), 15-bit, binary alpha, its place-type textures as the sheet's `materials`
  (`cs2_barrow_floor` ...); a piece without a render falls back to its code-drawn placeholder (`gen/cs2_placeholder*.py`).
  **CS art (2026-12-08, `~/temp/ff-game/cs_art_fix/README.md`):** the leftover jobs are round-2 sheets
  (`cs2_art_cut.py --add-job PACK RENDER SHEET_ID`: the pack's `layout.json` boxes; `round: 2`, so a piece they redraw
  replaces its earlier box, recorded as `replaces`): `r2_props` (grave goods, birch, `den_pit`), `r2_moonstones`,
  `r2_chute` (the Gloam chute's six floor tiles, `elf/gloam_b1.chute_tiles`, kind `gaolers_chute`) and `r2_icons`
  (the beacon tower 1x2 `cs2_beacon_tower` / `_lit`, door [0, 1] on (200, 153), its sign west and guard stone east of the
  door; the Gloam mouth, the Webwood thicket, the crypt stair `cs2_crypt_stair`). The CS-1 3x4 tower and stair stay
  unused in `cs1_sites`.
- **Matched texture sets (CS-2 fix, the user's ruling 2026-12-07).** One set per place type (brief
  `~/temp/ff-game/cs2_texture_pack/README.md`; each pack's `layout.json`): the user's ChatGPT render is recorded by
  `python3 -I assets-src/gen/cs2_tex_cut.py --add PACK_DIR RENDER` (recipe `gen/user_art/cs2tex/recipe.yaml`, sha256 and
  the layout) and cut by `cs2_tex_cut.py` (`--check`; steps in `cs2_tex_ops.py`: majority colour per native px, the
  ceiling + face block cut together, 15-bit, the set quantised to 32 colours and each texture to 16, despeckle, the
  wrap seam measured and repaired on x over 1.25, the join checks recorded) into `gen/approved/town/cs2_textures`
  (one band per set: materials `cs2t_<place>_<piece>`, the rubble decals as cells `cs2t_<place>_rubble_a_0_0` ...).
  The place type's row in `site_floor.PLACES` takes them and its `edges.rubble` names the decals (E7). First: the
  barrow (`01_barrow`); since CS art (2026-12-08) A1's crypt (`09_crypt`), cellar (`10_cellar`), house (`11_house`:
  boards `_`, earth `-` its ground 2) and tower (`12_tower`: the brazier platform `+`) too, so every Classic place type
  has its own set and decals. Test: `tests/data/siteTextures.test.ts`.
- **Construction rules (CS-2 fix, lessons L13-L20).** `SiteFloor.write_floor` applies `layouts/sites/site_rules.py`:
  every prop kind is `lying` / `floor` / `standing` (`site_props.json` `poses`; a lying prop blocks every cell, nothing
  walks behind a prop on the ground, an unclassified kind stops the build), flag-driven props are drawn whole below
  (`behind_rows: 0`), a multi-cell prop answers from any side, no wall face without a wall top above it; every site
  source sets `face_phase: band_top` and `edge_blend: <its place type's edges>` (`site_places.json`; `tools/site_paint.py`, `site_edges*.py`: faces phased and fitted from each
  run's top; every exact-fit edge made in code from the loaded textures: floor borders, shore, wall foot in water,
  ceiling rims, face ends); a secret door is a seam on the real wall
  (`gen/cs2_art_sheets.SECRET`). `sites:walk` also diffs every flag-driven prop on screen when its flag is set. A display prop under the hero's feet (CS-5's marked cracks) is diffed once he steps off it (CS-L82).
  Test: `tests/data/siteCraft.test.ts`.
- **Construction rules, round 3 (CS-2 fix2, lessons L21-L29).** `SiteFloor.write_floor` also runs
  `layouts/sites/site_walls.py`: every wall over a floor is a wall top over a 2-row face (no 1-row face, no loose wall
  top: thin stacks grow up, else down; `pad_top` adds wall rows over top rooms; a stack that cannot grow stops the
  build). A wall prop belongs to one face (reached only from below its foot); a rubble cell is its floor plus an E7
  decal; an opened secret door is a bare carved passage; no transition without art or a cue (the Gloam's gaolers'
  chute replaced the gallery jump). A sequence's `stepFlags` light each stone as it is stepped (display only); site
  water shimmers (`MapData.water`, written by the compiler, `src/scenes/exploration/water/`); `sites.yaml` `bossLevel`
  must suit the door's walk from Cornelia (`tests/sites/siteDistance.test.ts`). Tests: `tests/data/siteCraft2.test.ts`,
  `tests/scenes/exploration/water.test.ts`; `sites:walk` diffs the game's own flags and counts the steps lit.
- **Boss looks.** A site boss reads above its escorts (user ruling 2026-12-06, CS-L47): at least about 1.15x its
  base's scale and 10 % taller on screen than its tallest escort, not a fixed 1.2x (`siteBossLook.test.ts`).
- **Playtest fix 2026-12-09 (branch `cs-fix-1209`; the plan's "Playtest fix result", CS-L110..CS-L118).**
  - Camera shake: a lever's `shake: <ms>` (1-2000; levers only) jolts the field camera when it acts (`src/rendering/cameraShake.ts`, pure, whole px; `Camera.shake`, the container only). The Deepmine's blasts use it.
  - Story order: the Sand-Keel's funnel is a drop into the Keelmaw's pit (the boss after the hole).
  - Mistwood: once `CS13_BOSS` is set, the ninjas' trail runs east out of the first clearing to the glen. It is a gate plus patches, and the boss flag is an S4 `shortcut` (`siteRoute` skips the boss flag among shortcuts).
  - Gutters and steps: the Undercroft's gutters take their piece from their joins (`undercroft_common.gutter_piece`: T and drain ends). E-W steps are `slipway_steps_e` / `_w` (code-made, `gen/cs3_art_make.steps_ew`).
  - Mire: each warden faces its glare (`warden_w` / `_e`).
  - Edges: `tests/data/siteEdges.test.ts` fails on a site prop whose opaque box is a solid square with three or more straight sides (a baked square of ground). Floor, wall-face and the listed by-design pieces are exempt.
- **Playtest fix 2 2026-12-10 (branches `cs-fix-1210a`, `cs-fix-1210b`; the plan's "Playtest fix 2", CS-L143..CS-L150).**
  - Patch `flow: {from: [x, y], ms}` (`SiteFloor.patch(flow=...)`, copied by `build_hooks.passthrough`, `MapPatch.flow`): when the flag is set, the patch's cells are revealed in order of their BFS distance from `from` over all patches of that flag and source, each fading in over `FLOW_EDGE_MS` (`src/rendering/patchFlow.ts`, pure; `BakedMapRenderer`). It is renderer-only and never saved: a map loaded with the flag already set shows the patch whole. Mist nodes on the cells part as the water reaches them (`MistDrift`). The Undercroft's fonts use 2.4 s. Test `tests/rendering/patchFlow.test.ts`.
  - Patch `bake_with: [patch ids]` (compile only, `build_hooks.bake_patches`): the named sibling patches are painted into this patch's raster, so two adjoining patches of one flag meet without a shore line. Example: the Millrace barge hull's solid patch inside the drained bed.
  - Flooded props (rule 32, `site_rules.solid_states`): a chest or NPC on a flooding patch gets `hideIf` and one on a draining patch gets `showIf`. The compiler judges a `showIf` NPC that a drain patch lays bare in that flag state (`map_graph.shown_by_patch`). Test `tests/data/siteFix1210.test.ts`.
  - The Millrace B2 locks are both found HIGH. The Millrace's east-west steps are side-view art (`fix1210-millrace-steps`), and Melmond's hatches have rims of the ruins' rose stone (`fix1210-melmond-hatch`). The Undercroft's T and drains are built from its straights (`gen/cs3_art_gutters.py`), and the drains lie under the mist banks.
  - Previews `cs_10_flow` and `cs_28_flooded`.
  - Deepmine door: the mine mouth stands in a rock spur of the Duergar range (`earth/world_sites_cs.py` `SPUR`, `stamp`: the forest tongue there turned to rock), walked up to over a grass apron from the south as the Millrace's is; the icon cells stand on `m`.
  - Depth layers (a map option): a source's `depth: {rects, layers: [{image, factor}]}` (cells inclusive; images `assets/sprites/depth/<name>.png`, far to near, 0 < factor < 1) makes the void cells inside its rects clear in the compiled chunks (`tools/depth_bake.py`: the keyed void, a ragged rock lip and a cliff face under each north rim, cleared to alpha 0 at write) and is passed through as `art.depth`. The field draws the layers tiled under the below chunks, each moving with `factor` of the camera's travel in whole art px (`src/rendering/DepthLayers.ts`, pure maths `depthMath.ts`; types `src/types/depth.ts`, validator `schemaValidationDepth.ts`). Props on such a void need `on_void` (`build_map` refuses them elsewhere). First use: the Deepmine B2's Gap. The layers are composed by `gen/depth_art.py` (`--check`) from the user's renders in `gen/user_art/depth/`. Tests: `tests/rendering/depthLayers.test.ts`, `tests/data/deepmineDepth.test.ts`.
- **Playtest fix 3 2026-12-10 (branch `cs-fix-1210c`; the plan's "Playtest fix 3", CS-L151, CS-L152).**
  - Patch-bound NPCs (CS-L151): the `showIf` / `hideIf` refresh is `src/scenes/exploration/FieldNpcPresence.ts` (out of ExplorationScene). A chest or NPC on a lever-driven patch of its own flag (`src/rendering/patchCellFade.ts`: `leverFlags`, `patchFadeAt`, `fadeProgress`) changes when the lever acts, under its dialog too, and its sprite fades with the patch at its cell (`PATCH_FADE_MS`, or a `flow` front plus `FLOW_EDGE_MS`). Its talk and collision change at once, as the patch's terrain does. Every other presence change still waits for the dialog to close. Test `tests/scenes/exploration/npcPatchFade.test.ts`; preview `cs_28_gauge`.
  - The Deepmine B4 Rift (CS-L152): the Heart lies across a chasm over depth layers. The old Heart line, an open trestle of B2's pieces, crosses it on foot (`deepmine_common.footbridge`: its void cells carry `walk_cells`). The Deep Delver waits on its landing. Test `tests/data/deepmineRift.test.ts`; previews `cs_09_rift`, `cs_09_boss`.
  - Open trestles: `deepmine_common.line(..., open_trestle=True)` lays the deckless `cs3_trestle_open_{ns,ew,curve_*}` pieces (the rail pieces with oak stringers in their gaps, `gen/cs3_art_make.trestles`) on the rail-only cells over a depth void. B2 is 70x46; its Gap winds through six bends round rock fins; chests, gates and solver results unchanged. Previews `cs0_rails` (one step down boards the cart), `cs_09_gap`.
- **Playtest fix 4 2026-12-11 (batch `int-r4`; the plan's "Playtest fix 4": `cs-r4-small` CS-L170..CS-L175, `cs-r4-mech` CS-L180..CS-L184, `cs-r4-boss` CS-L160..CS-L166, `ice-cavern` CS-L190..CS-L199).**
  - Refusals (CS-L172, rule 38): a site source's `refusals: [{rects, text, unlessFlag?}]` (`layouts/sites/site_refusals.refuse`, copied by `build_hooks.passthrough`, validated in `schemaValidationRails.ts`, type `MapRefusal`) says `text` once per press when the hero walks into a blocked cell of `rects` (until `unlessFlag` is held). The pure lookup is `src/systems/fieldRefusals.ts`; `PlayerController.moveGuard(to, blocked)` passes a blocked step to `FieldGateRefusal.blocked`, which shares the gate refusal's once-per-press key. The cells block by their own terrain; the refusal is text only. First use: the Undercroft's plague mist banks. Test `tests/scenes/blockedRefusal.test.ts`.
  - The basilisk wardens' gaze (CS-L171): a profile warden (`mire_common.lane(faces=...)`) gets a root patch on its gaze flag with `cs3_warden_<e|w>_gaze` (the open warden's top cell with a glare fan from the eye's front pixel), and the lane's first cell is `cs3_gaze_fan_<e|w>`; both are made in code from the warden art (`gen/cs3_art_make.gaze_fans`). The Sunken Temple's hall has two profile wardens at its ends. Preview `cs_11_hall`.
  - The Mire's temple stair (CS-L170) is entered on its steps from the south.
  - The Frost Shrine's world door (CS-L173) is on the Frost Shore's east lobe, beyond the pinned meltwater stream `R-frost` (`world_specs/fire.py`; a cold hint makes its snowfield). It stays canoe country (band B5): the dock's walk ends at the stream.
  - The Frost Shrine B2 cross field (CS-L174) takes five slides. `tests/sites/cs15_frost.test.ts` pins the fewest slides of both B2 fields (`fewestSlides`, over `fieldRulesIce.slideFrom`).
  - The Shadow Glen's homes (CS-L175): once `CS13_BOSS` is set the four houses open. Each house is a gate (`requiredFlag`, its shut line) plus a transition on its door cell, and a patch pair draws it open (`glen_house_<a|b>_open`). The rooms are one quiet map, `fir-shadow-glen-homes` (`fire/shadow_glen_homes.py`, place type `glen_home`), with four rooms, the villagers and one chest. Preview `cs_13_homes`.
  - Wind in motion (CS-L180): every blowing gust cell draws animated wind (`src/scenes/exploration/wind/`: `windMotion.ts` pure, 16 frames x 45 ms, streaks racing downwind with 2-px heads and dithered tails, spray motes; `WindStreaks.ts` one node per cell over the characters, shared `GraphicsContext`s, shown while the gust blows on the live flags; owned by `FieldAmbient`). The Stormspire's static streak decals and their patches are gone. Test `tests/scenes/exploration/wind.test.ts`; preview `cs0_gust`.
  - The Eyrie's rotten bridge (CS-L181): the only way on over the chasm of B1 is a 2-cell bridge whose first cell is a `once` crack; the fall lands in B2's roost, whose only way out is the root ladder in Old Talon's den (past the boss). `cs_ord_common.crack_once`. Test `tests/sites/cs17_eyrie.test.ts`; preview `cs0_crack`.
  - The Hermit's trial (CS-L182): Oddo's hatch (a `once` lever) opens a trapdoor to `ord-hermit-cellar` (place `cellar`): five carved stones (M3 sequence `cs18_trial`, `stepFlags`) walked in his journal's order unseal a box (a chest with `showIf: CS18_TRIAL`); the journal hints at the ORDEAL sites. Quiet, no boss. The site solver now honours a chest's `showIf` / `hideIf` (`siteGraph.mark`). Test `tests/sites/cs18_hermit.test.ts`; preview `cs_18_cellar`.
  - The Lost Oasis in the dark (CS-L183): every floor under the sand is `dark: {all: true}`; B2 and the vault stair have sun shutters (levers, `oasis_ruin.shutter`) that widen the light radius 2 -> 5, listed as S4 `shortcuts`. Preview `cs_20_tomb_dark`.
  - Whiteout transitions (CS-L184): a transition's `effect: whiteout` (beside `door` and the fade) blows snow up the screen to white, swaps the map under it and plays the frames back at the new place (`src/scenes/exploration/whiteout/`: `whiteoutMotion.ts` pure, 40 frames x 16 ms, 220 flakes, 15-bit; `WhiteoutOverlay.ts`; played by `FieldTransition` through its host, falling back to the fade). Hrimfell's drifts use it. Test `tests/scenes/exploration/whiteout.test.ts`; preview `cs_26_whiteout`.
- **Wave results.** CS-1 (A1, sites 1-4): 11 maps, 24 chests; land 33,017; see the plan's implementation log.
  CS-1L: the lessons' checks above, run on A1; the fixes they forced are the plan's "CS-1L result". CS-2 (ELF, sites
  5-8): 10 maps, 29 chests, 3 world doors and 1 town door, bosses 133-136; land unchanged; the plan's "CS-2 result".
  CS-3 (EARTH, sites 9, 10, 11, 28): 11 maps, 36 chests, 3 world doors (two boarded until CANAL_OPEN, their icons a
  patch pair) and 2 town doors, bosses 137-140; land unchanged; the plan's "CS-3 result".
  CS-4 (FIRE, sites 12-15): 9 maps, 34 chests, 4 world doors (all canoe country, band B5), bosses 141-144; land
  unchanged; the plan's "CS-4 result".
  CS-5 (ORDEAL, sites 16-18): 7 maps, 19 chests, 3 airship-only world doors (the Stormspire's new sea stack, the
  Eyrie, the hermit's hut, CS-L73), bosses 145-146 (cs18 none); place types `storm`, `eyrie`, `hut`; the plan's
  "CS-5 result".
  CS-6 (WATER, sites 19-21, 26): 17 maps, 45 chests, 3 world doors (airship country, band B6) and Onrac's diving-bell
  plank (needs the Oxyale), bosses 147-150 (`tests/helpers/siteBossNums.ts`);
  layouts `water/galleon_*.py`, `oasis*.py`, `lagoon*.py`, `hrimfell_*.py`, Onrac's `town_onrac_cs.py`, the world doors
  `water/world_sites_cs.py`; art `gen/cs6_art_cut.py`, `cs2_tex_cut.py --pack cs6`; the plan's "CS-6 result".
  int-cs56 merged CS-5 and CS-6: 23 sites, 22 site bosses (bestiary total 150), 135 hi-res sheets on 80 atlas pages
  (`MAX_EXTRA_PAGES` 68); the plan's "int-cs56 result".
  CS-7 (WIND, sites 22-25, 27): 20 maps, 62 chests, 7 world doors (Cairnmoor's four barrow mouths, B6; the Windworks'
  and Castle Nocturne's new land with airship landings; the Tusk Barrens on foot from Lufenia) and Lufenia's vault stair,
  bosses 151-155 (bestiary 155, 140 hi-res sheets, `MAX_EXTRA_PAGES` 73, CS-L131); layouts `wind/cairnmoor_*.py`,
  `windworks_*.py`, `star_vaults.py`, `nocturne_*.py`, `tusk_*.py` (+ `cs_wnd_common.py`), the world doors
  `wind/world_sites_cs.py`, `lufenia_vaults.py`, `town_gaia_cs.py`; art `gen/cs7_art_cut.py`, `cs2_tex_cut.py --pack
  cs7`, the mammoth field sheet; the plan's "CS-7 result".
  int-cs7 merged the playtest fixes (cs-fix-1209) and CS-7: all 28 sites, 27 site bosses (bestiary total 155), 140
  hi-res sheets on 85 atlas pages (`MAX_EXTRA_PAGES` 73), 43 world-map site icons; the plan's "int-cs7 result".
- Previews (`?mute=1&scenario=...`): `cs0_gold`, `cs0_lever`, `cs0_stones`, `cs0_maze`; `cs_01_crypt`, `cs_01_boss`,
  `cs_02_row`, `cs_02_boss`, `cs_03_cove`, `cs_03_beacon`, `cs_03_causeway`, `cs_03_boss`, `cs_04_hollow`, `cs_04_boss`;
  CS-2: `cs0_dark`, `cs0_moonstones`, `cs_05_barrow`, `cs_05_boss`, `cs_06_moonwell`, `cs_06_boss`, `cs_07_webwood`,
  `cs_07_web`, `cs_07_boss`, `cs_08_gloam`, `cs_08_rim`, `cs_08_chute`, `cs_08_boss` and the battles `cs_05_fight` .. `cs_08_fight`;
  CS-3: `cs0_rails`, `cs0_water`, `cs_09_deepmine`, `cs_09_points`, `cs_09_gap`, `cs_09_boss`, `cs_10_undercroft`, `cs_10_boss`,
  `cs_11_mire`, `cs_11_lane`, `cs_11_boss`, `cs_28_millrace`, `cs_28_boss` and the battles `cs_09_fight`,
  `cs_10_fight`, `cs_11_fight`, `cs_28_fight`; CS-4: `cs0_ice`, `cs0_sluice`, `cs_12_sandkeel`, `cs_12_boss`,
  `cs_13_mistwood`, `cs_13_lost`, `cs_13_glen`, `cs_13_boss`, `cs_14_ember`, `cs_14_boss`, `cs_15_frost`, `cs_15_boss`
  and the battles `cs_12_fight` .. `cs_15_fight`; CS-5: `cs0_gust`, `cs0_crack`, `cs_16_stormspire`, `cs_16_boss`,
  `cs_17_eyrie`, `cs_17_boss`, `cs_18_hermit` and the battles `cs_16_fight`, `cs_17_fight`; CS-6: `cs0_tide`,
  `cs0_flame`, `cs_19_galleon`, `cs_19_boss`, `cs_20_oasis`, `cs_20_boss`, `cs_21_lagoon`, `cs_21_boss`,
  `cs_26_hrimfell`, `cs_26_boss` and the battles `cs_19_fight`, `cs_20_fight`, `cs_21_fight`, `cs_26_fight`; CS-7:
  `cs0_herd`, `cs_22_cairnmoor`, `cs_23_windworks`, `cs_24_vaults`, `cs_25_nocturne`, `cs_27_barrens`, `cs_22_boss` ..
  `cs_27_boss` and the battles `cs_22_fight` .. `cs_27_fight`.

### Classic dungeons on the site path (playtest fix 4, `docs/CLASSIC_SITES_PLAN.md` "Playtest fix 4", its `ice-cavern` subsection)

The main-quest dungeons are being rebuilt one by one to the Classic sites' construction rules (audit
`~/temp/ff-game/classic_pass/audit.md`). The Ice Cavern is the pilot (CS-L190..CS-L199).
- **Classic playtest rules (2026-12-12, CS-L330..CS-L332, rules 44, 45, 47).** No NPC past a main-quest dungeon's
  entryway: every non-chest NPC on those maps is a boss, a robot, a mermaid, a creature (the keep's bats), a
  `sprite: none` thing, a mechanism statue, a story actor or a person in the entry room
  (`tests/data/dungeonNpcs.test.ts`, its `ALLOW` list and `ENTRY_ROOMS`; a new NPC needs a row); Cardia Deep's warrens
  hold nobody. No boss's post-fight scene or line names the next place to go (the town clues do). The canoe floats
  only on the world map (`fieldRulesVehicles.canoeAllowedOn`; a fixture standing in for the world says `canoe: true`,
  test-dock; `tests/systems/canoeWorldOnly.test.ts`). Previews `?mute=1&scenario=cfb_ice_shelf | cfb_marsh_canoe`.
- **`layouts/classic/classic_floor.py` `ClassicFloor(SiteFloor)`.** It applies the site rules (a wall top over a 2-row
  face, posed and answering props, edges in code) but never pads: `write_classic` refuses a top deficit, so the script
  keeps its top floor on row 3 or lower and grows down or right. It requires the map's own `chance` (0-255, FF1's from
  `ff1-travel.yaml`) and table; `SiteFloor.write_floor(chance=)` defaults to the site rule (8 with a table, else 0).
  Helpers: `prop` (the pack's `<pack>_<piece>` cells), `holes` (drawn walkable one-way drops plus their transitions,
  `cue` a look on each), `pad` (a teleport pad, `effect: warp`), `stairs_down` / `stairs_up` (a pack's 2x2 stair cut
  into the floor or a 2-row face), `keep` (cells the wall growth leaves walkable).
- **Pins.** Before converting a map, run `python3 -I assets-src/tools/layouts/classic/classic_pins.py <map>`. It writes
  `tests/fixtures/classicPins/<map>.json` from the merge base. `tests/data/classicPins.test.ts` fails on a pin (size,
  entrance, NPC or chest, patch, gate, scripted encounter, room, exit) that moved without a `moved` entry and its
  reason. It also fails on a stale quest.yaml `nonLoadBearing at:`, a debug scenario that starts on a blocked cell, a
  bad cutscene warp, and a dungeon map that is neither converted nor pending.
- **Tests.** Move the converted map from `CLASSIC_PENDING` to `CLASSIC_MAPS` (`tests/helpers/sitesRepo.ts`; with its
  place type). The site construction tests (`siteCraft`, `siteCraft2`, `siteProps`, `siteMaterials`, `siteEdges`)
  then cover it through `BUILT_MAP_IDS`.
- **Ice Cavern art.** Texture set `cs2_tex_cut.py --pack ice` -> `gen/approved/town/ice_textures` (place type
  `ice_cave`). Props `gen/ice_art_cut.py` (`--add PACK`, the pack parked in `$TF_WIP_DIR/archive/job-packs/r4/ice-cavern/pack`; `--check`, `--selftest`) ->
  `gen/approved/town/ice_props` (cells `ice_<piece>_<r>_<c>`; a `-fix<n>` job replaces the pieces it redraws). NPC
  sheets `ice_cutter_hesk` (since CS-L335 Hesk lives on Crescent's quay, `crescent` `ice_cutter`), `ice_cutter_brannoc` (`field_user.py`). Test:
  `tests/data/siteTexturesIce.test.ts`.
- **Ice Cavern layout.** B2's thin ice drops into two sealed pockets on B3, each with a stair back up to B2's arrival.
  The ice shelf is struck by talking to it (`fir_d2_shelf`, a `sprite: none` target on a shelf cell; CS-L330: Hesk is
  gone, Brannoc in B1's arrival room says where to strike).
  The levistone's plinth swaps to its empty art on `EVIL_EYE_DEFEATED` (patch `fir_d2_plinth`).
  Previews: `?mute=1&scenario=ic_door | ic_b1_hall | ic_b2_shelf | ic_b2_arrival | ic_b3_vault | ic_b3_pocket`.
- **Classic pass T0 (the shared machinery, CS-L200..CS-L219; plan "Classic pass T0").** Tranche briefs A-E and the
  pack status were scratch notes (`classic_pass/tranche_<X>.md`, `packs.md`); the packs: `$TF_WIP_DIR/archive/job-packs/classic_pass/`.
  - **Pins for every dungeon.** Every `CLASSIC_PENDING` map has its fixture already (taken at mainline 1840c95c), and
    `classicPins.test.ts` holds pending maps to it too, so a cell moves only with a `moved` entry and reason.
  - **`extra` moves with padding.** `sites/site_shift.py` `shift_extra(extra, k)` moves every place a source carries
    (XY records, rects, cell lists, rows) when `site_walls.pad_top` pads a site floor; an unknown key raises.
    `thicken(..., ways, keep)`: a `ClassicFloor` grows walls only up or down and never over its `keep()` cells, a
    room door or a place of `extra`. `write_classic` refuses a room door off its room's border.
  - **Split registries, loaded together.** `props_ar_maps.DRESS` is merged from `layouts/props_ar_dress/<dungeon>.py`
    (a map dressed twice raises). `site_places.json` / `site_props.json` take fragments `site_places.d/*.json` /
    `site_props.d/*.json` (`sites/site_registry.py`; TS `tests/helpers/siteRegistry.ts`; a key given twice raises),
    and `site_places_<pack>.py`'s `PLACES_*` / `HOUSE_PLACES_*` are collected by `site_registry.materials()`. The
    texture packs of `cs2_tex_cut.py` are `assets-src/gen/tex_packs/<pack>.json` (`--pack <id>`).
  - **Classic texture sets.** 12 packs `cl_*` (14 place types: `fiend_ruin`, `fiend_past`, `marsh_bog`, `keep_ruin`,
    `cave_dwelling`, `earth_cave`, `earth_deep`, `volcano`, `citadel`, `dragon_warren`, `waterfall_cave`,
    `sea_shrine`, `mirage`, `sky_tech`) -> `gen/approved/town/cl_<pack>_textures`, materials `clt_<place>_<piece>`;
    place types `site_places.d/classic.json`, kits `site_places_classic.py` (`~` the set's fifth piece: water, Gurgu's
    lava, the Mirage shaft, the Sky Castle's sky). Test `tests/data/siteTexturesClassic.test.ts`.
  - **Teleport pads.** A transition `effect: warp` plays a pillar of light out and in (`src/scenes/exploration/warp/`:
    pure `warpMotion.ts`, `WarpOverlay.ts`; `FieldTransition`'s host `warp`); `ClassicFloor.pad()` /
    `sites/site_holes.warp_pad` draws the pad, its warp transition and an idle cyan glow. Test
    `tests/scenes/exploration/warp.test.ts`.
  - **Lava in motion.** A source's `lava: {ground: <legend name>}` makes the compiler write `MapData.lava` (the water's
    shape, `site_paint.lava_field`, patch-aware); the field draws it with `WaterShimmer` under `LAVA_MOTION`
    (`src/scenes/exploration/lava/lavaMotion.ts`: veins creeping east, bubbles swelling and bursting). Gurgu B1-B5
    carry it (`gurgu_common`). Test `tests/scenes/exploration/lava.test.ts`.
  - **Drawn drops.** `sites/site_holes.drop_holes` (any floor; `ClassicFloor.holes`): a walkable hole prop per cell,
    its transition, and with `cue` a look on each (rule 21; the Ice Cavern's thin ice now says it will give way).
  - **Main-boss approach (the S7 equivalent).** `src/sites/mainBoss.ts` `MAIN_BOSSES`: on its own map, from its
    near-side entrances, a boss is `bypassed` when nothing behind it is lost while it stands, `wide` when it is met
    from more than one cell. `tests/sites/mainBoss.test.ts` pins today's findings in
    `tests/fixtures/mainBossFindings.json` (a list that only shrinks; a converted map takes no new row).
  - **Construction tests on every converted map.** `siteOpenings`, `siteGraves` and `siteMechanicsVisible` now run on
    `BUILT_MAP_IDS` too (a pack's `<pack>_stair_*` counts as a stair).
- **Classic pass tranche A (the Western Keep, Marsh Cave, Matoya's cave; CS-L220..CS-L239; plan "Classic pass
  tranche A").** All six maps are `ClassicFloor`s in `CLASSIC_MAPS`: `elf/keep.py` (+ `keep_2f.py`, `keep_common.py`; place `keep_ruin`), `elf/marsh_b1.py`
  .. `marsh_b3.py` over `elf/marsh_common.Floor` (`marsh_bog`; the set's water, peat banks, `coffin()` a lying 2x1 that
  speaks), `a1/matoya.py` (`cave_dwelling`; the broom's backwards line kept). Their AR rows moved into the scripts
  (`props_ar_dress/keep.py` and `marsh.py` deleted). Prop packs (the user's ChatGPT renders via Drive, self-approved):
  `gen/approved/town/keep_props`, `marsh_props`, `dwell_props` (cells `keep_*`, `marsh_*`, `dwell_*`; tranche B's Sage
  cave may use `dwell_*`), cut by `python3 -I assets-src/gen/cla_art_cut.py` (`--check`, `--add PACK`, `--selftest`;
  renders `gen/user_art/cla_<pack>/`; a later `-fix<n>` job replaces its pieces: the cot). Kinds and lines in
  `site_props.d/classic_a.json`. Bosses single file: Astos is met only from (14, 8) up a rubble aisle; the Marsh
  crown's keepers only from the B3 causeway (7, 4), the bier at (7, 3) (patch `elf_d_bier_taken` drops the crown on
  `MARSH_GUARD_DEFEATED`). The B2 east pit is a drawn 2x2 `holes(..., cue=)`. `cs2_tex_cut.py` takes a recipe's
  `spill: {piece: tol}` (a wider despill, logged; the marsh tuft decal). Fix round (CS-L237): the marsh set is
  `cl-tex-marsh-bog-fix1` (dark ceiling 35, lit face 118, peat floor 79, pale boardwalk 143, green-teal bog water 58;
  T0's set in `_retired/cl_marsh_textures_v1/`). The marsh's floor lights (lantern, mushrooms, cauldron, B3's
  braziers) are placed unlit with a glow-only light of 12 / 16 px (`marsh_common.dress_ar`, `LIGHTS`): a prop flame's
  wide runtime glow read as a dithered box on the dark peat, which siteEdges cannot see. Test
  `tests/data/classicPropsA.test.ts`.
- **Classic pass tranche B (EARTH; CS-L240..CS-L259, plan "Classic pass tranche B").** The Cavern of Earth B1-B5,
  the Giant's Tunnel and Sarda's cave are `ClassicFloor`s. The cavern uses `earth/cavern_common.Floor`: `earth_cave` for
  B1-B3 and `earth_deep` for B4-B5. The tunnel is `earth_cave` and Sarda's cave is `cave_dwelling`. Their props are the
  `erc` pack (`gen/approved/town/erc_props`, cut by `gen/earth_art_cut.py --add PACK | --check`; the pack's jobs are in
  `~/temp/ff-game/classic_pass/b/pack/`; kinds and poses are in `site_props.d/earth.json`).
  - **Bosses.** Each boss is met single file. The vampire waits in a notch at (34, 13)/(34, 14) and the charnel stair
    behind him leads to the rod seal. The Sovereign stands at the head of a one-cell dais stair at (15, 7)/(15, 6), with
    the altar behind him.
  - **Behind the bosses.** Each far side has a root entrance (`charnel`, `dais`), because a static NPC blocks the
    compiler's reach.
  - **State patches.** The state props are art-only patches with `nonLoadBearing` rows: `ert_d_bier`, `ert_d_seal`,
    `ert_d_altar`, `ert_giant_moved` and `ert_giant_sleeps`.
  - **The giant.** He is a floor prop with a talk-only NPC (`sprite: none`); the NPC alone closes the throat (GT-36).
  - **Walk-start scenarios.** `clb_earth_door`, `clb_earth_seal`, `clb_giant_door`, `clb_sage_door`.
- **Classic pass tranche C (FIRE + ORDEAL, CS-L260..CS-L281; plan "Classic pass tranche C").** Gurgu B1-B5
  (`fire/gurgu_*.py`), the Citadel 1F-3F (`ordeal/citadel.py`) and Cardia Deep (`ordeal/cardia_deep.py`) are
  `ClassicFloor`s on their sets (`volcano`, `citadel`, `dragon_warren` for the warrens; the village keeps `drg_wall` /
  `drg_floor`). Their AR dressing moved into the scripts (`props_ar_dress/gurgu.py`, `citadel.py` and `cardia.py` are gone).
  - **Gurgu's lava** is now `_`, the set's fifth piece, under the `floor` legend name: walkable, 1 HP a step (`gurgu_common.lava_rects`),
    and moving with `lava: {ground: floor}`. Since the review (CS-L280) every pool, stream and field is drawn by
    `fire/gurgu_lava.py` (`pool`, `ford_stream`, `shore`, `limit_runs`; no straight lava edge over 4 cells), banked with
    the set's rubble decals as a cooled crust (`crust`, `%`).
  - **The Citadel's rock** is `temple_wall_top` in deep slate, not the set's pale gridded ceiling (CS-L281). The Ashen Queen kneels in B5's one cleft (14, 21-23), with the crystal's altar
    (patch `gurgu_b5_altar`) behind her.
  - **The Citadel.** Citadel 2F's teleports are warp pads (`pad`). 1F's throne and arch veil are patches on `ORD_O_THRONE`.
    3F's guardian kneels in a wall's one gap (7-8, 10).
  - **The Evil Eye** (`ice_b3.py`) waits in a 1-cell mouth (33, 4), with the plinth (35, 3) behind it and the ward patch `fir_d2_ward`; since CS-L341 it is a step trigger (no NPC), the cell free once `EVIL_EYE_DEFEATED` is set.
  - **Prop packs** (Drive, the user's ChatGPT renders) are cut by `python3 -I assets-src/gen/classic_c_art_cut.py` (`--add PACK`,
    `--check`, `--selftest`; recipe `gen/user_art/classic_c/recipe.yaml`) into `gen/approved/town/{gurgu,citadel,warren}_props`
    (cells `<sheet>_<piece>_r_c`). The prop kinds are in `site_props.d/c.json`.
  - **Walk scenarios:** `?mute=1&scenario=clc_gurgu_door | clc_citadel_door | clc_cardia_door` (a level-40 party at the world door,
    encounters off).
- **Classic pass tranche D (CS-L280..CS-L299; plan "Classic pass tranche D").**
  - **Converted maps.** `waterfall-cave`, `sea-shrine-b1` .. `-b5` and `mirage-1f` .. `-3f` are on `ClassicFloor`, through
    `layouts/classic/tranche_d.py` `DFloor`, and all are in `CLASSIC_MAPS`. `DFloor` adds `put` (the prop pose), stairs that face their entry, and `write_*` `roots` (entrance names or cells).
  - **Packs.** The prop packs are `approved/town/{wfc,ssh,mrg}_props`, cut by `gen/cld_art_cut.py` (`--check`) from
    `gen/user_art/classic_d/`, with kinds in `site_props.d/d.json`.
  - **Mirage shaft.** 2F's open shaft draws the depth layers `mirage_far` / `_mid` (`gen/cld_depth_art.py`). Its
    cracked span is a drawn hole down to 1F `shaft`.
  - **Mirage ring.** 3F's ring transitions are `effect: warp`, and its console and ring patches light on `SKY_FORTRESS_OPEN`.
  - **Sea Shrine boss.** B5's Sovereign is met single file at the end of a coiled causeway (`shrine_b5.COIL`).
  - **Thin margins for E.** The Mirage + Sky clear tour has 20 steps left (1220 of 1240), and its chests 2.
  - **Balance and preview.** S31's grind is 13.5. Preview `?mute=1&scenario=w_cld_waterfall_door`.
- **Classic pass tranche E (CS-L300..CS-L319; the plan's "Classic pass tranche E").** The Temple of Fiends (`fiend_ruin`), the Sky Castle 1F-5F (`sky_tech`) and the Temple of the Past 1-5 plus `past-chaos` (`fiend_past`) are on ClassicFloor and in `CLASSIC_MAPS`. Every boss is met single file: Garland at the top of a rubble neck, the hollow seraph on 5F's altar bridge, each fiend of the past at the end of a one-cell neck, and Chaos under the dais. `mainBossFindings.json` has no row left for these maps.
  - **Art.** Prop sheets `gen/approved/town/clsky_props` and `clfiend_props` (cells `clsky_<piece>_<r>_<c>`, `clfiend_...`) are cut by `python3 -I assets-src/gen/cl_e_art_cut.py` (`--pack sky | fiend`, `--check`, `--add PACK DATE`, `--selftest`; recipes `gen/user_art/cl_e/`). A `-fix<n>` render replaces only the pieces it redraws (the painted shadow).
  - **Off / on pairs.** The past's floor-2 wards draw `clfiend_ward_closed` / `_open`.
  - **Warp pads.** The Sky Castle 2F teleports are warp pads (`ClassicFloor.pad`). `arProps.test.ts` leaves out their glows.
  - **Cloud sea (CS-L352).** The Sky Castle's open sky (1F, 2F, 5F) is void `x` over three parallax depth layers `skycastle_far` / `_mid` / `_near` (factors 0.2 / 0.45 / 0.7; `wind/sky_common.open_sky`; composer `python3 -I assets-src/gen/sky_depth_art.py`, `--check`; render `gen/user_art/sky_depth/`). Test `tests/data/skyCastleDepth.test.ts`; previews `cfb_sky_1f | _2f | _5f`.
  - **Tests and figures.** `readRgbaPng` reads 1-, 2- and 4-bit palette PNGs. The thin travel row is the Temple of Fiends clear tour, 210 against a window of 156-212.
- **int-classic (the merged pass, CS-L320..CS-L323; plan "int-classic result").** Every main-quest dungeon but `dwarf-hall` (still `CLASSIC_PENDING`) is in `CLASSIC_MAPS`. The S31 grind is 16.0. A prop kind has one pose across the `site_props.d` fragments (`skulls` is `floor`). Sky Castle 1F's beam down to the Mirage is two warp pads. Art-only patches and GT-34's refight stairs behind a single-file boss neck carry `nonLoadBearing` rows. On a loaded machine the mutation suite needs `QUEST_MUTATE_JOB_TIMEOUT_S=3600`: job G#4, cavern-earth-b3's `ert_d_seal`, took 1,447 s.
- **Classic playtest fix, group story (CS-L340..CS-L349; plan "Classic playtest fix (2026-12-12)").**
  - **Cutscene fights.** An NPC `cutscene` may name `fight: <npc id>`: when the cutscene ends, that NPC's scripted encounter starts (`FieldNpcActions`; test `tests/scenes/exploration/cutsceneFight.test.ts`). The Western Keep's false king uses it (crown -> Astos at once); the false king and Astos wear their own sheet `false_king`.
  - **Waterfall guardian.** `waterfall-cave` (4, 8): a boss-flagged step fight `WATERFALL_GUARD_DEFEATED` (S21's grant since CS-L373, was the local `WAT_O_FALLS_GUARD`; a save holding the old id loads with the new one, `src/systems/renamedFlags.ts`) (3 dragon zombies + 2 king mummies) in the one-cell passage to the robot's vault. Test `tests/balance/w_wat_o.test.ts`.
  - **Crystal exits.** `ClassicFloor.exit_pad(x, y, flag, piece=...)` (`sites/site_holes.exit_pad`): a patch `<map>_exit_pad` on the flag, a `warp` transition per cell to the map's `exit`, gated by `requiredFlag`, and a glow. Placed by the four crystal altars (cavern-earth-b5, gurgu-b5, sea-shrine-b5, sky-castle-5f). Test `tests/data/crystalExits.test.ts`.

### Town themes (AR-W2)

**The reference for any future town art is `docs/TOWN_THEMES.md` with its concept art in `docs/art/town_themes/<town>/`**
(the user-approved theme per town: concept, 15-bit palette, building language, set pieces; Onrac and Gaia the main
concepts, their alternatives not chosen; Crescent's canals; Melmond's siege static; exteriors only so far). The cells
are re-cut offline by `python3 -I assets-src/gen/town_theme_cut.py` (`--check`; data `town_theme_spec.py`) into
`assets-src/gen/approved/town/theme_<town>.{png,json}`, and each town script applies its row of
`assets-src/tools/layouts/town_theme.py` (`roof=` / `wall=` theme styles, the themed inn and house prefabs, the set
pieces, Crescent's canals) before it writes its source. `build_map.styled()` looks up an approved `name@style` first;
`chimney@<roof>` replaces the chimney. Test: `tests/data/townThemes.test.ts`. **Pass SPU (user ruling 2026-12-06): the 40 placed set pieces are the user's ChatGPT renders** (`gen/user_art/setpieces/`, six sheets from `~/temp/ff-game/setpiece_packs/`, decoded on their exact grid by `gen/setpiece_user.py` over `gen/user_grid.py`); `town_theme_cut.py` writes each over its cells and lists it under the sheet's `user` (the Bedrock sources that fed only replaced pieces say `superseded: user`); the house modules, inns and materials stay Bedrock; the four unplaced pieces and the buildings with doors too. Old sheets: `_retired/theme_<town>_v1/`. Pass BDU (2026-12-08) added the eight buildings with doors the same way (Cornelia's hall, Lufenia's four villas, Pravoka's two houses and tavern; renders `gen/user_art/setpieces/bldg-*-v2.png`, drawn at native size: `user_grid.decode(pitch=1, speck=24)`); their doors and collision come from the prefabs, unchanged. Pass PVU (2026-12-08) made every Pravoka house bespoke: the 12 modular houses and shops are new cells `pra_h_<house>` (renders `pravoka-houses-{a,b,c}.png`, four per Drive job, built by the tools repo's `packs/build_house_jobs.py`; `setpiece_user.NEW_IN` adds cells a sheet did not have), swapped in as prefabs by `town_theme.py` (a swap's `"no_sign"` drops the pasted shop sign: the art draws its own), and the inn `inn_pra_tar` is `pravoka-inn.png` (`inn_no_sign`); Pravoka has no modular house left (`townThemes.test.ts` `BESPOKE`); collision and transitions unchanged; old sheet `_retired/theme_pravoka_v3/`. Pass town-houses (2026-12-08) did the same for every other town with houses (Cornelia, Elfheim, Melmond, Crescent, Onrac, Gaia, Lufenia): cells `<pfx>_h_<house>` (`cor`, `elf`, `mel`, `cre`, `onr`, `gai`, `luf`), renders `<town>-houses-<a..e>.png` (plus `melmond-boarded`, `gaia-shuttered`), imported by the tools repo's `packs/import_town_houses.py`; a swap's door `None` is a doorless building (Melmond's boarded farmstead, Gaia's shut wind-reader's house, Lufenia's row houses); every inn `inn_no_sign`; no town keeps a modular house (`BESPOKE`), only the castles stay modular facades; collision and transitions unchanged; old sheets in `_retired/` (`docs/RETIRED_SPRITES.md`). Test: `tests/data/setPieces.test.ts`. AR-W3 redid Lufenia (`luf_roman`: a
modular terracotta roof every house width can use, gold-ribbed domed villas, the rotunda inn; `clean` repaints SD3.5's
wall cracks, `town_theme_clean.py`).

**Town dress (pass TD, `docs/TOWN_DRESS_PLAN.md`).** Onrac and Gaia carry their own static props in their themes: 16 + 15 props (Stable Image Ultra until TDU, now the user's renders) (Onrac: cod racks, a net drying frame, crab pots, anchors, buoys, a mermaid figurehead, a whale-bone arch, a fish stall, pilgrim shrines, tar kettles, bollards, rowboats ...; Gaia: cairns, chimes, vanes, windsocks, heather, dry-stone walls, skeps, fleece, a spinning wheel, rope, millstones, a barometer, a trough, flag lines, herbs) in `gen/approved/town/props_td.{png,json}` (cells `td_<id>_<r>_<c>`; prompts and picks `gen/town_dress_spec.py`, driver `gen/town_dress_gen.py`, cutter `gen/town_dress_cut.py --check`), placed by `layouts/town_dress.py` (`collide: alpha`, `alpha_min` 0.05) from the tables `water/town_onrac_dress.py` / `wind/town_gaia_dress.py`; tall ones walk behind all but their base row (the walk-behind default). Pass TDR (user ruling 2026-12-04) re-rolled five of them (`onr_buoys`, `onr_netpile` 2x1, `gai_ropecoil`, `gai_vane`, `onr_shrine` 2x2); the old picks are in `gen/town_dress_spec.py` `RETIRED` and `gen/approved/_retired/props_td_v1/`. Pass TDN replaced the net heap with `onr_netframe` (2x2): a Bedrock render of the frame (posts, crossbar, cork floats) with the net drawn in code by `gen/town_dress_net.py` (the cutter's `net` option, settings `town_dress_spec.NETFRAME`; deterministic); the heap is in `RETIRED_V2` and `_retired/props_td_v2/`. **Pass TDU (user ruling 2026-12-06): every prop is now the user's own ChatGPT render** (`gen/user_art/props_td/<pack>.png`, six sheets from the packs in `~/temp/ff-game/prop_packs/`), decoded on its exact pixel grid by `gen/town_dress_user.py` (piece count, uniform blocks, footprint fit; no resampling) into the same cells; the Bedrock sheet is `_retired/props_td_v3/`. Previews `?mute=1&scenario=td_onrac | td_gaia`. Test: `tests/data/townDress.test.ts`.

**Cardia Deep (pass CD).** The dragon great village under the Cardia isles has its own approved brief,
`docs/DRAGON_CITY_BRIEF.md` (concept, palette, architecture, districts, set pieces, NPC dress), with its concept art in
`docs/art/cardia/` and its implementation plan `docs/CARDIA_PLAN.md`. Its cells are the `dragon` sheet of
`town_theme_spec.py` (`theme_dragon`: `drg_*` set pieces, the `drg_wall` / `drg_floor` materials; cut option
`bg_passes` for a two-tone backdrop) and the `drake_brazier` prop (`props_ar`, purpose `ar_dragon`).

### Town landmarks (LANDMARKS, user ruling 2026-12-03)

FF1 landmark nods, all on generated sources (test: `tests/data/townLandmarks.test.ts`; previews `?mute=1&scenario=lm_elf_graves | lm_matoya_broom | lm_queen | lm_queen_rescued | lm_melmond_ruins | lm_lufenia_signs | lm_lufenia_read`):
- **Elfheim's graveyard** (`elf/town_elfheim.py` `GRAVES`): six pale-stone markers (Melmond's `mel_cross` / `mel_stone`, style `pale_stone`) on the rise east of the castle apron, a dirt path and an elf lamp; inspect cells "Here lies Link.", an Erdrick nod pointing to his tomb east of Cornelia, four elven epitaphs.
- **Matoya's backwards broom** (`a1/matoya.py` `backwards`): `broom_2` says a true world-map hint spelt backwards (the wrap; after the herb, the airship's grass-only landing). There is no world-map key in this game, so no broom mentions one.
- **Queen Jane** (`castle_rooms.py` `QUEEN`, Cornelia Castle 2F (20, 8), west of the King; the plant there is gone and the dais pillars are `behind_rows: 0`): lines for the captive princess, the rescue, the intro's end, the bridge, Bikke's ship and the airship. She wears her own sheet `queen` (the user's ChatGPT render, imported 2026-12-04 by `gen/field_user.py`, untinted).
- **Melmond's ruins** (`earth/town_melmond.py` `RUINS`): two new fallen-in houses (5x4 footprints at (31, 3) and (36, 21); back wall and side stubs in `@mel_siege_rot` walls, boulders, a tipped barrel, a crate; no door, no interior) with an inspect line each; every house with an interior stays.
- **Lufenia's written words** (`wind/lufenia_people.py` `landmarks` / `in_tongue`): the gate sign (19, 27), the orrery (17, 15) and a lectern (13, 14) read in the old tongue (each word swapped for one of `TONGUE`'s, deterministic) until `LUFENIAN_LEARNED`, plain afterwards.

### New Cutscene

Cutscenes are scripts in `assets/data/cutscenes.yaml`, played by `CutsceneManager` (`src/systems/`) through injected `CutsceneDeps`.

- Steps: `dialog` (`text`), `fade_out` / `fade_in` / `wait` (`duration` ms), `set_flag` (`flag`), `heal_party`, `warp` (`map` plus a named `entrance` or `x`/`y`, optional `facing`; put it behind a fade) and `backdrop` (`image`: a staged background id, or `null` to clear; optional `dim` in (0, 1], e.g. the opening's first page at 0.35).
- `CutsceneRegistry` drops (with `console.error`) a script with an unknown step type, a `warp` without a map and place, or a `dim` outside (0, 1].
- A host without the `warp` or `backdrop` dep logs `console.error` and the cutscene goes on.
- Staging steps (CS-L351, `src/systems/cutsceneStage.ts`; field host `src/scenes/exploration/FieldActors.ts`): `actor` (`npc`, `sprite`, `x`, `y`, `facing?`: a cutscene-only figure from a field sheet), `npc_walk` (`npc`, `path` of 4-adjacent cells, `stepMs?` 300, `shake?: {ms, px?}` at every footstep; an actor or a map NPC), `actor_remove` (`npc`), `shake` (`duration`, `px?`) and `patch_view` (`patch`, `hidden`: hold a patch overlay out of view whatever its flag; `BakedMapRenderer.heldPatches`). All of it is released when the cutscene ends. Where things end up afterwards must be the flags' (`showIf` / `hideIf`, a patch's flag), so that a save loads them in place. First use: the giant of the tunnel (`ert_giant_feast`) walks to his niche; preview `?mute=1&scenario=cfb_giant_feast` (`cfb_giant_asleep` after it). Test `tests/systems/cutsceneStage.test.ts`.

### Input Hold-offs

`InputManager.holdOff(frames, actions?)` spends the presses so far and makes `isJustPressed` false for `frames` updates (per action; a later call keeps the larger count). `isPressed` is unaffected. It is used at:
- **scene entry:** `Game` builds `SceneManager` with `onSettled` → `holdOff(SCENE_ENTRY_HOLDOFF_FRAMES)` (8), so one confirm press never reaches the next scene;
- **dialog close (field only):** `ExplorationScene`'s `DialogManager` gets `closeHoldOffFrames: DIALOG_CLOSE_HOLDOFF_FRAMES` (24, confirm only), so mashing after a talk doesn't restart it;
- **cutscene end:** field cutscene dialog steps take confirm at once (`holdOff: false`); the 24-frame confirm hold-off comes once when the cutscene ends.
- **controls hint (FX-R, P3-R1):** the first-run hint over the field (`ControlsHint`, until `ff1_controlsSeen` is stored) is dismissed by any key and the key still acts on that frame; it used to swallow the first press of a fresh browser (the airship did not land on the first confirm).

### Typed text (QOL names)

`InputManager.typedKeys()` lists the text keys pressed since the last `update()` (printable `e.key` characters as typed, plus Backspace / Enter / Escape; key repeat kept; Ctrl / Meta / Alt chords, IME composition and a key whose action is held off left out; emptied by `update()` and `holdOff()`). A reader that acts on one calls `consumeKey(code)`, which spends that key's action for the frame. No other scene reads them, so every other scene behaves as before. The party-creation name grid (`src/ui/NameEntryGrid.ts`) is the one reader: a typed character the grid has is entered (case kept, others ignored; the cursor jumps to its key), Backspace deletes (stopping at an empty name), Escape is cancel (delete, or back to the class menu when empty), Enter finishes the name as End does; Z and X type letters there and never confirm / cancel. The arrows still move the cursor, and after an arrow move Enter and Space pick the highlighted key until the next typed character. Test mocks of the input need `typedKeys: () => []` and `consumeKey` (`tapInput` has them). Tests: `tests/core/InputManagerTyping.test.ts`, `tests/ui/NameEntryTyping.test.ts`, `tests/scenes/PartyCreationTyping.test.ts`.

### Field engine notes (FX-C)

- **The wrap (WR):** on a wrapped map `PlayerController` steps to an unwrapped drawn target (-1 or W) and normalises
  tile, sprite and camera at the step's end (one period jump, invisible); `playerMove`, `gridX`, `targetTile` and
  `facingTile` are canonical. The camera never clamps (`Camera.setMapBounds(w, h, wrap)`). Each frame
  `ExplorationScene.update` restores, runs the field (`step`), then `WrapImages.apply` (`src/rendering/wrapImages.ts`)
  shifts every world child to its image nearest the camera by its bounds; the layers take the sentinels
  `WRAP_BELOW_Z` / `WRAP_ABOVE_Z` (D-WR-10). Chunks draw at their images (`chunkStreaming.rectChunks`), patches by
  `nearestImage`. A child that places itself in `onRender` must be skipped: the vehicle parts are
  (`FieldVehicleSprites.vehicleParts`, `setVehicleWrapOffset`; D-WR-9). Dev probe: `window.__field = { cell, mode,
  zone }` (`fieldProbe.ts`).

- **Encounter zone of a step:** `playerMove` fires before `FieldVehicles.afterStep` changes the mode, so `EncounterSystem.setStepModeResolver` (set by the exploration scene to `modeAfterStep` from the step origin) makes the lookup use the mode the step ends in. A canoe step onto a river cell rolls the canoe zone, not the walking zones with a hole. `tests/data/overworldZoneCoverage.test.ts` fails when a walking or canoe cell outside act 1 falls through to the act-1 table (the Water and Wind tarns have canoe zones `wat_streams` / `wnd_tarns`).
- **Rooms with doors (pass PT3-R, `docs/PLAYTEST_PT3_PLAN.md` R1, its room table and "PT3-R result"):** a map source's
  `rooms: [{id, rects, doors: [{x, y, doorArt?}]}]` (written by the layout scripts through `common.Room.room()` /
  `door_gate()`; validated by `src/core/schemaValidationRooms.ts`: rects on the map, doors on a rect's border or just
  outside it, walkable, rooms disjoint). The compiler (`tools/rooms_bake.py`, from `build_hooks`, in the compiler
  closure) copies them, adds each room's `roof` box and bakes `roof_<room>.png` (the map's wall top over the interior
  and its back wall; the Sky Castle's parapet masonry, its wall top being open sky) and the door frames `door_iron`
  (a locked door), `door_plain` (unlocked) and `door_open` (while someone stands in it): the AR iron door, bar gate and
  raised portcullis at half size. A **locked** door is an ordinary `keyItemGates` entry on the door cell (`mystic_key`;
  optional loot rooms have `nonLoadBearing` rows in `quest.yaml`), so the verifier and `--mutate` are unchanged.
  Runtime: `FieldRooms.ts` on the pure `roomState.ts`. Outside, the roof is drawn at zIndex `aboveZIndex(map) - 1` (above the characters,
  below the above-art) and the room's NPCs, chests and flames are hidden; inside (the door cell counts as inside), the
  roof hides and a black mask covers every cell outside the room (above the characters and the above layer, below the
  HUD), outside NPCs / chests / flames hidden; a hero in a north door draws over the mask (`FieldRooms.headZ`); a save
  loaded inside shows the inside view. 42 rooms on 23 maps (7 locked: the Temple of Fiends treasury, Cornelia's royal
  vault, the Elfheim vault, the keep's reliquary and armoury, Marsh B3's vault, the Dwarf strongroom). No rooms on the
  world map, no Mode 7. Per-dungeon door art is a later ChatGPT pack (the tools repo's `specs/pt3_packs/doors/`, with side
  doors). Tests: `tests/core/schemaValidationRooms.test.ts`, `tests/scenes/exploration/fieldRooms.test.ts` (the mask on
  every view cell of every built room, doorways), `tests/data/rooms.test.ts` (every table row in its compiled map).
  A stair cut into a room's wall has its transition row just outside the rects: `FieldRooms` reads the rooms through
  `roomState.withExits` (CS-L350), which adds every transition cell 4-adjacent to a room to that room, so the stair is never
  masked from inside (`tests/data/roomStairs.test.ts`).
  Previews: `?mute=1&scenario=pt3_temple_room` (`_key`, `_inside`), `pt3_castle_treasury` (`_key`),
  `pt3_marsh_b3_room` (`_key`), `pt3_elfheim_vault_key`, `pt3_keep_niches_key`, `pt3_dwarf_strongroom_key`,
  `pt3_sea_shrine_b2_room`, `pt3_marsh_b2_room`, `pt3_sky_castle_room`, `pt3_past_temple_room` (each + `_inside`).
- **No bounce (PT3-R):** a shut gate refuses the step in place. `PlayerController.moveGuard` asks
  `FieldGateRefusal.refuse`, built on `fieldRules.gateRefusal(map, from, to, mode, state)` (on `gateCheck`, the one rule
  path), before a move starts: the hero turns to face the gate, never moves, and the gate's message shows once per
  press. `fieldStep` is unchanged (a refused step yields no move and no flags). Every gate, the bridge too. Test:
  `tests/scenes/gateNoBounce.test.ts`.
- **Flag-driven NPCs:** `ExplorationScene.refreshNpcPresence` follows `showIf` / `hideIf` as flags change (polled each field frame by a cheap signature, plus cutscenes and `onResume`); NPCs leave and arrive (`NpcPresence.ts`, `MapLoader.createNpc`, `MapLoadResult.npcDefs` = the whole NPC list). An NPC never appears on the hero's cell or the one about to be entered.
- **`sprite: none` (PT3-B3):** a map NPC with `sprite: none` draws nothing and never wanders: a talk-only target (the sleeping prince on his bed's head cell, `elfheim_prince`, talked to from `PRINCE_TALK` (6, 3)). `NPC.ts` (`NO_SPRITE`, `npcDrawsSprite`, `talkOnly`), `MapLoader` loads no texture, the map validator refuses it with `wander` or `tint`, `build_map.validate` lets it stand on a blocked cell, asset coverage skips it. Test: `tests/systems/npcNoSprite.test.ts`.
- **Ambient smoke (SMOKE):** a map's `ambient: [{kind: smoke, x, y, ox, oy}]` (validated by `schemaValidationAmbient.ts`; the volcano's is FIRE's content's, art px (26, 12)) is drawn by `FieldAmbient.ts` as `SmokeColumn`s (`src/scenes/exploration/smoke/`) in the style `VOLCANO_SMOKE` (`smokeStyles.ts`; the user's pick, option e of the SMOKE experiment): 7 white cauliflower billows with a dark outline, lit from the top left, r 10 -> 26 art px, rising 110 art px and spreading at the top on a 5.2 s loop, fading by a Bayer dither (binary alpha, 15-bit colours, whole art px). The shapes are `smokeShapes.ts`, the pure motion `smokeMotion.ts`; the bitmaps are shared `GraphicsContext`s built once per art scale, so a frame allocates nothing. Check it with `?mute=1&scenario=smoke_volcano` (Debug on the title screen).
- **Flame ambient (AR-P2):** `{kind: flame, prop, x, y, style?}` in a map source (the prop's top-left cell; `props_ar.place` writes them) is resolved by the compiler (`tools/ambient_flame.py`, from `build_hooks.ambient`) into `{kind: flame, x, y, ox, oy (the light's centre), style: fire | purple | green | cyan | lamp, glow (radius, art px), foot (the prop's bottom row), mask: {dx, dy, rows, tongue}}` (`schemaValidationAmbient.ts`); a source flame without `prop` takes `style`, `ox`, `oy`, `glow` and draws the glow only. `FieldAmbient.ts` draws each as a `FlameLight` (`src/scenes/exploration/flame/`): the flicker (the mask's flame pixels, ramp levels by brightness, step along the style's 4-colour 15-bit ramp by a per-frame noise per 2-px row; with `tongue` some columns drop their top 1-3 px inside the flame's top quarter; lava and embers only cycle the palette) and the glow (a 1.4:1 floor ellipse of two Bayer 4x4 rings, 8/16 inside 0.55 r and 4/16 out to r, fixed to the floor's art px grid, drawn additively with the style's fixed 15-bit lift, radius breathing +-12 %), 8 frames x 110 ms, each light on its own phase (`lightPhaseMs`). The glow sits under every character (zIndex 0); the flame sorts with the characters at the prop's foot. The frames are shared `GraphicsContext`s per mask, style and art scale (`flameMotion.ts` is pure), so a frame swaps two contexts and allocates nothing. The additive lift lands within 2 of 255 of the 15-bit grid (an add cannot snap). Tests: `tests/scenes/exploration/flame.test.ts`. Previews: `?mute=1&scenario=ar_flames` (Gurgu B3), `ar_marsh`, `ar_keep`, `ar_earth`, `ar_gurgu`, `ar_ice`, `ar_shrine`, `ar_sky`, `ar_mirage`, `ar_past`, `ar_citadel`.
- **Diagnostics** (`src/core/diagnostics.ts`): `?trace=1` (or `localStorage.ff1_trace = '1'`) logs every scene change, error, rejection, page unload and Vite full reload to the console and `window.__trace`; off by default. A lost WebGL context and a halted game loop always show a banner over the page. The dev server ignores `.claude/` (`vite.config.ts`), which stopped agent worktrees from reloading the page.

### Classic FF1 rules (pass CG, `docs/CLASSIC_GAPS_PLAN.md`)

The NES FF1 facts behind them are cited in the plan (DIS: Disch's disassembly; MECH: the GameFAQs mechanics FAQ).

- **The manifest.** `assets/data/ff1-manifest.yaml` lists FF1's content: the 80 gear, the consumables, the key items,
  the 64 spells with their learn lists, the 128 bestiary enemies and the music tracks.
  - Each row is mapped to a game id. `tests/data/ff1Manifest.test.ts` fails on any absent row.
  - New gear without an FF1 counterpart goes in that test's `NON_FF1` list.
- **Statuses after a battle.** Only dead, stone and poison leave a battle, one of them, by dead > stone > poison; a
  0-HP member counts as dead (`StatusTracker.leaveBattle`, called in `BattleStateMachine.finish` and on save load).
  - A mid-battle dispel (`clearBattleState`) leaves ailments alone.
  - MUTE blocks the Item command, consumables and worn items alike.
  - A paralysed hero recovers at 25 % per turn, and a sleeping hero wakes when rand(0..80) < its max HP.
- **Enemy touches.** `attackStatus` rolls once per connecting hit: max(1, 100 - magic defence) out of rand[0, 200]
  (`src/battle/attackStatus.ts`). A hero whose armour covers the status's protection category is missed.
  - A party that is all fallen or stone is defeated.
- **Ambush and first strike.** Only random battles that can be run from roll (`src/battle/openingRound.ts`,
  `TriggerOptions.random`). A formation's rate is the highest `surprise` of its enemies (`enemies.yaml`, default 4).
- **Field poison.** 1 HP per step, never below 1, on every map; on the world map only on foot (`fieldPoison.ts`).
- **Spells and charges.** `spells.yaml` `learnBy` is FF1's per-spell list, and `canLearn` honours it for the classic
  classes and their copies; the other homage classes keep the level rule. `classes.yaml` `maxCharges` (4) caps the
  Knight, the Ninja and their copies.
- **CONF.** It confuses enemies (`src/battle/confusion.ts`): 25 % recovery each turn, else FIRE on a monster of its own
  side.
- **Gear.** FF1's 16 missing items are in their FFR chests (`tests/data/cgChests.test.ts`). The Ice Armor's chest is
  a monster-in-a-box (`MapNPC.guard`, `FieldNpcActions`).
- **Music.** `assets/data/music-map.yaml` gives the track by NES place group, and on the world map by vehicle.
  `src/scenes/exploration/fieldMusic.ts` resolves it every free field frame.
  - The cutscene step `{type: music, track}` plays a track until the cutscene ends.
  - The field menu plays `menu`, and the end card plays `ending`.
  - The 11 new songs are `assets-src/audio/songs_{travel,caves,halls,heights,story}.py`.
- **Piranha.** Bestiary 51 (NES CARIBE) is the user's own ChatGPT render since 2026-12-02 (EF-H:
  `gen/user_art/piranha/`, recipe in `gen/monster_user.yaml`, a small floating sheet, rig `anim/monsters/piranha.yaml`
  with `kneel: {source: ai}`, `monster_scale.yaml` `{scale: 2, tex: 2, smooth: [despur, edges]}`); the red_piranha
  palette swap is gone and `monsters.yaml`'s only variants are pass CS's four site bosses (below). So the silver piranha reads as the smaller kin, the
  red piranha is shown at 2.5 (Scale2x, its sheet untouched; open for the user's veto). Its pack is the tools repo's
  `specs/piranha_pack/`.

### Boosts (pass CHT)

Player-side "cheats" in the Pixel Remaster style: field menu > **Cheats** (QF, playtest 2026-11-22: the user looked
for "cheats" and missed the old "Boosts" label; the screen is titled "Cheats (Boosts)", its first rows read "Gold
multiplier" and "XP multiplier"; `src/scenes/BoostsScene.ts`, lazy `boosts`;
up / down move, left / right change and stop at the ends, confirm steps forward and wraps, cancel closes). Rules and
steps live in the pure `src/core/Boosts.ts` (no PixiJS); the values are `Game.boosts`.
- **Options** (defaults x1, Escape Off): Gold and XP multipliers x0 / x0.5 / x1 / x2 / x3 / x4 (the x0.5 steps go beyond
  the user's "x0 to x4"); Encounters Off / x0.5 / x1 / x2; Battle speed x1 / x2 / x4; Walk speed x1 / x2; Escape
  Off / On.
- **Hook points:** gold and XP in `BattleStateMachine.finish` (`BattleConfig.boosts`, `scaleReward` rounds down: x0.5
  of 7 G is 3 G; the victory line shows the boosted numbers, `BattleTrigger.onBattleEnd` grants them); the encounter
  rate in `ExplorationScene` (`EncounterSystem.setRateMultiplier(mode x boost)`; Off rolls no random battle, scripted
  and boss battles still start); battle speed as one time scale on `BattleScene.update`'s `dt` (messages, waits and
  animations); walk speed in `PlayerController.speedBoost` (on foot, ship and canoe; **not the airship**, user ruling
  2026-11-22: it flies at its own `AIRSHIP_SPEED` 3.0 x walking, `src/entities/AirshipMode.ts`, raised from 2.0 by QF;
  measured at QF on the M4 Pro: 15 tiles/s, top-down no placeholder chunk, Mode 7 full 0 late draws and frame p95
  9.8 ms, low 7 late draws as at 2.0, p95 10.1 ms); escape in the Run check of
  `BattleStateMachine.executeCommand` (certain, but `canRun` false still refuses: bosses, the Chaos form chain).
  `BattleTrigger` passes `battleBoosts(game.boosts)` in the scene config.
- **Storage:** per playthrough in the save (v3, `SaveData.boosts`, `parseBoosts`; a v1 / v2 save loads the defaults,
  a malformed value logs and takes its default). A new game (`Game.resetState`) starts from the defaults; a battle
  retry keeps them (`restoreState` without `boosts` leaves them, they cannot change in battle).
- **Indicator:** any value off its default shows `BOOST G x4 ENC Off ...` (`boostSummary`) at the bottom right of the
  field menu's party panel (`PartyPanel.setBoostTag`).
- **Verifier:** the progression verifier and the curve model (`src/progression/`, `questCurve.ts`) assume the default
  rates and never read the boosts; balance tests (`tests/balance/`) run without them. Leave them so.
- **Tests:** `tests/core/Boosts.test.ts`, `tests/battle/boostsBattle.test.ts`, `tests/systems/boostsSave.test.ts`,
  `tests/scenes/BoostsScene.test.ts`, `tests/scenes/boostsField.test.ts`. A game mock that reaches the field menu, the
  field update or a battle trigger needs `boosts: defaultBoosts()` (`createMockGame` has it).

### Game Over

`GameOverScene` offers **Retry Battle** and **Return to Field** (both restore the pre-battle snapshot `game.battleRetry`; Return to Field puts the party where the fight began with no battle queued), then Load Game and Title. With no snapshot only the last two show. `retryAdvice()` (`src/systems/BattleRetry.ts`) calls the party weak when anyone was fallen or under 25 % HP; then a hint shows and the cursor starts on Return to Field.

### Escape run (RUN-AWAY, `docs/RUN_AWAY.md`)

A successful Run plays the escape run before the end prompt (UI state `escaping`): the living, non-stone heroes turn (a horizontal mirror of the ready pose about the body box; the atlas has no right-facing or run frames) and scurry off the right edge nearly together with a quick bob and dust (user ruling 2026-12-07: the later games' scurry, not FF1's turn only). Pure timing `src/scenes/battle/runAwayChoreography.ts`, view `RunAwayView.ts`; on the scene's `dt` (the Battle speed boost scales it), confirm skips it, capped at `RUN_MAX_FRAMES`; a failed Run is unchanged and `src/battle/` is untouched. Preview `?mute=1&scenario=run_away` (a scenario may set `boosts`, e.g. `{ alwaysEscape: true }`). Tests: `tests/scenes/battle/runAwayChoreography.test.ts`, `runAwayScene.test.ts`.

### Boss Forms and the Chaos Fight (pass C)

Chaos is a four-form fight (`docs/CHAOS_FORMS_PLAN.md`, rulings D-U2/D-U3; C7 fix round `docs/CHAOS_FIX_PLAN.md`):
one shared HP pool (**20000**, user ruling U-3, which overrides D-U3's 6000 and U-1's 12000) with form swaps at
0.70 / 0.40 / 0.15, F1 the Sovereign (`chaos`, the atlas sprite), F2 the Orrery (`chaos_orrery`), F3 the Last Horizon
(`chaos_horizon`) and F4 the Core Laid Bare (`chaos_horizon_core`, F3's art with `colossusVariant: {core: open}`).
- **Data:** `BossPhase.form` (the record to become) and `BossPhase.interlude` (a script id in
  `assets/data/battle-interludes.yaml`; a non-form phase may name one too: F3's 0.25 phase plays `chaos_crack`). Form
  records have `formOf: chaos` and no `num` (the bestiary lists them as sub-entries of Chaos), `colossus: <art id>`
  and, for F3 only, `slam: {targets: 2}` (one physical attack on two heroes; the `slam` AI action). Logic in
  `src/battle/bossForms.ts` (phase buffs removed, the queued Chaos command re-chosen), the single HP write path
  `enemyHp.ts`, and `slamAttack.ts`. A scenario `enemyAi` override is dropped at the first form change. Retry restarts
  at F1 (D-U8).
- **Floors and gated phases (C7, `CHAOS_FIX_PLAN.md` 2.4 M1-M3):** a boss phase is **gated** when it has `form` or
  `interlude`. Every gated phase has one rounding rule: its floor and its reach are both `f = ceil(t x pool)`, at
  t = 0.70 / 0.40 / 0.25 (F3's crack) / 0.15; at pool 20000 that is 14000 / 8000 / 5000 / 3000 (the current example
  only; the formula is the rule). While a gated phase is uncrossed, HP never drops below the floor of the highest one;
  the phase is reached at `hp <= f`. A reached form phase changes the form right after the action; a reached non-form
  gated phase (the crack) is crossed by `checkBossPhases` at the **next round start**, and only then does the 0.15
  floor apply, so the crack always plays before F4. Phases without an interlude keep `hp / pool <= t` (Garland, the
  Seraph unchanged).
- **Arrival turn (M6):** a form phase with `arrivalTurn: true` (only allowed together with `form`; F2-F4 set it) puts
  the new form's action at the front of the queue right after the change (re-chosen queued slots draw the RNG first),
  if a hero lives. So every form acts at once, even when it appears late in a round.
- **Round-start change (M4):** a form reached by a direct HP write is changed by `prepareRound` (no arrival); the
  result is the public getter `BattleStateMachine.roundFormChange` (cleared at the next `prepareRound`), and
  `BattleScene.executeRound` plays its interlude before the round's first announcement.
- **HP writes (M5 and 2.4):** `setEnemyHp` writes `max(hp, min(floor, currentHp))`: damage from above a floor stops
  at it, but a write never lifts HP up to a floor (C7-N1). Two semantics for probes: (a) a direct write
  `enemy.currentHp = n` (stress case: writing 1 at the command phase gives i1 at that round's start, i2 and the F3
  arrival after the first action, the crack at the next round start, then i3 and the F4 arrival, each once); (b)
  `setEnemyHp(enemy, n)` clamps at the current floor, so each nudge moves **one form**. Use (b) to step through the forms.
- **Run:** `canRun` is false for a battle with a form chain unless its `bossConfig.canRun` says otherwise
  (`BattleTrigger`, D-C7-6).
- **Stats (B3-20k, re-tuned by pass S1's S1-5 for pass EQ's FF1 gear, `tests/balance/chaos.test.ts`):** all four
  records hp 20000; defense 140 / 200 / 180 / 150 (was 100 / 160 / 140 / 110), agility 22 (roster rule) / 160 / 160 /
  160, attack 60 / 60 / 45 / 55 (was 50 / 50 / 35 / 45) (F1 / F2 / F3 / F4; strength and vitality derived by the
  rosterData rule). Measured at level 40 (typical / aggressive policy): win 94.8 / 91.8 %, median 13 rounds, every form
  acts >= 2 times in 98.4 / 98.1 % of wins, median party hit 554 / 540 (U-3 target >= 500). The level cliff
  (35 / 38 / 42 / 45) is reported, not pinned: at 42+ F1 mostly acts once.
- **View:** a colossus form bypasses the layout engine and draws in the `colossus` layer (between `bg` and `ui`,
  `BattleLayers`) through `ColossusView` / `ColossusPoseController` (`src/scenes/battle/colossus/`; timelines in
  `colossusChoreography.ts`: breathing, glow pulse 1 <-> 0.7, slam, beam, cast, hurt flash, dying). An invisible proxy
  at `targetRect` stands in for the enemy sprite (numbers, cursor, status row, fx, melee point). Interludes
  (`formInterlude.ts`: message, flash, shake, tint, fade, dissolve, swap, rise, pose, variant, pan) play at each
  change; while F3 / F4 show, the `bg` is dimmed to 0.6 (reset on victory, defeat, retry and the next battle).
  Textures load at battle start (`ColossusArt`, F2 released after its swap) and are destroyed at battle end.
- **Orrery orbits (EF-E):** F2's four orbs travel its two gold rings. Layer kinds `orb`, `orb_glow` (`<orb>_glow`,
  additive by kind) and `ring_back`; the yaml's `rings` (fitted ellipses: centre, axes, tilt, dir) and `orbits` (ring,
  phase0, period_ms; A 9 s, B 7 s, opposite ways) go into colossus.json (`colossusOrbits.ts`). Draw order: ring_back <
  far orbs (sin t <= 0) < body < near orbs < glow; the orbit clock holds while an interlude poses the form. The art is
  cut offline by `gen/colossus/chaos_orrery_orbs.py` (no model) from `_retired/chaos_orrery_v2`. Tests:
  `tests/scenes/battle/colossusOrbits.test.ts`, `colossusContract.test.ts`.
- **Arena:** `assets/backgrounds/rim.webp` (staged by `tools/stage_rim.py`; `rim_floor.webp` is committed but unused).
- **Scenarios:** `chaos_forms` (F1 -> F4; the `&chaos_party` anchor is a **level-40** party, user ruling U-2:
  KNGT / NINJ / MSTR / WWIZ, max HP 666 / 420 / 586 / 303), `chaos_final` (F3 alone, poison + blind preset for the
  status row; with `&enemyAnim=loop | step`), `chaos_interlude_1..3` (start on the form before interlude N; `&slow=N`).
  The debug key `enemyHp: {<index>: <fraction>}` starts an enemy at `ceil(fraction x stats.hp)`, a fraction of its own
  pool (an unknown index or a fraction outside (0, 1] logs `console.error` and is dropped). Presets, each just above
  the next floor at any pool: `chaos_interlude_1` F1 at 0.705, `_2` F2 at 0.405, `_3` F3 at 0.155 (the crack plays at
  the first round start, then the next hit reaches i3), `chaos_final` F3 at 0.26; each reaches its interlude within 2
  rounds.
- **Bestiary:** the three form records are sub-entries listed right after "128 Chaos", in chain order ("128 Chaos
  (Orrery)", "128 Chaos (Horizon)"), sharing number 128; the title total counts top-level entries only (150: FF1's 128 plus pass CS's site bosses, 129 Grave Warden .. 150 Jarl Hrimgar, each its own entry, `docs/CLASSIC_SITES_PLAN.md` D-CS8). **Site-boss looks (CS-L30, user ruling 2026-12-06, option A+C):** each site boss (`baseEnemy`) wears its own sheet, a `monsters.yaml` palette `variant` of its base's sprite (one or two ramps, 15-bit) at a scale in `monster_scale.yaml` big enough to read above its escorts (A1 about 1.2x: 2.4 for a scale-2 base, 2.95 for a 2.5 one, exactly 3 would leave the tier layout rule; CS-2's Barrow King 2.95 and Gloam Gaoler 3.5 on scale-2 bases, CS-L47), smoothed by the EF rule; `tests/data/siteBossLook.test.ts` pins the ramps, the scales, each boss's height over its escorts and each boss fight's `formationFits`. F4 is not an
  entry: it is the Horizon entry's last pages (F3 stats, info, lore, then F4 stats and info, title "128 Chaos (Core)",
  preview `colossus/chaos_horizon_core/preview.png`). In `mode: seen` a sub-entry and the F4 pages show `???` until
  `SEEN:<id>` is set at the swap. All four stand on the `rim` background, and a form phase's line reads "At 70% HP
  becomes the Orrery" (`templates.phaseForm`, `formTitles`). Deep links: `?bestiary=chaos | chaos_orrery |
  chaos_horizon | chaos_horizon_core` (the last opens the Horizon entry on F4's first page).
- **Tests:** `tests/battle/bossForms.test.ts` (synthetic pool 6000 / 6001 by design), `tests/balance/chaos.test.ts`
  (22 tests: the 2.5 bounds for both policies plus two invariants, the crack before F4 and the chain order), and the
  C7 scene tests (`roundFormChange`, `colossusNumbers`, `colossusSlamMotion`, `colossusStatusRow`,
  `colossusTargetLabel`, `spawnOverlap`, `enemyAnimPreviewColossus`, `bestiarySceneForms`). Full suite at C7: 258
  files, 4962 tests.
- **View fixes (C7):** numbers on a colossus use a light outline (`FLOAT_OUTLINE_LIGHT` 0xf8f8f8, crit
  `FLOAT_CRIT_ON_DARK`); the slam dips 48 / drops 40 px (clamped per form by the border rule: F4 dip 5) and says
  "Chaos slams down!"; colossus status icons are 36 px on a dark plated 44 px row; the colossus target label has a dark
  plate; the i2 fade covers the field rect only; numbers of one `spawn` call never overlap; `&enemyAnim=loop` moves a
  colossus whose view became ready late; i1 reads "The Sovereign's robe flares and burns away!" with two orange flashes.

### Shared helpers (U)

- `src/systems/pickupText.ts` — every pickup and gift line, by item id: `foundText`, `receivedText`, `cantCarryText`, `leftBehindText` (articles via `article()`; none for `…Armor` / `…Mail`). Use these, not ad-hoc strings.
- `src/entities/partyTargets.ts` — where a party-target cursor starts: `initialItemTargetIndex` (heal → most hurt living member, revive → first fallen, a status cure → first member with it, else member 1), `mostHurtIndex`, `firstFallenIndex`. Used by the field item and magic menus and battle targeting.

### New Inspect Cell

An inspect cell shows text when the player faces it and presses confirm (a grave, a sign, a statue). No NPC is needed.

1. Add an entry to the map source's `inspect` list (in the layout script for a generated map, e.g. the tomb in act 1's pins, `layouts/a1/world_a1_pins.py`): `{x, y, text: ["Here lies Erdrick."]}`. `text` is a list of strings, or a list of `{text: [...], condition: FLAG}` entries resolved like NPC dialog (first match wins); no other keys are allowed.
2. The cell is usually blocked art (an object); it must be on the map and have a reachable walkable 4-neighbour (the compiler checks both, `map_checks.py`).
3. At runtime `FieldInspect.inspectAt` returns the lines; an NPC or a shop counter in front of the player wins over an inspect cell.
4. Compile the map and add a test (e.g. `tests/data/overworldLayout.test.ts` checks the tomb text and that it is reachable only over the east bridge).

### New Scene

1. Create the scene class in `src/scenes/` implementing the Scene interface (`enter`, `exit`, `update`, `onPause`, `onResume`)
2. Register it in `src/main.ts` via `game.scenes.registerLazy('scene-name', async () => new YourScene(game))` (prefer lazy registration for non-critical scenes)
3. Push it with `game.scenes.push('scene-name')` or switch with `game.scenes.switchTo('scene-name')`
4. Add tests in `tests/scenes/`

### New Battle Mechanic

1. Battle logic lives in `src/battle/` — pure TypeScript, no rendering dependencies
2. The `BattleStateMachine` orchestrates combat flow: intro → command → execution → resolution
3. Damage formulas (both physical and magical) are in `DamageFormula.ts`
4. Elements are in `Elements.ts` with `getElementalMultiplier()`
5. Status effects are in `StatusEffects.ts` with `StatusTracker`
6. Write tests with injectable RNG for deterministic results

### New UI Component

1. UI components live in `src/ui/`
2. `Window` provides NES-style chrome (blue background, white border)
3. `Menu` provides cursor navigation with scrolling, disabled items, wrap-around
4. `TextRenderer` handles character-by-character text reveal
5. `DialogBox` handles paginated NPC dialog

---

## Project Status

All 18 development phases are complete. Post-phase-18 improvements include:

- **FEAR spell** — `debuff_morale` applies fear status (50% turn skip chance)
- **BattleScene decomposition** — 6 modules extracted to `src/scenes/battle/` (1,169→508 lines)
- **Lazy scene loading** — `SceneManager.registerLazy()` with dynamic `import()` (bundle −22%)
- **Battle UX** — concise result messages, dead combatant turn-skip, early battle end, status labels, battle backgrounds
- **NES font fixes** — kill indicator uses `*` instead of `☠` (since U15 the turn list writes `KO` instead: `ACTOR LABEL>TARGET RESULT`, e.g. `B.MAG FIRE>Goblin 30`, fitted by `fitEntry` in `src/scenes/battle/TurnList.ts`)
- **Act 1 playtest remediation** — passes R and U fixed the second and third playtests; plans, decisions and results are in `docs/FIX_PLAN_PENINSULA.md` ("R result", "U result")

See `docs/PROGRESS.md` for full details.

---

## Key Documentation

| Document | Purpose |
|----------|---------|
| `docs/DESIGN_DOCUMENT.md` | Full game design: world, combat formulas, classes, spells, items |
| `docs/PROGRESS.md` | Implementation progress by phase |
| `docs/PHASE_PLAN.md` | Detailed plans for phases 9–18 with sub-tasks and acceptance criteria |
| `docs/CODE_AUDIT_RECOMMENDATIONS.md` | Code audit findings (all resolved) |
| `docs/REMEDIATION_PLAN.md` | Remediation work packages (all completed) |
| `docs/PHASE_13_FIXES.md` | Post-phase-13 fix plan (all completed) |
| `docs/YAML_MIGRATION_PLAN.md` | JSON→YAML migration plan (completed) |

---

## Art & Audio Pipeline

All art and audio are generated from code in `assets-src/` (Python 3 + Pillow + numpy + ffmpeg) and written into `assets/`. Nothing in `assets/sprites/` or `assets/audio/` is hand-edited; change the generator (or approve new AI art) and rebuild. `assets/backgrounds/*.webp` come from the one-time stage remap.

```bash
npm run assets                      # rebuild everything
python3 -I assets-src/build_assets.py terrain characters   # or pick stages: terrain | characters | battle | monsters | backgrounds | audio
```

**Style:** SNES-inspired. Every colour is defined as 5-bit-per-channel values (15-bit, BGR555-style) in `assets-src/snes_palette.py`, light comes from the top-left, and ramps run darkest→lightest. Art is authored at native resolution and upscaled with nearest-neighbour: x3 for the legacy field art (`TILE_SIZE` = 48) and x2 for all AI-generated art (battle characters, monsters, preview field sprites).

| Stage | Source | Output | Notes |
|-------|--------|--------|-------|
| terrain | `tiles.py` | `assets/sprites/terrain.png` | Rows = `TerrainType` order (+ counter), 4 variants per terrain, picked per map cell |
| characters | `characters.py` | `assets/sprites/characters.png`, `characters.json` | Field-size two-tile (16x32) characters: 4 walk rows x 3 frames per block. Keyed by class id and NPC `sprite` name. (A battle-pose row is still generated but unused.) |
| battle_ai | `gen/approved/<class>/battle.png` | `assets/sprites/battle-characters-ai.png`, `.json` | Gemini-generated, approved 2x battle figures (80x80 native): one row per class, columns = ready, attack, cast, hurt, down, victory. Since pass CB also user-rendered class sheets (below); rows are sorted by class id, so a new class shifts the rows; the main file is capped at 4096 px (25 rows): later 80 x 80 classes are listed in `gen/battle_pages.yaml` `overflow` and go on extra pages with the same layout (pass CB A5, `docs/CLASS_BARBARIAN_PLAN.md` 15) |
| (user hero sheets, pass CB) | `gen/user_art/<id>/*.png` + `gen/hero_user.yaml`, imported by `python3 -I assets-src/gen/hero_user.py cut | approve | check [--all]` | `gen/approved/<class>/battle.{png,json}` + `battle_kneel.{png,json}` | `docs/CLASS_BARBARIAN_PLAN.md`: a user render (ChatGPT, the class pack: the tools repo's `specs/class_pack/`) of 7 x N cells of 80x80 (READY, ATTACK, CAST, HURT, DOWN, VICTORY, KNEEL; row = class, base then enhanced), every pose facing left, feet on row 76; the import only checks it (sha256, binary alpha, figures inside their cells, feet row) and maps its <= 16 colours one-to-one onto the house palette (15-bit, darkest PX.OUTLINE; with the recipe's `palette: rows`, plan 11, one such map per class row, applied to that row only; pass CL's `palette: per_row` is the same rule under its first name, `hero_user_grid.ROW_PALETTES`); no pixel moved; `backend: user`, `faces: left`, no `facing_fix`; `check` re-imports byte for byte (selftest dispatch `field_user.user_check`, `selftest_roster.kneel_ok`). First: barbarian / berserker; then legionnaire / centurion (`palette: rows`, plan 11); hunter / ranger (`palette: rows`, plan 11; dotted-string keys, plan 12: a frame may have as many pieces as its source key; plan 13: `keep_specks`); cleric / paladin (`palette: rows`, plan 11; detached sparkle, plans 12-13; drawn kneel contact, plan 14); ronin / samurai (`palette: rows`, plan 11; detached hat / slash streaks, plans 12-13); rune knight / mystic warrior (`fx_colours`, plan 16); scholar / sage (hero ids `scholar_hero` / `sage_hero` beside the NPC sheets; `fx_colours`, plan 16.2); shieldmaiden / valkyrie (the recipe key `airborne: {<class>/<pose>: <row>}` for a key drawn off the ground, the valkyrie's dive, plan 18; a levitating READY, the void walker's, plan 19); automaton / android (a 560 x 160 downscale of the user's oversized render; equipment by `copyOf`, plan 19.2); jester / harlequin (monk / master copies; `fx_colours`, key-based tweaks with `part_boxes` holding the floating balls, stars, confetti and cards still, plan 19.3) |
| (oversize hero sheets, pass CL) | the same importer with a recipe's `cell`, `foot_row`, `body_box`, `palette: per_row` and `prop: {kind: lance, ...}` (`gen/hero_user_grid.py`, `gen/hero_user_lance.py`) | `approved/<class>/battle.*` (grid [160, 144], `body` [72, 64, 80, 80], `prop.lines`) and page 1 of the battle atlas, `assets/sprites/battle-characters-ai-1.png` | `docs/CLASS_LANCE_PLAN.md`: landsknecht / dragoon, 160 x 144 cells whose body sits in the 80 x 80 box (x 72-151, y 64-143, feet on row 140) and whose lance may leave it; the lance is found by its hand-marked line (`prop.lines`) and its colours, out-of-spec lance pixels kept as rendered, a body px outside the box refused; one 16-colour palette per class row. The atlas json gains `pages` and, per oversize sheet, `page`, `cell`, `footRow`, `body`, `grid` [6, 3], `reach`, `top`, `heads` (the 14 main-page classes and the main png are byte-identical); readers go through `gen/battle_atlas.py` / `src/rendering/battleAtlasPages.ts`. In-betweens: `gen/puppet_lance.py` (`RIGID`: a key whole, its upper body bobbed by whole px; a planted lance carried; L1-L8 lance checks, `puppet.py review`); kneel: `gen/kneel_lance.py` (`kneel: {source: user, grip, alias_frames}`). Engine: party sprites are placed by the body box and every hero measure goes through `src/scenes/battle/heroBody.ts` (`tests/scenes/battle/heroBodySites.test.ts` classifies every sprite-geometry read) |
| (a replaced pose, pass CD-K) | the same importer with `row_geometry` (a row's 80 x 80 cells placed in a bigger cell's body box) and `replace: {<class>/<pose>: {file, sha256, height_of, at, native_size, native_sha256}}` (`gen/hero_user_replace.py`) | the class's approved sheets and page 2 of the battle atlas (`battle-characters-ai-2.png`; pages are ordered by cell height, then width) | `docs/CLASS_DARKFIGHTER_PLAN.md`: dark fighter / death knight (ids `dark_fighter_hero` / `death_knight_hero`: the monster sheets own `approved/dark_fighter/` and `approved/death_knight/`). The death knight's ATTACK is a separate upscaled user render (soft alpha, no clean grid) brought to native px at READY's height: each art cell opaque at >= 50 % opaque px, its colour the majority of its px mapped to the row's own 16 source colours. In-betweens `inbetweens: rigid` (+ `rigid_cut: feet`): one key whole, bobbed above the feet row (`puppet_lance.plain_frames`), so a blade is never re-posed |
| (ground sheet, AR-T2) | `gen/approved/overworld/terrain_ar.{png,json}`, re-cut from the render cache by `python3 -I assets-src/gen/terrain_cut.py` (`--check`, `--native DIR`; pixelizer `gen/terrain_pix.py`) | read by the map compiler | Pass AR's ground textures (Stability Image Core, purpose `ar_tiles`; the AR-T picks, user-approved 2026-11-21): 192 px seamless 15-bit tiles (4x4 cells at 48 native) `ar_grass` / `ar_forest` / `ar_mountain` (+ `@b` macro variants), `ar_sand`, `ar_ocean`, `ar_dirt`, `ar_cobble`, and by their own names `beach`, `shallows`, `swamp`, `taiga`, `snow`, `mountain_cold` (grey rock), the calm fresh water `water_calm_shallow` / `water_calm` (rivers and lakes: a rock-free window of the shallows render, its deep step on the ocean's ramp), the dungeon floors `ar_temple_floor`, `ar_temple_rubble` (+ `_cool`, the old temple slate), `ar_cave`, `ar_wood_floor`, `ar_marble`, `ar_lava`, `ar_ice`; parts `ar_tree_clump`, `conifer_clump`. Loaded into every kit (`kit.AR_SHEET`); the organic painter prefers the `ar_` names (`terrain/ecotone.tex_name`), dungeons take the floors through their layout scripts' `materials:`; the copy the cutter needs: the cache files of its `sources` keys |
| (approved kits added in T6) | `gen/approved/overworld/grand` (broken-bridge debris; its `temple_grand` piece is skipped), `castle/stairs_lib` (top-down stairwell, map table, gold heap, crown cushion, lectern, globe), field sheets `vendor_f`, `farmer`, `burgher`; R5 added `overworld/grand_temple` (the temple ruin icon, a free re-cut of `grand`) and `town/gates` (gate arches `gate_arch_3` / `gate_arch_2`, tavern and shrine signs; `gate_side` failed review, so the W and E gates have turrets but no arch) | used by the map compiler and `field_ai` | Paid Gemini budget: 26 of 100 used (`docs/ACT1_LOG.md`; the ledger guard is authoritative) |
| field_ai | `gen/approved/<id>/field.png` | `assets/sprites/characters-ai.png`, `.json` | 2x field sprites (the default field art; dev builds show the old 1x sprites with `?art=legacy`). `gen/field_alias.yaml` (pass CB, **temporary**): a class with no field sheet yet takes its target's block (`aliases` in the json, the image unchanged); drop the entry when its field sheet is approved. Empty since 2026-12-02: every hero class has its own user-rendered walk sheet (pass CFP, `tests/data/classFieldSheets.test.ts`); a new class pair gets entries until its sheets are imported |
| monsters_ai | `gen/approved/<monster>/monster_*.png`, `boss_*.png` + rigs `gen/anim/monsters/<sprite>.yaml` | `assets/sprites/monsters-ai-<n>.png` pages (9 pages after the V8 fix round, measured at V8 W4: 2040x1872, 2008x1728, 2032x1200, 2048x1536, 2048x2000, 2008x768, 2048x2032, 2048x1152, 2048x1792; each <= 2048x2048, act-1 sheets on page 0; page groups in `gen/monster_pages.py`, plus a `titan` group for any `size: titan` sheet, none today), index `monsters-ai.json` (per sheet also `idleBox` [l, t, r, b], FW-A2, and `scale` for the sheets in `gen/monster_scale.yaml`, FW-S: integer display scale 2 or 3; since V4 the rescaled sheets at 3: bigeyes (`size: large`) and the `size: huge` enemies (22, but fire_hydra at 2 since EF-H batch 2: the user's render in the tall frame), the gigas, elementals, dragons, sharks, hydras, ochus, minotaurs and big eyes, `docs/REDESIGN_PLAN.md` 2.4; since V6 also chaos, `size: boss` in the 200 px boss band at scale 3 (D-V6 = C2), which `layoutSizeOf` lays out as the titan class: alone in `TITAN_AREA`, attacking in place) | Idle / attack / hurt (+ boss `cast`) per monster sprite, plus palette-swap variants from `gen/monsters.yaml`, plus the cut-out in-betweens of every rigged sprite (see "Monster animation" below). The build fails on any animation check failure |
| maps | `assets-src/maps/<id>.yaml` + kit parts (`gen/approved/<kit>/*.png`, placeholders from `tools/kit.py`) | `assets/maps/ai/<id>.yaml`, `assets/maps/ai/<id>/{below,above}_r_c.png`, `index.yaml` | Map compiler `tools/build_map.py` (docs/ART_TILES_PLAN.md): ASCII ground + placed objects (houses from roof/wall/door parts, trees, props) baked into 2x chunks; sources with `terrain: organic` (the overworld) get organic coasts, the AR-T2 boundaries (round cell cores, per-pair clustered ecotone bands, water by depth with foam and bank shadow, scree, cold ranges in grey rock, the lit NW rim and SE shadow, `@b` macro textures; every px 15-bit) and peak variants and organic roads from the `tools/terrain/` package (`--metrics` prints its boundary numbers); chunk PNGs are palette-indexed when they have at most 256 colours (`build_map.save_chunk`, the same RGBA decoded); validates reachability, collision and covering, plus the per-source opt-in checks in `tools/map_checks.py` (roads, rivers, sealed edges, warps, blobs, art coverage, NPC chokepoints, unreachable walkable cells). Output must not depend on `PYTHONHASHSEED` (`build_map.py --check-determinism`); `--preview` crops a compiled map, `tools/map_report.py <id>` prints reachability and chokepoints. Most sources are written by `tools/layouts/*.py` (see "Editing a 2x Map"). The game plays these compiled maps by default for every id in `index.yaml` (production always; dev unless `?art=legacy`; unit tests only with `?art=ai`); transitions may target named `entrances` |
| (in battle_ai / field_ai) | `gen/puppet.py` + `gen/anim/<id>.yaml` | extra columns in both 2x atlases | Cut-out in-betweens from the approved pixels (no AI): 8 battle poses per class (`idle_b`, `atk_wind1/2`, `atk_mid`, `atk_follow`, `cast_gather/rise/release`) from hand-marked joints, and 7 walk columns per direction for every field sprite (stand + contact/down/pass per foot, 3 per tile). Check with `python3 -I assets-src/gen/puppet.py review [id]`; a class without a joint file repeats its keyframes. A rig's `fx_colours: [[r, g, b], ...]` (pass CB A6, `docs/CLASS_BARBARIAN_PLAN.md` 16) names its effect colours (glows drawn without ink): `puppet.outline` and `kneel_bridge.reink` leave their edge un-inked. Review fixes that must not touch a style-reference sheet (e.g. the knight's attack face) go in `battle.json` `face_fix` and are applied at build time. Poses that faced right (the heroes stand on the right and must face left) are turned by `battle.json` `facing_fix` (pass HF, `docs/HERO_FACING_PLAN.md`, `gen/puppet_facing.py`; user ruling 2026-11-25): `mirror: figure` reflects the whole figure about its visual centre (the opaque pixels' mean x, clamped into the cell; no jump: every hurt, nine downs, the ninja / black mage / white mage cast), `mirror: head` with a `box`, `exclude` and integer `sum` reflects only the head (ninja and master ready); applied after `face_fix` in `puppet.apply_review_fixes`, so the in-betweens and the kneel bridge follow. A figure-mirrored keyframe keeps its yaml joints on the approved PNG; `load_cfg` mirrors them and swaps n / f (n = screen-left there), and its in-betweens draw with n / f exchanged in the z order. Test: `tests/rendering/heroFacing.test.ts`; selftest `gen/selftest_facing.py`. (Bedrock/Stability in-betweens were tried and rejected on 2026-11-13: no identity lock to a reference image, img2img redraws the whole figure, inpainting comes back grey) |
| (one-time) | `tools/stage_backgrounds.py` | `assets/backgrounds/<id>.webp` | Hand-made backgrounds remapped once onto the battle stage (1920x1080, per-image horizon); referenced by `battleBackgrounds` in map YAML. Not a build stage. `shoreline` is a composite (the party's rocks pasted below the layer's own rock line, colour-matched); `stage_backgrounds.py --check [ID ...] [--image FILE]` measures water in the feet bands, the top enemy row's water and contrast, and the largest straight vertical seam against its `CHECKS` bounds, and exits non-zero on a failure; only the composite `shoreline` has bounds (on a plain image the blue-hue water test and the seam metric measure nothing: the `CHECKS` comment). Only the ids act 1 uses are committed (`temple` = evil-temple, `evil_temple`, `abandoned_castle`, `dark_forest`, `ruined_forest`, plus the original 11); the other staged ids stay local and uncommitted |
| vehicles | `vehicles.py` + `gen/approved/vehicles/{ship,airship,canoe,canoe_front}.png` (LM2) and the airship's optional `airship_{back,front,back_turn,front_turn}.png` (pass AR, `docs/AIRSHIP_VIEWS_PLAN.md`) | `assets/sprites/vehicles.png`, `.json` (version 2; `OPTIONAL_VEHICLE_FRAMES` packed after the required frames when their approved files exist) | Each frame cropped to its drawn box. The ship and b_7 anchor on the keel (the bottom 6 rows' centroid); an optional airship frame uses its json `anchor` as written (the **centroid rule**: its whole-mask x centroid sits D7 = 13.80 native px ahead of the foot point, as b_7's does, so the ship's visual centre stays put when it turns). The four views are re-cut offline from the AR style-transfer renders by `python3 -I assets-src/gen/vehicle_view_cut.py` (`--check`: rebuilds every file and runs the gates: visual centre within 1 px at both facings, the shadow under the hull, sizes within +-3 px, binary alpha, b_7's colours, a closed outline; `--review DIR`; edits and gates in `vehicle_view_edit.py`, sheets in `vehicle_view_review.py`, selftest `selftest_vehicle_view.py`). Self-approved under the integrator's R6 ruling (each json's `review`); the user may veto |
| audio | `audio/` | `assets/audio/{music,sfx}/*.ogg` | Filenames come from `audio-manifest.json` |
| dungeon props (AR) | `gen/prop_cut.py` + `gen/prop_spec.py` (Stability Ultra renders in `gen/cache/`, purpose `ar_props`) | `gen/approved/dungeon/props_ar.{png,json}` (cells `ar_<id>_<r>_<c>`, per prop its cache key, model, seed, pass, cut, place and flame mask) | Used by the map compiler through `tools/kit_props.py` in every kit; placed by `layouts/props_ar_maps.py`; lit props animated by the flame ambient (see "Dungeon props (AR, AR-P2)" and "Flame ambient") |
| colossus | `gen/approved/chaos_forms/<form>/master.png` + layer yaml `gen/colossus/<form>.yaml` | `assets/sprites/colossus/<form>/<layer>[_<frame>].png`, `assets/sprites/colossus.json` | Pass C Chaos colossus forms (`docs/CHAOS_FORMS_PLAN.md` 18; `gen/colossus_build.py`): full-resolution painted art (rev 4, D-U10: no pixelization, soft 8-bit alpha, shown at scale 1 with linear filtering). Three entries: F2 `chaos_orrery` (1320x900, place (40, 25)), F3 `chaos_horizon` (2700x1080, place (-527, -60); layers `body`, `core` with `crack` / `open` frames, `glow` additive at half res, `texScale: 2`) and F4 `chaos_horizon_core` (an art entry reusing F3's tiles at place (-527, -285)). Layers cropped and tiled <= 2048, a pre-composited bestiary `preview.png` per form, memory counted once per tile file (16.9 MB, cap 24); the json shape is the TS contract (`colossusIndex.ts`, `colossusContract.test.ts`); no approved master = writes and prints nothing; `build_assets.py colossus --out DIR` writes a scratch copy + `manifest.sha256` (determinism, PYTHONHASHSEED 0 / 1) |

**AI sprite generation (2x art scale, in progress):** `assets-src/gen/` generates character sprites with Google
Gemini and pixelizes them; see `assets-src/gen/README.md` and `docs/ART_2X_PLAN.md`. Paid image requests go through a
budget guard: one per review checkpoint, `--paid` required, every attempt logged in `assets-src/gen/cache/ledger.jsonl`.
**User-rendered sheets (EF-H, the third approved-sheet source beside Gemini and Bedrock):** a sheet the user renders themselves (dark_wizard, pirate, vampire, vampire_lord, fire_hydra, fire_lizard, black_knight; batch 3: chimera, buccaneer, blue_dragon, dark_fighter, death_knight, dragon_zombie, medusa, earth_medusa, green_dragon, evil_eye, white_dragon, king_mummy, rakshasa; ChatGPT) is the approved design: tracked in `assets-src/gen/user_art/<id>/`, its recipe (file, sha256, poses idle / attack / hurt / kneel, tool, date, refs) in `gen/monster_user.yaml`, imported by `python3 -I assets-src/gen/monster_user.py cut | approve | check <id>` (exactly four 8-connected pieces, s = 1.0 when the idle is in its band, feet anchors aligned, one house palette; the binary alpha is the figure: only exact magenta is keyed, no fringe erosion, `pixelize.foreground(exact_key=True)`; a recipe `reserve` gives small regions their own palette slots within the 16, `gen/monster_user_palette.py`: the pirate's face, cutlass, gold trim and beard, the vampire's pale face and copper trim, the vampire_lord's magic; drawn magenta that is art takes `monster_check.MAGENTA_ART`; review pages in `$TF_WIP_DIR/review/ef/user/<id>/`); its `approved/<id>/*.json` say `backend: user`, and the style lock (`selftest.py`, `selftest_roster.kneel_ok`, `_approved_keys`) re-imports the tracked render byte for byte instead of re-planning a request. No AI call. The rig still takes `kneel: {source: ai}`. **Tall frame (EF-H amendment A, `gen/monster_user_frame.py`):** a `size: large` user sheet whose idle is over 120 rows or whose tallest pose is over 121 is cut at s = 1.0 in a 200-row cell with feet row 192 (min width 128; the data size and sheet name stay; its jsons say `frame: tall`); it takes the 200-row cell's size-scaled tolerances, so `monster_user_frame.py tiers <id>` lists the steps that would fail at the large tier for the reviewer (fire_hydra). A recipe `anchor: {kneel: bbox}` places a pose by its box centre (fire_lizard's draped-tail kneel); palette classes `red`, `ember` join the reserve selectors; on a user sheet `foreground(exact_key=True)` skips the reduced-mask blob filter (it trimmed 1-px tips of figures over 200 px wide). Batch 3 (fire_hydra's tall frame for chimera, blue_dragon, green_dragon, white_dragon, dragon_zombie, evil_eye) adds the reserve classes `green`, `taupe`, `cyan`, `crimson`, `glow`, `pale` (amendment B) and `navy` (amendment C). **Floating user sheets (EF-H amendment B, `monster_user_frame.float_rows`):** a recipe `floating: true` (evil_eye) keeps the attack's and the hurt's drawn vertical offsets to the idle (the idle on the feet row, the kneel on the idle's row for the floating K-ground gate; FW-C lifts past the 2 px bottom margin, s = 1.0 only) and writes `floating: true` in its monster json.
**Stability-on-Bedrock image calls are unledgered and uncapped** (user ruling 2026-12-04: they are functionally free). `bedrock.invoke(model, body, *, paid, purpose=None)` returns a cache hit at once; an uncached call needs only the explicit `paid=True` opt-in and may run from any checkout, a linked worktree included, under any purpose, with no budget block, no cap and no ledger row. Its provenance is the render's sidecar `gen/cache/<key>.json` (model, seed, prompt, `prompt_sha256`, purpose, `served`, `render_sha256`); an approved sheet records the same per render (model, seed, `prompt_sha256`, `cache_key`, `render_sha256`) and the gen selftests check it against the cached png (`bedrock.provenance_ok`, `selftest_roster.bedrock_ok`). The BR ledger `assets-src/gen/cache/bedrock_ledger.jsonl` is **frozen history**: the closed passes C .. EF6 were gated by it (`paid=True`, a purpose of `budget.json`'s `bedrock.per_purpose_caps`, the pass cap, main checkout only, a row before the first try; `colossus.py budget --check`), their approved sheets are still checked against it, and that gate runs only while `budget.json` carries a live `bedrock` block, which no pass adds any more (the colossus selftests sandbox one). Gemini stays paid and budgeted. The rim backdrop is staged by `tools/stage_rim.py` (`stage_backgrounds.py rim` / `--check rim`; outputs `rim.webp` and the floor-front cut `rim_floor.webp`). The colossus art pipeline (`colossus.py`; one Bedrock call per background command): `gen` / `structure` / `search_replace` (renders), `nobg` (remove_bg), `upscale --model conservative --form F` (Conservative Upscale, then `upfit` to the form canvas), `inpaint` + offline `inpaint_merge` (masked chest variants, byte-identical outside the mask), and offline `glow` (sky_base, despill, the G1 diff / G2 luminance glow), `mock` (rim mock + side-by-side sheet), `review`, `approve` (archive first: `retire.py --colossus <form>`), `check`, `lock`; `selftest.py --anim` runs the colossus selftests. Run `python3 -I assets-src/gen/selftest.py` after changing the pipeline. **Its sections run in a process pool** (TS2 follow-up, `docs/TEST_SPEED_PLAN_2.md` 7; `gen/selftest_par.py`): 65 sections (the top-level tests and the rows of `gen/selftest_anim_suite.py`, the old `test_monster_anim`), each in a fresh spawned worker with its output captured and printed in table order; `--jobs N` (default min(6, cores - 2); `--jobs 1` runs them in one process, the serial reference), `--only key,...`, `--list`, `--anim` (the animation rows only), `--report FILE` (per-section output, FAILs, ok count, seconds) and `--compare A B` (two reports equal but for the wall clock, temp names and Python warning lines; `gen/selftest_compare.py`); exit 1 on any FAIL, a raising section is one FAIL. The style lock's and FW-9's user-sheet re-imports go through `selftest_par.pmap` (the section's own pool, `GEN_SELFTEST_INNER_JOBS`); `hero_user` and `hero_lance` share one worker (`GROUPS`: both approve `syn` in the fixed `/tmp/class-barbarian/approve`). 3,374 s serial, 638 s on 6 workers (slowest: `style_lock`, `build_locks`, `prompts`). A new section that writes outside a temp dir must join a group or get its own dir. Its style lock re-plans every approved Gemini sheet; the pass-KA kneel keys (`approved/<id>/kneel.json`, heroes `battle_kneel.json`) are kneel_ai_gem requests built from untracked guides, so `selftest_roster.kneel_ok` checks them as `kneel_ai.py approve` and `kneel_tools.py coverage` do (sheet fits the id, png beside it, `kneel: {source: ai}` in the rig, a J0 FAIL carries `user_review`, every key a successful KA request in its ledger; FX-S). A worktree needs no copy from the main checkout any more: `gen/refs` is no longer used and the live `gen/cache` renders are tracked. Approved sheets live in `assets-src/gen/approved/<id>/`; the `battle_ai` and `field_ai` build stages turn them into `assets/sprites/battle-characters-ai.*` and `characters-ai.*`. Monsters come from `monsters.yaml` (`monsters_ai` stage → `assets/sprites/monsters-ai.*`; bosses are one image per pose, including `cast`).

**Monster animation** (`docs/ENEMY_ANIM_PLAN.md`, fixes in `docs/ENEMY_ANIM_ISSUES.md`): cut-out in-betweens from the approved monster pixels, no AI and no Bedrock (rejected for in-betweens on 2026-11-13). All 123 atlas sheets are rigged and locked (roster pass R and its fix passes, `docs/ROSTER_FIX_PLAN.md`, `docs/ROSTER_FIX_PLAN_2.md`; the last 11, tranche T-K and the swimmers red_piranha / white_shark, since fix pass 2 G6), so `check --all` prints no `no rig` line. Three rigs are partial under FW-Q, one sequence aliased to its keys: black_widow / hurt, crawler / attack, astos / attack (`FWQ_ALLOW`, exactly these; chimera / hurt left at EF-H batch 3, its user render bridges). The atlas is 9 pages.
- **Sprite lint (msr-fix, user request 2026-12-10).** Every new or regenerated monster or hero sheet gets an automatic defect pass before it is accepted: `python3 -I assets-src/gen/sprite_lint.py <id> | --all | --sheet approved/<id>` (`--json`, `--strips DIR`; checks in `sprite_lint_checks.py`: `motion` (a pose that snaps, against each frame pair's measured P90; only a warning in `--sheet` mode, drawn keys have no in-betweens), `side` (a prop colour crossing the torso: a weapon changing hands; an overhead wind-up is its known false alarm), `strip` (a thin band the idle lacks), `limbs` (info only: it cannot see an arm drawn against the body); calibration: 6 of the 11 defects of 2026-12-10 caught, 17 of 126 clean sheets flagged at error level), then the `sprite-reviewer` agent (`.claude/agents/sprite-reviewer.md`) reads its strips for what it cannot measure (extra or missing limbs, drift) and returns fix notes for a ChatGPT `-fixN` job. The MSR approve script runs the lint; selftest `gen/selftest_sprite_lint.py`.
- **Pass MSR (`docs/MONSTER_REGEN_PLAN.md`, 2026-12-09; supersedes the joint rigs below for 99 sprites).** Every monster sheet is ATB-ready: its keys (IDLE, WIND, ATTACK, HURT, KNEEL for all; CAST for casters, SPECIAL for special users, CHARGE for the strong list, SWING and FOLLOW for bosses and site-boss bases, RAISE for the heavy bosses; the rule is `gen/msr_keys.py` on `gen/msr_keys.yaml`, pinned by `tests/data/msrSheets.test.ts`) are drawn in one ChatGPT render per sprite (two for a boss: part a the attack keys, part b the rest), submitted through the Drive pipeline and imported by `python3 -I assets-src/gen/monster_sheet.py` (`monster_sheet_cut.py` keys and assigns the pieces, `monster_sheet_place.py` scales the idle to within 10 % of the parent's and places the feet, `monster_sheet_review.py` the identity pre-screen and the style-lock re-import, `monster_sheet_approve.py` writes the sheet; a fix job may overwrite this pass's own sheet). G-R sprites (`mode: redraw`) get a new `approved/<id>/monster_<size>.png` + `kneel.png` and a `mode: drawn` rig (`gen/monster_drawn.py`: every atlas frame a whole key, a bridge between two keys or a 1-px drop; no joints; checks `monster_drawn_check.py`); their old sheets, rigs and locks are `_retired/<id>_v<N>` (`docs/RETIRED_SPRITES.md`). G-A sprites (the EF-H user sheets, `mode: add`) keep their keys and rig and gain `approved/<id>/msr_keys.png` (`mode: hybrid`: the new keys feed only cast*, spc_*, charge* and the boss frames). New atlas frames (`charge`, `special`, `spc_*`, `daze`) are not read by the runtime yet (no engine change). The selftests that pin pre-MSR rigs run on the archives (`selftest_efix.pre_msr_tree`, plan L14); selftest `gen/selftest_msr.py`.
- **Rigs** live in `assets-src/gen/anim/monsters/<sprite>.yaml`: `body: biped | quadruped | bird` (templates in `rig.py` / `rig_templates.py`, see `gen/README.md`), joints per keyframe, `parts` (kinds include `prop`, `cloth` and `fx`), `masks`, `z`, `frames.<f>` overrides (`tweaks`, `pins`, `dy`, `drop`, `moves`), `holds` (at most 1 per sequence) and `paint` (per-frame pixel patches with a palette colour or `rgb: null`; the approved sheets are never edited). Frames: `idle_b`, `atk_wind1/2`, `atk_mid`, `atk_follow`, `atk_recover`, `hurt_in1/2`, and for bosses `cast_gather/rise/release`. A sprite without a rig gets no in-betweens (the atlas aliases each name to its source keyframe).
- **Per-frame options** (`monster_render.py`): `frames.<f>.scale: {part: s}` (0.25 ≤ s ≤ 1, `kind: fx` parts only; the lich crystal grows in at 0.55 in `cast_rise`) and `frames.<f>.sampler: nearest | rotsprite` (overrides the rig's `sampler`).
- **Commands:** `python3 -I assets-src/gen/monster_anim.py mark <id>` (zoomed keyframes with joints and parts), `check [ids|--all]` (every check plus the lock files; must print only `OK` lines), `review [ids]` (strips, onion sheet, GIFs and `_stage.png` in `gen/out/anim/review/monsters/`, plus the report-only mask overlap and edge-roughness top 10), `lock <id>` (writes `<id>.lock.json` with every frame's hash; only after an image review passes). Review-strip coordinates are 4x frame pixels: native = (px − 2) / 4.
- **Checks** (`anim_checks.py`, `anim_efix.py`, `monster_check.py`; list in `ENEMY_ANIM_PLAN.md` 5.1): binary alpha, palette lock, no magenta fringe, no detached pixels, no seams, silhouette continuity (fx pixels and their outline excluded), outline, feet anchored, no clipping, rotation cap, atlas exactness, locks and determinism, prop carry, holds cap, and the efix gates F3 fx-mask integrity, F4 intra-part crease, F5 foot release only in a rearing hurt, F7 prop attached. The efix gates run in `check`, `review` and the `monsters_ai` build (`efix_gates=True`). The fx parts are an allowlist enforced by `selftest_efix.py` (garland `glow`, lich `trail` and `crystal`, hollow_seraph `halo`, which brightens only at its cast frames via `frames.<f>.brighten`; pass V dropped vampire `slash` with the old vampire rig and re-confirmed the halo on the new seraph rig, so `FX_PENDING` is empty): a new `kind: fx` needs approval.
- **Fix-pass tools** (`docs/ROSTER_FIX_PLAN.md` 3): `paint` on a keyframe (FW-P, `monster_keys.py`: <= 160 px per key, approved palette or null, `kf_paint_cap` only for the allowlisted crocodile/hurt 220, drowned_sovereign/cast 300 and chimera attack 800 / hurt 600, locked as `kf:<key>`), rig `raise: false` (FW-R: no raise frames, the heavy `tip` from `atk_wind2`), rig `key_offset: {key: [dx, dy]}` (FW-O: moves an approved key by whole px with its joints, masks and keyframe paint; locked as `kf:<key>`), rig `hurt_from: idle` (FW-H: a boss with no approved hurt gets its hurt key from the idle, recoil via `key_offset` / keyframe paint, locked as `kf:hurt`; only `HURT_FROM_ALLOW` = hollow_seraph), rig `alias: [hurt | attack]` (FW-Q: a partial rig leaves that sequence's in-betweens aliased to their keys; only `FWQ_ALLOW` sheets; `check` prints `OK (aliased: ...)`), the floating cutter lift (FW-C: `monster.cut` lifts a low floating cell to the 2 px bottom margin, at most `LIFT_MAX` 36), the atlas anchors `travelTop` / `lungeRight` / `homeX` (FW-A, inclusive; ranged sheets add their attack frames to `homeX`), and the measurement tool `gen/fixmeasure.py` (`travel | partc | pieces | fills | colours | diff | select`, plus round 2's `edges | match | poly | switch | rowspan | sweep` in `fixmeasure_edges.py`) that every fix gate runs.
- **Pass V tools** (`docs/REDESIGN_PLAN.md`): `gen/retire.py` archives a sprite before its redesign (`<id>` -> `approved/_retired/<id>_vN/`, `anim/monsters/_retired/`, `gen/retired/monsters_vN.yaml`; `--move-rig`, `--prune`, `--revive <id>_vN --as <new_id>`; index `docs/RETIRED_SPRITES.md`; builds and checks never read `_retired`, `selftest_retire.py`); `approve.py` refuses to overwrite a monster/boss sheet without an archive copy; the titan band (`size: titan`, 300 cell, feet 292, fail-closed cut; `monster.py --titan-probe <raw ...>`); the pass-V budget (50 images, only the redesigned ids and their sheets, `selftest_passv.py`; FW-V8 `sheet_caps` `{"<id>/<sheet>": 3..6}` on the pass, read by both per-sheet rules, other sheets 3; the V8 round halts at 47); the cutter options `cut: {keep_pieces: all_in_cell}` (keep separate floating pieces) `cut: {fit: headroom, top_margin: N}` (shrink a figure that would reach above row N) and, per-pose only, `cut: {match_height: idle, tolerance: 0.10}` (scale an action pose to the approved idle's height +- tolerance: size is normalised, never a rejection reason; all three change no cache key, so a ledgered render re-cuts at 0 images). Pass V redesigned and re-rigged 8 sprites (crazy_horse, piscodemon, black_knight, guardian, vampire, hollow_seraph with four blade wings and no raise, chaos as a two-armed robed overlord, and the red dragon redrawn upright); their old looks are archived as `<id>_v1` (`docs/RETIRED_SPRITES.md`). The V8 fix round (`docs/REDESIGN_FIX_PLAN.md`) regenerated crazy_horse (a skull-headed horse with smoke legs), piscodemon (slanted glowing eyes) and hollow_seraph (hilt-less blade wings of light, its hurt key derived from the idle by `hurt_from: idle`), archived as `<id>_v2`; black_knight got keyframe paint (pointed horns, T visor) and chaos `raise: false`.
- **Hi-res textures and the 2.5 tier (pass EF, `docs/ENEMY_FEEDBACK_PLAN.md` EF-A / EF-B):** a `gen/monster_scale.yaml` entry may be `{scale: S, tex: T, smooth: [despur, edges], crop: true}` (S in 2 / 2.5 / 3; int-ef2: any multiple of 0.05 in [2, 3.5], `monster_hires.valid_scale`; T = S, or T = 1 with an integer S; every product with T exact, `monster_hires.ceil_mul` / `src/rendering/texPx.ts`). After the frames are generated, checked and locked, `gen/monster_hires.py` runs `despur` on the native frames (spurs dropped, notches filled with the outline colour, <= 3 % area, the frame checks again) and a Scale2x-to-8x + nearest upscale to T (no new colour, binary alpha, feet row `ceil((footRow + 1) T) - 1`); `gen/monster_hires_pages.py` packs a group's hi-res sheets onto their own `filter: linear` pages (rects on whole art px, 1-px gutters) and gates the budget (<= `MAX_EXTRA_PAGES` 18 pages over the 12 before EF: EF-A/B's 14, EF-D's chaos page, int-ef2's 2 for the tex-3 dragons and ef-horse's 1 for crazy_horse (30 pages, 20 hi-res, 74.8 MB at ef-horse); preload + the largest formation <= 128 MB of GPU memory, a linear page counted with its mips; int-ef2: 29 pages, 19 hi-res, 74.8 MB at clay_golem + king_mummy). A packed frame sits on a multiple of its sheet's unit (the numerator of T: 2.5 -> 5, 2.8 -> 14, 3.3 -> 33), x along the shelf and y from the shelf top. `crop: true` (iron_golem: 17 frames of 423 px do not fit one 2048 page) cuts the sheet's cell to the union opaque box of its frames plus 1 px, the bottom rows kept; every anchor is measured on the cut frames, `footRow` moves up with it. The sheet's JSON gets `texScale`; anchors stay native. Runtime: `BattleArt` slices at the sheet's `texScale`, `MonsterPages.applyPageFilter` (linear + mipmaps), the layout class `medium` (a small at a tier scale, `isTierScale`: over 2 and not the V4 integer 3, so 2.5, 2.7, 2.8, 3.3; a tier-scale large lays out as `huge`; a sheet at exactly 3 keeps its V4 class and the pass-4 refusal, a tier sheet may take pass 4 through its mipmapped page; pass 3 shrinks every sheet over 2 to screen 2 in its data class). 43 hi-res sheets (the 32 B1, the B2 scale-2 sheets, fire_lizard and crazy_horse (EF-F, `smooth: [despur, edges]`) at tex 2, blue_dragon / green_dragon at tex 3 with `smooth: [despur, edges]`: `edges` = Scale2x on the silhouette only, the inside nearest, after the image review's ITERATE on full Scale2x, which rounded their horn points and blotched the dithered scales); the other scale-3 B2 sheets (shark, hydra, fire_hydra, white_dragon) take A4's fallback, despur at tex 1. int-ef2 (user ruling 2026-11-24, "grow the tougher enemies"): stone_golem 2.8 (idle 294 screen px), iron_golem 3.3 (297, cropped), sea_troll 2.7 (286.2), so clay_golem 292.5 <= stone <= iron and troll 282.5 <= sea_troll; each the smallest 0.05 step that does it (`efSizes.test.ts` pins it). Pass MSR re-baselined them on the redrawn idles (105 / 105 / 99 px): stone_golem 2.5, iron_golem 2.7 (plan L16); its INT budgets are 59 extra pages and 10 pages (160 MB) of GPU, and the boss sheets whose full key set overflows a page (chaos, hollow_seraph, lich, astos, death_eye, drowned_sovereign, warmech, ice_gigas) take despur at tex 1 (L15, L17). **Standing rule (user, 2026-11-24):** every new or regenerated monster sheet (approved on/after 2026-11-24, or by Bedrock) gets an EF smoothing entry, `smooth: [despur]` plus a Scale2x texture at its scale (`tex` = scale; a review may drop one, never both; `docs/NEW_MONSTER_GUIDE.md` 1.4), enforced by `tests/data/efSmoothRule.test.ts` and `selftest_hires.py` (`monster_smooth_rule.ef_rule_failures`); crazy_horse (EF-F) is the first. Tests: `selftest_hires.py`, `tests/rendering/hiresSheets.test.ts`, `tests/data/efSizes.test.ts`; previews `?mute=1&scenario=ef_sizes | ef_sizes_huge | ef_smooth | ef_smooth_big`.
- **Idle orbit (EF-D, `docs/ENEMY_FEEDBACK_PLAN.md`):** a rig's `orbit` (`gen/monster_orbit.py`; only chaos: its four element orbs circle the flaming head, 16 steps, behind the flame on the far half) adds `idle_o<k>` / `idle_b_o<k>`; the atlas entry gets `idleOrbit: N` and `idleFrame` (`enemyChoreography.ts`, `ORBIT_STEP_FRAMES` 6) plays them in the idle, battle and bestiary alike; attack, cast, hurt and kneel keep the keys' orbs (an accepted pop). Tests: `tests/data/chaosOrbit.test.ts`, `selftest_orbit.py`.
- **Locks:** a changed frame fails `check --all` with `hash differs from the lock file` until it is re-reviewed and re-locked; the build only warns. The monster atlas must not depend on `PYTHONHASHSEED`, and a `monsters_ai` build leaves the party atlases byte-identical.
- **Kneel (passes K and KT; `docs/KNEEL_PLAN.md`, `docs/KNEEL_TWEEN_PLAN.md`):** the battle kneel track (`src/scenes/battle/kneelChoreography.ts`: `kneel_in1` 4, `kneel_in2` 4, a `kneel` / `kneel_b` hold every 48, the rise `kneel_in2` 3, `kneel_in1` 3; preview `&kneel=loop`) plays four atlas cells per sprite. Since KT3 every one of the 123 monster sheets and 12 hero classes uses its **approved AI kneel key** (`approved/<id>/kneel.png`, heroes `approved/<class>/battle_kneel.png`) through `kneel: {source: ai}` in the rig / class file (`kneel_tools.py coverage`: `ai 123` / `ai 12`, derived 0, alias 0). The three other cells are a **one-source bridge** (`gen/kneel_bridge.py`, `kneel_seams.py`, `kneel_source_ai.py`): `kneel_in1` = the idle squashed 35 % toward the key, `kneel_in2` = the key stretched 35 % back toward the idle (whole-row / column seams dropped or doubled, never blended; the head and feet bands kept row for row), `kneel_b` = the key with its upper body 1 px lower. Per-sprite knobs under `kneel.bridge` (`u`, `keep_top`, `keep_bot`, `shear`, `width`, `breath_at`) and `kneel.offset` (whole px on the key; the approved file is never edited). Checks (`kneel_checks.ai_checks`, `bridge_frame`, `bridge_holes`, `order`): K-height is reported, never a gate; the `sequence:kneel` centroid cap of the swap step `kneel_in1 -> kneel_in2` is **0.65 x** the idle-key span (KT2-A ruling; every other step 0.5); the key and its key-drawn frames (`kneel_in2`, `kneel_b`) are exempt from the K-ground **contact share** but must still reach the feet row (KT3 ruling, remorazz). Pass CB adds `kneel: {source: user}` for heroes whose key is the user's own KNEEL column (`hero_user.py`; bridged the same way; coverage `heroes 18/18 (ai 12, user 6, ...)` since pass CD-K, monsters `(ai 123, user 0, ...)`; a lance class bridges its body and carries its lance, `gen/kneel_lance.py`). Tools: `kneel_bridge_review.py --out DIR <ids>` (GIFs, x4 strips, contact sheet), `retire_kneel.py <id>` (archives a derived kneel to `_retired/<id>_kneel_v1`), `kneel_tools.py coverage | lockdiff --base REV --relock <ids> | pages | party_diff`, `puppet_kneel.py check | lock` (heroes). Key flaws are kept as notes (user ruling: no key fixes); the Bedrock pass KA-FIX is closed. Scenarios: `kt_pilot`, `kt_pilot_big`, `kneel_pilot`.
- **Runtime:** frame tables and timing are in `src/scenes/battle/enemyChoreography.ts` (pure, no PixiJS); `EnemyPoseController` plays them (lunge, hurt shake, cast, dying), and an enemy that loses its turn (sleep, stun, stone) does not lunge (`BattleStateMachine.nextActorLosesTurn`). Poison hurts at the end of the actor's turn, after the action (`src/battle/turnTick.ts`), so even lethal poison never costs the turn: the actor acts, then falls; the view presents the poison damage (and a wake) with its own line (`ActionResult.holds`). Previews: `?mute=1&scenario=anim_goblin | anim_goblin_cast | anim_bipeds | anim_beasts | anim_large | anim_boss_garland | anim_boss_lich | anim_crowd | anim_status`, plus `&enemyAnim=loop` (every enemy cycles attack, hurt, cast) or `&enemyAnim=step` (frozen; `.` / `,` step one frame, a label shows `enemy: frame / t`), and `&slow=N`.

**Battles use only the 2x art** (party, monsters with attack/cast/hurt poses, staged backgrounds); the old code-drawn battle art is gone. Missing art shows coloured placeholder boxes with a console warning. Staged backgrounds are screen-ready 1920x1080 images in `assets/backgrounds/<id>.webp`, remapped once from the hand-made sources by `python3 -I assets-src/tools/stage_backgrounds.py` (per-image horizon so every actor's feet land on the battle plain, y 360-770; see `docs/ART_BATTLE_PLAN.md`). Field art is 2x by default (96 px tiles, 20x11 view, compiled maps from `assets/maps/ai/` for the ids in its `index.yaml`); dev builds can still open the old 1x field art with `?art=legacy`. Unit tests keep the legacy 48 px layout unless they pass `?art=ai` (see `isPreviewAi`). Act-1 field previews: `?scenario=act1_castle | act1_overworld | act1_temple | knight_field`. Battle previews: `?scenario=ai_party_base | ai_boss | ai_boss_cast | ai_monsters_nine`. Debug scenarios may give enemies an action pattern with `enemyAi` (e.g. a boss that casts); for a boss with forms (`docs/CHAOS_FORMS_PLAN.md` 2.2) the override applies to the first form only and is dropped at the first form change. Automated browser tests must add `&mute=1` (dev only), which disables audio entirely.

**Adding art for new content**
- New class or NPC sprite name: add a `Look` to `ROSTER` in `characters.py` (keys must match the class id / the `sprite:` value in map YAML), then `npm run assets`.
- New hero class pair (pass CB, `docs/CLASS_BARBARIAN_PLAN.md`; first barbarian -> berserker, a shallow copy of warrior -> knight): the two `classes.yaml` entries, `ClassUpgradeSystem.CLASS_UPGRADES`, the base id in every `usableBy` its model class is in, `kits.yaml` rows, `debug-sandbox.yaml` classes, `DEFAULT_NAMES`; the user's battle sheet through `hero_user.py`; joints in `gen/anim/<class>.yaml` (puppet in-betweens; `tip_f` / part `weapon_f` for a weapon in the far hand, `part_boxes` for wide weapon heads, `alias_frames` to leave an in-between to its key) with `kneel: {source: user}`; `puppet_kneel.py lock <class>`; a `field_alias.yaml` entry until the field sheet exists.
- New enemy: add it to `assets-src/gen/monsters.yaml` (or reuse a sprite / palette-swap `variants`), generate and approve its sheet (`generate.py <id> --backend gemini --sheets monster`, `approve.py <id> monster`), then `build_assets.py monsters_ai`.
- New monster end to end (base frames, rig and in-betweens, review and play test, with the act-1 lessons): `docs/NEW_MONSTER_GUIDE.md`.
- `tests/data/assetCoverage.test.ts` fails if a class, NPC sprite, enemy, or audio-manifest entry has no asset.

**Runtime wiring**
- `CharacterAtlas` (`src/rendering/`) loads the field atlas and the 2x battle atlas once; `BattleArt` loads the monster atlas index and page 0; other pages stream through `MonsterPages` (`BattleTrigger` awaits `battleArt.ensure(formation sprites)` before it pushes the battle; page holds plus an LRU of 2 free pages; docs/ROSTER_PLAN.md 8). Roster contact sheet and distinctness report: `python3 -I assets-src/gen/monster_roster_report.py [--atlas DIR] [--calibrate]`. Both are preloaded in `ExplorationScene.enter()`, and battle falls back to coloured rectangles (with a console warning) if art is missing.
- Characters are two tiles tall: the head tile overhangs the tile above. `PlayerController`/`NPC` lift the sprite by `frameHeight - TILE_SIZE` and set `zIndex` to the feet position; `ExplorationScene.worldContainer.sortableChildren` depth-sorts them.
- Battle uses the 2x `battle-characters-ai` atlas with poses (`ready`, `attack`, `cast`, `hurt`, `down`, `victory`) via `BattleDisplayManager`, and monsters via `AiEnemyView` / `EnemyPoseController` (the `enemyChoreography.ts` frame tables: lunge, cast, hurt shake, dying) laid out by `EnemyLayoutAi` with every actor's feet on the battle plain.

## Debug Menu & Battle Scenarios

The title screen shows a **Debug** option in dev mode (`npm run dev`). It loads pre-configured battle scenarios from `assets/data/debug-scenarios.yaml` for rapid testing.

**Title > Debug** opens the debug menu (`src/scenes/debugMenu/DebugMenuScene.ts`, lazy `debugMenu`, dev-gated so production drops it; QOL debug, user request 2026-12-03): a scrolling list whose first row, **Battle sandbox**, opens `debugSandbox` as before, then every scenario of `debug-scenarios.yaml` in file order, each its `name` (cut to 100 chars with an ellipsis) behind a `FIELD` / `BATTLE` tag; the help lines under the list show the selected scenario's id, mode and full name. Up / down move (wrapping, held keys repeat), left / right page by 10 (stopping at an end; from the end row they wrap), confirm runs the scenario through `DebugScenarioLoader.run` (the `?scenario=` path: a battle is pushed over the menu and comes back to it, a field scenario switches to the field), cancel goes back to the title. The last picked row is kept for the page load (`debugMenuSession`), so reopening Debug lands on it. The list, paging and name fit are pure (`debugMenuModel.ts`). `?scenario=<id>` and `?sandbox=<level>` bypass the list unchanged. Tests: `tests/scenes/debugMenu/`, `tests/scenes/TitleScene.test.ts`.

### How to Add a New Debug Scenario

1. Open `assets/data/debug-scenarios.yaml`
2. Add a new entry with a unique `id`:

```yaml
- id: boss_test
  name: Boss Test
  party:
    - class: warrior        # class ID from classes.yaml
      name: KNIGHT
      level: 10
      hp: 40                # optional: start hurt (0 = fallen)
      equipment: [mythril_sword, iron_armor, iron_shield, iron_helm]
      spells: []
    - class: white_mage
      name: HEALER
      level: 10
      equipment: [staff, robe]
      spells:
        - { id: cure, level: 1 }
        - { id: cure2, level: 3 }
  items:
    potion: 10
    hi_potion: 5
  gold: 1000
  enemies: [garland]        # enemy IDs from enemies.yaml
```

3. Pick it from the Debug menu's list, or open it directly with `?scenario=<id>` in the dev URL (Debug then runs it without the list; an unknown id runs the first scenario) (e.g. `http://localhost:5173/?scenario=knight_party`). Add `&art=ai` to preview approved AI battle art
4. Class IDs must match `assets/data/classes.yaml`, item IDs must match `assets/data/items.yaml`, spell IDs must match `assets/data/spells.yaml`, enemy IDs must match `assets/data/enemies.yaml`
5. Run `npm run play` to verify cross-file references are valid

Scenario families (see the comments in `assets/data/debug-scenarios.yaml`; field scenarios start on a map, battle ones from **Debug**):
- `r_*` (35, R): Garland and temple balance, battle checks (heal, DARK/MUTE, shoreline), the 99 cap, shops, menus, Tent, and field starts in every act-1 map (castle, town, shops, houses, cellar, tower, overworld spots).
- `u_*` (8, U): the 400 G kit at Garland and in the temple, the Retry trap, a fallen leader, hurt-party item targets, the shop kit, lunge rows, and the command menu.
- `pt3_*` (PT3): `pt3_prince_asleep` / `pt3_prince_awake` (the Elfheim chamber, on the talk cell facing the bed). A field scenario may set `facing: up | down | left | right` (the hero's facing at the start; default down).

### Key Files

| File | Purpose |
|------|---------|
| `assets/data/debug-scenarios.yaml` | Scenario definitions |
| `src/systems/DebugScenarioLoader.ts` | Loads YAML, builds party, triggers battle |
| `src/scenes/TitleScene.ts` | Debug menu item (dev mode only) |
| `src/scenes/debugMenu/DebugMenuScene.ts`, `debugMenuModel.ts` | The debug menu: the sandbox and every scenario to pick from |

---

## Common Pitfalls

1. **Silent error swallowing** — Never write `catch { }` or `catch { /* ignore */ }`. Always log or surface errors. This caused a critical white-screen bug early in development.

2. **Data file mismatches** — If you add an item to a shop but forget to add it to `items.yaml`, the game breaks at runtime. Always run `npm run play` after editing data files.

3. **Scene stack lifecycle** — When pushing a scene, the previous scene's `onPause()` fires (and it is hidden unless the pushed scene is `transparent`). When popping, `onResume()` fires. Forgetting to implement these causes bugs like encounters not pausing during menus.

4. **PixiJS in tests** — Battle logic (`src/battle/`) has zero PixiJS dependencies by design. Keep it that way. Scene tests mock the rendering layer.

5. **YAML type coercion** — YAML silently converts `no` to `false` and `123` to a number. Quote strings that look like booleans or numbers. See the YAML Gotchas table above.

6. **Audio manifest is JSON** — `assets/data/audio-manifest.json` is the one data file that is NOT YAML. It uses a different loading path (`fetch().json()`). Don't convert it.

7. **Readonly Game fields** — `Game.ts` uses private fields with getters for `party`, `inventory`, `gameFlags`. Use `Game.restoreState()` for save/load, not direct assignment.
