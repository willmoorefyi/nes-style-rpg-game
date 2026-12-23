# Remix engine, part 1 (pass RE1)

Plan, 2026-12-21. The first engine pass of Remix mode, on the classic turn-based battle. It follows passes RP, RP2 and RP3 (`docs/REMIX_PLACEMENT_PLAN.md`) and takes its rulings from `docs/REMIX_MODE_PLAN.md` (D-RX44, D-RX45, D-RX46; 4.11) and `docs/REMIX_GEAR_PLAN.md` (D-RG10). Classic mode must not change: every rule below is either data read only in Remix or a field that is absent in Classic.

## 1. Scope

In:

1. A party of five in Remix, one hero per class line (D-RX44, D-RX45).
2. The Remix multipliers: battle XP and gold x1.25, enemy HP x1.5, enemy damage x1.15 (D-RX46).
3. Per-class weapon rules: the barbarian line's penalty off the axe and hammer (D-RG10), and the marksman rule for the gun lines.
4. The item traits the turn-based engine can carry (section 5); a piece whose trait is wired stops being `pending` and is placed.

Out (stays in `REMIX_MODE_PLAN.md`): ATB, the ability menus and repertoires, rows and battle openings (4.10), party-side actors, the carry cap, item cooldowns, the Remix kit and curve model of the progression verifier, the two-handed rule (D-RG15: a bow user may still carry a shield), a second weapon for the barbarian, the debug sandbox's party size (it stays four), and the traits that name an ability (songs, potency, devices, bind, cast time, costs, "a kill restores points").

## 2. Five heroes

### 2.1 Rules

- **Size.** `PartyManager.maxSize` becomes a constructor argument (default 4). `Game` (already a Remix importer) builds the party with `RemixWorld.partySize` (5 in Remix, 4 in Classic) in `resetState` and after a load; `PartyManager.fromJSON` takes the size. A Remix save or debug scenario with fewer than five heroes is legal (the cap is a maximum). Saves need not stay loadable (user, 2026-12-21).
- **One per line.** Party creation in Remix greys a class whose line is already in the party, with the reason "Already in the party" on the help line; confirm on it does nothing. The line of a class is its `access.yaml` `lines` row. Classic keeps free picks. `ClassUpgradeSystem` promotes within a line, so the rule holds after promotion. Debug scenarios are not checked (they are authored).
- **Targeting.** A party of five uses the slot weights 2 / 2 / 2 / 1 / 1 (three in front at 25 % each, two behind at 12.5 %: RX 4.11's numbers without the row feature); a party of four or fewer keeps 4 / 2 / 1 / 1. The weights are picked by the party array's length in `EnemyAI.selectTarget` and `retargetEnemyTarget`, so Classic (never five) is untouched.
- **XP.** `xpShare` already divides among the living; no change beyond the multiplier.

### 2.2 Screens (each sized by the party's size, the four-hero numbers unchanged)

| Place | Four today | Five |
|---|---|---|
| `battle/partySprites.ts` | `PARTY_X` [1380..1515], `PARTY_FEET_Y` [425..740] | second arrays for five: x 1380, 1414, 1448, 1482, 1516; feet y 400, 485, 570, 655, 740 (the same band, pitch 85). `partySpritePosition` takes the party size. |
| `BattlePartyPanel` | row pitch content / 4 (63 px) | content / max(4, n): 50 px rows at font 32 |
| `ui/FieldHUD` | 4 columns of 456 px | max(4, n) columns; the text must fit 364 px (checked in the browser, shortened if not) |
| `FieldMenuScene` party pane | 4 rows of 168 px | 5 rows of 140 px (three text lines use 104); window 748 px, clear of the help window at y 900 |
| `FieldLeaderScene` | window for 4 rows | by size |
| `ShopDetailPanel` | 4 member lines | 5; a card that would overflow drops its last blank line (measured in a test over every sold item) |
| Party creation strip | 4 labels at 440 px | n labels at 1760 / n px, the `ABBR NAME` text checked at 352 px |
| Party creation header, slot count | literal 4 | the party's `maxSize` |
| Mode select | "A preview: four heroes, classic battles." | "Five heroes, one of each class line." / "Classic battles; stronger foes." |
| Intro cutscene | "four Warriors of Light", "four young warriors ... each holding" | RX 4.11's two lines, through a Remix text overlay keyed by script id and step index |

`PartyCreationScene.ts` is at its 250-line ceiling: its literals become reads of `game.party.maxSize`, and the line rule lives in `PartyCreationViews` / a new small module, not in the scene.

### 2.3 Not changed, and why

The progression verifier's curve divides XP by a literal 4 and prices a four-class kit. With XP x1.25 a hero of five levels exactly as a hero of four does, so the level bands hold; the gold model is Classic's and understates a Remix party's needs (logged; the Remix kit is out of scope). The debug sandbox stays at four.

## 3. Multipliers (D-RX46)

`assets/data/remix/rules.yaml` (new): `xp: 1.25`, `gold: 1.25`, `enemyHp: 1.5`, `enemyDamage: 1.15`, `partySize: 5`, `frontWeights: [2, 2, 2, 1, 1]`.

- XP and gold: applied in `BattleTrigger` (a Remix importer) to the battle's reward before Boosts.
- Enemy HP: applied where the battle's `EnemyInstance`s are built, to max and current HP (bosses and phases included).
- Enemy damage: one factor on the battle state machine's dependencies (`enemyDamageScale`, default 1), multiplied into every damage an enemy action deals to a hero (physical, spell, special), rounded down, never below 1 for a hit that dealt damage.
- Boosts stack on top, as now.

Measurement (scratch, logged in the result): Garland and three zone fights through the balance harness (`tests/helpers/battlePolicies.ts`) with the classic four against the Remix five under the multipliers: win rate and median rounds. The multipliers are the user's (guardrails): they are reported, not tuned, unless a fight becomes unwinnable at its stage level (a real defect).

## 4. Per-class weapon rules

A class record gains `weaponRules?: Record<family | 'other', {attack?: number; hit?: number; crit?: number; hitPercent?: ClassGrowth}>`, set only by the Remix class overlay from `access.yaml` (`rules:`), read in `CombatStats` (`partyAttack`, `partyHitPercent`, `partyCrit`): `attack`, `hit`, `crit` multiply the weapon's own numbers (rounded down); `hitPercent` replaces the class's hit curve while that family is held. The shop comparison and the card's "ATK a->b" read the same functions, so they show the penalised number. The equip, shop and item help lines add "(BSK: off-family)" style text nowhere: the numbers carry it; the card gains one line, "Penalty: BRB BSK" or "Marksman: ARQ RIF", when a party member's class has a rule for the family.

- **Barbarian line** (D-RG10): home families axe and hammer. Other melee families: attack x0.75, hit x0, crit x0.5. Bow, crossbow, musket, pistol (he clubs with them): attack x0.5, hit x0, crit x0. Staff, orb: attack x0.5, hit x0, crit x0.5. Target, measured at level 34: no off-family weapon out-swings his Labrys (1,048); the Masamune falls from 1,520 to about 900.
- **Marksman** (the lines whose primary family is musket or pistol): with a musket or pistol the class uses the hit curve 10 + 3 x (level - 1) (the fighter's). Target: the rifleman's Long Rifle swing rises from 572 to within 25 % of the landsknecht's Holy Lance (931) at level 34, and a gun line's stage weapon is within 25 % of a sword line's at levels 5, 12, 20 and 29.

## 5. Traits

A trait becomes real fields on the record (the `trait` text stays as the help line's wording). No new field is read in Classic data.

| Trait text | Field | Engine |
|---|---|---|
| Bonus against giants / dragons / the undead / aquatic / magical enemies | `bonusVsFamily` | exists (EQ 7.1) |
| Fire | `element: fire` | exists |
| Casts a white spell / a high black spell | `battleSpell` (Blessed Mace: `heal`; Judgement Staff: `fir3`, or the nearest spell ids that exist) | exists (EQ 7.3) |
| Resists ... | `resist` | exists (RP2) |
| Evasion up | `evade: n` on the piece | new: summed in `partyEvade` |
| Magic defence up | `magicDefense: n` | new: summed in `partyMagicDefense` |
| HP up | `stats.hp: n` | new: added to `maxHp` |
| Speed up | `stats.agility: n` | new: added where agility is read for evade, turn order and running |
| Hit up / Crit up / Attack up (bracers, ammunition) | `hit`, `crit`, `stats.attack` on the armour piece | new: added in `partyHitPercent`, `partyCrit`, `partyAttack`; ammunition only while a bow, crossbow, musket or pistol is held |
| Fire / Bonus against ... (ammunition) | `element`, `bonusVsFamily` on the ammunition | new: the held ranged weapon takes them when it has none of its own |
| Poison touch | `onHit: {status: poison, chance: n}` | new: after a hero's physical hit that dealt damage, the enemy status roll (the enemy-side touch rule mirrored) |
| Drains HP on each hit | `drain: pct` | new: the attacker heals pct of the damage dealt |
| Ignores part of the target's defence | `pierce: n` | new: n off the target's absorb |
| Instant kill chance on a weak foe | `slay: {chance: n, maxHp: m}` | new: on a hit, a non-boss enemy at or under m HP dies |
| High crit, Low hit, A crushing blow | none: the numbers say it | |
| Intelligence up, A stat up, songs, potency, devices, bind, cast time, costs, a kill restores points | none yet | stays `pending: trait` where the piece has no other stat; otherwise the trait text gains "(later)" so the card does not promise it |

Numbers: evade +4 per stage step (G1 4 to G8 16 for a cloak or fan), magic defence +5 / +10 / +15 (hat), HP +10 x stage (hide), agility +5 / +10, bracers hit +10 or crit +10, ammunition hit +10, crit +10, attack +4 (fine powder / mythril shot by stage), poison chance 30 of 100, drain 25 %, pierce 20, slay 15 of 100 at 300 HP. All guardrails.

Placement: the pieces that leave `pending` (the six ammunition pieces, and any fan or cloak that was pending) get shop rows at their stage's towns and enter the treasure deal and the drops; `remix_treasure.py` is re-run and the pins moved.

## 6. Files

- New: `assets/data/remix/rules.yaml`, `docs/agents/remix-world.md` section, tests `tests/data/remixRules.test.ts`, `tests/battle/remixWeaponRules.test.ts`, `tests/battle/remixTraits.test.ts`, `tests/scenes/remixParty.test.ts`.
- Remix: `RemixWorld.ts` (rules, `partySize`, multipliers, cutscene text), `remixAccess.ts` (`remixClasses` sets `weaponRules`; the line of a class), `types/remix.ts`.
- Classic files touched (each by a field that Classic leaves unset or a size read from the party): `PartyManager.ts`, `Game.ts`, `SaveManager.ts`, `PartyCreationScene.ts`, `partyCreation/PartyCreationViews.ts`, `battle/partySprites.ts`, `BattlePartyPanel.ts`, `FieldHUD.ts`, `FieldMenuScene.ts`, `PartyPanel.ts`, `FieldLeaderScene.ts`, `ShopDetailPanel.ts`, `ModeSelectScene.ts`, `EnemyAI.ts`, `CombatStats.ts`, `DamageFormula.ts` or `ActionResolution.ts` (on-hit effects, the damage scale), `BattleStateMachine.ts` (the scale dependency; its ceiling is 592), `BattleTrigger.ts`, `Character.ts` (`maxHp`, agility; no new lines: ceiling 280), `types/index.ts` (at 442 of 442: the new item and class fields go into `types/remix.ts`'s `RemixItemFields` and a `RemixClassFields`), `debugParty.ts`, the cutscene loader.
- `tests/data/remixIsolation.test.ts`: the allowlist gains only the files that import a Remix module.

## 7. Checks

1. Classic: `npm run play` green with no Classic test changed except those that pin a moved signature (`partySpritePosition`, `PartyManager` construction); every four-hero pin keeps its number.
2. Unit: the tests of section 6: a fifth hero joins in Remix and is refused in Classic; a taken line is refused; targeting odds for five (25 / 25 / 25 / 12.5 / 12.5 over a seeded run, invariant); XP, gold, enemy HP and enemy damage under the multipliers and unchanged in Classic; each weapon rule and each trait field with an injected RNG; the berserker's best off-family swing under his Labrys; every Remix record's `trait` is either wired (a field of the table), descriptive, marked "(later)" or `pending`.
3. Layout: a test per sized screen that five rows stay inside their window and on the 1920 x 1080 screen.
4. Browser (headless, `?mute=1`): Remix new game through five picks with a greyed line; a five-hero battle (sprites, panel, target cursor on slot 5, a victory showing XP); the field menu, HUD and a shop card with five; a Classic new game still four. Captures under `$TF_WIP_DIR/review/remix-engine/`.
5. The measurement table of section 3 and the swing table of section 4 in the result.

## 8. As built (2026-12-21)

Sections 2 to 7 are the plan as it went to review. Where this section differs, this section holds.

### 8.1 Review fixes (Momus) and what changed from the plan

| Plan | Built |
|---|---|
| A `rules.yaml` file with `frontWeights` | The rules are the `rules:` block of `access.yaml` (`partySize`, `xp`, `gold`, `enemyHp`, `enemyDamage`, `text`, `weapons`). The five-slot weights are a constant of `EnemyAI` (`FIVE_WEIGHTS`), picked by the length of the target list. |
| The party's size read from `game.party.maxSize` | Read from the applied mode (`RemixWorld.partySize`): `Game.resetState` applies the mode first, then builds the party, so the creation screen never reads a stale party. A loaded party keeps its members (`fromJSON`: at least four, or as many as were saved). |
| Enemy HP scaled where instances are built | `remixEnemy` (`src/data/remix/remixBattle.ts`) hands `BattleTrigger` a copy of each enemy record (and each boss form) with HP x1.5 rounded up; the cached record is never written. Classic gets the record itself. |
| A damage scale on the state machine's dependencies | `damageScale` on the copied enemy record, read in `resolveEnemyAttack` and in the hero branch of `executeDamageSpell` (rounded down, at least 1 for a landed hit). `BattleStateMachine.ts` is untouched. |
| XP and gold applied before Boosts | One product with the Boosts (`remixRewards`), applied once in the battle's finish. |
| Marksman for "the gun lines" | The arquebusier line only, with a musket or a pistol. |
| "Other melee families" for the barbarian | Each family is listed in `access.yaml` (three rows); a family that is added later has no rule until it is listed. |
| The Blessed Mace casts | The Seraph's Mace casts `hel2`; the Judgement Staff `fir3`. The Blessed Mace is strong against the undead. |
| `evade`, `magicDefense`, `stats.hp`, `stats.agility` on the piece | One `bonus` object (`hp`, `agility`, `evade`, `magicDefense`, `hit`, `crit`, `attack`), summed over every worn slot by `gearBonus` (`CombatStats.ts`). `currentHp` is clamped to the new maximum when a piece comes off. |
| Ammunition counts with any ranged weapon | Each piece names its families (`ammoFor`): arrows with a bow, bolts with a crossbow, powder and shot with a gun. Its element or family bonus applies when the weapon has none (`strikeTraits`). |
| Slay at 300 HP, "non-boss" | 15 of 100 on a foe whose full HP is 600 or less and that is not proof against death (`protect: death`). |
| HP +10 x stage | Hides: +10, 30, 50, 70, 80. |
| A card line "Penalty / Marksman" | Not built: the card's and the shop's numbers already show the ruled value (the Hammer reads `BRB ATK 14->23`, the Masamune's attack for a berserker reads 37). |
| A Remix text overlay keyed by script id and step | `rules.text`: pairs of (classic text, Remix text) applied by `RemixWorld.reword` to the opening's lines. |
| Help lines | `RemixWorld.describe` writes the wired traits only ("Spear. ATK 22, hit +50, crit 18. Strong vs aquatic.", "Ammunition. Crit +10. With a bow."). A trait that waits for an ability is not named. |

The after-hit traits (`slay`, `drain`, `onHit`) are in `src/battle/weaponTraits.ts`, called from `physicalHit.ts`; a classic weapon draws no random number there, so Classic battles replay as before.

### 8.2 Decisions log

1. **RE1-1.** Five battle places share the four-hero band: feet y 410 to 740 (pitch about 82), x 1380 to 1516. The sprites overlap more than with four; accepted for the turn-based view (the ATB pass lays the party out again).
2. **RE1-2.** Targeting for five: 25 / 25 / 25 / 12.5 / 12.5 % by slot (invariant in the test).
3. **RE1-3.** The marksman rule gives the fighter's hit count, not the fighter's damage: the line copies the thief's strength, so a gun is behind a sword at every stage before the top (table 8.4). The plan's "within 25 %" holds only at level 34. Left as measured (a guardrail); the fix belongs to the Remix stat curves.
4. **RE1-4.** The multipliers are the user's (D-RX46) and are not tuned. Measured (8.3): a Remix five is about level with a Classic four, not harder.
5. **RE1-5.** Pending pieces: 9 remain (instruments, tomes, kits: each needs an ability). The six ammunition pieces and two fans are placed: shop rows, six droppers; `treasure.yaml` regenerated (84 changed chests).
6. **RE1-6.** No dropper: Ogrekiller, Witchfire Bolts, Paper Fan (sold; listed in `remixWorld.test.ts`).
7. **RE1-7.** Saves: a Remix save made before this pass loads with four heroes and stays four (no migration, by the user's ruling of 2026-12-21).
8. **RE1-8.** The progression verifier still models four heroes and Classic prices (section 2.3).
9. **RE1-9.** Debug scenarios: `remix_five_battle`, `remix_five_field`. A Remix scenario's gear is checked against the Remix world in `tests/systems/remixEngine.test.ts` (the cross-file test checks Classic scenarios only).
10. **RE1-10 (follow-up, user 2026-12-21).** A poisoned enemy in Remix loses the lesser of 5 % of its HP and 25 each turn (`rules.enemyPoisonCap`): uncapped, a poison touch took about 590 a turn from the Tusk King. Heroes and Classic keep 5 %.

### 8.3 Multipliers, measured

300 seeds a row, the balance harness's sensible policy. "Remix five": the classic four plus a red mage, enemies at HP x1.5 and damage x1.15. The last column is the same enemies against four heroes (what the fifth hero is worth).

| Fight | Level | Classic four | Remix five | Remix foes, four heroes |
|---|---|---|---|---|
| Garland | 3 | 97 % | 92 % | 48 % |
| Nine pirates | 4 | 100 % | 100 % | 100 % |
| Astos and three | 11 | 58 % | 79 % | 23 % |
| Vampire and three | 14 | 78 % | 86 % | 39 % |
| Lich and two | 17 | 65 % | 50 % | 10 % |
| Ashen Queen | 23 | 77 % | 79 % | 44 % |

Median rounds rise by one or two. No fight is unwinnable at its level.

### 8.4 Weapon rules, measured

Expected swing as in `REMIX_PLACEMENT_PLAN.md` 13 (absorb 20, evade 60).

- Berserker, level 34: Labrys 1,048, Titan's Maul 978, Ogrekiller 950, Masamune 903 (1,520 without the rule), Ragnarok 888. His home families hold the top three places.
- Rifleman with the Long Rifle, level 34: 852 with four hits (572 with three before the rule); the landsknecht's Holy Lance 931, the dragoon's 1,091.
- A gun against a warrior's stage sword at levels 5, 12, 20, 29: 20 / 48, 76 / 121, 202 / 295, 529 / 671 (RE1-3).

### 8.5 Checks run

- `npm run play` green; `tests/systems/remixEngine.test.ts` (15 tests) and `tests/scenes/remixFiveLayout.test.ts` (every weapon and armour card with five member lines: worst step 27 px, inside the panel).
- Browser (headless, 1280 x 720 captures under `$TF_WIP_DIR/review/remix-engine/`): mode select, five creation slots with the taken line greyed, a five-hero battle (sprites, HP panel, turn list, a round), the field HUD, the field menu and a shop card with five. No console warning.
- Not done: the four-hero choreography tests over the five-slot table (the five-slot positions are pinned in the engine test instead); a browser run of a Classic new game (the unit test pins four); a layout test of the field menu, HUD and leader window (seen in the browser only).
