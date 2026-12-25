# Agent Instructions — Terminal Fantasy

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
npm run travel       # pass S1: every leg and dungeon of assets/data/orig-travel.yaml against the original's steps (seconds)
npm run grind-fit -- --check docs/steps_orig_base.json   # pass S1: every stage within ±0.5 level / ±15 % gold of the base
npm run sites        # pass CS: the per-site solver (S1-S6) over every Classic site of assets/data/sites.yaml (seconds)
npm run sites:walk   # CS-1L (L8): the fresh-save browser walkthrough of every site (its own dev server on 5199, Playwright; about a minute a site; not in vitest)
```

**Always run `npm run play` after making changes** (TS2, `docs/TEST_SPEED_PLAN_2.md` 6), plus the tests of what you touched (`npx vitest run <paths>`, any project); it must pass clean before any work is considered complete. `npm run play` runs `npm run quest -- --strict` by itself when the change since `git merge-base HEAD mainline` (committed or not) touches world or quest data (`assets-src/maps/`, `assets/maps/`, the layout scripts, `quest.yaml`, `world-anchors.yaml`, `sites.yaml`, `orig-travel.yaml`), `src/progression/**` or the field rules (`src/systems/fieldRules*`) (the user's ruling, 2026-12-12; `PLAY_QUEST=always|never` overrides). `--mutate`, `test:full`, the verify tests and the full determinism check are `npm run verify`'s, nightly; an agent may run `npm run quest -- --strict --mutate` when it edits a gate-table row or `nonLoadBearing` (its result lands in the shared mutation cache). Times: measured at TS2 on this machine (14 cores), default workers unless said, see "Test tiers" under Testing.

---

## Topic guides (read on demand)

This file holds only what every session needs. The detail of each area lives in `docs/agents/`; **read the guide of the area you are about to touch before you change it** (and only that one). Section names quoted elsewhere in code comments (`AGENTS.md "Monster animation"`, ...) are sections of these guides.

| Working on | Read | Sections it holds |
|------------|------|-------------------|
| Shared types, map / save / class fields | `docs/agents/engine-types.md` | Key Interfaces & Types |
| Test tiers, the gates, caches, integrator and nightly | `docs/agents/test-tiers.md` | Test tiers (TST, TS2), Who runs what |
| Any compiled map or layout script | `docs/agents/maps.md` | Editing a 2x Map (generated sources): the script table, deco options, dungeon props, beds |
| The world map: geography, composer, compile, terrain painting, Cardia Deep, the Western Keep | `docs/agents/world.md` | The world (pass NW): size, wrap, act 1, regions, composer, massifs, harbours, NW2, compile, terrain, tests |
| quest.yaml, spots, the verifier, the curve model, save versions and relocation | `docs/agents/progression.md` | Progression, Spots, The verifier, Commands, Saves |
| Travel distances, encounter chances, the grind fit | `docs/agents/steps-encounters.md` | Steps and encounters (pass S1) |
| World landmark icons, ambient smoke, NPC field sheets | `docs/agents/landmarks-npc-art.md` | Landmark art, Ambient effects, NPC sheets |
| The airship flight view, airship art and headings | `docs/agents/mode7.md` | Mode 7 (M7-1..6, teardown), Airship art / views |
| The 28 optional Classic sites, site mechanics, the site solver | `docs/agents/classic-sites.md` | Classic sites (pass CS), the CS-1 lessons' checks, playtest fixes, wave results, previews |
| Main-quest dungeons on `ClassicFloor`, pins, tranches A-E | `docs/agents/classic-dungeons.md` | Classic dungeons on the site path |
| Town art, set pieces, houses, town dress, town landmarks | `docs/agents/towns.md` | Town themes (AR-W2), Town dress, Cardia Deep art, Town landmarks |
| Cutscenes, input hold-offs, typed text, rooms with doors, gates, NPC presence, smoke / flame ambient, diagnostics, pickup text, inspect cells | `docs/agents/field-engine.md` | New Cutscene, Input Hold-offs, Typed text, Field engine notes (FX-C), Shared helpers (U), New Inspect Cell |
| Fidelity to the original's rules (statuses, ambush, poison, spells, music), Boosts, Game Over, the escape run | `docs/agents/gameplay-rules.md` | Classic rules of the original (pass CG), Boosts (pass CHT), Game Over, Escape run |
| Boss forms, the Chaos fight, the colossus view | `docs/agents/chaos-boss-forms.md` | Boss Forms and the Chaos Fight (pass C) |
| Any generated art or audio: stages, palettes, Gemini / Bedrock rules, the gen selftests, runtime atlas wiring | `docs/agents/art-pipeline.md` | Art & Audio Pipeline, AI sprite generation, Adding art for new content, Runtime wiring |
| **Hero battle / field sprites**: user sheets, oversize and replaced poses, puppet in-betweens, facing fixes, a new class pair | `docs/agents/heroes.md` (+ `docs/HERO_WEAPON_PLAN.md` for pass HW) | the hero rows of the stage table, Adding a hero class, Sprite review files (review sheets, HW pose review, weapon placement, rod copies) |
| **Item card pictures** (shop panel, Item menu): `item_art.yaml`, recording a sheet, the picture pages and loader | `docs/agents/item-art.md` (+ `docs/ITEM_ART_PLAN.md`) | Item art (pass IA) |
| Monster sheets, rigs, MSR, sprite lint, hi-res textures, kneel, locks | `docs/agents/monsters.md` | Monster animation, User-rendered sheets (EF-H) |
| **Remix mode**: the mode switch, Remix shops, chest overlay, drops, the own-class equip rule, five heroes, multipliers, weapon rules, traits | `docs/agents/remix-world.md` (+ `docs/REMIX_PLACEMENT_PLAN.md`, `docs/REMIX_ENGINE_PLAN.md`) | Remix world (pass RP), the engine's first part (pass RE1) |
| Where a new module goes, the import direction rules, the structure guard | `docs/agents/architecture.md` (+ `docs/TECH_DEBT_PLAN.md`) | Architecture (pass TD) |
| The debug menu, adding a scenario, scenario families | `docs/agents/debug-scenarios.md` | Debug Menu & Battle Scenarios |
| **The factory**: filing work (`factory add`), the review site, claims, the browser lock, how a task moves | `docs/agents/factory.md` (+ the tools repo's `factory/PLAN.md`) | The factory (pass SF) |

**Keeping this file small (rule).** `AGENTS.md` is loaded into every session, so it stays under 30 KB: a pass's notes, results, rulings and previews go into the matching `docs/agents/` guide (or a new one, with a row here), never into this file.

Standing rules that apply everywhere (the detail is in the guides):
- Generated maps: edit the layout script under `assets-src/tools/layouts/`, never the generated YAML in `assets-src/maps/` or the compiled `assets/maps/ai/`.
- Art and audio in `assets/sprites/`, `assets/audio/` are built from `assets-src/`; never hand-edit them. Approved sheets are never edited; archive (retire) a sprite before regenerating it.
- World-map places are named spots, never raw cells. Balance guardrails are re-baselined and logged, never block a build; real defects are fixed.
- Run Python tools as `python3 -I`. Browser previews: `?mute=1&scenario=<id>` (always `mute=1`).
- Imports follow the direction rules of `docs/agents/architecture.md` (only `scenes/` imports `scenes/`, `battle/` is rendering-free, no runtime import cycle); `tests/data/architecture.test.ts` fails on a new leak or cycle, and its allowlists only shrink.
- No git commit hashes in code, tests, data or documents: name the pass, the decision number or the date instead (history gets rewritten; a hash then points nowhere).

---

## Where things live (three places)

| Place | Holds |
|-------|-------|
| **This repo** (the game) | Code, data, assets and the source renders of live art, all tracked. A clean checkout passes every gate (`npm run play`, `npm run verify`) with no untracked input. |
| **The tools repo** `~/personal/terminal-fantasy-tools` | The tools round the game: the art-job tool `jobs/gdrive_jobs.py` (manifest `jobs/jobs.json`), the pack builders `packs/`, MSR `msr/`, HW `hw/`, the nightly `nightly/`, the specs `specs/`, old-pass tools `deprecated/`. `TF_GAME_REPO` points it at this checkout (its README). |
| **The work folder** `~/personal/terminal-fantasy-wip` (`TF_WIP_DIR`) | Verify reports (`verify/`), review pages (`review/<pipeline>/`), in-flight packs and renders (`packs/<pipeline>/`, `renders/<pipeline>/`), parked material (`archive/`). Nothing there is a source of truth; never commit from it. |

- Every tool of this repo writes its untracked output under `$TF_WIP_DIR` (default `$HOME/personal/terminal-fantasy-wip`, overridable by the environment): `scripts/verify.sh`, and the Python tools through `assets-src/gen/wip.py` (`wip_dir("review", "<pipeline>", ...)`). Never build a path under the home directory in code; `tests/data/wipDir.test.ts` fails on the old scratch folder's name.
- `~/temp/ff-game` (the old scratch folder) is retired. Paths under it in the pass notes below and in older plan documents are historical: a tool that was `~/temp/ff-game/tools/<x>` is in the tools repo, a job pack is parked under `$TF_WIP_DIR/archive/job-packs/<same path>` (deletable), the original's fact references are `docs/orig-facts/` and the site design sheets `docs/sites/design/`.

---

## Project Overview

Terminal Fantasy: a homage to the 8-bit console role-playing games of 1987 ("the original" in these documents is the 1987 NES game it follows, `docs/DESIGN_DOCUMENT.md` "Inspirations"), built with PixiJS 8 + TypeScript 5.3 + Vite 5. Turn-based RPG with 4-member party, 6 base classes (upgradeable to 12), spell charge system, tile-based exploration, boss battles, vehicles, and data-driven content in YAML.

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

All shared types are exported by `src/types/index.ts`, a barrel since pass TD: a declaration goes into its domain file (`scene.ts`, `content.ts`, `combat.ts`, `npc.ts`, `map.ts`, `save.ts`, `quest.ts`, ...), never into `index.ts`. The annotated list (per-type notes from every pass): `docs/agents/engine-types.md`.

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

- Build small, well-encapsulated components: one job per module. As a rule of thumb a source file stays under 250 lines; the number is a prompt to decompose, not a goal of its own.
- Known exceptions being monitored (current lines / ceiling, measured at pass W INT; the TS ceilings are pinned by `tests/data/fileCeilings.test.ts`): `ExplorationScene.ts` 588 / 590 (at TD) (pass W moved its vehicles and NPC actions into `src/scenes/exploration/FieldVehicles.ts` and `FieldNpcActions.ts`), `BattleStateMachine.ts` 555 / 560 (pass TD), `BattleScene.ts` 541 / 594, `SpellExecutor.ts` 302 / 314 (pass EQ), `BattleAnimationController.ts` 304 / 308, `Character.ts` 270, and the Python `layouts/castle.py` 342 / 360 (PT3-B0 moved its barracks and treasury dressing to `layouts/castle_rooms.py`; the ceiling is pinned in `fileCeilings.test.ts`) and `layouts/cornelia.py` 323 / 355.
- Pass W: every file of `src/progression/`, the field rules (`src/systems/fieldRules*.ts`), `src/types/quest.ts`, `src/core/schemaValidationQuest.ts`, `FieldVehicles.ts`, `FieldNpcActions.ts`, the `layouts/world*.py` files and every `.py` under the region directories (`a1`, `elf`, `earth`, `fire`, `ordeal`, `water`, `wind`, `past`) stay under 250 lines, with no exceptions (`tests/data/questCeilings.test.ts`, which finds new files as they land).
- Also over 250 and not split: `src/core/schemaValidation.ts` (369 at TD, which moved its primitives to `validationPrimitives.ts`; pass EQ moved `validateItemData` to `schemaValidationItems.ts`), and the tools `build_map.py`, `kit.py`, `map_selftest.py` and `stage_backgrounds.py` (255).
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
- **Balance guardrails (standing rule, user 2026-11-29)**: balance guardrails (boss level bands, start gold, price walls, grind values, loot / XP / gold bounds) never block a build. When one trips, re-baseline it with its measured value or relax it minimally, with a note (in the test name or a comment), log it in the pass's decisions log (pass S1: "S1 decisions log" in `docs/STEPS_ORIG_PLAN.md`) and report it at the end. Real defects (broken behaviour, determinism, soft-locks, unreachable content, uncaught mutation elements) are still fixed, never relaxed.
- **Scratch code stays out of the repo**: measurement sims, probes and browser scripts run from a copy outside the worktree (e.g. `/tmp/<agent>/sim/`, a copy of `src/` with symlinks to `node_modules` and `assets`, run with `vite-node`); `git status` must show no scratch file before a commit.
- **No private member access**: Don't use `as unknown as` to access private fields. Test through public API.
- **Schema validation tests**: `tests/core/schemaValidation.test.ts` tests the data validators.

### Test tiers (TST, TS2)

Three vitest projects (`play`, `verify`, `world`; one list, `tests/tiers.ts`) and two gates (`npm run play` per merge, `npm run verify` nightly). The tiers, who runs what, the integrator's batch steps, the nightly, the file-budget guard and the yaml-parse / mutation / rebuild caches: `docs/agents/test-tiers.md`. A new verify file goes into `VERIFY_GROUPS` (or a `VERIFY_DIRS` directory), a heavy one into `HEAVY_TESTS`; anything else is `play`.

### Sprite review files

Review sheets for sprites (flat labelled PNGs on black or magenta, one folder per batch under `$TF_WIP_DIR/review/<batch>/`), the HW weapon-pose review SOP and the weapon placement / rod-copy rules: `docs/agents/heroes.md` ("Sprite review files").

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

## Common Pitfalls

1. **Silent error swallowing** — Never write `catch { }` or `catch { /* ignore */ }`. Always log or surface errors. This caused a critical white-screen bug early in development.

2. **Data file mismatches** — If you add an item to a shop but forget to add it to `items.yaml`, the game breaks at runtime. Always run `npm run play` after editing data files.

3. **Scene stack lifecycle** — When pushing a scene, the previous scene's `onPause()` fires (and it is hidden unless the pushed scene is `transparent`). When popping, `onResume()` fires. Forgetting to implement these causes bugs like encounters not pausing during menus.

4. **PixiJS in tests** — Battle logic (`src/battle/`) has zero PixiJS dependencies by design. Keep it that way. Scene tests mock the rendering layer.

5. **YAML type coercion** — YAML silently converts `no` to `false` and `123` to a number. Quote strings that look like booleans or numbers. See the YAML Gotchas table above.

6. **Audio manifest is JSON** — `assets/data/audio-manifest.json` is the one data file that is NOT YAML. It uses a different loading path (`fetch().json()`). Don't convert it.

7. **Readonly Game fields** — `party`, `inventory` and `gameFlags` are `readonly` fields of `Game` that only `restoreState()` replaces. Use `Game.restoreState()` for save/load, not direct assignment.
