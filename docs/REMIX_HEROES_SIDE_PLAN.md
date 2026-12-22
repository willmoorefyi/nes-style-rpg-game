# Remix battle, step B5: the heroes' side and heals

Plan, 2026-12-22, second draft (section 10 lists what the review changed). Frame and decisions: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (S4: the heroes' side gets percentage armour and ward; S8: battles should be a challenge), its outline in `docs/REMIX_BATTLE_PLAN.md` 8. Built after B4 (rows, formations, stagger). Classic does not change: every rule here reads a field or a rule that only Remix sets, and the Classic replay hash guards it.

## 1. What is measured today (after B4)

Parties S and R of `tests/helpers/remixKits.ts`, the non-boss enemies of each stage, the battle's own rolls.

| | Stage 2 | Stage 5 | Stage 8 |
|---|---|---|---|
| Warrior line: absorb, share of full HP one enemy action takes | 27, 4 % | 54, 7 % | 68, 5 % |
| Black mage line: absorb, share | 6, 29 % | 26, 28 % | 46, 14 % |
| Thief line (party R): evade, enemy lands, share | 74, 66 %, 24 % | 158, 41 %, 11 % | 264, 1 %, 0 % |
| A random fight of four, no heals: party S loses, party R loses | 14 %, 8 % | 30 %, 20 % | 19 %, 8 % |
| The newest single heal, as a share of the mean hero's HP | CURE 24 of 83: 29 % | CUR3 99 of 251: 39 % | CUR3 99 of 449: 22 % |

What is wrong, in the order this plan fixes it:

1. **Armour is nothing or a wall.** By subtraction the warrior line takes 3 to 9 % of its HP from an enemy action at every stage and a robe takes 14 to 30 %; the ratio of the two is 0.14 to 0.35.
2. **Evade runs away.** A late thief-line hero is hit 1 to 16 % of the time. Party R's three rear heroes are all ranged, so since B4 they are also behind the rows at no cost (the Ashen Queen 71 to 92.5 %).
3. **Enemy spells** double on a connect roll that only magic defence sets, and never read the caster's stage.
4. **Heals do not grow.** `rand(E, 2E)` with no stat: CUR3 is 22 % of a stage-8 hero. Potions are 30 and 120 HP at every stage.
5. **A random fight costs little** (8 to 20 % of party R's HP without a single heal) and four of the eight reference fights are won 100 %.

## 2. Formulas

Constants live in `rules.battle.heroes` of `assets/data/remix/access.yaml`. The Remix branch runs when the attacking enemy is a Remix copy (it carries `armour`), exactly as the hero-on-enemy branch of B2 does.

### 2.1 An enemy's strike on a hero

Per hit: `max(1, floor((rand(A, 2A) [+ crit]) x 100 / (100 + armour)))`, where `A` is the enemy's attack times the stage's `enemyAttack` factor and `armour = absorb x armourScale` (start 3). The hero's `absorb` is the classic number (gear and buffs), so every armour piece keeps its meaning and no item is re-made.

Order: `A` is the enemy's attack with its buffs (TMPR), then the stage factor. A critical hit's second roll is added before the armour, as in a hero's strike (`remixPhysical`). The rows' factor (B4) multiplies the summed damage after, and a landed strike is never under 1. The enemy's attack status (`applyAttackStatus`) is applied as today.

Land chance: the classic chance (168 + accuracy - evade, of 200, with blind's +-40), then raised to `landFloor` if under it (fitted in 0.3 to 0.5 for H3). No upper cap is added; a helpless hero keeps the classic +40.

The ATB path uses the stage tables `enemyAttack` and `enemySpell` (written on the copy as `attackScale` and `spellScale`) and does not read `damageScale`. The copy keeps `damageScale` (x1.15, pass RE1) for the turn-based path, which the Chaos fight uses until B6 (`physicalHit`, `slamAttack`, `SpellExecutor`): Chaos stays as it measures (S5).

### 2.2 An enemy's spell on a hero

`floor(rand(E, 2E) x element x 100 / (100 + ward))`, `E = (spellPower[id] ?? power) x enemySpell[stage]`, `ward = magicDefence x wardScale` (start 1), no connect roll and no doubling: the same shape as a hero's spell on an enemy (B2). A hero's elemental resistance (armour pieces, the resist spells) is the `element` factor as today. Status spells keep the classic `statusHits` roll: out of scope. A resistance now halves and nothing more (in Classic it also stopped the doubling), so resist gear is worth about half of what it was against spells; reported with H6.

### 2.3 Heals

A hero's heal spell: `floor(rand(E, 2E) x (1 + INT / intScale))`, `intScale` the same 100 as damage spells, `E` from a per-spell table `healPower` (as `spellPower` for damage; one scale cannot fit three stages, the white wizard's intelligence runs 35, 103, 183). An item-cast heal uses `itemInt` (40), as an item-cast damage spell does (B2). CUR4 (full HP) and LIFE keep their rules. The field uses the same function (`FieldSpellEffects`), so a heal is the same number in and out of battle.

Potions in Remix: `max(hp, floor(share x maxHp))` with `share` 0.3 for a Potion and 0.6 for a Hi-Potion (`rules.battle.heroes.potions`, by item id), so a potion stays worth a turn at every stage. Carrier: the Remix item overlay gains a copy of each listed consumable with `hpShare` (today it copies only weapons and armour); `ItemEffects` reads the field. Classic records have no such field.

Enemy heals keep the classic rule.

### 2.4 Buffs

FOG and FOG2 add to `absorb` and so pass through `armourScale` unchanged in code; their size is checked, not re-made: a FOG on a robe must cut a strike by 8 to 20 % (reported in step S3), and if it falls outside, `rules.battle.heroes.buffPower` (by spell id) is read where `SpellExecutor` takes a buff's value, through the same kind of hook as the heal. INVS, INV2 and RUSE add evade and are bounded by `landFloor`.

## 3. Bands (the acceptance)

Stages 2, 5 and 8 unless said; parties S and R; 200 seeds; the `sensible` policy with five potions for fights; guardrails 3 points from the measured value (round-count bounds 2).

| # | What | Band |
|---|---|---|
| H1 | A landed hit on the warrior line over the same hit on a robe (same enemy pool) | 0.5 to 0.7 at stages 2 and 5; at most 0.85 at stage 8 (the absorb gap narrows from 27 / 6 to 68 / 46, so one scale cannot hold 0.7 there) |
| H2 | Any hero's land chance against the stage's enemies | never under `landFloor` (invariant) |
| H3 | Expected damage of one enemy action on a thief-line hero over a robe's, as shares of HP | 0.4 to 0.9 (this band fits `landFloor`) |
| H4 | The largest share of full HP one non-boss action takes from the stage's frailest hero (mean of the pool's hardest hitter) | at most 45 % |
| H5 | A random fight of four, no heals: the party's HP lost | S 25 to 40 %, R 20 to 35 % |
| H6 | An all-party enemy spell of the stage on the mean hero | 12 to 22 % of HP |
| H7 | The stage's newest single heal that restores an amount (not CUR4) on the mean hero's HP; the newest all-ally heal | 35 to 50 %; 15 to 25 % |
| H8 | The mean of the stage's newest single heal over the damage the enemies deal the party between two of the healer's turns (from the no-heal runs; charges and overheal not counted): random fights; the stage's reference boss | 60 to 90 %; 35 to 60 % |
| H9 | Reference fights, win rate (aim: the lower half, S8) | Garland 90 to 100; nine pirates 90 to 100; Astos 50 to 75; Vampire 75 to 95; Lich 35 to 60; the Ashen Queen 55 to 80; the Tusk King 70 to 95; Nocturne 60 to 90 |
| H10 | Random fights with the `sensible` policy | wins 95 % or more; 15 to 30 s |
| H11 | Parties S and R on each reference fight | within 20 points of each other |
| H12 | The Classic replay hash; the Classic balance suite | unchanged |

Report, not a band: a Classic four beside the Remix five on the eight reference fights (S8 asks for Remix to be the harder; RE1 measured them level).

## 4. The fit, in order

1. `armourScale` for H1, then `landFloor` for H2 and H3.
2. `enemyAttack` by stage for H5, checked against H4. If H4 and H5 pull apart at a stage (a few hard hitters), the stage's factor is set for H5 and the outliers are named in the decisions log.
3. `wardScale` and `enemySpell` by stage for H6.
4. `healScale` and the potion shares for H7 and H8.
5. The reference fights (H9, H11). Levers, in order: a boss's own `tempo`, the stage's `bossHp`, then a boss's attack factor (`bossAttack`, a per-stage table beside `bossHp`). A lever that moves an earlier band is re-checked there.

Balance guardrails are re-baselined and logged, never block (the standing rule); a band that cannot be met is reported with its measured value and the reason.

## 5. Engine

| Piece | Where | Note |
|---|---|---|
| `heroArmour`, `heroWard`, `remixEnemyPhysical`, `remixHeal` | `src/battle/remix/remixDamage.ts` | pure, unit-tested with fixed rolls |
| An enemy's Fight | `remixFight.executeRemixEnemyAttack` (exists since B4 for the rows), called from `remixActions.ts` | the call no longer depends on `rows.on`; it is given `rules.battle.heroes` (`armourScale`, `landFloor`) |
| An enemy's damage spell on a hero | `SpellExecutor`: a `heroSpellDamage` hook beside `enemySpellDamage` (B2) | unset in Classic |
| A hero's heal | `SpellExecutor`: a `healAmount` hook; `FieldSpellEffects` takes the same optional function from the scene | unset in Classic; `tests/data/remixIsolation.test.ts` gains the field scene's row |
| Potions | `hpShare` on a Remix copy of the consumable (the item overlay of `RemixWorld`), read by `ItemEffects` | a field absent in Classic; shop lists show the same item id |
| The stage tables | `rules.battle.heroes.enemyAttack`, `enemySpell`, `bossAttack`, written on the copy by `remixBattle.typedEnemy` as `attackScale` / `spellScale` | `battle/` reads fields, never the rules |
| The player's view | Status and Equip in Remix show "Armour N: takes x % less" and "Ward N: takes y % less" (`cutPercent`, as the bestiary); the shop's comparison keeps the classic DEF number (pieces compare by absorb) | scenes only |

`SpellExecutor.ts` is at 303 of 314 lines: the two hooks are one-line calls, and the Remix arithmetic stays in `remixDamage.ts`.

Saves: no new field. No migration (the user's ruling, 2026-12-21).

## 6. Steps

Each step ends on `npm run play`, the touched tests and the balance suite, and re-baselines the pins it moves (`remixAtb`, `remixReference`, `remixMatchups`, `remixTypes`, `remixRows`, `remixFit`, and `tests/systems/remixEngine.test.ts`, which pins `enemyDamage`).

| Step | Content | Done when |
|---|---|---|
| S0 | The measurement: `tests/balance/remixHeroes.test.ts` prints the table of section 1 under `ATB_REPORT=1` and the bands H1 to H8 as a report (no assert yet) | The report reproduces section 1's numbers |
| S1 | Strikes: 2.1, the land floor, `enemyAttack` | H1 to H5 asserted |
| S2 | Enemy spells: 2.2, `enemySpell` | H6 asserted |
| S3 | Heals and potions: 2.3, the field, the buff check of 2.4 | H7, H8 asserted; a field heal equals a battle heal for the same caster and roll |
| S4 | The fights: the levers of section 4.5 | H9 to H12 |
| S5 | The player's view; scenario `remix_heroes_battle`; a browser fight; the plan's result section and the guide | A browser battle to the end with no console warning |

## 7. Tests

- Unit (`tests/battle/remix/remixHeroes.test.ts`): each formula with fixed rolls; a landed hit is never under 1; the land floor; no doubling on an enemy spell; a Classic enemy (no `armour`) takes none of the Remix branches; the heal on INT; the potion share and its floor at the classic number; CUR4 and LIFE unchanged.
- The field: one heal, same caster, same roll, in battle and in the field.
- Balance (`tests/balance/remixHeroes.test.ts`, verify tier): the bands of section 3 as guardrails with their measured values in the test names.
- Invariants kept exact: H2, H12, "a landed hit is at least 1".

## 8. Known limits, and what this plan does not do

- **The stage is busy 94 to 98 % of the time in a five-hero fight** (found in B4): an enemy's damage per second is set mostly by the number of combatants, little by its gauge. So the fit is per enemy action and per fight, not per second of gauge; H8 is measured on the fight's own clock.
- Party R's rear heroes are ranged and lose nothing in the rear. This plan closes the evade gap (H3) but leaves the rows as B4 built them; if H11 fails for party R, the first lever is `rows.rear` for a strike on a rear hero (0.5 to 0.65), logged.
- Enemy status spells, enemy heals, enemy-cast resistance spells (the Classic fidelity note), abilities, MP and item cooldowns are later passes.
- Chaos stays on the turn-based path (B6).

## 9. Decisions taken without asking (logged in the result)

| # | Decision | Why |
|---|---|---|
| D1 | Hero armour is the classic absorb times one scale, not a re-made number per piece | 300 armour pieces keep their order and their shop meaning; one constant to fit |
| D2 | A floor on the enemies' land chance (fitted, 0.3 to 0.5) instead of a new evade curve | the smallest change that ends the 1 % case; evade still matters above the floor |
| D3 | Potions heal a share of max HP in Remix | a 30 HP potion is 7 % of a stage-8 hero; the alternative (new potion tiers) is shop and placement work |
| D4 | Heals scale on the caster's intelligence, as damage spells do (B2) | one rule for both |

## 10. What the review changed (Momus, 2026-12-22)

1. H1 cannot hold 0.5 to 0.7 at stage 8 with one scale: the band is stated by stage.
2. One `healScale` cannot fit three stages: heals get a per-spell `healPower` table.
3. H3 needs a floor above 0.3 at stage 5: the floor is fitted to H3 (0.3 to 0.5) and the band starts at 0.4.
4. Potions had no Remix copy: the overlay copies the listed consumables.
5. There is no Remix spell overlay: a buff's Remix size, if needed, is `heroes.buffPower`.
6. Item-cast heals use `itemInt`, as item-cast damage does.
7. `damageScale` stays on the copy for the turn-based path (Chaos until B6).
8. The enemy Fight's dispatch in `remixActions.ts` and the rules it is given are named.
9. 2.1 states the order (buffs, stage factor, crit under the armour, rows after), no upper cap, the classic helpless bonus, the attack status kept; 2.2 reads `spellPower` and notes what a resistance is now worth.
10. Pins are re-baselined at every step; `remixEngine` and `remixFit` are listed.
11. H8 is defined on the no-heal runs.
12. Steps are S0 to S5; bands H1 to H12.
13. The shop's comparison keeps the classic number.

## 11. Result (2026-12-22)

Built: sections 2.1 to 2.3, the stage and boss tables, the potion shares, the Status screen's cut percentages, scenario `remix_heroes_battle`.

**The numbers** (`rules.battle.heroes` in `access.yaml`): `armourScale` 5, `wardScale` 1, `landFloor` 0.5; `enemyAttack` 1.0, 1.5, 1.35, 1.2, 1.5, 2.2, 1.45, 2.3 for stages 1 to 8; `enemySpell` 1.0, 1.0, 0.6, 0.8, 1.0, 1.75, 2.4, 1.5; `bossAttack` 1.6, 1.5, 2.6, 3.6, 2.7, 3.0, 3.4, 6.8; `bossSpell` 1.0, 1.0, 1.4, 2.0, 1.5, 2.4, 3.0, 2.5; `healPower` CUR2 23, CUR3 40, HEL2 16, HEL3 22; potions 0.3 and 0.6; Lich's tempo 0.55.

**The bands** (`ATB_REPORT=1 npx vitest run tests/balance/remixHeroes.test.ts tests/balance/remixAtb.test.ts`):

| Band | Stage 2 | Stage 5 | Stage 8 | Verdict |
|---|---|---|---|---|
| H1 plate over robe, a landed hit | 0.57 | 0.67 | 0.79 | met |
| H2 the land floor | held | held | held | met (invariant) |
| H3 thief line over robe, share of HP | 0.69 | 0.54 | 0.53 | met |
| H4 the hardest hitter's mean action on a robe | 0.45 | 0.89 | 0.45 | stage 5 not met: Baretta (attack 60 x 3) |
| H5 a fight of four with no heal, HP lost: S, R | 18 %, 14 % | 31 %, 20 % | 22 %, 13 % | under the band at stages 2 and 8: H4 caps the factor first |
| H6 an all-party spell on the mean hero | none cast | 20 % | 20 % | met |
| H7 single heal; all-ally heal | 39 %; none | 49 %; 20 % | 38 %; 21 % | met |
| H8 one heal over a turn's damage, random fights | 1.01 | 0.76 | 0.83 | stage 2 over (a fight there costs little); the boss half was not measured |

| H9 fight | Party S | Party R | Band |
|---|---|---|---|
| Garland | 100 | 100 | 90 to 100 |
| Nine pirates | 100 | 100 | 90 to 100 |
| Astos and three gargoyles | 62 | 83.5 | 50 to 75 |
| The Vampire and three mummies | 86.5 | 95 | 75 to 95 |
| Lich and two earth elementals | 48 | 63.5 | 35 to 60 |
| The Ashen Queen and a fire lizard | 50.5 | 87.5 | 55 to 80 |
| The Tusk King and two sabertooths | 66 | 99 | 70 to 95 |
| Lord Nocturne and two bloodbones | 60 | 96 | 60 to 90 |

H10: random fights are won 97 to 100 % in 16 to 26 s. H12: the Classic replay hash and the Classic suites are unchanged.

**Decisions log**

1. **`armourScale` is 5**, not the 3 of the draft: at 3 plate over robe was 0.68 to 0.83.
2. **`landFloor` is 0.5** (fitted to H3). Evade still decides early (a stage-2 thief is hit 60 % of the time) and is capped late.
3. **H4 caps H5.** A stage's attack factor was raised until the stage's hardest hitter took 45 % of a robe in one action; the cost of a fight follows from that. Stage 5's Baretta is over the cap and was left (named here).
4. **Bosses have their own tables** (`bossAttack`, and `bossSpell`, which the draft did not have). With the random-enemy factors the reference bosses were won 85 to 100 % (percentage ward and no doubling took most of a boss spell away). An all-party boss spell is held near 40 % of a hero; the rest of a boss's weight is its strikes.
5. **Lich's tempo is 0.55** (0.4 since B3b).
6. **An enemy's spell reads the spell's own power**, not `spellPower` (that table is fitted to the heroes' casting; the draft said otherwise).
7. **H11 is not met: party R is 15 to 37 points easier than party S** on six fights. Cause, measured: with the rows' factor off the gap is 3 to 22 points. Party R's three ranged heroes stand in the rear at no cost and take half of every strike (D-RX41). The rule is the user's and was not changed; party S was fitted to the low edge of each band. Options for the user: the rear takes x0.65 or x0.75 instead of x0.5, or bosses reach the rear.
8. **Potions** restore 30 % and 60 % of max HP (never under the classic 30 and 120), also on the turn-based path (the Chaos fight until B6): the turn-based reference moved by 1 to 4 points and was re-baselined.
9. **A resistance halves an enemy spell** and no longer also stops a doubling: resist gear is worth about half of what it was.
10. **Not built**: the Equip screen's cut percentage (the Status screen has it); the heal amount on a spell's help line; `buffPower` (FOG was not measured outside its band; not checked for INVS under the floor); H8 on bosses.

## 12. After the result: the rear takes 0.7 (the user's ruling, 2026-12-22)

`rules.battle.rows.rearTaken` is 0.7: an enemy's melee strike on a rear hero is x0.7, not x0.5 (D-RX41 revised; a hero's own strike from the rear and a strike on a rear enemy stay x0.5). `bossAttack` at stages 5 and 8 was eased to 2.5 and 6.2. The fights now (S / R): Garland 98 / 100, the pirates 100 / 100, Astos 61.5 / 78, the Vampire 86 / 93.5, Lich 44.5 / 62, the Ashen Queen 55 / 84, the Tusk King 75.5 / 95, Nocturne 64.5 / 92.5. The gap between the parties is 2 to 29 points (was 15 to 37).
