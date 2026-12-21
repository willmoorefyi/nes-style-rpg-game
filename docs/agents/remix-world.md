# Remix world (passes RP, RP2)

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
| `items.yaml` | The 143 Remix records: `stage` (G1 to G8), `family` or `line`, `price`, a weapon's own `hit` and `crit`; optional `weight`, `resist`, `plural`, `article`, `pending`. | by hand |
| `access.yaml` | Who equips what, classic gear included: class lines, weapon families, armour lines, `classic` (a classic armour piece's line), `unarmed`, `retune`. | by hand |
| `shops.yaml` | The Remix shop records: the classic stock in its order, then the town's stage. | by hand |
| `treasure-rules.yaml` | The seed, the dungeon groups (maps shallow to deep) with their stage, `unique` and `fixed` (item -> group and chest flag), `keep`. | by hand |
| `treasure.yaml` | `chests: {CHEST_FLAG: {item}}` and `unique: [ids]`. | **generated**: `python3 -I assets-src/tools/remix_treasure.py` (`--check` in the tests, `--propose` for a new row's chest); report under `$TF_WIP_DIR/review/remix-treasure/` |
| `drops.yaml` | `chance` and monster -> a sold piece of its stage or the one below. Never a boss, a unique or a pending piece. | by hand (the stage rule is in its header and in the test) |

## Rules the tests hold (`tests/data/remixWorld.test.ts`, `tests/systems/remixWorldRuntime.test.ts`, `tests/data/remixIsolation.test.ts`)

- **Equip.** In Remix every weapon and armour piece has `ownClass: true` and `Character.canEquip` reads the class's own id (52 of the 64 classes are copies). A Remix record follows its family or line; a classic weapon its `family`; a classic armour piece its `classic` row. A classic piece no base class holds in Classic is promoted-only. Only the `unarmed` lines (monk, jester) keep the unarmed rule: `ClassRegistry`'s overlay hands the other monk copies a record with `unarmedMartial: false`.
- **Class records are read after the mode is applied.** The mode select applies it before party creation opens; a save load before the party is rebuilt. `getClass`, `getAll` and `getAllClasses` all go through the overlay.
- **Chests.** A chest changes only if it held a consumable; a unique may take a gold chest. Beyond the authored rows only chests of a consumable a shop sells change, at most half of a group's (one at least). Never a gear or key chest, a guarded or `showIf` chest, or a chest whose classic item an NPC of its map names.
- **Uniques.** Each in the chest its rule names, on the deeper half of its dungeon where that half has a usable chest; never sold or dropped; not in the sell list; "the" in its pickup line.
- **Pending.** A record with `pending` (an off-hand piece with no stat) is in no shop, chest or drop. Every other item is sold or unique.
- **Classic.** With the mode Classic no Remix id resolves, a classic item and class are the classic objects, the four Remix-only shops are closed. A new classic file that imports a Remix module must be listed in `remixIsolation.test.ts`.

## Adding things

- A new Remix item: its row in `items.yaml` (price; a weapon's `hit` and `crit` by the rule of the placement plan 3.3), its family or line in `access.yaml` if new, a shop row or a `unique` row, a drop row if a monster of its stage is free, then re-run `remix_treasure.py`.
- A unique or fixed piece: its row in `treasure-rules.yaml` without `chest`, `--propose`, check the floor, write the flag in, re-run. Never edit `treasure.yaml`.
- A new group or site: a `groups` row with its maps in walk order.
- A name that is a plural or a mass noun: `plural` (and `article: ''`) on the record.

## Not built (placement plan section 9)

The Remix engine (five heroes, enemy multipliers), item traits and the pending off-hand pieces, the barbarian's penalties, new items for the stalled families, the Cat Claw retune, a mark in the shop list, new shop rooms. The review that led to pass RP2: `docs/REMIX_PLACEMENT_REVIEW.md`.

## Pass RP3: the top end (2026-12-21)

Plan, review and measured result: `docs/REMIX_PLACEMENT_PLAN.md` section 13.

- **Weapon profiles (G7, G8).** Heavy (axe, hammer, great sword, flail, crossbow, musket: high attack, hit 0 to 10, one hit fewer), balanced (sword, polearm, mace, staff, orb), flurry (spear, chakram, claw, whip: low attack, hit 50 to 70, one hit more), precise (katana, rapier, knife, kusarigama, pistol, scythe, bow: crit 45 to 120 of 200). `tests/data/remixProfiles.test.ts` holds the shape against the stage's lance; the numbers themselves are guardrails. One hit is about 32 hit: a precise piece must not also gain a hit.
- **Classic pieces in Remix** are changed only through `access.yaml` `retune` (`attack`, `defense`, `hit`, `crit`, optional `description`); `retuned()` in `remixAccess.ts` rewrites `ATK n[, hit +n]` and `DEF n` in the help line. Now: Masamune 50 / 50 / 100, Katana, Light Axe, Thor's Hammer, the Giant Sword, and the four armlets (12 / 16 / 22 / 22).
- **The Labrys** (G8 unique axe, 85 / 0 / 10) holds the Tusk Barrens gold chest; the Ogrekiller is G7, sold at Onrac and Gaia, with no dropper.
- **Armour tops.** Studded Leather (G4), Mystic Robe (G5), Wyvern Leather (G7) are sold; the uniques Drakescale Jerkin, Robe of Stars, Behemoth Hide, Skyfarer's Greatcoat, Starsteel Hauberk and Crystal Plate lie in Cairnmoor, the Windworks, the Star Vaults and Castle Nocturne. 28 uniques, 83 changed chests. The optional G8 sites have no free deep chest left: a further unique needs a new group or a shallow chest (as the Drakescale Jerkin, exempt by name in `remixWorld.test.ts`).
- **Art.** Card sheets `rw20` (Labrys) and `ri7` (the nine armour pieces), battle shape sheet `w26` (Labrys, the Ogrekiller's length, grip and scale), all drawn by ChatGPT from the usual packs.
