# Remix placement plan: where the Remix gear is sold, found and dropped (pass RP)

Status: plan, 2026-12-21; Momus: approve with fixes, applied (section 10). Follows `docs/REMIX_GEAR_PLAN.md` (pass RG: the 133 Remix items, their gear stages, written G1 to G8 here (the `stage` field of `remix/items.yaml`; `quest.yaml` has its own S0 to S31), their card pictures and battle shapes). This pass puts those items into the world for Remix mode and adds the smallest mode switch that lets the game start in Remix. The Remix battle engine (ATB, abilities; `docs/REMIX_MODE_PLAN.md`) is not part of it: a Remix game here plays the classic rules in a world with Remix shops, chests and drops.

Scope rule (user, 2026-12-20): **no map interior changes**. No layout script, generated map or compiled map is edited. Everything is an overlay read only in Remix mode; Classic mode stays byte-for-byte what it is (the classic tests pass; two were edited for what the pass changes on purpose: `TitleScene.test.ts`, New Game now opens the mode select, and `rangedChoreography.test.ts`, the Javelin now has a price).

## 1. Decisions and calls

"User" rows are rulings; "call" rows are mine, logged for the user's eye.

| # | Decision | By |
|---|----------|----|
| D-RP1 | Remix treasure is an overlay keyed by `chestFlag` (unique across all maps, `crossFileValidation.test.ts`): a chest keeps its place, its sprite, its flag and its guard; only what is inside changes. No chest is added or moved. | user: no interior changes. "No chest added or moved" is a call (pass RP2, open question Q1) |
| D-RP2 | Only chests that hold a **consumable** in Classic are candidates; a unique may also take a **gold chest** (pass RP2: most deepest floors have no consumable chest). The classic gear chests (the original's own uniques: Masamune, the Defender, ...), the two key chests (`CHEST_ELF_T_TNT`, `CHEST_WND_D2_ADAMANT`), the guarded chest, the two `showIf` chests and a chest whose classic item an NPC of its map names are never changed. | call |
| D-RP3 | A **dungeon** is a group named in the rules file (a main dungeon's floors, a side site's maps, a town's houses and castle). Pass RP2: beyond the authored chests (uniques, the eight `fixed` pieces) only chests of a consumable **a shop sells** change (Potion, Antidote, Soft, Tent, Cabin, House), at most half of those a group has left (rounded down, one at least), cheapest first. A chest of an item no shop sells (Hi-Potion, Ether, Phoenix Down) changes only under an authored placement: 10 in all. | call |
| D-RP4 | **Unique treasures** (22, pass RP2): every G8 item. Each sits in exactly one chest, named by hand in `treasure-rules.yaml` (section 4.2), as deep in its dungeon as a consumable or gold chest allows; it is sold by no shop, dropped by no monster, and cannot be sold. The eight G6 and G7 special-family weapons (kusarigama, scythe, pistol, orb) keep a named chest (`fixed`) and are also sold at Onrac (G6) and Gaia (G6, G7), as D-RG7 has it. | call |
| D-RP5 | Every other placed Remix item is **sold** in the town of its stage (G6 has no town: its pieces are sold at Onrac and Gaia) and, where the cap leaves room, also lies once in a chest of its stage's dungeons (a free copy). The 17 off-hand pieces with no stat (`pending: trait`) are placed nowhere until their trait is wired (pass RP2). | call |
| D-RP6 | No new shop interiors. The four keepers Classic leaves closed (`dwarf_item`, `melmond_item`, `onrac_weapon`, `onrac_armor`) open in Remix. Kinds that deserve their own shop later (map work, not this pass): section 5.3. | call |
| D-RP7 | **Drops** (pass RP2): a monster drops a sold weapon or armour piece of its own gear stage or the stage below, 1 in 40 per battle in which that kind was defeated; at most one drop per battle; bosses and form records drop nothing; uniques and pending pieces never drop; G8 monsters carry G7 weapons. The line names the monster; with a full stack the piece is left behind and the line says so. | call (user: "rare") |
| D-RP8 | The mode is `gameMode: 'classic' \| 'remix'`, chosen at New Game, stored in the save (absent: classic), kept by a battle retry. `?gamemode=remix` sets it for debug scenarios. Named `gameMode`, not `mode` as `REMIX_MODE_PLAN.md` 3.1 has it: `SaveData.mode` and `DebugScenario.mode` already exist with other meanings. | call |
| D-RP9 | Remix items become real items in Remix mode: price, who may equip, hit and crit are filled in (section 3). Their traits ("Resists lightning", song strength, ammunition effects), the two-hand and off-hand rules and the barbarian's penalties are **not** wired: they belong to the Remix engine. Until then a Remix item is its attack or defence number. | call |
| D-RP11 | The late optional sites (the Windworks, the Star Vaults, Castle Nocturne, the Tusk Barrens, Cairnmoor) need only the airship (gear stage G5; `sites.yaml` gives them no gate, band B7 is a treasure band) and hold 12 of the G8 uniques. That is meant: an optional site with its own boss is where a top weapon can be won early. Pass RP2 moved each to the deepest chest its site has. | call |
| D-RP12 | In Remix every weapon and armour piece, **classic gear included** (pass RP2), is equipped by the classes `access.yaml` names, by their own ids (`ownClass`), not through the copy rule of pass EQ. A classic piece no base class holds in Classic is for promoted classes only (RG 6.3a). Only the monk and jester lines keep the unarmed rule. | call (Momus 1; RG 2, 6.3) |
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
- `families.<family>`: `lines` (primary and secondary users), `promoted` (lines whose promoted class only may use it). A classic weapon follows its `family` too (pass RP2).
- `armour.<line>`: `lines`, `promoted`; `all: true` for armlets, caps, gloves (but the barbarian line, D-RG19), rings and the two "anyone" pieces. Pass RP2 added the existing lines (plate, mail, leather, robe, shield, helm, gauntlet; a plate line also wears mail).
- `classic.<item id>`: a classic armour piece's line (RG 6.3a); `only` (the White and Black Robe), `also` (the Buckler for the red mage and fencer lines).
- `unarmed`: the lines that keep the monk's unarmed rule (monk, jester). `retune`: RG's Remix values for classic pieces (the Giant Sword, attack 27).
- The barbarian line is in every weapon family (D-RG10); the jester line in none.

### 3.3 Hit and crit per weapon (pass RP2; starting values, a balance guardrail)

Each Remix weapon has its own `hit` and `crit` in `items.yaml`: the stage's base on the classic sword curve, plus its family's offset, plus 10 crit for a "High crit" piece.

| Stage | G1 | G2 | G3 | G4 | G5 | G6 | G7 | G8 |
|---|---|---|---|---|---|---|---|---|
| hit / crit | 10 / 5 | 10 / 8 | 10 / 11 | 10 / 14 | 15 / 17 | 20 / 21 | 25 / 25 | 35 / 35 |

(After the classic swords: Scimitar 10/8, Sabre 5/12, Long Sword 10/13, Mythril Sword 15/17, Flame Sword 20/20, Sun Blade 30/24, Excalibur 35/39.) Family offsets (hit, crit): sword 0, 0; great sword -5, +3; rapier +5, +3; knife +5, -3; axe -5, +2; hammer -5, 0; staff -5, -4; katana +5, +8; claw +5, +5; spear +5, 0; polearm 0, +2; bow +5, 0; crossbow 0, -3; musket -5, +5; mace 0, -2; flail -5, 0; whip +5, -2; chakram +5, 0; kusarigama +5, +3; scythe 0, +5; pistol +5, +3; orb 0, -5.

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

The 22 unique treasures (section 4.2) and the 17 pending off-hand pieces. The classic found-only gear stays found-only.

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
| RP3 | `shops.yaml`, the `ShopRegistry` overlay. | In Remix the Cornelia weapon shop lists 16 weapons and the four closed shops open; in Classic `origShops.test.ts` passes unmodified. |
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

- **The Remix battle engine** (pass RX): the party of five with one hero per class line (D-RX44, D-RX45; party creation, the sandbox and the battle layout assume four), the enemy and reward multipliers (D-RX46), ATB, abilities, the carry cap (RX 10.4), the magical items (RX 10.5). Remix today is four heroes with classic battles, so it is easier than Classic, not harder; the mode select says "a preview".
- **Item traits**, the two-hand and ammunition rules (D-RG15: a bow user can still carry a shield), the barbarian's penalties (D-RG10: he holds every weapon at full strength for now), whether a claw adds to the monk's unarmed attack (RG 5.3: until then a claw helps the automaton line only). The 17 pending off-hand pieces wait for their traits.
- **New items** (an RG ruling and art): the primary-family stalls in the shops (sword: nothing above the Mythril Sword 23 between G3 and G7; staff between the Staff 6 and the Rowan Staff 17; knife, claw, the clockmaker's hammer, a G7 katana), a new body piece for the plate, mail and robe lines, a wider unique list (three uniques are ninja-only; there is no G8 sword; the legionnaire, rune knight and jester lines have one usable unique each).
- **The Cat Claw retune** (RG 5.2: G3, attack 13): the item also lies in three late classic chests, which a retune would spoil; it needs a rule for classic gear chests.
- **A mark in the shop list** for rows nobody in the party can equip (the help bar and the panel's "n/a" are the cue today).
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

## 12. Pass RP2 (2026-12-21): the adversarial review's fixes

The review, its ledger of 53 findings, the fix plan F1 to F10 and Momus's verdict are in `docs/REMIX_PLACEMENT_REVIEW.md`. Where this section or the reworded decisions above differ from sections 3 to 8, they rule. Classic files this pass and pass RP touch (the amendment to `REMIX_MODE_PLAN.md` 3.4): `Game.ts`, `main.ts`, `SaveManager.ts`, `MapLoader.ts`, `BattleTrigger.ts`, `DebugScenarioLoader.ts`, `TitleScene.ts`, `SaveScene.ts`, `Character.ts` (the `ownClass` line), `ItemRegistry.ts`, `ShopRegistry.ts`, `ClassRegistry.ts` (overlays), `pickupText.ts` (`article`), `shopLists.ts` (a unique is not sold), `slotView.ts`, `itemDetailLines.ts`, `types/index.ts` and `types/quest.ts` (the Remix field types), `classes.yaml` (WTH). `tests/data/remixIsolation.test.ts` pins which classic files import a Remix module.

Result:

- **Equip table** (F1, F2): the 43 classic weapons and 45 classic armour pieces follow `access.yaml` in Remix; the paladin holds a sword, the cleric mail and a shield, the tinker a hammer, the jester no weapon. Only the monk and jester lines fight unarmed; a beastmaster gains from her whip. A Remix save sheds gear its wearer may no longer hold into the bag.
- **Hit and crit** (F3): per weapon (3.3). Sold Remix weapons strictly dominated by a classic weapon of the same shop that all their users hold: 0.
- **Treasure** (F4, F5): 76 chests change (22 uniques, 7 of them in gold chests; 8 fixed pieces; 46 dealt), 40 sold items have no chest copy. Chests of an unsold consumable lost: 10 (Ether 5, Hi-Potion 2, Phoenix Down 3: the Sky Castle and the past temple have nothing else on their deep floors), against 48 before. Every unique is on the deeper half of its dungeon. The three Cornelia houses whose people name their chest keep it.
- **Told to the player** (F6): help lines, "the" for uniques, plural names, uniques not for sale, "Remix" in the slot label, the mode select's texts, rings and four armour pieces resist their element (the classic `resist` field).
- **Drops** (F7): 92 rows, 1 in 40; three G1 body pieces have no dropper (more G1 pieces than G1 and G2 monsters).
- **Shops and prices** (F8): the Robe at Cornelia; the Dwarf Forge holds G1 to G3 pieces; G1 weapons 2.5 G per attack point; body armour re-priced by stage (12, 60, 200, 450, 700, 1,300, 1,500 G per defence point for G1, G3 to G8) with weight (longcoat defence / 4, hide defence / 5, costume 1, garb 0). A line's own best weapon and body piece at Cornelia: median 72 G, the dearest four together 448 G (the Claymore lines with Chain Mail).

## 13. Pass RP3 (2026-12-21): the top end

User rulings, 2026-12-21: saves need not stay loadable until the game is called ready; "contents swap only" is the wanted reading of D-RP1; widen the top end, mainly armour; the three weapon profiles below; Ogrekiller drops to G7 and a new legendary axe, the Labrys, tops the family; the armlet and line-top numbers below are acceptable starting values; the berserker's off-family strength is ignored for now (his penalties come with pass RX), only his axes are balanced; no top hat (the Ribbon is the helmet anyone wears).

### 13.1 Why (measured at level 34 against absorb 20, evade 60)

A knight-type class adds about 94 attack from strength and 109 hit from its level, so every top weapon in its hands lands 5 hits of 175 to 189 with 16 to 20 % crit: 1,055 to 1,146 a swing whatever it holds. The weapon's numbers must spread much wider to be felt; one hit more or fewer takes about 32 hit.

### 13.2 Weapon profiles (G7 and G8 Remix weapons, and four classic pieces in Remix only)

| Profile | Families | Attack | Hits | Crit |
|---|---|---|---|---|
| Heavy | axe, hammer, great sword, flail, crossbow, musket | high | one fewer than a sword | low |
| Balanced | sword, polearm, mace, staff, orb | as it is | as it is | as it is |
| Flurry | spear, chakram, claw, whip | low | one more | low |
| Precise | katana, rapier, knife, kusarigama, pistol, scythe, bow | lowish | as it is | 22 to 60 % a hit (crit 45 to 120 of 200) |

Numbers (attack / hit / crit; starting values, guardrails):

- G8 heavy: Labrys 85 / 0 / 10, Ragnarok 75 / 5 / 30, Titan's Maul 70 / 0 / 15, Skullbreaker 65 / 0 / 20, Gastraphetes 60 / 10 / 25, Long Rifle 80 / 0 / 30.
- G8 flurry: Gungnir 30 / 60 / 25, Rising Sun 24 / 70 / 20, Kaiser Knuckles 26 / 65 / 30, Dragon Whisker 26 / 65 / 20.
- G8 precise: Joyeuse 28 / 40 / 70, Assassin's Dagger 22 / 40 / 120, Orochi 34 / 40 / 60, Gravity Pistol 30 / 40 / 80, Soul Scythe 40 / 20 / 60, Artemis Bow 36 / 45 / 60.
- G7 heavy: Ogrekiller 68 / 0 / 12, Flamberge 62 / 0 / 22, Scorpion Tail 54 / 0 / 15, Witchbane 50 / 0 / 18, Blunderbuss 66 / 0 / 25.
- G7 flurry: Trident 22 / 50 / 18, Moonring 20 / 55 / 30, Fire Lash 22 / 50 / 15.
- G7 precise: Estoc 22 / 30 / 50, Orichalcum 18 / 30 / 80, Shadow Chain 28 / 30 / 45, Duelling Pistol 25 / 30 / 60, Reaper's Scythe 36 / 15 / 45, Killer Bow 28 / 30 / 60.
- Balanced pieces (Holy Lance, Dragon Lance, the maces, staves and orbs) and every weapon of G1 to G6 keep their numbers.
- Classic pieces, in Remix only (`access.yaml` `retune`, which gains `hit`, `crit` and `defense`): Masamune 50 / 50 / 100, Katana 30 / 35 / 70, Light Axe 50 / 0 / 12 (keeps its spell), Thor's Hammer 45 / 0 / 15 (keeps its spell). Excalibur and the other swords are the balanced yardstick and do not change. Classic mode reads none of this.
- Prices do not follow the new attack values: a retuned piece keeps its price; Ogrekiller takes a G7 price (16,000 G).

Check: a scratch measurement (kept out of the repo) of each piece in its primary line's promoted class, at level 29 for G7 and 34 for G8: hits, damage per hit, crit and the expected swing, before and after; the table goes into the result. Wanted: within a class type the swings stay within about 15 % of the balanced piece while the hit count and crit differ as the profile says. Where a level's hit thresholds defeat a profile, the number is moved and logged.

### 13.3 The Labrys and Ogrekiller

- **Labrys** (new, G8, axe, unique, "the" in its line): the double-headed great axe; takes Ogrekiller's chest in the Tusk Barrens (`CHEST_CS27_GALLERY_EAST`). Users: the axe family (the barbarian and shieldmaiden lines).
- **Ogrekiller** becomes G7: sold at Onrac and Gaia, may drop, may lie in a G7 chest; no longer unique.
- Art: a card picture and a battle shape for the Labrys (the axe family's motion; a sheet of its own, recorded as the earlier weapon sheets were).

### 13.4 Armour

Armlets in Remix only (`retune`): Silver 15 -> 12 (a call, to stay under the Gold), Gold 24 -> 16, Opal and Diamond 34 -> 22. Weight 1 and open to all, never the best body piece of a line.

New pieces (`remix/items.yaml`; each by its line's rows of `access.yaml`; weight by the rule of pass RP2, plate and mail by their classic neighbours):

| Piece | Line | Stage | Defence | Weight | Extra | Placed |
|---|---|---|---|---|---|---|
| Studded Leather | leather | G4 | 12 | 4 | | sold at Melmond |
| Mystic Robe | robe | G5 | 14 | 2 | | sold at Crescent Lake |
| Wyvern Leather | leather | G7 | 24 | 5 | | sold at Onrac and Gaia |
| Drakescale Jerkin | leather | G8 | 30 | 5 | resists fire | unique |
| Robe of Stars | robe | G8 | 28 | 2 | resists fire, ice, lightning | unique (the Star Vaults) |
| Behemoth Hide | hide | G8 | 36 | 7 | | unique (the Tusk Barrens) |
| Skyfarer's Greatcoat | longcoat | G8 | 36 | 9 | resists lightning | unique (the Windworks) |
| Starsteel Hauberk | mail | G8 | 36 | 8 | | unique |
| Crystal Plate | plate | G8 | 46 | 10 | resists fire, ice, lightning | unique |

The robes are open to all nine robe lines (not wizard-only). Body tops then read: plate 46, mail 36, hide and longcoat 36, leather 30, costume and garb 30 (with their low weight), robe 28, armlet 22.

Uniques become 28 (22, less Ogrekiller, plus the Labrys and six armour pieces). The optional G8 sites had five free chests on their deeper halves: Cairnmoor takes the Behemoth Hide and the Starsteel Hauberk, the Windworks the Skyfarer's Greatcoat and the Crystal Plate, the Star Vaults the Robe of Stars. The sixth, the Drakescale Jerkin, lies on Castle Nocturne's third floor (the shallow half; a named exemption in the test). The Sky Castle and the past temple get no more. The sold pieces get shop rows, and drop rows where a monster of their stage is free.

Art: nine card pictures (one sheet), recorded through the item-art pipeline.

### 13.5 Steps and checks

1. `retune` learns `hit`, `crit`, `defense` (`remixAccess.ts`, `types/remix.ts`); a runtime test: in Remix the Masamune reads 50 / 50 / 100 and the Opal Armlet 22, in Classic 56 / 50 / 40 and 34.
2. The records: the profile numbers, the Labrys, Ogrekiller's stage, the nine armour pieces; shops; `treasure-rules.yaml`; regenerate; drops.
3. Tests re-pinned: the record count (143), the unique count (28), the pinned lost-consumable counts if they move, the "High crit" check; a data test that each heavy G8 piece has less hit and more attack than its stage's balanced piece, each flurry piece more hit, each precise piece more crit.
4. Art for the ten new pieces (the shared browser: ask the other session for it at a render boundary), recorded and pinned by the pipelines' own tests.
5. The measurement table; `npm run play`; the Remix tests; a browser look at one heavy and one precise card.

Not in this pass: the berserker's penalties; new swords or katanas (the classic ones are the top); helmets; G1 to G6 weapon profiles.

### 13.6 Momus review and result

Momus: approve with fixes, all applied: 28 uniques, not 27; only five deep chests were free for six armour uniques (the exemption above); no G7 monster is free, so the Wyvern Leather takes the Blessed Mace's second dropper and the Ogrekiller has none (shop-only, logged in the test's name); a retuned classic piece's help line follows its Remix numbers (`retuned` in `remixAccess.ts`; this also mends the Giant Sword, which read "ATK 21" at 27); `retune` takes `hit: 0`; the item-art pins and sheet names (`rw20`, `ri7`); the profile test in a file of its own (`tests/data/remixProfiles.test.ts`, yardsticks the Dragon Lance and the Holy Lance).

Measured (expected swing; level 34, absorb 20 for G8; level 29, absorb 16 for G7; the family's middle class, or the knight where it is one):

| Piece | Class | Hits x damage | Crit | Swing |
|---|---|---|---|---|
| Excalibur (yardstick) | knight | 5 x 189 | 20 % | 1,146 |
| Holy Lance (balanced) | landsknecht | 5 x 154 | 19 % | 931 |
| Labrys | barbarian | 4 x 222 | 5 % | 934 |
| Ragnarok | knight | 4 x 234 | 15 % | 1,086 |
| Gungnir | barbarian | 6 x 139 | 13 % | 953 |
| Kaiser Knuckles | monk | 6 x 129 | 15 % | 905 |
| Masamune | ninja | 4 x 138 | 50 % | 865 (719 before; the berserker's 1,520 waits for his penalties) |
| Orochi | barbarian | 5 x 145 | 30 % | 973 |
| Dragon Lance (G7 balanced) | landsknecht | 4 x 130 | 14 % | 597 |
| Ogrekiller | barbarian | 3 x 185 | 6 % | 591 |
| Flamberge | knight | 3 x 200 | 11 % | 671 |
| Trident | barbarian | 5 x 116 | 9 % | 639 |
| Estoc | knight | 4 x 140 | 25 % | 716 |
| Reaper's Scythe | barbarian | 4 x 137 | 23 % | 686 |

Decisions log (guardrails, mine): the G7 heavies were raised from the first draft (they lost 18 % at three hits) and the Estoc, Killer Bow and Joyeuse lost the extra hit their first hit values gave them (a precise piece must not also be a flurry piece); the Soul Scythe trimmed to 40; the Silver Armlet 12; the low-hit gun classes (rifleman 3 hits at level 34, 2 at 29) stay weak with muskets, as before the pass: the family needs its own rule in pass RX.
