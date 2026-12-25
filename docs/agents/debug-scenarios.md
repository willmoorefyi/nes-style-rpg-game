# Debug menu and battle scenarios

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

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
- `id_*` (ID): `id_item_menu` (the field Item menu at the Cornelia inn with weapons of both art styles, armour and potions in the bag: the item card). The shop's card is seen from `r_shops`.
- `remix_back_attack`, `remix_surrounded`, `remix_surrounded_nine`, `remix_back_moves`, `remix_surrounded_moves` (ruling R5; the `_moves` pair has a chakram, a harpoon move, FIR2 and a hero with status icons, for captures): a Remix battle scenario may set `formation: back | surrounded | flank` (the battle opens in that formation instead of the roll's; an unknown one is logged and dropped).
- `remix_fir2_five`, `remix_fir2_surrounded` (the FIR2 report of 2026-12-24): one black mage, so the only menu is its own (Down, confirm, confirm, confirm casts FIR2), against three ogres and two wolves; FIR2 kills the wolves, which get their flames like the ogres (the presenter takes an action's targets from who the screen shows alive, `shownAlive` in `remixStage.ts`, pinned by `tests/scenes/battle/remix/remixStageTargets.test.ts`). A dev server started inside a worker's sandbox does not see later edits to source files: restart it before a capture of changed code.
- `remix_matoya_brew` (the ruling of 2026-12-24): Matoya's cave after the herb, facing her, with 7 Potions and 3,200 G: confirm talks, her three lines, then the brew's question (Up, confirm buys a bottle; the question returns with the count of battles).
- `pt3_*` (PT3): `pt3_prince_asleep` / `pt3_prince_awake` (the Elfheim chamber, on the talk cell facing the bed). A field scenario may set `facing: up | down | left | right` (the hero's facing at the start; default down).

### Key Files

| File | Purpose |
|------|---------|
| `assets/data/debug-scenarios.yaml` | Scenario definitions |
| `src/systems/DebugScenarioLoader.ts` | Loads YAML, builds party, triggers battle |
| `src/scenes/TitleScene.ts` | Debug menu item (dev mode only) |
| `src/scenes/debugMenu/DebugMenuScene.ts`, `debugMenuModel.ts` | The debug menu: the sandbox and every scenario to pick from |
