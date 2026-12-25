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
| `items.yaml` | The 143 Remix records: `stage` (G1 to G8), `family` or `line`, `price`, a weapon's own `hit` and `crit`; optional `weight`, `resist`, `potency`, `plural`, `article`, `pending`. | by hand |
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
- **Pending.** A record with `pending` (an off-hand piece with no stat) is in no shop, chest or drop. Every other item is sold or unique. Six are left (the instruments and the kits, which wait for song, device and remedy abilities); the tomes are wired by `potency` (`docs/REMIX_GEAR_PLAN.md` 15, with their measured factors against the cloak; guardrail `tests/balance/remixTomes.test.ts`; after a change to a `potency` or a cloak: `ATB_REPORT=1 npx vitest run tests/balance/remixTomes.test.ts`, then re-baseline).
- **Classic.** With the mode Classic no Remix id resolves, a classic item and class are the classic objects, the four Remix-only shops are closed. A new classic file that imports a Remix module must be listed in `remixIsolation.test.ts`.

## Adding things

- A new Remix item: its row in `items.yaml` (price; a weapon's `hit` and `crit` by the rule of the placement plan 3.3), its family or line in `access.yaml` if new, a shop row or a `unique` row, a drop row if a monster of its stage is free, then re-run `remix_treasure.py`.
- A unique or fixed piece: its row in `treasure-rules.yaml` without `chest`, `--propose`, check the floor, write the flag in, re-run. Never edit `treasure.yaml`.
- A new group or site: a `groups` row with its maps in walk order.
- A name that is a plural or a mass noun: `plural` (and `article: ''`) on the record.

## Not built (placement plan section 9)

The ATB battle, abilities and rows, the nine pieces that wait for an ability, new items for the stalled families, the Cat Claw retune, a mark in the shop list, new shop rooms. The review that led to pass RP2: `docs/REMIX_PLACEMENT_REVIEW.md`.

## Pass RP3: the top end (2026-12-21)

Plan, review and measured result: `docs/REMIX_PLACEMENT_PLAN.md` section 13.

- **Weapon profiles (G7, G8).** Heavy (axe, hammer, great sword, flail, crossbow, musket: high attack, hit 0 to 10, one hit fewer), balanced (sword, polearm, mace, staff, orb), flurry (spear, chakram, claw, whip: low attack, hit 50 to 70, one hit more), precise (katana, rapier, knife, kusarigama, pistol, scythe, bow: crit 45 to 120 of 200). `tests/data/remixProfiles.test.ts` holds the shape against the stage's lance; the numbers themselves are guardrails. One hit is about 32 hit: a precise piece must not also gain a hit.
- **Classic pieces in Remix** are changed only through `access.yaml` `retune` (`attack`, `defense`, `hit`, `crit`, optional `description`); `retuned()` in `remixAccess.ts` rewrites `ATK n[, hit +n]` and `DEF n` in the help line. Now: Masamune 50 / 50 / 100, Katana, Light Axe, Thor's Hammer, the Giant Sword, and the four armlets (12 / 16 / 22 / 22).
- **The Labrys** (G8 unique axe, 85 / 0 / 10) holds the Tusk Barrens gold chest; the Ogrekiller is G7, sold at Onrac and Gaia, with no dropper.
- **Armour tops.** Studded Leather (G4), Mystic Robe (G5), Wyvern Leather (G7) are sold; the uniques Drakescale Jerkin, Robe of Stars, Behemoth Hide, Skyfarer's Greatcoat, Starsteel Hauberk and Crystal Plate lie in Cairnmoor, the Windworks, the Star Vaults and Castle Nocturne. 28 uniques, 83 changed chests. The optional G8 sites have no free deep chest left: a further unique needs a new group or a shallow chest (as the Drakescale Jerkin, exempt by name in `remixWorld.test.ts`).
- **Art.** Card sheets `rw20` (Labrys) and `ri7` (the nine armour pieces), battle shape sheet `w26` (Labrys, the Ogrekiller's length, grip and scale), all drawn by ChatGPT from the usual packs.

## Pass RE1: the engine's first part (2026-12-21)

Plan, review fixes, decisions and measurements: `docs/REMIX_ENGINE_PLAN.md` (section 8 is the build).

- **Rules** are the `rules:` block of `assets/data/remix/access.yaml`, read through `RemixWorld.rules` (null in Classic): `partySize` 5, `xp` / `gold` 1.25, `enemyHp` 1.5, `enemyDamage` 1.15, `text` (the opening's reworded lines), `weapons` (per-line weapon rules).
- **Five heroes.** `RemixWorld.partySize` sizes the party (`Game.resetState` applies the mode before it builds the party); `RemixWorld.lineTaken` greys a class line already picked. Every party screen sizes itself by the party's length with the four-hero numbers unchanged: `partySprites.ts` (`PARTY5_X`, `PARTY5_FEET_Y`), `BattlePartyPanel`, `FieldHUD`, `PartyPanel`, `FieldLeaderScene`, `ShopDetailPanel`, the creation strip. Enemy targeting uses `FIVE_WEIGHTS` when five can be hit.
- **Multipliers.** `src/data/remix/remixBattle.ts`: `remixEnemy` copies an enemy record with scaled HP and a `damageScale` (never write the cached record), `remixRewards` multiplies the Boosts. Both are called from `BattleTrigger` only.
- **The off-hand slot (task T2 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` 8; D-RG19, D-RA3; 2026-12-24).** A two-weapon class holds its second weapon in the shield slot, which its Equip and Status rows name "Off hand" (`slotLabel`, `src/ui/labels.ts`). Who and what: `access.yaml` `offhand`, rows of `{lines | promoted, families: [..] | all}`: the barbarian line any family, the blade dancer sword and knife, the sky captain pistol; their base classes (dancer, aeronaut) stay one-handed. `remixClasses` writes the families onto the Remix class record as `offhandFamilies` (Classic records never carry it, so Classic has no such slot); `Character.canEquipIn('shield', weapon)` is true when the class may equip the weapon at all and its family is listed (`fitsOffhand`, `EquipmentRules.ts`), and the slot still takes the class's off-hand pieces (the dancer line's fan). The dancer line holds the knife (and the whip) and the aeronaut line the knife since factory task tf-1aa (2026-12-24: `families` follows the drawn moves `swoop_cut`, `pirouette` / `double_spin` and `ribbon_lash`), so the blade dancer's off hand takes a knife; `tests/data/remixMoveAccess.test.ts` pins the other move families a class cannot equip (task T1's open list, which only shrinks). The save field is the existing `equipment.shield`. The Equip screen lists the second weapons after the off-hand pieces; the same item in both hands needs two copies. The battle view (`partySpriteView.ts` `offhandOf`) draws what the slot holds on a `place: dual` move: a weapon, or a piece with a `family` (the fan beside a sword); a debug scenario's `offhand` still wins (the Classic `ra_*` scenarios). A debug member's second weapon in `equipment` goes to the slot; scenario `remix_offhand` shows all four classes. Its strike is the next entry. Tests: `tests/scenes/offhandSlot.test.ts`.
- **The off hand's strike (plan E13 of `docs/REMIX_ATTACK_PLAN.md`; D-RX36, D-RG10; 2026-12-24).** A Fight by a two-weapon class with a weapon in its off-hand slot, on a `place: dual` move, strikes twice: the main hand as before, then the off hand as a strike of its own (its own roll, attack line and damage event), with the second weapon's attack, hit, crit, traits and the class's `weaponRules` row for its family (an off-family second weapon in a barbarian's hand is penalised twice), the damage times `rules.offhand.strike` of `access.yaml` (0.75; `remixClasses` writes it onto the class record as `offhandStrike`, so Classic records never carry it). How: the second strike is `executeRemixAttack` by the hero seen with its hands swapped (`offhandStriker`, `src/battle/remix/offhandStrike.ts`: a view whose `getEquipped('weapon')` is the second weapon; HP, statuses and buffs are the hero's own); `strikeBoth` runs the two and reports a miss only when both missed. A target the first strike fells takes no second one (no retarget). The rows' factor reads each weapon's own reach; Break, Shout, Rage and a banked Focus ride on both strikes; a steadied shot is the main hand's only; a key strike by either hand staggers. An empty off hand, an off-hand piece that is not a weapon (the fan) and Classic are unchanged. Which move is `dual` is the view's knowledge (the main weapon's family: a sky captain's knife swoops, `place: held`, and its pistol does not fire): `RemixBattleConfig.dualFight(index)`, given by `RemixBattleScene` from `partySpriteView.moveOf`; absent (a headless battle, the balance harness) or with no motion data every second weapon strikes. Each strike's damage events name its hand (`DamageEvent.hand`, written by `strikeBoth`; a Fight of one strike names none). On a move that swings each hand on its own step (the barbarian's `cross`, the berserker's `leap_cross`, the blade dancer's `double_spin`: an effect with `hand: off`, `resolve` later than the hit step) the Remix stage shows the main hand's events as the hit step starts (`presentMain` in `remixStage.ts`: the number, the enemy's hurt pose, the hit sound) and the rest on the `resolve` step, the off hand's effect step, with the panels, the sprites' state and the log line; the second number is placed clear of the first where that floats then (`ActionNumbers.spawn`'s `beside`), and a foe the second strike fells plays hurt on the first number and dies on the second (`final`). The sky captain's `point_fire` has one arrival and shows both numbers together, side by side; a one-weapon Fight and a Fight whose every strike missed are presented on the `resolve` step as before. `MoveStage.resolved` draws each hit effect once for an enemy struck twice. Tests: `tests/scenes/battle/remix/remixOffhandNumbers.test.ts`. **The classic scene needs no split (checked 2026-12-24, not applicable):** since step B6 every Remix battle, a form chain too (the Chaos fight), opens `RemixBattleScene` ("The ATB battle, step B6" below; `tests/systems/battleTriggerRemix.test.ts`), so the Chaos fight runs `resolveCommand` and `strikeBoth` and has the off hand's strike and the per-hand numbers of `presentMain`. The classic `BattleScene` is reached in Remix only on `openRemixScene`'s fallback (`BattleTrigger.ts`: the ATB rules file is broken). There the Fight is one `executePartyAttack` (`executeFight` in `src/battle/physicalHit.ts`: one `resolvePartyAttack` on the main weapon) with no off-hand strike: one damage event with no `hand`, one number on the `resolve` step of the classic presenter (`BattleAnimationController`, `partyAttackTimeline.ts`). That path is not worth a split. The log line gives both strikes (`SKYC>Gravemaw x3 210! + 229`, `logLine` in `remixLog.ts`). Scenario `remix_offhand_strike` (a foe no one strike fells; the goblins of `remix_offhand` fall to the first). Outside battle `previewAttack` (`src/scenes/fightPreview.ts`) is the ATK of the Equip screen's preview and of `compareEquip` (the shop's and the Item menu's "Which hand?" rows): `fightAttack` (`CombatStats.ts`: `partyAttack` + `offhandAttack`, the second strike's attack times the factor), the off hand counted only when the Fight's move is `dual` (`fightIsDual` of `src/data/attackMoves.ts`, the same `shownPiece` and `resolveMove` the battle view asks, on `weaponArt.motion`, which `ExplorationScene.enter` loads in Remix (`loadFightMoves`); before it is loaded every second weapon counts, as in a headless battle). So a sky captain's pistol behind a chakram or a knife (the swoop, `held`) and a blade dancer's sword behind a whip add nothing to the ATK shown, as they add nothing in the Fight (2026-12-24, the follow-up to E13). Since factory task tf-1aa the sky captain wears a knife and the blade dancer a whip by the rule (`access.yaml` `families`), so the held-move cases (a pistol behind a knife, a sword behind a whip) are ones a player can wear, alongside the chakram. The balance parties (`tests/helpers/remixKits.ts`) wear no second weapon, so no bound moved. Scenario `remix_offhand_held` (the Equip screen: a sky captain's chakram and flintlock, one hand's ATK). Tests: `tests/battle/remix/offhandStrike.test.ts` (the previews against the Fight's strikes, per move).
- **The off hand in the prompts (2026-12-24).** The shop's "Equip it now?" and the Item menu's quick equip (one component, `EquipNowPrompt`) ask "Which hand?" when the member picked has more than one hand for the piece (`handsFor`, `src/scenes/shop/equipHands.ts`): a weapon the class holds in its off hand, once the main hand is filled. A row per hand with its own comparison (`compareEquip` in that slot; ` DEF -n` when the weapon replaces an off-hand piece that gave absorb), then "Back" (as cancel) to the members. The hand cursor starts on the main hand when it gains, else on an empty off hand, else on "Back"; the member cursor is still the main-hand gain. A second copy of the weapon already in the main hand goes straight to the off hand. With an empty main hand, for a one-handed class and in Classic there is no hand step. The shop's detail panel still compares the main hand. Scenario `remix_offhand_shop`; tests: `tests/scenes/offhandPrompts.test.ts`.
- **Weapon rules.** `remixClasses` writes `weaponRules` (family -> attack / hit / crit factors, or a `hitPercent` curve) onto the Remix class records; `CombatStats.ts` reads them, so the shop, the card and the battle agree. Now: the barbarian line off the axe and hammer, the arquebusier line's marksman curve with a gun. A new weapon family needs a row for the barbarian.
- **Traits.** Item fields `bonus`, `ammoFor`, `onHit`, `drain`, `pierce`, `slay` (`types/remix.ts`, validated in `schemaValidationItems.ts`) beside the classic `bonusVsFamily`, `element`, `battleSpell`, `resist`. Worn bonuses: `gearBonus`; a strike's element and family: `strikeTraits`; after a hit: `src/battle/weaponTraits.ts`. `RemixWorld.describe` names only wired traits; the invariant test in `tests/systems/remixEngine.test.ts` fails on a trait that is neither wired, descriptive nor waiting.
- **Scenarios.** `remix_five_battle`, `remix_five_field`.

## The ATB battle, step B1a: the headless machine (2026-12-21)

Plan and results: `docs/REMIX_ATB_CORE_PLAN.md` (section 11).

- `src/battle/remix/`: `RemixBattleMachine` (`begin`, `update(dt)`, `ready`, `submit`, `defer`, `freeItems`, `listOpen`, `paused`), `AtbClock`, the turn boundary (`remixTurn.ts`), the action resolver with FAST / SLOW as Haste / Slow (`remixActions.ts`), the openings on gauges, `atbPredict`. It calls the classic formulas, statuses, spells, AI and rewards; `BattleStateMachine.ts` gains nothing.
- Numbers: `assets/data/remix/atb.yaml` (`busy`, 2.5 since B1c, the clamps, `ref` by stage, Haste and Slow, the stage frames). `ref` is party R's mean agility by stage and is pinned by `tests/battle/remix/atbRules.test.ts`: when a class's agility growth or the kits change, copy the test's measured values into the file.
- `remix/enemies.yaml` is generated (`python3 -I assets-src/tools/remix_enemy_types.py`): stage, `boss`, the stages' median agility. A boss's speed is its `tempo` (default 1), a hand field the tool does not write yet: add it to the tool when the first boss needs one.
- Balance: `tests/helpers/remixAtb.ts` (`runAtbBattle`, a per-action `sensible` policy), `tests/balance/remixAtb.test.ts` (guardrails; `ATB_REPORT=1` prints the measurements), the fights of `tests/helpers/remixFights.ts`.
- `runBattle`'s `enemyAi: true` gives enemies their spells in the turn-based harness (off for the Classic balance tests, which were measured without it).

## The ATB battle, step B1b: the scene (2026-12-22)

Plan and results: `docs/REMIX_ATB_CORE_PLAN.md` (sections 3 and 12).

- In Remix every battle opens `RemixBattleScene` (`src/scenes/battle/remix/`), since step B6 a form chain (the Chaos fight) too ("The ATB battle, step B6" below); Classic keeps `BattleScene`. The choice is `BattleTrigger`'s (`RemixWorld.atb` set; the classic scene opens in Remix only on `openRemixScene`'s fallback, when the ATB rules file is broken); `tests/systems/battleTriggerRemix.test.ts` holds it.
- Modules: `RemixBattleScene` (the frame loop, intro, holds, the end), `remixMenus` (the ready hero's menu; lists and targeting reused from the classic scene), `remixStage` (plays one `StagedAction` with the classic choreography functions inside its stage frames), `remixGauges`, `remixLog` (three lines, or a banner), `remixBackground`. `src/battle/remix/remixInfo.ts` turns a staged action into the display's `NextActionInfo` / `ActionResult`.
- **An effect on an enemy still in its attack motion (2026-12-24).** The stage starts the next action while the enemy that has just attacked still runs home, and an effect's box is measured once, as it starts. `AiEnemyView.update` records an attacker's lunge and travel (`src/scenes/battle/restOffset.ts`, per sprite, only while its pose mode is `attack`), and `BattleActionFx.box` measures a target (and a label's place) without it: the effect burns at the enemy's resting place. The actor's box is measured where the sprite is drawn (`box(sprite, false)`): a ranged enemy (the Red Dragon's `fire_breath`) starts its effect at the contact frame of its in-place attack, still lunged forward, and its cone leaves the mouth on screen, in Classic as in Remix. A sprite not in an attack motion (idle, hurt, dying, a hero) has no entry, so Classic, where an effect's target is never an enemy in its attack motion, is unchanged. Tests: `tests/scenes/battle/fxRestPlace.test.ts`.
- Battle time stops only in a list or at a target cursor, in the intro, for a boss's phase line, for a hero's fall, at the end and in Pause (`start`). `select`, or cancel at the menu's root, sends the hero to the end of the ready list.
- A new battle display piece that reads the machine must read `BattleView` (or a narrow host type like `ListMenuBattle`), never `BattleStateMachine`, so both scenes can use it.
- **Scenarios.** `remix_five_battle` (a random fight), `remix_atb_boss` (Garland: spells, items, the phase line). A scenario's spells are `{ id, level }` entries; a bare id gives no spell.
- Scene tests: `tests/scenes/battle/remix/RemixBattleScene.test.ts` (the real machine and data through `createMockBattleSceneDeps`).

## The ATB battle, step B1c: Active mode and the timeline (2026-12-22)

Plan and results: `docs/REMIX_ATB_CORE_PLAN.md` (sections 13 and 14).

- `Settings.battleMode` (`wait` by default, `active`): Config's third row. In Active no list or cursor stops battle time; the scene reads the setting every frame. A scene test that sets it must `resetSettingsCache()` afterwards.
- The timeline (`src/scenes/battle/remix/remixTimeline.ts`): `NEXT` and eight predicted actors under the message window; `timelineOrder(machine)` is pure. Its accuracy is a guardrail in `tests/scenes/battle/remix/remixTimeline.test.ts` (`ATB_REPORT=1` prints it).
- The machine settles its lists on every step: a gauge that fills during an action joins the ready list or the queue then, in fill order. Do not move that back to the action's end (the order becomes id order and the heroes lose places).
- `busy` is 2.5 since this step; after any change to the machine's ordering or the stage frames, re-run `ATB_REPORT=1 npx vitest run tests/balance/remixAtb.test.ts` and re-baseline.
- `BattleFieldTargeting` keeps its cursor on the same target id when the target list changes under it.

## The ATB battle, step B2: formulas, recovery, reload (2026-12-22)

Plan, results and the decisions log: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (sections 2, 3 and 11).

- Every number is in `rules.battle` of `assets/data/remix/access.yaml`: the constants, the plain enemy's `armour` / `ward`, `enemyHp` and `bossHp` by stage, `spellPower` overrides and the `families` table (`stat`, `pierce`, `recovery`, `reload`). `remixFamilies.withFamily` writes a family's rule onto the Remix item record; a piece's own field wins.
- A hero's Fight on an enemy that carries `armour` goes through `src/battle/remix/remixFight.ts` (formulas in `remixDamage.ts`, pure); a hero's damage spell through the executor's `enemySpellDamage` hook. Enemy actions, heals and statuses are Classic's until B5.
- A fixed piece (musket, pistol, crossbow): `stats.attack` is its whole damage number and `hit` sets its hits alone. Change either with the fit report beside you: `ATB_FIT=musket,pistol npx vitest run tests/balance/remixFit.test.ts` prints the attack that meets each piece's per-second target.
- Recovery and reload are a `NextFill` given to `AtbClock.reset`; it holds until the gauge is next emptied. The first gauge is the usual one.
- A boss's `tempo` is set in `TEMPO` of `assets-src/tools/remix_enemy_types.py` (then re-run the tool); `enemies.yaml` is its output.
- Rates are measured against sparring foes (`tests/helpers/remixSpar.ts`): a real random fight is too short. Guardrails: `tests/balance/remixMatchups.test.ts` ("step B2 bands"), `remixAtb.test.ts`; unit tests: `tests/battle/remix/remixDamage.test.ts`, `remixFight.test.ts`.

## The ATB battle, step B3b: enemy types (2026-12-22)

Results and the decisions log: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (section 12); the types' design: `docs/REMIX_BATTLE_PLAN.md` 3 and 4.

- An enemy's type is a hand call in `TYPES` of `assets-src/tools/remix_enemy_types.py` (re-run the tool; `enemies.yaml` is its output). A new enemy with no call is plain.
- A type's numbers, word and hint are in `rules.battle.types` (`access.yaml`); a pair is the value at stage 1 and at stage 8. `remixBattle.typedEnemy` writes them on the battle copy (`armour`, `ward`, `remixType`, `physical`, `baseHp`, `typeWord`, `typeHint`). A boss keeps its own HP table.
- Enchanted: `rules.battle.enchanted` lists the ids; an element, a battle spell or a matching family bonus count without a listing (`remixFight.enchantedStrike`). List a new mythril, silver or unique weapon there.
- The player's view reads the copy, never the rules: `BattleFieldTargeting` shows `typeWord`; `BattleTrigger` passes `typeHints` (`newTypeHints`, one game flag a type); the bestiary scene maps its enemies through `remixEnemy`.
- After a change to a type's numbers or a call: `ATB_REPORT=1 npx vitest run tests/balance/remixTypes.test.ts tests/balance/remixMatchups.test.ts tests/balance/remixAtb.test.ts`, then re-baseline. Unit tests: `tests/battle/remix/remixTypes.test.ts`.
- Scenario: `remix_types_battle`.

## The ATB battle, step B4: rows, reach, formations, stagger (2026-12-22)

Results and the decisions log: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (section 13); the design: its sections 4 and 5 and `docs/REMIX_MODE_PLAN.md` 4.10.

- A rear hero takes x0.7 of an enemy's melee strike (`rows.rearTaken`, the user's ruling of 2026-12-22); the other row factors are `rows.rear` (0.5).
- Rows are `BattleRows` (`src/battle/remix/remixRows.ts`), owned by the machine (`machine.rows`). Ask it, never the rules: `hero(id)` (the row fought from, after the formation), `enemy(e)`, `weights(ids)`, `heroStrike(heroId, target, ranged)`, `enemyStrike(enemy, heroId)`. A new damage path of a hero or an enemy multiplies by one of the two strike factors, unless it is a spell.
- A hero's row: `Character.row` when the player chose (the Order screen's left / right, or Row in battle), else the class default in `rules.battle.rows.rearClasses`. Add a new mage, healer, support or ranged class there.
- The Order screen's picture of the rows (2026-12-24): `FormationPicture` (`src/scenes/fieldOrder/FormationPicture.ts`), built by `FieldOrderScene.enter` only when the Remix row rules are installed and redrawn by every `buildMenu` (up and down move only its marks, `setCursor`); it shows the set row (`defaultRow`), not a battle's formation. Scenario `remix_order`.
- Reach is a family rule (`reach: ranged` in `rules.battle.families`), or `reach` on one item. An enemy of the rear is a call in `REAR` of `assets-src/tools/remix_enemy_types.py` (re-run the tool); a ranged enemy is `RANGED` there.
- Formations: `BattleTrigger` draws one with `formationFor` after the classic opening roll and passes `formation` in the Remix scene's config; `formationOpening` gives the gauges' opening and the line.
- Stagger: `remixFight.keyStrike` says whether a hero's strike is the key; the machine's `stagger` takes the points (`rules.battle.stagger`), once between two of the target's turns. A new single-target action that should stagger calls `d.stagger(targetId)` in `remixActions.ts` and says `STAGGERED`.
- Layout: `EnemyBoxInput.rear` (set by `formationCheck.boxInputOf` from the copy's `row`). Fit tests: "the rear band" in `tests/scenes/battle/EnemyLayoutAi.test.ts`.
- After a change to the rows' or stagger's numbers: `ATB_REPORT=1 npx vitest run tests/balance/remixAtb.test.ts tests/balance/remixRows.test.ts`, then re-baseline. Unit tests: `tests/battle/remix/remixRows.test.ts`, `tests/scenes/battle/remix/remixRowView.test.ts`.
- Scenario: `remix_rows_battle`.

## The formations' views: a Back Attack mirrored, Surrounded two-sided (ruling R5, 2026-12-24)

The result and the decisions log: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` section 15 (the ruling) and 16 (the result).

- **The mirrored group** (`src/scenes/battle/fieldMirror.ts`). An actor that stands on the right of the screen is a child of `mirrorOf(layers.actors)`, a group flipped about the screen's middle. Inside it the actor keeps a normal battle's coordinates, so every motion (a lunge, an enemy's travel, the row step, the active step, the run) is written once and runs toward the enemies on either side. A battle with no formation and a Flank never make the group.
- **Drawing for an actor on another layer.** Use the actor's own space and `layerFor(sprite, layer)` (the layer's mirrored group: a flash, a slash, a projectile, the run's dust), or the actor's box on screen, `screenRect(sprite)` / `onScreen(sprite, box)`, on an unmirrored layer (anything with text: a number, the target label, an arrow, an outline). Never read `sprite.x` or `heroRect` of an actor to place something on another layer without one of the two. `heroBounds` is global and is right as it is (the spell and status effects use it). A reach between two actors is measured with `boundsFor(actor, target)`.
- **Who stands where** (`src/scenes/battle/remix/remixField.ts`, `RemixFieldView`): a Back Attack puts every actor in the group; Surrounded puts the right side's enemies in it; a hero that faces right (`aim`, called by the stage through `StageHost.onStage` before an action is measured) is not put in the group but turned in place (`turnInPlace`: a mirrored wrapper of its own at the hero's index in the actors layer), because the line's heroes overlap and must keep the slot order as the draw order whatever they face. A battle's own enemy layout is an `EnemyFieldLayout` (`AiEnemyView.layout`): its boxes and its own fit check, so a Surrounded formation that does not fit its sides is warned of like any other. The rows of a Back Attack need nothing: `remixRowView.ts` reads `BattleRows.hero`, which is the swapped row. While the target cursor is on an enemy the hero choosing faces its side (`look`, from `RemixMenus`; cancel turns it back); a turn mirrors the hero's offset from its x in line, so the active hero's step stays where the screen shows it.
- **The two-sided layout** (`src/rendering/EnemyLayoutSides.ts`): `splitSides` (widest first, to the narrower side; one enemy: the left alone), each side packed by `computeEnemyLayoutAi(boxes, SIDE_AREA)`. `AiEnemyView.layout` (set through `BattleDisplayManager.enemyLayout`) replaces the usual layout. Fit tests: `tests/rendering/EnemyLayoutSides.test.ts`.
- **The cursor** (`src/scenes/battle/targetSides.ts`, `BattleFieldTargeting.sides`): up and down run down the left side, then the right; left and right cross to the nearest in height.
- A debug scenario opens in a formation with `formation: back | surrounded | flank`. Scenarios: `remix_back_attack`, `remix_surrounded`, `remix_surrounded_nine`. For the paths with a projectile, a move, a spell on all and status icons: `remix_back_moves`, `remix_surrounded_moves` (a chakram thief, a harpoon diver, a black mage with FIR2, a white mage with three statuses; no enemy casts, so the menus open in a fixed order for a capture script).
- **Status icons and overlays** (`fx/statusFx.ts`): `StatusAnchor.facing` is the side the actor faces on screen, so it is flipped for a mirrored actor. A hero's icons sit behind its head (away from the enemies it faces: to the left of a mirrored hero); an overlay that sits before the face (the mute bubble, the zZz) follows the same sign. A new overlay or icon row reads `facing`, never the side.
- **The target arrow and label** (`BattleFieldTargeting.placeArrow`, `targetLabelPlace.ts`): placed every frame, so they follow a target that moves (an ATB cursor opens while actions play). On a field with a mirrored enemy the label keeps 4 px off the other standing enemies' drawings (`artRect`: the opaque pixels of the frame, `opaqueBox`): when the row above its enemy is taken it goes 6 px under its enemy's box; if that is taken too it stays above. A battle with no mirrored enemy places the label as before.
- **Checking in the browser.** The dev server of a sandboxed run does not see file changes (no watcher): restart it after a source edit, or a capture shows the old code (data files are read fresh). A capture script: `&slow=3`, wait about 9 s for the first menu (17 s for all four), `ShiftLeft` hands the menu to the next ready hero, and wait 0.9 s after a menu opens before confirm (the confirm guard).
- Tests: `tests/battle/remix/remixBackAttack.test.ts` (the reversed rows through the machine), `tests/scenes/battle/remix/remixField.test.ts` (the positions), `tests/scenes/battle/fieldMirror.test.ts`, `tests/scenes/battle/mirroredTargetViews.test.ts` (the icons' side, the label's place, the arrow following).

## The ATB battle, step B5: the heroes' side and heals (2026-12-22)

Plan, results and the decisions log: `docs/REMIX_HEROES_SIDE_PLAN.md` (section 11).

- The numbers are `rules.battle.heroes` in `access.yaml`: `armourScale`, `wardScale`, `landFloor`, the stage tables `enemyAttack` / `enemySpell`, the boss tables `bossAttack` / `bossSpell`, `healPower` (by spell id), `potions` (by item id).
- `remixBattle.typedEnemy` writes the stage's factors on the copy as `attackScale` and `spellScale`. The ATB path reads those; `damageScale` stays on the copy for the turn-based path (only when `atb.yaml` fails to load, since B6). Never read the rules in `battle/`.
- An enemy's strike: `remixFight.resolveRemixEnemyAttack` (called by `executeRemixEnemyAttack`). An enemy's spell on a hero and a hero's heal: the `heroSpellDamage` and `healAmount` hooks of `SpellExecutor`, set by `RemixBattleMachine` (`remixSpellOnHero`, `remixHealOf`). The field heal is `RemixWorld.fieldHeal`, passed to `castFieldSpell`: a heal is the same number in and out of battle.
- A potion's share is `hpShare` on the Remix copy of the consumable (`remixAccess.remixPotions`), read by `ItemEffects`.
- A new boss is fitted with its stage's `bossAttack` / `bossSpell`, then its own `tempo` (`TEMPO` in the types tool). Keep an all-party boss spell near 40 % of a hero.
- After a change: `ATB_REPORT=1 npx vitest run tests/balance/remixHeroes.test.ts tests/balance/remixAtb.test.ts tests/balance/remixReference.test.ts`, then re-baseline. Unit tests: `tests/battle/remix/remixHeroes.test.ts`.
- Scenario: `remix_heroes_battle`.

## The ATB battle, step B6: Chaos and form chains (2026-12-22)

Results and the decisions log: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (section 14).

- Every Remix battle opens `RemixBattleScene`, a form chain too. The form rules are the classic ones (`src/battle/bossForms.ts`); the machine calls them after each action (`remixForms.changeForm`) and carries the change on `StagedAction.formChange`. Do not write a second copy of a floor or a chain rule.
- The scene's `RemixInterludes` (`src/scenes/battle/remix/remixInterludes.ts`) owns the classic `FormChangeView`: `note(action)` when an action takes the stage, `line(message)` for a phase line that names a script, `update(dt, confirm, due)` each frame (true: the battle waits). Interlude scripts and the colossus view are Classic's (`docs/agents/chaos-boss-forms.md`).
- An enemy's own factors: `hp`, `attack`, `spell` on its row of `remix/enemies.yaml`, written from `OWN` in `assets-src/tools/remix_enemy_types.py` (re-run the tool). They multiply the stage's boss tables. Use them for a boss whose party is not its stage's (Chaos at level 40).
- An enemy special that strikes (the slam) takes the Remix roll through a parameter (`executeSlam(deps, id, target, resolve)`); a new one does the same in `remixActions.ts`.
- After a change to Chaos, the boss tables or the clock: `ATB_REPORT=1 npx vitest run tests/balance/remixChaos.test.ts`, then re-baseline `MEASURED`. Unit tests: `tests/battle/remix/remixForms.test.ts`, "a form chain" in `tests/scenes/battle/remix/RemixBattleScene.test.ts`. Harness: `tests/helpers/remixChaos.ts`.
- Scenarios: `remix_chaos`, `remix_chaos_core`.

## The abilities pass, step A1: Defend, the side keys, the stagger as a delay (2026-12-22)

Plan, results and the decisions log: `docs/REMIX_ABILITIES_PLAN.md` (section 13).

- The command menu's rows are Fight, Magic, Item, Run; Row and Defend are the left and right keys (`remixMenus.ts`, state `side`). A new always-available command goes on a side key or replaces nothing: the window holds five rows.
- A hero's battle marks live in `BattleMarks` (`src/battle/remix/remixMarks.ts`, `machine.marks`). A mark that changes damage taken is asked through `marks.taken(heroId)`, which the Remix enemy strike, the slam and `SpellExecutor`'s `heroTaken` hook all multiply in; add a new mark there, never at a call site. `marks.tag(heroId)` is what the party panel shows.
- `NextFill.start` starts a gauge part-way (Defend 0.25).
- Stagger: `Staggers` (`remixStagger.ts`). Numbers: `rules.battle.stagger.seconds` / `bossSeconds`. After a change: `ATB_REPORT=1 npx vitest run tests/balance/remixRows.test.ts`, then re-baseline `MEASURED`.
- Tests: `tests/battle/remix/remixDefend.test.ts`, the stagger tests in `remixRows.test.ts`, `tests/balance/remixAbilities.test.ts`. Scenario: `remix_defend_battle`.


## The abilities pass, step A2: MP (2026-12-22)

- **The pool** (`docs/REMIX_ABILITIES_PLAN.md` 4, 14): `rules.mp` of `assets/data/remix/access.yaml` (`perLevel`, `intDiv`, `costs` by spell level, `base` by class id, `ether`). `remixClasses` (`src/data/remix/remixAccess.ts`) gives a mage class (or a `copyOf` one) `mp: MagicPoolRule`; every other class with spells gets `spellLevels` 0 / 0 and no charges. No Classic record has `mp`.
- **One path**: `Character.getSpellCharges / hasCharges / useCharge / getMaxCharges / restoreAllCharges` answer from the pool when `classData.mp` is set (`src/entities/magicPool.ts`: `poolMax`, `poolCost`, `poolCasts`, `castLabel`, `poolLine`); `setSpellCharges` does nothing there, so a rest or an item calls `restorePool(share)`. New code that shows charges uses `castLabel` / `poolLine`, never `getSpellCharges` for a label.
- **Items**: the Remix Ether copy carries `mpShare` (`ItemEffects.restorePoints`: "No effect." and not spent on a hero with no pool or a full one); tent 0.5, cabin / house 1. Sold from Elfheim on (`remix/shops.yaml`).
- **Tests**: `tests/entities/magicPool.test.ts`, `tests/battle/remix/remixMp.test.ts` (Classic unchanged is an invariant there), H9 / H10 in `tests/balance/remixHeroes.test.ts`. Scenario `remix_mp_battle` (a debug member takes `mp:`).
- The Chaos own factors (`OWN` in `assets-src/tools/remix_enemy_types.py`) were refitted for pools: 1.55 / 0.75 / 0.6.

## The abilities pass, step A3: item cooldowns, the `skilled` policy, boss HP (2026-12-22)

- **Cooldowns** (`docs/REMIX_ABILITIES_PLAN.md` 5, 15): `rules.battle.items {cooldown: {id: seconds}, worn}`; `ItemCooldowns` (`src/battle/remix/remixCooldowns.ts`), party-wide by item id, started by a use that succeeds; a worn item's cast keys on `viaItem`. `machine.submit` refuses a cooling item, a queued second use plays "Not ready.", `machine.itemReadyIn(id)` feeds the list (`ItemSelectionUI.readyIn`, `ListMenuBattle.itemReadyIn`: both absent in Classic; `Menu.setItem` relabels a row).
- **Harness policies** (`tests/helpers/remixAtb.ts`): `sensible` (level-1 spells; random fights), `skilled` (`remixSkilled.ts`: the strongest heal, LIFE and damage spell the pool pays for; every boss measurement), `guarded` (`skilled` plus Defend under 25 %). A new boss band is measured with `skilled`.
- **Boss HP** is `bossHp` by stage, fitted under `skilled` (plan 15, decision 1); a Chaos change of `bossHp[8]` needs `OWN`'s `hp` moved against it.
- Tests: `tests/battle/remix/remixCooldowns.test.ts`, the cooling rows in `tests/ui/ItemSelectionUI.test.ts`, the sustain invariant in `tests/balance/remixAbilities.test.ts`. Scenario `remix_cooldown_battle`.

## The abilities pass, step A4a: the ability framework, Break, Shout (2026-12-22)

- **Data**: `assets/data/remix/abilities.yaml` (`RemixAbility`: `id`, `name` of 8 characters at most, `classes`, `effect`, `target`, `cooldown` in own turns, the effect's numbers); `validateAbilities` (`src/data/remix/remixAbilities.ts`); `RemixWorld.install` puts the records on `rules.battle.abilities`. A new effect: its id in `AbilityEffect` and `ABILITY_EFFECTS`, one function in `src/battle/remix/abilities/<effect>.ts` (returns `Played`), its row in `EFFECTS` of `remixAbilities.ts`, a test file `tests/battle/remix/abilities/<effect>.test.ts`.
- **State**: `machine.abilities` (`AbilityState`): `of(classId)`, `turnsLeft(heroId, id)`, `strike(heroId, enemyId)` (the `StrikeMods` every hero strike passes to `executeRemixAttack`). A mark that changes a roll goes there, never into a formula.
- **Menu**: `RemixMenus` relabels its second row (`Menu.setItem`): the ability for a class with no spells, else Magic. `StagedAction.abilityName` feeds the log.
- **Harness**: `chooseAbility` runs before every policy but `careless`; `runAtbBattle(..., { abilities: false })` for an off / on comparison (plan 16).

## The abilities pass, step A4b: Cover, Sentinel, Rage, Focus, Burst (2026-12-22)

- **Hero marks**: `machine.marks` (`BattleMarks`, `src/battle/remix/remixMarks.ts`): Defend, Sentinel, Rage, Focus. `strike(heroId)` is the factor on the hero's Fight (it spends a banked Focus; pass `false` for a strike that is not the Fight), `taken(heroId)` the factor on what it takes, `tag(heroId)` the party panel's mark. A new mark on a hero goes there; a mark on an enemy or on aim goes to `AbilityState`.
- **Who takes an enemy's strike**: `guardFor` (`abilities/guard.ts`), asked by the enemy Fight branch of `remixActions.ts` only (never the slam's second target, never a spell).
- **A hero that plays itself** (Rage): `settle()` of the machine queues `rageCommand`'s Fight where it would push the hero to the ready list.
- **Menu**: `remixAbilityMenu.ts`: `listedAbilities` (none for a caster, never a passive), `abilityLabel` (the grey reason from `machine.abilityBlock`), `AbilityMenu` (the list, state `ability_ui`). The row's verb for a class with two or more: `rules.battle.abilityVerbs` in `access.yaml`.
- **Numbers**: the stage is busy most of a battle, so an ability that gives up a turn must return more than a strike (plan 17, decision 1). Fit with `ATB_REPORT=1 npx vitest run tests/balance/remixAbilities.test.ts`; the pins of `remixAtb.test.ts` and `remixChaos.test.ts` move with every ability the policy uses.
- **Tests**: `tests/helpers/remixAbilityBattle.ts` (`tame` enemies, `abilityBattle`, `step`, `turnOf`); one file an effect under `tests/battle/remix/abilities/`.

## The abilities pass, step A5: Steal, Assassinate, Aim, Barrage, Steady (2026-12-22)

- **Striking abilities** share `abilities/strike.ts`: `fillAfterStrike` (the record's `recovery` on the weapon's fill or reload), `holdsFamily` (the record's `families`; `abilityBlock` greys the row without one). A strike's special roll goes through `StrikeMods` (`sure`, `crit`), never into `remixPhysical`.
- **Enemy copies** carry `remixStage`, `remixBoss`, `level` (`typedEnemy`; `rules.battle.stageLevel`). The steal table: `rules.battle.steal` (`StealRules`).
- **Rounds and Powder (step A5b, plan 20)**: a class's own pool is `rules.mp.pools` (it becomes `classData.mp` with no spell costs; `listedAbilities` treats only a class with spell levels as a caster); an ability with `cost` is paid from it; one with `choices` opens `AbilityMenu.openChoices` and sends `abilityChoice`; a carried element is `StrikeMods.element`.
- **Tests**: `abilityBattle(stage, foes, seed, 'R', inventory)` for party R; a blocked ability command is refused by `submit`, so a scripted test must not send one while it cools (the hero would stay ready for ever).


## Pass RW (2026-12-23): every weapon family drawn, moves on the Remix stage

Plan and result: `docs/REMIX_GEAR_PLAN.md` section 14 (14.6 is what was built).

- A hero's attack move plays in a Remix battle: `src/scenes/battle/remix/remixMovePlayer.ts` fits the move to the stage's frames (`RemixStage` hands it the scene's layers).
- New weapon families with items: `harpoon` (diver line, barbarian) and `flask` (apothecary line, barbarian; finesse, ranged); three records each in `remix/items.yaml`.
- The shield-slot lines instrument, tome, fan and kit carry a `family` (kit: `tool`) and have weapon art; `shownPiece` (`src/data/attackMoves.ts`) decides whether the hand shows the weapon or the piece.
- `gen/weapons.yaml` row kinds: `drawn: <shape>` (a bow's drawn set, shown on a step with `overlay: drawn`), `named: {rest, wind}` (a whip), `chain: {handle: [x0, x1], head: [x0, x1]}` (a flail: handle, link, hanging head; the whole flail on a strike frame).
- A weapon-art change re-records `weapons.files` and its `why` in `gen/hero_hw_frames.json` (`tests/data/hwBatchD.test.ts`, verify tier) and may move `tests/fixtures/ra/liveFights.json`.
- Scenarios: `remix_weapons_rw_a`, `remix_weapons_rw_b`, and `remix_plague_doctor_flail` (three plague doctors showing a morning star, the Skullbreaker and a threshing flail: the censer swing, whose key 1 hangs the head between the legs).
- A whip's coiled `rest` frame (RA-I-221, 2026-12-23): the `<whip>_rest` rows of `gen/weapon_shapes.yaml` are cut at `scale: 1.3` (a named frame is never rotated, so the scale alone sets its size: 16 to 18 px wide, 29 px tall). At 0.775 the coil was 11 x 18 px and did not read as a whip.
- The muskets' lengths (RA-I-228, 2026-12-23): the five musket rows of `gen/weapon_shapes.yaml` are cut from sheet w14 at the scales that give matchlock 56 px, arquebus 57, mythril musket 58, blunderbuss 47, long rifle 60 (they were 38, 42, 46, 32, 52), to the long-gun rods of the arquebusier line (56 to 59 px on its fire keys; the rifleman's are 49 to 54, so the matchlock runs up to 5 px past the rod's end on its recoil key). The cut reads the render at `8 / scale` px per native px, so a scale above 1 is still a downsample. Those cuts were interim (the user, 2026-12-24: the length is right, the guns are too chunky at 15 to 19 px tall). Since 2026-12-24 (factory bead tf-mfo) the five rows are cut from the slim redraw, sheet `w14b` (`gen/user_art/weapons/w14b.png`, a Gemini web render of pack `$TF_WIP_DIR/packs/hw-weapons/w14b/`), with no `scale`: matchlock 54 x 10 px, arquebus 56 x 9, mythril musket 58 x 9, blunderbuss 46 x 10, long rifle 58 x 10, the grips at the same px from the muzzle (within 1). Sheet w14 stays tracked, retired (no row reads it). A shape row's `dot_halo: N` (sheet px) in-paints the cyan grip dot's blurred rim with the dot: a render resized by the import (w14b: 1248 to 1536 px wide) otherwise leaves a teal fringe on the gun; the grip point stays the pure dot's centre. The hand and gun audit RA-I-229 (2026-12-24, factory bead tf-0r8) is done by data: the fists the over band missed on a gun pose are named in `gen/hero_hw_over.yaml` (the heroes guide, "Named fists"), and the aeronaut's recoil key holds the gun at the hand's 45 degrees; a long-gun row is placed by its `mid`, so a shape's `grip_dx` does not move a musket in the hand.
