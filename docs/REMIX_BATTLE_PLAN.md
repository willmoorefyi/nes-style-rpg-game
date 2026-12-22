# Remix battle formulas and enemy types (pass RE2), with the outline of passes RE2b and RE3

Plan, 2026-12-21, revised after the Momus review (section 10 lists what the review changed). It follows pass RE1 (`docs/REMIX_ENGINE_PLAN.md`) and the user's rulings of 2026-12-21:

- U1. Physical and magical defence are separate, and each is a real reduction of damage.
- U2. Armour is a percentage, not a subtraction.
- U3. Weapon families use different damage formulas; guns ignore the wielder's strength and pass part of the armour. Guns are the answer to heavy armour and a poor answer to a beast's large HP.
- U4. Enemies get variety as weapons did, more pronounced late: heavy armour; high HP with low armour; high magic resistance; high armour and HP with low magic resistance. Some foes resist weapons unless the weapon is magical or silver.
- U5. The player sees the numbers: a tag in battle, the bestiary.
- U6. Later (pass RE3, with ATB): position and range (rows, reach), and a hit on a weakness gives tempo.
- U7. A poisoned enemy loses the lesser of 5 % and 25 a turn (built, RE1-10).

Classic must not change. Saves need not stay loadable. Balance numbers are guardrails: measured, logged, re-baselined.

**Scope of RE2: what a hero does to an enemy.** What an enemy does to a hero, and heals, keep the classic formulas in this pass (section 8, pass RE2b).

## 1. Why the classic formulas cannot carry this (measured on the data)

- Physical: per hit `rand(A, 2A) - absorb`. A level-34 warrior's hit averages about 190 and a late normal enemy's absorb is 8 to 48, so armour takes 4 to 25 %; a level-5 hit averages about 42, and absorb 255 (the slimes) or 100 (Iron Golem) leaves 1. Armour is either nothing or a wall.
- Magic: `magicDefense` only sets the connect roll (`148 + accuracy - md` of 200; a connect doubles). With accuracy 24, md 172 or more never connects; the enemies' md deciles run 28 to 196. The caster's intelligence is not read. A late spell averages 75 to 190 a target against a swing of about 1,000.
- A weapon's attack is `weapon + floor(STR / 2)` for every family; the gun lines copy the thief's strength (76 at level 34 against the warrior's 152), so a gun trails a sword at every level (RE1-3).

## 2. The Remix formulas (hero against enemy)

Constants live in `assets/data/remix/access.yaml` `rules.battle`. `src/battle/` imports no Remix module: it reads fields that the Remix overlay writes onto records, as RE1 did.

| Carrier | Fields | Written by |
|---|---|---|
| The battle's enemy copy | `armour`, `ward`, `physical`, `enemyType`, `baseHp` | `remixEnemy` (`remixBattle.ts`) |
| The Remix item record (classic pieces through `classicGear`, Remix pieces through `remixItem`) | `attackStat`, `piercePct`, `enchanted`, `bonusVsType` | the item overlay, from the family table |
| The spell call | the caster (hero or item) | `SpellExecutor.executeDamageSpell` gains the caster argument (a plumbing step of A2) |

The Remix branch of a formula runs when the target enemy carries `armour` / `ward` (so a Classic battle, whose enemies are the cached records, never enters it). No hero-side flag is needed in this pass.

### 2.1 Physical

Per landed hit: `max(1, floor(rand(A, 2A) x physical x 100 / (100 + armour')))`, with `armour' = max(0, (armour + defence buff) x (1 - piercePct) - pierce)`. A critical adds a second `rand(A, 2A)` under the same reduction. Hit count, the land roll and the crit roll are unchanged, and draw the same random numbers.

- Armour 15 takes 13 %, 50 a third, 100 half, 200 two thirds.
- The reduction is the same for one large hit and many small ones. So armour does not separate a flurry weapon from a heavy one; pierce does (2.2), and evade does (the swift type).
- Crits no longer pass armour. The precise profile of `REMIX_PLACEMENT_PLAN.md` 13 keeps its role (burst, and the best gain from the +40 of a helpless or strong-against target); its numbers are re-fitted in A3 with the others. The swing helper of `tests/systems/remixEngine.test.ts` is rewritten to the new formula.
- An enemy's `defense` buff or debuff adds to its armour as it is.

### 2.2 The attack number and the pierce, by weapon family

`rules.battle.families` gives each family an `attackStat` and a `piercePct`.

| Kind | Families | Attack adds | Pierce |
|---|---|---|---|
| Strength | sword, great sword, axe, hammer, mace, flail, polearm, spear, katana, scythe, staff, orb, nunchaku | floor(STR / 2) (as now) | axe, hammer, flail, great sword: 0.25 ("a crushing blow") |
| Finesse | knife, rapier, claw, whip, chakram, kusarigama, bow | floor(max(STR, AGI) / 2) | 0 |
| Fixed | musket, pistol, crossbow | nothing: the weapon's own number | musket 0.8, pistol 0.6, crossbow 0.4 |

- Finesse takes the better of the two stats, so the thief-copy lines (AGI 147, STR 76 at level 34) rise and the monk, beastmaster and dancer lines (STR 147) and a warrior with a rapier keep today's number. Unarmed stays `floor(STR / 2) + 2 x level`.
- Fixed: a gun's damage steps with the gun, not with the level, and is the same in any hands. The marksman hit curve (RE1) stays.
- Fit (A3; the numbers come from the measurement): against a *plain* enemy at the stage's level, in the home line's hands, the stage piece deals: musket 0.85 of the stage sword in a warrior's hands (band 0.80 to 0.90), pistol and crossbow 0.85, bow 0.90, the other finesse families 0.85 to 1.0. The gun and crossbow attacks rise (the Long Rifle to about 95); the finesse pieces of the thief-copy lines fall where the new stat overshoots.
- `remixProfiles.test.ts`'s "precise under heavy" rule compares attack numbers; with fixed-attack pistols it is restated on the expected swing.
- The barbarian's rules (RE1) apply as now; his pinned numbers are re-measured.

### 2.3 Damage spells

`floor(rand(E, 2E) x (1 + INT / intScale) x element x 100 / (100 + ward))`, at least 1 unless immune; the connect roll is not rolled for damage. Element: weak x1.5, resist x0.5, immune 0, absorb heals (the classic profile).

- `E` is the spell's power, or its Remix override in `rules.battle.spellPower` (one scale cannot fit both ends: at level 5 FIRE needs more, at level 34 NUKE less).
- The caster's INT is the hero's; a spell cast from an item uses `rules.battle.itemInt` (start 40), so a Mage Staff's FIR2 stays near its classic 76 a target.
- `ward` is new and separate; `magicDefense` keeps its classic job (whether a status spell lands). Status spells, heals, HARM-type spells against the undead by their classic rule, a confused hero's spell (`confusion.ts`) and every enemy spell are unchanged in this pass.
- Fit: against plain enemies at the stage's level, an all-enemy spell deals 0.25 to 0.35 of the warrior's swing to each target (stages 3 to 8); FIRE, LIT and ICE (the single-target spells, levels 1 to 2) deal 0.8 to 1.0 of it at levels 3 to 8.

## 3. Enemy types

New file `assets/data/remix/enemies.yaml`: one row per enemy id: `stage` (1 to 8), `type`, optional overrides (`armour`, `ward`, `hp`, `evade`, `physical`). `remixEnemy` builds the copy from the row; a missing row fails a test. The copy keeps `baseHp` (the HP before the type's factor) for the slay rule.

| Type | Armour (stage 1 -> 8) | Ward | HP | Other | The key | The poor answer |
|---|---|---|---|---|---|---|
| plain | 15 | 15 | x1 | | anything | |
| armoured | 40 -> 120 | 0 | x0.9 | | guns, crossbows, spells; crushing weapons help | finesse and other steel |
| beast | 0 | 15 | x1.6 | hits +1 from stage 5 | strength and finesse melee at their best | guns (their pierce is wasted: at most 0.9 of the sword, on a larger pool) |
| warded | 5 | 60 -> 200 | x0.9 | | any weapon | spells |
| bulwark | 30 -> 90 | 0 | x1.3 | | spells; guns second | steel |
| swift | 10 | 15 | x0.75 | evade +30 -> +70 | bows (`bonusVsType: swift`: the strong-against bonus), flurry pieces, spells | heavy weapons (few hits, low hit) |
| spectral | 15 | 0 | x1 | `physical: 0.25` unless the strike is enchanted | enchanted strikes, spells | plain steel |

- The stage tables are in `rules.battle.types`. HP factors multiply the global x1.5; bosses keep factor 1.
- **Enchanted** (U4): a strike whose weapon or ammunition has an `element`, a `battleSpell`, a `bonusVsFamily` that matches the target, or `enchanted: true` (the mythril pieces, the Silver Axe and any other silver piece, every unique); the monk line's bare hands count. Spectral ids: `green_slime`, `black_flan`, `ghost`, `wraith`, `shadow`, `specter`, `gloam_gaoler`. The slimes become far easier than Classic's absorb 255 (intended: fire and any spell now work, steel is a quarter). Early check (A3): a level-appropriate party with no enchanted weapon still kills a Shadow (stage 3) in a measured number of rounds.
- **Stage.** 111 enemies have a stage by the rule of `drops.yaml`'s header. The 47 others (bosses, the 27 site bosses, 4 rematches, the Chaos forms) take it from their site's group in `sites.yaml`, their quest step, or `formOf` / `rematchOf`; each is written by hand in the calls and checked by the script.
- **Type.** `assets-src/tools/remix_enemy_types.py` (`--check`) proposes, in this order of precedence: the spectral ids; evade in the top fifth of its band: swift; defence in the top fifth: armoured; md in the top fifth with defence under the band's median: warded; HP in the top fifth with defence under the median: beast; else plain. Bands are stages 1 to 3, 4 to 5, 6 to 8 (single stages are too small: stage 2 has two enemies). Stages 1 and 2 are all plain unless called. Bulwark is by hand only. Hand calls (a `calls:` block) override and survive a re-run. Expected from a dry run: plain 46 or more, armoured about 28, swift 18, beast 9, spectral 7, warded 4, so the calls must add beasts, warded and bulwarks. First tranche: every stage 6 to 8 enemy and every boss has a reviewed call.
- The classic `defense`, `magicDefense` and `weakness` data are not edited.

## 4. What the player sees (U5)

- Battle: the type word shows on the line that names the target while the cursor is on it ("Black Knight: armoured"), and the first time each type is met a one-line hint follows the encounter line ("Armoured foes shrug off steel. Guns and spells pass."). The enemy list is not widened (it already cuts long names).
- Battle lines: "Weak!" / "Resisted" after a spell or strike that met an element; "It passes through!" when a strike is cut by `physical`.
- Bestiary in Remix: the Defense and M.Def lines become Armour ("-50 %") and Ward ("-60 %"), the HP is the Remix HP, and the Type replaces a blank line with its hint on the description, inside the 17 lines (boss pages are at 17 today).
- Item cards: a gun's help line gains "Passes 80 % of armour"; an enchanted piece "Enchanted"; the pinned help lines of `remixWorldRuntime.test.ts` and `remixEngine.test.ts` move.
- The shop comparison (`shopComparison.ts`) shows the attack by the family's stat.
- A Scan ability belongs to the abilities pass.

## 5. Measurement and tests

1. **Harness.** `tests/helpers/balanceData.ts` gains a Remix mode: `RemixWorld.install` and `apply`, the Remix items and classes, `remixEnemy`, and Remix kits by stage (`tests/helpers/remixKits.ts`): party S (warrior, barbarian, monk, white mage, black mage) and party R (knight line, arquebusier, hunter, thief, black mage), each with its stage's sold gear.
2. **The match-up table** (`tests/balance/remixMatchups.test.ts`, pure: expected damage of one action = hits x land chance x mean hit, crit included; spells per target). Rows: the stage piece of sword, heavy (axe), flurry (spear), precise (katana), finesse (knife in a thief's hands), bow, crossbow, musket, pistol, each in its home line's hands, and the stage's spells. Columns: the seven types. Stages 2, 5, 8. Each assert is a guardrail pinned at its measured value with a 3-point margin:
   - against plain, every weapon row is 0.75 to 1.05 of the sword (the earlier passes' balance holds);
   - stage 8: musket against armoured at least 1.3 of the sword; musket against a beast at most 0.9; axe against armoured at least 1.15 of the sword;
   - stage 8: the all-enemy spell against warded at most 0.45 of its value against plain; against a bulwark or armoured at least 1.1;
   - stage 8: a bow against swift at least 1.2 of the sword against swift; the axe against swift at most 0.8;
   - spectral: a stage-3 party's plain-steel rows are reported (not asserted: the 0.25 is the rule itself);
   - the spread (best column over worst, spectral left out) of the weapon rows: under 1.3 at stage 2, over 1.8 for at least four rows at stage 8 (U4: pronounced late).
   - A per-kill view (actions to kill one enemy of the type) is printed beside it, since HP differs by type.
3. **Fights.** RE1's six fights and two late site bosses, parties S and R, 300 seeds: win rate and median rounds before and after. `rules.enemyHp` stays 1.5 unless a fight leaves 40 to 95 % at its level (then that enemy's row is adjusted and logged).
4. **Classic invariance.** No Classic test changes. A new test holds a hash of the damage log of 200 seeded Classic battles (recorded in A1, before any formula change); the Remix branches draw no random number in a Classic battle.
5. **Unit.** Each formula with an injected RNG; each type's copy; the enchanted rule; finesse; `--check`; every enemy has a row and a stage; slay reads `baseHp`; the bestiary panel fits; the pins named in 2 and 4.
6. **Architecture.** `remixDamage.ts` imports no Remix type file; the bestiary's Remix read goes through `RemixWorld` and is added to the isolation allowlist with its reason.
7. **Browser.** One battle against an armoured and a spectral enemy with a rifleman and a caster; the bestiary page.

## 6. Order (each step ends on `npm run play`)

- A1. The harness's Remix mode and kits; the Classic replay hash.
- A2. `rules.battle`; the physical formula and the family table on the item copies; the caster plumbing and the spell formula; the enemy file with every enemy plain and staged. Fit plain so the swing table of `REMIX_PLACEMENT_PLAN.md` 13 holds within 10 %.
- A3. The types script and tables, the first tranche of calls; the retune (guns, crossbows, bows, finesse, spell power); the match-up table and the fights.
- A4. The player's view.
- Playable after A3; reviewable by the table after A2.

## 7. Files

- New: `src/battle/remixDamage.ts` (pure), `assets/data/remix/enemies.yaml`, `assets-src/tools/remix_enemy_types.py`, `tests/helpers/remixKits.ts`, the tests of section 5.
- Changed: `DamageFormula.ts` (optional mitigation on the defender), `PhysicalAttack.ts`, `physicalHit.ts`, `slamAttack.ts` (untouched in behaviour: enemy side), `CombatStats.ts` (`attackStat`), `weaponTraits.ts` (slay on `baseHp`, `bonusVsType`), `SpellExecutor.ts` (at 303 of 314: the caster argument and one call), `statusLines.ts` (the new lines), `remixBattle.ts`, `remixAccess.ts`, `RemixWorld.ts`, `types/remix.ts`, `types/enemyRoster.ts`, `shopComparison.ts`, the battle target line, `bestiaryInfo.ts` / `BestiaryStatsPanel.ts`, `assets/data/remix/items.yaml`, `access.yaml`.
- Not changed: `confusion.ts`, `FieldSpellEffects.ts`, `healAmount`, every enemy-against-hero path.

## 8. Pass RE2b (its own plan): the heroes' side and heals

The same reductions when an enemy hits a hero, and heals on the INT scale. Not in RE2 because the classic armour values do not carry over: at level 34 an 82-point hit leaves a knight (absorb 74 to 90) 4 to 12 by subtraction and 43 to 47 by percentage, a mage 48 and 61; the knight-to-mage ratio goes from about 0.25 to about 0.78. It needs hero armour and ward values re-made (as the enemy types re-make the enemies'), enemy attack and spell factors, heal power, and FOG-type buffs resized. **Open for the user:** whether U1 and U2 are wanted for the heroes too (recommended: yes, as RE2b, after RE2's table is accepted).

## 9. Pass RE3 (outline only; its own plan and review)

With the ATB battle of `REMIX_MODE_PLAN.md`:

- **Rows and reach.** Heroes and enemies stand in a front or a rear line (4.10). A melee strike on a rear enemy deals half while a front enemy stands; items carry `reach: ranged` (bow, crossbow, musket, pistol, chakram, and named thrown pieces, not a whole family by default); spells and ranged strikes ignore rows both ways. Enemy formations gain a row per member, with a default by type (casters and archers behind).
- **Tempo.** A hit on an elemental weakness, or a type's key (a gun on armoured, an enchanted strike on spectral), staggers: the enemy's gauge falls back by a share (start: 25 %, once per enemy per hero turn; bosses half). The line says "Staggered!".
- **Armour break** by crushing weapons, if the table of RE2 shows armour still needs a second answer.
- **Open for RE3:** whether the turn-based battle gets an interim stagger (the enemy acts last in the round) before ATB lands.

## 10. What the review changed (Momus, 2026-12-21)

1. Percentage armour cannot separate flurry from heavy; the "flurry is poor against armour" claim and its assert are gone. Crushing families get a 25 % pierce instead, and the swift type carries the flurry-against-heavy trade.
2. Musket at 0.8 against plain with 70 % pierce reached only 1.15 against armour 110; now pierce 0.8, fit 0.85, armoured 120 at stage 8 (about 1.35).
3. The spread asserts leave spectral out; the warded assert is stage 8 only; the circular spectral assert is a report.
4. Heals keep the classic formula (an INT-scaled heal was four times stronger with nothing to answer it); field and battle CURE stay equal.
5. "Agility families" would have cut the monk, beastmaster and dancer lines by a third: finesse is now the better of strength and agility. Orb is listed.
6. Item casts use `itemInt`; the single-target target names the three spells that exist; spell power has a Remix override.
7. The carriers are named: item copies for the family stat and pierce, the enemy copy for armour and ward, a caster argument for spells. `confusion.ts` and the field stay classic.
8. Stages: the 47 enemies the drops rule does not reach are hand rows; the type heuristic uses three bands and a stated precedence; the spectral ids are named; the Silver Axe and the monk's hands are enchanted.
9. The battle tag moved from the enemy list to the target line; the bestiary replaces lines instead of adding them.
10. The harness needs Remix kits and a gun, bow and finesse party; the heroes' side is pass RE2b.
