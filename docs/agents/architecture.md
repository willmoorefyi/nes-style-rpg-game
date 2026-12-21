# Architecture: where a module goes, the import rules, the structure guard

> Written by pass TD (2026-12-21, `docs/TECH_DEBT_PLAN.md`). The index is `AGENTS.md` "Topic guides".

### Architecture (pass TD)

**The direction rules.** `tests/data/architecture.test.ts` scans the runtime imports of `src/` (type-only imports and `import()` do not count) and fails on an import against these rules, on a runtime import cycle, and on Node or verifier code in the game:

| # | Rule | Why |
|---|------|-----|
| 1 | Only `scenes/` and `main.ts` import `scenes/` | Scenes are the top layer; a system or a renderer that needs a scene's table has the table in the wrong place |
| 2 | `battle/` imports no `rendering/`, `ui/`, `scenes/`, no `pixi.js` | The battle engine runs headless (the balance tests, the sims) |
| 3 | `types/` has runtime imports only of `types/` | Type files are leaves |
| 4 | `ui/` imports no `scenes/`, `rendering/` | Widgets are reusable by any scene |
| 5 | `core/` imports no `scenes/`, `rendering/`; and no `systems/`, `ui/`, `entities/`, `data/` except from `core/Game.ts` | `Game.ts` is the composition root; the rest of `core/` is the engine |
| 6 | `data/` imports no `entities/`, `rendering/`, `ui/` | Registries hold records, not objects |
| 7 | `entities/` imports no `rendering/`, `ui/` | (two view objects are allowlisted: `PlayerController`, `NPC`) |
| 8 | Nothing outside `progression/`, `sites/` imports `node:*`, `esbuild`, `progression/` or `sites/` | The verifier and the site solver are tools; they must not reach the browser bundle |

`entities/`, `systems/` and `rendering/` import each other today; no rule orders them.

**The allowlists** (`tests/data/architectureAllow.ts`) hold the state measured when the pass began, each entry with its reason: `KNOWN_CYCLES` (member sets of a cycle) and `KNOWN_LEAKS` (`from -> to`, or `from -> *` for a file a live branch is changing). They only shrink: an entry that matches nothing fails the test, so remove it in the change that fixes the leak. Do not add an entry to make a new import pass; move the shared piece down instead (below). A new entry needs the user's agreement.

**Fixing a leak: move the shared piece to a leaf.** The patterns the pass used:

- A constant or a pure helper that a rule and its validator both read goes to a leaf both may import: `core/limits.ts` (`MAX_FORMATION`, the crack and gust limits), `core/validationPrimitives.ts` (`ValidationError`, the `assert*` helpers, `object`, `isInt`).
- Types that helpers imported from the class that uses them go to a `types.ts` beside it: `battle/types.ts` (`EnemyInstance`, `DamageEvent`, `QueuedAction`).
- Two modules that import each other for one function: the function goes to a third file (`colossus/colossusSpec.ts`).
- When a file moves and live branches or many tests still import the old path, the old path keeps a one-line re-export (`scenes/battle/EnemyLayoutAi.ts`); new code imports the new path. A `vi.mock` must name the real module, never the re-export.

**Where things go.**

- A shared type: its domain file under `src/types/` (`scene.ts`, `content.ts`, `combat.ts`, `npc.ts`, `map.ts`, `save.ts`, `quest.ts`, ...). `types/index.ts` only re-exports. A union that a validator also lists is derived from one `as const` array beside it (`SPELL_TYPES`, `SHOP_TYPES`, `TRANSITION_EFFECTS`, `VEHICLE_TYPES`, `FIELD_MODES`), in the order the validator's message prints.
- A scene name: `SCENE_NAMES` in `types/scene.ts`. `SceneManager` takes `SceneName`, so a misspelt name fails to compile; a temporary scene's name starts with `_`. A test with throwaway names builds a `SceneManager<string>`.
- A battle combatant id: `partyId` / `enemyId` / `isPartyId` / `isEnemyId` of `battle/battleIds.ts`, never a template literal.
- The standard text style: `nesStyle(fill?)` of `ui/NESFont.ts` (a fresh object each call).
- A display object a component replaces is destroyed, not only removed (`Menu.renderItems`).
- A listener added for one event keeps a handle its owner can cancel (`exploration/guardBattle.ts`).

**Checking a refactor against live branches.** `git merge-tree --write-tree <branch> <other>` shows textual conflicts only. A branch can add a new importer of a symbol the refactor moved, or a new import against the rules, and still merge cleanly; check the merged tree (`npx tsc --noEmit`, `npx vitest run tests/data/architecture.test.ts`) in a scratch worktree before merging either side.
