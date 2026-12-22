# Technical debt pass (TD), 2026-12-21

A behaviour-preserving refactoring pass over `src/`, `tests/helpers/` and the tooling. No game data, art, balance, text or save format changes. Branch `td`, worktree `.claude/worktrees/td`, cut from mainline at the rp3 merge.

## 1. Assessment

The codebase is in good technical health for its size (492 source files, 53k lines): `strict` TypeScript, no `@ts-ignore`, no silent catches, 2 `as any`, a rendering-free battle engine with injectable RNG throughout, a typed `EventBus`, a tight `SceneManager`, and a verifier that calls the game's own field rules. The debt is structural, not correctness:

| # | Finding | Evidence | Wave |
|---|---------|----------|------|
| A1 | 16 runtime import cycles; 13 from validators importing `ValidationError` from the hub that imports them; primitives copied (`object()` in 7 files, `assert*` in 2) | madge with type imports skipped | W1 |
| A2 | Layering leaks at runtime: `rendering/` -> `scenes/battle/` (5 files), `core/` -> `systems/` (3), `data/` -> `scenes/` (2), `systems/` -> `scenes/` (2), `entities/` -> `rendering/` (2) | grep of non-type imports | W3 |
| A3 | No guard: nothing fails on a new cycle, a new layer leak, or game code importing `node:` / `src/progression` | no ESLint; meta-tests cover only sizes | W0 |
| A4 | 15 files import battle types from `BattleStateMachine.ts` (39 type-only cycles repo-wide); battle ids (`party_0`, `enemy_2`) built and parsed in about 27 places | battle audit 7, 8 | W2 |
| A5 | Five dependency bags for the same four callbacks in the battle helpers, differently named | `BattleStateMachine.ts:161-183`, `:488` | not done (6) |
| A6 | The battle view parses English message text (`TurnList.ts`, `battleMessageUtils.ts`, `fearAnnounce.ts`) | battle audit 1 | not done (6) |
| A7 | `types/index.ts` pinned at its 442-line ceiling; fields land in whichever type file has room; holds runtime code | core audit 4 | W4 |
| A8 | Scene names are bare strings (about 55 call sites); validators re-declare unions that exist in `types/` | core audit 8, 13; scenes audit 8 | W4 |
| A9 | `Menu` has no `onChange` / `setItems`: 10 scenes poll `selectedIndex`, 23 sites rebuild with `removeChild` + `new Menu`, never `destroy()` | scenes audit 4 | W5 (row destroy); polling not done (6) |
| A10 | UI boilerplate: one `BitmapText` style literal 27 times; 59 empty lifecycle stubs; `eventBus` passed where it is the default | scenes audit 9, 13 | W5 (style literal); stubs not done (6) |
| A11 | Field helpers wired six ways; `ExplorationScene.exit()` not symmetric with enter; a `battleEnd` listener `clear()` does not remove; `step()` is 107 lines | scenes audit 1, 2, 6 | W6 (listener, exit); the rest not done (6) |
| A12 | Dead code: 5 never-emitted events, `AssetLoader` bundle methods, 8 unused exports in progression/sites, 2 uncalled `BattleStateMachine` methods, the `npm run validate` script (calls `tsx`, not installed) | all four audits | W7 |
| A13 | 9 of 11 `scripts/*.ts` and both configs are not type-checked | `tsconfig.json` include | W0 |
| A14 | Tests: about 190 `as unknown as Game`; 36 files build ad-hoc Game mocks | tooling audit 4 | not done (6) |
| A15 | Stale docs: AGENTS.md pitfall 7 (Game fields), `schemaValidation.ts` line count, an empty `src/ui/__tests__`; README tells readers to run the 8 GB full suite | core audit 6, 10; tooling audit 13 | W8 |

## 2. Constraints

- **C1 Behaviour.** No change observable in play. In battle code the order and count of RNG draws must not change. Message strings, validator error text (including the order of the values a message lists) and save JSON are unchanged byte for byte. No module-level state is split or duplicated by a move.
- **C2 Feature branches.** `ra`, `ra-engine`, `ra-import` and `rg-art` are live. "The C2 list" is the union of `git diff --name-only mainline...<branch> -- src tests scripts` over the four, re-read at the start of each wave. TD does not edit a file of the C2 list, except the single-line exceptions named in a wave, each with a fallback.
- **C3 Repo rules.** AGENTS.md applies: files under 250 lines (ceilings only go down), `.js` relative imports, no commit hashes in docs, scratch outside the worktree.
- **C4 Shims.** When a symbol moves, the old module re-exports it whenever a C2-list file, a file a branch adds, or more than 10 test files import it from there. These shims are permanent for this pass (the branches add importers: `schemaValidationPreviewWeapons.ts` imports `ValidationError` from the hub, `weaponTraits.ts` imports battle types from `BattleStateMachine.ts`).

## 3. Verification (every wave)

- **V1** `npm run play` exits 0. Passed tests in the `play` project are at least 14,760 plus the wave's new tests, 5 skipped. No test is deleted, skipped or has an expectation changed except those the wave names.
- **V2** W3 and W6 also run `PLAY_QUEST=always npm run play`. W3 and W4 also run the verify-tier files that import or read by path a module the wave moved (`grep -l` over the `VERIFY_GROUPS` files and the `VERIFY_DIRS` directories of `tests/tiers.ts`), with `npx vitest run --project verify <files>`.
- **V3** For each branch, `git merge-tree --write-tree td <branch>` exits 0.
- **V3b** For each branch, the tree V3 wrote is checked out in a scratch worktree `.claude/worktrees/td-merge` (removed afterwards) and `npx tsc --noEmit` and `npx vitest run tests/data/architecture.test.ts` pass there. This catches a branch's new importer of a moved symbol and a branch's new layer edge.
- **V4** `tests/data/architecture.test.ts` passes and its allowlists are no longer than before the wave.
- **V5** `git diff --stat mainline -- assets assets-src public index.html` is empty.
- One commit per wave, `td wN: ...`. A wave that fails a check is fixed or reverted before the next.

Final acceptance after W8: `npm run verify` once under `caffeinate -i` (it also refills the mutation cache, which W1, W3 and W4 invalidate by touching files the verifier fingerprints); a browser smoke of the built game with `?mute=1` (title, new game, walk, a menu, one battle through `?scenario=`), console free of errors; the architecture test's cycle list holds only the components named in W3.

## 4. Waves

### W0 Guards (A3, A13)

`tests/data/architecture.test.ts` (`play` project), with its own scanner over `src/**/*.ts` (not `__tests__`):

- **Edges.** A runtime edge is an `import` or `export ... from` statement (single or multi-line), or a side-effect `import '...'`, that is not `import type` / `export type` and whose braces are not all `type` specifiers (`import X, { type Y }` is runtime). `import()` expressions are not edges (lazy scenes; inline type queries).
- **Cycles.** Strongly connected components of size 2 or more of the runtime graph. `KNOWN_CYCLES` is a list of sorted member sets; the test fails on a component not in the list and on a listed set that is no longer a component.
- **Direction rules**, measured against today's graph (the strict total order of the first draft does not hold: `entities` and `systems` import each other 6 and 8 times, `systems` and `rendering` 6 and 4):
  1. only `scenes/` and `main.ts` import `scenes/`;
  2. `battle/` imports no `rendering/`, `ui/`, `scenes/` and no `pixi.js`;
  3. `types/` has runtime imports only of `types/`;
  4. `ui/` imports no `scenes/`, `rendering/`;
  5. `core/` imports no `scenes/`, `rendering/`; and no `systems/`, `ui/`, `entities/`, `data/` except from `core/Game.ts` (the composition root);
  6. `data/` imports no `entities/`, `rendering/`, `ui/`;
  7. `entities/` imports no `rendering/`, `ui/`;
  8. no file outside `progression/`, `sites/` imports `node:*`, `esbuild`, `progression/` or `sites/`.
- **Allowlist.** `KNOWN_LEAKS`: entries `from -> to` with a reason, generated from the scanner in this wave and pasted in; the count is recorded in section 7. For a `from` file on the C2 list the entry is the file alone (any target), so a branch adding an edge to an already-listed file does not fail V3b. A stale entry fails the test.
- The scanner is unit-tested on a fixture string for each import form above.

`types/index.ts:2` imports `Container` from `pixi.js` as a value and uses it only as a type: it becomes `import type` (no effect on the bundle; the bundler drops it today).

`tsconfig.json` `include` gains `scripts`, `vite.config.ts`, `vitest.workspace.ts`, with `exclude` of `scripts/validate-content.ts` (deleted in W7) and `scripts/hero-profiles.ts` (C2 list). Over 25 `tsc` errors: revert this item and record it in section 6. Otherwise fix them, types only.

### W1 Validation primitives (A1)

1. New leaf `src/core/validationPrimitives.ts`: `ValidationError`; the hub's four `assert*` helpers; `object` and `isInt`, each only after a diff shows the copies are character-identical apart from whitespace (a differing copy stays where it is). `fail` (three signatures) and `list` (two) are not merged.
2. `schemaValidation.ts` re-exports `ValidationError` (C4). The sub-validators in the cycle that are not on the C2 list import from the leaf.
3. **C2 exception:** `schemaValidationItems.ts` (rg-art edits it near its helpers): the one import line of `ValidationError` changes; its local `assert*` copies stay. Fallback when V3 fails: revert that line and keep `{schemaValidation, schemaValidationItems}` in `KNOWN_CYCLES`.
- Acceptance: the 14-file validator component leaves `KNOWN_CYCLES` (or shrinks to the Items pair under the fallback); `tests/core/schemaValidation*.test.ts` unchanged and green.

### W2 Battle types and ids (A4, A12)

1. `src/battle/types.ts`: `EnemyInstance`, `DamageEvent`, `QueuedAction`; `BattleStateMachine.ts` re-exports them (C4, permanent). Importers not on the C2 list switch to the leaf.
2. `src/battle/battleIds.ts`: `partyId(i)`, `enemyId(i)`, `isPartyId(id)`, `isEnemyId(id)`, replacing the template-literal builders and the `startsWith('party_' | 'enemy_')` tests in files not on the C2 list. Index parsing is not unified (`parseInt` and `Number` differ on malformed ids). Unit test.
3. Delete `getCanRun`, `clearDamageEvents` after `git grep` over `src tests scripts` shows no caller; the unused `'animating'` member of `UIState` likewise.
- Acceptance: `tests/balance/**`, `tests/integration/**`, `tests/battle/**` unchanged and green; the `BattleStateMachine.ts` ceiling lowered to its new length + 5.

### W3 Layering (A2)

| Move | From | To | Shim |
|------|------|----|------|
| `MAX_FORMATION` | `systems/EncounterTable.ts` | new `core/limits.ts` | none (1 source and 2 test importers, updated) |
| `MAX_CRACK_CELLS`, `MAX_GUST_CELLS` | `systems/fieldRulesWind.ts` | `core/limits.ts` | re-export if C4 requires |
| `EnemyLayoutAi.ts` (imports nothing from `scenes/`) | `scenes/battle/` | `rendering/` (`git mv`), importers updated; the `vi.mock` of `tests/scenes/battle/ColossusView.test.ts` is repointed to the new path (a mock of a shim would let its not-called assertions pass vacuously; named V1 exception) | per C4 |
| `colossusOf`, `variantOf` (no runtime imports; the spec types stay and are imported with `import type`) | `colossus/colossusIndex.ts` | new leaf `colossus/colossusSpec.ts` in the same directory | `colossusIndex.ts` re-exports |

- Before a move, the wave lists the moved code's own runtime imports; a move that would carry a `scenes/` import with it is dropped.
- Not moved, kept in `KNOWN_LEAKS` with reasons: `enemyChoreography.ts` (pulls `kneelChoreography`), `InterludeStep` / `interludeProblems` (pull the battle timing tables), `setKnownHead` (shares the `heads` WeakMap with `headOf`), the colossus index's use by `rendering/ColossusArt.ts`, `heroSheet.ts` and its 3-file cycle with `CharacterAtlas.ts` and `heroFrames.ts` (C2 list), `BattleTrigger.ts`, `DebugScenarioLoader.ts`, `schemaValidationRooms.ts -> fieldRules.terrainAllows`, `entities/{PlayerController,NPC}.ts -> rendering/`.
- Acceptance: `KNOWN_CYCLES` holds exactly `{CharacterAtlas, heroSheet, heroFrames}` (plus the Items pair under W1's fallback); the edges `encounterValidation -> EncounterTable`, `schemaValidationWind -> fieldRulesWind`, `monsterAnchors -> EnemyLayoutAi` leave `KNOWN_LEAKS`. Tests that read a moved file by path are updated to the new path and named in section 7.

### W4 Types (A7, A8)

1. `types/index.ts` split. Section 7 first records a table mapping every declaration of `index.ts` to one of `types/scene.ts`, `map.ts`, `npc.ts`, `combat.ts` (spells, enemies, statuses, elements), `content.ts` (items, shops, classes), `save.ts`; then the split is made. `index.ts` becomes `export *` lines only, so no importer changes. Runtime helpers move with their types. Remix types stay routed through `types/quest.ts` (`remixIsolation.test.ts`). `fileCeilings.test.ts`: the `index.ts` ceiling drops to 40; the new files join `NEW_FILES`.
2. `SceneName` in `types/scene.ts`: the union of the names registered in `main.ts` and the temp names, plus `` `_shop_${string}` `` and a branded `TestSceneName`; `SceneManager`'s methods take it; `testScene(name)` in `tests/helpers/testUtils.ts` makes the brand for the tests that register throwaway names. Literals at call sites need no edit; a C2-list file that fails to compile because it builds a name dynamically gets a one-line cast named in section 7, or the method keeps `string` (fallback, recorded).
3. `as const` arrays beside the unions for the spell types, targeting, shop types, transition effects and vehicles, in today's validator order (messages print `.join(', ')`); unions derived from them; the validators, `SaveManager` and `CutsceneManager` import the arrays. A type-level test asserts old and new unions equal before the old declarations are deleted in the same wave (named V1 exception).
- Acceptance: `tsc` clean; `types/index.ts` has no declaration; the verify-tier files of V2 green.

### W5 Menu and labels (A9, A10)

1. `Menu.onChange?: (index) => void`, called at the end of `update()`, after the `cursorMove` emit, when the index differs from its value at the start of that `update()`; `Menu.setItems(items, keepIndex?)`; `renderItems` destroys the row objects it replaces (they are created there and referenced nowhere else; checked). Unit tests.
2. Section 7 first lists the polling sites and the rebuild sites with `file:line` and a verdict. A polling site converts only when its comparison is against the index read immediately before the same frame's `update()` and nothing but `update()` can change the index in between (so `ShopScene.ts:201,207` and `BestiaryScene.ts:162-176` stay). A rebuild site gets `old.destroy({ children: true })` only when the field is reassigned in the same block and no other field, array or closure holds the old menu. Unlisted or doubtful sites are not edited.
3. `src/ui/label.ts`: `nesText(text, overrides?)`, building a fresh style object on every call (Pixi destroys a text's style with it); replaces only the literals identical to the standard one.
- No C2-list file is edited. The empty lifecycle stubs and the `eventBus` arguments stay (tests call the stubs; `Scene.exit` is required).
- Acceptance: `tests/ui/**`, `tests/scenes/**` unchanged and green.

### W6 Field scene and battle skip results (A11, A6)

1. `FieldNpcActions`: the `battleEnd` guard handler is kept in a field and removed in `clear()`. Line budget (the file is 249, ceiling under 250): the guard's code moves to a new `scenes/exploration/guardBattle.ts`. Two new tests: after `clear()`, `battleEnd` does not run the guard; a guard victory still opens the chest.
2. `ExplorationScene.step()` split into private methods along its existing early-return groups, statements in the same order, no condition rewritten; packed lines unpacked. If the file would pass its ceiling, the step-end sequence (`:479-502`) moves to `scenes/exploration/FieldStepResolver.ts` behind the scene's existing accessors. The ceiling is lowered to the new length + 5.
3. `exit()` additionally runs `dialogManager.clear()` and `npcActions.clear()` (both run again by `resetForEnter`, `:189` and `:191`; `DialogManager.clear()` only resets fields and hides the box) and resets the vehicle wrap offset (`loadMap` sets it on every way back into the field, `:320`; it is read only by the render hook of vehicle sprites that are off the stage after exit). No subscription, visibility, fade, loading or music statement moves.
4. `MapRenderer` gains optional `ready?()`; the cast at `ExplorationScene.ts:164` goes. `chunkHost()` and its runtime checks stay.
5. Lost-turn results. `TurnStart` (the value `startTurn` returns) gains `lostTurn?: 'sleep' | 'stun' | 'fear'` and `woke?: boolean`, set at the statements that push the matching lines; `runTurn` returns them with the holds and `BattleStateMachine` copies them onto the `ActionResult`. `lostTurn` is set by the same `has(...)` test as the message, before the status is removed, so no draw moves; a `stone` skip is `'stun'` (today's "stunned" text). `turnTick.ts` needs the wake line object for its hold: it keeps the last line its `say` callback saw and uses it when `woke` is set. `afraidSkip` (signature kept: its caller is on the C2 list), the sleep / stun / wake branch of `battleMessageUtils.ts:45-52` and `turnTick.ts:28` read the fields. Other parsing (hits, heals, poison, silence, charges) is out of scope. Before the edit, a new test drives seeded fights that reach every case at least once (sleep, stun, fear skip, wake, sleep with poison, two enemies of one name) and snapshots the view outputs: the concise line, the `TurnList` entry, `afraidSkip`, the holds. After the edit the snapshot is unchanged. If any case cannot be reached by a seeded fight, item 5 is dropped and recorded.
- Acceptance: `tests/scenes/**` and `tests/balance/**` unchanged and green; `npm run sites`; `quest --strict`.

### W7 Dead code (A12)

Each deletion only after `git grep` over `src tests scripts` and the four branches' trees shows no use: the events `interact` and `menuClose`; `AssetLoader.loadBundle`, `load`, `get`; `npcsToRemove`; the unused exports of `progression/` and `sites/` (candidates: `townOfMap`, `stageOwnsMap`, `explorationRewards`, `isMutateModule`, `siteOfMap`, `siteNumberOf`, `sortedKey`, `PlaceKey`; a used one stays); `scripts/validate-content.ts` and its npm script. The list actually deleted is recorded in section 7.

### W8 Documents

AGENTS.md: pitfall 7 states what `Game` does; the file-size list re-measured; the co-located test list corrected; a standing rule pointing at `architecture.test.ts`. README: the test section names `npm run play`. New guide `docs/agents/architecture.md` (the direction rules, how to shrink an allowlist) with its row. AGENTS.md stays under 30 KB.

## 5. Order

W0, W1, W2, W3, W4, W5, W6, W7, W8, one at a time.

## 6. Deliberately not done (reported to the user)

| Item | Why not in this pass |
|------|----------------------|
| One `BattleContext` for the five dependency bags | Member names differ (`say` / `addMessage`), so it forces body edits in C2-list files and breaks rg-art's `TraitDeps`; `peekNextAction` draws RNG through the same bag. |
| `spellEffectsLate.ts` re-split, combatant adapter, `SpellEffect` union | RNG-order risk in C2-list files; needs a draw-sequence recorder first. |
| The rest of the view's message parsing (hits, heals, poison, silence, charges) | Larger than the skip cases; same method as W6.5 once that lands. |
| One generic `Registry<T>`; an `EnemyRegistry` | `RemixWorld.ts`, `DataLoader.ts`, `Game.ts` are on the C2 list; load-timing risk. |
| `Game` fields private with getters; one field hand-off object | `Game.ts` is on the C2 list. |
| `FieldPart` list, one `FieldContext` for the Field* helpers | `loadMap`'s `setMap` calls are interleaved, take different arguments and their order is the draw order. |
| Moving `enemyChoreography`, the interlude steps, `setKnownHead`, the colossus index, `heroFrames` under `rendering/` | Each drags battle-view modules or shared module state with it, or is mid-change on three branches. |
| Empty lifecycle stubs; `validateMapData` extraction; `asGame()`; one `DIRS` | Tests call the stubs; no golden first-error test; a helper that wraps the same cast gains nothing; `progression/` edits for a constant cost a mutation-cache refill. |
| `siteStepOutcome` shared by solver and game; shared clear-tour | Reorders rule composition or shifts measured figures: behaviour questions. |
| `Menu.onChange` and the polling sites; the `ExplorationScene.step()` split; the lost-turn fields of W6.5; deleting `npm run validate` | Found not safe or not worth it during the waves: the reasons are in section 7 (W5, W6, W7). |
| ESLint / Prettier | A formatter run conflicts with every live branch. |
| The 250-line ceiling policy | A project rule; its side effects (25 files at 240-250 lines, packed lines) are reported for the user to rule on. |
| The save-migration chain (about 530 lines) | Deleting it changes behaviour for existing saves: asked of the user, who approved it (2026-12-21); done as the follow-up below. |
| Possible bugs, not fixed: FAST / SLOW write an `'agility'` buff nothing reads; `peekNextAction()` can draw RNG; `executeResistSpell` says "Party gains" for an enemy caster; `BattleTrigger.ts:119` uses `Math.random` beside an injected RNG | Fixing them changes outcomes or text. |

## 7. Results

Momus reviewed the plan twice (2026-12-21): the first draft was rejected (an unexecutable layer order, claims against the code, three silent behaviour risks, semantic merge conflicts); this revision was approved with three changes, all applied above.

### W0

- Measured: 3 runtime cycles (the 14 validators; `CharacterAtlas` / `heroSheet` / `heroFrames`; the colossus pair) and 20 edges against the direction rules (13 of rule 1, 4 of rule 5, 3 of rule 7; none of rules 2, 3, 4, 6, 8), held as 17 `KNOWN_LEAKS` entries (four files of the C2 list are keyed by file).
- `scripts/`, `vite.config.ts` and `vitest.workspace.ts` type-check clean with no edit (0 errors).
- V3 as run: `ra`, `ra-engine` and `ra-import` already conflict with mainline in 11 files (4 under `src` / `tests`), 10 commits behind it. V3 therefore compares the conflict list of `td` against that of mainline and fails on a new file; V3b ignores `tsc` errors inside the files already in conflict.

### W1

- The 14-file validator cycle is gone, including `schemaValidationItems.ts` (the one-line C2 exception merged cleanly with `rg-art`; no fallback). `object` (7 copies) and `isInt` (6) were character-identical and are one each; `fail` and `list` were left. `schemaValidation.ts` 404 -> 369 lines.

### W2

- `battle/types.ts`: 11 helpers import the leaf; the C2-list files keep the re-export. `battle/battleIds.ts`: 21 sites in 10 files (the audit's 27 counted other patterns); `SpellExecutor.ts` (C2) keeps its one literal.
- Deleted: `getCanRun`, `clearDamageEvents`, the `'animating'` UI state. `BattleStateMachine.ts` 587 -> 555, ceiling 592 -> 560.

### W3

- Moved as planned. `KNOWN_CYCLES` holds only `{CharacterAtlas, heroSheet, heroFrames}`; `KNOWN_LEAKS` 17 -> 14.
- `EnemyLayoutAi.ts`: 5 source and 13 test importers repointed (the `vi.mock` of `ColossusView.test.ts` among them); the two C2-list tests use the shim. The 28 test files that touch a moved module pass in the play and verify projects (8,392 tests).

### W4

- The declaration map: `Scene`, `AssetManifest` -> `scene.ts`; `StatBlock`, `CharacterClassData`, `ClassGrowth`, `ItemType`, `ItemData`, `ShopType`, `ShopData`, `EquipmentSlot` -> `content.ts`; `BossPhase`, `EnemyCombatStats`, `EnemyData`, `SpellType`, `SpellTargeting`, `SpellData` -> `combat.ts`; `ConditionalDialog`, `MapNPC`, `NPCCutscene`, `npcPresent`, `resolveNPCDialog` -> `npc.ts`; `MapTransition`, the encounter records, `ScriptedEncounter`, `MapData`, `MapInspectCell`, `BakedMapArt`, `TerrainType`, `VehicleType`, `VehicleSpawn`, `KeyItemGate` -> `map.ts`; `CharacterSaveData`, `SaveData` -> `save.ts`. `index.ts` 442 -> 14 lines, ceiling 40.
- `SceneName`: `SceneManager<N extends string = SceneName>` instead of a branded test name. Two source edits (`FieldSystems.ts`; `ModeSelectScene.ts`, a C2 exception of one signature, merged cleanly) and the two test files with a real `SceneManager` (`<string>`; one throwaway name on a real `Game` became `_a`).
- Arrays: `SPELL_TYPES`, `SPELL_TARGETINGS`, `SHOP_TYPES`, `TRANSITION_EFFECTS`, `VEHICLE_TYPES`. The item type and slot lists stay in `schemaValidationItems.ts` (C2). No type-level test was added: the literals are the same and the whole code base compiles against the derived unions.

### W5

- Done: `Menu.renderItems` destroys the rows it replaces (a test); `nesStyle()` replaces 26 literals in 22 files (two sites with an extra style field were left).
- Not done, with the reason found in the code: `onChange` and the conversion of the nine polling sites. Their guards (`this.phase === ...`, `!this.confirmBox`) exist because a menu can be rebuilt inside its own `update()`; proving each conversion equal costs more than the three lines it saves. `setItems` and the destroy of a rebuilt menu at the 23 sites were left with it (the rows were the per-frame leak).

### W6

- Done: `exploration/guardBattle.ts` (`GuardWatch`) and `FieldNpcActions.clear()` cancelling it (a test; the victory test existed); the three statements in `exit()`; `MapRenderer.ready?()`.
- Not done: the `step()` split. `ExplorationScene.ts` is at 588 of 590 lines, so the split needs its tail moved out behind one more dependency bag, the pattern finding A11 is about; it waits for the `FieldContext` design.
- Not done: the lost-turn fields (item 5). `formatConciseResult(messages, actorName)` and `afraidSkip` are pinned by tests that feed them message text alone; switching them means rewriting those tests' inputs, which V1 forbids. It belongs with the rest of the message parsing, in a pass that owns those tests.

### W7

- Deleted: the `interact` and `menuClose` events; `AssetLoader.loadBundle`, `load`, `get`; `npcsToRemove`; `townOfMap`, `stageOwnsMap`, `explorationRewards`, `isMutateModule`, `siteOfMap`, `siteNumberOf`, `sortedKey`, `PlaceKey`.
- Kept: `scripts/validate-content.ts` and `npm run validate` (five data templates under `assets/` and `docs/CONTENT_GUIDE.md` name it, and V5 forbids touching `assets/`; it runs through `npx tsx`, fetched on demand).

### W8

- `AGENTS.md` (the rule, the guide row, the re-measured sizes, pitfall 7, the barrel), `README.md` (the gate before the full suite), `docs/agents/architecture.md`. The audit's claim that `src/ui/__tests__` is empty was wrong; the co-located test list stands.

### Totals

- Runtime import cycles 3 -> 1 (16 -> 2 as madge counts paths); allowlisted leaks 17 -> 14; every wave green on `npm run play` (the last: 459 files, 14,796 tests passed, 5 skipped; baseline 457 / 14,760) and clean against the four live branches.

### Final acceptance (2026-12-21)

- `npm run verify` on the W8 commit: strict, mutate, reset, grind, detfull, m7, layouts, gensel and mapsel green. The `tests` check failed once on a 120 s hook timeout of `tests/data/hwBatchD.test.ts` (it shells out to a Python art tool; the browser smoke was running beside a 13 GB suite), passed alone in 79 s, and the `tests` check rerun on its own was green: 248 files, 4,797 passed, 2 skipped.
- Browser smoke on the dev server (bound to 127.0.0.1, `?mute=1`): title, party creation, `basic_battle` through a full round, `knight_field` with the field menu and the Equip screen; no console error and no page error. A first attempt against `vite preview` of `dist/` failed on YAML fetches: the build does not copy `assets/data`, so the preview is not a way to run the game.
- Not merged: `td` is nine commits on mainline, for the user to merge.

### Follow-up: the save migrations deleted (2026-12-21, the user's ruling)

An approved behaviour change, outside the pass's "no outward change" rule: `SaveManager.load` reads `SAVE_VERSION` 6
only and refuses any other version with a logged error. Deleted: `worldReset.ts`, `worldSteps.ts`,
`worldRevalidate.ts`, `retiredMaps.ts`, `renamedFlags.ts`, `scenes/save/loadRevalidate.ts`, the verifier's
`questReset.ts` / `questResetNw2.ts` and `--from-reset` / `--reset-samples`, `scripts/verify.sh`'s `reset` check,
`assets/data/pre-s1-sites.yaml`, `Game.pendingNotice`, the search's `known` option, and their nine test files.
`LoadScene` is synchronous again. The loader's own rules (charge clamp, level recompute, default boosts, saved mode
and vehicles) stay and are tested at the current version. Comments in the layout scripts that name `retiredMaps.ts` /
`worldRevalidate.ts` were left (editing a layout script changes the mutation cache's fingerprint for no gain).
