# Remix placement plan: where the Remix gear is sold, found and dropped (pass RP)

Status: plan, 2026-12-21; Momus: approve with fixes, applied (section 10). Follows `docs/REMIX_GEAR_PLAN.md` (pass RG: the 133 Remix items, their gear stages, written G1 to G8 here (the `stage` field of `remix/items.yaml`; `quest.yaml` has its own S0 to S31), their card pictures and battle shapes). This pass puts those items into the world for Remix mode and adds the smallest mode switch that lets the game start in Remix. The Remix battle engine (ATB, abilities; `docs/REMIX_MODE_PLAN.md`) is not part of it: a Remix game here plays the classic rules in a world with Remix shops, chests and drops.

Scope rule (user, 2026-12-20): **no map interior changes**. No layout script, generated map or compiled map is edited. Everything is an overlay read only in Remix mode; Classic mode stays byte-for-byte what it is (the classic tests pass; two were edited for what the pass changes on purpose: `TitleScene.test.ts`, New Game now opens the mode select, and `rangedChoreography.test.ts`, the Javelin now has a price).

## 1. Decisions and calls

"User" rows are rulings; "call" rows are mine, logged for the user's eye.

| # | Decision | By |
|---|----------|----|
| D-RP1 | Remix treasure is an overlay keyed by `chestFlag` (unique across all maps, `crossFileValidation.test.ts`): a chest keeps its place, its sprite, its flag and its guard; only what is inside changes. | user (no interior changes) |
| D-RP2 | Only chests that hold a **consumable** in Classic are candidates. Gold chests, the classic gear chests (FF1's own uniques: Masamune, the Defender, ...), the two key chests (`CHEST_ELF_T_TNT`, `CHEST_WND_D2_ADAMANT`), the guarded chest and the two `showIf` chests are never changed. | call |
| D-RP3 | A **dungeon** is a group named in the rules file (a main dungeon's floors, a side site's maps, a town's houses and castle). Of the candidate chests a group has left after its uniques, at most half (rounded down) are replaced, cheapest consumables first, so its potion and tent supply is thinner, never gone. Unique treasures are exempt from the cap and do not count toward it. | call |
| D-RP4 | **Unique treasures** (30): every G8 item (22) and every special-family weapon of G6 and G7 (kusarigama, scythe, pistol, orb: 8). Each sits in exactly one chest, in a dungeon named by hand (section 4.2), and is sold by no shop and dropped by no monster. | call (D-RG6 and D-RG7: specials are late and rare) |
| D-RP5 | Every other Remix item (103) is **sold** in the town of its stage (section 5) and, where the cap leaves room, also lies once in a chest of its stage's dungeons (a free copy). | call |
| D-RP6 | No new shop interiors. The four keepers Classic leaves closed (`dwarf_item`, `melmond_item`, `onrac_weapon`, `onrac_armor`) open in Remix. Kinds that deserve their own shop later (map work, not this pass): section 5.3. | call |
| D-RP7 | **Drops**: each sold Remix weapon (52) has one monster that carries it, with a 1 in 32 chance per battle in which that monster kind was defeated; at most one drop per battle; bosses and form records drop nothing; a full bag loses the drop. Armour and uniques never drop. | call (user: "rare") |
| D-RP8 | The mode is `gameMode: 'classic' \| 'remix'`, chosen at New Game, stored in the save (absent: classic), kept by a battle retry. `?gamemode=remix` sets it for debug scenarios. Named `gameMode`, not `mode` as `REMIX_MODE_PLAN.md` 3.1 has it: `SaveData.mode` and `DebugScenario.mode` already exist with other meanings. | call |
| D-RP9 | Remix items become real items in Remix mode: price, who may equip, hit and crit are filled in (section 3). Their traits ("Resists lightning", song strength, ammunition effects), the two-hand and off-hand rules and the barbarian's penalties are **not** wired: they belong to the Remix engine. Until then a Remix item is its attack or defence number. | call |
| D-RP11 | The late optional sites (the Windworks, the Star Vaults, Castle Nocturne, the Tusk Barrens, Cairnmoor's lower floors) are `sites.yaml` band B7, open from the Sea Shrine on (gear stage G7), and they hold 12 of the G8 uniques. That is meant: an optional site with its own boss is where a top weapon can be won early. | call |
| D-RP12 | A Remix item is equipped by the classes its record names, by their own ids (`ownClass`), not through the copy rule of pass EQ (a copy class equips as its classic source), which would hand a sword to every copy of the warrior. | call (Momus 1) |
| D-RP10 | Prices are starting values from one formula (section 3.2), a balance guardrail to re-baseline, not a pin. | call |

## 2. The mode switch (RP0)

| Piece | Change |
|-------|--------|
| `src/types/remix.ts` (new) | `GameMode`, `SaveDataRemixFields { gameMode?: GameMode }`; `SaveDataQuestFields` (`src/types/quest.ts`) extends it, so `src/types/index.ts` (at its ceiling) is not touched. The overlay record types live here too. |
| `src/core/Game.ts` | `gameMode` (getter), `nextGameMode` (what the next New Game starts as; default classic, or `?gamemode=` in a dev build). `resetState` takes `nextGameMode`; `restoreState` takes the save's (absent: classic). `restoreState` with no mode keeps the current one (a battle retry, as with boosts). Both call `RemixWorld.apply(mode)`. `resetState` consumes `nextGameMode` (back to the default), so a debug scenario after a Remix New Game is not Remix by accident. `init` awaits `RemixWorld.load()` once (the five overlay files: items, access, shops, treasure, drops; a failure is logged and Remix is then refused at mode select, never half-applied). |
| `src/systems/SaveManager.ts`, `src/scenes/SaveScene.ts`, `LoadScene.ts` | write and read `gameMode` (`SaveField`, `LoadedSave`; the pattern of `boosts`). `load` applies the save's mode **before** it rebuilds the party: `Character.fromJSON` drops equipment ids `ItemRegistry` does not know, so a Remix save read with the classic registry would lose its Remix gear. A failed load puts the previous mode back. `BattleRetry.ts` is not touched (no mode in the snapshot: the retry keeps the current one). |
| `src/entities/Character.ts`, `src/ui/itemDetail/itemDetailLines.ts`, `src/types/index.ts` | D-RP12: `ItemData extends RemixItemFields` (same line count); `canEquip` matches an `ownClass` item on the class's own id; the item card's class line lists every class for such an item, not only the twelve classic ones. `assets/data/item-detail.yaml` gains the labels of the 13 new families. |
| `src/scenes/ModeSelectScene.ts` (new, lazy `modeSelect`) | New Game opens it: Classic or Remix, two lines each; sets `game.nextGameMode`, then `partyCreation`. `PartyCreationScene` (at 250 lines) is not touched: its `resetState()` call picks the mode up. |
| `src/scenes/TitleScene.ts`, `src/main.ts` | New Game switches to `modeSelect`; registration. |
| `src/data/remix/RemixWorld.ts` (new) | Loads and validates the overlays; `apply(mode)` installs or clears them: `ItemRegistry.setOverlay` (read by `getItem` and `getAllByType`: the Equip screen lists through the second; cleared by `reset`), `ShopRegistry.setOverlay`, `MapLoader.chestOverlay`, the drop table. Sync, idempotent. |

`RemixGear` (the pass RG preview loader behind `&weapon=`) stays as it is; in Remix mode the same ids resolve through `ItemRegistry` first.

## 3. The Remix item records (RP1)

`assets/data/remix/items.yaml` has `id, name, type, stage, family | slot + line, stats, trait`. Missing for a real item: `price`, `usableBy`, `hit`, `crit`, and `stats` on the 17 off-hand pieces with no number (the validator wants an object: `RemixWorld` fills `{}`, as `RemixGear` does).

### 3.1 Who may equip: `assets/data/remix/access.yaml` (new)

Data, from `REMIX_GEAR_PLAN.md` section 2 (weapons) and 6.3 (armour):

- `lines`: the 32 lines, each `[base class id, promoted class id]` as in `classes.yaml`.
- `families.<family>`: `lines` (primary and secondary users), `promoted` (lines whose promoted class only may use it), `hit`, `crit` for the new records (table below; a classic family's are its plain shop weapon's).
- `armour.<line>`: `lines`, `promoted`; `all: true` for armlets, caps, gloves and rings.
- The barbarian line is in every weapon family (D-RG10); the jester line in none.

Hit and crit per family (starting values, a balance guardrail):

| Family | hit | crit | After | Family | hit | crit | After |
|--------|-----|------|-------|--------|-----|------|-------|
| sword | 10 | 5 | Short Sword | spear | 10 | 5 | sword |
| great sword | 5 | 8 | | polearm | 5 | 8 | great sword |
| katana | 15 | 15 | | bow | 15 | 5 | |
| rapier | 5 | 4 | Rapier | crossbow | 10 | 8 | |
| knife | 10 | 5 | Small Knife | musket | 5 | 10 | |
| axe | 5 | 3 | Hand Axe | whip | 10 | 3 | |
| hammer | 0 | 1 | Hammer | mace | 5 | 3 | axe |
| staff | 0 | 1 | Staff | chakram | 15 | 5 | |
| claw | 10 | 5 | | flail | 0 | 5 | |
| kusarigama | 10 | 8 | | scythe | 5 | 12 | |
| pistol | 10 | 10 | | orb | 20 | 1 | |

`RemixWorld` derives each record's `usableBy` (own class ids, `ownClass: true`) from it. A test checks the file against the two plan tables (every line, family and armour line present; every class id exists).

### 3.2 Prices

Written once into `items.yaml` by a script, then data. `price = round to 2 significant figures of k(stage) x stat`, a flat value for an accessory with no stat:

| Stage | G1 | G2 | G3 | G4 | G5 | G6 | G7 | G8 |
|-------|----|----|----|----|----|----|----|----|
| weapon, per attack point | 5 | 15 | 30 | 70 | 200 | 350 | 500 | 1000 |
| armour, per defence point | 15 | 40 | 60 | 100 | 300 | 600 | 800 | 1500 |
| accessory with no stat | 50 | 150 | 400 | 1000 | 3000 | 6000 | 10000 | |

Check against Classic: the Javelin 45 G beside the Rapier's 10 and the Hammer's 10 at Cornelia (dearer: the new weapons are priced on one scale, the classic five keep NES prices); the Halberd 1500 G beside Melmond's Long Sword 1500; the Mythril Spear 4600 beside Crescent's Mythril Sword 4000. A unique's price only sets its sale value (half).

## 4. Treasure (RP2)

### 4.1 How a Remix treasure layout is made

Three files, one generator, no map edits:

| File | Role |
|------|------|
| `assets/data/remix/treasure-rules.yaml` (authored) | `groups`: the dungeons: `id`, gear `stage`, `maps` (explicit map ids, shallowest first, deepest last; a side site is one group named by its `sites.yaml` id). `unique`: item id -> group id, section 4.2. `keep`: chest flags never changed beyond D-RP2's classes (none today). `seed`. |
| `assets-src/tools/remix_treasure.py` (new) | Reads the rules, `remix/items.yaml`, `items.yaml` and the compiled maps; writes `treasure.yaml` and a report; `--check` fails if the file on disk differs. Deterministic (sha256 of seed, item, chest; no hash order). |
| `assets/data/remix/treasure.yaml` (generated, tracked) | `chests: { <chestFlag>: { item: <id> } }`, only the changed chests, with a `# map, classic item` comment per row. |

Runtime: `MapLoader.loadMap` (the one place the field loads a map, `MapLoader.ts:74`) maps each NPC with a `chestFlag` through `MapLoader.chestOverlay` when one is set: `chestItem` becomes the overlay's item and `dialog` becomes `[foundText(item)]` (the rule `chestText.test.ts` pins for Classic). Everything downstream (`fieldRulesNpc`, `FieldNpcActions`, the bag limit, the opened-chest flag) is unchanged. The other map readers (the verifier, travel, the bestiary, the load preview) read the classic file: the quest verifier and the travel measurements are not affected, and since no key chest and no gold chest changes they stay true of Remix.

Gear stage -> maps (`stages`; the join of `quest.yaml`'s stage maps and `sites.yaml`'s bands):

| Stage | Main quest and towns | Side sites |
|-------|----------------------|------------|
| G1 | `cornelia-*`, `temple-of-fiends` | `a1-*` (cs01 to cs04) |
| G2 | `pravoka-*`, `matoya-cave` | |
| G3 | `marsh-cave-*`, `western-keep-*`, `elfheim-vault` | `elf-*` (cs05 to cs08) |
| G4 | `dwarf-hall`, `cavern-earth-*`, `giant-tunnel`, `melmond-*` | `ert-*` (cs09 to cs11, cs28) |
| G5 | `crescent-*`, `gurgu-*`, `ice-cavern-*` | `fir-*` (cs12 to cs15) |
| G6 | `citadel-*` | `ord-*` (cs16 to cs18) |
| G7 | `onrac-*`, `gaia-*`, `waterfall-cave`, `sea-shrine-*`, `mirage-*` | `wat-*` (cs19 to cs21, cs26) |
| G8 | `sky-castle-*`, `past-*` | `wnd-*` (cs22 to cs25, cs27) |

The generator's rule:

1. Candidates: chests of a group's maps whose classic item is a consumable, without `guard` or `showIf`, not in `keep` (254 today). A map in no group is never changed.
2. Uniques first, in the rules file's order. Each takes a free candidate chest on the **deepest map of its group that still has one** (the group's `maps` order; when that map's candidates are used up, the next shallower), the seeded pick among that map's free candidates. A group with fewer candidates than uniques fails the build.
3. Then, per stage, the stage's other items (weapons before armour, then seeded order) are dealt one chest each across the stage's groups in turn (rules order), each group giving up at most half of the candidates its uniques left (D-RP3): cheapest classic consumable first, ties by the seeded order of the chest flag. An item of a stage with no room left is shop-only; the report lists them. Expected room (half caps): G1 8 chests for 20 items, G2 2 for 6, G6 1 for 4 sold pieces; the big dungeons of G3 to G5, G7 and G8 take most of their stage. Every item is sold or unique, so none is lost.
4. The report (`$TF_WIP_DIR/review/remix-treasure/report.md`): every changed chest by dungeon, what each dungeon keeps, and the shop-only items.

### 4.2 Where the unique treasures are

| Item | Family | Dungeon |
|------|--------|---------|
| Kusarigama | kusarigama | the Citadel of Trials |
| Crystal Orb | orb | the Citadel of Trials |
| Harvest Sickle | scythe | the Roc's Eyrie |
| Flintlock | pistol | the Stormspire |
| Shadow Chain | kusarigama | the Sea Shrine |
| Chrono Orb | orb | the Mirage Tower |
| Reaper's Scythe | scythe | Hrimfell |
| Duelling Pistol | pistol | the Drowned Galleon |
| Gungnir, Seraph's Mace, Rising Sun, Kaiser Knuckles, Prism Raiment | spear, mace, chakram, claw, costume | the Sky Castle |
| Ragnarok, Titan's Maul, Judgement Staff, Orochi, Tempest Hakama | great sword, hammer, staff, kusarigama, garb | the Temple of Fiends in the past |
| Holy Lance, Gravity Pistol, Palantir | polearm, pistol, orb | the Star Vaults |
| Gastraphetes, Long Rifle | crossbow, musket | the Windworks |
| Skullbreaker, Joyeuse, Assassin's Dagger | flail, rapier, knife | Castle Nocturne |
| Dragon Whisker, Ogrekiller | whip, axe | the Tusk Barrens |
| Artemis Bow, Soul Scythe | bow, scythe | Cairnmoor |

Group ids: the Citadel `citadel`, the Sea Shrine `sea-shrine`, the Mirage Tower `mirage`, the Sky Castle `sky-castle`, the past temple `past-temple` (with `past-chaos` as its deepest map), and the side sites by site id (cs17, cs16, cs26, cs19, cs24, cs23, cs25, cs27, cs22).

So the four special families open at the class change (two in the Citadel itself, two in the optional sites round it), every optional late site ends in a named weapon, and the two last main dungeons hold five each. The exact chest of each is the generator's (rule 2) and is listed in `treasure.yaml` and the report.

## 5. Shops (RP3)

`assets/data/remix/shops.yaml`: the file exists from pass RG with the Cornelia weapon record; this pass completes it. A record replaces the classic shop of the same id in Remix (`ShopRegistry.getShop` looks in the overlay first); a shop with no record is the classic one. Magic shops and inns are not touched. Inventories keep the classic stock first, in its order, then the Remix stock by family.

### 5.1 What goes where

- **Weapon shops** sell the Remix weapons of the town's stage. **Armour shops** sell what is worn: body pieces, helmets, hand pieces, cloaks and fans. **Item shops** sell the craft goods carried in the off hand: instruments, tomes, kits and ammunition.
- An item is sold from its own stage's town onward only where listed; nothing is sold before its stage.

| Town | Stage | Weapon shop | Armour shop | Item shop |
|------|-------|-------------|-------------|-----------|
| Cornelia | G1 | the 11 G1 weapons | Motley, Wolf Pelt, Oilskin Coat, Training Gi, Pointed Hat, Headband, Leather Bracers, Paper Fan | Mandolin |
| Pravoka | G2 | Threshing Flail, Iron Knuckles | Traveller's Cloak, Leather Cowl | Primer, Tool Roll |
| Elfheim | G3 | the 8 G3 weapons | Silk Raiment, Bear Hide, Duster, Elven Cloak | Barbed Arrows, Fine Powder |
| Dwarf hall (`dwarf_item`, opens) | G4 | a forge: War Hammer, Morning Star, Arbalest, and the earlier guns and crossbows (Matchlock, Arquebus, Light Crossbow) | | Silver Bolts, Fine Powder, Tool Roll |
| Melmond | G4 | the 6 G4 weapons | Buff Coat, Shinobi Garb, Tricorne, Archer's Bracers, Silk Fan | (`melmond_item`, opens) Potion, Antidote, Tent, Silver Bolts |
| Crescent Lake | G5 | the 13 G5 weapons | the 3 G5 body pieces, Plague Mask, Silver Tiara, Mythril Bracers, Ember Ring, Rime Ring | Silver Harp, Grimoire, Mythril Tools, Flame Arrows |
| Onrac | G6, G7 | (`onrac_weapon`, opens) the G7 weapons that are not unique (12) | (`onrac_armor`, opens) Master's Gi, Shinobi Mask, Storm Ring, Mirage Veil, Dragonhide, Admiral's Coat, War Fan, Sage's Hat, Diadem | Mythril Shot, Siren's Lyre, Lufenian Codex, Master's Kit, Witchfire Bolts |
| Gaia | G7 | the same 12 G7 weapons | the same G6 and G7 pieces | the same craft goods |
| Lufenia | | no shop (its relics are the Mirage Tower's and the Sky Castle's treasure) | | |

The dwarf keeper's one shop record sells the forge's weapons and its craft goods together (one keeper, one list; `ShopScene` does not read a shop's `type`).

The four keepers of the closed shops say in Classic that the shop is shut ("Store's shut...", "The shelves are bare..."). A Remix shop record may carry `greeting` (dialog lines); the `MapLoader` overlay of section 4.1 gives it to the NPC whose `shopId` is that shop. The four opened shops each have one.

### 5.2 Not sold

The 30 unique treasures (section 4.2). The classic found-only gear stays found-only.

### 5.3 Kinds that want their own shop later (needs a keeper and a room or a stall: map work, a later pass)

| Shop | Would sell | Where it would stand |
|------|-----------|----------------------|
| Gunsmith and fletcher | muskets, crossbows, pistols, bows, ammunition | Pravoka (the port), Crescent Lake |
| Music and book seller | instruments, tomes | Elfheim, Crescent Lake |
| Relic seller | orbs, late tomes | Lufenia |
| Outfitter | costumes, fans, cloaks, hats | Pravoka, Gaia |

Until then section 5.1 covers them through the existing counters.

## 6. Monster drops (RP4)

`assets/data/remix/drops.yaml`: `chance: 32` and `drops: { <enemy id>: <item id> }`, 52 rows (every sold Remix weapon once), the monster chosen by theme and by the stage where it is met (a pirate carries a Matchlock, a sahagin a Javelin, a lizard man a Pilum, an ogre a Cudgel, ...). The full table is the data file; the test of section 8 checks its rules.

Engine: `src/systems/remixDrops.ts` (new, pure): `rollDrop(enemyIds, table, rng)` -> item id or null: the distinct kinds of the formation in order, one roll each of `1 / chance`, the first success wins. `BattleTrigger` remembers the enemy ids of the battle it started (every kind in the formation; a victory means all were defeated) and, on a victory with a table installed, rolls with an RNG given to its constructor (default `Math.random`, as its encounter code uses today; a test passes `() => 0`), adds the item if the bag can take it and queues the field line `Found <item>!` (`foundText`) with the level-up lines. Classic mode never calls it (no table).

## 7. Steps

| Step | Work | Done when |
|------|------|-----------|
| RP0 | The mode switch (section 2). | A new game started as Remix saves, loads and retries as Remix; a save without the field loads as Classic; `?gamemode=remix&scenario=...` runs a scenario in Remix. |
| RP1 | `access.yaml`, prices, `RemixWorld` item install. | In Remix every Remix item resolves in `ItemRegistry` with a price and a non-empty `usableBy` (the jester-only exception: none); in Classic none resolves. |
| RP2 | Rules, generator, `treasure.yaml`, the `MapLoader` hook. | `remix_treasure.py --check` passes; in Remix the named chest gives the unique; in Classic the same chest gives its consumable. |
| RP3 | `shops.yaml`, the `ShopRegistry` overlay. | In Remix the Cornelia weapon shop lists 16 weapons and the four closed shops open; in Classic `ff1Shops.test.ts` passes unmodified. |
| RP4 | `drops.yaml`, `remixDrops.ts`, the `BattleTrigger` hook. | Unit tests of the roll; a forced roll in a Remix debug battle puts the item in the bag and shows the line. |
| RP5 | Tests (section 8), `docs/agents/` guide `remix-world.md` with an `AGENTS.md` row, the browser check. | `npm run play` and the new tests pass; `tests/systems/remixWorldRuntime.test.ts` starts a Remix game through `Game` state, reads the Cornelia weapon shop (16 weapons, the Bronze Sword among them) and loads a map through `MapLoader` whose overlay chest gives its Remix item with its `foundText` line; and, by hand, a headless browser run (captures under `$TF_WIP_DIR/review/remix-world/`) of the mode select, the Cornelia counter and one chest. |

## 8. Tests

`tests/data/remixWorld.test.ts` (play tier, reads the files):

- Every id in `shops.yaml`, `treasure.yaml`, `drops.yaml` and the rules exists (items in `items.yaml` or `remix/items.yaml`; shop ids in `shops.yaml`; chest flags in the compiled maps; enemies in `enemies.yaml`).
- Treasure: only consumable chests change; no gold, key, guarded or `showIf` chest; no dungeon loses more than half its consumable chests except to a unique; every unique is in exactly one chest, in its named dungeon, and in no shop and no drop row.
- Obtainability: every Remix item is sold, in a chest, or both.
- Shops: no item is sold in a town of an earlier stage than its own; every overlay keeps the classic stock of its shop first, in order; magic shops and inns have no record.
- Drops: 52 rows, each a sold Remix weapon, each weapon once; no boss (a record with `bossPhases`, `formOf` or `baseEnemy`, or named as a `boss` in `quest.yaml` or `sites.yaml`); every dropper is in at least one encounter table (a map's or the world's zones). Which monster carries what is authored by eye (theme and where it is met), not pinned.
- Access: `access.yaml` covers every family and armour line used; every class id exists; derived `usableBy` matches the plan tables for six spot rows.
- `remix_treasure.py --check` (the generator's output is the tracked file).

As built, the runtime tests are one file, `tests/systems/remixWorldRuntime.test.ts` (9 tests): isolation (with the mode classic no Remix id resolves, the four closed shops are closed and a candidate chest holds its consumable; the same after `apply('remix')` then `apply('classic')`), the Remix shops, the chests through `RemixWorld.npc`, the own-class equip rule, the item card's class line, the save round trip and the default, the drop roll (order, one per battle, never without a table) and a `BattleTrigger` victory drop. `tests/scenes/ModeSelectScene.test.ts` (4 tests) covers the scene's two choices.

## 9. Not in this pass

- The Remix battle engine, item traits, two-hand and off-hand rules, the barbarian's penalties, ammunition (D-RP9).
- Retuning classic items for Remix (new families for classic classes, D-RG11, apply to the new items only: a warrior can buy a mace, and still uses every classic sword).
- New shop rooms and keepers (5.3).
- Remix-specific gold chests, monster-in-a-box chests and a Remix kit / curve model (the progression verifier's kits stay Classic's).

## 10. Review

Momus, 2026-12-21: approve with fixes. Applied: the own-class equip rule and the card's class line (D-RP12); the mode applied before a save's party is rebuilt, and kept by a retry; the overlay behind `getAllByType`; `stats: {}` for the 17 pieces with no number; greetings for the four opened keepers; the counts (52 sold weapons, 254 candidates, five files); dungeons as explicit groups with an explicit floor order, the cap after uniques, the overflow rule and the tie-break; the early reach of the late sites made a call (D-RP11); gear stages renamed G1 to G8; the drop RNG injected and the drop test's rules restated; the hit and crit table; the RP5 check named. Also taken: the overlay is applied to the raw map before `place`, on new objects; family labels for the card.

## 11. Result (2026-12-21)

- Treasure: `remix_treasure.py` changes 108 of the 254 candidate chests (30 hold a unique); 25 sold items have no chest copy (shop-only). The list per group: `$TF_WIP_DIR/review/remix-treasure/report.md`.
- Shops: 22 Remix shop records; `dwarf_item` (the Dwarf Forge), `melmond_item`, `onrac_weapon` and `onrac_armor` open in Remix with a greeting.
- Drops: 52 rows, 1 in 32 per battle at most one.
- Mode: New Game opens the mode select; a save keeps its mode; `?gamemode=remix` in dev; a debug scenario may set `gameMode: remix` (`remix_cornelia_weapons`, `remix_temple_chest`).
- Checks: `npm run play`, `tests/data/remixWorld.test.ts`, `tests/systems/remixWorldRuntime.test.ts`, `tests/scenes/ModeSelectScene.test.ts`; the headless browser run (mode select, the Cornelia counter listing the Javelin, Pike and Short Bow with their cards, the Temple of Fiends chest giving a Bronze Sword), captures under `$TF_WIP_DIR/review/remix-world/`.
