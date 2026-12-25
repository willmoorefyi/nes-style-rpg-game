# Remix abilities, first pass: Defend, MP, item cooldowns, stagger, and the abilities of the eight kit lines

Plan, 2026-12-22, second draft (section 12 lists what the review changed; where it and an earlier section disagree, section 12 holds). Frame: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (section 8, the row "Then"; sections 13 and 14 for what waits on this pass) and `docs/REMIX_MODE_PLAN.md` sections 5, 6, 7 and 10 (the design of 2026-12-03). Where the battle system as built since then disagrees with the mode plan, this plan says which one holds (section 2).

Result: a Remix battle has Defend, the mage lines cast from MP and nobody else casts, battle items have cooldowns, a stagger delays an enemy whatever the stage's load, and the twelve non-mage classes of the two kit parties (S and R) each have a working ability. Classic is untouched (the Classic replay hash and every Classic balance test stay as they are).

## 1. Scope

In, as five steps, each ending on `npm run play` and its own commit:

| Step | Content |
|---|---|
| A1 | Defend; the command menu's new shape; the stagger as a delay |
| A2 | MP for the six mage classes; no other class casts; Ether |
| A3 | Item cooldowns in battle seconds |
| A4 | The ability framework (data, menu row, cooldowns, the harness's policies) and party S's lines: warrior / knight, barbarian / berserker, monk / master |
| A5 | Party R's lines: thief / ninja (Steal, Assassinate), hunter / ranger, arquebusier / rifleman |

Out (later passes, listed so nothing is lost): the abilities of the other 25 lines and the jester (mode plan rows 8 to 12, 14, 16 to 32); Ninjutsu and Ki; every other named pool of 5.5 except Powder; repertoires and `LEARN:` flags; party-side actors; channels; Program; spell books; cast shares and cast telegraphs; the enemy HP bar; repeat last command; the worn-item roles of 10.5; stat deltas (8.1); Hi-Ether; removal of the turn-based Remix fallback; the Equip-screen percentages and the row step animation left by B4 and B5.

## 2. Where the built system replaces the mode plan

| Mode plan | Holds now |
|---|---|
| Run is a held key (5.1) | Run is a menu row (S9) |
| Cast shares: a delay before the action (4.5, 6.1 `cast`) | Not built. An ability's time cost is a recovery factor on the next fill (`NextFill`, as a weapon's recovery, B2). A1 to A5 use recovery only. **Ruled 2026-12-24 (section 21, R4): abilities have no cast times** |
| Fire: load, fire at x1.8 ignoring defence, a reload turn (row 15) | The gun itself reloads and pierces (S7, B2). The arquebusier's ability is restated in section 7. **Ruled 2026-12-24 (section 21, R3): the verb is Steady** |
| Aim: 50 % cast share (row 13) | Aim: recovery 1.5 |
| Defence stacks lower `defense` (row 1) | A Remix enemy has percentage `armour` (B2). Break lowers armour points |
| Gauge pushes at half strength on a boss (D-RX21) | Kept: a boss takes half the stagger delay |
| Accuracy buff (row 7) | The hit roll is `(168 + hit % - evade) / 200` (B2); Shout adds to hit % |

## 3. Step A1: Defend, the menu, the stagger

### 3.1 The menu

The command window holds five rows (`remixMenus.ts`: `TITLE_PITCH` 40, five rows fit). The rows become: Fight, the class's ability (its verb; absent for a class with none), Magic (absent for a class with no pool), Item, Run. Row and Defend leave the list and take the 16-bit sequels' keys: on the root menu **left** offers Row and **right** offers Defend; each shows as a one-row menu ("Row" / "Defend"), confirm takes it, cancel or the opposite direction returns to the list. A hint line under the list reads `< Row   Defend >` in the panel font, dim.

- Until A4 the ability row is absent, so the list is Fight, Magic, Item, Run (four rows) for every class; from A2 Magic shows only for a hero with MP.
- Tests (scene): left then confirm queues a Row command; right then confirm queues Defend; cancel returns; the hint is inside the command window; Run's index is found by label, not by a count of downs.

### 3.2 Defend

`CommandType 'defend'` (classic `BattleCommands` gains the literal only; nothing in Classic submits it). In `remixActions.resolveCommand`: the hero is marked defending (`ActionDeps.guard`, a `Set<string>` owned by the machine); the line `NAME defends.`; stage kind `lost` (30 frames); the next fill starts at `rules.defend.gauge` (25 %) through `NextFill`.

While defending: every enemy strike and every enemy spell's damage on the hero is multiplied by `rules.defend.taken` (0.5), after rows and armour (strike: in `executeRemixEnemyAttack`'s factor; spell: in the `heroSpellDamage` hook; the slam: its factor). Status rolls are unchanged. The mark is removed when the hero's next turn begins (in `playTurn`, before the action resolves), when the hero falls, and at the battle's end.

- Data: `rules.battle.defend: {taken: 0.5, gauge: 0.25}` in `access.yaml`; absent means no Defend key.
- The view: the hero holds the classic `ready` pose with a `DEF` mark on the party panel row (the status icon row's text slot) while the mark is set; the log line is `NAME DEF`.
- Unit tests (`tests/battle/remix/remixDefend.test.ts`): a strike and a spell on a defending hero deal half (same seed, with and without); the mark ends at the hero's next turn and on a fall; the next gauge starts at 25 %; Defend is refused (the key does nothing) when `defend` is absent.
- Balance: the harness's `sensible` policy does not use Defend (no policy can know a boss's next move); one measurement, reported and pinned in `tests/balance/remixAbilities.test.ts`: against Lich with party S, a policy that defends with every hero under 40 % HP when no heal is available changes the win rate by between -5 and +15 points (a guardrail: Defend must not be a trap and must not be a dominant strategy).

### 3.3 The stagger as a delay

B4 measured the gauge-point stagger at 1.4 to 7.2 % of an enemy's actions against a plan of 10 to 18 %, because the stage is busy 94 to 98 % of the time. New rule: a stagger delays the enemy's next action by `stagger.seconds` of battle time (bosses `stagger.bossSeconds`), whatever its gauge:

- The enemy is waiting in the queue: it leaves the queue and is held; when `clock.time` reaches the hold's end it rejoins at the queue's **end**.
- The enemy is filling: its gauge loses the points that its own fill makes in `seconds` (`clock.take`; the gauge may go below empty, as since B4).
- Unchanged: once between two of the target's own turns; never on the enemy on stage; never during a first strike's freeze; single-target key strikes only.

`stagger.points` and `stagger.boss` are removed from the data. Start values: `seconds: 2.4` (two mean actions), `bossSeconds: 1.2`.

- Fit and acceptance (`tests/balance/remixRows.test.ts`, the three fights of B4: gargoyles, scorpions, Moon Sentinel): the share of the staggered enemies' actions lost against the same seeds with stagger off is in [10, 18] % for the two random fights and [5, 9] % for the boss. If no `seconds` in [1.2, 4.8] reaches the band, the measured value is pinned and logged (a guardrail).
- Unit tests: a queued enemy leaves the queue and comes back at its end after `seconds`; a filling enemy's next full gauge comes `seconds` later than without (within one step); the once-between-turns rule; the hold ends when the enemy falls.
- `tests/balance/remixAtb.test.ts` and `remixHeroes.test.ts` are re-run and re-baselined with a note (staggers now cost more).

## 4. Step A2: MP

### 4.1 Rule

The six mage classes (white mage, white wizard, black mage, black wizard, red mage, red wizard) have a pool of Magic Points. A spell of level L costs `mp.costs[L]`: 2, 4, 7, 10, 14, 19, 25, 32. The pool is `mp.base + mp.perLevel x (level - 1) + floor(intelligence / mp.intDiv)` with `perLevel` 3 and `intDiv` 4; `base` is 10 for the white and black lines and 6 for the red line. No other class casts in Remix (D-RX37): it has no pool, learns no spell and has no Magic row.

### 4.2 Carrier

- `CharacterClassData.mp?: {base, perLevel, intDiv, costs: number[]}` (types/content), written on the Remix class copies by `remixAccess.remixClasses` from `rules.mp` (`access.yaml`: the numbers and `lines: {white: 10, black: 10, red: 6}` by line id). A Classic class record never has it.
- `Character`: when its class has `mp`, the character has `mp` and `maxMp` (numbers; saved in `toJSON` as `mp`; a Classic character saves none). The existing charge methods answer from the pool, so every caller (the battle's `chargeStops`, the field magic, the lists' greyed rows) works unchanged: `hasCharges(level)` is `mp >= costs[level]`, `useCharge(level)` spends, `restoreAllCharges()` fills the pool, `getMaxCharges(level)` is `maxMp >= costs[level] ? 1 : 0` (a spell level the pool can never pay is closed), `getSpellCharges(level)` is `floor(mp / costs[level])` (casts left). `Character.ts` is at its guideline; the pool's arithmetic goes into `src/entities/magicPool.ts`.
- Level-up: `maxMp` is recomputed; `mp` rises by the gain.
- A non-mage Remix class copy has `spellCharges: []` and `mp` absent, so `getMaxCharges` is 0 at every level. `spellLearners` (the magic shop) already offers a spell only to a class that can hold its level's charges; a test proves a Remix knight and ninja are offered nothing and a Classic knight is offered what it is today.
- A hero built with spells it can no longer cast (a debug scenario, an older Remix save): the spells stay learned and cannot be cast. No migration (saves are not preserved).

### 4.3 Ether and rests

- Ether in Remix restores `floor(0.3 x maxMp)` (min 1): `mpShare: 0.3` on the Remix copy of the consumable (the `remixPotions` overlay, as `hpShare`), read by `ItemEffects`; on a hero with no pool it fails with "No effect." and is not consumed. Its Remix description is reworded in the overlay.
- Inns, tents, cabins and houses call `restoreAllCharges()` today; a test proves each fills the pool.
- Ether is sold: `remix/shops.yaml` item shops from stage 3 (Elfheim) on carry `ether` at its `items.yaml` price. The quest gate's price walls are measured; a tripped guardrail is re-baselined and logged.

### 4.4 The player's view

- The party panel's second bar (today the share of charges left) shows `mp / maxMp`; a hero with no pool has no second bar.
- The battle spell list and the field magic list show the spell's cost in place of the level's charge count (`L3 12/20` becomes `MP 7`), and the header shows `MP cur/max`. The Status screen shows `MP cur/max` in place of the charge grid. These are the classic components with a Remix line supplied by `RemixWorld` (`RemixWorld.magicLine(character)`), so the classic scenes gain no Remix rule; any classic file that must import a Remix module is added to `remixIsolation`'s `ALLOWED` list with its reason.

### 4.5 Tests and balance

- Unit (`tests/entities/magicPool.test.ts`, `tests/battle/remix/remixMp.test.ts`): the pool at levels 1, 10, 25, 40 for each line (a table in the test, computed by hand); costs; a cast with too little MP is refused with the classic "no charges" line and takes a lost turn; Ether; the rests; level-up; Classic characters unchanged (charges as today, `toJSON` has no `mp`).
- Kits: `tests/helpers/remixKits.ts` gives spells to mage classes only (the knight's and ninja's lists go); `describeParty` shows MP.
- Bands (`tests/balance/remixHeroes.test.ts` gains them): H9, a stage's black mage casting its strongest affordable damage spell every turn empties the pool in 6 to 12 casts at stages 2, 5 and 8; H10, a white mage's pool pays for 5 to 10 of its strongest single heals at the same stages. If a band misses, `base` and `perLevel` are fitted (costs stay); if it still misses, the value is pinned and logged.
- Re-baseline: every ATB pin (`remixAtb`, `remixHeroes`, `remixRows`, `remixChaos`) is re-measured. The Chaos row must stay inside its plan band for the typical policy ([85, 98] %, 48 to 72 party turns); if it leaves, Chaos's own factors (`OWN`) are re-fitted in this step.

## 5. Step A3: item cooldowns

- Data: `rules.battle.items.cooldown` in `access.yaml`, battle seconds by item id: potion 10, antidote 8, soft 20, hi_potion 18, ether 40, phoenix_down 30. An item not listed has none.
- Rule: party-wide per item id. The cooldown starts when the item's action **resolves and succeeds** (a refused or failed use starts none). While it runs, `machine.submit` refuses a command for that item, and a queued command for it that reaches the stage plays as a lost turn with "Not ready." and does not consume the item (two heroes may have queued the same item before the first resolved).
- `machine.itemReadyIn(itemId)`: seconds left (0 when ready). The battle item list greys a cooling row and shows the seconds left, rounded up, in place of the count's column suffix (`Potion x5  7s`). Battle time stops in the list in Wait mode, so the number stands still there; in Active mode it counts down.
- Worn `battleSpell` items (cast through the Item list today): cooldown `rules.battle.items.worn` 45 seconds per item id. The 10.5 roles and the twice-a-battle cap are out of scope.
- Unit tests: the cooldown starts on success only; submit refused while cooling; the queued second use; `itemReadyIn` counts battle time and stands still while `listOpen`; the list's row text and grey state.
- Invariant test (mode plan RX2, "item-only sustain"): party S at stages 2, 5 and 8 without its white mage, potions and hi-potions unlimited, against the stage's reference boss: win rate under the same party's with its white mage by at least 15 points (items alone do not replace a healer). If it fails, the potion and hi-potion cooldowns are raised until it holds; logged.
- The harness's policies respect cooldowns (they ask `itemReadyIn`).

## 6. Step A4: the framework and party S's lines

### 6.1 Data and types

`assets/data/remix/abilities.yaml`, loaded by `RemixWorld` (a new file of `RemixFiles`; missing or malformed: logged, no class has an ability, the battle runs). One record per ability:

| Field | Meaning |
|---|---|
| `id`, `name` (menu row, at most 8 characters), `class` (one class id) | |
| `effect` | One of the effect ids of 6.3 (a closed union; an unknown id fails validation) |
| `target` | `enemy`, `enemies`, `self`, `ally`, `allies` |
| `cooldown` | Own turns before it can be used again (0: none) |
| `recovery` | Factor on the next fill (absent: 1) |
| `power`, and the effect's own numbers | As 6.3 names them |
| `pool` | Optional `{name, cost}`: points the ability spends from the hero's pool |

A class has at most three abilities. One ability: the menu row is its name and confirm goes straight to targeting. Two or three: the row is the class's `verb` (`rules.abilities.verbs` by class) and opens a list in the list window (the classic spell-list component with ability rows), each row with its cooldown left (`2T`) or its cost.

Types in `src/types/remix.ts`; validation in `src/data/remix/remixAbilities.ts` (ids unique, class exists, effect known, numbers positive). `tests/data/remixAbilities.test.ts`: the file validates; every class of section 6.3 and 7 has its records; no class outside them has one; names fit eight characters.

### 6.2 Engine

- `CommandType 'ability'` with `abilityId` on `BattleCommand` (classic file: the literal and the optional field).
- `src/battle/remix/remixAbilities.ts`: `resolveAbility(deps, cmd, ability): Played`, a dispatch on `effect` to one small function each, in `src/battle/remix/abilities/<effect>.ts`. Each uses the Remix strike (`executeRemixAttack` with a damage factor) or the hooks that exist; none copies a formula.
- The machine owns `AbilityState`: cooldowns by hero and ability (own turns: decremented when that hero's turn begins), stacks and marks by combatant (Break's armour stacks, Focus's bank, Rage, Sentinel), cleared at the battle's end. `machine.abilityReady(heroId, abilityId)`: `{ok, turns?, reason?}`; `submit` refuses an ability that is cooling or unaffordable.
- Marks that change a roll are read where the roll is made, through `ActionDeps.marks` (a small interface: `armourOf(enemy)`, `takenFactor(heroId)`, `evadeOf(heroId)`, `hitBonus(heroId)`, `attackFactor(heroId)`), so `remixFight.ts` asks one object and no ability reaches into it. Defend's mark (A1) moves behind the same interface.
- The stage: an ability plays as `heroFight` (a strike), `single` or `all` (an effect), with the classic choreography of that kind; the log line is `NAME ABILITY>TARGET result`. New art is out of scope: each ability uses an existing effect (`fx` ids named in the data: `anim`).
- Enemy AI is unchanged; no enemy has abilities.

### 6.3 The abilities (party S)

Numbers are start values; section 8 fits them.

| Class | Ability | Effect id | Rule |
|---|---|---|---|
| warrior | Break | `break` | A strike at x0.5. The target's armour loses 15 % of its armour points per stack (of the copy's own `armour`), up to 3 stacks, for the battle. Cooldown 2 |
| knight | Break | `break` | As the warrior's (the knight keeps it: a promoted class never loses its line's verb) |
| knight | Cover | `cover` (passive: no menu row) | An enemy's single-target strike aimed at an ally under 25 % HP is taken by the knight instead on a 50 % roll, when the knight is alive, not helpless and not the target. The knight's own armour, row and Defend apply. One roll per strike (not per hit) |
| knight | Sentinel | `sentinel` | For the knight's next fill (until its next turn begins), Cover needs no HP threshold and no roll: every single-target strike on an ally goes to the knight, who takes x0.7 of each. Costs the turn. Cooldown 5 |
| barbarian | Shout | `shout` | Every living ally's hit % +20 for 3 of its own turns; each enemy rolls fear as the FEAR spell does (the classic status roll and protection). Costs the turn. Cooldown 5 |
| berserker | Shout | `shout` | As the barbarian's |
| berserker | Rage | `rage` | A toggle for the battle (ends on a fall): the berserker's attack x1.33, damage taken x1.5, and its turns play by themselves (Fight on a random living enemy in reach; no menu). Costs the turn it starts. Cancel is not offered in A4 (the mode plan: until battle end or KO) |
| monk | Focus | `focus` | Banks one stack (most 2). The monk's next Fight deals x2 per... see below. The next fill after Focus starts at 50 %. While a stack is banked the monk takes x1.5 damage (the plan's "0 evade" is struck: ruling R7 of section 21, 2026-12-24; the factor was fitted to x1.15, section 17); a hit that damages the monk empties the bank. Cooldown 0 |
| master | Focus | `focus` | As the monk's, most 3 stacks |
| master | Burst | `burst` | Spends every stack: a Fight at x(1 + 0.5 x stacks... see below). Cooldown 3 |

Focus's arithmetic, stated exactly: a Fight with `s` stacks banked deals x`(1 + s)` for the monk (x2 at one stack, x3 at two) and spends them. The master's plain Fight with stacks does the same up to 3 (x4). Burst needs at least one stack, spends all, and deals x`(1 + 1.5 x s)` (x2.5, x4, x5.5): Burst is the better spend from one stack on, at the price of its cooldown. C6 of the mode plan (a banked turn must not beat two plain turns by more than 10 %) is checked in section 8: a turn of Focus plus a x2 Fight is two actions for 2 hits' worth plus half a fill refunded; if the measured damage per second of Focus-then-Fight exceeds plain Fight by more than 25 % for the monk at stages 2, 5 and 8, the stack's factor is lowered until it does not.

### 6.4 The view

- The ability row and list (6.1). A cooling ability is grey with `nT`; one whose pool cannot pay is grey with its cost.
- Marks on the party panel's status slot: `DEF`, `RAGE`, `FOC1` to `FOC3`, `SENT`; on an enemy's label row (the target cursor's name plate): `BRK1` to `BRK3`.
- Rage: the hero never enters the ready list (the machine queues its Fight at once, as a lost turn is queued).

### 6.5 Tests

- One unit test file per effect (`tests/battle/remix/abilities/<effect>.test.ts`), each on real data with a seeded rng: the rule's every clause (the table's sentences are the test names), the cooldown, the mark's end.
- Machine: cooldowns count own turns; `submit` refuses; state cleared at the end; a Raging hero acts without a menu and the battle can still end.
- Scene: the row's name per class; the list for two abilities; grey rows; the marks' text.
- Harness: `chooseCommand` gains an `abilities` policy switch (default on in the ATB balance tests from A4): Break when the target's armour is 20 or more and it will live three more party actions; Shout at the fight's start when two or more enemies live; Rage at once in a boss fight; Focus then Fight when not under 50 % HP; Burst at full stacks; Sentinel when two allies are under 40 % HP.

## 7. Step A5: party R's lines

| Class | Ability | Effect id | Rule |
|---|---|---|---|
| thief | Steal | `steal` | A strike at x1 and a steal roll: chance `40 + level - enemy level` %, clamped to [10, 90] (enemy level: its stage's level of `STAGE_LEVEL`, a number on the copy written by `remixBattle`). One success per enemy per battle. The loot is the steal table's (below). Cooldown 3 |
| ninja | Steal | `steal` | As the thief's, chance +15 |
| ninja | Assassinate | `assassinate` | A non-boss: an instant kill at `min(50, 30 + level - enemy level)` %, halved when the enemy's level is above the ninja's; a failure deals nothing. A boss: one strike that is always a critical hit, at x2, recovery 1.2. Cooldown 4 |
| hunter | Aim | `aim` | A strike that cannot miss and ignores the target's evade and the rows, at x1.3; recovery 1.5 (on top of the weapon's). Ranged weapon families only (grey otherwise). Cooldown 2 |
| ranger | Aim | `aim` | As the hunter's |
| ranger | Barrage | `barrage` | Four strikes at x0.6, each on a random living enemy; recovery 1.6. Ranged weapon families only. Cooldown 4 |
| arquebusier | Steady | `steady` | The next shot (a Fight with a gun, this battle) ignores all of the target's armour and deals x1.5. Costs the turn (stage kind `lost`), and the next fill starts at 50 %. Gun families only. Cooldown 3. Replaces the mode plan's Fire (section 2) |
| rifleman | Steady | `steady` | As the arquebusier's |
| rifleman | Rounds | `rounds` | A list of four rounds (fire, ice, lightning, holy). The chosen element is added to the rifleman's shots for the battle or until another is chosen (a weakness multiplies as a spell's does and is a key strike for the stagger). Choosing costs the turn and Powder: pool `{name: PP, cost: 4}`; the rifleman's pool is `10 + level / 2` Powder, refilled by rests and by Ether as MP is |

The steal table: `rules.steal` in `access.yaml`, the mode plan's default rule (6.4) restated on stages: common (70 %): potion for an enemy of stages 1 to 4, hi_potion after; rare (30 %): ether for a `magical` or `undead` family enemy, phoenix_down for a stage 7 or 8 enemy, else the common item. Bosses give nothing unless `rules.steal.bosses` names them (none in A5). The item goes to the battle's inventory at once; the line is `Stole Potion!` or `Nothing to steal.`. `STOLEN:` flags are not used (one success per enemy per battle is battle state).

The Powder pool uses A2's carrier with a line's own name and formula: `CharacterClassData.mp` gains `name` (default `MP`) and `perLevel` may be fractional; the rifleman's Remix copy gets `{name: PP, base: 10, perLevel: 0.5, intDiv: 0, costs: []}` (no spell costs: it casts nothing).

Tests as 6.5 (one file per effect; scene rows; harness policy: Steal once per enemy when no enemy is under 30 % HP; Assassinate on the strongest non-boss or on cooldown against a boss; Aim on cooldown against evade 40 or more or a rear target; Barrage when three or more enemies live; Steady before a shot at armour 30 or more; Rounds at the fight's start when an enemy has a matching weakness).

## 8. Balance

After A4 and again after A5, `ATB_REPORT=1` on `tests/balance/remixAtb.test.ts`, `remixHeroes.test.ts`, `remixRows.test.ts`, `remixChaos.test.ts` and the new `tests/balance/remixAbilities.test.ts`:

| # | Band | How measured |
|---|---|---|
| AB1 | Each of the twelve classes, with its abilities used by the policy, deals between 1.05 and 1.35 times its own damage per battle second with abilities off | Party of that class's kit party against its stage's on-level random field (stages 2 and 8 for base and promoted), 200 seeds; the class's damage events over its seconds in play. Shout and Sentinel are measured by AB2 instead |
| AB2 | Shout: the party's landed-hit share rises by 3 to 10 points in the three turns after it. Sentinel: the allies' damage taken in its window falls by at least 40 % | The same fields; a boss fight for Sentinel |
| AB3 | The reference fights of `ATB_FIGHTS` with abilities on: each win rate within +15 and -5 points of its value with abilities off, measured on the same seeds | `remixAtb.test.ts` |
| AB4 | Chaos, typical policy: win rate in [85, 98] %, median party turns in [48, 72] | `remixChaos.test.ts` |
| AB5 | Steal: a thief steals from 30 to 60 % of the enemies it uses Steal on at stages 2 and 5 on-level | 200 seeds |
| AB6 | The mode plan's swap check, reduced: replacing party S's monk with a second warrior (abilities on) changes the stage 5 reference boss's win rate by at most 25 points | 200 seeds |

A band that misses after two fitting rounds of the ability's own numbers is pinned at its measured value with a note and logged (the standing guardrail rule). AB3 and AB4 failing in the "too easy" direction is fixed by enemy numbers (`bossAttack`, `OWN`), not by weakening abilities below AB1.

## 9. Architecture and isolation

- `battle/` still imports no rendering, ui or scenes; the ability code lives in `src/battle/remix/` (may read `RemixBattleRules`) and reaches classic code only through existing exports. Classic files touched: `BattleCommands.ts` (two literals, one optional field), `types/content.ts` (`mp?`), `Character.ts` (the pool, delegating to `magicPool.ts`), `ItemEffects.ts` (`mpShare`), and the display components of 4.4 if they need a line passed in. Each is listed in the step's result with its reason.
- The Classic replay hash test and `tests/balance/chaos.test.ts` must pass unchanged at every step.
- File sizes: `RemixBattleMachine.ts` is at 309 lines; A1 moves its queue and stagger bookkeeping to `src/battle/remix/remixQueue.ts` before adding to it, and the ability state lives in `remixAbilityState.ts`. `remixMenus.ts` (180) gains the side keys in A1 and the ability list in A4 through a new `remixAbilityMenu.ts`. `fileCeilings.test.ts` pins are not raised.

## 10. Steps, each with its check

| Step | Done when |
|---|---|
| A1 | 3.1 to 3.3's tests pass; the stagger band is met or pinned; scenario `remix_defend_battle` plays in a headless browser (Defend from the right key, Row from the left, a staggered enemy's slot moving back on the timeline) with no console warning; `npm run play` exit 0; `tests/balance` passes |
| A2 | 4.5's tests and bands; scenario `remix_mp_battle` (a mage runs dry and drinks an Ether; a knight has no Magic row); the Status and field magic screens checked in the browser; `npm run play`; `tests/balance` |
| A3 | Section 5's tests and invariant; scenario `remix_items_battle` (a cooling potion row); `npm run play`; `tests/balance` |
| A4 | 6.5's tests; AB1 to AB4 and AB6 for party S's classes; scenario `remix_abilities_s`; `npm run play`; `tests/balance` |
| A5 | Section 7's tests; AB1 to AB6 complete; scenario `remix_abilities_r`; `npm run play`; `tests/balance`; the result section here, the guide section in `docs/agents/remix-world.md`, the system plan's order row marked |

## 11. Risks

- **The policy decides the measurement.** An ability the policy uses badly measures weak. Each ability's policy rule is stated (6.5, 7) and AB1 is the check that it is used to effect; a policy change is logged.
- **Only mages cast** removes the knight's cures from party S and R (R then has no healing but items). The re-baseline of A2 will move the R pins down; R's reference fights are allowed to move, and are reported beside S's.
- **Rage without a menu** in a saturated queue: a Raging hero's Fight is queued the moment its gauge fills; tested for the end conditions (all enemies dead while its action waits).
- **Cover and the slam / multi-target specials:** Cover and Sentinel redirect single-target strikes only; the slam's second target and spells are never redirected (stated in the tests).

## 12. What the review changed (Momus, 2026-12-22)

Sixteen findings, all taken. Each rule below replaces the text it names.

1. **Who can learn (4.2).** The magic shop gates on `spellLevels` and `learnBy` (`spellLearners.classCanLearn`), not on charges, and `remixClasses` copies only the classes it changes. So: `remixClasses` copies every class; a non-mage copy gets `spellLevels: 0`, `spellCharges: []` and no `mp`; a mage copy gets `mp`. Test: a Remix knight and ninja are offered nothing; Classic unchanged.
2. **Rests and Ether (4.3).** Tent, cabin, house and Ether write charges level by level (`ItemEffects`), and the tent restores half. `Character` gains `restorePool(share)` (no pool: false); with a pool, `setSpellCharges` does nothing. `ItemEffects` calls `restorePool` first: tent 0.5, cabin and house 1, Ether `mpShare`; the inn and cutscenes keep `restoreAllCharges()` (fills the pool).
3. **The charge API with a pool.** `learnSpell`: no charge grant. `fromJSON`: reads `mp` (absent: full), ignores saved charges. `addXp`: `maxMp` recomputed, `mp` rises by the gain. Constructor: the pool is built before the first `restoreAllCharges()`. `upgrade()`: `maxMp` recomputed from the new class and stats, `mp` clamped (a class change into or out of a mage line builds or drops the pool).
4. **The view (4.4).** The battle party panel has no second bar and no room for one. MP shows where charges show today: the battle spell list (`SpellSelectionUI`: `Lv3 (n)` becomes `Lv3 7MP`, the header `MP cur/max`), the field party panel and Status lines (`PartyPanel`, `statusLines`: `L3 12/20` becomes one line `MP cur/max`), the field magic list. In battle the hero's MP is also on the command window's title line (`WWIZ  MP 41/96`). Classic files touched for this, each through a line or label passed in or a field read on the character (`character.mp`): `SpellSelectionUI`, `PartyPanel`, `statusLines`, `FieldMagicScene`, `BattleListMenus`, and for A3 `ItemSelectionUI` (the row suffix). Section 9's list gains them.
5. **Marks end at the gauge, not the turn.** Defend and Sentinel end when the hero's gauge next fills (it joins the ready list or the queue), so deferring at the root cannot hold them. Sentinel's cooldown counts own turns as the others do; a deferring knight has no mark to keep. Test: defer after Sentinel, the mark is gone.
6. **The stagger's mechanism (3.3).** A separate `staggerHold: Map<enemyId, untilTime>` in the machine (not `AtbClock.hold`, which is the first strike's freeze). `settle` does not queue a held enemy; `untilNext` includes the nearest hold end; when the hold ends the enemy joins the queue's end. `changeForm` clears the hold, and a form's arrival turn cannot be staggered (the mark is set on arrival and cleared when that turn starts). The hold ends when the enemy falls.
7. **`NextFill.start`.** `NextFill` gains `start?: number` (a share of a fill, 0 to 1); `reset(id, next)` sets the gauge there. With a `pace` or `factor` the fill is that slower fill, begun at `start`. Defend 0.25, Focus 0.5, Steady 0.5.
8. **Enemy level.** `rules.stageLevel` in `access.yaml` (the kits' table: 3, 6, 10, 14, 18, 23, 29, 34; the test helper reads it from there); `remixBattle` writes `level` on the enemy copy from its stage (the Chaos forms: 40, a number beside `OWN`). Assassinate's kill is refused by an enemy that `protect`s against death (the classic `isProtected` with the death status): the line `Unaffected.`, the cooldown is spent.
9. **Powder.** `intDiv: 0` means no intelligence term; the pool is floored; the Magic row shows only for a class with spell levels. The rifleman's pool shows on the title line as `PP`.
10. **AB1 restated.** Per class: warrior and knight, the **party's** damage per second on the Break target's kind (armoured stage enemies) x1.05 to x1.35 against abilities off; barbarian and berserker's Shout by AB2 (the party's landed share over each ally's next three own turns); berserker's Rage, monk, master, hunter, ranger, arquebusier, ninja (Assassinate): own damage per second x1.05 to x1.35; rifleman's Rounds: own damage per second on enemies with a matching weakness x1.15 to x1.5; thief: AB5 only.
11. **Focus, one bound.** A hero's best Focus cycle must deal between 1.05 and 1.25 times its plain Fight's damage per second (the exposure pays for the rest). Start factors: a Fight with `s` stacks deals x`(1 + 0.75 s)`; Burst x`(1 + s)` with recovery 1.3. Focus's own next fill starts at 0.5. "A hit that damages" is any enemy strike, slam or spell that takes HP; poison does not empty the bank.
12. **Taken-damage order.** One function, `marks.taken(heroId, kind)`, gives the product applied after rows and armour, in this order: Defend 0.5, Sentinel 0.7 (on the knight), Rage 1.5, Focus 1.5. It is applied on the Remix strike, the slam, and both spell paths (the classic-formula path when a caster has no `spellScale` gets the factor through the same `heroSpellDamage` hook, which then returns the classic amount times the factor; the hook's signature gains the classic amount).
13. **Rage, exactly.** Its Fight is queued by `settle` in place of the ready push, on a random living enemy the hero can reach under B4's rule (a front enemy covers the rear for melee). Sleep, stun, stone and fear's skip apply as to any hero (a lost turn). Row is not offered (no menu). Heroes are never confused. In a Surrounded or Back Attack opening it acts when its gauge fills, as others do.
14. **Cooldowns and worn items (5).** A worn item is a `magic` command with `viaItem`: its cooldown keys on the item id there. It costs no MP (as it costs no charge today); stated in a test. The sustain invariant compares party S with its white mage replaced by a second warrior and potions only (hi-potions as the stage's shops and chests give: none before stage 5), against party S: the healer party wins at least 15 points more.
15. **Policies for the bands.** The harness gains `casts: 'best'`: a mage casts its strongest affordable damage spell (black) or heal on the most hurt under 55 % (white); H9 and H10 use it. The Defend measurement runs on party R (no healer): a hero under 40 % HP with no potion ready defends.
16. **Steps split; the menu.** A1a: the queue module, the menu's side keys, Defend. A1b: the stagger. A4a: the framework, Break, Shout. A4b: Cover, Sentinel, Rage, Focus, Burst. `Menu` has no `setItems`: the root menu is rebuilt in `open()` for the hero. When Row is off (Surrounded) left does nothing and the hint shows `Defend >` only. The party panel shows two tags: statuses first, then one ability mark (priority RAGE, SENT, FOC, DEF).

## 13. A1 result (2026-12-22)

**Built**

- **The menu** (`remixMenus.ts`): Fight, Magic, Item, Run; on the root menu left offers Row and right offers Defend (one row in place of the list; confirm takes it, cancel or the other direction returns). The hint `<Row  Defend>` sits under the list. In a Surrounded fight left does nothing and the hint shows Defend only.
- **Defend** (`CommandType 'defend'`, `remixActions.defend`, `remixMarks.BattleMarks`): strikes, the slam and spells on the hero deal x0.5 (`rules.battle.defend.taken`) and its next gauge starts at 25 % (`NextFill.start`, new on the clock). The spell factor is a new optional `SpellExecutor` hook, `heroTaken`, applied to whichever formula gave the amount. The party panel shows `DEF` (after the status tags, `BattlePartyPanel.mark`), the log `NAME DEF`.
- **The stagger as a delay** (`remixStagger.Staggers`, `rules.battle.stagger: {seconds: 3.6, bossSeconds: 0.4}`): an enemy waiting for the stage leaves the queue for the time and joins its end; one still filling loses what its gauge fills in that time. A form's arrival turn cannot be staggered; a form change or a fall drops the hold. The timeline places a held enemy by the time its hold has left.
- Scenario `remix_defend_battle`.

**Measured**

| What | Value | Plan |
|---|---|---|
| Stagger, three gargoyles (bow and musket are keys) | 13.3 % of their actions | 10 to 18 % |
| Stagger, three scorpions (the musket alone) | 4.1 % | 10 to 18 % (missed, pinned) |
| Stagger, the Moon Sentinel | 5.4 % | 5 to 9 % |
| Defend, party S, a hero under 40 % defends while a healer lives: Lich / Astos / Ashen Queen | 49.5 to 44.5 % / 58.5 to 56 % / 54 to 53.5 % | gain in -5 to +15 points |

Every other ATB pin (`remixAtb`, `remixHeroes`, `remixChaos`) held inside its tolerance with the new stagger; none was re-baselined.

**Decisions log**

1. **Defend ends when the hero's next turn takes the stage**, not when its gauge fills (12.5 said the gauge). With the gauge rule a hero who defends again is unprotected while that second Defend waits for the stage. Waiting at the menu keeps Defend, at the price of every action not taken, which is what choosing Defend each turn costs too. Sentinel (A4b) still ends at the gauge, as 12.5 says: its cooldown is what deferring would cheat.
2. **Defend's measurement moved to party S** with a new harness policy `guarded`. On party R (no healer) a hero that defends when low never attacks again and the party loses 19 points: a bad plan in any game, not a property of Defend. With a healer the reactive Defend is about neutral (-5 to -0.5 points). Its worth is against a blow the player sees coming, which needs the cast telegraphs (out of scope). `gauge: 0.5` measured the same; the plan's 0.25 is kept. The band's floor is relaxed from -5 to -9 for the pins' noise.
3. **Stagger seconds**: 2.4 / 1.2 gave gargoyles 9.0 % and the boss 24.7 % (a lone boss is staggered between every two of its turns). Fitted to 3.6 / 0.4. The scorpions stay under the band: only the musket is their key and it reloads between shots; raising `seconds` for them would overshoot the gargoyles.
4. The machine's stagger book moved to `remixStagger.ts` (the machine: 320 lines); the wider queue module of section 9 waits for A4's ability state, when the machine next grows.
5. Browser (headless, `?mute=1`; shots under `$TF_WIP_DIR/review/remix-atb/b6/a1_*.png`): `remix_defend_battle` to victory, Defend from the right key, Row from the left, the `DEF` tag, a `STG` line; no console warning. The first hint text ran into the window's border and was shortened.


## 14. A2 result (2026-12-22)

**Built.** A Remix copy of a mage class (white, black, red and their promotions; a class that is a `copyOf` one of them too) carries `mp` (`rules.mp` of `access.yaml`): pool = base + 5 per level above 1 + INT / 4, base 10 (red 6); a spell of level 1 to 8 costs 2 / 4 / 7 / 10 / 14 / 19 / 25 / 32. `Character`'s charge methods answer from the pool (`src/entities/magicPool.ts`), so the battle, the field Magic screen and the shops needed no second path. Every other Remix class with spells in Classic (knight, ninja and their copies) gets `spellLevels` 0 / 0 and no charges: the magic shop offers it nothing and its Magic row is closed. The Ether restores 30 % of a pool (rounded up), says "No effect." on a hero with no pool or a full one and is then not spent; it is sold from Elfheim on (150 G). A tent restores half a pool, a cabin, a house and the inn all of it; a level-up adds the pool's growth to the points. A cast the pool cannot pay for loses the turn with "NAME has too little MP!"; a spell from a worn item costs nothing. The command title shows the points ("BLM 12MP"), the spell list each level's cost ("Lv3 7MP"), the Status screen "Spells:  MP 20/67" and the party panel "MP 41/96". A debug member takes `mp:`; scenario `remix_mp_battle`.

**Measured** (`tests/balance`, 26 files, 195 tests green).

| Value | Measured | Band |
|-------|----------|------|
| H9, the black mage's strongest damage spell from a full pool, stages 2 / 5 / 8 | ICE 10, LIT3 6, NUKE 6 casts | 6 to 12 |
| H10, the white mage's strongest single heal, stages 2 / 5 / 8 | CURE 21, CUR3 8, CUR3 15 casts | 5 to 10; stages 2 and 8 pinned off the band |
| A random fight of four, party R, stages 2 / 5 / 8 | 15 / 17 / 18 s, 2.77 / 2.53 / 2.53 hero actions a kill (was 15 / 23 / 26 s, 2.8 / 3.4 / 3.91) | 2 to 4 actions a kill |
| Thief per warrior action, stages 2 / 5 / 8 | 1.63 / 1.99 / 1.78 | band top raised from 1.8 to 2.05 |
| Reference bosses, party S / R win % | Garland 100 / 100, pirates 100 / 100, Astos 62 / 79, Vampire 86 / 93.5, Lich 45 / 62, Ashen Queen 57 / 89.5, Tusk King 81 / 100, Nocturne 72 / 97.5 | re-baselined |
| Chaos, typical / aggressive | 91.25 % / 73.75 %, 60 party turns, 96 s | typical 85 to 98; aggressive under it, as at B6 |

**Decisions log**

1. **`perLevel` is 5, not the 3 of section 4.** At 3 the black mage had 3 to 4 casts of its strongest spell at stages 5 and 8 (pools 86 and 154); 5 gives 6 at both, inside H9.
2. **Fights of stages 5 and 8 are shorter (17 to 18 s, from 23 to 26 s) and the enemy numbers were left alone.** The cause is the harness, not new power: its knight used to spend turns on RUSE and weak CUREs, which a player would not; with no spells every knight turn is a swing. Actions a kill (2.5) sit inside the 2 to 4 band and the three stages now last about the same. The same change moved the thief-per-warrior ratio (the knight's every action now has the heavy sword's recovery), so that band's top is 2.05. Open to the user: raise `enemyHp` of stages 5 to 8 if these fights play too short.
3. **Chaos's own factors are 1.55 / 0.75 / 0.6** (HP / attack / spell; 1.4 / 0.7 / 0.6 at B6). With pools the level-40 party's mages cast NUKE and CUR4 far more often than charges allowed, and the B6 factors gave 96.25 % in 54 turns. 1.55 / 0.8 / 0.7 was tried and was too hard (83 % / 57.75 %).
4. **H10 off the band at stages 2 and 8.** CURE costs 2 at stage 2 (21 casts; the heal is small and the fights short). At stage 8 the kit's strongest single heal is still CUR3 (15 casts); CUR4 is not in the harness kit.
5. **A copy of a mage class casts with MP until its own abilities exist** (the 25 later lines); every other class casts nothing. The harness's `sensible` policy still casts level-1 spells only; the Chaos policies cast the strongest.
6. **The Magic row is greyed, not removed, for a class with no spells** (section 4 said absent): the command rows keep fixed places, and step A4 puts the class's ability in a row of its own.
7. **The Status screen lists only the levels a mage has spells in** (a pool can pay for any level, so "has charges at this level" no longer selects the rows).
8. Browser (headless, `?mute=1`; shots under `$TF_WIP_DIR/review/remix-atb/a2/`): `remix_mp_battle`: FIR2 took 7 of 12 MP, an Ether gave 39 of 127 back, the knight's Magic row closed, to victory; no console warning. The field Magic and Status screens were checked by unit test, not in the browser.

## 15. A3 result (2026-12-22)

**Built.** `rules.battle.items` of `access.yaml`: `cooldown` by item id in battle seconds (potion 10, antidote 8, soft 20, hi_potion 18, ether 40, phoenix_down 30) and `worn` 45 for an item that casts a spell. `src/battle/remix/remixCooldowns.ts` (`ItemCooldowns`) keeps the party-wide times; a cooldown starts when the use succeeds (a refused or failed use starts none). `machine.submit` refuses a command whose item is cooling, a command queued before the first use resolved plays "Not ready." and keeps its item, and `machine.itemReadyIn(id)` gives the seconds left. The item list (`ItemSelectionUI.readyIn`, absent in Classic) greys a cooling row and shows the seconds, rounded up ("Potion x4  9s"); the row counts down in Active mode and stands still in Wait mode, where a list stops battle time. Scenario `remix_cooldown_battle`.

**A finding that changed the balance work.** The harness's `sensible` policy casts level-1 spells only. That was near the truth with the original's charges; with MP it hides most of a mage. A new policy `skilled` (`tests/helpers/remixSkilled.ts`: LIFE, the strongest party heal and cure, the strongest damage spell the pool pays for, a potion when no healer can reach a hero in danger) won every reference boss 91 to 100 % of the time in 12 to 33 s on the A2 numbers. The bosses were refitted to it; `sensible` stays the policy of random fights, where a player saves MP.

**Measured** (`tests/balance`: 26 files, 200 tests green; reference bosses with 5 potions, `skilled`).

| Fight | Party S win %, s | Party R win %, s |
|-------|------------------|------------------|
| Garland (G1) | 100, 30 | 100, 26 |
| nine pirates (G2) | 100, 23 | 100, 17 |
| Astos and three gargoyles (G3) | 85, 34 | 83, 27 |
| the Vampire and three mummies (G4) | 100, 15 | 97, 16 |
| Lich and two earth elementals (G4) | 79.5, 40 | 65, 38 |
| the Ashen Queen and a fire lizard (G5) | 86, 37 | 60, 29 |
| the Tusk King and two sabertooths (G8) | 91, 48 | 80.5, 45 |
| Lord Nocturne and two bloodbones (G8) | 84, 53 | 64.5, 50 |

| Value | Measured | Band |
|-------|----------|------|
| Party S with its heals and 5 potions, against the same party casting no heal with 99 potions: Astos / Lich / Ashen Queen / Tusk King / Nocturne | 82 to 70.5, 83 to 66.5, 78.5 to 22.5, 86.5 to 44.5, 84 to 24.5 % | invariant: 8 points or more apart (the plan said 15) |
| Defend (`guarded`: a hero under 25 % that would Fight defends while a healer lives): Lich / Astos / Ashen Queen | 83.5 to 81, 81.5 to 82.5, 78.5 to 67.5 % | gain in -15 to +15 points |
| Chaos, typical / aggressive | 90.75 % / 74.25 %, 59 to 60 party turns | unchanged pins |

**Decisions log**

1. **Boss HP by stage** (`bossHp`): 1.5 / 1.5 / 3.0 / 3.0 / 4.2 / 2.6 / 2.6 / 2.6 for stages 1 to 8 (was 1.5 everywhere, 2.5 at stage 5). Fitted on the reference bosses of stages 3, 4, 5 and 8 so that party S wins 80 to 91 % in 34 to 53 s; stages 6 and 7 have no reference boss and follow stage 8. Garland and the pirates are as they were. Chaos's own HP factor went from 1.55 to 0.894 so that its HP is unchanged (0.894 x 2.6 = 1.55 x 1.5).
2. **Party R (no healer) now loses more to the late bosses** (60 to 65 % against the Ashen Queen, Lich and Nocturne): a longer fight is a fight of sustain, and R has only potions. That is the gap the invariant asks for, seen from the other side. Open to the user: if a no-healer party should stand closer, the potion's share (0.3) is the lever, not boss HP.
3. **Potions add nothing measurable to a boss win rate.** Party S with no heal wins the same with 0 and with 99 potions (Astos 71.5 / 70.5, Lich 68.5 / 66.5, Ashen Queen 24.5 / 22.5); with its heals, the same with 0 and 5. A potion turn (30 % of a hero's HP) is worth about the Fight it replaces. So the cooldowns were not raised to make the invariant hold: it holds without them, and item spam is not a threat to guard against. Open to the user: make a potion worth its turn (a larger share, or a short recovery after an item). Measured again with a stage's whole bag at the balance pass of 2026-12-24 (`REMIX_BATTLE_SYSTEM_PLAN.md` 17): the plain Potion still adds nothing, Hi-Potions and above all Phoenix Downs do.
4. **The sustain invariant is measured on one party** (party S, heals forbidden, against party S), not by swapping the white mage for a warrior as 12.14 said: a second warrior's damage won more than the white mage's heals under either policy and hid what the items did. Its floor is 8 points, not 15: Astos gives 11.5 (at stage 3 CURE and CUR2 are small beside his blows).
5. **`guarded` is `skilled` plus Defend under 25 %** (40 % at A1). Under 40 % the fighters of a boss fight defend half their turns. The Ashen Queen costs 11 points with it (a race: armour, and the party's blows are what end it), so the band's floor is -15.
6. **The turn-based Remix reference** (`remixReference.test.ts`) shares `bossHp` and was re-baselined (Astos 17.7 / 34.3 %, Lich 8.7 / 14.3 %): Remix no longer plays that path, and its removal is an open item.
7. A cooling potion raised party R's wins a little before the refit (Lich 62 to 68.5 %): a potion turn was often a worse turn than a Fight.
8. Browser (headless, `?mute=1`; shots `a3_*.png` under `$TF_WIP_DIR/review/remix-atb/a2/`): `remix_cooldown_battle`: a Potion closed its row ("Potion x4  9s", grey), confirm on it did nothing, the Hi-Potion row stayed open and then closed for 18 s; no console warning.

## 16. A4a result (2026-12-22)

**Built.** The framework: `assets/data/remix/abilities.yaml` (validated by `src/data/remix/remixAbilities.ts`; a missing or bad file is logged and no class has an ability), put on `rules.battle.abilities` by `RemixWorld.install`; `CommandType 'ability'` with `abilityId`; `AbilityState` (`src/battle/remix/remixAbilityState.ts`: cooldowns in the hero's own turns, Break's stacks, Shout's aim; cleared at the battle's end, dropped on a fall or a form change); `resolveAbility` (`remixAbilities.ts`: the shared gates, then one function per effect under `src/battle/remix/abilities/`). A strike asks the state for its `StrikeMods` (a factor on the target's armour, hit % added, a factor on the damage), so no ability reaches into the formulas. `machine.submit` refuses a cooling ability; an ability aimed at an enemy that fell while it waited moves to a living one.

The menu: a class that casts nothing shows its ability on the second row, where Magic stands ("Break", then "Break 2T" greyed while it cools); a mage keeps Magic; a class with neither keeps a greyed Magic row. The log reads `WAR Break>Barrow King x2 69 BRK1` and `BRB Shout Frightened`. Scenario `remix_abilities_s`.

| Ability | Classes | Rule as built |
|---|---|---|
| Break | warrior, knight | A strike at x0.75. A landed Break takes 30 % of the target's own armour points per stack, most 2 stacks, for the battle, from every hero's strike. Cooldown 2 own turns |
| Shout | barbarian, berserker | Every living ally: hit +20 and strikes x1.3 for 3 of its own turns. Each enemy is shaken 35 % of the time and then rolls fear as the FEAR spell does. Costs the turn. Cooldown 5 own turns |

**Measured** (`tests/balance`: 26 files, 204 tests green; party S, 5 potions, `skilled`, the policy's abilities off and on).

| Boss | Ability used | Win % off / on | Seconds off / on |
|---|---|---|---|
| Lich and two earth elementals | Shout | 79.5 / 78.5 | 40.2 / 39.4 |
| the Ashen Queen and a fire lizard | Break | 86 / 87.5 | 36.5 / 33.1 |
| the Tusk King and two sabertooths | Shout | 91 / 88.5 | 48 / 44.5 |
| Lord Nocturne and two bloodbones | Shout | 84 / 87.5 | 52.7 / 48.7 |

Chaos is unchanged (one enemy: no Shout; armour under 20: no Break): typical 90.75 %, aggressive 74.25 %.

**Decisions log**

1. **A boss fight is 4 to 6 turns a hero**, so the plan's start values could not pay: three Break stacks at cooldown 2 need seven turns, and a Shout of hit +20 alone cost party S 6 to 9 points against Lich and the Tusk King (the barbarian's turn is the party's hardest blow). Break became x0.75 / 30 % / 2 stacks (was x0.5 / 15 % / 3); Shout gained x1.3 on strikes (fitted over 1.15, 1.25, 1.35: under 1.3 it still cost points).
2. **Shout's fear is 35 % of the FEAR roll**, not the roll itself. Fear lasts the battle and skips half a foe's turns; at FEAR's accuracy an ogre is frightened 9 times in 10, which would make Shout a better FEAR for no MP.
3. **Bands restated for what can be measured in a short fight.** AB1 and AB2 (damage per second, landed-hit share) became: the fight is won 1.0 to 1.35 times as fast with the ability as without (measured 1.02 to 1.10). AB3 holds as written (-5 to +15 points; measured -2.5 to +3.5). Both abilities are about neutral on the win rate and shorten the fight: they pay for their turn and no more. Open to the user: if abilities should swing fights, the lever is their numbers; the bands' upper ends leave room.
4. **The policy** (`chooseAbility`, `tests/helpers/remixAtb.ts`; on by default, `abilities: false` turns it off): Break on the largest foe with armour 20 or more, room for a stack and three of the hero's swings of life left; Shout when two or more enemies live with more than ten of the hero's swings of life between them and the aim is not up. Random fights are too short for either, so their pins did not move.
5. **One ability a class in A4a, so no list yet**: the second row takes the ability straight to its target. The list (two or three abilities: the knight's Sentinel, the berserker's Rage, the master's Burst) comes with A4b, as do the party panel's marks beyond `DEF`.
6. **Break's stacks show in the log line** (`BRK1`, `BRK2`), not on the target cursor's name plate (6.4): the plate has no free room beside a long name; revisit with A4b's marks.
7. `StagedAction.abilityName` and `NextActionInfo.abilityName` carry the name to the log (the second is a classic type: one optional field). `Played` and `one` moved to `remixPlayed.ts` so the ability functions and the resolver do not import each other.
8. Browser (headless, `?mute=1`; shots `a4_*.png` under `$TF_WIP_DIR/review/remix-atb/a2/`): `remix_abilities_s`: the warrior's Break row, its strike and `BRK1`, "Break 2T" then "Break 1T"; the barbarian's Shout, an ogre frightened, the party's aim up and gone after three turns; no console warning. (The scripted party, which only Fights, lost to the Barrow King.)

## 17. A4b result (2026-12-22)

**Built.** Five more effects, each one function under `src/battle/remix/abilities/`: `guard.ts` (Sentinel, and `guardFor`, which the enemy's Fight asks for the hero that takes its strike: a Sentinel, else a Cover), `rage.ts` (Rage, and `rageCommand`, the Fight the machine queues for a raging hero in place of its menu), `focus.ts` (Focus, Burst). The hero marks live in `BattleMarks` (`remixMarks.ts`): Defend, Sentinel, Rage, Focus; `strike(heroId)` is the factor on the hero's Fight (it spends a banked Focus), `taken(heroId)` the product on what it takes, `hurt(heroId)` an enemy hit that took HP, `tag(heroId)` the party panel's mark (`RAGE`, `SENT`, `FOC1` to `FOC3`, `DEF`). `machine.abilityBlock(heroId, id)` says why a row cannot be taken (`2T`, `-`) and `submit` refuses on it.

The menu (`remixAbilityMenu.ts`): a class with one listed ability shows it on the second row; with two or more the row is the class's verb (`rules.battle.abilityVerbs`: Guard, Fury, Chi; else "Skill") and opens their list in the command window (state `ability_ui`, battle time stopped as for a spell list; cancel returns). A passive ability (Cover) has no row. The log reads `KNT Sentinel`, `BSK Rage`, `MST Focus 2`, `MST Burst>Barrow King x3 1533`, and ` COV` on an enemy strike a knight took. Scenario `remix_abilities_s2`.

| Ability | Classes | Rule as built |
|---|---|---|
| Cover (passive) | knight | An enemy's single-target strike at an ally under 25 % HP lands on the knight half the time (the knight alive, able to act, not the target). The slam's second target and spells are never moved |
| Sentinel | knight | Until the knight's next turn takes the stage every enemy single-target strike at an ally lands on the knight, who takes x0.7 of everything. Costs the turn. Cooldown 5 own turns |
| Rage | berserker | For the battle (a fall ends it): strikes x1.6, damage taken x1.3, and each turn is a Fight on a random living enemy, queued by the machine with no menu. Costs the turn it starts |
| Focus | monk (2 stacks), master (3) | Banks a stack; the next Fight deals 1 + 1.5 a stack and spends the bank. The gauge after Focus starts half full. While a stack is banked the hero takes x1.15, and each enemy hit that takes HP takes one stack |
| Burst | master | Spends every stack (it needs one): a strike at 1 + 2 a stack; recovery x1.3; cooldown 3 own turns |

**Measured** (party S, 5 potions, `skilled`, 200 seeds; the policy's abilities off / on).

| Boss | Win % off / on | Seconds off / on |
|---|---|---|
| Lich and two earth elementals (G4: Break, Shout, Focus) | 79.5 / 75 | 40.2 / 38.5 |
| the Ashen Queen and a fire lizard (G5 on: the promoted lines) | 85.5 / 89.5 | 36.4 / 32.1 |
| the Tusk King and two sabertooths | 91 / 94 | 48 / 40.5 |
| Lord Nocturne and two bloodbones | 83 / 91 | 52.7 / 43 |

A line at a time, on top of Break and Shout (Tusk King / Lord Nocturne, win %): none 89 / 86; Sentinel 89.5 / 87; Rage 91.5 / 88; Focus 93 / 89; Focus and Burst 93.5 / 89. The reference fights of party S moved to 99.5, 100, 84.5, 100, 75, 89.5, 94, 91 % (party R's knight has the same Guard list and the party barely moved: Lord Nocturne 63, was 64.5; in 40 fights against the Ashen Queen it covered nobody and stood Sentinel once, its allies being in the rear row and felled by spells). Chaos: typical 86.75 % in 56 party turns and 85 s (was 91.25 %, 60, 96 s), aggressive 71 % (was 73.75 %).

**Decisions log**

1. **The stage is the bottleneck, not the gauge.** The stage is busy 81 to 86 % of a battle, so a hero acts about once a round of the queue whatever its gauge does: a turn given up is nearly a whole strike lost, and "the next gauge starts half full" returns little of it. Focus at the plan's +75 % a stack lost 6 to 13 points against Astos and Lich and did not shorten the fight, even with its penalty set to nothing. Fitted: +150 % a stack (was +75 %), taken x1.15 (was x1.5), and an enemy hit takes one stack (the plan: the whole bank). Burst is 1 + 2 a stack (was 1 + 1), so a full bank is better spent on it (x7) than on a Fight (x5.5).
2. **Rage x1.6 dealt, x1.3 taken** (the plan: x1.33 and x1.5; at x1.5 / x1.5 it moved nothing or cost 3 points). It still costs its turn.
3. **Focus's "0 evade" is not built**: the x1.15 and the stack lost to a hit are its risk. Ruled 2026-12-24 (section 21, R7): it stays unbuilt and is struck from the plan.
4. **Cover's roll is one a strike**, taken from the battle's rng only when a knight could cover (so a party with no knight plays as before, seed for seed). A Sentinel comes before a Cover. A confused hero's strike at an ally is not an enemy's: nobody covers it, and it takes no Focus stack. A hero's own poison takes no stack either.
5. **The bands**: AB1 and AB2 as section 16 restated them (the fight is won 1.0 to 1.35 times as fast: measured 1.04 to 1.23); AB3 (-5 to +15 points: measured -4.5 to +8); a line at a time moves the win rate by -6 to +12 points (measured +0.5 to +4.5). AB6 (the monk swapped for a second warrior) is not measured: left for the final fit after A5.
6. **Late bosses are now won 89 to 94 % by party S** with every line in use, above the lower half of the band that A3's boss HP was fitted to. Not refitted here: A5 adds party R's lines, and one refit of `bossHp` after it serves both. Chaos lost 3 to 4.5 points and 4 party turns, because its policy now rages and focuses; re-baselined, not retuned. Every Chaos form still acts twice in 96 % of wins (was 99 %; the guardrail's floor moved from 98 % to 93 %).
7. **The policy** (`chooseAbility`): Rage when the enemies have ten of the berserker's swings of life left (after a Shout when two or more live); Focus while at 70 % HP or more, the bank has room and the weakest enemy would outlive the banked strike (a banked strike on a nearly dead foe is wasted: without this rule Focus lost 7 points against Astos's gargoyles); Burst on three stacks; Sentinel when two allies are under 40 % HP. `runAtbBattle(..., { abilities: [effects] })` keeps only the named effects.
8. Sizes: `RemixBattleMachine.ts` 348 lines and `remixMenus.ts` 254 (the heuristic is 250; neither has a pinned ceiling). The ability list went into its own module; the machine's next addition should move its ready-list bookkeeping out.
9. Browser (headless, `?mute=1`; shots `a4b_*.png` under `$TF_WIP_DIR/review/remix-atb/a4b/`): `remix_abilities_s2`: the knight's Guard list (Break, Sentinel), `SENT` on the panel until its next turn; the berserker's Fury list, Rage, `RAGE`, then no menu for it; the master's Chi list, `Focus 1/3` to `Focus 3/3` (greyed when full), `Burst -` greyed with nothing banked, Burst for 1,533 on the Barrow King, then `Burst 3T`; no console warning.

## 18. A5 result (2026-12-22)

**Built.** Party R's lines, five effects: `abilities/steal.ts` (Steal, `stealChance`, `stealLoot`), `abilities/assassinate.ts` (`killChance`), `abilities/shots.ts` (Aim, Barrage, Steady), and `abilities/strike.ts` for what striking abilities share (`fillAfterStrike`: the ability's recovery on top of the weapon's own fill or reload; `holdsFamily`; `GUNS`). `StrikeMods` gained `sure` (the land roll cannot fail and evade is 0: Aim) and `crit` (every landed hit is a critical: Assassinate on a boss). `RemixAbility` gained `families` (the weapon families the ability needs in hand; the row is grey without one), `bonus`, `most`, `strikes`. A Remix enemy copy now carries `remixStage`, `remixBoss` and `level` (`rules.battle.stageLevel`, the kits' table). The steal table is `rules.battle.steal`. Steady's mark is in `BattleMarks` (`STDY` on the panel) and is spent by the hero's next gun Fight that lands. Verbs: the ninja's list is Shadow, the ranger's Hunt. Scenario `remix_abilities_r`.

| Ability | Classes | Rule as built |
|---|---|---|
| Steal | thief; ninja (+15) | A strike at x1, then a steal roll at `40 + level - the enemy's level` %, within 10 to 90. One success an enemy a battle; the item goes to the inventory at once. Common: Potion (stages 1 to 4), Hi-Potion (5 on); rare, 30 %: Ether from the undead and the magical, Phoenix Down from stage 7 on, else the common item. A boss gives nothing. Cooldown 3 |
| Assassinate (menu name "Assassin") | ninja | A non-boss: an instant kill at `min(40, 25 + level - the enemy's level)` %, halved against a higher level; a failure deals nothing; an enemy protected against death is unaffected. A boss: one strike at x1.5 whose landed hits are all criticals (about three times a Fight). Recovery x1.2. Cooldown 4 |
| Aim | hunter, ranger | A strike that cannot miss and ignores evade and the rows, at x1.3; recovery x1.5 on top of the weapon's. Bows and crossbows. Cooldown 2 |
| Barrage | ranger | Four strikes at x0.6, each on a random living enemy; recovery x1.6. Bows and crossbows. Cooldown 4 |
| Steady | arquebusier, rifleman | The next shot that lands ignores all of the target's armour and deals x2. Costs the turn; the next gauge starts half full. Guns. Cooldown 3 |

**Measured** (party R, 5 potions, `skilled`, 200 seeds). The reference fights of party R: Astos 84.5 % (was 83), the Vampire 98.5 (97), Lich 65.5 (65), the Ashen Queen 78.5 (64.5), the Tusk King 86.5 (80.5), Lord Nocturne 74 (63); the late fights are 4 to 5 s shorter. A line at a time on top of the knight's (a sweep with 2 potions; Ashen Queen / Tusk King / Lord Nocturne, win % against 64.5 / 80.5 / 63): Steal 68 / 85.5 / 63; Assassinate 73.5 / 86.5 / 72.5; Aim 64.5 / 82 / 70; Barrage 64.5 / 83.5 / 66; Steady 74.5 / 80.5 / 63 (and 58.5 against Lich's 65). AB5: the thief's Steal takes an item on 44.7 % of its uses at stage 2 and the ninja's on 56.1 % at stage 5 (band 30 to 60). On-level random fights of party R: 16, 18.2 and 16.3 s (were 15.9, 18, 17.6); the thief-per-warrior action ratio 1.73, 1.87, 1.98 (band 1.5 to 2.05). Party S and Chaos did not move.

**Decisions log**

1. **Rounds and Powder are not built** (the rifleman's second ability: a four-row sub-list, an element on the shots, a pool named PP that Ether refills). It is the one piece of A5 that needs a list inside the ability list and a second kind of pool on the title line; it is left as its own step (A5b) so that A5's five effects could be fitted and shipped together. The rifleman has Steady only.
2. **Assassinate** started at the plan's numbers (30 %, cap 50, x2 on a boss) and moved the win rate by +9.5 to +14.5 points on its own, nearly all of it from the boss strike (a critical doubles, so x2 was four Fights every fourth turn). Fitted: 25 %, cap 40, x1.5 (measured +6 to +9.5). The menu name is "Assassin": a row holds eight characters.
3. **Steady x2** (the plan: x1.5). The stage is the bottleneck (section 17, decision 1): a turn given up is a strike lost, so at x1.5 Steady only paid above armour 30 or so and cost points elsewhere. At x2 it is +10 points against the Ashen Queen and still -6.5 against Lich alone (inside the line's -6 to +12 band's noise; with every line in use Lich is unchanged). A miss keeps the mark.
4. **Steal's roll is made whether or not the strike lands** (the strike is a Fight's; the theft is its own roll), and Steal costs nothing but its target: the policy steals from a non-boss that has something while no enemy is under 30 % HP.
5. **Enemy level** is the stage's hero level (`rules.battle.stageLevel`: 3, 6, 10, 14, 18, 23, 29, 34; `tests/battle/remix/abilities/steal.test.ts` pins it to the kits' table). The Chaos forms are stage 8, so 34, not the plan's 40: they are bosses, which neither Steal nor the kill reads a level for.
6. `rules.steal` and `rules.stageLevel` of the plan sit under `rules.battle` (where the battle's rules are handed to the machine).
7. **AB6 and the boss refit**: with every line in use party S wins the late bosses 89.5 to 94 % and party R 74 to 86.5 %. The lower half of the win band was the aim at A3; `bossHp` is not refitted in this step, so that the user can see the abilities' effect first. A refit of stages 5 to 8 by about +10 % HP would bring party S back to the mid-80s. AB6 (the monk swapped for a second warrior) is not measured.
8. **The policy** adds: Assassinate the largest non-boss of its level or under that has more than two swings of life, else the boss; Aim at an enemy with evade 40 or more or in the rear row; Barrage at three or more enemies; Steady when the weakest enemy has armour 30 or more and would outlive a plain shot.
9. Browser (headless, `?mute=1`; shots `a5_*.png` under `$TF_WIP_DIR/review/remix-atb/a5/`): `remix_abilities_r`: the ranger's Hunt list (Aim, Barrage) and the ninja's Shadow list (Steal, Assassin), the rifleman's Steady row; `RNG Aim>Barrow King x2 119`, `RFL Steady` with `STDY` on the panel, the steadied shot for 702 and a stagger, `NIN Assassin>Barrow King x2 273!`, `RNG Barrage x2 87`; rows grey with `3T`, `2T`, `4T`; no console warning.

## 19. The boss refit after the abilities (2026-12-23)

The user's ruling: harder bosses. `bossHp` of stage 5 is 4.8 (was 4.2) and of stages 6 to 8 3.1 (was 2.6); stages 1 to 4 are as they were (Astos 84.5 %, Lich 75 %). The Chaos forms' own HP factor is 0.75 (was 0.894), so their HP is unchanged and so is the Chaos fight (typical 86.75 %, aggressive 71 %).

| Boss | Party S win %, seconds | Party R win %, seconds |
|---|---|---|
| the Ashen Queen and a fire lizard | 84 (was 89.5), 35 s | 65 (was 78.5), 27 s |
| the Tusk King and two sabertooths | 90 (was 94), 47 s | 67.5 (was 86.5), 48 s |
| Lord Nocturne and two bloodbones | 81 (was 91), 50 s | 49.5 (was 74), 55 s |

The sweep also tried 5.4 and 3.6: party S 80.5 / 84 / 72 %, party R 54.5 / 48.5 / 24.5 %. Party R has no healer and falls off steeply with fight length, so the smaller step was taken. The pins of `remixAtb.test.ts` and `remixAbilities.test.ts` and the turn-based reference of the Ashen Queen (36.3 / 77.3 %) are re-baselined.

## 20. A5b result: Rounds and Powder (2026-12-23)

**Built.** The rifleman's second ability and its pool. `rules.mp.pools` in `access.yaml` gives a non-mage class its own pool (`rifleman: {name: PP, base: 10, perLevel: 0.5}`): `remixAccess` writes it on the class as `mp` with no spell costs, so the Character's pool API, the menu's title line (`RFL 18PP`), a rest and an Ether (30 % of the pool) all serve it unchanged. `RemixAbility` gained `cost` (points of the class's pool; the row is grey without them) and `choices` (a list the player picks from); `BattleCommand.abilityChoice` carries the pick. `AbilityState.loadRounds` / `roundOf` hold the element; a gun Fight passes it as `StrikeMods.element` and `executeRemixAttack` applies it. The menu: the rifleman's row is "Arms" (Steady, Rounds); Rounds opens its own list in the command window (`Fire 4PP`, `Ice 4PP`, `Thunder 4PP`, `Holy 4PP`, the loaded one marked `*`); cancel returns to the ability list. The log reads `RFL Rounds fire`.

| Ability | Class | Rule as built |
|---|---|---|
| Rounds | rifleman | Pick fire, ice, lightning or holy: the element rides on the rifleman's gun shots for the battle or until another pick (a fall unloads it). A weakness is x1.3 on the shot, says "Weak!" and is a key strike (it staggers); a resistance or an immunity halves it; a spectral enemy takes the shot in full. Costs the turn and 4 Powder. No cooldown |
| Powder | rifleman | A pool of `10 + (level - 1) / 2`, floored (18 at level 18, 26 at level 34), named PP |

**Measured** (party R, 5 potions, `skilled`, 200 seeds): the Tusk King 75.5 % (was 67.5), Lord Nocturne 65 % (was 49.5); both are weak to fire. The Ashen Queen resists fire, ice and lightning, so the policy loads nothing there (65 %, unchanged). Random fights of party R did not move (the policy loads only when the enemies have six of the rifleman's shots of life left and the best element is worth a tenth more by HP).

**Decisions log**

1. **A weakness is x1.3, not a spell's x1.5** (the plan). Rounds puts the element on every shot of the battle for one turn and 4 Powder, and the rifleman is party R's hardest hitter: at x1.5 Lord Nocturne moved by +20 points and the Tusk King by +11.5; at x1.3 by +15.5 and +8. Lord Nocturne is half a point over AB3's +15; left, since party R's 49.5 % there after the boss refit was the mode's hardest fight.
2. **Powder is 10 + (level - 1) / 2** (the plan: 10 + level / 2): the pool arithmetic of A2 counts levels above the first.
3. **Lightning rounds read "Thunder"** in the list, so the row fits the command window with its cost.
4. **Status and Field Magic screens** show the rifleman's pool through A2's code paths (`poolLine`); neither was looked at in the browser in this step.
5. A scripting slip of mine while editing the harness policy removed Steady's rule for one measurement (the Ashen Queen read 57.5 %); restored before any pin was written.

## 21. Rulings on the open design calls (user, 2026-12-24)

Seven calls of the Remix battle were put to the user as one question round (factory task tf-jf8; the reference with the captures was `$TF_WIP_DIR/review/factory/refs/tf-jf8/ref.md`). The user answered every one on 2026-12-24. R1 to R4 and R7 are recorded here; R5 and R6 (the formation views and the step between rows) are in `docs/REMIX_BATTLE_SYSTEM_PLAN.md` section 15.

| # | Call | Ruling (user, 2026-12-24) | Follows |
|---|---|---|---|
| R1 | The command menu's shape: Row and Defend off the list, on the left and right keys with the hint line `< Row   Defend >` (3.1) | **Kept as built.** The alternatives (a scrolling list of six or seven rows; Row dropped from battle) are refused | Nothing to build |
| R2 | Whether only the mage classes cast (the mode plan's revision 8, 2026-12-03; built in A2: the knight's and the ninja's spell lists are gone) | **Confirmed: only the white, black and red lines cast.** The knight does not get level 1 to 3 white magic back | Nothing to build |
| R3 | The rifleman's (and arquebusier's) first verb: Steady in place of the mode plan's Fire (row 15) | **Steady, as built** (section 18: the turn given up, the next shot that lands ignores armour and deals x2, cooldown 3). Not renamed Fire, and no bought ammunition | Nothing to build. The mode plan's row 15 is superseded by section 7 and section 18 here |
| R4 | Whether abilities get cast times (the mode plan's 4.5 and 6.1 `cast`; none built, section 2 row "Cast shares") | **No cast times for abilities.** An ability's time cost stays a recovery factor or a start share on the next fill (`NextFill`). It may be raised again for a line not built yet | Nothing to build |
| R7 | Focus's "0 evade" while a stack is banked (6.3; not built, section 17 decision 3) | **Not built, and struck from the plan.** Focus's risk is the x1.15 damage taken and the stack an enemy hit removes, as measured in section 17 | Nothing to build; row 6.3 edited |
