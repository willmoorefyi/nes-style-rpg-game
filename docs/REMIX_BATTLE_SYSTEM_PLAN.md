# The Remix battle system: one plan for time, formulas, enemy types and position

Draft, 2026-12-21, revised after the Momus review (section 10). The user's ruling of the same day: a gun's slow reload under ATB is a main balance factor, so the formulas of `docs/REMIX_BATTLE_PLAN.md` (pass RE2) should not be tuned on the turn-based battle and then again on ATB. This document puts the battle's parts in one frame and one order. It does not restate what is written elsewhere:

| Part | Where it is specified | What this plan changes |
|---|---|---|
| ATB: gauge, Wait and Active, cast time, timeline, round concepts, bosses' tempo | `docs/REMIX_MODE_PLAN.md` 4.1 to 4.9 | Adds weapon recovery (section 2) and stagger (section 5); five heroes (4.11, built in RE1) |
| Damage formulas, weapon families, enemy types, the player's view | `docs/REMIX_BATTLE_PLAN.md` 2 to 5 | The unit of measure becomes damage per second (section 3); the carriers change (section 6) |
| Rows and openings | `REMIX_MODE_PLAN.md` 4.10 | Enemy rows and `reach` (section 4) |
| Abilities, repertoires, MP, items' cooldowns, the 62 classes | `REMIX_MODE_PLAN.md` 5 to 10 | Nothing; they come after this plan (section 8) |
| Five heroes, multipliers, weapon rules, traits, the poison cap | built (RE1) | Carried into the Remix machine |

Classic must not change. Saves need not stay loadable. Balance numbers are guardrails.

## 1. The trade-offs the system is built on

Each axis is a choice the player makes when building a party of five and when picking an action; each has a visible cue.

| Axis | One side | The other | Seen as |
|---|---|---|---|
| Armour | pierce (guns, crossbows, crushing weapons), spells | plain steel | Armour % in the bestiary, the type word |
| Ward | weapons | spells | Ward % |
| HP pool | sustained damage per second (fast weapons, strength melee) | slow, heavy single actions (guns) | the type word "beast", the HP |
| Evasion | accurate, many-hit, sure-hit spells, bows | heavy, low-hit weapons | "swift" |
| Body | enchanted strikes, spells | plain steel | "spectral" |
| Time | fast recovery (knife, claw, bow) | large hits with a long recovery (musket, crossbow, heavy) | the gauge, the timeline |
| Position | ranged weapons and spells reach the rear; the rear is safer | melee is halved from or into the rear | rows on screen |
| Tempo | hitting a weakness or a type's key staggers | off-type actions give the enemy its full pace | "Staggered!", the timeline |
| Charges | spells are strong and limited (MP in the abilities pass) | weapons are free | charges |

## 2. Time: recovery and reload

Fill times (`REMIX_MODE_PLAN.md` 4.1, `T0 = 11.5 / agility^0.45`): at level 34 a warrior 2.24 s, the thief-copy lines (thief, hunter, arquebusier) 1.22 s, a monk 1.66 s, a black mage 2.16 s; at level 5 a warrior 4.28 s, the thief lines 2.45 s. So a level-34 thief-line hero acts 1.84 times as often as a warrior before any weapon rule. Every band below is stated per second with each line's own rate; the per-action number falls out.

- **Recovery (a factor).** After Fight, the next fill takes `T0 x recovery` of the weapon's family: knife, claw, unarmed 0.85; axe, hammer, flail, great sword 1.2; every other hand weapon and the bow 1.0.
- **Reload (seconds, on the piece).** A musket, pistol or crossbow carries `reload: seconds`. After a shot the hero's next fill takes the piece's reload time, whatever the hero's agility: the reload is the gun's, not the hands'. Start values are 1.7 x the warrior's fill time at the piece's stage level for a musket (Matchlock about 7 s, Long Rifle about 3.8 s), 1.4 x for a crossbow, 1.1 x for a pistol. A better gun reloads faster as well as hitting harder.
- **Loaded at the start:** a gun user's first gauge is the normal one.
- **Rules for the edge cases.** Haste and Slow multiply the rate of a recovery or reload fill as of any fill. Stagger (section 5) takes gauge points, so it costs a reloading hero the same share of the fill. A turn lost to sleep or stun, an Item use, a cancelled cast and a revive start a normal fill (`T0`). A spell's cast time is the bar before it lands (4.5); after it the fill is normal. The timeline assumes a hero repeats its last kind of action.
- **Hit count of a gun.** The marksman rule of RE1 made a gun's hit count grow with level (1 hit at level 5, 4 at level 34), which contradicts "the damage is the gun's". Proposed: a gun's hits come from the piece's `hit` alone (open question 8); the marksman rule is then withdrawn.
- Enemy actions keep a normal fill in this plan.
- Defend is not in this plan: the command does not exist today and D-RX25 gives it its own gauge rule with the abilities.

## 3. Formulas: fitted per second and by actions to kill

The formulas, family table, pierce, spell rule and enemy types are those of `REMIX_BATTLE_PLAN.md` 2 and 3 with these changes:

- **Fit per second**, against a plain enemy at the stage's level, in the home line's hands, relative to the stage sword in a warrior's hands:

  | Piece (home line) | Per second | Per action, as it falls out at level 34 |
  |---|---|---|
  | musket (arquebusier) | 0.75 to 0.85 | about 1.35 (cycle 3.8 s against 2.24 s) |
  | crossbow | 0.8 to 0.9 | about 1.2 |
  | pistol | 0.8 to 0.9 | about 0.95 |
  | heavy, in a warrior-speed line's hands | 0.95 to 1.05 | about 1.2 |
  | bow (hunter) | 0.85 to 0.95 | about 0.5 |
  | knife (thief) | 0.9 to 1.1 | about 0.5 |
  | finesse pieces in a monk-speed line's hands | 0.9 to 1.05 | about 0.7 |

  A fast line's single action is small by design: it acts nearly twice as often. No hero's damage per second against plain is over 1.25 of the stage warrior's at stages 2, 5, 8.
- **Actions to kill.** Late non-boss enemies have at most 900 HP in Remix against a level-34 swing over 1,000, so a random fight is one action per enemy and no trade-off shows. The Remix enemy file's HP is fitted so that a plain enemy of a stage takes 2 to 3 average hero actions of that stage's party (beasts 4 to 5), and a random formation 10 to 20 seconds of clock. `rules.enemyHp` (1.5) becomes the stage table that does this. This is the largest balance change of the plan and is reported fight by fight.
- **The match-up table** carries three views: per action, per second, and seconds to kill one enemy of the type. Asserts (stage 8 unless said): musket against armoured at least 1.3 per action and at least 1.0 per second of the sword; musket against a beast at most 0.85 per second, and the beast takes the gunner at least 1.5 times as long as it takes the monk; the earlier asserts of `REMIX_BATTLE_PLAN.md` 5.2 per second.
- **Spells** are fitted per target and per cast against charges in B2; MP (the abilities pass) re-fits their cost, not their damage.
- **Heals and the heroes' side** (B5) are fitted in the same frame: enemy damage per second against healing per second and HP.

## 4. Position: rows and reach

`REMIX_MODE_PLAN.md` 4.10 for the heroes (front weight 2, rear weight 1; rear deals and takes half physical; Row command; openings). Added:

- **Enemy rows by call.** The Remix enemy file gives a `row: rear` to named enemies (archers, casters that do not brawl); every other enemy, and every boss, is front. No rule derives it: a rule on `spells` would put golems, the Death Knight and Astos behind. A formation whose members are all rear has no rear.
- **Reach.** Items carry `reach: ranged` (every bow, crossbow, musket, pistol and chakram; named thrown pieces; not a family by default). Enemies use the field that exists (`attack: ranged`, today only the dragon), extended by calls. Ranged strikes and spells ignore rows both ways.
- A melee strike from the rear on a rear enemy multiplies (x0.25), which is the stacking floor of 4.10.
- **Layout.** `EnemyLayoutAi` packs columns by size with the largest furthest from the party, and has no notion of a line. B4 adds a rear band behind the front columns; formations of nine and the huge sizes get their own fit test, and a formation that cannot show two lines is all front.
- The five-slot weights of RE1 are replaced by the row weights when rows land.

## 5. Tempo: stagger

A **single-target** action that meets the target's elemental weakness, or is the key of its type (a pierce of 0.6 or more on armoured, an enchanted strike on spectral, a strong-against strike on swift), staggers: the target's gauge falls by 25 points (bosses 12), never below 0, at most once between two of the target's own turns. All-target spells never stagger (33 enemies are weak to fire; FIR2 would stagger whole formations each cast). Not during the first-strike freeze. It does not stack with an ability's delay on the same turn (D-RX21's rule). A held gauge during an enemy cast is not moved.

Bound by construction: a non-boss enemy's actions fall by at most 20 %, a boss's by at most 10.7 %. Measured in B4: 10 to 18 % against a single type with its key in the party. Five heroes cannot lock an enemy.

**As built (B4, section 13):** 40 points (bosses 20), and the gauge may go under empty (the points are owed). Measured: 1.4 to 7.2 % of the enemies' actions, not 10 to 18 %.

## 6. Engine and carriers

- **Machine.** The Remix battle runs on its own machine under `src/battle/remix/` (D-RX3). It calls the classic resolution functions for what does not change (statuses, items, targeting, rewards) and its own for what does.
- **What is shared as it is:** `StatusTracker`, `StatusTick`, `turnTick`, `enemyHp`, `Rewards`, `EnemyAI.selectTarget`, `checkBossPhases`. **What needs an adapter** (round-shaped today): `openingRound` (`skipsEnemyTurns`, `runAlwaysSucceeds` are keyed to round 1), `bossForms` (queue, turn, arrival), `BossAI` (`turnNumber`), item reservation, `BattleAnimationController` (`round_end`), `TurnList`.
- **Scene.** A `BattleView` interface (the read-only surface the 16 view modules of `src/scenes/battle/` use: the party, the enemies, the living lists, the next action) is extracted first, as type-only edits; a thin `RemixBattleScene` then reuses the display modules, menus and one action's animation sequence. `BattleScene.ts` (553 of 594) is not grown.
- **Formulas.** In B1 the Remix machine uses the classic `PhysicalAttack` and `SpellExecutor` with RE1's field reads as they are. In B2 the hero-against-enemy formulas move to `src/battle/remix/remixDamage.ts`, called by the Remix machine. One classic file gains a field read: `CombatStats.partyAttack` (`attackStat`), because `Character.stats` and the shop read it. The classic machine's Remix field reads (`damageScale`, the weapon traits) are removed when the turn-based Remix path is removed.
- **Isolation.** `tests/data/remixIsolation.test.ts` lists `src/battle/remix/` and `src/scenes/battle/remix/` as Remix modules.

## 7. Found by the tech-debt pass (2026-12-21), verified

| Finding | What the code does | Handling |
|---|---|---|
| FAST and SLOW write an `agility` buff that nothing reads | Confirmed: in Classic the two spells have no effect (the original's FAST doubles the hit multiplier) | Remix: Haste and Slow on the gauge (4.2). Classic: a fix changes Classic battles, so only on the user's word (open question 5) |
| `peekNextAction()` can draw from the RNG | Only when the queued target is dead, and the draw is the one the action would make; the hazard is the view calling it during display updates | The Remix prediction is pure, with a test. Classic left |
| `executeResistSpell` says "Party gains" for an enemy caster | Confirmed (one caster, `vampire_lord`; the spell also does nothing for enemies); no test pins the line | Text fixed in B0; the missing effect is noted for the Classic fidelity list |
| `BattleTrigger` passes `Math.random` to `openingFor` | True, and nothing else there is injected either; `Game` has no RNG source and the harness does not use the trigger | B0: an optional `rng` parameter defaulting to `Math.random` (as `dropRng`), outcome-neutral for Classic; the Remix scene passes one seed source to opening, machine and drops |

## 8. Order

Each step ends on `npm run play`; B1 and B5 get their own plan and review.

| Step | Content | Acceptance |
|---|---|---|
| B0 | The text fix and the `rng` parameter; Remix kits by stage (parties S and R); the harness's Remix mode on the turn-based fight; the Classic replay hash; the `BattleView` interface | Seeded turn-based Remix fights replay; Classic hash recorded; no behaviour change |
| B1 (own plan) | ATB core: machine, clock, Wait mode, gauges, a text timeline (the icons are an art ask), Fight, Magic, Item, Run, statuses, Haste and Slow, openings on gauges, boss tempo, **a per-stage enemy tempo** (enemies act about once per average hero action at every stage), `checkBossPhases` at turn boundaries, five heroes; classic damage; the clock harness | The pinned fill times and round-concept tests of 4.1 to 4.8; RE1's six fights within 15 points of their turn-based win rates; every `bossPhases` fight completes in the harness; a browser battle |
| B3a (beside B1) | The time-free half of the enemy types: stages, the types script, the calls for stages 6 to 8 and bosses, the per-action match-up table | `--check`; every enemy has a row |
| B2 (done, section 11) | Formulas, recovery, reload, the retune, enemy HP by actions to kill; every enemy plain | Section 3's bands |
| B3b (done, section 12) | Types switched on; the player's view | The three-view match-up table; the fights |
| B4 (done, section 13) | Rows and reach on both sides, openings, stagger, the layout's rear band | Sections 4 and 5; layout fit tests |
| B5 (done: `docs/REMIX_HEROES_SIDE_PLAN.md`, result in its section 11) | The heroes' side and heals | Its bands |
| B6 (done: result in section 14) | Chaos under ATB: form chains, interludes, arrival, the colossus view | The mode plan's Chaos row |
| Then | Abilities with Defend, MP, item cooldowns, stat deltas (the mode plan's RX2 to RX5). **Built 2026-12-22** as `REMIX_ABILITIES_PLAN.md` steps A1 to A5 (Defend, MP, item cooldowns, the abilities of parties S and R); with the rifleman's Rounds and Powder (A5b); not built: stat deltas, the other lines (that plan's section 1) | theirs |

- The turn-based Remix battle stays the path for the Chaos fight until B6, and is removed after B6. From B1 every other Remix battle is ATB.
- RE1's measurements (its section 8.3) and the `remix_five_battle` scenario are re-made in B1.
- Playable: after B1 (ATB, today's numbers), after B3b (the trade-offs), after B4 (position and tempo).

## 9. Decisions (user, 2026-12-21)

| # | Decision |
|---|---|
| S1 | ATB core first, then the formulas (the order of section 8). |
| S2 | A separate Remix machine, and a thin Remix scene over a shared view interface. |
| S3 | **The clock runs as in the 16-bit sequels.** Gauges fill while an action animates; actions queue and play one at a time; a full gauge waits for its place. This caps what a fast hero gains when the queue is busy. Active and Wait are a Config setting as in the 16-bit sequels: Active never stops the gauges; Wait stops them only while a list or a target cursor is open (the spell list, the item list, targeting), not on the command menu. This replaces D-RX11 and the clock table of `REMIX_MODE_PLAN.md` 4.4. |
| S4 | The heroes' side gets percentage armour and ward too (B5). |
| S5 | Classic FAST and SLOW are fixed (done: the original's hit multiplier; guide note in `docs/agents/gameplay-rules.md`). Chaos stays as it now measures (typical 61.5 %, aggressive 56.8 %): no retune. |
| S6 | Remix has no turn-based option once ATB is complete. |
| S7 | **Guns** (replaces "hits from the gun alone" and the marksman rule of RE1). The gun sets the damage of a shot, the number of hits (from the piece's `hit` only; extra hits are too valuable to give by level) and the reload time. The wielder adds two small things: **Accuracy**, the gun lines' name for the strength stat on their screens, raises a shot's damage by `accuracy / (accuracy + K)` (start K = 150: +11 % at level 5, +34 % at level 34 for the arquebusier line), and agility shortens the reload by `100 / (100 + agility x 0.25)` (8 % at level 5, 27 % at level 34; a hand weapon's fill time halves over the same levels). So a rifleman or a sky captain grows with level, but far less than the gun matters. The same rule serves crossbows. Numbers are fitted in B2. |
| S8 | Enemy HP is raised so that fights last (section 3, actions to kill). **Battles should be a challenge:** the fits aim at the lower half of each win band, and a Remix five must be measurably harder than a Classic four at the same level (RE1 measured them about level). |
| S9 | Run is a menu row in B1. |
| S10 | Enemy slots show on the timeline. |

**What S3 changes in the plan.** Animation time becomes a balance input. With five heroes at 0.45 to 0.82 actions a second each and up to nine enemies, and an action on screen for about a second, the stage would be full all the time and neither agility nor a reload would matter. So B1 fits the gauge constant (11.5 in `T0`) against the measured lengths of the action animations so that the stage is busy 50 to 70 % of the time in a five-against-four fight at stages 2, 5 and 8, the headless clock models each action's time on stage, and the battle-speed setting scales animations and gauges together. The boss tempo arithmetic of 4.8 is re-derived under the queue.

## 10. What the review changed (Momus, 2026-12-21)

1. The per-second bands ignored agility (a thief-line hero acts 1.84 times as often as a warrior) and could not be met; they are restated per second with each line's rate, and the gun's cycle is a reload time in seconds on the piece.
2. Late random enemies die to one action, so per-second numbers decided nothing: enemy HP is fitted by actions to kill.
3. Enemy tempo moved into B1 (its acceptance needs it); the clock harness is B1's, not B0's; Defend left to the abilities; the timeline starts as text; the time-free half of the types runs beside B1.
4. The turn-based path is kept for Chaos until B6 instead of being removed at B1.
5. "Shared, not forked" is now a list of what is shared and what needs an adapter; the scene is a thin one over an extracted view interface; the claim that the classic machine loses its Remix reads at B1 is withdrawn (they go with the turn-based path), and `CombatStats.partyAttack` is named as the one classic file B2 touches.
6. Stagger: single-target only, a reachable band (10 to 18 %), no bulwark key, the freeze and stacking rules.
7. Rows: by call and the existing `attack: ranged`, not by a rule; rear on rear and the layout are stated.
8. The tech-debt findings are corrected to what the code does.

## 11. B2 result (2026-12-22)

Built: the Remix formulas for a hero's Fight and damage spell on an enemy, weapon recovery, reload, the family table, the gun and heavy retune, enemy HP by stage, the plain enemy. Enemy attacks and spells on heroes, heals and statuses are unchanged (B5). Classic is unchanged (its replay hash test passes).

**Where it lives.** `rules.battle` in `assets/data/remix/access.yaml` (the constants, `plain`, `enemyHp`, `bossHp`, `spellPower`, `families`); `src/data/remix/remixFamilies.ts` writes a family's rule onto the Remix item record; `src/battle/remix/remixDamage.ts` (pure formulas), `remixFight.ts` (the Fight, the spell, the fill after a Fight); `AtbClock.reset(id, next)` carries the one-off fill; `CombatStats.partyAttack / partyHits` read `attackStat`; `SpellExecutor` has an optional `enemySpellDamage` hook that only the Remix machine sets.

**Measured** (party R unless said; `ATB_REPORT=1 npx vitest run tests/balance/remixMatchups.test.ts tests/balance/remixAtb.test.ts`, `ATB_FIT=1 npx vitest run tests/balance/remixFit.test.ts`):

| | G2 | G5 | G8 |
|---|---|---|---|
| Random fight, median seconds | 15 | 21 | 24 |
| Hero actions per enemy killed | 2.7 | 3.17 | 3.44 |
| Wins | 100 % | 100 % | 100 % |
| Musket: actions per warrior action (steady) | 0.54 | 0.69 | 0.75 |
| Crossbow | 0.59 | 0.77 | 0.83 |
| Knife (thief) | 1.52 | 1.7 | 1.44 |
| Axe (barbarian) | 0.86 | 0.88 | 0.89 |
| Thief per warrior action in real fights | 1.59 | 1.75 | 1.57 |

Per second against the stage sword, steady state: musket 0.79 to 0.84 at every stage (band 0.75 to 0.85), pistol 0.78 to 0.81, crossbow 0.85 to 0.9 at G1, G5, G8 (0.69 at G4, 0.77 at G7), bow 0.85 to 1.01, whip 0.86 to 1.01, the top heavy pieces 1.0, claws 0.97 to 1.22. No hero is over 1.25.

Spells, the black mage's damage to one target over the warrior's swing: FIRE 1.06 at G1, ICE 0.87 at G2; the newest all-enemy spell 0.32 to 0.37 a target at G3 and G4, 0.3 to 0.36 at G5 to G8.

Reference fights on ATB (wins S / R, median seconds): Garland 100 / 100 (27, 26); nine pirates 100 / 100 (19, 17); Astos 65.5 / 70 (30, 25); the Vampire 91.5 / 99.5 (17, 16); Lich 39 / 49 (34, 34); the Ashen Queen 87.5 / 87 (22, 23); the Tusk King 100 / 100 (36, 36); Lord Nocturne 100 / 100 (36, 37).

**B2 decisions log.**

1. **Reload is a factor, not seconds.** The clock is relative to the battle on the field (decision of B1), so a reload in seconds would be a different share of a fight at each stage. A piece's reload is `reload` fills of a hero of its stage's reference agility (musket 3.0, crossbow 2.6, pistol 2.1), shortened by the wielder's agility by `(100 + 0.25 x AGI) / (100 + 0.25 x ref)`. The reference party's mean agility includes its fast lines, so 3.0 fills is about 1.3 to 1.85 warrior fills.
2. **A gun's hits are the piece's** (`1 + floor(hit / 32)`): Matchlock 1, Arquebus 2, the Long Rifle 3. The marksman rule stays for the land roll only.
3. **"Accuracy"**: a fixed piece's attack is `weapon x (1 + STR / (STR + 150))`, as ruled.
4. **Finesse** counts agility at 0.75 (`finesseAgility`): at 1.0 the thief lines' pieces fitted to negative attack numbers.
5. **Bare hands** of the monk and jester lines are 0.6 of the Classic number (a `rules.weapons` row on the `unarmed` family) and recover in 0.85: at 1.0 a monk dealt 1.5 to 2.75 times the warrior per second.
6. **Enemy HP by stage** (`enemyHp` 1.3, 2.2, 2.1, 1.9, 1.7, 2.5, 2.5, 3.6 for stages 1 to 8). An enemy takes about 3 hero actions and a random fight 15 to 25 s. The plan's "2 to 3 actions" and "10 to 20 s" do not both hold under the queue's pace; the actions were kept and the seconds given up (guardrail bands 2 to 4 actions).
7. **Boss HP** x1.5, stage 4 x1.75, stage 5 x2.5 (the Ashen Queen was won 99 % of the time at 1.5).
8. **Lich's tempo is 0.5** (`TEMPO` in `assets-src/tools/remix_enemy_types.py`): his holds and sleeps at tempo 1 left the reference parties 15 to 19 %; his HP hardly moves that number.
9. **Spell power overrides** (`spellPower`): one `intScale` (100) cannot serve the first spells and the late ones, so FIRE and LIT are 16, ICE 40, FIR2 and LIT2 22, ICE2 26, FIR3 42. After G2 the first single-target spells fall to 0.05 to 0.35 of a swing: single-target damage magic for the late game is the abilities pass's.
10. **The cap guardrail was re-baselined**: thief per warrior action is now the agility cap times the knife's recovery (band 1.5 to 1.8, was 1.35 to 1.65). `busy` stays 2.5; the mean wait is 1.5 to 2.1 s.
11. **A gun is loaded at the start**, and a random fight is one or two actions a hero, so in short fights a gunner's opening shot decides his share; the steady rates above are measured against sparring foes (`tests/helpers/remixSpar.ts`).
12. **Not retuned**: the finesse pieces (rapier 0.66 to 0.82, knife 0.59 at G4, chakram 0.81 to 0.92 per second) and the Classic heavy pieces (the barbarian's known axe gap at G2 to G4); the stage-4 pieces sit low (Arbalest 0.69, War Hammer 0.67) because the stage-4 warrior baseline is strong. The four easy reference fights (Garland, the pirates, the Tusk King, Lord Nocturne) stay at 100 %: the final aim of every boss fight is B5's, with the heroes' side.
13. **The turn-based path** (kept for Chaos until B6) sees the new attack stats and HP tables but not the armour formula, recovery or reload; `tests/balance/remixReference.test.ts` was re-baselined and is a reference, not a target.

## 12. B3b result (2026-12-22)

Built: the seven enemy types of `REMIX_BATTLE_PLAN.md` 3 on every enemy, the enchanted rule, and the player's view of both.

**Where it lives.** `TYPES` in `assets-src/tools/remix_enemy_types.py` (the tool writes `type` into `remix/enemies.yaml`); `rules.battle.types`, `enchanted` and `bonusVsType` in `access.yaml`; `remixBattle.typedEnemy` puts a type's armour, ward, HP factor, evade, word and hint on the battle copy; `remixFight.ts` has `enchantedStrike`, `typeAim` and the spectral share; `weaponTraits` reads `baseHp` for a slay.

**The roster**: plain 47, beast 35, armoured 21, warded 20, swift 18, bulwark 10, spectral 7. Stages 1 and 2 are plain but for one beast each; every stage from 3 has at least four types among its random enemies.

**The match-up table at G8** (per second, over the warrior's sword against plain; `ATB_REPORT=1 npx vitest run tests/balance/remixTypes.test.ts` prints all three views at G2, G5, G8):

| | plain | armoured | beast | warded | bulwark | swift | spectral |
|---|---|---|---|---|---|---|---|
| sword (Estoc) | 1 | 0.5 | 1 | 1 | 0.62 | 0.69 | 0.25 |
| axe (Labrys) | 1.02 | 0.6 | 1.14 | 1.1 | 0.71 | 0.57 | 1.02 |
| knife | 1.05 | 0.55 | 1.21 | 1.15 | 0.67 | 0.61 | 1.05 |
| bow | 1 | 0.52 | 1.15 | 1.09 | 0.64 | 0.81 | 1 |
| crossbow | 0.91 | 0.58 | 0.99 | 0.96 | 0.67 | 0.65 | 0.91 |
| musket (Long Rifle) | 0.78 | 0.65 | 0.81 | 0.8 | 0.7 | 0.7 | 0.78 |
| monk (Kaiser Knuckles) | 1.15 | 0.6 | 1.32 | 1.26 | 0.73 | 1.01 | 1.15 |
| NUKE, a target | 0.39 | 0.45 | 0.39 | 0.15 | 0.45 | 0.39 | 0.44 |

Per action the musket against armoured is 1.74 of the sword there (1.3 per second); against a beast 0.8 of it per second.

**Fights** (party S / R): random fights 14 to 26 s, 2.3 to 4.1 hero actions per kill, wins 95 to 100 % except party S at G7 (88 %). Reference fights: Astos 54 / 61.5 %, the Vampire 95.5 / 99.5 %, Lich 26.5 / 47.5 %, the Ashen Queen 68 / 71 %; the other four 100 %.

**B3b decisions log.**

1. **Every type is a hand call** (`TYPES`); the plan's statistical proposer was dropped (158 rows, and its dry run needed a call for most).
2. **Beast**: HP x1.4 (plan 1.6) and no extra hit from stage 5: with both, party S won 73 to 77 % of random fights at G5 and G7. The extra hit belongs with the heroes' side (B5).
3. **Bulwark**: armour 25 to 80 and HP x1.15 (plan 30 to 90, x1.3): two earth elementals left party S 5.5 % against Lich.
4. **Swift**: evade +30 to +120 (plan +70): at +70 a level-34 hit% made swift the easiest type. A bow's answer is +40 hit on the land roll only; the original's strong bonus (an extra hit and +4 attack) made the Short Bow 3.8 times itself. The bow against swift is 1.17 of the sword there at G8 (the plan asked 1.2; guardrail 1.1).
5. **Enemy HP by stage** lowered at stages 4 to 8 (1.8, 1.55, 2.15, 2.25, 3.1) to keep an enemy near 3.5 hero actions with the types on; stage-4 bosses x1.5.
6. **Lich's tempo is 0.4.** Party S (steel, one caster) against his two bulwarks is the type system's first real penalty: 26.5 %. Left for B5, with the heroes' side.
7. **The player's view**: the type word on the target line; a hint the first time a type is met (one flag a type, `remix_type_met_<type>`), shown after the encounter line and before the gauges start; the log's marks `thru`, `WEAK`, `res`; the bestiary's Armour and Ward as what they take off a hit ("-50%") and the Type in Vitality's place, the hint after the description; item help lines "Passes 80% of armour", "Reloads", "Strong vs swift", "Enchanted". Classic gear worn in Remix keeps its classic help line.
8. **Slimes**: Green Slime and Black Flan are spectral (steel a quarter, spells whole) instead of Classic's absorb 255, as planned.
9. Scenario `remix_types_battle` (an armoured, a spectral and a swift enemy; a gunner and a caster).

## 13. B4 result (2026-12-22)

Built: rows and reach on both sides, the Row command, the three formations, stagger, and the enemy layout's rear band.

**Where it lives.** `src/battle/remix/remixRows.ts` (`BattleRows`: the heroes' rows, the enemies' cover, the targeting weights, the factor on a strike; `defaultRow`, `formationFor`, `formationOpening`); `rules.battle.rows` and `rules.battle.stagger` in `access.yaml`; `reach: ranged` on the bow, chakram, musket, pistol and crossbow family rules; `REAR` in `assets-src/tools/remix_enemy_types.py` (writes `row: rear`); `Character.row` (saved); `RemixBattleMachine.stagger` and `AtbClock.take`; `remixFight.keyStrike`; `EnemyLayoutAi` (`rear` on a box); `remixRowView.ts` (a rear hero stands 96 px further from the enemies); `FieldOrderScene` (left / right changes the row in Remix); `BattleTrigger` rolls the formation.

**Measured** (`ATB_REPORT=1 npx vitest run tests/balance/remixAtb.test.ts tests/balance/remixRows.test.ts`):

| Fight | Party S before / after | Party R before / after |
|---|---|---|
| Astos and three gargoyles, G3 | 54 / 56 | 61.5 / 64 |
| Vampire, G4 | 95.5 / 95 | 99.5 / 100 |
| Lich and two earth elementals, G4 | 26.5 / 35.5 | 47.5 / 60.5 |
| The Ashen Queen and a fire lizard, G5 | 68 / 65.5 | 71 / 92.5 |

Random fights: 15 to 27 s, wins 97 to 100 %; the on-level cap 1.62 / 1.72 / 1.58. Garland, the pirates, the Tusk King and Nocturne stay at 100 %.

Stagger, as the share of the enemies' actions it takes (party R with a bow, sparring foes, 12 seeds): three gargoyles 4.5 %, three scorpions 1.4 %, the Moon Sentinel 7.2 %.

**Decisions log**

1. **The rows live in the machine** (`BattleRows`); the player's choice is `Character.row`, and a class's default applies until one is made (`rules.battle.rows.rearClasses`). A Row command in battle is kept after the battle.
2. **An enemy of the rear is covered only while an enemy of the front lives**, read at each strike.
3. **An AI's single hero target is drawn again by the row weights** (one more draw): a boss pattern that names "a hero" follows the rows.
4. **Rear calls**: Ogre Mage, Dark Wizard, Medusa, Earth Medusa, Rakshasa, Spirit Naga, Water Naga, Pyrolisk. No enemy is called ranged yet (`RANGED` is empty; the dragon keeps its field).
5. **Stagger is 40 points (bosses 20) and may leave the gauge under empty.** With the plan's 25 / 12 and a floor at empty it took 0.6 to 2.6 % of the enemies' actions: a stagger that landed just after the target's turn cost nothing and used up the turn's one stagger, and the stage is busy 94 to 98 % of the time in a five-hero fight, so most of an enemy's turn is the wait for the stage, not the fill. Owing the points and raising them gives 1.4 to 7.2 %, still under the plan's 10 to 18 %. Raising it further is a tuning call for the abilities pass (a delay in stage places, not gauge points, is what would bite).
6. **A queued enemy that is staggered loses its place** in the queue (the timeline shows it).
7. **Flank** uses the first strike's gauges and freeze, x1.25 on every hero strike, and a certain Run. **Surrounded** halves the Run chance. One draw decides the formation, after the classic roll, in random battles only.
8. **Rows make the heroes safer**: party R's three rear heroes are all ranged, so the rear costs them nothing (the Ashen Queen 71 to 92.5 %, Lich 47.5 to 60.5 %). Re-baselined; the challenge on the heroes' side is B5's.
9. **Layout**: rear columns first (furthest from the party). A formation that needs a worse pass for two lines, or cannot fit them, is laid out as one line; a formation with no rear enemy is laid out exactly as before (the golden layouts are unchanged).
10. The log writes a Row action as `NAME ROW rear`; a stagger adds ` STG`.

**Not built**: nothing of this step is left open. The mirrored view of a Back Attack and the two-sided view of Surrounded were built on 2026-12-24 (ruling R5 in section 15, the result in section 16); the Order screen's row picture and the animated step follow here.

**Built since (2026-12-24, factory bead tf-j7t): the Order screen's row picture.** Beside the list the Remix Order screen draws the formation (`src/scenes/fieldOrder/FormationPicture.ts`): each hero's battle sprite at half size in the party's order, in the Front column or the Rear one (the rear on the right, away from the enemies' side, as in battle), redrawn on a row change and on a swap; the cursor's hero is underlined (the underline follows up and down), the first pick of a swap in yellow. The word stays in the list. Classic builds no picture. Scenario `remix_order` (field menu, Order); test: `tests/scenes/FieldOrderScene.test.ts`.

**The step between the rows (ruling R6, built 2026-12-24).** A Row command walks the hero between the rows: `RemixRowView.sync(true)` starts the walk when the action is presented (its first frame on stage) and `update` moves the sprite over `ROW_WALK_FRAMES` (16 frames, about a quarter of a second) through whole-pixel places to exactly `REAR_DX`. The sheet's walk keys play once through (four keys at 4 frames each, or walk_a, READY, walk_b, READY: the feet alternate), then the battle's own pose returns. The hero keeps facing the enemies both ways (a step back, not a turn). The stage time is unchanged (the lost turn's 30 frames, `atb.yaml`); the rules moved the hero when the action took the stage, as before, so timing and results are the same for the same seed. The battle's start still places every hero at once. A sprite swapped mid-walk takes the place and finishes the walk; a hero hit on the way shows the battle's pose (hurt, a kneel, down) and still arrives; the direction comes from the two offsets, so a Back Attack's swapped rows walk the right way (the mirrored field of R5 needs no change of sign: the hero stands in the mirrored group, so the same offset and walk are drawn mirrored). **A defect found and fixed with it:** the stage put a hero with no motion back at the place it had when the action began (`RemixStage.finish`), so since B4 a Row command's snap showed only for the action's 30 frames and the sprite then returned to its old row, while the rules counted the new one. The stage now restores the place only of an actor it moved; `RemixBattleScene.test.ts` pins that the sprite stays.

Scenario `remix_rows_battle`.

## 14. B6 result (2026-12-22)

Every Remix battle is now an ATB battle: `BattleTrigger` opens the Remix scene for a form chain too (the Chaos fight), with its forms and no Run.

**Built**

- **The machine** (`RemixBattleMachine`, `remixForms.changeForm`): the classic form rules (`bossForms.resolvePendingForms`) run at the turn boundary, right after the action that reached a form's floor. The floor stops that hit (the classic `setEnemyHp`), the change is carried on the staged action (`StagedAction.formChange`), the new form takes its own pace and loses Haste, Slow, its statuses and a stagger's mark. With an arrival turn the new form goes to the head of the queue with a full gauge, and an action it had waiting is dropped (the mode plan's cast-cancel rule: an enemy chooses at its turn, so nothing was cast). One change an action; the chain runs F1 to F4.
- **The slam** uses the Remix enemy roll (`slamAttack.executeSlam` takes the roll as a parameter; Classic passes none and is unchanged).
- **The scene** (`remixInterludes.ts`, `RemixBattleScene`): the classic `FormChangeView` plays the interlude once the action that brought the change has played; battle time stands still for it, and the arrival turn follows. A phase line that names a script (the crack) plays that script in place of the line. The colossus view works as in Classic (the routed poses; `peekNextAction` gives the action on stage for the cast kind). The sky dim ends with the battle.
- **Chaos's own numbers**: `remix/enemies.yaml` rows may carry `hp`, `attack` and `spell`, factors on the stage's boss tables (`OWN` in `assets-src/tools/remix_enemy_types.py`). The four forms: `hp: 1.4, attack: 0.7, spell: 0.6` (a pool of 42,000).
- Scenarios `remix_chaos` (F1 to F4) and `remix_chaos_core` (F3 from just above the crack).

**Measured** (`tests/balance/remixChaos.test.ts`, 400 seeds a policy; party S of the Remix kits at stage 8 and level 40: knight, berserker, master, white wizard, black wizard; no items)

| Policy | Win | Median party turns | Median seconds | Chaos's actions by form | Every form acts twice |
|---|---|---|---|---|---|
| typical | 90.25 % | 60 | 98 | 4 / 4 / 4 / 3 | 100 % of wins |
| aggressive | 77.75 % | 57 | 94 | 4 / 4 / 4 / 3 | 100 % of wins |

Invariants over the 800 runs: the forms come in chain order, each change is followed by the new form's turn, and the crack is said before the Core.

**Decisions log**

1. The party is party S of the Remix kits at level 40, not the classic `chaos_forms` four plus a black wizard: the classic party wears Classic gear, which a Remix save cannot hold.
2. With stage 8's boss factors alone (HP 1.5, attack 6.2, spell 2.5) the fight measured 66 % in 43 party turns: the factors are fitted to the level-34 bosses. Chaos takes its own factors instead of a stage of its own.
3. The typical policy sits in the lower half of the plan's [85, 98] band (the user's ruling: a battle is a challenge). The aggressive policy (heals at 30 % only) measures 77.75 %, under the band; with attack 0.65 it measures 84.75 % and typical 94 %. Kept at 0.7; a guardrail, pinned.
4. Not measured with a jester (the mode plan's settled item 19): the class has no Showstopper yet (the abilities pass).
5. The harness's policies carry no items; the scenario's party has potions and phoenix downs, so play is easier than the table.
6. Browser (headless, `?mute=1`; shots under `$TF_WIP_DIR/review/remix-atb/b6/`): `remix_chaos` to victory through the three interludes and the crack with Fight alone (79.5 battle seconds), `remix_chaos_core` to victory; no console warnings. Seen and left: a command menu that was open stays on screen during an interlude (it takes no input until the interlude ends); a number over the Sovereign's head can cross the timeline row.

**Left for later**

- The turn-based Remix path (the classic scene with Remix records, `damageScale`, `tests/helpers/remixFights.ts`' turn-based reference) now runs only when `atb.yaml` fails to load. Its removal is a cleanup of its own, with the abilities pass.
- Showstopper against the forms; a new form's pace is tested only through the real records (all four are bosses of one tempo).

## 15. Rulings on the pieces of the rows step not built (user, 2026-12-24)

Part of the question round of factory task tf-jf8 (the other five rulings, R1 to R4 and R7, are in `docs/REMIX_ABILITIES_PLAN.md` section 21). Answered by the user on 2026-12-24.

| # | Call | Ruling (user, 2026-12-24) | Follows |
|---|---|---|---|
| R5 | The mirrored view of a Back Attack and the two-sided view of Surrounded (section 13, "Not built": only the banner line and the rules exist) | **Build both views.** | One build task (priority 3), with the note below |
| R6 | The step between the rows, now a snap (`remixRowView.ts`) | **Build a short walk between the rows** (about a quarter of a second, on the walk frames every class has) | One build task (priority 4) |

**The user's note on R5 (2026-12-23), part of the ruling.** In a Back Attack the party fights reversed and the ROWS are reversed too: a hero whose set row is rear stands and counts as front for that battle, and a front hero as rear (the mode plan's D-RX43 and 4.10 already say this). So:

- The mirrored view must show the swapped rows: the rear-set heroes are drawn nearest the enemies, the front-set heroes furthest.
- The build task must first verify with a test that the rule is live in the rules, not only in `BattleRows.hero()`: through the real machine, damage dealt (a rear-set melee hero strikes at the front's factor, a front-set one at the rear's), damage taken (a front-set hero takes the rear's factor), targeting weights and melee reach. If any of it is not live, it is fixed in that task before the view is built.

What exists at the ruling: `BattleRows.hero()` swaps the chosen row when the formation is `back`, its unit test (`tests/battle/remix/remixRows.test.ts`) pins the swapped rows and weights, and `remixRowView.test.ts` pins that the sprites' offsets follow the swapped rows. No test drives a Back Attack's damage through `RemixBattleMachine`, and the field is not mirrored.

Not a ruling, filed with these: the Order screen shows a hero's row as a word with no picture (the reference told the user it would be filed as a small task unless refused; it was not).

## 16. The formations' views: the result of ruling R5 (2026-12-24)

**The ruling** (section 15: R5 of 2026-12-24, with the note of 2026-12-23). A Back Attack and a Surrounded fight must look like what they are, not like any fight under a banner line. In a Back Attack the party fights reversed and its rows are reversed too: a hero whose set row is the rear stands and counts as the front for that battle, a front-set hero as the rear; the field is mirrored. In a Surrounded fight the party stands in the middle in one line (there are no rows) with enemies on both sides. A battle with no formation and a Flank look as they did.

**Step 1: the reversed rows through the machine.** `tests/battle/remix/remixBackAttack.test.ts` runs Back Attacks through `RemixBattleMachine` with the real data and a constant random source, so two battles that differ only in the formation or in one hero's set row roll the same strike. It proves: a front-set melee hero strikes at the rear factor and a rear-set one at the front factor; a bow and a spell are unchanged; on a covered enemy of the rear the front-set hero meets the stacking floor and the rear-set hero the one half; a front-set hero takes the rear's share of an enemy's strike (x0.7) and a rear-set hero the full strike; the enemies pick rear-set heroes about twice as often (30 seeds); the Row command changes the chosen row, says the row fought from, and the next strike follows. **Every part of the rule was live: no rule was changed.**

**Built**

- **The mirrored group** (`src/scenes/battle/fieldMirror.ts`): a child of the actors layer flipped about the screen's middle. An actor in it keeps a normal battle's coordinates and is drawn facing the other way, so the lunges, the enemies' travel, the row step, the active hero's step and the run are the code of a normal battle. What is drawn for such an actor elsewhere goes to that layer's own mirrored group (the slash, the hit and element flashes, a move's projectile and tether, the run's dust) or is placed by the actor's box on screen (the damage numbers, the target arrow, outline and label, the active hero's arrow), so no text is ever flipped. The spell and status effects already read global bounds.
- **Back Attack** (`src/scenes/battle/remix/remixField.ts`): every actor stands in the group. The party is on the left facing right, the enemies on the right facing left, at the mirror image of a normal battle's places. The rows are the swapped ones (`remixRowView.ts` reads `BattleRows.hero`): the rear-set heroes stand nearest the enemies, the front-set 96 px behind them.
- **Surrounded**: the party stands in one straight line on the screen's middle (x 960), no hero behind another. The enemies are split over the two sides (`src/rendering/EnemyLayoutSides.ts`); the right side's stand in the mirrored group. A hero faces a side by standing in the plain layer or in a mirrored wrapper of its own (`turnInPlace`), at the same place on screen and in the draw order.
- **The cursor** (`src/scenes/battle/targetSides.ts`): in a Surrounded fight up and down run down the left side and then the right (wrapping), left and right cross to the enemy of the other side nearest in height. In a Back Attack it moves as ever; its arrow and label sit at the enemy's mirrored shoulder, the label to the arrow's left.
- **Scenarios**: `remix_back_attack`, `remix_surrounded`, `remix_surrounded_nine` (a debug scenario's `formation` key).

**Decisions log**

1. **One mechanism for both formations**: the mirrored group, not a flip of each sprite. A flip of each sprite would have needed a direction in every motion (the lunge styles, the moves, the thrown weapons, the weapon overlays, the enemies' travel); the group needs none.
2. **The bottom strip does not move** (the enemy list on the left, the commands, the party panel with its gauges on the right) and neither does the timeline or the log: they are the player's fixed instruments, as in the SNES games. "Follow the mirror" is read as: they stay right for the mirrored field (the panel's rows are the party's order, the gauges and the timeline name the same actors). A mirrored strip is option B of the sign-off reference.
3. **The backdrop is not mirrored.**
4. **The Surrounded split**: the enemies are dealt from the widest to the narrowest, each to the side that is narrower so far (the left on a tie), so the sides weigh about the same. **One enemy stands on the left alone** (its usual side) and the whole party faces it.
5. **A side's area** is x 80 to 820 (the usual area is 80 to 1340), 60 px short of the heroes' cells. Within it a side is packed by the usual four passes, so a crowded side is drawn smaller by the usual rules; nine small enemies stand at full size (two columns a side).
6. **The facing rule in Surrounded**: at the start the heroes face the two sides in turn (slot 0 left, slot 1 right, and so on); a hero turns to the enemy it acts on, and to an enemy that strikes it alone (it must: the enemy's run ends on it); a spell on the whole party turns nobody; a hero whose side has no enemy left turns to the other side when the next action takes the stage; to run, all turn left and run off the right edge. A turn is a snap, not an animation.
7. **Enemy rows still count in Surrounded** (an enemy of the rear is covered while an enemy of the front stands, on whichever side): the rule is the formation's, not the side's. On each side the rear line stands furthest from the party.
8. The Back Attack's run goes off the left edge (away from the enemies).
9. **Review round (2026-12-24): the line's draw order.** The first build put a right-facing hero in the actors layer's one mirrored group, which is the layer's last child: the heroes of the line overlap by about half (82 px pitch, 160 px cells), so a right-facing hero was drawn over the hero below it, and a hero turned back was drawn over every right-side enemy. A Surrounded hero is now turned in place: a mirrored wrapper of its own at the hero's index among the layer's children, so the slot order is the draw order whatever the heroes face; the group (the right side's enemies) stays the last child. A Back Attack is unchanged (every actor in the group).
10. **Review round: the fit warning.** A battle's own layout carries its own fit check (`EnemyFieldLayout`: `boxes`, `fits`); Surrounded's is `surroundedFits`, so a formation that does not fit its two sides logs the usual warning once.

11. **Review round: the enemies' draw order on a two-sided field.** Surrounded keeps its enemies under two parents (the actors layer and its mirrored group). `AiEnemyView.restoreOrder` took the parent of the first enemy sprite, while the raise had recorded the slots of the striker's own parent, so after a travelling strike from the other side the wrong side's sprites were re-inserted at the group's slot numbers. The restore now uses the raised sprite's parent, and each parent's enemies are ordered among themselves (`AiEnemyView.test.ts` pins a strike from each side).
12. **The user's sign-off (2026-12-24)**: all three views approved as built, with the note that in a Surrounded fight every hero is functionally front row for targeting and damage taken. That is the rule as built (`BattleRows.hero` gives the front to every hero; the targeting weights are all the front's, an enemy's strike is not reduced, and a melee hero strikes at the front factor); `remixBackAttack.test.ts` now pins it through the machine.
13. **The row walk of ruling R6 (merged from mainline) in a mirrored field**: no change of sign was needed. The hero stands in the mirrored group, so the same offset and the same walk are drawn mirrored (a step away from the enemies).

**Tests**: `tests/battle/remix/remixBackAttack.test.ts` (9), `tests/scenes/battle/remix/remixField.test.ts` (16: the positions of both formations, the facing rule, the line's draw order, the fit warning, the cursor, and that a battle with no formation and a Flank make no group and stand in their old places), `tests/scenes/battle/fieldMirror.test.ts` (9), `tests/rendering/EnemyLayoutSides.test.ts` (8: the split, one enemy, nine of each small size, the huge sizes, the rear line), `tests/systems/debugScenarioFormation.test.ts` (3). The golden layouts and every earlier battle test are unchanged.

**Browser** (headless, `?mute=1`; the captures are in the sign-off reference of tf-074): `remix_back_attack` (the start, a target cursor, a hero's melee run and its number, the run), `remix_surrounded` (the start, the cursor crossed to the right side, a gun shot to the right), `remix_surrounded_nine` (enemies striking from both sides).

**Not built, seen and left**

- A turn in Surrounded is a snap (kept: the user's answer of 2026-12-24 to factory bead tf-s2n, the cursor turn only). **Built since (tf-s2n):** while the player's target cursor is on an enemy the hero choosing faces that enemy's side (`RemixFieldView.look`, called by `RemixMenus` each frame of targeting with `BattleFieldTargeting.targetId`); a cancelled cursor turns it back to the side it faced, a chosen target keeps it. The hero keeps its place on screen: its step off the line (the active hero's `ACTIVE_STEP`) is mirrored with it about its x in line, which is the same in both spaces, so `ActiveHeroMarker` puts it back where it stood. A cursor on an ally, a Back Attack and a battle with no formation turn nobody. Test: `remixField.test.ts` ("the hero choosing faces the side of the enemy under the cursor").
- Five heroes in one straight line overlap each other more than on the usual diagonal (the pitch is 82 px, a hero's cell 160).
- (Closed by the follow-up below: the status icons' side, the target label on the enemy above, and the paths not looked at in the browser.)

**The follow-up: the browser check of the other paths (2026-12-24)**

Scenarios `remix_back_moves` and `remix_surrounded_moves` (a thief with a chakram, a diver with a harpoon, a black mage with FIR2, a white mage with three statuses). Captures (headless, `?mute=1&slow=3`): `$TF_WIP_DIR/review/remix-atb/j9p/` (its README lists them).

Looked at, right as built, in both formations: FIR2's flames on each enemy of either side and the numbers over them; the chakram's flight toward the enemies, its slash and its return (in Surrounded: to the right side, the thief turned); the diver's harpoon on its tether, the stab effect pointing into the enemy, the haul back; the run (Back Attack: off the left edge; Surrounded: all turn and run off the right edge, the dust behind them); the first frames of the battle (every actor stands at its place from the first frame the field is drawn).

Fixed:
1. **A mirrored hero's status icons** sat on the enemies' side. `StatusAnchor.facing` is now the side the actor faces on screen (flipped for a mirrored actor): the icons sit behind the head, the mute bubble and the zZz before the face, in every formation.
2. **A target label on the enemy above.** On a field with a mirrored enemy the label goes under its enemy's box when the row above is within 4 px of another standing enemy's drawing (`targetLabelPlace.ts`). A battle with no mirrored enemy is unchanged.
3. **The arrow and the label did not follow a moving target** (seen when a cursor opened on an enemy in mid-strike: the label stayed where the enemy had been). They are placed every frame now. Classic's cursor is open only when nothing moves, so it reads the same places as before.

Decisions:
1. The label under the box is preferred to a label moved sideways: beside the arrow on the other side it lands on the next column.
2. The neighbours are measured by their opaque pixels, not their cells: a cell's empty margin (the ogre mage's is 150 px wide) would move the label in nearly every formation.
3. The enemies of the two scenarios cast nothing: a spell that sleeps or silences a hero changes whose menu opens, and a capture script counts on the order.

Seen and left:
- A spell on all of five or more enemies: the effect starts 4 frames later on each next target, and the outcome is presented before the fourth and fifth start, so the last targets show their number with no flames (seen on the two wolves of `remix_surrounded_moves`). Not a matter of the mirror: the stage's time limits the stagger. Filed as its own task.
- The first frames of a battle were captured, but whether a placeholder was on screen before the art cannot be told from them (the art is there in the first frame captured); the swap's placement stays covered by `remixField.test.ts`.
- `remix_surrounded_nine`'s labels were not captured again after fix 2.

## 17. The balance pass with parties that use items (2026-12-24)

The user's ruling of 2026-12-23: the earlier reading of a party without healers (abilities plan, section 15, findings 2 and 3: "potions add nothing measurable") is not trusted, since such a party would use its items. This pass gives the harness a bag and measures every stage again. The measurements below were taken before any game number changed; the user then ruled on the two proposals, and the late bosses were refitted ("The user's ruling and the boss refit", the end of this section, which has the numbers that now stand).

**Built (tests only)**

- `tests/helpers/remixItems.ts`: `STAGE_STOCK`, the bag a party carries into a fight at each gear stage, and `chooseItem`, the item step every ATB policy now shares (`sensible`, `skilled`, `guarded`, the two Chaos policies). In order: a Phoenix Down on a fallen hero when nobody living can cast LIFE; a Hi-Potion, else a Potion, on the most hurt hero under 50 % of its HP when no ally can heal it, under 30 % when a healer lives but no heal is on its way; an Ether for a mage that cannot pay for its strongest spell. The step asks `itemReadyIn` (the cooldowns of abilities step A3) and `freeItems`, and a heal or item already queued for the hero counts.
- The bag (a guess at a careful player; Potions and Ethers are sold, Hi-Potions and Phoenix Downs come only from chests and Steal, about 40 of each in the world):

  | Stage | Potion | Hi-Potion | Ether | Phoenix Down |
  |---|---|---|---|---|
  | 1 | 6 | 0 | 0 | 0 |
  | 2 | 10 | 0 | 0 | 0 |
  | 3 | 15 | 1 | 2 | 1 |
  | 4 | 20 | 2 | 3 | 1 |
  | 5 | 25 | 3 | 4 | 2 |
  | 6 | 30 | 4 | 5 | 2 |
  | 7 | 30 | 5 | 6 | 3 |
  | 8 | 30 | 6 | 6 | 3 |

- Party N (`remixKits.ts`, `remixParty('N', stage)`): party S with a second warrior in the white mage's place (warrior, barbarian, monk, warrior, black mage). Nobody heals. Party R (warrior, arquebusier, hunter, thief, black mage) has no healer either.
- `tests/battle/remix/remixItemPolicy.test.ts` (play tier): a hero under the threshold is given a potion and drinks it; above it the bag stays shut; a Hi-Potion first and a Potion while it cools; a queued heal counts; the lower threshold beside a healer; the Phoenix Down; the Ether; the `sensible` policy.
- `AtbRun.items` counts the uses that succeeded.

**Measured: the reference bosses** (`tests/balance/remixAtb.test.ts`, `skilled`, 200 seeds, the stage's bag). The ATB battle has no rounds: the length is the median seconds of a win. Items are uses a fight, as Potion / Hi-Potion / Ether / Phoenix Down. "Before" is the same policy with an empty bag.

| Boss | Party S: win, s, items | Party R: win, s, items | Party N: win, s, items |
|---|---|---|---|
| Garland, G1 | 100 % (before 99.5), 30 s, 0.7 / 0 / 0 / 0 | 100 % (100), 27 s, 1.6 / 0 / 0 / 0 | 100 % (100), 23 s, 1.3 / 0 / 0 / 0 |
| nine pirates, G2 | 100 % (100), 23 s, none | 100 % (100), 17 s, none | 100 % (100), 19 s, none |
| Astos and three gargoyles, G3 | 86.5 % (88), 39 s, 0.7 / 0.8 / 0 / 0.8 | 83.5 % (86), 28 s, 1.0 / 0.9 / 0 / 0.7 | 93 % (95.5), 31 s, 1.1 / 1.0 / 0 / 0.7 |
| the Vampire and three mummies, G4 | 100 % (100), 16 s, 0.2 / 0.5 / 0 / 0.1 | 97.5 % (99), 19 s, 0.2 / 0.9 / 0 / 1.0 | 100 % (100), 17 s, 0.1 / 0.6 / 0 / 0.8 |
| Lich and two earth elementals, G4 | 75.5 % (73), 43 s, 1.0 / 1.2 / 0 / 0.4 | 72.5 % (68), 41 s, 1.5 / 1.5 / 0 / 0.9 | 90 % (91.5), 37 s, 1.2 / 1.3 / 0 / 0.8 |
| the Ashen Queen and a fire lizard, G5 | 95 % (83.5), 41 s, 1.2 / 1.5 / 0.1 / 0.5 | 87.5 % (66), 30 s, 0.5 / 1.0 / 0 / 1.0 | 89 % (72.5), 28 s, 0.2 / 0.9 / 0 / 1.0 |
| the Tusk King and two sabertooths, G8 | 99 % (92), 48 s, 0.5 / 1.2 / 0.1 / 0.4 | 97.5 % (87), 50 s, 1.8 / 2.0 / 0 / 1.1 | 96 % (86.5), 44 s, 1.6 / 1.9 / 0.1 / 0.9 |
| Lord Nocturne and two bloodbones, G8 | 97 % (81.5), 53 s, 0.7 / 1.5 / 0.3 / 0.5 | 90.5 % (68.5), 56 s, 2.1 / 2.2 / 0.1 / 1.1 | 88 % (69), 46 s, 1.8 / 2.1 / 0.1 / 1.1 |

**Measured: a random fight at every stage** (four random enemies of the stage, `sensible`, 200 seeds, the stage's bag): win %, median seconds, item uses a fight.

| Stage | Party S | Party R | Party N |
|---|---|---|---|
| 1 | 99.5 %, 19.7 s, 0.19 | 100 %, 17.2 s, 0.54 | 100 %, 17.4 s, 0.57 |
| 2 | 100 %, 14.6 s, 0.01 | 100 %, 16.2 s, 0.25 | 100 %, 12.7 s, 0.09 |
| 3 | 100 %, 22.7 s, 0.10 | 100 %, 19.0 s, 0.38 | 100 %, 18.9 s, 0.32 |
| 4 | 98.5 %, 25.0 s, 0.45 | 100 %, 20.3 s, 0.40 | 100 %, 20.3 s, 0.41 |
| 5 | 99.5 %, 21.7 s, 0.28 | 100 %, 18.5 s, 0.40 | 100 %, 19.1 s, 0.56 |
| 6 | 99.5 %, 24.1 s, 0.25 | 100 %, 15.1 s, 0.14 | 100 %, 20.4 s, 0.40 |
| 7 | 100 %, 22.0 s, 0.06 | 100 %, 16.4 s, 0.09 | 100 %, 19.7 s, 0.11 |
| 8 | 100 %, 23.1 s, 0.02 | 100 %, 16.3 s, 0.08 | 100 %, 20.0 s, 0.11 |

**Measured: Chaos** (`tests/balance/remixChaos.test.ts`, party S at level 40, stage 8's bag, 400 seeds): typical 93 % (before 86.75), 58 party turns, 87 s, items 0.7 / 1.3 / 0.8 / 0.5 a fight; aggressive (the bag opens under 30 %, 15 % beside a healer) 84.25 % (before 71), 59 turns, 90 s. Every form still acts twice in 96 % of wins.

**Which item does it** (scratch sims outside the repo, same seeds; the three late bosses: Ashen Queen / Tusk King / Lord Nocturne):

| Bag | Party S | Party R | Party N |
|---|---|---|---|
| empty | 83.5 / 92 / 81.5 | 66 / 87 / 68.5 | 72.5 / 86.5 / 69 |
| Potions only | 86 / 93 / 80.5 | 65.5 / 83.5 / 65.5 | 72 / 79.5 / 72.5 |
| the bag without Phoenix Downs | 85 / 91.5 / 84 | 66.5 / 88 / 79.5 | 73.5 / 89 / 83 |
| the bag without Hi-Potions | 94.5 / 99.5 / 96 | 84.5 / 95.5 / 85.5 | 87.5 / 87 / 88 |
| the whole bag | 95 / 99 / 97 | 87.5 / 97.5 / 90.5 | 89 / 96 / 88 |

The thresholds matter little: 35 / 20 %, 40 / 0 %, 50 / 30 % and 60 / 40 % (no healer / beside a healer) are within 5 points of each other on every fight but Lord Nocturne, where 60 / 40 gives party R 96.5 % and party N 93 % (90.5 and 88 at 50 / 30). 50 / 30 is the policy's.

**Findings**

1. **The user's doubt was right for the bag, and the earlier finding stands for the plain Potion.** A Potion (30 % of a hero's HP, 10 s cooldown) is still worth about the Fight it replaces: potions alone move no party by more than 7 points either way. The Phoenix Down is what a party without a healer lives on: added to the potions, about one a boss fight lifts parties R and N by 15 to 20 points at the Ashen Queen and at Lord Nocturne, because a boss's focus fells one hero and the feather returns that hero's whole output for one turn. The Hi-Potion (60 %) added to the potions gives R and N 1 to 14 points.
2. **With a bag the late bosses are over their band.** The fit of abilities step A3 and of 2026-12-23 wanted party S at 75 to 90 %: it now wins 95 to 99 % at stages 5 and 8, and the two parties without a healer 88 to 97.5 %. Astos (83.5 to 93 %) and Lich (72.5 to 90 %) hold: at stages 3 and 4 the bag is one or two Hi-Potions and one Phoenix Down.
3. **A healer is not needed.** Party N (a second warrior for the white mage) wins as often as party S at stages 1 to 4 (Lich: 90 % against 75.5 %) and within 9 points of it after. The sustain invariant of step A3 (party S casting no heal, potions without end) still holds as written, 10 to 56 points apart, because it gives that party potions only.
4. **Random fights are won at every stage by every party** (98.5 to 100 %), in 13 to 25 s (the plan's 10 to 20 s; party S runs to 25 s at stage 4, since `sensible` saves its MP), with a third of an item a fight on average. Their cost is attrition, which this harness does not measure (one fight at a time, full HP and MP).
5. **Chaos** rises into the upper half of the mode plan's [85, 98] band for the typical policy (93 %); the aggressive policy is a point under the band (84.25 %).

**Pins re-baselined** (guardrails; old to new). All are in `tests/balance/`.

| Test | Pin | Old | New |
|---|---|---|---|
| `remixAtb` on-level, party R, G2 | cap, hero per enemy action, seconds | 1.73, 1.16, 16 | 1.72, 1.15, 16.2 |
| `remixAtb` on-level, party R, G5 | the same | 1.87, 0.8, 18.2 | 1.79, 0.8, 18.5 |
| `remixAtb` on-level, party R, G8 | the same | 1.98, 1.03, 16.3 | 1.96, 1.03, 16.3 |
| `remixAtb` reference fights, party S | win % in fight order | 99.5, 100, 84.5, 100, 75, 84, 90, 81 | 100, 100, 86.5, 100, 75.5, 95, 99, 97 |
| | seconds | 29, 23, 33, 15, 38, 35, 47, 50 | 30, 23, 39, 16, 43, 41, 48, 53 |
| `remixAtb` reference fights, party R | win % | 100, 100, 84.5, 98.5, 65.5, 65, 75.5, 65 | 100, 100, 83.5, 97.5, 72.5, 87.5, 97.5, 90.5 |
| | seconds | 26, 17, 26, 16, 38, 27, 48, 53 | 27, 17, 28, 19, 41, 30, 50, 56 |
| `remixAtb` reference fights, party N | win %, seconds | new | 100, 100, 93, 100, 90, 89, 96, 88; 23, 19, 31, 17, 37, 28, 44, 46 |
| `remixAtb` every stage, parties S, R, N | win %, seconds, items | new | the table above |
| `remixAbilities` Defend (2 potions): Lich | without, with | 76, 72.5 | 77.5, 75.5 |
| Astos | | 81, 81 | 80.5, 79 |
| Ashen Queen | | 83.5, 71 | 85.5, 81.5 |
| `remixAbilities` sustain: Astos | heals and 5 potions, no heal and 99 | 81.5, 70.5 | 81, 70.5 |
| Lich | | 76.5, 52.5 | 76, 56 |
| Ashen Queen | | 83.5, 34.5 | 84.5, 33.5 |
| Tusk King | | 87, 41 | 89.5, 48 |
| Lord Nocturne | | 86.5, 27 | 83, 27.5 |
| `remixAbilities` abilities off / on: Lich | win off, on; seconds off, on | 79.5, 75; 40.2, 38.5 | 76, 70; 41.7, 40.8 |
| Ashen Queen | | 78.5, 84; 40.8, 35.4 | 82, 86; 43.8, 40.1 |
| Tusk King | | 84, 90; 56.1, 47.3 | 83.5, 93; 58.2, 48.4 |
| Lord Nocturne | | 78, 81; 61.7, 50.1 | 76, 80.5; 64.7, 51.8 |
| the band's floor (abilities off to on) | points | -5 | -7 (Lich measures -6) |
| `remixAbilities` a line at a time: Break and Shout | Tusk King, Lord Nocturne | 79, 77 | 85.5, 77 |
| with Sentinel | | 80.5, 77.5 | 85, 77.5 |
| with Rage | | 84, 75 | 87, 78.5 |
| with Focus | | 83.5, 78.5 | 88.5, 81 |
| with Focus and Burst | | 85, 80.5 | 89.5, 84.5 |
| `remixAbilities` Steal, stage 2 | % of uses | 44.7 | 43.5 |
| `remixChaos` typical | win %, party turns, seconds | 86.75, 56, 85 | 93, 58, 87 |
| `remixChaos` aggressive | | 71, 56, 86 | 84.25, 59, 90 |

The pins of the abilities tests moved though they still give the party potions only: the shared item step now also gives a potion to a hero under 30 % while a healer lives (before, never beside a healer).

**Proposed to the user** (scratch sims with the numbers changed in memory, 200 seeds, Ashen Queen / Tusk King / Lord Nocturne)

| Option | Party S, bag | Party R, bag | Party N, bag | Party S, no Phoenix Down | Party R, no Phoenix Down |
|---|---|---|---|---|---|
| A: as built (`bossHp` 4.8 / 3.1) | 95 / 99 / 97 | 87.5 / 97.5 / 90.5 | 89 / 96 / 88 | 85 / 91.5 / 84 | 66.5 / 88 / 79.5 |
| B: `bossHp` 5.4 at stage 5, 3.6 at 6 to 8 | 92.5 / 98 / 94 | 76.5 / 88.5 / 87.5 | 81 / 88.5 / 87.5 | 80 / 89 / 75.5 | 55 / 77 / 69.5 |
| C: B and `bossAttack`, `bossSpell` x1.12 at stages 5 to 8 | 92.5 / 93 / 90 | 73 / 79.5 / 68 | 80.5 / 78.5 / 68.5 | 80.5 / 79 / 69 | 50 / 61.5 / 46 |
| D: `bossHp` 6.0 and 4.0 | 87 / 97.5 / 90 | 69.5 / 80 / 79.5 | 78 / 84 / 74 | 77 / 86 / 71 | 40.5 / 67.5 / 53.5 |

The Tusk King answers to attack, not to HP (98 % under B, 93 % under C). C is the recommendation: party S with a bag stands at the top of its band (90 to 93 %), the parties without a healer in it (68 to 80 %), and a party S that keeps its feathers at 69 to 80 %.

The plain Potion: at a share of 0.45 (now 0.3) potions alone lift party R by 6 at Lich, 6 at the Tusk King and 11 at Lord Nocturne (69, 89.5, 76.5 %) and party S by 0 to 4.5; with the whole bag the gain is 0 to 7 points. With option C and a 0.45 Potion together: party S 94.5 / 93 / 92, party R 73 / 85 / 77.5, party N 80.5 / 80.5 / 75 (bag); Astos 86 / 85.5 / 94.5 and Lich 79 / 79.5 / 92 (S / R / N).

**The user's ruling and the boss refit (2026-12-24)**

The user answered `1C 2A`: the late bosses take option C, and the plain Potion stays at 30 % ("the Potion is a field item; in a boss fight the Hi-Potion and the Phoenix Down carry a party"). Applied in `assets/data/remix/access.yaml`:

| Table | Stage 5 | Stage 6 | Stage 7 | Stage 8 |
|---|---|---|---|---|
| `bossHp` | 4.8 to 5.4 | 3.1 to 3.6 | 3.1 to 3.6 | 3.1 to 3.6 |
| `bossAttack` (x1.12) | 2.5 to 2.8 | 3.0 to 3.36 | 3.4 to 3.81 | 6.2 to 6.94 |
| `bossSpell` (x1.12) | 1.5 to 1.68 | 2.4 to 2.69 | 3.0 to 3.36 | 2.5 to 2.8 |

Chaos is held where it was fitted, as at the raise of 2026-12-23: the forms' own factors (`OWN` in `assets-src/tools/remix_enemy_types.py`) are 0.646 / 0.67 / 0.536 (HP / attack / spell; were 0.75 / 0.75 / 0.6), each moved against its stage 8 table. The Chaos fight measures 93.25 % typical and 84.75 % aggressive (93 and 84.25 before; the pins are unchanged). The stage 8 rematch bosses (`lich_2`, `death_eye`, `ashen_queen_2`, `drowned_sovereign_2`, `hollow_seraph_2`) have no factor of their own and take the refit; no reference fight measures them.

The reference bosses after the refit (in the game's files now; `skilled`, 200 seeds, the stage's bag; items as Potion / Hi-Potion / Ether / Phoenix Down a fight). Stages 1 to 4 and the random fights of every stage are as in the tables above (the refit touches bosses of stages 5 to 8 only; re-run and unchanged).

| Boss | Party S: win, s, items | Party R: win, s, items | Party N: win, s, items |
|---|---|---|---|
| the Ashen Queen and a fire lizard, G5 | 92.5 % (was 95), 46 s, 1.4 / 1.7 / 0.2 / 0.6 | 73 % (87.5), 32 s, 0.5 / 1.1 / 0 / 1.0 | 80.5 % (89), 29 s, 0.2 / 0.9 / 0.1 / 1.0 |
| the Tusk King and two sabertooths, G8 | 93 % (99), 57 s, 0.8 / 1.5 / 0.4 / 0.6 | 79.5 % (97.5), 59 s, 2.4 / 2.4 / 0.1 / 1.4 | 78.5 % (96), 50 s, 2.2 / 2.3 / 0.2 / 1.2 |
| Lord Nocturne and two bloodbones, G8 | 90 % (97), 60 s, 1.0 / 1.7 / 0.5 / 0.8 | 68 % (90.5), 65 s, 2.7 / 2.6 / 0.3 / 1.5 | 68.5 % (88), 52 s, 2.4 / 2.5 / 0.2 / 1.4 |

They are the numbers the proposal's scratch sims gave for option C. Party S stands at 90 to 93 %, the top of its band or just over it; the parties without a healer at 68 to 80.5 %. The stage 8 fights now run 50 to 65 s (the A3 fit asked for 35 to 55 s): the longest single fight is 93 s (the Ashen Queen, party S).

Pins re-baselined at the refit (guardrails; old is the value with the bag before the refit):

| Test | Pin | Old | New |
|---|---|---|---|
| `remixAtb` reference fights, party S | win %: Ashen Queen, Tusk King, Lord Nocturne | 95, 99, 97 | 92.5, 93, 90 |
| | seconds | 41, 48, 53 | 46, 57, 60 |
| `remixAtb` reference fights, party R | win % | 87.5, 97.5, 90.5 | 73, 79.5, 68 |
| | seconds | 30, 50, 56 | 32, 59, 65 |
| `remixAtb` reference fights, party N | win % | 89, 96, 88 | 80.5, 78.5, 68.5 |
| | seconds | 28, 44, 46 | 29, 50, 52 |
| `remixAbilities` Defend (2 potions): Ashen Queen | without, with | 85.5, 81.5 | 77.5, 73 |
| `remixAbilities` sustain: Ashen Queen | heals and 5 potions, no heal and 99 | 84.5, 33.5 | 78, 18 |
| Tusk King | | 89.5, 48 | 72.5, 13.5 |
| Lord Nocturne | | 83, 27.5 | 68.5, 6.5 |
| `remixAbilities` abilities off / on: Ashen Queen | win off, on; seconds off, on | 82, 86; 43.8, 40.1 | 71, 82; 48.2, 44.4 |
| Tusk King | | 83.5, 93; 58.2, 48.4 | 60, 72; 67.7, 53.5 |
| Lord Nocturne | | 76, 80.5; 64.7, 51.8 | 49.5, 64.5; 74, 57.8 |
| `remixAbilities` a line at a time: Break and Shout | Tusk King, Lord Nocturne | 85.5, 77 | 65.5, 50 |
| with Sentinel | | 85, 77.5 | 65, 50 |
| with Rage | | 87, 78.5 | 65, 56.5 |
| with Focus | | 88.5, 81 | 66.5, 53 |
| with Focus and Burst | | 89.5, 84.5 | 69, 62.5 |
| the line band's ceiling | points | +12 | +13 (Focus and Burst measure +12.5 at Lord Nocturne) |
| `remixReference` (turn-based, shares `bossHp`): Ashen Queen | win % S, R; rounds | 36.3, 77.3; 5, 5 | 24.7, 64.7; 7, 6 |
| Tusk King | rounds S, R | 7, 7 | 10, 9 |
| Lord Nocturne | rounds S, R | 8, 7 | 10, 9 |

The abilities tests give party S five plain potions and no bag, so their win rates fell further than the reference fights' (49.5 to 71 % with the abilities off): against the harder bosses the abilities are worth more (+11, +12 and +15 points; the band is -7 to +15, and Lord Nocturne sits on its ceiling).

**Selling Hi-Potions.** The user's note on the ruling: no shop sells the Hi-Potion, gold is functionally without end late in the game, so plan a way to sell Hi-Potions that is not straightforward and is a gold sink. Facts: a Hi-Potion's price is 150 G and nothing sells it; Remix item shops sell Potion, Antidote, Soft, Tent, Cabin, House and Ether; about 40 Hi-Potions lie in chests, and Steal takes them from stage 5 enemies; the grind model's gold earned by the start of a quest stage (`docs/steps_orig_base.json`, before spending) is about 45,000 G at S7, 120,000 G at S12, 580,000 G at S17 and 1.5 million G at the end. Four ways were put to the user (a rising price at the late item shops; a short shelf refilled at each main-quest boss; Matoya brews them; the desert caravan from the airship on).

**Ruled (user, 2026-12-24): Matoya brews them.** The ruling, with the user's own price:

| Point | Ruling |
|---|---|
| Who and where | Matoya, in her cave (Remix mode only; Classic is unchanged) |
| Price of a bottle | 2 Potions and 1,000 G (the option as put said 800 G; the user raised it) |
| Batch | she brews 5 bottles at a time |
| Between batches | 20 battles won before the next batch is ready |
| Selling back | 75 G a bottle, as now |
| Chaos | stays as fitted (the user gave no note that it should take the refit) |

A full batch costs 5,000 G and 10 Potions. **It is built** (factory task tf-6iju, 2026-12-24; guide: `docs/agents/remix-world.md`, "Matoya's brew"). The numbers are `assets/data/remix/brew.yaml` (read through `RemixWorld.brew`, null in Classic), the rules `src/systems/brew.ts`, the offer in the field `src/scenes/exploration/FieldBrew.ts`, the tests `tests/systems/brew.test.ts`. The decisions that task logged in the guide: the 20 battles count from the first bottle sold of a batch, and a partly sold batch refills too (bottles bought later do not restart the count, and battles won before the first bottle are not banked: at most 5 bottles every 20 battles); she brews only once she sees again (flag `A1_O_HERB_GIVEN`, after Astos, so a blind witch sells nothing and her plea and the eye's cutscene are untouched); the state is three numbers among the game flags (`REMIX_BATTLES_WON`, `REMIX_BREW_SOLD`, `REMIX_BREW_SINCE`), so a save, a load and a battle retry carry it; Classic counts no battles and writes none of them.

**The bag after Matoya's brew (factory task tf-j5cr, 2026-12-25).** `STAGE_STOCK` was checked against what a careful party can now carry, and its Hi-Potions changed from stage 4 on. Tests only: no game number changed.

| Stage | Hi-Potions before | Now | Why |
|---|---|---|---|
| 1, 2 | 0 | 0 | none in a chest yet, and she is blind |
| 3 | 1 | 1 | the brew opens after Astos, the stage's boss: the one chest bottle |
| 4 | 2 | 5 | a party with the ship sails back for one batch (5,000 G and 10 Potions, of about 55,000 G earned by then in Remix gold, before spending); the chest bottles go on the way |
| 5 | 3 | 8 | gold is no limit from here (over 150,000 G earned): a batch and a half kept, since the limit is the trip to her cave and 5 bottles every 20 battles |
| 6 | 4 | 10 | two batches |
| 7 | 5 | 12 | the airship makes the trip short |
| 8 | 6 | 15 | three batches before a last dungeon |

Potions, Ethers and Phoenix Downs are as before (a batch's 10 Potions are 600 G at any item shop). The numbers are a guess at a careful player, as the first bag was.

Re-measured (`ATB_REPORT=1`, `tests/balance/remixAtb.test.ts`, `remixAbilities.test.ts`, `remixChaos.test.ts`; same seeds). **The bigger bag changes next to nothing**, because the bag was not what limited the Hi-Potion: its cooldown is 18 s (`items.cooldown` of `access.yaml`), a boss fight's median is 16 to 65 s, and the parties drank 0.5 to 2.6 a fight from bags of 2 to 6. Only stage 4, where the bag held 2, moved at all:

| Test | Pin | Old | New |
|---|---|---|---|
| `remixAtb` reference fights, Lich, party S | win % | 75.5 | 76 (Hi-Potions a fight 1.2 to 1.24) |
| `remixAtb` every stage, G4, party S | items a fight | 0.45 | 0.47 |
| `remixAtb` every stage, G4, party N | win %, items a fight | 100, 0.41 | 99.5, 0.51 |

Every other pin measured its old value and stands: `remixAtb` on-level (G2, G5, G8), the other 23 reference fights (win % and seconds, parties S, R, N; Lich's parties R and N at 72.5 and 90 %), the other 22 every-stage rows; `remixChaos` typical 93.25 % and aggressive 84.75 % (pins 93 and 84.25, the values measured after the refit; 1.35 and 1.26 Hi-Potions a fight from a bag of 15). `remixAbilities` gives its parties plain potions and no bag, so none of its pins (Defend, sustain, abilities off / on, a line at a time, Steal) can move, and none did.

Finding for the user: **the late bosses stay where the refit left them** with the bigger bag. Party S wins 92.5 / 93 / 90 % at the Ashen Queen, the Tusk King and Lord Nocturne (the top of its 75 to 90 % band or just over it, as reported at the refit), parties R and N 68 to 80.5 %. The brew is therefore a comfort and a gold sink across many fights (attrition, which this harness does not measure: one fight at a time, full HP and MP), not a lever on a single boss fight; a boss fight would feel it only if the Hi-Potion's cooldown were shortened.

**Decisions log**

1. Party N is party S with a second warrior for the white mage (the abilities plan's 12.14 wording), so that the pair S and N differ by the healer alone.
2. The stock is a guess, written down in `STAGE_STOCK`; the result is sensitive to the Phoenix Downs (one a fight is enough), not to the count of Potions.
3. The abilities band's floor (off to on) is relaxed from -5 to -7 points: Lich measures -6 with the item step (was -4.5). A guardrail.
4. The aggressive Chaos policy measures 84.25 %, a point under the mode plan's band; pinned.
5. Not measured: attrition over a dungeon (the bag is full at every fight), stages 6 and 7 bosses (no reference fight there), a bag with Antidotes and Softs (no policy uses them), a player who saves the bag for the boss's last phase.
6. Chaos does not take the refit: its own factors are moved against stage 8's three tables (the precedent of 2026-12-23, and `docs/agents/remix-world.md`: "a Chaos change of `bossHp[8]` needs `OWN`'s `hp` moved against it"). The proposal's sims did not measure Chaos; applied to it the refit gave 86.5 % typical and 64.5 % aggressive.
7. The x1.12 factors are written to two decimals (3.36, 3.81, 6.94, 2.69): the reference fights measure what the sims gave.
8. The line band's ceiling (a line at a time) is relaxed from +12 to +13 points. A guardrail.
9. The bag after Matoya's brew (factory task tf-j5cr, 2026-12-25): Hi-Potions 5 / 8 / 10 / 12 / 15 at stages 4 to 8, the task's suggested numbers, kept because the measurement gives no reason to prefer others (the parties drink at most 2.6 a fight, held by the 18 s cooldown; smaller bags were not measured); stage 3 stays at 1. Three `remixAtb` pins re-baselined, all at stage 4 (the table above). The first bag's table at the head of this section is the bag its measurements were taken with.
