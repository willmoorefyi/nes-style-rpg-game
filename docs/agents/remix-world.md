# Remix world (pass RP)

The Remix mode's shops, chests and drops. Plan, decisions (D-RP1 to D-RP12) and result: `docs/REMIX_PLACEMENT_PLAN.md`; the gear itself: `docs/REMIX_GEAR_PLAN.md`.

## The rule

Remix is an overlay. No layout script, generated map or compiled map is edited for it, and Classic reads none of it. A change that needs a new room or a moved chest is a map pass, not this one.

## Mode

- `GameMode` is `classic` or `remix` (`src/types/remix.ts`). New Game opens `ModeSelectScene`, which sets `game.nextGameMode`; `Game.resetState` applies it. A save writes `gameMode` only when Remix; a save without it is Classic. `SaveManager.load` applies the save's mode before the party is rebuilt and puts the old mode back on failure.
- In dev: `?gamemode=remix`, or `gameMode: remix` on a debug scenario (`remix_cornelia_weapons`, `remix_temple_chest`).
- `RemixWorld` (`src/data/remix/RemixWorld.ts`) loads the five files once, and `apply(mode)` sets or clears the overlays of `ItemRegistry` and `ShopRegistry`. `MapLoader` passes each NPC of a loaded map through `RemixWorld.npc` in Remix (the chest's item and found line, an opened keeper's greeting). `RemixWorld.drops` is null in Classic.

## Data (`assets/data/remix/`)

| File | Holds | Edited |
|------|-------|--------|
| `items.yaml` | The 133 Remix records with `stage` (G1 to G8), `line` or family, `price`. | by hand |
| `access.yaml` | Who equips what: class lines, weapon families (with hit and crit), armour lines. | by hand |
| `shops.yaml` | The Remix shop records: the classic stock first, then the town's stage. | by hand |
| `treasure-rules.yaml` | The seed, the dungeon groups (maps shallow to deep) with their stage, the unique item of each group. | by hand |
| `treasure.yaml` | `chests: {CHEST_FLAG: {item}}`. | **generated**: `python3 -I assets-src/tools/remix_treasure.py` (`--check` in the tests); report under `$TF_WIP_DIR/review/remix-treasure/` |
| `drops.yaml` | `chance` and enemy to sold Remix weapon. Never a boss, never a unique. | by hand |

## Rules the tests hold (`tests/data/remixWorld.test.ts`, `tests/systems/remixWorldRuntime.test.ts`)

- Only chests that hold a consumable in Classic are candidates; a key item, a gold chest or a classic weapon or armour chest never changes. At most half the candidates of a group change.
- Each unique lies in exactly one chest, is never sold and never drops. Every Remix item can be had (a shop or a chest).
- A Remix item has `ownClass: true`: `Character.canEquip` reads the class's own id, not its copy source (52 of the 64 classes are copies).
- With the mode Classic no Remix id resolves and the four Remix-only shops are closed.

## Adding things

- A new Remix item: its row in `items.yaml` (with a price), its family or line in `access.yaml` if new, a shop row or a `unique` row, then re-run `remix_treasure.py`.
- Moving a unique: its row in `treasure-rules.yaml`, then re-run the generator. Never edit `treasure.yaml`.
- A new group or site: a `groups` row with its maps in walk order.

## Not built (plan section 9)

New shop rooms for the kinds that want one, the item traits, the Remix combat rules, Remix kits and the verifier's Remix run.
