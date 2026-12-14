# FF1 (NES) shops vs this game: missing, extra, renamed, price differences

Generated 2026-11-27 (read-only research). Reference = the NES North American release (1990); NES buy prices (equal to PS "Normal"). GBA/PSP/mobile/Pixel Remaster use lower "Easy" prices and different names; both names are shown as `NES / remake`.

Files: `ff1_shops_reference.yaml` (FF1 reference), `game_shops.yaml` (this game's extraction: shops.yaml + items.yaml + spells.yaml, shop maps via `shopId`, chests via `chestItem`).

## Summary

- FF1 shop slots checked: 138 (35 FF1 shops in 9 towns incl. the Caravan). Matched in the same shop: **69**.
- Missing, the item does not exist in the game at all: **20** shop slots (15 distinct FF1 shop items: Large Dagger / Dagger, Iron Staff / Crosier, Sabre / Saber, Long Sword / Longsword, Silver Axe / Mythril Axe, Steel Armor / Knight's Armor, Copper Bracelet / Copper Armlet, Buckler / Buckler, Wooden Helmet / Helm, Gloves / Leather Gloves, Copper Gauntlet / Bronze Gloves, Iron Gauntlet / Steel Gloves, Silver Gauntlet / Mythril Gloves, ProRing / Protect Ring, HOUSE / Cottage).
- Missing from that shop but sold elsewhere in the game: **48**; exists but sold nowhere: **0**.
- Extra (sold in the game's shop, not in FF1's same shop): **113** shop slots.
- Price differences on matched / existing items: **8**. Renamed (game name is neither the NES nor the remake name): **2**.
- Shops in the game but not in FF1: dwarf item, melmond item, onrac weapon, onrac armor. FF1 shops absent from the game: none (every FF1 town/shop type exists); the Caravan is an NPC sale.

- Distinct FF1 shop items whose game price differs from the NES price: **8**: Scimitar (`scimitar`) 3000 vs 200; Falchon (`falchion`) 8000 vs 450; CatClaw (`cat_claw`) 6500 vs 65000; Silver Armor (`mythril_mail`) 3500 vs 7500; Silver Bracelet (`silver_armlet`) 1200 vs 5000; Gold Bracelet (`gold_armlet`) 4000 vs 50000; Iron Helmet (`iron_helm`) 100 vs 450; BOTTLE (`fairy_bottle`) 40000 vs 50000.
- Spells: 30 of 64 FF1 magic-shop slots are in the same town in the game (Cornelia, Pravoka, Elfheim L3, Gaia CUR4 HRM4 ICE3 BRAK, Lufenia LIF2 NUKE); every one of the 64 spells exists, with FF1 level and price.

### Top issues

1. **"Clothes" is in the game**, as `cloth` "Cloth" (10 G, Cornelia armor). "Cloth" is the NES name and "Clothes" the remake name, so it is only a naming question.
2. **No gloves / gauntlets / rings at all.** The game has only weapon, armor, shield and helmet slots, so Gloves, Copper/Iron/Silver Gauntlet, ProRing (and the chest-only Zeus/Power/Opal Gauntlets) cannot exist. This is the biggest structural gap: 6 FF1 shop slots in Pravoka, Melmond, Crescent and Gaia.
3. **Magic shops are shifted one spell level from Elfheim on.** Cornelia L1 and Pravoka L2 match. In FF1 Elfland sells L3+L4, Melmond L5, Crescent L6, Onrac L7 (half), Gaia L7 (half) + L8 (3 of 4), Lufenia only LIF2 / NUKE. The game sells Elfheim L2+L3 (L2 repeats Pravoka), Melmond L3+L4, Crescent L5, Onrac L6, Gaia L7 (all), Lufenia L8 (all). Each spell keeps its FF1 level and price (100 / 400 / 1500 / 4000 / 8000 / 20000 / 45000 / 60000).
4. **Many FF1 shop weapons and armor do not exist**: Large Dagger, Iron Staff, Sabre, Long Sword, Silver Axe; Steel Armor, Copper Bracelet, Buckler, Wooden Helmet (its stats sit on the game's `iron_helm`), HOUSE (Cottage).
5. **FF1 chest-only gear is sold in the game's late shops**: Crescent sells Flame Sword, Ice Brand, Coral Sword, Wizard Staff, White/Black Robe; Onrac sells Sun Blade, Thor Hammer, Opal Armor / Armlet / Helm, Aegis Shield; Gaia sells Defender, Vorpal Sword and the Diamond set. FF1 Onrac has **no** weapon or armor shop and Gaia sells only CatClaw, Gold Bracelet, ProRing.
6. **Duplicate items for one FF1 item** (NES name + remake name both present): Leather Armor + Wooden Armor; Opal Armor + Diamond Armor; Opal Armlet + Diamond Armlet; Opal Helm + Diamond Helm.
7. **Remake-only consumables in NES-style shops**: Hi-Potion, Ether, Phoenix Down are sold from Elfheim on (not in NES FF1). Melmond has an item shop in the game but none in FF1; Dwarf Hall has an item shop (FF1's Dwarf Cave has none).
8. **Notable price gaps**: Scimitar 3000 vs 200, Falchion 8000 vs 450, Cat Claw 6500 vs 65000, Mythril Mail (Silver Armor) 3500 vs 7500, Silver Armlet 1200 vs 5000, Gold Armlet 4000 vs 50000, Iron Helm 100 vs 450 (Iron Helmet) and the Bottle 40000 vs 50000 (40000 is the remake price).
9. Items in the game FF1 never had: `iron_sword` Iron Sword, `robe` Robe, `mythril_armor` Mythril Armor, `rune_knife` Rune Knife, `dragon_claw` Dragon Claw, `hi_potion` Hi-Potion, `ether` Ether, `phoenix_down` Phoenix Down.

## Town mapping

| This game | FF1 town | FF1 notes (inn / clinic, NES) | Game inn | Game clinic (G per fallen member's level) |
|---|---|---|---|---|
| cornelia | Coneria (NES) / Cornelia | inn 30, clinic 40 | 30 | none |
| pravoka | Pravoka | inn 50, clinic 80 | 50 | 10 |
| elfheim | Elfland (NES) / Elfheim | inn 100, clinic 200 | 100 | 20 |
| melmond | Melmond | inn 100, no clinic, no item shop | 200 | 20 |
| crescent | Crescent Lake | inn 200, clinic 400 | 300 | 60 |
| onrac | Onrac | inn 300, clinic 750; no weapon or armor shop | 500 | 90 |
| gaia | Gaia | inn 500 (RPGClassics) or 300 (StrategyWiki): UNVERIFIED, clinic 750 | 700 | 120 |
| lufenia | Lefein (NES) / Lufenia | magic only (hidden shop), no inn, no clinic | 900 | 150 |
| caravan | Caravan (desert oasis west of Onrac) | sells only the Bottle in the NES version | - | - |
| dwarf | Dwarf Cave / Mount Duergar | no shop in FF1 | - | - |

Inn prices differ from Melmond on (game 200/300/500/700/900 vs FF1 100/200/300/300-500/none). The game clinic charges per level; FF1 charges a flat fee per town.

## Per-town shop tables

Status keys: OK = same item in the same shop at the FF1 price; PRICE = same shop, different price; NOT SOLD HERE = item exists in the game but in another shop; MISSING = no such item in items.yaml; EXTRA = in the game's shop but not in FF1's.

### cornelia (Coneria (NES) / Cornelia)

**weapon**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Wooden Nunchuck / Nunchaku 10 | wooden_nunchaku 10 | OK [name "Wooden Nunchaku"] |
| Small Dagger / Knife 5 | small_knife 5 | OK [name "Small Knife"] |
| Wooden Staff / Staff 5 | staff 5 | OK |
| Rapier / Rapier 10 | rapier 10 | OK |
| Iron Hammer / Hammer 10 | hammer 10 | OK |

**armor**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Cloth / Clothes 10 | cloth 10 | OK |
| Wooden Armor / Leather Armor 50 | leather_armor 50 | OK |
| Chain Armor / Chain Mail 80 | chain_mail 80 | OK |
| - | wooden_shield 15 | EXTRA here; FF1 Wooden Shield is sold at pravoka armor |
| - | cap 80 | EXTRA here; FF1 Cap is sold at elfheim armor |

**item**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| HEAL / Potion 60 | potion 60 | OK |
| PURE / Antidote 75 | antidote 75 | OK |
| TENT / Sleeping Bag 75 | tent 75 | OK |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| CURE (L1, Cure) 100 | cure 100 | OK |
| HARM (L1, Dia) 100 | harm 100 | OK |
| FOG (L1, Protect) 100 | fog 100 | OK |
| RUSE (L1, Blink) 100 | ruse 100 | OK |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| FIRE (L1, Fire) 100 | fire 100 | OK |
| SLEP (L1, Sleep) 100 | slep 100 | OK |
| LOCK (L1, Focus) 100 | lock 100 | OK |
| LIT (L1, Thunder) 100 | lit 100 | OK |

### pravoka (Pravoka)

**weapon**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Iron Hammer / Hammer 10 | - | NOT SOLD HERE; sold at cornelia_weapon |
| Short Sword / Broadsword 550 | short_sword 550 | OK |
| Hand Axe / Battle Axe 550 | hand_axe 550 | OK |
| Scimitar / Scimitar 200 | - | NOT SOLD HERE; sold at melmond_weapon; price 3000 vs 200 |
| - | iron_sword 300 | EXTRA: not an FF1 item |
| - | iron_nunchaku 200 | EXTRA here; FF1 Iron Nunchuck is sold at elfheim weapon |
| - | staff 5 | EXTRA here; FF1 Wooden Staff is sold at cornelia weapon |

**armor**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Wooden Armor / Leather Armor 50 | leather_armor 50 | OK |
| Chain Armor / Chain Mail 80 | chain_mail 80 | OK |
| Iron Armor / Iron Armor 800 | - | NOT SOLD HERE; sold at elfheim_armor |
| Wooden Shield / Leather Shield 15 | - | NOT SOLD HERE; sold at cornelia_armor |
| Gloves / Leather Gloves 60 | - | MISSING: no such item in items.yaml (no glove/gauntlet slot in the game (RPGClassics lists 10 G; fandom and StrategyWiki 60 G)) |
| - | robe 20 | EXTRA: not an FF1 item |
| - | iron_shield 100 | EXTRA here; FF1 Iron Shield is sold at elfheim armor |
| - | iron_helm 100 | EXTRA here; FF1 Iron Helmet is sold at melmond armor |

**item**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| HEAL / Potion 60 | potion 60 | OK |
| PURE / Antidote 75 | antidote 75 | OK |
| TENT / Sleeping Bag 75 | tent 75 | OK |
| CABIN / Tent 250 | cabin 250 | OK |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| LAMP (L2, Blindna) 400 | lamp 400 | OK |
| MUTE (L2, Silence) 400 | mute 400 | OK |
| ALIT (L2, NulShock) 400 | alit 400 | OK |
| INVS (L2, Invis) 400 | invs 400 | OK |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| ICE (L2, Blizzard) 400 | ice 400 | OK |
| DARK (L2, Dark) 400 | dark 400 | OK |
| TMPR (L2, Temper) 400 | tmpr 400 | OK |
| SLOW (L2, Slow) 400 | slow 400 | OK |

### elfheim (Elfland (NES) / Elfheim)

**weapon**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Iron Nunchuck / Iron Nunchaku 200 | iron_nunchaku 200 | OK |
| Large Dagger / Dagger 175 | - | MISSING: no such item in items.yaml |
| Iron Staff / Crosier 200 | - | MISSING: no such item in items.yaml |
| Sabre / Saber 450 | - | MISSING: no such item in items.yaml |
| Silver Sword / Mythril Sword 4000 | mythril_sword 4000 | OK |
| - | mythril_knife 800 | EXTRA here; FF1 Silver Knife is sold at crescent weapon |
| - | great_axe 4500 | EXTRA: FF1 chest-only (Titan's Tunnel) |
| - | mythril_hammer 2500 | EXTRA here; FF1 Silver Hammer is sold at crescent weapon |
| - | power_staff 1000 | EXTRA: FF1 chest-only (Western Keep) |

**armor**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Iron Armor / Iron Armor 800 | iron_armor 800 | OK |
| Copper Bracelet / Copper Armlet 1000 | - | MISSING: no such item in items.yaml |
| Iron Shield / Iron Shield 100 | iron_shield 100 | OK |
| Cap / Leather Cap 80 | - | NOT SOLD HERE; sold at cornelia_armor |
| Wooden Helmet / Helm 100 | - | MISSING: no such item in items.yaml (the game iron_helm (DEF 3, 100 G) has this item's stats and price) |
| - | mythril_mail 3500 | EXTRA here; FF1 Silver Armor is sold at crescent armor |
| - | silver_armlet 1200 | EXTRA here; FF1 Silver Bracelet is sold at melmond armor |
| - | iron_helm 100 | EXTRA here; FF1 Iron Helmet is sold at melmond armor |

**item**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| HEAL / Potion 60 | potion 60 | OK |
| PURE / Antidote 75 | antidote 75 | OK |
| SOFT / Gold Needle 800 | soft 800 | OK |
| CABIN / Tent 250 | cabin 250 | OK |
| HOUSE / Cottage 3000 | - | MISSING: no such item in items.yaml |
| - | hi_potion 150 | EXTRA: not in NES FF1 (remake item) |
| - | tent 75 | EXTRA here; FF1 TENT is sold at cornelia item, pravoka item |
| - | phoenix_down 500 | EXTRA: not in NES FF1 (remake item) |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| CUR2 (L3, Cura) 1500 | cure2 1500 | OK |
| HRM2 (L3, Diara) 1500 | hrm2 1500 | OK |
| AFIR (L3, NulBlaze) 1500 | afir 1500 | OK |
| HEAL (L3, Heal) 1500 | heal 1500 | OK |
| PURE (L4, Poisona) 4000 | - | MISSING here; sold at melmond_white |
| FEAR (L4, Fear) 4000 | - | MISSING here; sold at melmond_white |
| AICE (L4, NulFrost) 4000 | - | MISSING here; sold at melmond_white |
| AMUT (L4, Vox) 4000 | - | MISSING here; sold at melmond_white |
| - | LAMP (L2) 400 | EXTRA; FF1 sells it at pravoka |
| - | MUTE (L2) 400 | EXTRA; FF1 sells it at pravoka |
| - | ALIT (L2) 400 | EXTRA; FF1 sells it at pravoka |
| - | INVS (L2) 400 | EXTRA; FF1 sells it at pravoka |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| FIR2 (L3, Fira) 1500 | fir2 1500 | OK |
| HOLD (L3, Hold) 1500 | hold 1500 | OK |
| LIT2 (L3, Thundara) 1500 | lit2 1500 | OK |
| LOK2 (L3, Focara) 1500 | lok2 1500 | OK |
| SLP2 (L4, Sleepra) 4000 | - | MISSING here; sold at melmond_black |
| FAST (L4, Haste) 4000 | - | MISSING here; sold at melmond_black |
| CONF (L4, Confuse) 4000 | - | MISSING here; sold at melmond_black |
| ICE2 (L4, Blizzara) 4000 | - | MISSING here; sold at melmond_black |
| - | ICE (L2) 400 | EXTRA; FF1 sells it at pravoka |
| - | DARK (L2) 400 | EXTRA; FF1 sells it at pravoka |
| - | TMPR (L2) 400 | EXTRA; FF1 sells it at pravoka |
| - | SLOW (L2) 400 | EXTRA; FF1 sells it at pravoka |

### dwarf (Dwarf Cave / Mount Duergar)

**item** (game only: FF1 has no such shop here)

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| - | potion 60 | EXTRA (shop not in FF1) |
| - | hi_potion 150 | EXTRA (shop not in FF1) |
| - | antidote 75 | EXTRA (shop not in FF1) |
| - | soft 800 | EXTRA (shop not in FF1) |
| - | tent 75 | EXTRA (shop not in FF1) |
| - | cabin 250 | EXTRA (shop not in FF1) |
| - | phoenix_down 500 | EXTRA (shop not in FF1) |

### melmond (Melmond)

**weapon**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Iron Staff / Crosier 200 | - | MISSING: no such item in items.yaml |
| Sabre / Saber 450 | - | MISSING: no such item in items.yaml |
| Long Sword / Longsword 1500 | - | MISSING: no such item in items.yaml |
| Falchon / Falchion 450 | - | NOT SOLD HERE; sold at crescent_weapon, onrac_weapon; price 8000 vs 450 |
| - | scimitar 3000 | EXTRA here; FF1 Scimitar is sold at pravoka weapon |
| - | mythril_sword 4000 | EXTRA here; FF1 Silver Sword is sold at elfheim weapon, crescent weapon |
| - | mythril_knife 800 | EXTRA here; FF1 Silver Knife is sold at crescent weapon |
| - | mythril_hammer 2500 | EXTRA here; FF1 Silver Hammer is sold at crescent weapon |
| - | iron_nunchaku 200 | EXTRA here; FF1 Iron Nunchuck is sold at elfheim weapon |

**armor**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Steel Armor / Knight's Armor 45000 | - | MISSING: no such item in items.yaml (stat analogue in the game: mythril_armor (DEF 34, 7500)) |
| Silver Bracelet / Silver Armlet 5000 | - | NOT SOLD HERE; sold at elfheim_armor; price 1200 vs 5000 |
| Iron Helmet / Great Helm 450 | - | NOT SOLD HERE; sold at pravoka_armor, elfheim_armor; price 100 vs 450 [name "Iron Helm"] |
| Copper Gauntlet / Bronze Gloves 200 | - | MISSING: no such item in items.yaml (no glove slot) |
| Iron Gauntlet / Steel Gloves 750 | - | MISSING: no such item in items.yaml (no glove slot) |
| - | mythril_armor 7500 | EXTRA: not an FF1 item (stats = Steel Armor / Knight's Armor) |
| - | mythril_mail 3500 | EXTRA here; FF1 Silver Armor is sold at crescent armor |
| - | gold_armlet 4000 | EXTRA here; FF1 Gold Bracelet is sold at gaia armor |
| - | mythril_shield 2500 | EXTRA here; FF1 Silver Shield is sold at crescent armor |
| - | mythril_helm 2500 | EXTRA here; FF1 Silver Helmet is sold at crescent armor |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| CUR3 (L5, Curaga) 8000 | - | MISSING here; sold at crescent_white |
| LIFE (L5, Life) 8000 | - | MISSING here; sold at crescent_white |
| HRM3 (L5, Diaga) 8000 | - | MISSING here; sold at crescent_white |
| HEL2 (L5, Healara) 8000 | - | MISSING here; sold at crescent_white |
| - | CUR2 (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | HRM2 (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | AFIR (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | HEAL (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | PURE (L4) 4000 | EXTRA; FF1 sells it at elfheim |
| - | FEAR (L4) 4000 | EXTRA; FF1 sells it at elfheim |
| - | AICE (L4) 4000 | EXTRA; FF1 sells it at elfheim |
| - | AMUT (L4) 4000 | EXTRA; FF1 sells it at elfheim |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| FIR3 (L5, Firaga) 8000 | - | MISSING here; sold at crescent_black |
| BANE (L5, Scourge) 8000 | - | MISSING here; sold at crescent_black |
| WARP (L5, Teleport) 8000 | - | MISSING here; sold at crescent_black |
| SLO2 (L5, Slowra) 8000 | - | MISSING here; sold at crescent_black |
| - | FIR2 (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | HOLD (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | LIT2 (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | LOK2 (L3) 1500 | EXTRA; FF1 sells it at elfheim |
| - | SLP2 (L4) 4000 | EXTRA; FF1 sells it at elfheim |
| - | FAST (L4) 4000 | EXTRA; FF1 sells it at elfheim |
| - | CONF (L4) 4000 | EXTRA; FF1 sells it at elfheim |
| - | ICE2 (L4) 4000 | EXTRA; FF1 sells it at elfheim |

**item** (game only: FF1 has no such shop here)

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| - | potion 60 | EXTRA (shop not in FF1) |
| - | hi_potion 150 | EXTRA (shop not in FF1) |
| - | antidote 75 | EXTRA (shop not in FF1) |
| - | soft 800 | EXTRA (shop not in FF1) |
| - | tent 75 | EXTRA (shop not in FF1) |
| - | cabin 250 | EXTRA (shop not in FF1) |
| - | phoenix_down 500 | EXTRA (shop not in FF1) |
| - | ether 150 | EXTRA (shop not in FF1) |

### crescent (Crescent Lake)

**weapon**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Silver Knife / Mythril Knife 800 | - | NOT SOLD HERE; sold at elfheim_weapon, melmond_weapon |
| Silver Sword / Mythril Sword 4000 | - | NOT SOLD HERE; sold at elfheim_weapon, melmond_weapon |
| Silver Hammer / Mythril Hammer 2500 | - | NOT SOLD HERE; sold at elfheim_weapon, melmond_weapon |
| Silver Axe / Mythril Axe 4500 | - | MISSING: no such item in items.yaml |
| - | flame_sword 10000 | EXTRA: FF1 chest-only (Ice Cave) |
| - | ice_brand 10000 | EXTRA: FF1 chest-only (Gurgu) |
| - | coral_sword 10000 | EXTRA: FF1 chest-only (Earth Cave) |
| - | falchion 8000 | EXTRA here; FF1 Falchon is sold at melmond weapon |
| - | cat_claw 6500 | EXTRA here; FF1 CatClaw is sold at gaia weapon |
| - | wizard_staff 5000 | EXTRA: FF1 chest-only (Waterfall) |

**armor**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Silver Armor / Mythril Mail 7500 | - | NOT SOLD HERE; sold at elfheim_armor, melmond_armor; price 3500 vs 7500 |
| Silver Shield / Mythril Shield 2500 | mythril_shield 2500 | OK |
| Buckler / Buckler 2500 | - | MISSING: no such item in items.yaml |
| Silver Helmet / Mythril Helm 2500 | mythril_helm 2500 | OK |
| Silver Gauntlet / Mythril Gloves 2500 | - | MISSING: no such item in items.yaml (no glove slot) |
| - | mythril_armor 7500 | EXTRA: not an FF1 item (stats = Steel Armor / Knight's Armor) |
| - | white_robe 9000 | EXTRA: FF1 White Shirt, chest-only (Sky Castle) |
| - | black_robe 9000 | EXTRA: FF1 Black Shirt, chest-only (Sky Castle) |
| - | gold_armlet 4000 | EXTRA here; FF1 Gold Bracelet is sold at gaia armor |

**item**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| HEAL / Potion 60 | potion 60 | OK |
| PURE / Antidote 75 | antidote 75 | OK |
| CABIN / Tent 250 | cabin 250 | OK |
| HOUSE / Cottage 3000 | - | MISSING: no such item in items.yaml |
| - | hi_potion 150 | EXTRA: not in NES FF1 (remake item) |
| - | ether 150 | EXTRA: not in NES FF1 (remake item) |
| - | soft 800 | EXTRA here; FF1 SOFT is sold at elfheim item, onrac item |
| - | phoenix_down 500 | EXTRA: not in NES FF1 (remake item) |
| - | tent 75 | EXTRA here; FF1 TENT is sold at cornelia item, pravoka item |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| SOFT (L6, Stona) 20000 | - | MISSING here; sold at onrac_white |
| EXIT (L6, Exit) 20000 | - | MISSING here; sold at onrac_white |
| FOG2 (L6, Protera) 20000 | - | MISSING here; sold at onrac_white |
| INV2 (L6, Invisira) 20000 | - | MISSING here; sold at onrac_white |
| - | CUR3 (L5) 8000 | EXTRA; FF1 sells it at melmond |
| - | LIFE (L5) 8000 | EXTRA; FF1 sells it at melmond |
| - | HRM3 (L5) 8000 | EXTRA; FF1 sells it at melmond |
| - | HEL2 (L5) 8000 | EXTRA; FF1 sells it at melmond |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| LIT3 (L6, Thundaga) 20000 | - | MISSING here; sold at onrac_black |
| RUB (L6, Death) 20000 | - | MISSING here; sold at onrac_black |
| QAKE (L6, Quake) 20000 | - | MISSING here; sold at onrac_black |
| STUN (L6, Stun) 20000 | - | MISSING here; sold at onrac_black |
| - | FIR3 (L5) 8000 | EXTRA; FF1 sells it at melmond |
| - | BANE (L5) 8000 | EXTRA; FF1 sells it at melmond |
| - | WARP (L5) 8000 | EXTRA; FF1 sells it at melmond |
| - | SLO2 (L5) 8000 | EXTRA; FF1 sells it at melmond |

### onrac (Onrac)

**item**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| HEAL / Potion 60 | potion 60 | OK |
| PURE / Antidote 75 | antidote 75 | OK |
| SOFT / Gold Needle 800 | soft 800 | OK |
| CABIN / Tent 250 | cabin 250 | OK |
| HOUSE / Cottage 3000 | - | MISSING: no such item in items.yaml |
| - | hi_potion 150 | EXTRA: not in NES FF1 (remake item) |
| - | ether 150 | EXTRA: not in NES FF1 (remake item) |
| - | phoenix_down 500 | EXTRA: not in NES FF1 (remake item) |
| - | tent 75 | EXTRA here; FF1 TENT is sold at cornelia item, pravoka item |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| ARUB (L7, NulDeath) 45000 | - | MISSING here; sold at gaia_white |
| HEL3 (L7, Healaga) 45000 | - | MISSING here; sold at gaia_white |
| - | SOFT (L6) 20000 | EXTRA; FF1 sells it at crescent |
| - | EXIT (L6) 20000 | EXTRA; FF1 sells it at crescent |
| - | FOG2 (L6) 20000 | EXTRA; FF1 sells it at crescent |
| - | INV2 (L6) 20000 | EXTRA; FF1 sells it at crescent |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| SABR (L7, Saber) 45000 | - | MISSING here; sold at gaia_black |
| BLND (L7, Blind) 45000 | - | MISSING here; sold at gaia_black |
| - | LIT3 (L6) 20000 | EXTRA; FF1 sells it at crescent |
| - | RUB (L6) 20000 | EXTRA; FF1 sells it at crescent |
| - | QAKE (L6) 20000 | EXTRA; FF1 sells it at crescent |
| - | STUN (L6) 20000 | EXTRA; FF1 sells it at crescent |

**weapon** (game only: FF1 has no such shop here)

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| - | sun_blade 15000 | EXTRA (shop not in FF1) |
| - | thor_hammer 14000 | EXTRA (shop not in FF1) |
| - | rune_knife 12000 | EXTRA (shop not in FF1) |
| - | falchion 8000 | EXTRA (shop not in FF1) |
| - | cat_claw 6500 | EXTRA (shop not in FF1) |

**armor** (game only: FF1 has no such shop here)

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| - | opal_armor 20000 | EXTRA (shop not in FF1) |
| - | opal_armlet 15000 | EXTRA (shop not in FF1) |
| - | white_robe 9000 | EXTRA (shop not in FF1) |
| - | black_robe 9000 | EXTRA (shop not in FF1) |
| - | aegis_shield 16000 | EXTRA (shop not in FF1) |
| - | opal_helm 9000 | EXTRA (shop not in FF1) |

### gaia (Gaia)

**weapon**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| CatClaw / Cat Claws 65000 | - | NOT SOLD HERE; sold at crescent_weapon, onrac_weapon; price 6500 vs 65000 [name "Cat Claw"] |
| - | defender 30000 | EXTRA: FF1 Defense, chest-only (Waterfall) |
| - | vorpal_sword 28000 | EXTRA: FF1 Vorpal, chest-only (Mirage Tower) |
| - | dragon_claw 26000 | EXTRA: not an FF1 item |
| - | sun_blade 15000 | EXTRA: FF1 Sun Sword, chest-only (Mirage Tower) |
| - | thor_hammer 14000 | EXTRA: FF1 Thor's Hammer, chest-only (Mirage Tower) |
| - | rune_knife 12000 | EXTRA: not an FF1 item (FF1 has Rune Sword, chest) |

**armor**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| Gold Bracelet / Ruby Armlet 50000 | - | NOT SOLD HERE; sold at melmond_armor, crescent_armor; price 4000 vs 50000 [name "Gold Armlet"] |
| ProRing / Protect Ring 20000 | - | MISSING: no such item in items.yaml (no glove slot) |
| - | diamond_armor 40000 | EXTRA: duplicate of FF1 Opal Armor (remake name), chest-only in FF1 |
| - | diamond_armlet 30000 | EXTRA: duplicate of FF1 Opal Bracelet (remake name), chest-only |
| - | opal_armlet 15000 | EXTRA: FF1 Opal Bracelet, chest-only (Sea Shrine) |
| - | diamond_shield 25000 | EXTRA: FF1 Opal Shield (remake name), chest-only |
| - | diamond_helm 20000 | EXTRA: duplicate of FF1 Opal Helmet (remake name), chest-only |

**item**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| HEAL / Potion 60 | potion 60 | OK |
| PURE / Antidote 75 | antidote 75 | OK |
| CABIN / Tent 250 | cabin 250 | OK |
| HOUSE / Cottage 3000 | - | MISSING: no such item in items.yaml |
| - | hi_potion 150 | EXTRA: not in NES FF1 (remake item) |
| - | ether 150 | EXTRA: not in NES FF1 (remake item) |
| - | soft 800 | EXTRA here; FF1 SOFT is sold at elfheim item, onrac item |
| - | phoenix_down 500 | EXTRA: not in NES FF1 (remake item) |
| - | tent 75 | EXTRA here; FF1 TENT is sold at cornelia item, pravoka item |

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| CUR4 (L7, Curaja) 45000 | cur4 45000 | OK |
| HRM4 (L7, Diaja) 45000 | hrm4 45000 | OK |
| FADE (L8, Holy) 60000 | - | MISSING here; sold at lufenia_white |
| WALL (L8, NulAll) 60000 | - | MISSING here; sold at lufenia_white |
| XFER (L8, Dispel) 60000 | - | MISSING here; sold at lufenia_white |
| - | ARUB (L7) 45000 | EXTRA; FF1 sells it at onrac |
| - | HEL3 (L7) 45000 | EXTRA; FF1 sells it at onrac |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| ICE3 (L7, Blizzaga) 45000 | ice3 45000 | OK |
| BRAK (L7, Break) 45000 | brak 45000 | OK |
| STOP (L8, Stop) 60000 | - | MISSING here; sold at lufenia_black |
| ZAP! (L8, Warp) 60000 | - | MISSING here; sold at lufenia_black |
| XXXX (L8, Kill) 60000 | - | MISSING here; sold at lufenia_black |
| - | SABR (L7) 45000 | EXTRA; FF1 sells it at onrac |
| - | BLND (L7) 45000 | EXTRA; FF1 sells it at onrac |

### lufenia (Lefein (NES) / Lufenia)

**white**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| LIF2 (L8, Full-Life) 60000 | lif2 60000 | OK |
| - | FADE (L8) 60000 | EXTRA; FF1 sells it at gaia |
| - | WALL (L8) 60000 | EXTRA; FF1 sells it at gaia |
| - | XFER (L8) 60000 | EXTRA; FF1 sells it at gaia |

**black**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| NUKE (L8, Flare) 60000 | nuke 60000 | OK |
| - | STOP (L8) 60000 | EXTRA; FF1 sells it at gaia |
| - | ZAP! (L8) 60000 | EXTRA; FF1 sells it at gaia |
| - | XXXX (L8) 60000 | EXTRA; FF1 sells it at gaia |

### caravan (Caravan (desert oasis west of Onrac))

**caravan**

| FF1 (NES / remake, NES price) | This game (id, price) | Status |
|---|---|---|
| BOTTLE / Bottled Faerie 50000 | fairy_bottle 40000 (NPC takeGold, caravan-camp) | price 40000 vs 50000 (40000 is the GBA/PSP/PR price) |

## Non-shop FF1 items (chest / event) and where they are in the game

| FF1 item (NES / remake, FF1 location) | This game |
|---|---|
| Power Staff (Northwest Castle / Western Keep) | `power_staff`: sold at elfheim_weapon; chests: marsh-cave-b2 |
| Great Axe (Titan's Tunnel) | `great_axe`: sold at elfheim_weapon; no chest |
| Were Sword (Temple of Fiends) | missing |
| Rune Sword (Temple of Fiends) | missing |
| Dragon Sword (Dwarf Cave) | missing |
| Coral Sword (Earth Cave) | `coral_sword`: sold at crescent_weapon; chests: sea-shrine-b4 |
| Giant Sword (Gurgu Volcano) | missing |
| Ice Sword / Ice Brand (Gurgu Volcano) | `ice_brand`: sold at crescent_weapon; chests: ice-cavern-b2 |
| Flame Sword (Ice Cave) | `flame_sword`: sold at crescent_weapon; no chest |
| Heal Staff / Healing Staff (Castle of Ordeal) | missing |
| Mage Staff (Sea Shrine) | missing |
| Light Axe (Sea Shrine) | missing |
| Wizard Staff (Waterfall) | `wizard_staff`: sold at crescent_weapon; chests: cavern-earth-b5 |
| Defense / Defender (Waterfall) | `defender`: sold at gaia_weapon; chests: mirage-3f |
| Vorpal / Vorpal Sword (Mirage Tower) | `vorpal_sword`: sold at gaia_weapon; chests: sky-castle-5f |
| Thor's Hammer (Mirage Tower) | `thor_hammer`: sold at onrac_weapon, gaia_weapon; no chest |
| Sun Sword / Sun Blade (Mirage Tower) | `sun_blade`: sold at onrac_weapon, gaia_weapon; chests: gurgu-b3 |
| Bane Sword / Razer (Sky Castle) | missing |
| Katana / Sasuke's Blade (Sky Castle, Temple of Fiends revisited) | missing |
| Masmune / Masamune (Temple of Fiends revisited) | `masamune`: chests: past-temple-4 |
| Xcalber / Excalibur (smith, from Adamant) | `excalibur`: no chest |
| Flame Armor / Flame Mail (Gurgu) | missing |
| Ice Armor (Ice Cave) | missing |
| Opal Armor / Diamond Armor (Sea Shrine) | `opal_armor (and diamond_armor)`: sold at onrac_armor; chests: gurgu-b5 |
| Dragon Armor / Dragon Mail (Mirage Tower) | `dragon_armor`: chests: past-temple-3 |
| White Shirt / White Robe (Sky Castle) | `white_robe`: sold at crescent_armor, onrac_armor; chests: mirage-3f |
| Black Shirt / Black Robe (Sky Castle) | `black_robe`: sold at crescent_armor, onrac_armor; chests: cavern-earth-b4 |
| Opal Bracelet / Diamond Armlet (Sea Shrine) | `opal_armlet (and diamond_armlet)`: sold at onrac_armor, gaia_armor; chests: citadel-2f, gurgu-b3, ice-cavern-b2, sea-shrine-b2 |
| Flame Shield (Gurgu) | missing |
| Ice Shield (Ice Cave) | missing |
| Opal Shield / Diamond Shield (Sea Shrine) | `diamond_shield`: sold at gaia_armor; chests: sea-shrine-b5, sky-castle-4f |
| Aegis Shield (Mirage Tower) | `aegis_shield`: sold at onrac_armor; chests: citadel-3f, sea-shrine-b3 |
| ProCape / Zephyr Cape (Sky Castle) | missing |
| Ribbon (Sea Shrine, Waterfall, Sky Castle) | missing |
| Opal Helmet / Diamond Helm (Sea Shrine) | `opal_helm (and diamond_helm)`: sold at onrac_armor; chests: citadel-1f, gurgu-b2, gurgu-b4, ice-cavern-b3 |
| Heal Helmet / Healing Helm (Mirage, Sky Castle) | missing |
| Zeus Gauntlet / Gauntlets (Castle of Ordeal) | missing |
| Power Gauntlet / Giant's Gloves (Sea Shrine) | missing |
| Opal Gauntlet / Diamond Gloves (Sea Shrine) | missing |

**Key items**: all FF1 key items have a game counterpart: lute, crown, crystal_eye (CRYSTAL), herb, mystic_key (KEY), tnt, ruby, rod, canoe, levistone (FLOATER), ordeal_seal (stands in for TAIL), fairy_bottle (BOTTLE, bought at the caravan for 40000), oxyale, slab, chime, cube (Warp Cube), adamant.

## Game items never in FF1 / duplicates

- `iron_sword` Iron Sword (300 G), sold at: pravoka_weapon
- `robe` Robe (20 G), sold at: pravoka_armor
- `mythril_armor` Mythril Armor (7500 G), sold at: melmond_armor, crescent_armor
- `rune_knife` Rune Knife (12000 G), sold at: onrac_weapon, gaia_weapon
- `dragon_claw` Dragon Claw (26000 G), sold at: gaia_weapon
- `hi_potion` Hi-Potion (150 G), sold at: elfheim_item, dwarf_item, melmond_item, crescent_item, onrac_item, gaia_item
- `ether` Ether (150 G), sold at: melmond_item, crescent_item, onrac_item, gaia_item
- `phoenix_down` Phoenix Down (500 G), sold at: elfheim_item, dwarf_item, melmond_item, crescent_item, onrac_item, gaia_item
- duplicate: `leather_armor` + `wooden_armor`: both are FF1 Wooden Armor / Leather Armor
- duplicate: `opal_armor` + `diamond_armor`: both are FF1 Opal Armor / Diamond Armor
- duplicate: `opal_armlet` + `diamond_armlet`: both are FF1 Opal Bracelet / Diamond Armlet
- duplicate: `opal_helm` + `diamond_helm`: both are FF1 Opal Helmet / Diamond Helm

## Source conflicts and unverified facts

- Level 8 magic (FADE WALL XFER / STOP ZAP! XXXX): Gaia per fandom and StrategyWiki (shop table and prose); RPGClassics and one StrategyWiki summary table say Onrac. Taken as Gaia.
- Elfland item shop: fandom and StrategyWiki = HEAL PURE SOFT CABIN HOUSE; RPGClassics lists TENT instead of CABIN. Taken as CABIN.
- Gloves price: 60 (fandom, StrategyWiki) vs 10 (RPGClassics). Taken as 60.
- Gaia inn: 500 (RPGClassics) vs 300 (StrategyWiki). UNVERIFIED.
- NES on-screen spellings are abbreviated (e.g. "WoodenNunchuck"/"Nunchuk"); the names here are the common FAQ spellings.

## Sources

- https://finalfantasy.fandom.com (town pages Cornelia_(Final_Fantasy), Pravoka, Elfheim, Melmond, Crescent_Lake, Onrac, Gaia_(Final_Fantasy), Lufenia_(Final_Fantasy), Caravan_(Final_Fantasy); Final_Fantasy_weapons / _armor / _items for NES<->remake names; Holy/Stop/Tent/Full-Life pages)
- https://shrines.rpgclassics.com/nes/ff1/ (shops, weapons, armor, shields, helmets, gauntlets, items: NES names, prices, locations, inns, clinics)
- https://strategywiki.org/wiki/Final_Fantasy/ (walkthrough shop tables: The_Kingdom_of_Corneria, The_Journey_Begins, The_Prince_of_Elfland, The_Crystal_of_Earth/_Fire/_Water/_Air; White_magic, Black_magic)
