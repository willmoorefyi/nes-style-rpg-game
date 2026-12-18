# Key interfaces and types

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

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
