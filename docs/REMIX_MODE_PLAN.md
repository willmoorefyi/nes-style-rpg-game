# Remix mode: ATB combat, class abilities and item limits (pass RX)

Status: proposal only, written 2026-11-29 and rebased on `mainline` 2ef33e2e (the earlier base ba3b8ced, then 088995f3 with the classic-gaps pass CG, `docs/CLASSIC_GAPS_PLAN.md`, then the PT3 pass of rooms, harbours, ranges and beds). Sections 18 and 19 map the two review rounds to their fixes and sections 20 and 21 list the rebase changes. This pass changes no code, data or test. Every number below is a starting value for simulation, not a measured result. File sizes are from `wc -l` and `tests/data/fileCeilings.test.ts` at 2ef33e2e.

User request (summary): a "Remix" mode chosen at new-game start, with Classic left as it is. Remix changes mechanics, mostly combat, with ideas from the later games of the series and more variety between classes. Combat becomes Active Time Battle (ATB), where agility earns turns and each hero shows where it stands in its turn. Every class gets a distinct ability, where spellcasters keep magic and promoted classes either strengthen the base ability or change the verb. Items get recharge times and class limits so late-game item spam stops. The user also asks for an evaluation of other changes that rebalance and modernise the game, and for a job system update that keeps Classic intact.

## 0. Summary and recommendation

We recommend building Remix as a second battle engine under `src/battle/remix/` with its own scene driver, selected once at new game by `Game.mode`. Classic code paths, data files and tests stay untouched. Section 3.4 lists the nine classic files that gain a few lines each, and a guard test fails the build if any other classic module imports the remix engine or reads `assets/data/remix/`. The world, quest, maps, story and shop stock stay identical in version 1, so the progression verifier and the curve model remain classic-only and valid for both modes.

ATB gives each combatant a gauge that fills at a rate set by compressed agility (section 4). The exponent 0.45 keeps a level-40 ninja at 2.0 times the turn rate of a level-40 warrior instead of 4.8 times. There is no party speed cap. Bosses act at a tempo derived from the party's mean turn rate, so a boss still acts once per average hero base turn, as in a classic round, and party Haste or Rage still raises the hero-to-boss action ratio. Wait mode is the default. Because the clock also stops during animations, Wait mode plays as a charge-time battle (CTB) with an ATB look, and section 4.4 says so. Every hero gets a gauge in the party panel, and a timeline strip replaces the turn list and shows the next eight predicted actors.

All 62 classes receive a menu and, except the five pure casters, an ability record (sections 6 and 7). Copy classes keep inherited magic where it fits their theme and lose it where it does not (section 7.3). The 25 copy pairs get their own stat deltas and weapon families (section 8), which ends the exact-copy arrangement in Remix only, as the 2026-11-27 ruling allows.

Items get a party-wide cooldown per item id and a proficiency tier per class (section 10). Only hi-potion, ether and phoenix down are advanced. Potion, antidote and soft stay open to everyone.

Pass CG gave Classic the NES rules for ambush and first strike, enemy touch statuses, confusion, mute blocking items, charge caps and learn lists. Remix reuses those modules and does not fork them (sections 4.2, 4.3, 6.3 and 7.3).

The work splits into eight phases, RX0 to RX7 (section 13), each with measurable acceptance criteria. The decisions the user must make before RX1 are in section 17.

## 1. Goals and non-goals

Goals. Remix plays differently from Classic in combat, with turn pacing driven by agility, a distinct verb per class and a limit on consumable use. Classic stays byte-identical in behaviour. A new player picks either mode at new game and never meets the other mode's rules. Balance work stays testable with the existing seeded-policy approach.

Non-goals for version 1. No change to maps, quest order, story flags, enemy rosters, encounter tables or shop stock. No new playable classes. No class switching. No change to the level cap of 50 (`ExperienceTable.ts:5`) or the progression bands.

## 2. Decisions

| Id | Decision | Reason |
|----|----------|--------|
| D-RX1 | Mode is chosen at new game, fixed for the playthrough, stored as `SaveData.mode`. A missing value reads as classic. `Game.mode` holds it. | One mode per save keeps both rule sets testable. |
| D-RX2 | Remix data lives in overlays under `assets/data/remix/*.yaml`. No classic data file changes. The overlay loader lives in `src/battle/remix/remixData.ts`, not in `DataLoader`. | The classic suite and verifier read the classic files. The guard test then has no exception for the loader. |
| D-RX3 | Remix gets its own scene driver `RemixBattleScene` that reuses the battle display modules. `BattleScene.ts` (542 of 594 lines) gains no remix branch. | BattleScene cannot take an engine switch. A shared interface needs a line-neutral extraction pass first. |
| D-RX4 | The remix engine is `src/battle/remix/` with `AtbClock`, `RemixBattleMachine`, `AbilityExecutor`, `ItemCooldowns`, `RemixStatusTracker`, `reactions`, `targeting` and `partyActors`. It calls the existing resolution modules and edits none of them. | BattleStateMachine is 587 of 592 and SpellExecutor 302 of 314. They have no room. |
| D-RX5 | Zero PixiJS in `src/battle/remix/`. Tests drive it with a fixed `dt` and an injected RNG. | Same rule as `src/battle/` today. |
| D-RX6 | Fill time is `T0 = min(8, 11.5 / agi^0.45)` seconds. There is no party speed cap. The rate pipeline has a fixed order (section 4.1). | The exponent already compresses the spread. A cap punishes the fast member and does not stop lapping. |
| D-RX7 | A boss has `remix.tempo`. Its base fill time is `tempo / r_mean`, where `r_mean` is the mean unmodified base rate (`r0`) of the living heroes. The boss's own modifiers and statuses then apply to its rate. Non-boss enemies use the agility formula. | Chaos agility 160 would act every 1.17 s. A fixed boss time gave 9 hero actions per boss action against 4 in classic. Using base rates keeps party Haste, Rage and Slow meaningful against bosses (section 4.8). |
| D-RX8 | Remix defines Haste, Slow and Stop as remix-only statuses in a seconds-based tracker. FAST and SLOW cast Haste and Slow in Remix and do not apply their classic plus or minus 10 agility. | A flat 10 agility moves a warrior by 64 % of its rate and a level-40 ninja by 2 %. |
| D-RX9 | Wait mode is the default and Active mode is a Config setting. | Wait suits long menus. Active suits players who want pressure. |
| D-RX10 | Heroes whose gauge fills join a ready queue in fill order. The cursor goes to the first and a key cycles the rest. | Standard ATB feel. |
| D-RX11 | Gauges and cooldowns advance only while no action animation plays. One action animates at a time. | Deterministic order and no overlapping animations. |
| D-RX12 | A spell of level 4 or higher takes a cast time as a share of the caster's fill time: L4-5 25 %, L6-7 50 %, L8 100 %. | Big spells gain weight and interrupters gain a job. |
| D-RX13 | Menu is Fight, Ability, Magic, Item, Defend, built per class from the table in section 7.3. Run is a held key. | Pure casters have no Ability row. A held Run key keeps the menu short. |
| D-RX14 | Abilities cost no MP and no charges. Each has a cooldown counted in its user's own turns. Some have a cast time, and channels continue until changed or broken. | Cooldowns pace each class without a second resource bar. |
| D-RX15 | Version 1 has two abilities per class line: the base ability and the promoted (expanded) ability, swapped in at the optional promotion (S19). There are no level tiers. How abilities grow later, and how that growth is earned (side quests, town missions, teachers), is a later design pass (user ruling, 2026-12-03; section 5.3). | Level tiers made large, unreviewed jumps (an all-enemy Jump at level 32). Growth tied to the world suits the game better. |
| D-RX16 | Remix replaces the original's spell charges with an MP pool per caster, refilled by MP items that Remix shops sell (user ruling, 2026-12-01). Ethers become MP reloads with item cooldowns. Classic keeps charges. | A high-level caster party with bought MP reloads can beat very high-level monsters. Section 23 balances the abilities against that. |
| D-RX17 | The 25 copy pairs get integer base and growth deltas on the real stat names and a weapon family tag. Classic keeps exact copies. | Follows the 2026-11-27 ruling. |
| D-RX18 | Item cooldowns are per item id, party-wide, in battle seconds, and start when the player confirms the item. A cancelled or interrupted use refunds the cooldown. | Two heroes cannot queue the same potion in Active mode. |
| D-RX19 | Superseded 2026-12-03 by D-RX38. Standard consumables (Potion, Hi-Potion, Ether, Hi-Ether, Phoenix Down, Antidote, Soft) have no class limit in Remix. Each keeps its item cooldown. | Broadens who can heal late in the game. |
| D-RX20 | Withdrawn 2026-12-03: with no consumable limits there is no lock-out to flag, and the party-check overlay is dropped. | |
| D-RX21 | A gauge delay or interrupt cannot stack on the same target until it completes one full fill. Bosses take half delays. | Six classes touch gauge delay. |
| D-RX22 | Remix balance has its own suite under `tests/balance/remix/`. The quest verifier does not read the mode. | Classic proofs stay valid. |
| D-RX23 | Passives and the cross-class passive slot are optional (RX7). | Scope control. |
| D-RX24 | Remix save data is one `mode` field plus flags in the existing `flags` record (section 6.7). A `remix` block is added only in RX7. `mode` joins `SaveData` through a module augmentation in `src/types/remix.ts`, so `types/index.ts` gains no line. | `SaveManager` is 224 lines and `types/index.ts` is 441 of 442. |
| D-RX25 | Defend halves damage taken until the actor's next turn and sets the gauge to 25 % instead of 0. | A 50 % refund would copy Quickdraw and devalue Focus. |
| D-RX26 | Target filters, taunt and untargetable states reach `EnemyAI` and `BossAI` through a wrapper that passes a filtered party list. Neither file is edited. | Both pick targets from the list they receive. |
| D-RX27 | Pets, devices and raised dead are party-side actors with their own data, AI policy, targeting and end rules (section 6.5). | Eight abilities need them. |
| D-RX28 | Copy classes keep inherited magic where it fits their theme and lose it elsewhere. A promoted class never has less magic than its base. | Section 7.3 lists every class. |
| D-RX29 | Random battles reuse the classic opening roll (`openingFor` in `openingRound.ts`, pass CG-4) and map its result onto gauges: a surprised party starts at 0 and the enemies at 100, a first strike gives the party 100 and freezes the enemy gauges until every living hero has taken one turn. A normal opening starts gauges at a random 0 to 40. | The classic code now has the roll, the formation rates and the messages. Remix keeps one rule set (section 4.3). |
| D-RX30 | A boss form change cancels any pending cast of the old form and sets the new form's gauge to 100. | Section 4.7. |
| D-RX31 | The classic status rules of pass CG apply in Remix unchanged: touch statuses, confusion, the battle-end rule (`leaveBattle`), the hero recovery rolls, MUTE blocking Item, and a party all fallen or stone being defeated. Remix calls the classic modules and adds Haste, Slow and Stop only. | One rule set per status. The CG rules were measured and re-baselined (CG decisions D-CG1 to D-CG3, D-CG13, D-CG17, D-CG24). |
| D-RX32 | `maxCharges` and `learnBy` apply through the derived class registry. A trimmed copy class may learn only spells inside both its remix cap and its source class's `learnBy` list. | Section 7.3. |
| D-RX33 | Revised 2026-12-03 (section 10.5). Magical items, the worn `battleSpell` items, are the only items with a class limit, set by role. Healing items go to the healers, arcane items to the mage lines, martial items to the fighters who can equip them. An invocation costs half the spell's cost from the user's pool, or 1 fill of recovery for a user with no pool. At most twice per battle per item, on its 45 s cooldown. | Keeps the Heal Staff a healer's tool, not everyone's free loop. |
| D-RX34 | One ability-point pool per hero, named by class (Magic, Faith, Spirit, Souls, Bond, Ingenuity, Charge, Rune, Powder, Salvo, Zeal, Reagents, Time). Spells and magical abilities draw from it. Ethers refill any pool (user, 2026-12-03, section 5.5). | One mechanic, a coat of paint per class. |
| D-RX35 | Repertoire abilities (dances, songs, totems, shapes, hexes, airship attacks, remedies, companions, undead servants, absorbed spells, studied specials) keep a learned list in save flags. Version 1 ships the starter entries. More are learned through side quests and town missions in a later content pass, or by defeating or absorbing the source (section 5.6). | The user's growth model: abilities grow through the world, not by level. |
| D-RX36 | Remix only: the barbarian and berserker have two weapon slots and no shield or hands slot. Both weapons strike in one Fight, the off hand at x0.75. | User, 2026-12-03: the offensive class. |
| D-RX37 | Only the six mage lines (white, black and red mage and their wizards) cast spells in Remix. Every other class loses its spells, Classic is unchanged, and Spell Mastery is dropped. Mages learn spells by reading spell books, sold in shops and found later in the game (section 5.4). | User, 2026-12-03: clear identities, and hybrids no longer outclass the casters. |
| D-RX38 | No class limits on standard consumables (supersedes D-RX19 and D-RX20). | User, 2026-12-03. |
| D-RX39 | The cleric and paladin learn Faith abilities by praying at a chapel and paying a tithe, a different ability at each chapel (section 5.6). | User, 2026-12-03. A late-game gold sink. |
| D-RX40 | The ninja keeps a pool (Ki) and gains Ninjutsu, a repertoire of ninja techniques, in place of black magic (section 7.6). | User, 2026-12-03. |
| D-RX41 | Remix replaces Classic's slot targeting (4/2/1/1 by party order, `EnemyAI.FRONT_WEIGHTS`) with front and rear rows. Front: target weight 2, physical damage dealt and taken x1. Rear: target weight 1, physical damage dealt and taken x0.5. Spells and ranged attacks ignore rows (section 4.10). | User, 2026-12-03, after the later games of the series. |
| D-RX42 | Melee attack abilities take the rear penalty. Ranged attacks, Jump, spells and non-damage abilities don't. | Ranged classes and the dragoon earn a rear-row role (4.10). |
| D-RX43 | Two new random-battle openings: Back Attack (rows swap for the battle) and Surrounded (no rows, enemies on both sides), plus the party's Flank as the good counterpart. All three come from the classic CG-4 roll (4.10). | User, 2026-12-03. |
| D-RX44 | A Remix party has 5 heroes (Classic keeps 4). | User, 2026-12-03: more room for support classes and party-wide abilities. |
| D-RX45 | A Remix party holds at most one hero of each class line: a base class and its promotion count as one line, so two warriors, or a warrior and a knight, can't both join. Classic keeps free picks. | Forces a mixed party, which raises the value of support and party-wide classes. |
| D-RX46 | Remix multiplies battle XP and gold by 1.25, enemy HP by 1.5 and enemy damage by 1.15 (physical attacks, enemy spells and specials), as an overlay before Boosts. RX1 measures them (user, 2026-12-03: raise the challenge). | XP is shared among the living, so 5 heroes would each level 20 % slower without the XP change. The user judges a fifth hero to be worth more than 25 %, so enemies get more than the 25 % that would only offset it. |

## 3. Mode and architecture

### 3.1 Mode selection and save

> Superseded in part by pass RP (`docs/REMIX_PLACEMENT_PLAN.md` D-RP8, section 2): the field is `gameMode` (`Game.gameMode`, `SaveData.gameMode`) and the dev URL key `?gamemode=remix`, because `mode` already names the party's field mode; the mode select applies the mode itself.

`TitleScene` (137 lines) pushes a new lazy scene `modeSelect` before `partyCreation` when the player chooses New Game. The scene shows Classic and Remix with a two-line description of each and sets `Game.mode`. `PartyCreationScene` is at exactly 250 lines and stays untouched. It ends with `switchTo('exploration')` (line 241), so the one-time party check is pushed from the Remix `exploration` factory registered in `main.ts` (section 3.4). `Game.resetState` sets the mode from the screen, `restoreState` reads it from the save, and a battle retry keeps it. A save without the field loads as classic. The Debug menu gains `?mode=remix`.

### 3.2 Data overlays

> Superseded in part by passes RG and RP: `assets/data/remix/items.yaml` holds the Remix gear records, with `access.yaml`, `shops.yaml`, `treasure-rules.yaml`, `treasure.yaml` and `drops.yaml` beside it (`docs/agents/remix-world.md`); the loader is `src/data/remix/RemixWorld.ts`. Section 3.4's list of classic files is amended in `REMIX_PLACEMENT_PLAN.md` 12.

All remix content sits under `assets/data/remix/`, loaded by `src/battle/remix/remixData.ts` only when `Game.mode` is remix.

| File | Contents |
|------|----------|
| `atb.yaml` | The constants of section 4. |
| `abilities.yaml` | One record per ability (schema in section 6.1). |
| `classes.yaml` | Per class: ability ids, stat deltas, spell caps, weapon family, `itemTier`, passive ids. |
| `items.yaml` | Per item id: cooldown seconds, tier, optional carry cap. |
| `enemy-speed.yaml` | `remix.tempo` for bosses. |
| `families.yaml` | Weapon family tag per existing item id. |
| `actors.yaml`, `steal.yaml`, `mix.yaml` | Party-side actors, steal overrides and Mix recipes (section 6). |

A sibling of `tests/data/crossFileValidation.test.ts` checks that every class, item, spell and enemy id in an overlay exists in the classic files. Class overrides produce a derived class registry (pure function, copies only) that `Game` holds in Remix. RX0 audits the 11 files that reference the registry and picks the narrowest swap point.

### 3.3 Engine layout

`AtbClock` is pure. It holds gauges and rates, advances by `dt` and returns the combatants whose gauge reached 100. `RemixBattleMachine` owns the battle flow. It takes a command for a ready actor, resolves it through `AbilityExecutor` or the classic resolution modules (physicalHit, DamageFormula, SpellExecutor, ItemEffects, StatusEffects, StatusTick, attackStatus, confusion, openingRound, bossForms, enemyHp), applies the post-action checks (boss phases, deaths, ticks, victory, defeat) and resets the gauge. `RemixBattleScene` lives in `src/scenes/battle/remix/` and composes the existing display modules. `BattleTrigger` picks the scene by `Game.mode`.

### 3.4 Classic files touched

| File | Lines now | Limit | Change | Added lines |
|------|-----------|-------|--------|-------------|
| `src/core/Game.ts` | 207 | 250 guideline | `mode` field, `resetState` and `restoreState`, derived class registry in Remix | 16 |
| `src/types/index.ts` | 441 | 442 pinned | None. New `src/types/remix.ts` holds `GameMode` and the remix types and adds `mode` to `SaveData` by module augmentation (the CG pass used `src/types/classic.ts` the same way). One added line would fit exactly and leave no headroom | 0 |
| `src/systems/SaveManager.ts` | 224 | 250 guideline | write and read `mode` | 8 |
| `src/systems/BattleTrigger.ts` | 220 | 250 guideline | pick the scene by mode and pass the remix config. The classic roll (`openingFor`, `BattleConfig.opening`) is already there and is reused | 12 |
| `src/scenes/TitleScene.ts` | 137 | 250 guideline | push `modeSelect` | 4 |
| `src/scenes/ConfigScene.ts` | 131 | 250 guideline | Wait or Active, enemy order on the timeline, reduce flashes | 12 |
| `src/core/Settings.ts` | 101 | 250 guideline | three remix settings | 10 |
| `src/systems/DebugScenarioLoader.ts` | 153 | 250 guideline | `mode` key and `?mode=` | 8 |
| `src/main.ts` | 105 | 250 guideline | register `modeSelect` and the remix scene | 5 |
| (withdrawn 2026-12-03) `PartyCheckOverlay` | | | Not needed since D-RX38 | 0 |

The table lists nine existing classic files and one new file. The RX0 audit of the 11 files that reference the class registry may find more classic files to touch. Any file it adds is appended to this table and to the guard test's allowlist before it is edited. `AGENTS.md` now gives save version 6, which matches `SaveManager.ts:27` (`STEPS_SAVE_VERSION`). Its known-exceptions line still lists `BattleStateMachine.ts` at 566 and `BattleScene.ts` at 541. The real figures are 587 (ceiling 592) and 542 (ceiling 594). This pass does not edit `AGENTS.md`. The file `types/index.ts` at 441 of 442 and `SpellExecutor.ts` at 302 of 314 match it. The `SpellExecutor.ts` ceiling is pinned in `tests/battle/spellEffectsLate.test.ts:233-234`.

Not touched: `BattleScene.ts` (542 of 594), `BattleStateMachine.ts` (587 of 592), `SpellExecutor.ts` (302 of 314), `PartyCreationScene.ts` (250), `bossForms.ts`, `BossAI.ts`, `EnemyAI.ts`, `StatusEffects.ts`, `StatusTick.ts`. Every new file stays under 250 lines.

### 3.5 Classic isolation tests

A static test walks the import graph. Only the nine existing files in section 3.4, the new overlay and the remix directories may import from `src/battle/remix/` or `src/scenes/battle/remix/`, and the test lists them by name. Remix modules may import classic modules, so the dependency runs one way. A second test fails when any module outside those files names the `assets/data/remix/` path. A third test runs the classic Chaos (400 seeds) and Garland runs with the mode forced to classic and compares their hashes to the values on `mainline`. The existing tests stay unmodified.

## 4. Active Time Battle

### 4.1 Gauge and speed

Each combatant has a gauge from 0 to 100. The rate pipeline runs in this order, and every constant is in `atb.yaml`.

1. Agility `a` is the stat the classic turn order reads (`TurnOrder.ts` uses `agility x (1 + rng)`). FAST and SLOW do not change it in Remix (section 4.2).
2. Base fill time `T0 = min(8, 11.5 / a^0.45)` seconds and base rate `r0 = 100 / T0` per second.
3. Additive modifiers `m` are summed and clamped to [-0.4, +0.6]. Values: Program +0.25 (with exposure), Sing Tempo +0.15, Wolf +0.15, Testudo -0.15.
4. Status multiplier `s` is Haste 1.5 times Slow 0.67 (both together give 1.005). Stop sets the rate to 0.
5. Rate is `r0 x (1 + m) x s`, then clamped to at most 2.5 times `r0` and, unless stopped, at least 0.3 times `r0`.

Pinned fill times for the acceptance tests (T0, seconds):

| Party | Member | Agility | T0 (s) |
|-------|--------|---------|--------|
| Level-1 party | warrior | 5 | 5.57 |
| | thief | 15 | 3.40 |
| | white mage, black mage | 8 | 4.51 |
| | red mage | 10 | 4.08 |
| `chaos_forms` (level 40) | knight | 45 | 2.07 |
| | ninja | 213 | 1.03 |
| | master | 88 | 1.53 |
| | white wizard | 49 | 2.00 |
| Mid-game | any member | 30 | 2.49 |

A level-40 ninja fills 2.0 times as fast as a level-40 warrior (1.03 s against 2.09 s at agility 44). A level-1 thief fills 1.6 times as fast as a level-1 warrior. An all-warrior party has equal fill times, which is correct. A level-1 goblin (agility 6) fills in 5.1 s against the warrior's 5.6 s, so early enemies act about as often as heroes, as in a classic round. The match weakens later. Enemy agility tops out at 29 (2.53 s) for non-boss records, while a level-30 thief has agility 131 (1.28 s) and a level-30 warrior 34 (2.35 s). Late enemies then act about as often as the slowest hero and half as often as the fastest. Section 12 adds a zone check, and open question 17 asks whether to accept the shift or add a non-boss `enemyTempo` multiplier. Fill time counts battle time, which the Boosts battle speed scales (section 4.4).

### 4.2 Statuses and modifiers

The classic `StatusEffect` has nine members: poison, stun, sleep, blind, silence, death, stone, fear and confuse (`StatusEffects.ts:1`, confuse added by CG-9). Their durations count owner turns and tick at the start of the owner's turn (`StatusEffects.ts:54-71`). Remix keeps all nine in the classic `StatusTracker` with the same own-turn counts and the same battle-end rule: only death, stone and poison outlast a battle (CG-1, `leaveBattle`). The Remix machine calls `leaveBattle(currentHp <= 0)` for every hero at victory, escape and defeat, as `BattleStateMachine.finish()` does.

New remix statuses live in `RemixStatusTracker` (`src/battle/remix/remixStatus.ts`), which counts battle seconds and stops with the clock.

| Status | Effect | Source | Duration |
|--------|--------|--------|----------|
| Haste | rate x1.5 | FAST spell | 40 s |
| Slow | rate x0.67 | SLOW spell | 30 s |
| Stop | rate 0, no turn lost | none in version 1 (the 2026-12-03 Chrono redesign dropped it). Kept in the tracker for later abilities | 10 s |

FAST (`buff_speed`, +10 agility for the whole battle, `SpellExecutor.ts:34`) and SLOW (`debuff_speed`, -10 agility, `SpellStatus.ts:21`) are intercepted by a remix spell router before `SpellExecutor` runs. The router applies Haste or Slow, rolls the same hit chance the classic debuff uses (the formula is pinned equal by a test against `applyDebuffSpell`) and skips the agility change. Classic spells all run through the classic code.

Stone freezes the gauge and nothing wakes it. Sleep and stun do not freeze the gauge. The gauge fills, the turn is lost, `startTurn` ticks the classic tracker and the recovery roll runs (`StatusTick.ts:72-91`), and the gauge resets to 0. This is the classic order, and it avoids a sleeper that can never reach its wake roll. A hit does not wake a sleeper, as in classic. The rolls are the classic ones (`recovers`, `StatusTick.ts:27-30`). A paralysed hero recovers at 25 % per lost turn (`HERO_UNSTUN_CHANCE`, `:20`), a sleeping hero wakes when rand(0..80) is below its maximum HP, and an enemy keeps the current-HP roll for both. Fear rolls at turn start. Poison ticks at the end of the owner's turn. A combatant at 0 HP has no gauge.

Confusion (CG-9) affects enemies only, since heroes are never confused. It has no duration and ends with the battle. It runs per own turn, as in classic. When a confused enemy's gauge fills, the sleep and stun check runs first. Then the machine calls `confusedCommand` (`confusion.ts`): the enemy recovers with 25 % and loses the turn ("came to its senses"), otherwise it casts FIRE on a random living enemy of its own side, itself included (`castConfusedFire`). The last enemy killing itself ends the battle at once, as in classic (D-CG13). Confusion gives no rate change.

MUTE blocks the Item command in Remix as in classic (CG-1, D-CG1). The classic code disables the Item row for a silenced hero (`BattleListMenus.canOpenItems`) and a consumable queued by a silenced hero says "is silenced!" and uses nothing (`BattleStateMachine.ts:526`). In Remix a hero who becomes silenced between confirming an item and its resolution loses the use. The reservation is released and the item cooldown is refunded (D-RX18). The item row shows "Silenced" ahead of "Needs item training". Silence does not block abilities in Remix, which are not spells. It blocks Magic and Item only. A Program rule with an item or spell action is skipped for a silenced hero.

Field poison (CG-6, 1 HP per step, never below 1) stays as in Classic in both modes. Remix leaves the field unchanged.

### 4.3 Start of battle

Classic now rolls an opening for random battles (CG-4). `BattleTrigger` calls `openingFor(random, canRun, leader, enemies, rng)` and passes the result as `BattleConfig.opening`. The roll is S = (leader agility + luck) / 8 and V = rand[S, 100] + S - rate, where the rate is the formation's highest `surprise` in `enemies.yaml` (default 4). V of 10 or less means surprised and V of 90 or more means a first strike. Boss, scripted, guard and no-run battles never roll. Remix reuses this module and maps the result onto gauges:

| Opening | Party gauges | Enemy gauges | Run |
|---------|--------------|--------------|-----|
| Normal | random 0 to 40, weighted by `rate / maxRate` | same | classic rule |
| Surprised | 0 | 100 | classic rule |
| First strike | 100 | frozen at 0 until every living hero has taken one turn (a turn lost to sleep or stun counts) | certain until the freeze ends |

A surprised party acts after every enemy has acted once. The clock stops during each animation (D-RX11), so ready enemies act back to back, ordered by agility then slot, before any party gauge moves. This matches the classic round 1, where the party enters no commands and the enemies act. The opening lines "Monsters strike first!" and "Chance to strike first!" come from `openingLine`. The measured classic rates are reported and not pinned (D-CG27: a warrior leader at rate 4 is ambushed 13 % of the time at level 1 and 0 % from level 30). The Remix test pins only that Remix and Classic call the same function with the same inputs.

### 4.4 Wait and Active

Wait mode stops the clock while a menu is open and while an action animates (D-RX11). A hero's turn is therefore a decision with no time pressure, and the only real-time element left is the order of fills. Wait mode plays as a charge-time battle with ATB gauges as its display. Active mode keeps the clock running during menus. Animations still stop it in both modes.

| State | Wait clock | Active clock |
|-------|------------|--------------|
| No menu, nothing animating | runs | runs |
| Command, target or item menu open | stops | runs |
| Action animating | stops | stops |
| Interlude or form change playing | stops | stops |
| Cast pending (caster's second bar) | runs | runs |
| Pause key pressed | stops | stops |

Interaction rules:

- **Ready queue.** Ready heroes queue in fill order. The cursor goes to the first. A key cycles through the rest.
- **Pass.** A Pass key moves the ready hero to the back of the queue and keeps its gauge at 100. A hero cannot pass twice in a row unless it is the only ready hero. When the only ready hero passes, its menu closes and the clock runs until the next gauge fills, in both modes.
- **Cancel.** Cancel inside a submenu returns to the root menu of the same hero. Cancel at the root does nothing in Wait mode and cycles to the next ready hero in Active mode.
- **Channels and Program.** A channeling or programmed hero acts when its gauge fills with no menu. Holding the Change key as the gauge fills opens the menu and breaks the channel.
- **Pause.** A Pause key stops every clock in both modes.
- **Boosts.** Battle speed x2 and x4 scale animations in both modes. In Wait mode it also scales the gauge clock, since the clock only runs when the player is not deciding. In Active mode the gauge clock ignores battle speed, so a x4 setting cannot raise pressure past what the player chose. Config shows this as a one-line note.
- **Run.** A held key fills an escape bar over 1.5 s. The classic success rule applies when it completes (`BattleStateMachine.ts:477`). `canRun` false still refuses and the Escape boost still makes it certain. During a first strike's enemy freeze the escape bar completes at once and Run succeeds (`runAlwaysSucceeds`).

### 4.5 Cast time and interruption

A spell or ability with a cast share shows a second bar on the caster. The action resolves when the bar fills and the caster's own gauge holds meanwhile. Stun, sleep and silence cancel the cast, as do Purge, Shield Bash and Void. A cancelled cast spends no charge and returns the caster's gauge to 0. A boss form change cancels the old form's pending cast (D-RX30). Enemy casts show the spell name and a bar above the enemy.

### 4.6 Visuals and accessibility

| Element | Behaviour |
|---------|-----------|
| ATB bar in the party panel | One bar per hero under the HP row, with tick marks at 25 % steps and the word READY when full. A cast bar overlays it. Haste shows an up arrow and Slow a down arrow beside the bar. |
| Timeline strip | Replaces `TurnList` in Remix. Shows the next eight predicted actors as icons with a letter code for the actor type and a cast marker where an action lands. It recomputes after any change to a rate, delay or cast. |
| Active hero marker | The existing `ActiveHeroMarker` points at the hero whose menu is open. Queued heroes show a numbered pip. |
| Enemy gauges | Hidden. Enemy slots on the timeline are visible, with a Config option to hide them. |

The timeline predicts by simulation. For each combatant it computes the time to full from the current gauge and rate, repeats at one fill time per action, adds cast shares for known queued actions, merges the lists by time and takes the first eight. It assumes current statuses and no deaths. Cost is the combatant count times eight.

Accessibility rules. Nothing relies on colour alone: gauge state uses tick marks and text, statuses use shapes with letters, timeline icons carry shape codes. The READY flash is local to the bar, at most 3 flashes per second, and a "Reduce flashes" setting turns it into a steady outline. No effect flashes the full screen. The Pause key works at any time.

### 4.7 Round concepts

Classic code uses the round as a clock. Remix replaces it with the turn boundary, which is the moment an actor's gauge is full and before it acts.

| Classic concept | Remix definition |
|-----------------|------------------|
| `prepareRound` and `roundFormChange` (`BattleStateMachine.ts:292`) | Run `checkBossPhases` at every turn boundary. A form reached by damage changes right after the action that reached it. |
| `turnNumber`, incremented per round (`BattleStateMachine.ts:292`), passed to `selectAction` (`:304-305`), to `BossAI` conditions (`BossAI.ts:13`) and to the form context (`bossForms.ts:42`) | The acting enemy's own action count, starting at 1. A pattern condition such as "turn 3 or later" then means after that enemy's second action. The form context's `turn()` returns the changing boss's count. |
| Enemy command generation at round start | Each enemy chooses when its own gauge fills, so there is no pre-chosen queue. |
| Item reservation per round (`ActionResolution.ts:54`, `BattleStateMachine.ts:285`) | An item is reserved when the player confirms it and consumed when the action resolves. A cancelled or interrupted use releases it. A second hero cannot choose an item whose reserved count equals the stock. |
| Cooldown start | At confirm (D-RX18), refunded on cancel. Ability cooldowns start when the action resolves. |
| Non-form gated phase (F3 crack) | Crossed at the next turn boundary after its floor is reached. The F4 floor applies only after the crack played. |
| `arrivalTurn` | The new form's gauge is set to 100 and it chooses its action at once. The old "re-chosen queued slots" step is removed. `FormContext.queue` returns a scratch list that the machine reads for the new form's first command. |
| A Chaos cast in progress across a form change | The pending cast is cancelled with no spell effect, no charge and no message. Hero casts aimed at the boss slot stay valid because the slot keeps its index. |
| Phase `hits` and `attack` overrides, floors `ceil(t x pool)` | Unchanged. They live in `enemyHp.ts` and `bossForms.ts`. |
| Interludes | Play at the change, and the clock stays stopped. |
| Opening round (CG-4: `skipsEnemyTurns`, the surprised party's skipped commands, `runAlwaysSucceeds`, all keyed to round 1) | Gauge starts and the first-strike freeze of section 4.3. |
| Confusion, checked when an enemy's command is queued at round start (`BattleStateMachine.ts:302`) | Checked when the enemy's gauge fills, after the sleep and stun check (section 4.2). |
| Touch status that cancels a queued command (sleep, stun, stone) | The hero's pending cast or channel is cancelled and an open menu closes. A ready hero who falls asleep loses the turn at its turn boundary. |
| Defeat check in `resolveRound` (`BattleStateMachine.ts:554`: no living hero, or every living hero stone) | Checked after every action. Party-side actors never count. |
| Round count in balance tests | Party turns, meaning actions taken by living heroes. |

### 4.8 Enemies and bosses

Non-boss enemies use `T0` from their agility and act through `EnemyAI` when the gauge fills. A boss record carries `remix.tempo` in `enemy-speed.yaml`. Its fill time is

`T_boss = tempo / r_mean`

where `r_mean` is the mean of the living heroes' base rates `r0` (step 2 of section 4.1, before any modifier or status), in actions per second. `r_mean` is recomputed only when a hero falls or revives. At tempo 1.0 the boss acts once per average hero base action, which is what a classic round gives (one boss action against four hero actions).

The boss's own rate then runs the same pipeline as any combatant: its additive modifiers, its Haste, Slow and Stop, and the clamps of section 4.1. Gauge pushes and delays from heroes affect the boss's gauge at half strength (D-RX21). Because `r_mean` ignores hero modifiers, Haste on the party raises hero actions per boss action (from 4.0 to 6.0 at x1.5), Rage and songs do the same, and a Slowed party or Testudo lowers it. Slowing or stopping the boss lowers its actions in the same way. A unit test pins this: Haste on all four `chaos_forms` heroes raises the measured hero actions per Chaos action from 4.0 to 6.0 within 0.2.

Arithmetic for the pinned level-40 `chaos_forms` party. Rates are `1 / T0`: knight 0.483, ninja 0.970, master 0.652, white wizard 0.501 per second. The sum is 2.606 and the mean is 0.651. `T_boss` at tempo 1.0 is 1.54 s, and the party makes 2.606 x 1.54 = 4.0 actions per Chaos action, matching classic. The first draft gave Chaos 3.5 s, which yields 9.1 hero actions per boss action and makes "every form acts at least twice" impossible. At Garland with a level-1 party (rates 0.180, 0.294, 0.222, 0.222, mean 0.230) `T_boss` is 4.36 s, close to the 4.51 s its agility of 8 would give.

Chaos forms F1 to F4 start at tempo 1.0. F3's slam (two targets) and F4's four hits keep their classic patterns. RX6 tunes tempo inside [0.8, 1.25]. When heroes fall, `r_mean` is taken over the survivors, so the boss still acts once per average hero base action, as a classic round with fewer heroes does.

### 4.10 Rows and battle openings (user, 2026-12-03)

Classic (unchanged): enemies pick a hero by party slot with weights 4/2/1/1, so slot 1 is targeted 50 % of the time, slot 2 25 % and slots 3 and 4 12.5 % each (`EnemyAI.ts:7`, `selectTarget`). In Classic the slot affects only targeting, not damage.

Remix rows. Each hero stands in the front or rear row.

| Row | Target weight | Physical damage dealt | Physical damage taken |
|-----|---------------|-----------------------|-----------------------|
| Front | 2 | x1 | x1 |
| Rear | 1 | x0.5 | x0.5 |

Rules:
- **Weights replace slots.** With two heroes in each row, each front hero is targeted a third of the time and each rear hero a sixth. Party order no longer matters, only the row.
- **What rows don't touch.** Spells, healing and status effects ignore rows in both directions, as in the later games of the series. Enemy spells also ignore the rear row's protection.
- **Ranged attacks** (bow, gun and thrown weapons, tagged `ranged` in `remix/families.yaml`) deal full damage from the rear (D-RX42). This offsets the ranged classes' weaker attack modes.
- **Ability rule** (D-RX42):
  - **Melee attack abilities take the rear x0.5:** Break, Mug, Assassinate (the boss crit), Focus and Burst, Darkness and Souleater, Shield Bash, Pressure, Quickdraw, Bushido, the Riposte and Challenge counters, Smite, Enchant and Arcane Strike hits, Rage, and the barbarian's two-weapon Fight.
  - **No rear penalty:** Assassinate's kill chance, Aim, Barrage, Fire, Fire+, Shuriken, Harpoon (thrown), the Releases, Updraft's air strike, every Dance and Song, and Jump, which ignores rows as in the later games of the series so a dragoon can sit in the rear. Non-damage abilities, and anything paid as a spell, are also exempt.
- **Sword Dance steps forward** (user, 2026-12-03). The dancer and bard are support classes and usually stand in the rear, where their dances and songs work fully. Sword Dance moves the blade dancer to the front row for the move and its winded recovery (1.5 fills), so it hits at full damage and is exposed as a front-row hero. It then steps back to its chosen row. This is where its exposure comes from (C6, the x2 over T 1.5 under +50 % damage taken).
- **Reactions need the front row.** Cover and Hedgehog's interception work only from the front row, because the hero must stand in the line. Riposte works in either row, and Valkyrie's Mark in either.
- **Stacking floor.** Rear, Defend, Testudo and Bear multiply, with a floor at x0.25 of damage taken.
- **Party-side actors** (pets, companions, servants, devices) stand in the front row. A summoned beast can then screen a rear row of casters, which is the intended use.
- **Changing rows.** The player chooses every hero's row (user, 2026-12-03). In the field, the party order screen (`FieldOrderScene`) toggles each hero's row. In battle, a **Row** command moves the hero and costs the turn (a full turn, no Defend refund). A new hero joins with a sensible default (mages, healers, support and ranged classes in the rear, the rest in the front), and the player can change it at any time. Rows are never forced by class.

Battle openings (D-RX43). Remix extends the classic CG-4 roll (S = (agility + luck) / 8 of the leader, V = rand[S, 100] + S - rate). Boss, scripted and no-run battles never roll.

| Roll | Classic result | Remix result |
|------|----------------|--------------|
| V <= 10 | surprised | Two thirds **Back Attack**, one third **Surrounded** |
| 10 < V < 90 | normal | normal (gauges 0 to 40) |
| V >= 90 | first strike | Two thirds first strike, one third **Flank** |

- **Back Attack.** Enemies appear behind the party: every hero's row is swapped for the battle (the front becomes the rear) and the scene is mirrored. The gauge start is the surprised one (party 0, enemies 100). Run uses the classic rule.
- **Surrounded.** Enemies split to both sides of the party, every hero counts as front row (no rear protection, no rear penalty), and the gauge start is the surprised one. Run chance is halved.
- **Flank.** The party catches the enemies from two sides: party gauges start full and enemies take x1.25 physical damage in this battle. Run is certain.

Other mechanisms this touches:
- **Formation (legionnaire).** Its stances overlap rows. One option for later is to rebuild Formation around rows, for example a stance that lets the front row take rear damage. For now its numbers stack with rows under the x0.25 floor.
- **Hedgehog and Cover** gain value as front-row tools, since the front row is now targeted twice as often.
- **Ranged classes.** The hunter, ranger, arquebusier and rifleman, and the ninja's Shuriken and Releases, all gain from the rear. The ranger and rifleman ratings (B) are expected to rise to B+ or A-, which RX5 must measure.
- **Monk, master, barbarian and berserker** are pushed to the front, so they take more damage, and healing matters more for them.
- **Mages** lose nothing in the rear, since spells ignore rows. A full rear row of mages is protected but leaves the front exposed. The target weights keep at least one front hero under pressure.
- **Enemy AI** uses the row weights through the targeting wrapper of 6.2. `EnemyAI.ts` itself is unchanged (Classic keeps its slots). Taunts and Challenge still override.
- **Enemy rows** (enemies in a back line, as in the 16-bit sequels) are deferred to a future expansion (user, 2026-12-03). The battle layout already places enemies in rows, so that pass can build on it.
- **Art and layout.** Rear heroes stand clearly further right, using the screen's horizontal space as the SNES games did, with no extra marker (user, 2026-12-03). Changing rows animates the step. Back Attack mirrors the whole battle view. Surrounded needs a new layout with enemies on both sides and the right-facing monster sprites mirrored on the left, a new layout path like the party-side actors' (6.5).
- **Save.** Each hero's row is an optional member field through the `src/types/remix.ts` augmentation. A save without it uses the defaults.
- **Balance tests.** Seeded policies place rows by class (mages, healers and ranged in the rear). A test pins the classic 4/2/1/1 weights unchanged in Classic.

### 4.11 A party of five, one hero per class line (user, 2026-12-03)

Remix parties have 5 heroes (D-RX44), and no two may share a class line (D-RX45). A base class and its promotion are one line, and the jester line counts too. Classic is unchanged: 4 heroes, duplicates allowed.

Party creation. `PartyCreationScene.ts` is at its 250-line ceiling, so Remix gets its own scene, `src/scenes/remix/RemixPartyCreationScene.ts` (new), which `modeSelect` pushes. It shows 5 slots, greys out every class line already in the party with the reason ("Already in the party"), and lets the player set each hero's starting row (4.10).

Effects on the rules:
- **XP and gold.** Battle XP is split among the living (`xpShare`), so each of 5 heroes gets 80 % of what one of 4 would. A Remix multiplier of x1.25 on battle XP keeps each hero's levels on the classic curve, and therefore the stage bands. Gold is also x1.25, because 5 heroes need 25 % more gear, books, tithes and Ethers. Both stack under the Boosts' multipliers (D-RX46).
- **Enemy strength** (user, 2026-12-03: push the challenge up). Remix multiplies enemy HP by 1.5 and enemy damage by 1.15, covering physical attacks, enemy spells and specials, for bosses and random enemies alike, as an overlay on `enemies.yaml`. A fifth hero is worth more than its 25 % of the actions: it adds a support slot, and its party-wide effects now reach 5. Enemy damage is spread over 5 heroes, so each still takes about 92 % of a 4-hero share (1.15 x 4 / 5). Those effects together make Remix harder than Classic. RX1 measures the multipliers against the band check of section 12.
- **Boss tempo** (4.8). `r_mean` averages over the living heroes, so a boss still acts once per average hero action. A boss now faces 5 hero actions per action instead of 4, which the x1.5 HP more than absorbs. RX6 checks the Chaos ratio, tuning tempo in [0.8, 1.25].
- **Targeting** (4.10). Row weights work for any number of heroes. With 3 in the front and 2 in the rear, each front hero is targeted 25 % of the time and each rear hero 12.5 %.
- **Party-side actors** (6.5). The cap drops from 3 to 2, so the party side holds at most 7 figures on screen.
- **Party-wide abilities gain 25 %.** Tempo, Regen and Ward songs, Dances, Formation stances, Shout, Pray and Mass Mend, Smoke Bomb, Sanctuary, Updraft and Mist Veil all reach 5 heroes now. Because classes can't repeat, a party has at most one bard, one dancer and so on, which caps the stacking.
- **Balance tests.** The pinned `chaos_forms` party becomes 5 heroes in Remix (knight, ninja, master, white wizard, plus a black wizard), and its pinned fill times gain the fifth. The Chaos bound's median becomes 60 party turns (12 classic rounds x 5 heroes), still within 20 %. Every Remix policy party is 5 distinct class lines.

Classic code it touches (added to 3.4 in RX0):
- **`src/scenes/battle/partySprites.ts`** has 4 fixed positions (`PARTY_X` [1380, 1425, 1470, 1515], `PARTY_FEET_Y` [425, 530, 635, 740]). Remix lays out 5 heroes in two rows with its own module, `src/scenes/battle/remix/remixPartyLayout.ts` (new), so the classic arrays stay as they are.
- **`BattlePartyPanel.ts`** (172 lines) shows 4 rows. Remix uses its own 5-row panel with the ATB bars.
- **Field menus** (`src/ui/PartyPanel.ts` 124 lines, `FieldOrderScene.ts` 83, the status, equip, item and magic target menus, the save slot summaries) loop over the party. RX0 audits each for a hidden 4 and lists any fix in 3.4. `FieldOrderScene` also gains the row toggle.
- **Debug sandbox:** `sandboxModel.ts` `PARTY_SIZE = 4` becomes mode-aware.
- **Save:** a Remix save holds 5 members. Its validator accepts 5 only when `mode` is remix.

Story (user, 2026-12-03). The user plans to overhaul the whole introduction later. For now, the Remix intro drops "four" from the two lines that count the heroes, through a Remix cutscene overlay (`assets/data/remix/cutscenes.yaml`, which overrides steps by script id and step index). Classic keeps the text.

| Line | Classic | Remix |
|------|---------|-------|
| `cutscenes.yaml:23` | "When the world is in darkness, four Warriors of Light will come." | "When the world is in darkness, Warriors of Light will come." |
| `cutscenes.yaml:31` | "After a long journey, four young warriors reach the gates of Cornelia, each holding a darkened orb." | "After a long journey, young warriors reach the gates of Cornelia, bearing the darkened orbs." |

There are four orbs and five heroes, so "each holding" becomes "bearing". The four crystals and orbs elsewhere (lines 702, 776, 793) are the elements, not the heroes, and stay as they are.

Class value under these rules, estimated before simulation:

| Class | Change | Why |
|-------|--------|-----|
| Bard, virtuoso | C / B- to B / B+ | Songs reach 5, and a mixed party always has slots for support |
| Dancer, blade dancer | B / A to B+ / A | Dances reach 5 |
| Legionnaire, centurion | C / B to B / B+ | Formation stances reach 5 |
| Barbarian | B to B+ | Shout reaches 5 |
| Cleric, paladin | B / A to B+ / A | Party prayers reach 5 |
| Pure attackers (berserker, samurai, rifleman, dragoon) | no change | Single-target damage doesn't scale with party size |

### 4.9 Boosts, retry and scenarios

Gold, XP, Encounter, Walk and Escape boosts work as now. Retry restores the pre-battle snapshot and rebuilds gauges from the start rule. Debug scenarios take `mode: remix`, and the `enemyHp` and `enemyAi` keys work unchanged.

## 5. Commands and abilities

### 5.1 Menu

The menu is Fight, Ability, Magic, Item, Defend. Each class gets the rows listed in section 7.3. The five pure casters (white mage, white wizard, black mage, black wizard, red mage) have no Ability row because their ability is Magic. Every other class has an Ability row. Magic shows for any class with spells at its remix cap. Defend halves damage taken until the actor's next turn and sets the gauge to 25 % instead of 0. Run is a held key. If the input layer cannot spare a key, Run becomes a menu row.

### 5.2 Resource model

An ability costs no MP and no charge. Each has a cooldown counted in its user's own turns, shown as a grey row with a counter. Some have a cast share. A channel (Sing, Dance, Program) repeats on each of the user's turns without a menu until the player picks another command or the channel breaks. Ability cooldowns count own turns, so a faster class uses abilities more often per second. Item cooldowns (section 10) count battle seconds so speed does not bypass them.

### 5.3 Base and promoted ability (no tiers in version 1)

Each class line has two abilities: the base class's ability and the promoted class's expanded ability (section 7). Promotion at S19, which is optional and sets `CLASS_UPGRADED`, swaps one for the other. A party that skips S19 keeps the base ability for the whole game. Abilities don't change with level, apart from scaling through the stat named in their `scale` field (section 6.1).

Ability growth is deferred (user ruling, 2026-12-03). Later passes may let abilities grow through the world rather than by level. Ideas recorded so far:
- The druid learns new animal shapes through side quests.
- The dancer learns new dances by talking to dancers in different towns and completing their missions.
- The extras the first draft gave at a fixed level are parked in section 25 as candidates for that pass.

### 5.4 Magic (revised 2026-12-03)

Only the six mage lines cast spells in Remix (D-RX37): white mage and white wizard, black mage and black wizard, red mage and red wizard. They spend Magic Points (MP), not the original's charges (D-RX16). Classic keeps charges, `maxCharges` and the CG-8 caps for every class.

Spell costs by level are 2, 4, 7, 10, 14, 19, 25 and 32. The pool is `base + 3 x (level - 1) + intelligence / 4`. Big spells keep the cast shares of D-RX12, the main brake on high-level casting under ATB. Inns, Tents, Cabins, Ether (30 %) and Hi-Ether (full) refill MP. Ether and Hi-Ether are sold in Remix shops. Spell Mastery is dropped: mages are now the only casters, so they need no edge over hybrids.

Spell books (user, 2026-12-03). Remix magic shops sell spell books instead of spells. A book works like gear in the shop loop:
- The shop marks each mage as "can read", "knows it" or "can't read". The classic `learnBy` lists and the level caps decide which.
- Buying a book lets a chosen mage read it at once. The spell is learned and the book used up.
- Non-mages are never offered a book.

Books also appear in chests and as quest rewards later in the game. That gives room to "discover" powerful late-game magic beyond the classic shop lists. Any new spells need their own design and balance pass. Classic shops are unchanged.

### 5.5 Ability points (user, 2026-12-03)

MP becomes one general mechanic, ability points (AP), with a name per class line. A hero has at most one pool, which pays for both its spells and its magical abilities. Inns, Tents and Cabins refill every pool, and so do Ether (30 %) and Hi-Ether (full). Pool size follows 5.4: full growth for full casters, partial growth for the rest, with the class's own potency stat in place of intelligence.

| Pool (short) | Classes | Pays for |
|--------------|---------|----------|
| Magic Points (MP) | white, black and red mage lines | Spells, Doublecast |
| Ki (KI) | ninja | Ninjutsu (7.6) |
| Faith (FP) | cleric, paladin | Prayers, Smite |
| Spirit (SP) | shaman, druid | Totems, shapes |
| Souls (SL) | warlock, necromancer | Hexes, undead servants, Reanimate |
| Flux (FX) | gravity adept, void walker | Gravity, Void |
| Insight (IN) | scholar, sage | Lore |
| Bond Power (BP) | beastmaster, summoner | Call Beast, companions and their specials |
| Ingenuity (IP) | tinker, machinist | Devices, Tools |
| Charge (CP) | android | Mimicked costs |
| Rune (RP) | rune knight, mystic warrior | Enchant, Arcane Strike (Runic refills it) |
| Powder (PP) | rifleman | Elemental rounds |
| Salvo (SV) | sky captain | Airship attacks |
| Zeal (ZP) | inquisitor | Judgement |
| Reagents (RG) | apothecary, plague doctor | Remedies and plagues |
| Time (TP) | clockmaker, chronomancer | Wind-Up, Chrono |
| none | warrior and knight, thief, monk and master, barbarian and berserker, landsknecht and dragoon, dark fighter and death knight (pay in HP), legionnaire and centurion, shieldmaiden and valkyrie, diver and abyssal knight, hunter and ranger, ronin and samurai, arquebusier, fencer and duelist, aeronaut, witch hunter, dancer and blade dancer, bard and virtuoso, automaton, jester and harlequin | Their abilities cost turns, recovery, exposure or HP |

The party panel shows each pool's short name. An Ether used on a hero with no pool does nothing, so its row is greyed.

### 5.6 Repertoires (user, 2026-12-03)

Some abilities are a list the class grows through play rather than one fixed move. The ability opens a submenu of the entries learned so far. Each learned entry is a save flag `LEARN:<line>:<entry>` (no new `SaveData` field, D-RX24). The `<line>` values are dance, song, totem, shape, hex, salvo, remedy, prayer, ninjutsu, companion, undead, rune and lore.

| Ability | Starter entries (version 1) | Learned later from |
|---------|-----------------------------|--------------------|
| Dance (dancer, blade dancer) | 2 dances (one on the party, one on the enemies) | dancers in other towns, by talking and completing their missions |
| Sing (bard, virtuoso) | Regen, Tempo, Ward | side quests |
| Totem (shaman, druid) | regen totem, ember totem | side quests |
| Shapeshift (druid) | Bear, Wolf, Hawk | side quests |
| Hex (warlock) | Weakness, Doom | side quests |
| Airship Command (sky captain) | Broadside | side quests: Mega Shot, fire, ice and lightning cannons |
| Remedies (apothecary) and plagues (plague doctor) | Apothecary: Salve (heal one), Tonic (cure statuses). The plague doctor adds Miasma and Inoculate | side quests |
| Prayer (cleric, paladin) | Pray (party heal), Mend (heal one ally) | a chapel in each town: pray there and pay a tithe (D-RX39) |
| Ninjutsu (ninja) | Shuriken, Smoke Bomb, Shadow Step | ninja scrolls in chests and side quests (7.6) |
| Summon (summoner) | none | defeating the beast or spirit |
| Raise Dead (necromancer) | none | defeating that undead kind (section 7.5) |
| Runic (rune line) | none | absorbing the spell in battle |
| Lore (sage) | none | Study on an enemy with a special |

The side-quest sources are a later content pass, and version 1 needs only the starters and the flag mechanism. Until that pass, debug scenarios can set the flags.

## 6. Ability data and new engine features

### 6.1 Ability schema

`abilities.yaml` holds one record per ability (a class's base or promoted ability).

| Field | Meaning |
|-------|---------|
| `id`, `class`, `verb` | Unique id, owning class, shared verb name for same-verb pairs. |
| `kind` | One of the effect kinds below. |
| `target` | `self`, `ally`, `allies`, `enemy`, `enemies`, `any`, `fallen_ally`. |
| `scale` | Stat that scales potency: `strength`, `agility`, `intelligence`, `vitality`, `luck` or `fixed`. |
| `power`, `cooldown` | Potency number and cooldown in own turns. |
| `cast` | Cast share of the user's fill time, 0 to 1. |
| `channel` | True for Sing, Dance and Program. |
| `cost` | Optional `hpPct`, `gold` or `item`. |
| `riders` | List of extra effects such as `gauge_push`, `status`, `drain`. |
| `filters` | Targeting flags such as `ignore_row`, `sure_hit`, `non_boss`. |
| `anim` | Animation key for the art list. |

Effect kinds: `damage`, `damage_all`, `damage_pct_hp`, `damage_cost_hp`, `multi_hit`, `sure_hit`, `instakill_chance`, `heal`, `heal_party`, `revive`, `cleanse`, `buff`, `debuff_stack`, `dispel`, `silence_all`, `stance`, `reaction`, `taunt`, `tether`, `gauge_delta`, `extra_turn`, `untarget`, `banish`, `channel`, `enchant`, `absorb`, `study`, `steal`, `summon`, `tame`, `deploy`, `raise`, `mix`, `rewind`, `program`, `mimic`, `curse`, `totem`, `float`.

Effect signature for the uniqueness test is the tuple (`kind`, `target`, `scale`, `power` rounded to the nearest 5, `cooldown`, sorted `riders`, sorted `filters`). The test fails when two ability records of different classes share a signature. Same-verb pairs share `verb` and must differ in `kind` or in `power` by at least 25 %.

### 6.2 Targeting filters

`remix/targeting.ts` exports `legalTargets(side, actor, ability)`. Untargetable combatants (Jump in the air, Void banished, Phase) are removed from every list. A taunt (Challenge) forces single-target actions of the marked enemy onto the taunter when the taunter is legal. Tether (Harpoon) only changes hit and evasion rolls. Cover is applied at resolution (section 6.3).

`EnemyAI` and `BossAI` pick targets from the party list they receive (`selectAction(enemy, party, enemies, turnNumber, rng)`). The wrapper passes a list that already excludes untargetable combatants and includes party-side actors, calls the classic function, and then rewrites a single-target `targetId` for a taunt. No classic file changes.

### 6.3 Reactions

`remix/reactions.ts` runs before each hit lands. At most one reaction fires per hit, in this order. Each class has its own trigger, target and stat.

| Reaction | Class | Trigger | Effect |
|----------|-------|---------|--------|
| Cover | Knight | A physical hit on any ally under 25 % HP, on a 50 % roll. Sentinel makes it certain for one turn | The hit redirects to the knight. No counter. |
| Hedgehog | Landsknecht | Any physical hit on the landsknecht, or a 30 % roll on a physical attack against another ally, while the stance holds | Damage reduced by 40 % and the same amount returned to the attacker. Lasts until its next turn. |
| Riposte | Fencer | The first physical attack on the fencer while the stance holds | The attack is negated (no damage, no touch status) and the fencer counters with a normal hit. The stance then ends. |

Counters are queued actions resolved at once with no gauge cost, and they cannot trigger reactions.

Enemy touch statuses (CG-3, `attackStatus.ts`) roll once per connecting hit with the chance `max(1, 100 - magic defence)` out of rand[0, 200], and a hero warded by the Ribbon, Aegis or ProRing is missed. Reactions decide who connects. Cover redirects the hit, so the knight takes the touch roll with its own magic defence and wards. A Riposte negation connects nothing, so no touch rolls. A Hedgehog hit that connects after the 40 % reduction rolls against the landsknecht. Party-side actors take damage but no touch status, because touch statuses apply to heroes only. They do not count for defeat. Defeat is every hero fallen or stone (`BattleStateMachine.ts:554`).

### 6.4 Rewind, steal and Mix data

Rewind uses `DamageLog`, a ring of the last 3 damage events per hero with amount, source and battle second. Rewind restores the last event within 10 battle seconds to a living ally and removes any status that event applied.

Steal uses `steal.yaml`. The game has 131 enemy records (128 bestiary entries, since the Piranha filled slot 51 in CG-10, and 3 form records) and none has an item drop field, so there is no source to derive from. The default rule is two slots. Common (70 %) is potion for enemies with `xpReward` under 120 and hi-potion otherwise. Rare (30 %) is ether for `magical` or `undead` family enemies and phoenix down for any enemy with `xpReward` of 400 or more, and none otherwise. Bosses are not stealable unless the file names them. RX3 adds overrides for the stage bosses and any enemy the playtest flags.

Mix uses `mix.yaml`. Five recipes: potion plus potion (heal 80), potion plus antidote (heal 30 and cure poison), hi-potion plus hi-potion (heal 80 to the party), ether plus potion (one charge of level 1 to 3 and heal 30), phoenix down plus potion (revive at 25 %). Both ingredient cooldowns start at once.

### 6.5 Party-side actors

Pets (Command), summons (Summon), minions (Raise Dead) and devices (Deploy, Totem) share one model. Data lives in `actors.yaml`.

| Property | Pet, summon, minion | Device, totem |
|----------|---------------------|----------------|
| Stats | The enemy record, scaled to 75 % HP for a pet, 50 % for a minion, and the owner's level for a summon | Formula from the owner's level and `intelligence` |
| AI policy | `EnemyAI` basic pattern with the target side flipped | Fixed script: turret hits the lowest-HP enemy, mender heals the lowest HP ratio ally, totem pulses |
| Targetable by enemies | Yes, in the target pool after heroes with equal weight. Touch statuses do not apply to them | No |
| Death | Removed with no KO status | Removed |
| Lifetime | Pet until KO or battle end, summon one action, minion N own turns | N own turns |
| Victory and defeat | Do not count. Defeat is every hero fallen or stone | Same |
| XP and gold | None taken. Kills credit the party | Same |
| Limit | Two actors per party in total (three before the five-hero party, 4.11) | |

Monster sprites face right and none of `AiEnemyView`, `EnemyLayoutAi` or `partySprites` mirrors them (a search of the three files finds no flip). A new `PartyActorView` wraps `AiEnemyView` with a horizontal mirror and a layout path of its own (`partyActorSlots`) behind the party column.

### 6.6 Program

A programmed hero runs a rule list of up to four rules. A rule is a condition (ally under X % HP, ally with a status, weakest enemy, enemy with a status, always) and an action (Fight, Defend, a known spell, an ability, a basic item) with a target filter. The first rule whose condition holds fires. The editor is a four-line list with menus of at most six conditions and the hero's known actions, no free text, opened from the Program row. A default rule list ships per class. The editor is part of RX4e.

### 6.7 Save data

The remix state in saves stays small. `SaveData.mode` is the only new field. Learned and studied state uses the existing `flags` record, following the bestiary's `SEEN:<id>` convention (`bestiaryModel.ts:33`).

| Key | Meaning |
|-----|---------|
| `SUMMON:<enemyId>` | The summoner learned this summon. |
| `STUDIED:<enemyId>` | The scholar studied this enemy. Study also sets `SEEN:<enemyId>`. |
| `STOLEN:<enemyId>` | The enemy's steal slot is spent. |

Tamed pets, devices and cooldowns exist only inside a battle and are never saved. RX7 may add `remix?: RemixSave` (passives) with `parseRemix` beside `parseBoosts` in `src/battle/remix/remixSave.ts`, which defaults and logs on a malformed value as `parseBoosts` does. `SaveManager` is 222 lines, and the `mode` read and write add 8.

## 7. Class abilities

Terms. Verb column: Same means the promoted class keeps the verb in a stronger form, Evolves means the same effect with a new name and a rider, New means a different verb. Cooldowns count own turns. Row numbers are ability lines. The first six rows are the classic pairs and rows 7 to 31 are the 25 copy pairs.

| # | Pair | Base ability | Promoted ability | Verb | Role | ATB lever | Resource and cooldown | Art needs |
|---|------|--------------|------------------|------|------|-----------|------------------------|-----------|
| 1 | Warrior / Knight | Break: a x0.5 hit that lowers the target's defence 15 % per stack, up to 3 stacks (-45 %), for the battle | Cover: a 50 % chance to take a physical hit meant for an ally under 25 % HP. Sentinel: a guaranteed guard on the whole party for one turn | New | Armour breaker, then protector | None | Break cd 2. Sentinel cd 5 | Break icon, guard aura |
| 2 | Thief / Ninja | Steal: a normal hit and a steal roll on the enemy's table (Mug), one successful steal per enemy | Assassinate: an instant kill chance on non-bosses (at most 50 %, halved on enemies above the ninja's level, a failure does nothing), a guaranteed x2 crit on bosses with recovery 1.2 fills. Plus Ninjutsu (7.6), a repertoire of ninja techniques paid in Ki, in place of black magic | New | Utility, then burst and tricks | Boss crit recovery, Shadow Step | Steal cd 3. Assassinate cd 4. Ninjutsu per technique | Pouch FX, strike FX, ninjutsu FX |
| 3 | Monk / Master | Focus: bank power, next hit x2, stacks to 2. Focus sets the gauge to 50 % instead of 0. While any Focus is banked the monk takes +50 % damage and has 0 evasion, and a hit before the banked attack loses the bank | Focus+: stacks to 3, Burst spends all stacks on a multi-hit at x1.5 per stack, under the same exposure | Same | Damage builder | Focus refunds 50 % of the gauge, with exposure (C6) | Focus cd 0. Burst cd 3 | Stack pips, aura |
| 4 | White mage / White wizard | Magic (white), learned from books | Magic (white), learned from books | Same | Healer | Cast shares on L4+ | MP | None |
| 5 | Black mage / Black wizard | Magic (black), learned from books | Magic (black), learned from books | Same | Damage caster | Cast shares on L4+ | MP | None |
| 6 | Red mage / Red wizard | Magic (both lists), no Ability row | Magic plus Doublecast: two spells in one turn at 1.5 times the MP of both, with an Ability row | Same | Flexible caster | Doublecast pays both cast shares | Doublecast cd 6, 1.5 times both MP costs | Flash |
| 7 | Barbarian / Berserker | Shout: party accuracy up for 3 turns and a fear roll on all enemies (fear-immune enemies are unaffected) | Shout+ and Rage: self berserk, auto-attack, attack x1.33, no control, damage taken +50 %. The barbarian line wields two weapons (D-RX36) | Same | Accuracy buffer, then self-buffer | None (Rage pays by exposure) | Shout cd 5. Rage toggles until battle end or KO | Shout ring, rage tint |
| 8 | Landsknecht / Dragoon | Hedgehog (reaction, section 6.3): until its next turn, physical hits on the landsknecht do 40 % less and that amount is returned. Each physical attack on another ally has a 30 % chance to be intercepted by the landsknecht, which then takes it with the same reduction and return | Jump: leaves the field, untargetable, lands after 1.2 fills for x2 damage (T 2.2) | New | Counter tank, then burst | Jump's air time is its recovery | Hedgehog cd 3. Jump cd 3 | Pike wall, off-screen jump and landing frames from the 160 x 144 lance cells |
| 9 | Dark fighter / Death knight | Darkness: spend 10 % max HP to strike all enemies | Souleater: Darkness that drains HP back (at most half the HP spent), stronger with missing HP | Evolves | Risk damage | None | Darkness cd 2. Souleater cd 3 | Dark wave, drain |
| 10 | Legionnaire / Centurion | Formation: Testudo (damage taken -25 %, party rate -0.15), Wedge (attack +20 %, spell potency +10 %, defence -15 % for the whole party), Line (none). A stance switch also makes a normal attack | Formation+: Vanguard (stance set at battle start) and Rally (stance switch as a free action) | Same | Party stance | Testudo -0.15 rate | Switch attacks as well. Rally cd 4 | Three banners |
| 11 | Shieldmaiden / Valkyrie | Shield Bash: x0.7 damage from shield defence, pushes the target's gauge back 30 % and interrupts a cast | Valkyrie's Mark: costs the turn. Marks one living ally: if it would fall within the next 20 battle seconds, it survives at 1 HP instead, and the mark is spent. Each ally can be marked once per battle. Never revives the fallen. | New | Disruptor, then guardian | Bash delays and interrupts | Bash cd 4, saved for the big cast. Mark cd 8 | Mark sigil, wings |
| 12 | Diver / Abyssal knight | Harpoon: a x0.5 strike that tethers for 4 turns. The target's evasion is 0 (every physical attack skips its dodge roll), it cannot flee, and a flier is pulled down | Pressure (attack mode): starts at x0.8, +0.15 for each consecutive hit on the same target, up to x1.3, reset by a target change. From x1.1 up the knight takes +50 % damage | New | Single-target ramp | None | Harpoon cd 4. Pressure cd 0 | Tether, ring |
| 13 | Hunter / Ranger | Aim: sure-hit ranged shot, ignores evasion and row, with a 50 % cast share | Aim plus Barrage: 4 random hits at 0.6 each across enemies with recovery 1.6 (T 2.6). | Same | Precision damage | Aim's cast share, Barrage's recovery | Aim cd 2. Barrage cd 4 | Arrows, crosshair |
| 14 | Ronin / Samurai | Quickdraw: a x0.6 strike, gauge to 50 % instead of 0, and the ronin takes +50 % damage until its next turn | Bushido: pick a technique, then charge it (the gauge shows the charge; stun or sleep breaks it). Iai: no charge, x0.9. Crescent: 1 fill, x1.8. Tempest: 1.5 fills, x0.75 to every enemy. Severance: 2 fills, x2.7 to one. Each meets C6 (M <= T / 1.1). The gain is a big hit at the moment you choose | New | Tempo, then charged burst | Bushido's charge | Quickdraw cd 1. Bushido cd 2 | Slash, charge glow |
| 15 | Arquebusier / Rifleman | Fire: load then fire at x1.8, ignores defence, then one reload turn (T 2) | Fire+: the same shot with an elemental round of the rifleman's choice (fire, ice, lightning, holy), which adds the element to hit weaknesses. Each round costs Powder points (5.5) | Same | Armour piercing | Reload | Fire cd 1 | Muzzle flash, four round icons |
| 16 | Fencer / Duelist | Riposte (reaction, section 6.3): a stance until its next turn. The first physical attack on the fencer is parried: it deals no damage and no touch status, and the fencer counters with a normal hit (x1). Evasion +30 % while the stance holds | Counter+: Challenge marks one foe for 3 turns, it must target the duelist and each attack it makes is countered at x0.5 | Same | Reactive damage | None | Riposte cd 2. Challenge cd 6 | Parry flash, mark |
| 17 | Aeronaut / Sky captain | Updraft: party Float (earth immunity) and evasion +25 %, and the aeronaut's next attack strikes from the air at x1.5 | Airship Command: the airship (always owned by promotion time, since the Ordeal needs it) fires a chosen attack from a repertoire (5.6). Starts with Broadside (every enemy). Side quests add Mega Shot (one huge single hit), and fire, ice and lightning cannons (elemental area). Salvo points (5.5) | New | Party buffer, then airship artillery | None | Updraft lasts 3 turns, cd 5. Airship attacks cd 4 | Lift FX, one bombardment FX per attack |
| 18 | Beastmaster / Summoner | Command: tame a beast-family enemy for a few turns. If no beast is in the battle, Call Beast brings one the beastmaster has tamed before for a single attack, for Bond points (5.5) | Summon: calls a persistent companion (a beast or spirit learned by defeating it) that fights at the summoner's side until it falls or the battle ends. One companion at a time. Summoning, and the summoner ordering the companion's special on its own turn, cost Bond points | Evolves | Pet, then companion | The pet or companion has its own gauge and timeline slot | Command cd 6. Call Beast cd 4. Summon: one companion, re-summon cd 3 | Mirrored tinted monster sprites, portal |
| 19 | Tinker / Machinist | Deploy: a turret or mender drone with its own gauge, untargetable, 4 own turns, for Ingenuity points (5.5) | Deploy+ and Tools: two devices at once, and Tools (drill, bioblaster, autocrossbow), all for Ingenuity points | Same | Deployable support | Devices are timeline actors | Deploy cd 5 | Turret and drone sprites, gadget FX |
| 20 | Witch hunter / Inquisitor | Purge: dispel enemy buffs, interrupt a casting enemy and reset its gauge | Judgement: silences every enemy for one enemy turn (bosses resist 50 %) and strikes one target for x1, +25 % for each status it already has (poison, blind, silence, sleep, stun, fear, confuse), for Zeal points (5.5) | New | Anti-caster | Purge resets a gauge and ends a cast | Purge cd 3. Judgement cd 5 | Pulse, seal |
| 21 | Dancer / Blade dancer | Dance: picks a dance from the dancer's repertoire (5.6). Its effect on the party or on the enemies lasts until the dancer's next turn. Starts with two dances, and the rest are learned from dancers in other towns through their missions. Costs the turn | Dance or Sword Dance: the blade dancer picks a dance or Sword Dance, a flurry of x2 total (scaled by agility) with 0 evasion and +50 % damage taken for its 1.5 fills (winded) | Evolves | Party or enemy effects, then flurry | None | Dance: the turn. Sword Dance cd 3 | One FX per dance, flurry |
| 22 | Cleric / Paladin | Prayer (no spells, D-RX37). A repertoire paid in Faith. It starts with Pray (a party heal of 10 % max HP. 70 % of prayers are answered, rising to 85 % by level 30, and 1 in 10 answered prayers is a miracle that also cures statuses) and Mend (heal one ally 25 %). Each town's chapel teaches one more for a tithe (5.6, section 7.7) | Prayer plus Smite: a holy strike, x1.5 against the undead, that heals the party by 35 % of its damage | New | Healer without spells | None | Pray cd 3. Mend cd 2. Smite cd 3. Chapel prayers as listed | Halo, strike |
| 23 | Clockmaker / Chronomancer | Wind-Up: fill one ally's gauge by 30 %, or push one enemy's back by 30 % (bosses 15 %), for Time points | Chrono, three moves, for Time points. Accelerate: one ally (never the chronomancer) acts next, its gauge set full (cd 6). Delay: one enemy's gauge set back 50 % (bosses 25 %, D-RX21) (cd 3). Rewind: undo the last damage an ally took within 10 battle seconds, and its status (cd 6) | Evolves | Turn order control | Direct gauge change | Wind-Up cd 3. Chrono as listed | Clock hands |
| 24 | Shaman / Druid | Totem: up to 2 totems from the shaman's repertoire (5.6), each pulsing every tick for 4 turns. Starts with a regen totem and an ember totem. More come from side quests. Spirit points | Shapeshift: Bear (damage taken -25 %), Wolf (+0.15 rate) or Hawk (evasion up) until changed, and more animals from side quests. The druid keeps Totem, but shifting removes its totems. No spells | New | Zone support, then stances | Totem pulses on the clock | Totem cd 5. Shapeshift cd 2 | Totem sprites, form tints |
| 25 | Warlock / Necromancer | Hex: stacking curses from the warlock's repertoire (5.6), learned through side quests. Starts with Weakness and Doom. Souls points | Raise Dead: calls a persistent undead servant from the necromancer's roster (section 7.5) to fight beside it, learned by defeating that undead kind. Reanimate: a fallen enemy of this battle rises as an undead ally for 3 of its turns. Both for Souls points | New | Curser, then undead master | Doom count runs on the clock | Hex cd 2. Raise Dead: one servant, re-raise cd 3. Reanimate cd 4 | Curse icons, tinted undead sprites |
| 26 | Gravity adept / Void walker | Gravity: damage as a share of current HP, grounds fliers, capped at 10 % max HP on bosses, for Flux points | Void, for Flux points. On a non-boss: banished for 3 of its turns (no gauge, no timeline slot). On a boss: its pending cast is erased and its gauge set back 50 %, a delay under D-RX21, so it can't be repeated until the boss completes a fill | New | Burst, then removal | Void removes or delays a gauge | Gravity cd 3. Void cd 6 | Well, rift |
| 27 | Rune knight / Mystic warrior | Runic and Enchant. The rune line buys no spells. Runic: a stance until its next turn. The next enemy spell aimed at the rune knight is absorbed: no effect, Rune points restored, and the spell learned for good (`RUNE:<spell>`). Enchant: channels a learned spell into the weapon for 3 turns (its element and part of its power on every hit), for Rune points | Runic+ and Arcane Strike. Runic+ absorbs the next enemy spell aimed at any ally. Arcane Strike releases a learned spell through the blade: a weapon hit plus the spell's damage on one target, for Rune points | Same | Spell-eater, then spellblade | Runic costs the turn | Runic cd 3. Enchant cd 2. Arcane Strike cd 3 | Rune shield, weapon glow |
| 28 | Scholar / Sage | Study: scan an enemy, reveals weaknesses, fills the bestiary page, and raises party damage on it by 25 % for the battle (no spells, D-RX37) | Study, plus Lore: uses an enemy special (a breath, gaze or other non-spell skill from `enemies.yaml` `specials`) the sage has studied, at the sage's own level and intelligence, for Insight points. Studying an enemy with a special also learns it | Evolves | Information, amplifier, then borrowed specials | None | Study cd 0, once per enemy. Lore cd 2 | Scan overlay |
| 29 | Bard / Virtuoso | Sing: one channelled song at a time from the bard's repertoire (5.6). Starts with Regen, Tempo (+0.15 party rate) and Ward (magic defence up). More songs come from side quests. It survives the bard casting a spell and ends on an attack, an item or a hit above 25 % max HP | Sing+: two songs at once | Same | Channel buffer | Tempo song | Switching song costs the turn | Notes, instruments |
| 30 | Apothecary / Plague doctor | Mix (section 6.4) and Remedies: Salve (heal one ally) and Tonic (cure statuses) for Reagent points, with more from side quests. Passive Pharmacology: its item cooldowns x0.75 | Mix and Remedies, plus Miasma (poison and blind clouds on enemies) and Inoculate (cure and immunise the party), and more plagues from side quests | New | Item healer, then status | Item cooldowns x0.75 | Salve cd 2. Tonic cd 3. Miasma cd 3. Inoculate cd 6 | Vial, cloud |
| 31 | Automaton / Android | Program (section 6.6): acts on its own rules (Fight, Defend is barred, items, its abilities), +25 % rate. While programmed it has 0 evasion, and neither its rules nor the player can choose Defend | Mimic: choose an ally. The android copies that ally's next action right after it, with the android's own stats, paying the full cost in Charge points. It never copies Doublecast or Accelerate, and never a spell (spells belong to the mage lines) | New | Autopilot, then copier | Mimic waits for the ally's turn | Mimic cd 2 | Gear icon, copy shimmer |
| 32 | Jester / Harlequin (not yet in the game, section 7.4) | Wild: no menu. Each turn the jester attacks a random enemy unarmed, casts a random spell (free, at a level drawn up to its cap) or, 20 % of the time, plays a Trick (Pratfall wastes the turn, Showstopper confuses every enemy past any resistance) | Wild+: the same, weighted towards higher spell levels, plus Encore (a 10 % chance of a second random action at once) | Same | Uncontrollable wild card | Acts the moment its gauge fills. No Wait pause and no menu | No charges, no cooldown, no items | Confetti and card FX, "?" timeline icon |

Mimic copies party abilities only (open question 10). Row 32 is the jester pair (section 7.4). The user has rendered its battle sheet, but its classes are not in `classes.yaml` yet, so every "62 classes" count in this plan becomes 64 once they are imported.

### 7.1 Lever groups and overlap control

| Lever | Classes | Rule |
|-------|---------|------|
| Raise gauge rate | Bard (Tempo), Druid (Wolf), Automaton, Chronomancer (Haste), Legionnaire (Testudo lowers it) | Additive modifiers clamp to [-0.4, +0.6] (section 4.1). |
| Refund or extra turn | Ronin (Quickdraw 50 %), Defend (25 %), Chronomancer (Quick), Clockmaker (Wind-Up) | Quick cannot chain. |
| Delay or interrupt | Shieldmaiden (Bash), Witch hunter (Purge), Clockmaker (Wind-Up), Chronomancer (Slow, Stop), Void walker (Void) | D-RX21. |
| Cast time | Spells L4+, Hunter, Samurai | One cast per actor. |
| Extra actors | Tinker line, Beastmaster line, Shaman, Necromancer | Two actors per party (sections 6.5, 4.11). |
| Reaction | Knight (Cover), Landsknecht (Hedgehog), Fencer (Riposte) | One reaction per hit, order Cover, Hedgehog, Riposte. |
| Party buff stat | Barbarian (accuracy), Legionnaire (attack and damage taken), Bard (regen, rate, magic defence) | Each class owns a different stat. |
| No control | Jester line (Wild), Berserker (Rage), Automaton (Program) | The jester is the only one with no player input at all: Rage only attacks, and Program follows rules the player wrote. |

### 7.2 Uniqueness check

The test of section 6.1 requires every class to own an ability record or the pure-caster marker, and rejects any two records with equal signatures.

### 7.3 Menus and magic for all 62 classes

Menu letters: F Fight, A Ability, M Magic, I Item, D Defend. Columns W/B give the highest white and black spell level. "Classic" is generated from `spellLevels` in `classes.yaml`. "Remix" is the cap Remix uses. Revision 8 (2026-12-03, D-RX37) replaces these rules: only the six mage classes keep spells, as the table below shows. Earlier rules, kept for the record: the classic 12 keep their lists, a copy class keeps its inherited list where the theme fits (warlock, necromancer, scholar, sage, valkyrie), trims it where the theme differs (cleric, shaman, gravity adept, bard, apothecary), and drops it for the 10 knight and ninja copies other than the valkyrie, whose identity is non-magical. The automaton and the android keep white 2 and black 2 so Program has spells to use (section 23). A promoted class has at least its base's cap. Valkyrie gains white 3 on promotion because her Mark is holy. `spellLevels` caps the level. Which spells a class may learn also follows pass CG-7: each spell in `spells.yaml` has a `learnBy` list of classic class ids, and `classCanLearn` (`src/scenes/shop/spellLearners.ts:15-19`) requires both the level cap and a `learnBy` entry for the class's `copyOf` source. All 50 homage classes in the data have a `copyOf`, so the list binds all 62 classes today, and the level-only rule of D-CG22 applies to none of them. A trimmed copy class therefore learns the intersection of its remix cap and its source's `learnBy` lists. Remix adds no spell to a class outside those lists in version 1. The magic shop's "Learn:" line uses the derived registry. `maxCharges` stays on each derived class. Of the 13 classes that carry `maxCharges` 4 (the knight, the ninja and 11 copies), only the knight, the ninja and the valkyrie keep magic in Remix, so the cap matters for those three. Charge rows above a class's remix cap are zeroed in the derived class, because `classCanLearn` blocks those spells anyway.

| Class | Source | Classic W/B | Remix W/B | Menu |
|-------|--------|-------------|-----------|------|
| warrior | - | 0/0 | 0/0 | F A I D |
| thief | - | 0/0 | 0/0 | F A I D |
| monk | - | 0/0 | 0/0 | F A I D |
| white_mage | - | 7/0 | 7/0 | F M I D |
| black_mage | - | 0/7 | 0/7 | F M I D |
| red_mage | - | 5/5 | 5/5 | F M I D |
| barbarian | warrior | 0/0 | 0/0 | F A I D |
| landsknecht | warrior | 0/0 | 0/0 | F A I D |
| dark_fighter_hero | warrior | 0/0 | 0/0 | F A I D |
| legionnaire | warrior | 0/0 | 0/0 | F A I D |
| hunter | thief | 0/0 | 0/0 | F A I D |
| cleric | white_mage | 7/0 | 0/0 | F A I D |
| ronin | thief | 0/0 | 0/0 | F A I D |
| shaman | black_mage | 0/7 | 0/0 | F A I D |
| beastmaster | monk | 0/0 | 0/0 | F A I D |
| warlock | black_mage | 0/7 | 0/0 | F A I D |
| rune_knight | red_mage | 5/5 | absorbed only | F A I D (Enchant / Arcane Strike) |
| scholar_hero | red_mage | 5/5 | 0/0 | F A I D |
| arquebusier | thief | 0/0 | 0/0 | F A I D |
| shieldmaiden | warrior | 0/0 | 0/0 | F A I D |
| bard | red_mage | 5/5 | 0/0 | F A I D |
| fencer | thief | 0/0 | 0/0 | F A I D |
| apothecary | red_mage | 5/5 | 0/0 | F A I D |
| tinker | monk | 0/0 | 0/0 | F A I D |
| clockmaker | white_mage | 7/0 | 0/0 | F A I D |
| witch_hunter | monk | 0/0 | 0/0 | F A I D |
| diver | warrior | 0/0 | 0/0 | F A I D |
| dancer_hero | monk | 0/0 | 0/0 | F A I D |
| aeronaut | thief | 0/0 | 0/0 | F A I D |
| gravity_adept | black_mage | 0/7 | 0/0 | F A I D |
| automaton | red_mage | 5/5 | 0/0 | F A I D |
| knight | - | 3/0 | 0/0 | F A I D |
| ninja | - | 0/4 | 0/0 | F A I D |
| master | - | 0/0 | 0/0 | F A I D |
| white_wizard | - | 8/0 | 8/0 | F M I D |
| black_wizard | - | 0/8 | 0/8 | F M I D |
| red_wizard | - | 7/7 | 7/7 | F A M I D |
| berserker | knight | 3/0 | 0/0 | F A I D |
| dragoon | knight | 3/0 | 0/0 | F A I D |
| death_knight_hero | knight | 3/0 | 0/0 | F A I D |
| centurion | knight | 3/0 | 0/0 | F A I D |
| ranger | ninja | 0/4 | 0/0 | F A I D |
| paladin | white_wizard | 8/0 | 0/0 | F A I D |
| samurai | ninja | 0/4 | 0/0 | F A I D |
| druid | black_wizard | 0/8 | 0/0 | F A I D |
| summoner | master | 0/0 | 0/0 | F A I D |
| necromancer | black_wizard | 0/8 | 0/0 | F A I D |
| mystic_warrior | red_wizard | 7/7 | absorbed only | F A I D (Enchant / Arcane Strike) |
| sage_hero | red_wizard | 7/7 | 0/0 | F A I D |
| rifleman | ninja | 0/4 | 0/0 | F A I D |
| valkyrie | knight | 3/0 | 0/0 | F A I D |
| virtuoso | red_wizard | 7/7 | 0/0 | F A I D |
| duelist | ninja | 0/4 | 0/0 | F A I D |
| plague_doctor | red_wizard | 7/7 | 0/0 | F A I D |
| machinist | master | 0/0 | 0/0 | F A I D |
| chronomancer | white_wizard | 8/0 | 0/0 | F A I D |
| inquisitor | master | 0/0 | 0/0 | F A I D |
| abyssal_knight | knight | 3/0 | 0/0 | F A I D |
| blade_dancer | master | 0/0 | 0/0 | F A I D |
| sky_captain | ninja | 0/4 | 0/0 | F A I D |
| void_walker | black_wizard | 0/8 | 0/0 | F A I D |
| android | red_wizard | 7/7 | 0/0 | F A I D |
| jester (planned) | monk | 0/0 | wild cap (7.4) | none (acts on its own) |
| harlequin (planned) | master | 0/0 | wild cap (7.4) | none (acts on its own) |

Counts (revision 8, 2026-12-03): only the 6 mage classes show Magic in Remix (the classic data has 39 classes with spells). 5 of them (all but the red wizard) have no Ability row. The rune line uses absorbed enemy spells only through its ability, and the jester's random spells are its ability.

### 7.4 Jester and Harlequin (user design, 2026-11-30)

The user's design: a strong but random class that the player cannot control. It uses no items and equips no weapon. It attacks at random or casts magic, sometimes level 1 and sometimes far higher, but never far beyond what its own level supports. As it grows stronger it tends towards more powerful actions, yet a jester or harlequin always keeps some chance of a low-level spell. Unarmed, it hits like the Master, slightly harder to make up for the randomness.

Current state. The class pack is `~/temp/ff-game/class_pack/batch_02/11_jester_harlequin.txt` (a woman court fool, then a masked harlequin with enchanted cards), and the user's render is `~/temp/heroes/jester_harlequin_sprite_sheet.png`. The `r0` review in `class_pack/jester/` was never imported. Neither class is in `classes.yaml`, `CLASS_UPGRADES` or `gen/approved/`. The Classic import is running in its own thread (user, 2026-11-30), in the pass CB pattern: `hero_user.py`, rig, kneel, a field alias until the walk sheet exists. Remix takes whatever Classic record that import lands (its `copyOf`, stats and gear) as the source of the deltas below. Classic keeps its copy rule, and this plan changes nothing there (user ruling on open question 18).

Turn rule. A jester has no command menu. When its gauge fills it acts at once, in Wait and Active mode alike (the clock does not stop for it), and the timeline shows it with a "?" icon. The action is rolled with the battle RNG:

| Roll | Jester | Harlequin |
|------|--------|-----------|
| Attack a random living enemy | 40 % | 30 % |
| Cast a random spell | 40 % | 50 % |
| Trick (table below) | 20 % | 20 % |
| Encore: a second random action straight after the first, rolled the same way and never chained | none | 10 % |

The Trick share is 20 % (user ruling, 2026-12-03, raised from the 10 % cap of 2026-11-30). A trick is drawn from its own table:

| Trick | Effect | Jester | Harlequin |
|-------|--------|--------|-----------|
| Pratfall | Trips over its own feet. The turn is wasted | 40 % | 30 % |
| Applause | Every living ally heals 10 % of max HP and loses fear | 25 % | 25 % |
| Smoke and Mirrors | Party evasion up for 20 battle seconds | 20 % | 20 % |
| Showstopper | Every living enemy is confused. The hit is guaranteed and ignores resistance and immunity, bosses included (the Chaos forms too, see below) | 15 % | 25 % |

Showstopper fires on about 3 % of a jester's turns and 5 % of a harlequin's (20 % x 15 % and 20 % x 25 %). It uses the classic CG-9 confusion as it stands: each confused enemy recovers at 25 % per own turn, or else casts FIRE on its own side, and the status ends with the battle. Ignoring resistance means the hit skips the classic accuracy and magic-defence roll and any `immune` entry. Bosses still recover at 25 %, so a boss usually loses a turn or two. It also reaches the four Chaos forms (user ruling, 2026-11-30). A form change ends the confusion, because the new form is a new record, and the arrival turn of D-RX30 then acts normally. The Chaos row of section 12 gets a second run with a harlequin in the `chaos_forms` party, held to the same bounds.

Attack. Unarmed martial arts by the classic Monk and Master rule (`unarmedMartial`: attack from strength and level, double hits, armour absorb without body armour) with damage x1.1. The jester uses the monk's rule and the harlequin the master's. No weapon may be equipped. Armour follows the source (light armour).

Spell cap (user ruling, 2026-12-03). The cap is `min(8, 1 + floor(level / 4))`: L1 at level 1, L2 at 4, L3 at 8, L4 at 12, L5 at 16, L6 at 20, L7 at 24 and L8 at 28. The harlequin uses the same cap.

Level roll. Spell level `l` in 1..cap is drawn as follows. With probability `f` the level is 1, where `f` is 0.15 for the jester and 0.10 for the harlequin, at every character level. Otherwise `l` has weight `l^k` with `k = 2 x level / 50` for the jester and `3 x level / 50` for the harlequin. At level 1 the roll is always L1. At level 20 a jester picks L8 about 17 % of the time and L1 about 18 %. At level 40 a harlequin picks L8 about 31 % of the time and L1 about 10 %, and L2 or L3 only about 4 %, so the low end is mostly the guaranteed L1 floor. All of these are starting values for RX4 simulation.

Spell pick. A uniform pick among the white and black spells of level `l` that can be cast in battle (field-only spells such as EXIT and WARP are excluded). A spell with no legal target is re-rolled at the same level: LIFE with nobody fallen, a cure whose status nobody has. The target is random within the spell's own side: offensive spells at enemies, support spells at allies, with all-target spells as written. A jester never aims an offensive spell or attack at its own party (user ruling, 2026-11-30). Casting is free: the class has no charges and an ether does nothing for it. Potency uses the jester's own intelligence.

Statuses. Silence removes the spell branch, so a silenced jester only attacks. Sleep, stun and stone work as for any hero. If the jester is confused, it acts as any confused combatant does and may hit its own party (user ruling, 2026-11-30). Today only enemies can be confused (CG-9, `confusion.ts`). This rule takes effect only if Remix ever adds hero confusion, and the jester then needs no special case. A jester can't be the target of Program rules or Mimic copies.

Items. `itemTier: none`. The jester uses no item, including worn `battleSpell` items. Others may use items on it.

Stats (8.1 style, source monk and master). HP -4/-1, STR +0/+0, INT +10/+3, AGI +2/+1, LUK +3/+1. The level-40 jester has HP 458, STR 171 (unchanged, so it hits as the Master does), INT 130 (about three quarters of a black mage's) and AGI 127.

Tests. Invariants: the rolled spell level is never above the cap, `P(level 1) >= f` over 10 000 rolls at levels 1, 10, 20, 30, 40 and 50, the mean spell level never falls as level rises, a jester never uses an item and never shows a menu, it never targets its own party unless confused, the trick share is 20 %, and Showstopper confuses every living enemy, bosses included, in 100 % of casts. Bounds: the role contribution band of section 12 at levels 10, 25 and 40 over 400 seeds, read on the mean, since the spread is wide by design. RX4 batch: RX4f.

Settled: no self-targeting unless confused (2026-11-30). A trick share of 20 %, with one strong and one wasted outcome (2026-12-03).

### 7.5 The necromancer's undead roster (user, 2026-12-03)

Raise Dead calls one persistent servant at a time. The servant acts on its own gauge with a simple AI and fights until it falls or the battle ends, like the summoner's companion. The roster draws on the classic gothic-horror bestiary the user named (the shambling dead, a bat swarm, the mummy, the reaper, the vampire). It is this game's own take, using its own undead sprites where they exist. Each servant is learned by defeating its source, so the roster grows as the quest reaches them:

| Servant | Learned by defeating | Role | Abilities |
|---------|----------------------|------|-----------|
| Zombie | a Zombie (early) | Sturdy wall | Slow (rate x0.8), high HP. Its hits carry a poison touch. While it stands it takes a third of the physical hits aimed at the necromancer |
| Bat Swarm (new art) | the Vampire (S11 boss) | Fast harrier | A flier, rate x1.3. Bites every enemy for small damage and drains a little HP back to the necromancer |
| Mummy | a Mummy (mid game) | Disabler | Wraps one enemy: damage plus a sleep roll, the Mummy's own `attackStatus` |
| Reaper (new art, or the Specter's sheet) | a Wraith or Specter | Executioner | A scythe hit with a stun touch, and a 15 % instant kill chance on non-bosses under 25 % HP |
| Vampire Lord | the Vampire Lord (late) | Caster and leech | Drains HP from one enemy and casts the Vampire Lord's own spells (fire, ice, lightning at level 2) |

Servant stats scale with the necromancer's level, from the source's record at 60 % HP. Each raise costs Souls points, and a higher servant costs more. Reanimate, separately, raises a fallen enemy of the current battle for 3 of its turns with 50 % of its HP and its own attack. It cannot raise a boss.

### 7.6 Ninjutsu (user, 2026-12-03)

The ninja trades the classic black magic for Ninjutsu, a repertoire of ninja techniques paid in Ki (5.5, partial-caster growth from agility). It starts with three. The rest are learned from ninja scrolls in chests and from side quests (flags `LEARN:ninjutsu:<id>`). Costs are given as the spell level whose MP they match (5.4). Every buff lasts less than its cooldown (C3).

| Technique | Effect | Ki (as level) | Cooldown | Source |
|-----------|--------|---------------|----------|--------|
| Shuriken | A ranged x1 hit on any enemy, ignores row | 1 | 1 | starter |
| Smoke Bomb | Party evasion +25 % for 3 turns. Run succeeds for certain while it lasts (not against bosses) | 2 | 5 | starter |
| Shadow Step | The ninja's rate +30 % for 3 turns (a self Haste) | 3 | 5 | starter |
| Keen Edge | The ninja's weapon damage +30 % for 3 turns | 3 | 5 | scroll |
| Mirror Image | Two images absorb the next 2 physical hits on the ninja, for up to 4 turns | 4 | 6 | scroll |
| Mist Veil | Party evasion +40 % for 2 turns | 5 | 6 | side quest |
| Fire Release | Fire damage to every enemy, as a level-3 spell, from the ninja's agility | 3 | 3 | scroll |
| Ice Release | Ice damage to every enemy, as level 3 | 3 | 3 | scroll |
| Thunder Release | Lightning damage to every enemy, as level 3 | 3 | 3 | scroll |
| Shadow Bind | A stun roll on one enemy (bosses resist 50 %) | 4 | 4 | side quest |

Shadow Step and Keen Edge stack with Assassinate's boss crit, which is the intended combination: a turn spent setting up, then the strike. The three Releases make the ninja an area attacker without spells.

### 7.7 Chapel prayers (user, 2026-12-03)

The cleric and paladin learn Faith abilities by praying at a town's chapel and paying a tithe (D-RX39), one prayer per chapel. Tithes are starting values and also act as a late-game gold sink. Costs in Faith are given as the matching spell level.

| Chapel | Prayer | Effect | Faith (as level) | Cooldown | Tithe (G) |
|--------|--------|--------|------------------|----------|-----------|
| (starter) | Pray | Party heal 10 %, 70 to 85 % answered, 1 in 10 a miracle that cures statuses | free | 3 | none |
| (starter) | Mend | Heal one ally 25 % | 1 | 2 | none |
| Cornelia | Purify | Cure every status on one ally | 2 | 3 | 500 |
| Pravoka | Sanctuary | Party defence +20 % for 3 turns | 3 | 5 | 1,500 |
| Elfheim | Ward of Life | Party immune to death and stone touches for 3 turns | 4 | 6 | 3,000 |
| Melmond | Holy Light | Holy damage to every enemy, x2 against the undead | 4 | 3 | 5,000 |
| Crescent Lake | Mass Mend | Heal the party 25 % | 5 | 4 | 8,000 |
| Onrac | Rebirth | Revive one fallen ally at 10 % HP, once per ally per battle | 6 | 8 | 15,000 |
| Gaia | Haven | Party regen (3 % max HP per tick) for 4 turns | 6 | 6 | 25,000 |
| Lufenia | Miracle | Full party heal and cure, once per battle | 8 | - | 40,000 |

Chapels need a map each. Cornelia has its shrine house (`cornelia-house-shrine`), and the other towns need one in the layout pass (a later content pass, like the side quests).

## 8. Class identity beyond abilities

### 8.1 Stat deltas

Stats use the real names `hp`, `strength`, `agility`, `intelligence`, `vitality`, `luck`. A class has `baseStats` and an integer `statGrowth` per level, and a stat at level L is `base + growth x (L - 1)` (`Character.ts:63-71`). Percent offsets would round to nothing on growth values of 0 to 5, so Remix uses integer deltas on base and growth. The rule: result base is at least 1, result growth is at least 0, and every delta is an integer. Deltas apply to the source class of a copy. The promoted class applies the same deltas to its own source (knight, ninja, master, wizards). Each cell shows the level-40 value of the source, then the remix value. Sanity rule: no stat leaves 0.5 to 1.5 times its source at level 40, except where the identity needs it (listed below). Abilities scale from the stat named in their `scale` field, so intelligence is the potency stat for the tinker, beastmaster, aeronaut and scholar lines.

| Class (base) | Source | Deltas base/growth | HP | STR | AGI | INT | VIT |
|--------------|--------|--------------------|----|-----|-----|-----|-----|
| barbarian | warrior | HP +5/+2, VIT -2/-1 | 542>625 | 176>176 | 44>44 | 1>1 | 127>86 |
| landsknecht | warrior | VIT +2/+0, AGI +1/+0 | 542>542 | 176>176 | 44>45 | 1>1 | 127>129 |
| dark_fighter_hero | warrior | HP -5/-2, STR +2/+1, INT +4/+1, VIT -2/-1 | 542>459 | 176>217 | 44>44 | 1>44 | 127>86 |
| legionnaire | warrior | HP +3/+1, VIT +3/+1, AGI -1/+0 | 542>584 | 176>176 | 44>43 | 1>1 | 127>169 |
| shieldmaiden | warrior | HP +4/+1, VIT +3/+1, STR -2/-1 | 542>585 | 176>135 | 44>44 | 1>1 | 127>169 |
| diver | warrior | HP +5/+1, STR +1/+0, VIT +2/+0, AGI -1/+0 | 542>586 | 176>177 | 44>43 | 1>1 | 127>129 |
| hunter | thief | STR +2/+0, AGI -2/-1 | 337>337 | 88>90 | 171>130 | 5>5 | 44>44 |
| ronin | thief | HP +4/+1, STR +3/+1, AGI -2/-1 | 337>380 | 88>130 | 171>130 | 5>5 | 44>44 |
| arquebusier | thief | STR +2/+0, AGI -3/-1, LUK +2/+0 | 337>337 | 88>90 | 171>129 | 5>5 | 44>44 |
| fencer | thief | HP -3/-1, STR -2/+0, AGI +3/+1, LUK +2/+0 | 337>295 | 88>86 | 171>213 | 5>5 | 44>44 |
| aeronaut | thief | HP -2/+0, AGI +1/+0, INT +3/+1, LUK +2/+0 | 337>335 | 88>88 | 171>172 | 5>47 | 44>44 |
| beastmaster | monk | HP -3/-1, STR -3/-1, INT +4/+1 | 501>459 | 171>129 | 86>86 | 3>46 | 127>127 |
| tinker | monk | STR -4/-1, INT +4/+1 | 501>501 | 171>128 | 86>86 | 3>46 | 127>127 |
| witch_hunter | monk | STR +1/+0, INT +3/+1, LUK +2/+0 | 501>501 | 171>172 | 86>86 | 3>45 | 127>127 |
| dancer_hero | monk | HP -4/-1, STR -3/-1, AGI +2/+1, VIT -2/-1 | 501>458 | 171>129 | 86>127 | 3>3 | 127>86 |
| cleric | white_mage | HP +5/+3, STR +5/+2, VIT +3/+1, INT -3/-1, AGI -1/+0 | 259>381 | 44>127 | 47>46 | 171>129 | 42>84 |
| clockmaker | white_mage | HP -2/+0, AGI +2/+1, INT -2/+0 | 259>257 | 44>44 | 47>88 | 171>169 | 42>42 |
| shaman | black_mage | HP +4/+2, STR +2/+1, VIT +2/+1, INT -2/-1, AGI -1/+0 | 259>341 | 44>85 | 47>46 | 171>130 | 42>83 |
| warlock | black_mage | HP -2/+0, INT +1/+0, LUK +2/+0 | 259>257 | 44>44 | 47>47 | 171>172 | 42>42 |
| gravity_adept | black_mage | HP -2/+0, AGI +2/+1, INT -1/+0 | 259>257 | 44>44 | 47>88 | 171>170 | 42>42 |
| rune_knight | red_mage | HP +4/+1, STR +3/+1, INT -2/+0, VIT +1/+0, AGI -1/+0 | 342>385 | 88>130 | 88>87 | 88>86 | 83>84 |
| scholar_hero | red_mage | HP -3/-1, STR -3/-1, INT +4/+1, AGI -1/+0 | 342>300 | 88>46 | 88>87 | 88>131 | 83>83 |
| bard | red_mage | STR -2/-1, AGI +2/+1, LUK +3/+0 | 342>342 | 88>47 | 88>129 | 88>88 | 83>83 |
| apothecary | red_mage | HP -2/+0, STR -2/-1, INT +2/+1, LUK +2/+0 | 342>340 | 88>47 | 88>88 | 88>129 | 83>83 |
| automaton | red_mage | HP +5/+2, VIT +3/+1, STR +2/+1, AGI -2/-1, INT -2/-1 | 342>425 | 88>129 | 88>47 | 88>47 | 83>125 |

Exceptions to the sanity rule are intended. The cleric is a hybrid (HP +47 %, STR x2.9, VIT x2, INT -25 %) because its source has almost no fighting stats. The scholar, bard and apothecary drop to 0.52 to 0.53 of their source's strength, and the automaton to 0.53 of its agility and intelligence, because their abilities do not scale from those stats. The dark fighter, beastmaster, tinker, witch hunter and aeronaut gain intelligence from 1 to 5 to a level-40 value near 45, since their abilities scale from it and they cast nothing. Agility on the warrior sources moves only through base deltas because their growth is 1. The ATB rate moves with `agility^0.45`, so the agility changes in the table move the rate by 10 to 25 %.

### 8.2 Weapon families

**Superseded 2026-12-20 by `docs/REMIX_GEAR_PLAN.md`** (23 families, primary and secondary families per line, the weapon list). The text and table below are kept for the record.

Pass HW (docs/HERO_WEAPON_PLAN.md 2.3, 2026-12-10) put a fine-grained gameplay `family` on every weapon in `items.yaml` itself (sword, katana, great_sword, rapier, knife, axe, hammer, staff, nunchaku, claw; Remix adds spear, bow, gun, instrument, tome, tool), which also drives the battle look and attack motion. The Remix equipment groups below are unions of those families (sword = {sword, katana, great_sword, rapier}; axe and hammer = {axe, hammer}; book and rod = {tome, staff}), and `remix/families.yaml` tags armour only. Originally: each existing weapon and armour item gets a `family` tag in `remix/families.yaml`. `items.yaml` has no bows, guns, instruments or spears, so those families begin empty and the classes fall back to the `copyOf` equipment list in Remix until RX5 adds a short item list. Pass CG-2 added 16 gear items of the original. They fill existing families: the Katana (usable by the `ninja` class, so only the samurai line reaches it through `copyOf`) joins the sword family and is added to the ronin line by the family tag, the Light Axe (warrior, knight and ninja) joins the axe family and the barbarian line, and the Heal Staff and Mage Staff give the cleric and warlock lines their rods. The two books for the scholar line are still needed. No missing family is filled, so the new-item count stays 22.

| Family | Classes | New items needed |
|--------|---------|------------------|
| Sword | warrior line, legionnaire, rune knight, ronin, fencer lines, samurai line (Katana, Were, Rune, Dragon, Giant and Bane Swords) | None |
| Axe and hammer | barbarian line (Light Axe). Remix only: the barbarian line has two weapon slots and no shield or hands slot (user, 2026-12-03). Both weapons attack in one Fight, the off hand at x0.75 | None |
| Spear and lance | landsknecht, shieldmaiden, diver lines | 4 spears |
| Bow | hunter line | 4 bows |
| Gun | arquebusier line | 3 guns and 3 ammo types |
| Instrument | bard line | 3 instruments |
| Book and rod | scholar, warlock, cleric lines (Heal Staff, Mage Staff for the last two) | 2 books for the scholar line |
| Tool | tinker, apothecary lines | 3 tool kits |
| Fist | monk, dancer lines, jester line (no weapon, unarmed only) | None |
| Staff | mage lines | None |

## 9. Job system update

Classic keeps its single promotion at the Ordeal and no passives. Remix adds three layers and drops none. First, the promoted ability (section 5.3) is an optional step at S19, and ability growth through side quests and town missions is a later pass. Second, each class learns two or three passives (for example thief: Quick Fingers, better escape, Pickpocket) that unlock at a level and apply at all times. Third, after promotion one passive slot may hold a passive from the base class, in the manner of the 16-bit sequels. Version 1 delivers the base and promoted abilities. Passives and the cross-class slot are RX7. Classes stay fixed for the playthrough. A free class change with 62 classes would multiply the balance work.

## 10. Items

### 10.1 Items in the data

`items.yaml` has these consumables: potion, hi-potion, ether, antidote, soft, phoenix down, tent, cabin and house. Eye drops and elixir do not exist, and version 1 adds none. Hi-potion, ether and phoenix down come from chests and no shop stocks them (`shops.yaml` still lists potion, antidote and soft only). They start in act 1, in the maps of stage S0 (`quest.yaml` maps `cornelia` and `cornelia-*`). Earliest sources at 2ef33e2e (all under `assets/maps/ai/`): hi-potion `cornelia-castle-cellar.yaml:24`, ether `cornelia-house-apprentice.yaml:21` and `cornelia-castle-cellar.yaml:45`. The Cornelia treasury's phoenix down (`cornelia-castle.yaml:129`) now sits inside the royal vault room, behind an iron door that needs the Mystic Key (`cornelia-castle.yaml:153`, pass PT3-R2), and the key comes at S8. The first open phoenix down is therefore in Marsh Cave B2 (S5), then the Western Keep 1F (S6) and the Elfheim vault (`elfheim-vault.yaml:35`, S9). The dwarf hall's five advanced items (S10) are in the strongroom, also a Mystic Key room. Pass CG-2 added 22 chests, all gear, and no consumable chest changed. Each source holds one or a few items, so the supply is small before S11 and large after. Soft is sold at three shops. Tent, cabin and house are field-only and unchanged.

### 10.2 Cooldowns and tiers

Each battle consumable has a cooldown in battle seconds, shared by the whole party. After a potion is confirmed, potions are locked for the cooldown, and the item list shows the time left. Worn-item `battleSpell` casts (`itemCast.ts`) get cooldowns in the same table. There are 12 such items at 088995f3 (7 before CG-2, which added the Bane Sword, Light Axe, Heal Staff, Mage Staff and Heal Helmet). MUTE blocks them as it blocks consumables (CG-1). Tiers apply in battle only. The field menu is unchanged.

| Item | Tier (withdrawn, D-RX38) | Cooldown (battle s) | Effect in data |
|------|------|---------------------|----------------|
| Potion | basic | 10 | Restores 30 HP to one ally |
| Antidote | basic | 8 | Cures poison on one ally |
| Soft | basic | 20 | Cures stone on one ally |
| Hi-potion | advanced | 18 | Restores 120 HP to one ally |
| Ether | advanced | 40 | Remix: restores 30 % of one ally's max MP (Classic text: 1 spell charge per level). Sold in Remix shops |
| Hi-Ether (new, Remix only) | advanced | 60 | Restores one ally's full MP. Sold in late Remix shops |
| Phoenix down | advanced | 30 | Revives one fallen ally with 1 HP |
| Worn `battleSpell` items | none | 45 | Per equipped item. Invoked only by the item's role (10.5), for half the spell's cost or 1 fill of recovery, at most twice per battle |

At mid-game a party of four heroes with 2.5 s fill times makes 1.6 actions per second. A 10 s potion cooldown then allows one potion per 16 party actions, or one per 4 actions of each hero. The whole party can heal at most 3 HP per second from potions and 6.7 HP per second from hi-potions. These values are the first guess for RX2.

### 10.3 Class access (revised 2026-12-03)

Standard consumables (Potion, Hi-Potion, Ether, Hi-Ether, Phoenix Down, Antidote, Soft) have no class limit in Remix (D-RX38). Anyone can use them in battle, within the item cooldowns of 10.2. So every class can heal late in the game, while the healers keep what consumables can't do: Prayer, Remedies, white magic and the healing items of 10.5. The only items with a class limit are the magical items (10.5).

### 10.4 Carry cap

A carry cap per consumable (for example 20, classic 99) would also reduce stockpiling. It is optional and listed as an open decision. A cap changes shops and chests, so the item obtainability test needs a remix variant.

### 10.5 Magical items (D-RX33, revised 2026-12-03)

The worn items with a `battleSpell` are the magical items. Their spell can be invoked only by the classes of their role, and anyone who can equip one still gets its stats.

| Role | Items (spell) | Who can invoke |
|------|---------------|----------------|
| Healing | Heal Staff (HEAL), Heal Helmet (HEAL), White Robe (INV2) | white mage line, cleric and paladin, apothecary and plague doctor |
| Arcane | Mage Staff (FIR2), Wizard Staff (CONF), Black Robe (ICE2) | black and red mage lines |
| Martial | Thor's Hammer (LIT2), Zeus Gauntlet (LIT2), Power Gauntlet (SABR), Defender (RUSE), Bane Sword (BANE), Light Axe (HRM2) | any class that can equip it |

An invocation costs half the spell's cost (5.4) from the user's pool. A user with no pool pays 1 fill of recovery instead. Each item invokes at most twice per battle, on its 45 s cooldown, and MUTE blocks it. Remix equip rules for these items follow the class's weapon family (8.2) and, until RX5, the `copyOf` list.

## 11. Other modernising changes

| Change | Description | Recommendation |
|--------|-------------|----------------|
| Defend for all | Halve damage, gauge to 25 % | v1 |
| Basic enemy HP bar and Scan | A thin HP bar over a struck enemy. Study adds weakness data | v1 |
| Enemy cast telegraphs | Spell name and cast bar above a casting enemy. Interrupts matter | v1 |
| Repeat last command and auto-battle | One key repeats the last command per hero. Auto picks Fight for the party | v1 |
| XP to fallen members | Fallen heroes earn half XP | v1 |
| Rows (front and back) | Back row halves physical damage dealt and taken except ranged weapons | Later, with Formation |
| Limit break or trance | Gauge fills by damage taken, one strong action | Later |
| Ambush starts | Preemptive and back attacks | v1, reuse the classic CG-4 roll (section 4.3) |
| MP pool instead of charges | One pool per caster | Open (changes 64 spells and shops) |
| Encounter rate retune | ATB battles may run longer | Measure first, then retune |
| The original's spell audit under ATB | LOCK, RUSE, TMPR and similar spells weak or inert | Later |
| Difficulty presets | | No. The Boosts screen covers this |

## 12. Testing and balance

Remix tests live under `tests/battle/remix/`, `tests/scenes/battle/remix/` and `tests/balance/remix/`. Unit tests cover the opening mapping (surprised, first strike and normal gauge starts, the freeze end and the certain Run), confusion at the turn boundary, MUTE blocking Item and refunding the cooldown, a touch status cancelling a cast, the all-stone defeat, and `AtbClock` (the pinned fill times of section 4.1 within 0.05 s, the pipeline order, haste, slow, stop, stone, the sleep wake path), the ready queue, timeline prediction against a brute-force simulation, cooldown start and refund, cast cancel, the reaction order, the targeting wrapper and each ability's effect. All use a fixed `dt` and an injected RNG.

Balance bounds follow the existing margin rule: each sits at least 3 points from its measured value, and a count bound in party turns keeps 2 turns of margin (D-C7-19). Invariants assert exactly and carry the word invariant in the name.

| Test | Definition |
|------|------------|
| Baseline | RX1 first measures the classic win rate of the typical and aggressive policies at each boss stage band's lower and upper level with the stage's kit party. These rates are the reference. |
| Band check | For each boss stage with band [lo, hi]: the remix typical policy's win rate at level lo is within 15 points of the classic reference, and at level hi it is at least 85 %. |
| Chaos | At level 40 with the `chaos_forms` party over 400 seeds per policy: win rate in [85, 98] %, median party turns within 20 % of 60 (12 classic rounds x 5 heroes, 4.11), every form acts at least twice in 98 % of wins. Tempo 1.0 gives 4.0 hero actions per Chaos action (section 4.8). |
| Zone check | For the S24 to S28 encounter tables, the party's HP lost per fight under the typical policy stays within 20 % of the classic value measured in RX1. A larger gap enables the `enemyTempo` multiplier (default 1.0) in `enemy-speed.yaml` for those zones. |
| Item-only sustain | A policy that heals only with items fights the S24 to S30 bosses at band-lower level. It loses in at least a measured share of seeds, and the bound sits 3 points from that measured value (the existing margin rule). This is a measured bound and not an invariant. |
| Item data check | An exact data test: each boss's mean damage per second from the RX1 baseline exceeds 2 times 9.7 HP per second, where 9.7 is the party's best item healing rate (3.0 from potions, 6.7 from hi-potions). A boss below that line fails the test and is reviewed. |
| No-healer party | (Revised 2026-12-03.) A party with no white mage, cleric or apothecary, all consumables open to everyone, against Garland (S0), the S5 Piscodemon, the S11 vampire, S13 lich, S18 dragon zombie, S24 drowned sovereign and S28 hollow seraph at band-lower level. Its win rate is within 25 points of the same party with a cleric. A wider gap means more healing for consumables or for the non-healer classes. |
| Role contribution | Per class at levels 10, 25 and 40: contribution per party second is damage dealt plus effective HP healed plus damage prevented (Defend, reactions, shields) plus enemy gauge-seconds delayed times enemy mean damage per second plus ally gauge-seconds granted times ally mean damage per second plus revived heroes' remaining output. It stays within 0.6 to 1.5 times the median of all classes. This replaces a damage-only band that fails support classes. |
| Structural | Every class has an ability record or the pure-caster marker. No two ability records share a signature. Every overlay id exists in the classic data. The classic suite hash matches. No classic module outside section 3.4 imports the remix engine. |

The classic verifier (`npm run quest -- --strict`) is unchanged. It models the walk and levels, not the battle engine, and the world is the same.

## 13. Phases

| Phase | Content | Acceptance criteria or new mechanics |
|-------|---------|---------------------|
| RX0 | `GameMode`, `modeSelect` scene, `Game.mode`, `SaveData.mode`, overlay loader, class registry swap audit of 11 files, isolation tests | Classic suite passes unmodified. A v6 save without `mode` loads as classic. The guard tests fail on a seeded violation. No behaviour change. |
| RX1 | `AtbClock`, `RemixBattleMachine`, `RemixStatusTracker`, `RemixBattleScene`, ATB bars, timeline, Wait and Active, Pause, the classic command set, the opening mapping, the baseline measurement | The pinned fill times of section 4.1 hold within 0.05 s. Timeline prediction matches a brute-force run for 1000 random states. Sleep reaches its wake roll in a test. Garland and one zone fight finish for both policies. The scene holds 60 fps with 4 heroes and 9 enemies in the browser check. |
| RX2 | Defend, item cooldowns, magical-item roles (10.5), enemy HP bar, cast telegraphs, repeat last command | The item list shows cooldowns and tier reasons. The item-only sustain invariant passes. The fighter lock-out result is recorded and decides D-RX20. |
| RX3 | Abilities for the classic 12 (rows 1 to 6), cast shares, the steal table | Every classic class has a record. Each ability has a unit test. The steal table loads with overrides for the stage bosses. Band checks hold for the stages up to S18. |
| RX4a | Rows 7 to 12 | Mechanics: stance system, reaction system, untargetable state, revive, tether, HP cost, damage to all, gauge push, accuracy buff,. |
| RX4b | Rows 13 to 17 | Mechanics: sure-hit flag, half-gauge refund, ammo items, reload lock, Float status, airship flag read, taunt and mark. |
| RX4c | Rows 18 to 20 | Mechanics: party-side actors with `PartyActorView` and mirroring, tame rule, `SUMMON:` flags, device scripts, dispel, interrupt, silence. |
| RX4d | Rows 21 to 25 | Mechanics: channels, terrain keys from the battle background, gauge manipulation, `DamageLog`, totem zone, shapeshift stance, curses with Doom timer, raise dead. |
| RX4e | Rows 26 to 31 | Mechanics: percent-HP damage, banish with timeline removal, enchant, absorb, study and `STUDIED:` flags, Lore list, songs, Mix recipes, poison clouds, Program engine and editor, Mimic. |
| RX4f | Row 32, after the Classic import of the jester pair | Mechanics: the wild turn roll, the spell cap and level roll, the trick table with Showstopper's resistance override, the no-menu actor, Encore, the `itemTier: none` rule. Tests of section 7.4. |
| RX5 | Stat deltas (section 8.1), weapon families, the new item list | The role contribution bound holds at levels 10, 25 and 40. The equipment fallback test passes. |
| RX6 | Bosses and Chaos under ATB: tempo, form changes, interludes, arrival turns | The Chaos row of section 12 holds. The F3 crack plays before F4 in every seed. The cast-cancel rule passes. |
| RX7 | Optional: rows, passives and the cross-class slot, MP pool, limit breaks | Each item decided by the user, with its own acceptance list. |

Acceptance for every RX4 batch: three fights per class in the batch, with the typical policy and the stage kit party. The base class at level 12 against the S6 Astos fight (band 10 to 13), the promoted class at level 27 against the S24 drowned sovereign (band 27 to 30), and the promoted class at level 31 against the S28 hollow seraph (band 31 to 34). Each win rate is at least the RX1 classic reference for that fight minus 15 points, which matches the band check of section 12. Swapping the class for a warrior changes the win rate by at most 25 points. The uniqueness test passes and the batch's art ask list is delivered. Each phase ends with `npm run build`, `npm run test:fast` and the phase's own tests. The integrator's batch rules apply.

## 14. Art asks

The user renders new sprites in ChatGPT from packs we prepare. Counts are estimates fixed when each pack is made.

| Asset | Count | Phase |
|-------|-------|-------|
| ATB bar frame, fill, cast bar, timeline frame, cast marker, Haste and Slow arrows, READY text | 8 | RX1 |
| Timeline icons: 62 class icons and 7 enemy family icons (none, magical, undead, aquatic, dragon, giant, were) | 69 | RX1 |
| Cooldown and lock icons | 4 | RX2 |
| Ability FX for the classic 12 (Break, Steal, Assassinate, Focus, Burst, Doublecast, Sentinel, Cover) | 9 | RX3 |
| FX and icons by batch: RX4a 11, RX4b 9, RX4c 10 (including 4 sprites), RX4d 12, RX4e 10 | 52 | RX4 |
| Turret, drone, two totems, three gadgets | 7 | RX4 |
| Dragoon jump frames (off-screen and landing) from the 160 x 144 lance cells | 2 | RX4a |
| Weapon sprites for spears, bows, guns, instruments, books and tools (4 + 4 + 3 + 3 + 2 + 3, plus 3 ammo icons) | 22 | RX5 |

Summons, raised dead and tamed beasts reuse the 131 enemy records' sprites with a tint, mirrored by `PartyActorView`. Dance effects reuse the staged battle backgrounds as terrain keys.

## 15. Risks

| Risk | Effect | Mitigation |
|------|--------|------------|
| File ceilings: `BattleScene.ts` 542 of 594, `BattleStateMachine.ts` 587 of 592, `SpellExecutor.ts` 302 of 314, `types/index.ts` 441 of 442 | A shared interface needs edits those files cannot take | D-RX3 and D-RX4 and a new types file with a module augmentation. A shared interface only as its own line-neutral pass. |
| ATB against boss scripting | Chaos forms, floors and interludes were written for rounds | Section 4.7 maps each concept. RX6 tests each. |
| Balance of 62 classes | Many abilities, many interactions | Lever groups (7.1), caps, role contribution (RX5), batch rollout (RX4). |
| Wait-mode feel | Menus may feel slow or pressured | Wait is a charge-time battle by design. RX1 playtest before RX2. |
| Item lock-out | Fighter parties cannot revive or restore charges | D-RX19, D-RX20, the lock-out test and a fallback. |
| New engine features | Reactions, filters, actors, Program and Rewind are new engine code | Each ships in the batch that needs it, with its own tests. |
| Scope creep | 31 ability rows, 25 stat rows, new items and art | Phase gates and per-phase art counts. |
| Classic regression | A shared helper edit changes Classic | Isolation tests and the classic hash test. |
| Active mode with x4 battle speed | Pressure rises without consent | Section 4.4 ignores battle speed for the Active gauge clock. |

## 16. Decision summary for the user

D-RX3 (separate scene), D-RX6 and D-RX7 (no speed cap, boss tempo from base rates), D-RX8 (Haste, Slow and Stop), D-RX11 (clock stops in animations), D-RX15 (tiers by level), D-RX19 (soft basic), D-RX25 (Defend 25 %), D-RX28 (copy-class magic), D-RX29 (ambush reuses the classic roll), D-RX31 and D-RX32 (classic status rules and learn lists apply) changed or arrived in the revisions. The rest carry over.

## 17. Open questions for the user

1. Engine split (D-RX3). `BattleScene` is 52 lines from its ceiling, so we propose a separate `RemixBattleScene`. Do you accept the separate scene, and a shared interface only after an extraction pass?
2. Animation clock (D-RX11). The clock stops while an action animates, so Wait mode plays as a charge-time battle. Do you want that, or gauges that run through animations (the 16-bit sequels' Active feel, with overlapping actions and a harder test harness)?
3. Item access (section 10.3). Advanced items need item-trained classes and soft is basic. If the lock-out test shows a gap over 25 points, should fighters get hi-potions at double cooldown, or should the advanced list grow?
4. Carry cap. Should Remix cap consumables at 20, or keep 99 and rely on cooldowns?
5. Settled (2026-12-01): MP for Remix casters, with MP reloads sold in Remix shops (D-RX16, 5.4).
6. Run input. Is a held key acceptable, or do you want Run as a menu row?
7. Enemy timeline slots. Show enemy order on the timeline by default, or only after a Study?
8. Settled (2026-12-03): no level tiers. Base and promoted abilities only, with growth through the world in a later pass (D-RX15, 5.3).
9. Channels (Sing, Dance, Program). A channel with no menu may feel passive. Should a channel ask for a confirm each turn?
10. Mimic scope. Mimic copies party abilities only. Should it also copy enemy abilities?
11. Stat deltas (section 8.1) are guesses. Review before RX5, or let simulation set them?
12. New weapons (section 8.2). 22 new items are needed (19 weapons and 3 ammo types). Do you want to render them, or should the classes keep their `copyOf` gear in Remix?
13. Settled (2026-12-03): Spell Mastery is dropped. Only the mage lines cast spells (D-RX37).
14. Copy-class magic (section 7.3). We keep full lists for clerics, necromancers and sages, trim others and drop magic from 10 copy classes with non-magical identities. Trimmed lists also follow the classic `learnBy` lists. Do you want to review the list class by class?
15. Party-side actors (section 6.5). Three actors per party and no XP share. Is that the right scope for pets, devices and raised dead?
16. Active mode and battle speed. Active mode ignores the x2 and x4 boost for gauges. Do you prefer a warning in Config instead?
17. Late enemy pace (section 4.1). Non-boss enemies fall behind fast heroes after about level 25. Do you accept the shift, or add a per-zone `enemyTempo` multiplier now?
18. Settled (2026-11-30): the Classic import running in its own thread decides the Classic jester. Remix builds on its record.
19. Settled (2026-11-30): Showstopper also confuses the Chaos forms. The Chaos bound of section 12 is also measured with a jester in the party.
20. Settled (2026-12-01): Chooser of the Slain is replaced by Valkyrie's Mark, a guard against death that never revives (section 7, row 11).
21. Settled (2026-12-03): the Remix intro drops "four" from the two hero-count lines for now (4.11). The intro overhaul comes later.

## 18. Revision 2: review response

| # | Finding | Fix | Section |
|---|---------|-----|---------|
| 1 | Haste, Slow, Stop, ambush, status durations, sleep under a frozen gauge | Remix-only statuses in `RemixStatusTracker`. FAST and SLOW cast Haste and Slow through a router and skip the agility change. Classic statuses keep own-turn counts. Sleep and stun do not freeze the gauge, so the wake roll runs. Ambush dropped. | 4.2, 4.3, D-RX8, D-RX29 |
| 2 | Round mapping gaps | Rows for `turnNumber` (enemy's own action count), item reservation, cooldown start, Chaos cast across a form change. "Re-chosen queued slots" removed. | 4.7, D-RX18, D-RX30 |
| 3 | Isolation contradictions and file budgets | Loader moved to `src/battle/remix/remixData.ts`. Nine touched files listed with line counts and budgets. `types/index.ts` gets a new types file (revision 4: by module augmentation, with no added line). `BattleStateMachine.ts` is 587 of 592 at 088995f3. | 3.2, 3.4, 3.5, 15 |
| 4 | Spell carriers and menus | Per-class table of all 62 classes from `spellLevels` and `copyOf`. Copy-class magic policy. Ability row rule fixed for the red wizard. | 5.1, 7.3, D-RX28 |
| 5 | Boss speed against Chaos bounds | Boss fill time `tempo / r_mean` with arithmetic for the `chaos_forms` party and Garland. | 4.8, D-RX7 |
| 6 | Party cap and pipeline | Cap dropped. Pipeline order defined. Pinned fill times replace the ratio criterion. | 4.1, D-RX6, 13 |
| 7 | Weak acceptance criteria | Item-only sustain invariant, fighter lock-out test from S11, promoted and late-boss fights per RX4 batch, role contribution metric, concrete band check, per-hero versus party potion rate. | 10.2, 12, 13 |
| 8 | Ability schema and new engine features | Schema, effect kinds, signature, targeting wrapper, reactions, party-side actors, Program, Rewind, steal and Mix data, per-batch mechanics lists. | 6, 13 |
| 9 | Items | Soft is basic. Tiers apply in battle only. Ether text matches the data. Only real items listed. | 10.1, 10.2, D-RX19 |
| 10 | Promotion and tiers | Tiers at 1, 8, 16, 24, 32 (revision 2), withdrawn on 2026-12-03 in favour of base and promoted abilities only. | 5.3, D-RX15 |
| 11 | Stat offsets | Integer base and growth deltas on the real stat names, with level-40 values and a sanity rule. Cleric given a hybrid profile. | 8.1, D-RX17 |
| 12 | Distinctness | Defend refunds 25 %. Hedgehog, Riposte and Cover have distinct triggers. Shout, Testudo, Wedge and Sing own different stats. | 5.1, 6.3, 7, 7.1, D-RX25 |
| 13 | Wait mode, Boosts, accessibility | Wait mode named as a charge-time battle. State table, pass and cancel rules, Active ignores battle speed for gauges, Pause key, shape and text markers, no full-screen flash. | 4.4, 4.6 |
| 14 | Save data and art | `SaveData.mode` plus `SUMMON:`, `STUDIED:` and `STOLEN:` flags. `parseRemix` for RX7. Mirroring and a layout path for party-side actors. Art counts per phase with 69 timeline icons. | 6.5, 6.7, 14 |

## 19. Revision 3: review response

| # | Finding | Fix | Section |
|---|---------|-----|---------|
| 1 | Boss tempo cancelled party speed effects | `r_mean` uses base rates `r0` of the living heroes, recomputed on a fall or revive. The boss runs its own modifiers and statuses, with half delays. A test pins the Haste effect (4.0 to 6.0). | 4.8, D-RX7 |
| 2 | Advanced items exist in act 1 | Earliest sources listed with file and line. The lock-out test adds Garland and the S5 Piscodemon. | 10.1, 12 |
| 3 | `PartyCreationScene` flag | A `PartyCheckOverlay` pushed from the remix `exploration` factory in `main.ts`, listed in the touched-files table. | 3.1, 3.4, 10.3, D-RX20 |
| 4 | RX4 floor against the band check | Floor is the RX1 classic reference minus 15 points. | 13 |
| 5 | Late enemy pace | Stated limit (agility 29 gives 2.53 s against 1.28 s), a zone check for S24 to S28 and open question 17. | 4.1, 12, 17 |
| 6 | Item-only sustain not an invariant | Measured bound with the 3-point margin, plus an exact data check against 2 x 9.7 HP per second. | 12 |
| 7 | Pass with one ready hero | The menu closes and the clock runs to the next fill. | 4.4 |
| 8 | Minor fixes | Agility 160 fills in 1.17 s. File counts stated as nine existing plus one new. Registry audit additions go on the 3.4 list and the guard allowlist. `AGENTS.md` figures noted as stale (573 lines, save v6). | 3.4, 3.5, D-RX7 |

## 20. Revision 4: rebase onto 088995f3

The plan was rebased from ba3b8ced to `mainline` 088995f3 (35 commits: the stage-balance passes S1-4c to S1-5 and the classic-gaps pass CG-0 to CG-11). Each fact below was checked in the code at HEAD.

| Change at HEAD | Effect on the plan | Section |
|----------------|--------------------|---------|
| CG-4 added the opening roll (`openingRound.ts`, `BattleTrigger` passes `BattleConfig.opening`, formation `surprise` rates in `enemies.yaml`) | D-RX29 reversed. Remix reuses the roll and maps it onto gauges (surprised: party 0 and enemies 100. First strike: party 100 and enemies frozen until each hero has taken a turn, with Run certain). Ambush removed from non-goals and RX7. | 1, 4.3, 4.4, 4.7, 11, 13, D-RX29 |
| CG-9 added `confuse` to `StatusEffect` (nine members) | Status count and list updated. Confusion is checked at the enemy's turn boundary after sleep and stun, through `confusedCommand` and `castConfusedFire`. It has no duration and no rate effect. | 4.2, 4.7, D-RX31 |
| CG-1: only death, stone and poison outlast a battle. MUTE blocks Item. Hero recovery rolls (paralysis 25 %, sleep by maximum HP). Line numbers moved | Wake text rewritten with the new rolls and lines (`StatusTick.ts:27-30`, `:72-91`). The Remix machine calls `leaveBattle` at battle end. MUTE blocks Item and refunds the cooldown. Silence does not block abilities. | 4.2, D-RX31 |
| CG-3: enemy touch statuses and the all-fallen-or-stone defeat | Cover, Hedgehog and Riposte rules say who takes the touch roll. Party-side actors take no touch status and never count for defeat. A touch that costs the turn cancels a pending cast. | 4.7, 6.3, 6.5, D-RX31 |
| CG-8: `maxCharges` 4 on the knight, the ninja and 11 copies | The derived classes keep `maxCharges`. Only the knight, the ninja and the valkyrie keep magic, so the cap matters for three classes. | 5.4, 7.3, D-RX32 |
| CG-7: `learnBy` in `spells.yaml`, applied by `classCanLearn` to every class with a `copyOf` | A trimmed copy learns the intersection of its remix cap and its source's list. All 62 classes are bound today. | 7.3, D-RX32 |
| CG-2: 16 gear items in 22 chests, 5 of them with `battleSpell` | Weapon families note the Katana, the Light Axe and the staves. The new-item count stays 22. The worn-item row says 12 items. No consumable chest changed. | 8.2, 10.1, 10.2, 14 |
| CG-10: the Piranha fills bestiary slot 51 | Enemy records are 131 (128 bestiary entries and 3 forms). Steal and art counts updated. | 6.4, 14 |
| CG-5 and CG-6 (music and field poison) | Field poison stays classic in both modes. Music needs no Remix change. | 4.2 |
| S1-4c to S1-5 changed stage `grind` values, not bands | Stage bands, bosses and the cited fights match `quest.yaml` at HEAD: S0 Garland [2, 3], S5 Piscodemon [8, 11], S6 Astos [10, 13], S11 vampire [13, 16], S13 lich [16, 19], S18 dragon zombie [24, 27], S19 [24, 27] optional, S24 drowned sovereign [27, 30], S27 [29, 32], S28 hollow seraph [31, 34]. The tier landing bands hold. Class and `chaos_forms` agility are unchanged, so the pinned fill times hold. Non-boss enemy agility still tops out at 29. | 4.1, 5.3, 12, 13 |
| Advanced-item sources | Earliest sources re-listed with file and line: hi-potion `cornelia-castle-cellar.yaml:24`, ether `cornelia-house-apprentice.yaml:21` and `cornelia-castle-cellar.yaml:45`, phoenix down `cornelia-castle.yaml:127`. No shop sells them. | 10.1 |
| File figures at HEAD | `BattleStateMachine.ts` 587 of 592, `BattleScene.ts` 542 of 594, `SpellExecutor.ts` 302 of 314, `types/index.ts` 441 of 442, `SaveManager.ts` 224, `BattleTrigger.ts` 220, `Game.ts` 207, the rest unchanged. `types/index.ts` takes no added line, because `mode` joins `SaveData` by module augmentation in `src/types/remix.ts` (the CG pass used `src/types/classic.ts` the same way). `SAVE_VERSION` is still 6. | 3.4, 15, D-RX3, D-RX4, D-RX24 |
| `AGENTS.md` was updated | Its save version (6) now matches. Its known-exceptions line still lists `BattleStateMachine.ts` 566 and `BattleScene.ts` 541, so the note says so. | 3.4 |
| Moved line numbers | Updated: `BattleStateMachine.ts` `turnNumber` 292, `selectAction` 304-305, `reservedItems` 285, defeat check 554, Run 477, confusion 302, silence 526. `StatusEffects.ts` `tick` 54-71. Unchanged and re-checked: `BossAI.ts:13`, `bossForms.ts:42`, `ActionResolution.ts:54`, `bestiaryModel.ts:33`, `Character.ts:63-71`, `ExperienceTable.ts:5`, `SpellExecutor.ts:34`, `SpellStatus.ts:21`, the Cornelia, Elfheim chest lines. | 4.1, 4.2, 4.7 |

## 21. Revision 5: rebase onto 2ef33e2e

The plan was rebased from 088995f3 to `mainline` 2ef33e2e (35 commits: pass PT3, rooms with doors, harbours for the six docks, natural mountain ranges, the stray ford, the sea encounter rate 3 to 6 of 256, full-length beds, and the CG-10 piranha test hotfix). PT3 changed no file under `src/battle/` or `src/scenes/battle/`, and no class, item, spell, enemy or shop record. Stage bands are unchanged. Only `grind` values moved (S5, S7, S8, S10, S14), and the plan cites none of them. Each fact below was checked at HEAD.

| Change at HEAD | Effect on the plan | Section |
|----------------|--------------------|---------|
| PT3-R2 put the Cornelia treasury in a Mystic Key room (`cornelia-castle.yaml:153`, key granted at S8). The dwarf hall's advanced items sit in its locked strongroom | The act-1 phoenix down is gone from the earliest sources. Act 1 still has a hi-potion and two ethers. The first open phoenix down is Marsh Cave B2 (S5). The fighter lock-out test keeps Garland and Piscodemon, which still show whether hi-potions and ethers matter early | 10.1, 12 |
| `DebugScenarioLoader.ts` 149 to 153 lines | Figure updated. Still under 250 with the planned 8 lines | 3.4 |
| `types/index.ts` edited (8 lines changed) but still 441 of 442. `BattleStateMachine.ts` 587, `BattleScene.ts` 542, `main.ts` 105, `PartyCreationScene.ts` 250 unchanged | No change to the plan's budgets or to the module augmentation for `mode` | 3.4, 15 |
| `MapData.rooms` (`src/types/rooms.ts`) and `FieldRooms` | Field only. Remix leaves the field unchanged | none |
| Sea encounter rate 6 of 256 and the PT3 harbours | World and field only. They may lengthen sea travel and raise the number of ship battles, which the zone check of section 12 measures as before | 12 |

## 22. Revision 6: the jester and harlequin (user design, 2026-11-30)

| Change | Section |
|--------|---------|
| Pair 32 added: Wild (jester) and Wild+ with Encore (harlequin). No menu, no items, no weapons. A random unarmed attack at the Master's strength x1.1, or a free random spell up to a level-based cap with a guaranteed low-level floor | 7, 7.4 |
| Lever group "No control" and the Fist family updated | 7.1, 8.2 |
| Planned rows in the 7.3 table, phase RX4f, open questions 18 and 19 | 7.3, 13, 17 |
| User rulings: Showstopper confuses the Chaos forms too, and a form change ends it (Q19). Classic left to the running import (Q18). No self-targeting unless confused. A Trick roll at 8 % (Pratfall, Applause, Smoke and Mirrors, Showstopper: a guaranteed confuse on every enemy that ignores resistance) | 7.4, 17 |
| The class is not in the game yet. Importing the user's render is a Classic task outside this plan | 7.4 |

## 23. Balance assessment under the MP model (2026-12-01)

These are design estimates, made before any simulation. The role contribution metric of section 12 and the RX4 batch fights will replace them with measurements. The premise (user, 2026-12-01): high-level spellcasting is extremely useful, and with MP plus bought MP reloads a high-level caster party can beat very high-level monsters. Spells of level 6 to 8 are therefore the yardstick. A class with strong late magic needs no strong ability, and a class with no magic needs an ability worth about half a caster's late spell list.

### 23.1 Scale

Tiers rate a class's whole package (stats, magic under MP, ability) at its own stage: the base class around levels 10 to 24, the promoted class around 30 to 40.

| Tier | Meaning |
|------|---------|
| S | Dominant. Would be picked over its role peers in almost every party |
| A | Strong. A top pick for its role |
| B | On par. Worth its slot |
| C | Weak. Behind its peers |

Verdicts: **OK**, **Buff** (proposed change below), **Nerf**, **Watch** (fine alone, dangerous in a combination; RX4 must measure the combination).

### 23.2 Class by class

| # | Pair | Magic (W/B) | Base tier | Promoted tier | Verdict | Reasoning and proposed change |
|---|------|-------------|-----------|---------------|---------|-------------------------------|
| 1 | Warrior / Knight | 0/0, then 3/0 | B | A | OK | Break multiplies the whole party's physical damage on bosses. Cover and Sentinel make the knight the best tank. White 3 under MP is minor healing. |
| 2 | Thief / Ninja | 0/0, then 0/4 | C | A | Buff thief, Watch ninja | Steal pays in items, not in the fight, and the thief stays the weakest classic as in the original. Buff: Steal is now Mug, a normal hit and a steal roll. Assassinate makes most random fights trivial. Cap its kill chance at 50 % and halve it on enemies above the ninja's level. |
| 3 | Monk / Master | 0/0 | C | B | Buff | Focus as written is parity: a skipped turn for x2 next hit equals two hits. Buff: Focus refunds 50 % of the gauge, about 1.33 times the damage per second, and Burst at x1.5 per stack. The master's unarmed damage is already the top physical number in the original. |
| 4 | White mage / White wizard | 7/0, then 8/0 | A | S | OK | Healing, LIFE and the holy line under MP. Spell Mastery (23.3) keeps them ahead of the hybrid healers. |
| 5 | Black mage / Black wizard | 0/7, then 0/8 | A | S | OK | The yardstick. Level 7 and 8 area spells with bought MP reloads. |
| 6 | Red mage / Red wizard | 5/5, then 7/7 | A | S | Watch | Doublecast under MP is two level-7 spells per turn, the strongest single action in the plan. Doublecast pays 1.5 times the MP of both spells, and its cooldown stays at 6. Measure it with a Chronomancer's Quick. |
| 7 | Barbarian / Berserker | 0/0 | B | B | OK | Accuracy matters a lot in the original, and fear on every enemy is strong. Under C6 (section 24), Rage is x1.33 with +50 % damage taken and no control. It is now a burst choice and no longer the best sustained attacker. |
| 8 | Landsknecht / Dragoon | 0/0 | C | B | Buff | Hedgehog only pays when enemies pick the landsknecht, about 1 hit in 4. Buff: enemies favour it (double weight) while the stance holds, which is a soft taunt distinct from the duelist's forced one. Jump is single-target damage parity plus invulnerability (C6, section 24.5). |
| 9 | Dark fighter / Death knight | 0/0 | A | A | OK | Damage to all for 10 % HP is the best physical area attack. Souleater drains it back. |
| 10 | Legionnaire / Centurion | 0/0 | C | B | Buff | Switching stance costs the turn and Wedge buffs nothing a caster party does. Buff: a stance switch also makes a normal attack, and Wedge raises spell potency +10 % as well as attack. |
| 11 | Shieldmaiden / Valkyrie | 0/0, then 3/0 | B | A | OK (Mark, 2026-12-01) | Bash's gauge push and interrupt on cooldown 2 is strong control. The revive (Chooser of the Slain) repeated LIFE's job at no MP and was replaced by Valkyrie's Mark, which prevents one death per ally per battle and never revives. |
| 12 | Diver / Abyssal knight | 0/0 | C | B | Buff | Harpoon does no damage and fliers are few. Buff: Harpoon strikes for normal damage and the tether adds +20 % party hit chance. Pressure is good boss damage. |
| 13 | Hunter / Ranger | 0/0 | B | B | Buff ranger | Aim's sure hit is worth a lot before level 20, when misses are common, and less later. The ranger lost the ninja's black 4 and sits below the ninja. Buff: Barrage hits 4 times at 0.6 each. Both depend on the RX5 bows. |
| 14 | Ronin / Samurai | 0/0 | B | A | OK | Quickdraw at about 0.7 damage for half a turn is about 1.2 times the damage per second over its cooldown. Bushido trades time for burst. Zeninage costs gold that now also buys MP reloads, which is a real price. |
| 15 | Arquebusier / Rifleman | 0/0 | B | B | OK | Ignoring defence makes the gun the answer to high-defence monsters. The reload turn halves its rate, so a shot must hit about 2.2 times a normal attack. Set that as its power. Depends on the RX5 guns. |
| 16 | Fencer / Duelist | 0/0 | C | A | Buff fencer, Watch duelist | Riposte waits to be picked, like Hedgehog. Buff: the stance also raises the fencer's evasion by 30 %. Challenge turns a boss's attacks into counters: strong, and dangerous for the duelist, so measure it against S24 and S28 bosses. |
| 17 | Aeronaut / Sky captain | 0/0 | C | B | Buff | Updraft is the weakest ability in the plan: earth immunity matters in few fights. Buff: Updraft adds party evasion +25 % and the aeronaut's next attack strikes from the air at x1.5. Broadside's area damage is fine late. |
| 18 | Beastmaster / Summoner | 0/0 | B | A | OK | A tamed beast is an extra actor, though only against the beast family. Summons are free, once per battle each, and area damage on the level of mid spells. |
| 19 | Tinker / Machinist | 0/0 | B | A | OK | A device is an extra actor about 80 % of the time. The machinist's two devices plus Tools (drill, bioblaster) match a caster's area damage. |
| 20 | Witch hunter / Inquisitor | 0/0 | B | B | OK | Strong against casters and cast bars, weak against fighters. Judgement's silence on every enemy matters late, when most dangerous enemies cast. |
| 21 | Dancer / Blade dancer | 0/0 | B | A | OK | Dance results depend on the terrain table, which RX4d must fill so each dance is at least worth a turn. Sword Dance's agility-scaled flurry is top-tier physical damage. |
| 22 | Cleric / Paladin | 5/0, then 7/0 | A | S | Nerf paladin | The paladin is a white wizard with fighter stats (HP +47 %, strength x2.9) and a healing strike. Under MP it beats the white wizard in most parties. Nerf: white 6 instead of 7, and Smite heals by 25 % of its damage. |
| 23 | Clockmaker / Chronomancer | 3/0, then 5/0 | A | S | Watch | Wind-Up on a black wizard is a cheap extra nuke. Quick on a red wizard with Doublecast is four spells in one exchange. Quick never targets the user. Stop and Slow on bosses take half effect (D-RX21). Measure Quick plus Doublecast. |
| 24 | Shaman / Druid | 0/4, then 0/6 | B | A | OK | Totems give steady regen. Black 4 and then 6 under MP make it a solid hybrid. |
| 25 | Warlock / Necromancer | 0/7, then 0/8 | S | S | Nerf | Full black magic plus an ability beats the pure black mage on paper. Nerf: the necromancer's black cap drops to 7, and Spell Mastery (23.3) keeps pure casters ahead on the same spells. |
| 26 | Gravity adept / Void walker | 0/3, then 0/5 | B | A | OK | Damage as a share of current HP is exactly the tool against very high-level monsters, capped at 10 % on bosses. Void removes a non-boss for several turns, strong against mobs. |
| 27 | Rune knight / Mystic warrior | 2/5, then 3/7 | A | A | OK | Enchant costs MP now, not a charge. Runic refills MP from enemy spells, which is strong late and fair. |
| 28 | Scholar / Sage | 5/5, then 7/7 | A | S | Watch | The same magic as the red line plus Study and Lore, so the red mage keeps only Doublecast. Lore spells cost MP. Measure the sage against the red wizard. Spell Mastery does not apply to the red line, so this is the main overlap. |
| 29 | Bard / Virtuoso | 3/2, then 5/3 | C | B | Buff | A song that ends when the bard acts takes the bard out of the fight. +10 % party rate from three allies is about 0.3 actions per bard action. Buff: Tempo +15 %, and the song survives the bard casting a spell (it ends on attacks and items). |
| 30 | Apothecary / Plague doctor | 4/0, then 5/4 | A | A | Watch | With MP reloads for sale, Pharmacology (item cooldowns x0.75 since section 24) makes the apothecary the party's MP battery. Fair, but watch it with a full caster party. |
| 31 | Automaton / Android | 0/0 | C | B | Buff | Red mage stats (strength 88, intelligence 47 at level 40) with no magic make a weak attacker, and Program's +25 % rate does not fix it. Buff: the automaton keeps white 2 and black 2 so Program has spells to use, with strength +2/+1. Mimic copies with the original user's stats and never copies Doublecast or Quick. |
| 32 | Jester / Harlequin | free random spells | B | A | OK | Its spells cost no MP, which under MP is its edge. About 45 % of late turns cast L6 to L8 at no cost, set against no control, no healing on demand, Pratfalls and the L1 floor. Showstopper is a rare swing. |

### 23.3 Patterns and the fixes they lead to

1. **Hybrids against pure casters.** Classes with the full magic and an ability (warlock, necromancer, cleric, paladin, scholar, sage) beat the five pure casters on paper. **Spell Mastery** for the five pure casters and their wizards: MP costs -25 % and spell potency +15 %. This answers open question 13. Together with the paladin and necromancer nerfs it keeps a pure caster the best at its own school.
2. **The 12 copy classes without magic.** Under MP, magic is worth more, so these classes trail the knight and ninja whose spells they lost. Their abilities must carry them: the Buff rows above (landsknecht, legionnaire, diver, ranger, fencer, aeronaut, automaton) bring each to B or better.
3. **Weakest abilities, in order.** Updraft, Focus (parity), Hedgehog and Riposte (wait to be picked), Formation (switch cost), Steal, Sing.
4. **Combinations to measure in RX4 and RX6.** Doublecast plus Quick, Chronomancer Haste plus Doublecast, Assassinate on random fights, Challenge against late bosses, Pharmacology with four casters, Mimic. Each gets a seeded combination test with a win-rate and party-turn bound.
5. **Enemy side.** If a high-level caster party with MP reloads beats very high-level monsters as intended, the S24 to S30 bosses need the cast bars (interruptible) and the zone check of section 12. The bands stay as they are. What remains to measure is whether physical-only parties can still finish the game. The fighter lock-out test covers that.

### 23.4 Applied, and the open Valkyrie question

The Buff and Nerf rows above, Spell Mastery, the Watch caps (Doublecast at 1.5 times the MP, Quick never on its user, Stop and Slow at half effect on bosses, Mimic never copying Doublecast or Quick) and the Ether and Hi-Ether rows were applied to sections 7, 7.3, 8.1 and 10.2 on 2026-12-01 (user approval). The valkyrie's revive was replaced by Valkyrie's Mark (open question 20, settled).

### 23.5 Summary count

| Verdict | Classes |
|---------|---------|
| OK | warrior, knight, white and black lines, barbarian, berserker, dark fighter, death knight, shieldmaiden, valkyrie, hunter, ronin, samurai, arquebusier, rifleman, beastmaster, summoner, tinker, machinist, witch hunter, inquisitor, dancer, blade dancer, cleric, shaman, druid, gravity adept, void walker, rune knight, mystic warrior, jester, harlequin |
| Buff | thief, monk, master, landsknecht, dragoon, legionnaire, centurion, diver, abyssal knight, ranger, fencer, aeronaut, sky captain, bard, virtuoso, automaton, android |
| Nerf | paladin, necromancer (and warlock through Spell Mastery) |
| Watch | ninja, red wizard, duelist, chronomancer, sage, apothecary and plague doctor |

## 24. Cost and benefit audit (user rubric, 2026-12-01)

The user's rule: every ability has a cost as well as a benefit, and late fights must not come down to heroes repeating their abilities, as the late game of the original comes down to repeating worn-item spells (Heal Staff, a fire staff, Thor's Hammer). A cooldown counts as a cost when it is a real penalty (user, 2026-12-01). A strong attack with a longer-than-normal cooldown is worth it in some fights (one large enemy, or stacked with a damage buff) and not in others (many small enemies). A cooldown that only sets how often the ability repeats, while it stays the best action every time it is ready, is not a cost.

### 24.1 The rubric

| Rule | Test |
|------|------|
| C1. A real cost | The ability spends something: MP, HP, gold, a consumable, a drawback state (defence down, off guard, no control), time (cast or air time), a turn whose benefit is worth less than a turn in some fights, or a cooldown long enough that the ability wins only in the right fight. |
| C2. Not always the best action | In some common fight, Fight or the class's best spell beats it. Otherwise it is spam. |
| C3. Gaps in upkeep | A buff's duration is shorter than its cooldown, so it is not up all the time for one turn every few turns. |
| C4. Magic costs MP | Bought spells are one kind of magic. A "magical" ability (totems, summons, curses, time magic, percent damage, removal, healing strikes) is another kind with its own effect, and it costs MP like a spell of its power. It is recovered the same way: inns, Tents and Cabins, and Ethers. |
| C5. Better hits pay | A physical ability that beats a normal hit leaves a drawback state or spends ammo. |
| C6. No free sustained gain | A free ability (one that spends no MP, HP, gold or consumable) never beats Fight over an extended battle (user, 2026-12-01). Let M be its expected damage in units of the class's normal Fight in a typical fight of its stage, counting all targets (an area hit assumes 3 enemies). Let T be the time it takes in own fills: its turn, plus any cast time, plus any recovery. Then M <= T / 1.1. For example, a x2 hit needs T of at least 2.2. The other form: M <= 1.5 x T / 1.1 (about 1.36 T) when, for the whole of T, the user takes +50 % damage or has 0 evasion. For example, x2 with T 1.5 under +50 % damage taken. A rate bonus counts the same way: a free mode that gives +25 % rate must carry that vulnerability. Paid abilities (MP, HP, gold, consumables) are not bound by C6, but they still answer to C2 and the spam line. |

Recovery is the time cost C6 uses. After the action, the user's gauge restarts below zero (for example at -120 % for a recovery of 1.2 fills), and the ATB bar draws the negative part as a red segment. Recovery is not a cooldown: a cooldown only locks the ability, but recovery delays every action. The C6 bound applies to recovery, while a long cooldown is still the right tool for C1's "right fight" abilities.

The measure for RX4: a "greedy" policy uses every ability as soon as it is ready. Spam share is the share of a class's actions that are its ability under the greedy policy, in fights where the greedy policy wins at least as often as the typical one. It must stay at or below two thirds (66 %) for every class except the attack modes and channels named in 24.2 (user, 2026-12-01). A class over the line gets a higher cost, or a longer cooldown when C1's "right fight" test holds for it.

### 24.2 Every ability

Verdict: **OK** meets C1 to C6 as written, **Fix** needs the change shown, **By design** is a mode or channel that replaces Fight and is meant to repeat. Every Fix below was applied to section 7 on 2026-12-01 (user approval), with the C6 numbers of 24.5 where they replaced this table's first proposal.

| # | Ability | Cost now | Benefit | Spam risk | Verdict and change |
|---|---------|----------|---------|-----------|--------------------|
| 1 | Break | turn | stacking defence down | Stops paying at 3 stacks | OK |
| 1 | Cover (knight) | the knight takes the hits | protects low-HP allies | Passive | OK |
| 1 | Sentinel | turn | guards the party for a turn | Only when a big hit is coming | OK |
| 2 | Steal / Mug | turn (Steal). None for Mug | items | Mug beats Fight until the steal lands, then is spent | OK (one success per enemy) |
| 2 | Assassinate | turn | instant kill or heavy crit | Always better than Fight | Fix: a failed kill on a non-boss does no damage. Expected value then falls below Fight on high-level enemies |
| 3 | Focus | half a turn | next hit x2 | Focus and hit is always 1.33 times Fight | Fix: a banked Focus is lost if the monk takes any hit before using it |
| 3 | Burst | the stacks | multi-hit | Needs stacks | OK |
| 6 | Doublecast | 1.5 times both MP costs | two spells | MP-limited | OK |
| 7 | Shout | turn | party accuracy, fear | Upkeep at 3 turns' duration on cooldown 4 | Fix (C3): cooldown 5. Fear-immune enemies take no fear |
| 7 | Rage | control | x1.5 attack, +25 % rate (first draft) | Toggle | Fix (C6, 24.5): x1.33, no rate bonus, +50 % damage taken |
| 8 | Hedgehog | turn (no attack) | counters, draws attacks | Only pays when hit | OK |
| 8 | Jump | air time, a wasted turn if the target dies | x2.5, untargetable | Timing risk | OK |
| 9 | Darkness | 10 % max HP | hits all enemies | HP-limited | OK |
| 9 | Souleater | 10 % max HP | hits all, drains | Drain can repay the cost, leaving nothing | Fix: drain at most half the HP spent, cooldown 3 |
| 10 | Formation / Rally | a stance switch (now with an attack) | party stance | Stance persists, switching is situational | OK. Fix (C1): Wedge's defence -15 % applies to the whole party |
| 11 | Shield Bash | turn | damage, gauge push, interrupt | Beats Fight on cooldown 2 | Fix (C5): Bash damage x0.7, and the shieldmaiden's defence -20 % until her next turn (shield lowered) |
| 11 | Valkyrie's Mark | turn, once per ally per battle | prevents one death | Self-limiting | OK |
| 12 | Harpoon | turn | normal damage, tether, party hit +20 % | Beats Fight | Fix: Harpoon damage x0.5. The tether is the gain |
| 12 | Pressure | none | ramping damage | Replaces Fight | By design (attack mode). Fix: starts at x0.8 and resets on a target change, so the first two hits lose to Fight |
| 13 | Aim | 25 % cast time | sure hit | Only against high evasion | OK |
| 13 | Barrage | turn | 4 hits at 0.6 | Beats Fight against groups | Fix (C5): spends 4 arrows (a bought consumable, RX5) |
| 14 | Quickdraw | turn | 0.7 hit, half gauge back | 1.4 times Fight on cooldown 1 | Fix (C5): off guard, damage taken +25 % until its next turn |
| 14 | Bushido | charge time | burst | Time-limited | OK |
| 14 | Zeninage | gold | big hit | Gold also buys MP | OK |
| 15 | Fire | reload turn, cast time | ignores defence, sure crit | 1.1 times Fight on average | Fix (C5): each shot spends 1 round of ammo (bought, RX5) |
| 16 | Riposte | turn | negate and crit counter, evasion | Only pays when attacked | OK |
| 16 | Challenge | the duelist takes the boss's attacks | counters every attack | Risk is the cost | OK |
| 17 | Updraft | turn | float, evasion +25 %, an x1.5 strike | Upkeep | Fix (C3): lasts 3 turns on cooldown 5 |
| 17 | Broadside | turn | hits all enemies | Beats Fight against groups | Fix (C1): costs gold per shot (20 times the sky captain's level) |
| 18 | Command (tame) | turn, may fail | a pet fighter | Beast family only | OK |
| 18 | Summon | none (once per battle each) | big area damage | A free nuke at the start of every fight | Fix (C4): summons cost MP like a spell of their level. The summoner gets a partial-caster MP pool for them |
| 19 | Deploy / Tools | turn | extra actor about 80 % of the time | Permanent upkeep | Fix (C1): each device spends a Gear Kit (cheap, bought, RX5). Tools cost MP like a level-4 to level-6 spell |
| 20 | Purge | turn | dispel, interrupt | Only against buffs and casts | OK |
| 20 | Judgement | turn | silence all, damage | Keeps a caster boss silent | Fix: the silence lasts one enemy turn, bosses resist 50 %, and it costs MP like a level-5 spell |
| 21 | Dance | the dancer's every turn | terrain effect | Channel | By design |
| 21 | Sword Dance | turn | agility-scaled flurry | No cooldown listed | Fix: cooldown 3, evasion -25 % (winded) until its next turn |
| 22 | Pray | turn | free small party heal | Free healing every 3 turns | Fix: 30 % of prayers go unanswered |
| 22 | Smite | turn | holy strike, party heal | Beats Fight | Fix (C4): MP like a level-3 spell |
| 23 | Wind-Up | the clockmaker's turn for half an ally turn | moves a stronger ally's turn | Worth it only on a strong ally | OK |
| 23 | Chrono | turn | Haste, Slow, Stop, Quick, Rewind | Spell effects | Fix (C4): MP like the matching white spell (Haste as FAST, Stop as level 7, Quick as level 8) |
| 24 | Totem | turn | regen or pulse | Upkeep | Fix (C4): MP like a level-3 spell |
| 24 | Shapeshift | no magic while shifted | stance | The loss of magic is the cost | OK |
| 25 | Hex | turn | stacking curses | Cooldown 1 | Fix (C4): MP per hex like a level-2 spell, cooldown 2 |
| 25 | Raise Dead | turn, needs a fallen enemy | a minion | Self-limiting | Fix (C4): MP like a level-6 spell |
| 26 | Gravity / Void | turn | percent damage, removal | Spell effects | Fix (C4): MP like level-5 (Gravity) and level-7 (Void) spells |
| 27 | Enchant | MP | elemental weapon | MP-limited | OK |
| 27 | Runic | turn, wasted if no spell comes | MP refill | A gamble | OK |
| 28 | Study | turn, once per enemy | weakness, damage up | Self-limiting | OK |
| 28 | Lore | MP | enemy spells | MP-limited | OK |
| 29 | Sing | the bard's attacks | party regen, rate, ward | Channel | By design |
| 30 | Mix | two consumables | a stronger effect | Item-limited | OK |
| 30 | Pharmacology | none | halved item cooldowns | Passive, but it speeds the item loop the user wants to avoid | Fix: item cooldowns x0.75 instead of x0.5 |
| 30 | Miasma / Inoculate | turn | clouds, immunity | Spell effects | Fix (C4): MP like level-3 and level-5 spells |
| 31 | Program | control | +25 % rate | Mode | By design |
| 31 | Mimic | turn | copies an ally's ability | Could repeat a strong ability for free | Fix: Mimic pays the copied ability's full cost (MP, HP, gold, ammo) |
| 32 | Wild, Trick, Encore | control, Pratfalls | free random spells, Showstopper | The randomness is the cost | By design |
| all | Defend | turn | damage halved, 25 % of the gauge back | Only when a big hit is coming | OK |

### 24.3 Worn-item spells (applied 2026-12-01, revised 2026-12-03 in 10.5)

Classic's late game, like the original's, repeats worn-item spells because they are free and unlimited. Remix rules (D-RX33, user approval 2026-12-01, which the user may revisit):
- Only a class with an MP pool, meaning a Magic row in section 7.3, can use a worn item's spell. Other classes may still wear the item for its stats.
- Each cast costs the wearer half the spell's MP cost (5.4), rounded up.
- Each worn item casts at most twice per battle, with the 45 s cooldown of section 10.2.
- MUTE blocks it as it blocks every item (CG-1).
- The item row shows "Needs MP", "No MP" or "Used up" when it can't be cast.

### 24.4 Totals

Of the 59 rows in 24.2: OK 28, Fix 26 (several with two parts), By design 5. The fixes fall into four kinds:
- MP for the abilities that act like spells (summons, Chrono, totems, hexes, gravity, void, judgement, smite, miasma, tools).
- Drawback states for the hits that beat Fight (Rage, Bash, Quickdraw, Sword Dance).
- Ammo and kits that cost gold (arrows, bullets, gear kits, Broadside's shot).
- Self-limits for the rest (failed Assassinate, a lost Focus, unanswered Pray, Souleater's drain cap, Pharmacology at x0.75).

### 24.5 Fixes as applied (C6 numbers)

The C6 rule changed some first proposals. These are the values now in section 7. M is damage in units of a normal Fight and T is the time in own fills.

| Ability | Applied rule | M / T check |
|---------|--------------|-------------|
| Assassinate (bosses) | x2 crit, recovery 1.2 | 2 / 2.2 = 0.91 |
| Assassinate (non-boss) | a kill or nothing, recovery 0.5 | a kill chance of at most 50 %, so it wins only against high-HP mobs |
| Focus and Burst | x2 per stack, gauge back to 50 %, +50 % damage taken and 0 evasion while banked | 2 / 1.5 = 1.33, below 1.36 |
| Rage | x1.33, no rate bonus, +50 % damage taken, no control | 1.33 / 1, below 1.36 |
| Jump | x2, air time 1.2 (untargetable) | 2 / 2.2 = 0.91 |
| Shield Bash | x0.7, cooldown 4 | below 1. The gain is the push and the interrupt |
| Harpoon | x0.5 | below 1. The gain is the tether |
| Pressure | x0.8 rising to x1.3, +50 % damage taken from x1.1 | at most 1.3, below 1.36 |
| Aim | x1, sure hit, 50 % cast share | 1 / (0.75 hit chance x 1.5) = 0.89 in a typical fight |
| Barrage | 4 x 0.6, recovery 1.6 | 2.4 / 2.6 = 0.92 |
| Quickdraw | x0.6 for half a turn, +50 % damage taken until its next turn | 0.6 / 0.5 = 1.2, below 1.36 |
| Bushido | up to (1 + charge) / 1.1 | at most 0.91 by construction |
| Fire | x1.8, ignores defence, a reload turn | 1.8 / 2 = 0.9 against normal defence. Above 1 only against high defence, which is the right fight |
| Riposte, Challenge | counter x1, Challenge counters x0.5 | reactive, at or below a normal hit |
| Sword Dance | x2, T 1.5, 0 evasion and +50 % damage taken, cooldown 3 | 2 / 1.5 = 1.33, below 1.36 |
| Program | +25 % rate, 0 evasion, no Defend | 1.25, below 1.36 |
| Broadside, elemental ammo, Gear Kits | gold or consumables | paid, not bound by C6 |
| Summon, Tools, Judgement, Smite, Chrono, Totem, Hex, Raise Dead, Gravity, Void, Miasma, Inoculate, Enchant | MP as listed | paid, not bound by C6 |
| Souleater | 10 % max HP, drain at most half of it, cooldown 3 | paid (HP), not bound by C6 |
| Pray | free, 30 % unanswered, cooldown 3 | healing, not damage. Measured by the spam line |
| Pharmacology | item cooldowns x0.75 | passive |
| Shout, Updraft | Shout cooldown 5. Updraft lasts 3 turns on cooldown 5 | upkeep gaps (C3) |

## 25. Parked ability growth (deferred, 2026-12-03)

The user withdrew level tiers. These extras from the first draft are kept only as candidates for a later pass, in which abilities grow through side quests, town missions or teachers rather than by level. None is in version 1, and each needs its own balance and C6 check when it returns.

| Class | Parked extra | Note |
|-------|--------------|------|
| Ninja | Throw: spend a weapon from the inventory for a big hit | Paid by the item |
| Dragoon | Jump hits every enemy (x0.75 each) | 1.02 against C6 with 3 enemies. A significant change (user) |
| Abyssal knight | Undertow: delays every enemy gauge 10 % | Delay group, D-RX21 |
| Ranger | Aim also ignores defence | |
| Rifleman | Snipe: 120 % cast share, guaranteed x2 crit | 0.91 under C6 |
| Void walker | Phase: untargetable for a turn | |
| Virtuoso | Requiem: damages the undead | |
| Druid | New animal shapes beyond Bear, Wolf and Hawk | User's example: learned through side quests |
| Dancer, Blade dancer | New dances | User's example: learned from dancers in other towns, by talking and completing their missions |

## 26. Revision 8: only mages cast, open consumables, books, chapels, Ninjutsu (2026-12-03)

| Change | Section |
|--------|---------|
| Only the six mage lines cast spells (D-RX37). Every other Remix class loses its spells, Classic is unchanged, and Spell Mastery is dropped | 5.4, 7, 7.3 |
| Spell books: mages buy and read them in shops in the gear loop, and find more later for late-game magic | 5.4 |
| Standard consumables have no class limit (D-RX38). Item tiers and the party-check overlay are withdrawn. Item cooldowns stay | 10.2, 10.3, 3.4 |
| Magical items (worn spells) are limited by role: healing, arcane, martial (D-RX33 revised) | 10.5 |
| Cleric and paladin: Prayer and Mend, plus one prayer per town chapel for a tithe (D-RX39) | 7, 7.7 |
| Ninja: Ki and Ninjutsu, 3 starter techniques plus 7 from scrolls and side quests (D-RX40) | 7, 7.6 |
| Apothecary: Salve and Tonic from the start. Scholar: Study raises party damage 25 %. Sage: Lore at its own level | 7 |
| Pools renamed for the classes without spells: Flux (gravity, void) and Insight (scholar, sage). The knight, ranger, valkyrie, bard and automaton lines have no pool | 5.5 |
| The fighter lock-out test becomes the no-healer party test | 12 |

### 26.1 Re-rating after revision 8 (estimates, before simulation)

| Class pair | Before | After | Why |
|------------|--------|-------|-----|
| White, black and red mage lines | A to S | A to S | The only casters. More central, no change in power |
| Knight | A | A | White 3 was minor. Cover and Sentinel carry it |
| Thief / Ninja | C / A | C / A | Ninjutsu's buffs and Releases replace black 4 |
| Hunter / Ranger | B / B | B / B | White 3 was minor |
| Shieldmaiden / Valkyrie | B / A | B / A- | White 3 lost |
| Cleric / Paladin | A / S | B / A | No white magic, but Prayer grows chapel by chapel to revive and full heals late |
| Warlock / Necromancer | S / S | B / A | No black 7. Hexes and servants carry them, and the Nerf is no longer needed |
| Gravity adept / Void walker | B / A | B / A- | Black 3 and 5 lost. Gravity and Void unchanged |
| Scholar / Sage | A / S | B / A- | No spells. Study at +25 % and Lore at full level |
| Bard / Virtuoso | C / B | C / B- | Songs only. A third starter song may be needed |
| Apothecary / Plague doctor | A / A | B+ / A- | No spells, but Remedies and open consumables suit an item class |
| Clockmaker / Chronomancer | A / S | A- / A | No white magic. Time control carries them |
| Automaton / Android | C / B | C / B- | No spells. Program and Mimic need RX4 measurement |

The new risk is consumables open to everyone: with Hi-Potions for all, the item-only sustain bound of section 12 (item cooldowns against boss damage) carries more of the balance. Pharmacology at x0.75 is now worth more, because every class uses items.

## 27. Revision 9: rows and battle openings (2026-12-03)

| Change | Section |
|--------|---------|
| Front and rear rows replace Classic's slot targeting in Remix: front weight 2 at x1, rear weight 1 with physical damage dealt and taken x0.5. Spells and ranged attacks ignore rows (D-RX41) | 4.10 |
| Melee attack abilities take the rear penalty. Ranged attacks, Jump, spells and non-damage abilities don't. Cover and Hedgehog work only from the front (D-RX42) | 4.10 |
| Back Attack, Surrounded and Flank openings from the classic CG-4 roll (D-RX43) | 4.10 |
| The Row command (costs the turn), row toggles in the party order screen, and default rows by class | 4.10 || User notes: rows are the player's choice with class-based defaults only. Dances and songs work from the rear. Sword Dance steps the blade dancer to the front for the move and its recovery. No row marker, only position. Enemy rows are a future expansion | 4.10 |

## 28. Revision 10: a party of five, one per class line (2026-12-03)

| Change | Section |
|--------|---------|
| Remix parties have 5 heroes, with one hero per class line (D-RX44, D-RX45) | 4.11 |
| Battle XP and gold x1.25. Enemy HP x1.5 and enemy damage x1.15 (D-RX46, user: a harder Remix) | 4.11 |
| A new Remix party creation scene and 5-hero battle layout and panel. The classic 4-slot arrays are untouched | 4.11 |
| Party-side actor cap from 3 to 2. The Chaos bound's median becomes 60 party turns | 4.11, 6.5, 12 |
| Re-ratings: bard, dancer, legionnaire, barbarian and cleric lines up | 4.11 |
| The Remix intro drops "four" from the two hero-count lines through a cutscene overlay. The intro overhaul is later (question 21 settled) | 4.11, 17 |

## 29. Content backlog (2026-12-03, to be expanded as we go)

The battle phases RX0 to RX7 (section 13) build the engine. The decisions above also commit Remix to content that does not exist yet. This section lists it as a second track, RC1 to RC7, which runs alongside or after RX4. Each item gets its own plan section when it starts.

### 29.1 Required by decisions already made

| # | Item | What it needs | Comes from |
|---|------|---------------|------------|
| 1 | Weapons and gear | The new weapon families: spears and lances, bows, guns, instruments, tomes and tool kits, about 19 weapons. Each family needs a progression across the 8 town shops (stats, prices, rare chest finds). Also the off-hand rules for the barbarian's two weapons, the `ranged` tag, and Remix equip lists for every class in place of the `copyOf` fallback. Rename the scholar's "book" weapon family to **tomes**, so it doesn't clash with spell books | 8.2, D-RX36, D-RX41 |
| 2 | Spell books | Every magic shop's stock becomes books. The late-game books found in chests and quests need new spells beyond the original's 64, each designed and balanced | 5.4, D-RX37 |
| 3 | Shops and economy | Remix shop stock: Ether and Hi-Ether, and the new weapons. An economy pass covering gold x1.25 against book, Ether and gear prices and the chapel tithes (500 to 40,000 G) | 4.11, 7.7, 10 |
| 4 | Chapels | 7 new chapel interiors (Cornelia has its shrine house) with priest NPCs, and a tithe-and-learn screen | 7.7, D-RX39 |
| 5 | Side quests | About 45 learnable entries need sources: dances (about 4), songs (about 4), totems (about 3), shapes (about 3), hexes (about 4), airship attacks (4), remedies and plagues (about 3) and Ninjutsu scrolls (7). Needs a side-quest framework (flags, NPC quest-givers, a quest journal screen) and Remix-only optional content in the quest verifier, kept out of the main-quest proofs. Proposal: one **guild per class line** in a town, whose questline teaches several entries | 5.6, 7.6, D-RX35 |
| 6 | Enemy data | The HP x1.5 and damage x1.15 overlay. Cast times and telegraphs for boss spells. Steal tables for 131 records. Beast, spirit and undead tags checked for Command, Summon and Raise Dead. Companion and servant AI | 4.8, 4.11, 6.4, 6.5, 7.5 |
| 7 | Art and audio | ATB bars and timeline icons (about 70), about 60 ability effects. Sprites for the Bat Swarm and Reaper servants, the turret and drone, the totems and the new weapons. The mirrored Back Attack view and the Surrounded layout. Chapel interiors. Ability sound effects. Field walk sheets for the copy classes (still aliased) | 13, 14, 4.10, 7.5 |
| 8 | Screens | Mode select, Remix party creation, the 5-hero battle panel and layout with rows, repertoire submenus, the Program rule editor, the book-reading shop loop, the chapel screen, the quest journal, Config (Wait or Active, reduce flashes), help text for every ability | 3, 4.4, 4.6, 4.11, 6.6 |
| 9 | Story text | The intro overhaul (user, later). A check of NPC lines that assume a party of four | 4.11 |

### 29.2 Optional, suited to a harder Remix

| Item | Notes |
|------|-------|
| Optional superbosses | In Remix-only dungeons: the spirits the summoner learns from, or an undead lord as the necromancer's top servant |
| Small new dungeons for side quests | Reuse existing maps first: the PT3 locked rooms, optional floors, unused islands |
| Enemy rows | Future expansion (4.10) |
| A post-game challenge | A stronger Chaos rematch, or a battle arena |
| Bestiary extras | Study filling pages, a stolen-items column |

### 29.3 Suggested order

| Phase | Content | Depends on |
|-------|---------|------------|
| RC1 | Weapon families, Remix equip lists and shop stock | RX5 (stats and families) |
| RC2 | Spell books and the new late-game spells | RX1 (MP) |
| RC3 | Chapels (maps, priests, the tithe screen) | RC1's shop UI patterns |
| RC4 | The side-quest framework and the quest journal | RX0 (mode and flags) |
| RC5 | The class guild questlines (the repertoire sources) | RC4, RX4 |
| RC6 | Art and audio | the user's ChatGPT pack route, per phase |
| RC7 | The intro overhaul | user design |

Each phase gets its own section and acceptance criteria when it starts. Like the RX phases, it ends with `npm run build`, `npm run test:fast` and its own tests, and the world and quest checks of AGENTS.md when it touches maps or `quest.yaml`.

### 29.4 Content atlas

The optional places, their learning sources and the rules for them are in `docs/REMIX_ATLAS_PLAN.md` (round 1 of the atlas, 27 sites).

