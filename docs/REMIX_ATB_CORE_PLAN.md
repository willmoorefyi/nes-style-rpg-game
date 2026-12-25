# Remix ATB core (steps B0, B1a and B1b of the battle system plan)

Plan, 2026-12-21, second draft (section 9 lists what the first review and the user's rulings changed). Frame and decisions: `docs/REMIX_BATTLE_SYSTEM_PLAN.md` (S1 to S10). Statuses, openings and boss tempo follow `docs/REMIX_MODE_PLAN.md` 4.2, 4.3 and 4.8 except where this plan says otherwise; its 4.1 (gauge speed), 4.4 (clock) and 4.6 (visuals) are replaced here. Not here: the new damage formulas, recovery and reload (B2), enemy types (B3), rows and stagger (B4), the heroes' side (B5), Chaos (B6), abilities, Defend, MP, item cooldowns, Active mode, the timeline.

Result: every Remix battle except the Chaos fight runs on gauges with a queue, today's damage numbers, five heroes, and the commands Fight, Magic, Item, Run. Classic is untouched.

User rulings of 2026-12-21 for this plan:

- A1. The clock runs as in the 16-bit sequels (S3): gauges fill while actions play; actions queue; a full gauge waits.
- A2. Remix actions are short, about a second: the action's name in a banner, numbers floating over the targets, a log for detail; no message holds.
- A3. The queue should cap speed: the thief line (pace 1.84 times the warrior's at level 34) gets about 1.4 to 1.5 times the warrior's actions.
- A4. Gauge speed is set by the battle on the field: rates are relative among the combatants present. Under-levelled heroes against late enemies barely get a turn; heroes back in an early area act several times before the enemies do.
- A5. First playable version: Wait behaviour only, no timeline. Active mode and the timeline follow.

## 1. Time

### 1.1 Speed is relative to the battle (A4)

- Every combatant has a **pace** `w`.
  - A hero: `agility^0.45` (4.1's compression: the level-34 thief lines 9.45, warrior 5.14, monk 6.94; level 5: 4.69 and 2.69).
  - A non-boss enemy: `ref(stage)^0.45 x personal`, where `ref(stage)` is the mean hero agility of the reference party at the stage's level (a table in `atb.yaml`, written from party S and R's stats) and `personal = clamp(agility / median agility of its stage, 0.7, 1.4)^0.45`. So an enemy keeps pace with heroes of its own stage, a little faster or slower by its own agility, and does not keep pace with heroes of another stage.
  - A boss: `tempo x mean hero pace of the stage's reference party` (the meaning of 4.8's tempo, restated on paces; start 1.0).
- The battle has one **scale** `S`, set so that the stage would be busy a target share `B` of the time if nobody waited: `S = B / (meanStage x sum of w over the living combatants)`, where `meanStage` is the mean stage time of an action (1.2). A combatant's gauge fills at `w x S x 100` points a second, so its fill time is `1 / (w x S)`.
- `S` is recomputed when a combatant falls, is revived, or is turned to stone. So a battle keeps its tempo as it thins out, and nine goblins do not act nine times as often as one.
- Fill time is clamped to 0.8 to 30 seconds.
- **Cross-stage fights** are rare and not tuned for (user, 2026-12-21): the compression and the queue give a level-34 party in a stage-2 area about 1.5 actions per enemy action and a level-5 party against stage-7 enemies about 0.66; reported, not fitted.
- **What this gives** (simulated, party R, five against four, no menu time). The cap of A3 needs a full stage: `B` about 1.5 to 1.9 gives the thief 1.52 to 1.47 actions per warrior action, with an action always on stage, a command about every 2 seconds, the warrior acting about every 13 seconds, the thief every 9, an enemy every 10, and a mean wait in the queue of 1.7 to 2.5 seconds. At `B` 0.8 the stage is busy two thirds of the time and the cap is nearly absent (1.76). Level 5 gives the same shape.
- **Large formations are slow by nature:** with one action on stage, a combatant's gap between actions is at least the number of combatants times the stage time (five against nine: the warrior about every 20 seconds). No constant changes that; B2's shorter multi-hit frames and B4's rows are the levers.
- **Thinning out:** the last enemy against five heroes acts about every 6 seconds; one against one, each about every 2.6 seconds.
- Haste and Slow multiply a combatant's own rate after the scale; they do not enter the sum (so Haste is a real gain for its target and costs the others only through the queue: about 1.23 times the actions for a thief on a full stage).
- `ref(stage)` is written from party R's mean agility at the stage's level, and the on-level checks of section 5 use party R. Bosses are left out of a stage's median agility.
- `B` is the one fitted constant (section 1.5).

### 1.2 The queue (A1)

- **Ready.** A hero whose gauge reaches 100 and who has no action waiting becomes ready and joins the ready list in fill order. The menu opens for the first ready hero; a key cycles to the next. A hero with an action in the queue is not ready and has no menu.
- **Action queue.** A confirmed hero command joins the queue. An enemy whose gauge reaches 100 joins the queue as "enemy acts" with no choice made yet.
- **The stage** takes the queue's head when it is free and plays it. At that moment (the **turn boundary**):
  1. the actor's start-of-turn tick runs (`StatusTick.startTurn`: sleep, stun, fear, the wake rolls); a lost turn plays as a short beat with its line in the log;
  2. an enemy chooses its action now (`EnemyAI` / `BossAI` with live targets; `turnNumber` is the enemy's own count of turn boundaries, from 1), after the confusion check (in Classic confusion is rolled at round start, before the tick; in Remix after it; a confused enemy that "comes to its senses" plays a lost turn);
  3. a hero's stored command is re-aimed if its target fell (`resolveActionTarget`: a random living enemy, one draw; a spell or item on a fallen ally stops as in Classic, `SpellExecutor` pass R2);
  4. the action resolves and plays;
  5. end-of-turn poison applies; `checkBossPhases`; victory and defeat are checked.
- **The gauge goes to 0 when the action ends**, so the wait in the queue and the time on stage both cost the actor. This is what caps speed (A3).
- A helpless hero (asleep, stunned) whose gauge fills gets no menu: a "lost turn" entry joins the queue for the hero.
- A hero who falls, sleeps or is stunned with the menu open: the menu closes. With an action waiting in the queue: the action is dropped at its turn boundary (fallen) or becomes the lost turn (helpless).
- A lost-turn entry whose hero was cured before its turn boundary becomes a normal ready state (the menu opens). A turn lost to fear releases a held item.
- Status durations count the owner's own turns, as in Classic, so a faster actor's statuses run out sooner in seconds.
- Victory or defeat with actions waiting: the queue is cleared, menus close, held items are released.
- A phase crossed while actions wait: the boss's next choice uses the new pattern (it chooses at its turn boundary); nothing queued is rewritten.
- **Items.** A confirmed item command holds one unit (a second hero cannot pick a unit that is held); the unit is used at the turn boundary and released if the action is dropped. Silence at the turn boundary: "is silenced!" and the unit is released (the classic rule).

### 1.3 When battle time stops (A5)

- While a list or a target cursor is open (the spell list, the item list, targeting): the gauges and the stage's next start wait; an action already on stage finishes.
- During the intro and opening line, a phase or interlude message, the end sequence, and Pause (the `start` key).
- Not on the root command menu: with a ready hero's menu open, enemies and queued heroes go on acting.
- Active mode (never stops) and its Config row come with the timeline, after B1b.

### 1.4 Stage time is a model shared by the simulation and the scene (A2)

`atb.yaml` `stage:` gives each action kind its time in frames at 60 a second. The Remix presenter plays to these numbers, and the headless clock advances by them, so the two agree by construction (a unit test drives the presenter with a fake ticker and compares).

| Kind | Frames (start) | Shown |
|---|---|---|
| Hero Fight | 54 + 6 per hit after the first (at most 78) | banner with the weapon's name; the lunge; numbers per hit |
| Enemy attack | 54 + 6 per extra hit | banner; the enemy's attack motion; numbers |
| Single-target spell or item | 66 (the caster's return starts at the effect's impact); Revive 72 | banner with the name; the effect; a number |
| All-target spell | 84 | the effect on every target at once |
| Special | 84 | as the enemy's special plays today, without holds |
| Lost turn, miss, fizzle | 30 | a word over the actor ("Asleep", "Miss") |
| Run | 60 | the escape, or "Can't run!" |

- No "X attacks Y!" hold and no result hold. A three-line log at the top shows what happened ("WAR > Ogre 212", "Ogre > THF 40", "BLM FIR2 > all 88 / 91 / 75"), newest last.
- The confirm key never skips anything in Remix (it belongs to the menu).
- The battle-speed boost (x2, x4) scales stage frames and gauge rates together, so nothing in the balance changes.
- A hero's KO keeps its classic hold and stops battle time; level-up lines appear only in the end sequence, after the battle is over; an enemy's death does not (its fade overlaps the next action). Floating numbers outlive the action that made them.

### 1.5 The fit

`B` is fitted on the headless clock so that in party R's on-level fights at stages 2, 5 and 8 the thief's actions per warrior action are 1.35 to 1.55 (their paces differ by 1.74 to 1.84). Reported with it: the stage's real busy share, the mean wait in the queue, hero and enemy actions per second, and a random fight's length.

## 2. The machine (`src/battle/remix/`, step B1a, headless)

| Module | Holds |
|---|---|
| `atbRules.ts` | the typed read of `atb.yaml` (`B`, the clamps, `ref(stage)`, the stage frames, Haste and Slow) |
| `AtbClock.ts` | battle time, paces, the scale, gauges, Haste (x1.5, 40 s) and Slow (x0.67, 30 s) in seconds, stop conditions |
| `RemixBattleMachine.ts` | state, the ready list, the action queue, command intake, held items, win and defeat, `finish` (rewards through `Rewards` and `remixRewards`, `leaveBattle`, `clearBattleState`) |
| `remixTurn.ts` | the turn boundary of 1.2 |
| `remixActions.ts` | resolving Fight, Magic, Item and Run through the classic functions; re-aiming; the item silence rule; the FAST and SLOW router (Haste and Slow instead of the hit multiplier; charges, silence and the cast line as the classic path) |
| `remixOpening.ts` | `openingFor`'s result as gauge starts: normal (random 0 to 40 % of a fill), surprised (enemies full, heroes 0), first strike (heroes full; enemy gauges frozen until every living hero's first action has started, lost turns included; Run certain until then) |
| `atbPredict.ts` | the order of the next actors, pure (used by the harness's policy and later by the timeline) |

- Each file under 250 lines. `BattleStateMachine.ts` gains nothing.
- **Called as they are:** `StatusTracker`, `StatusTick.startTurn` / `endTurn`, `enemyHp`, `Rewards`, `EnemyAI`, `BossAI`, `physicalHit`, `PhysicalAttack`, `SpellExecutor` and `SpellStatus` (their deps are callbacks), `itemCast`, `confusedCommand`, `openingFor`, `remixEnemy`, `remixRewards`, `weaponTraits`. `turnTick.runTurn` is not used (it runs start, act and end in one call).
- **Re-made in the Remix machine** because the classic versions are private or round-shaped: the item silence check, the next-action description for the presenter, Run's certain-escape window, the helpless skip, enemy spell and heal aim at the turn boundary (so no stale choice exists to re-aim), the end-of-battle clean-up.
- Enemy AI wiring (`attachEnemyAi` is private to the classic scene) is re-made for the Remix machine.
- **Bosses.** Phases at turn boundaries. A fight with a form chain (`forms` non-empty: Chaos only) goes to the classic machine and scene until B6.
- **Enemy stage.** `ref(stage)` needs each enemy's stage: from the Remix enemy file of B3a (the types script writes stages first; that part of B3a is done before B1a's fit).
- **Determinism.** One seeded source per battle (opening, machine, drops). `atbPredict` draws nothing (tested).
- **Harness.** `tests/helpers/remixAtb.ts`: `runAtbBattle(party, enemies, policy, seed)` on the headless clock, with the `sensible` policy re-made per action (the classic one decides a whole round), and menu time counted as zero (Wait behaviour).

## 3. The scene (`src/scenes/battle/remix/`, step B1b)

The classic `BattleScene` holds one UI state at a time and shares one message line between the menu and the action, so it cannot show a menu while an action plays. The Remix scene is its own set of modules and reuses the display pieces.

| Module | About | Holds |
|---|---|---|
| `RemixBattleScene.ts` | 250 lines | lifecycle, wiring, the frame loop: clock, stage, input |
| `remixMenus.ts` | 200 | the ready hero's command menu, the spell and item lists, targeting, the cycle key, Pause |
| `remixStage.ts` | 200 | the presenter: plays one action to the frames of 1.4 with the existing choreography pieces |
| `remixGauges.ts` | 100 | the gauge beside each hero's HP, READY, the waiting mark |
| `remixLog.ts` | 80 | the three-line log and the banner |
| `remixEnd.ts` | 100 | victory, defeat, escape (the classic end prompt and reward lines, reused) |

- **Reused:** `BattleDisplayManager`, the layout engine, party and enemy sprites and poses, the HP panel, `BattleFieldTargeting`, the spell and item list widgets, floating numbers, `BattleEffects`, screen shake, the run-away view, the audio events (emitted by the Remix stage with the classic event names).
- **Not reused:** `BattleAnimationController` (round flow, at its ceiling), `BattleListMenus` (reads the classic machine's command actor and reservations), `TurnList`.
- **B0's `BattleView`** is the read surface those reused display modules need: `allParty`, `allEnemies`, `livingEnemies`, and `peekNextAction()` (the display manager wires it in; it may return null). `ActionResult` and `NextActionInfo` move to `battle/types.ts`. Also reused: `ActionNumbers`, the status and action fx factories, `display.holds`, `ActiveHeroMarker`, the dev clock. Only the display modules' type imports change; the controller and the list menus keep the classic class.
- **Screen.** The log takes the message window. The command window shows the ready hero's menu (its title is the hero's name) or, with nobody ready, nothing. The party panel's five rows are about 50 px each: the gauge is a bar at the right of the HP bar on the same row, not under it.
- **Keys.** `select` cycles ready heroes; `start` pauses. Cancel at the root closes the menu and moves the hero to the end of the ready list (the gauge stays full).
- **Debug.** `remix_five_battle` runs on the Remix scene; the debug scenario runner gets a Remix counterpart of `RoundCountingBattleScene` (it counts actions). The dev clock and the speed boost feed the Remix clock's `dt`.
- `BattleTrigger` builds the Remix scene when `RemixWorld.rules` is set and `forms` is empty.

## 4. B0: foundations

1. Done: the "Enemies gain" line; `BattleTrigger`'s `openingRng` parameter.
2. `BattleView` and the display modules' type imports (no behaviour change; the classic tests stay as they are).
3. **Remix kits** (`tests/helpers/remixKits.ts`): parties S (warrior, barbarian, monk, white mage, black mage) and R (warrior, arquebusier, hunter, thief, black mage) at each gear stage G1 to G8. Level by stage: 3, 6, 10, 14, 18, 23, 29, 34 (the levels of RE1's and the placement plan's measurements, filled in between). Shops get a `stage` field in `remix/shops.yaml` (today a comment; Onrac and Gaia are G6 and G7; there is no G8 shop, so G8 adds the stage's chest pieces by name). Gear: for each slot the sold piece with the best effective number in the hero's hands (`partyAttack` with the class's weapon rules, so the barbarian takes his own families; a gun takes its stage's ammunition; the armour by absorb) that the class may equip; from G5 the party is promoted. Spells: every spell the class may learn that a shop of the stage or earlier sells. `balanceData.ts` gains a Remix mode (`RemixWorld.install` / `apply`, `remixEnemy`).
4. **The Classic replay hash:** the damage log of `runBattle` over 200 seeded fights (the four balance files' fights, 25 seeds each of eight) hashed into one test. It is re-recorded only by a change that means to alter Classic, with the reason beside the hash. The FAST and SLOW fix precedes it.
5. **The turn-based Remix reference:** RE1's six fights and two late site bosses (the Tusk King and Lord Nocturne), parties S and R at the fight's stage, 300 seeds: win rate, median rounds, damage dealt and taken per round. It is the "before" of B1a and of B2.
6. The stages of the 158 enemies (the first half of B3a: the script, the hand rows for bosses, `--check`).

## 5. Acceptance

**B1a (headless):**

1. Clock: paces and the scale as 1.1 (pinned for the kit parties); `S` recomputed on a fall; the clamps; Haste and Slow; stone freezes; gauges fill during a staged action and stop at 100; time stops only as 1.3 says.
2. Queue: a hero with a waiting action is not ready; the gauge is 0 at the action's end; an enemy chooses at its turn boundary (a test kills its intended target while it waits and checks the new aim); dropped and lost-turn entries; held items; the end clears the queue.
3. The speed cap (A3): thief actions per warrior action 1.35 to 1.55 at stages 2, 5, 8 (fitted, then pinned with a 0.05 margin).
4. Relative speed (A4), party R: on-level, a hero's mean actions per enemy's mean actions is 0.9 to 1.3 at stages 2, 5, 8; the two cross-stage fights (level 34 at stage 2, level 5 at stage 7) are reported only.
5. Length: an on-level random formation (four enemies) lasts 20 to 60 seconds of battle time with today's HP; no boss fight exceeds 6 minutes. Reported, with the turn-based reference's rounds beside it.
6. Fights (guardrails, reported and pinned at their measured values): the eight fights of B0.5 on ATB, win rate beside the turn-based one; every `bossPhases` enemy without a form chain completes a fight.
7. Openings on gauges; `openingFor` called with Classic's inputs.
8. Classic: the replay hash unchanged; no classic test edited; `remixIsolation` lists `src/battle/remix/`; `architecture.test.ts` green.

**B1b (scene):**

1. The presenter plays each kind to its frames (fake ticker); the log's lines; no hold in a Remix action.
2. A menu opens and takes input while an action plays; time stops in a list and on a cursor and not on the root menu; cycle and Pause.
3. Layout: gauges inside the five rows; the log inside its window for the longest line.
4. Browser: a random fight and a boss fight (queue during an action, a lost turn, Run, a phase message, victory with XP); a Classic fight unchanged; the Chaos fight still opens the classic scene in Remix.
5. `remixIsolation` lists `src/scenes/battle/remix/`; `npm run play`.

## 6. Order

B0 (items 2 to 6) -> B1a: rules and clock; the machine with Fight; Magic, Item, Run, statuses, the router; openings, phases; the harness, the fit of `B`, the fights -> B1b: the presenter spike (one hero Fight and one enemy attack played to the frames with the existing choreography); menus; gauges, log, end; debug; the browser run. Each ends on `npm run play`.

## 7. Risks

- **Choreography reuse.** The existing attack and spell choreographies may be tied to the classic controller's phases. The spike at the head of B1b decides between calling them and re-timing them for the Remix stage (the second costs about 300 more lines).
- **`B` near saturation.** The cap needs a busy stage; with it, an action waits about a second in the queue on average. In five against four the mean wait at the fitted `B` is 1.7 to 2.5 seconds; if it exceeds 2.5 there, the cap is taken as 1.5 to 1.65 and reported. Larger formations wait longer by nature (1.1).
- **Menu time.** The fit counts no thinking time; while a hero's root menu is open the hero's gauge is full and idle, so slow players give enemies free actions. This is the 16-bit sequels' behaviour and the reason for Pause; Active and Wait make it a choice later.
- **The Chaos fight** stays turn-based until B6: a visible seam.

## 8. After B1b (not in this plan)

Active mode with its Config row; the timeline; then B2 (formulas, recovery, reload, the retune, enemy HP by actions to kill).

## 9. What changed from the first draft

1. Real actions take 2.3 to 10 seconds because of their message holds; at the 50 to 70 % busy share first planned, the queue capped nothing (Momus). Now: short actions (A2), a busy queue, and the cap as the fitted target (A3).
2. One gauge constant could not serve stages 2 to 8; speed is now relative to the battle (A4), with one fitted share `B`.
3. The gauge resets at the action's end; a queued hero is not ready; enemies choose at the turn boundary; the turn boundary is defined step by step.
4. Stage time is a table both the simulation and the presenter read, not a guess checked against animations.
5. The scene is six modules of about 930 lines with its own presenter and menus; `BattleView` covers the display modules only.
6. B1 is split into a headless B1a and a scene B1b; Active mode, the timeline and the Config row are out of the first playable version.
7. The circular checks are gone (enemy tempo fitted to its own target; "fewer than twice"); the fights are reported guardrails; the kits have a stated rule.
8. The enemy-heal alive check is a named fix.
9. Second review (Momus): the worked numbers of 1.1 are the simulated ones (the cap needs a full stage, `B` 1.5 to 1.9); the cross-stage gap has its own constant; the heal fix was withdrawn (it exists since pass R2); the turn boundary's open points are stated; the spell frames, the view's members and the kit rule are corrected.

## 10. Settled (user, 2026-12-21)

The cross-stage gap is left as the model gives it (no second constant). Level-up lines show only after the battle.

## 11. B1a result (2026-12-21)

Built as section 2, headless; no scene uses it yet (B1b), so a Remix battle in the game still runs on the classic machine.

- **Files.** `assets/data/remix/atb.yaml`; `src/battle/remix/` (`atbRules.ts`, `AtbClock.ts`, `RemixBattleMachine.ts`, `remixTurn.ts`, `remixActions.ts`, `remixOpening.ts`, `atbPredict.ts`); `remix/enemies.yaml` gains `boss: true` (47 enemies no encounter table lists) and `stages:` (each stage's median agility over its other enemies); `RemixWorld.atb` and `RemixWorld.enemyAtb`; `remixEnemy` puts `atb` on its copies. Harness `tests/helpers/remixAtb.ts`; tests `tests/battle/remix/` (34) and `tests/balance/remixAtb.test.ts` (verify tier).
- **The fit.** `busy` (B) is 2.1, not the 1.5 to 1.9 of the simulation: real fights thin out as enemies fall, so the stage is busy 0.80 to 0.88 of the time at that value. Thief per warrior action 1.46, 1.42, 1.43 at stages 2, 5, 8 (band 1.35 to 1.55); mean wait in the queue 1.4 to 2.2 s.
- **Relative speed.** A hero's actions per enemy action on-level: 1.10, 0.92, 0.90 (band 0.9 to 1.3; the low edge at stage 8). Cross-stage, reported: level 34 in a stage-2 area 2.16; level 6 against stage 7, 0.33 (and no win).
- **Length.** A random four at stages 2, 5, 8: 16.6, 26.7, 17.6 s (the plan's 20 to 60: stages 2 and 8 are short with today's HP; B2 raises it). The longest reference fight is 70 s.
- **Deviations.** (1) A boss's pace is `tempo x ref(stage)^0.45`, the reference party's mean agility compressed, not the mean of its heroes' paces (one table instead of two; 2 to 3 % apart). (2) A fallen hero's waiting action is dropped when the hero falls, not at its turn boundary (the same result; the held item is free at once). (3) `readAtbRules` is called by whoever builds the machine, not by `RemixWorld.install` (`data/` does not import `battle/`). (4) Haste on a slowed combatant takes the Slow off, and the other way round.
- **Found.** The classic balance harness (`runBattle`) never gave enemies their data `ai`, so every boss in it only fights. The turn-based Remix reference of B0 was recorded that way; it is re-recorded with `enemyAi: true` (Astos 99.7 / 92.7 -> 75.7 / 45.3 %, Lich 86.3 / 57 -> 56.7 / 22.3 %, the Ashen Queen 96.7 / 83 -> 99.7 / 93.3 %). The Classic balance tests are left as they are (their pins were measured without it).
- **For B2.** The caster bosses are harder on ATB than turn-based with the same formulas: Astos 52.5 / 31 % (S / R), Lich 20 / 7 %, the Ashen Queen 82 / 63.5 %, the Vampire 89.5 / 96.5 %; the four others 100 %. A boss paced at the reference party's mean acts about 1.1 times per hero action, and party S is slower than party R. The levers are the boss `tempo` in `remix/enemies.yaml` (none set yet) and B2's formulas and HP.

## 12. B1b result (2026-12-22)

Built as section 3: in Remix every battle without a form chain opens `RemixBattleScene` (`BattleTrigger`); the Chaos fight and every Classic battle stay on the classic scene (`tests/systems/battleTriggerRemix.test.ts`). If the Remix scene cannot be built the trigger logs the error and runs that battle on the classic scene.

**Where it differs from section 3**

- `BattleListMenus` is reused after all: its host now asks for a three-field `ListMenuBattle` (the command actor, the living enemies, the reserved items) instead of the classic machine, so the spell and item lists are one piece of code for both scenes. The Remix reservation is the bag minus the machine's `freeItems`.
- The gauge is a 6 px bar under each hero's HP bar in the same panel row (the row has no room at the right once the HP numbers are wide). Colours: blue filling, yellow ready, white with an order waiting or acting, dark when out.
- No `remixEnd.ts`: the end sequence (victory banner with the rewards, defeat, the run-away view) is 30 lines of the scene. Level-up lines are not shown in battle (the user's ruling: after the battle only).
- A caller-ended battle (the debug runner, a scripted fight) is told the number of actions where the classic scene reports rounds.
- A hero's fall stops battle time for 30 frames. A boss's phase line shows as the banner once its action's result is on screen, with battle time stopped for the classic message time; interlude lines of a form chain do not arise (form chains are classic until B6).
- The command menu ignores `confirm` for its first 10 frames (`MENU_CONFIRM_GUARD`), so the press that sent one hero's order does not pick Fight for the next.

**Checks**

- `tests/scenes/battle/remix/RemixBattleScene.test.ts` (14): the menu opens for the first ready hero while an action plays; a second order waits and plays next; time stops in a list and at the cursor only; `select` and cancel defer; Pause; each action presented inside its stage time; a lost turn's word; Run; the phase line; victory with XP and gold; the gauge layout for five rows.
- Browser (headless, `?mute=1`, 2026-12-22; shots under `$TF_WIP_DIR/review/remix-atb/`): `remix_five_battle` (an order given during another hero's action, cycle, Pause with the clock frozen, a failed and a successful Run) and the new `remix_atb_boss` (Garland: the spell list and target, a potion, SLEP and his lost turn, the phase line at 10 s, victory at 41 s with "32 XP each, 312 Gold"); `chaos_forms` opens the classic scene. No console warnings.
- A defect found by the browser run and fixed: the two Remix battle scenarios listed spells as bare ids, which the scenario format reads as no spells (Magic was grey).

**Left for later steps:** Active mode and the timeline (next), the enemy's type and weakness in view (B3), rows (B4), the Chaos fight on ATB (B6).

## 13. Step B1c: Active mode and the timeline (plan, 2026-12-22)

Both were left out of the first playable version (section 8). The battle as built is the 16-bit sequels' "Wait" behaviour the user chose: battle time runs in the root menu and stops in a list or at a target cursor.

### 13.1 Active mode

- **Rule.** In Active mode battle time does not stop for a list or a target cursor. It still stops for the intro, a boss's phase line, a hero's fall, the end and Pause (those are not the player's thinking time).
- **Setting.** `Settings.battleMode: 'wait' | 'active'`, default `wait`, stored with the other settings (not in the save). An unknown stored value warns and gives the default, as the other fields do.
- **Config.** A third row, `Remix battle   [Wait] Active`, with the help line "Remix battles: Wait stops time while a spell or item list or a target cursor is open; Active never stops it. Pause (C) works in both." The row shows in both game modes (the Config screen is reached from the title too); it has no effect in Classic.
- **Scene.** One line: `battle.listOpen = menus.stopsTime && getSettings().battleMode === 'wait'`. The setting is read every frame, so a change takes effect in the next battle frame (the Config screen cannot be opened during a battle).
- **Machine.** No change: `listOpen` already is the only thing a list does to it. An order whose target died while the cursor was up is re-aimed at the turn boundary (built in B1a); a hero who falls while its list is open loses the menu (`RemixMenus.update` closes it when the hero is no longer ready).
- **Battle speed boost.** It scales the stage and the gauges together in both modes, as now (the older plan's "the gauge ignores the boost in Active" belonged to a clock that stopped during animations; with a busy stage, scaling only the animations would change the ratio of actions the fit rests on).

### 13.2 The timeline

- **What.** One text row along the top of the battlefield, under the message window: `NEXT` and the next 8 predicted actors, soonest first. A hero is its name in white; an enemy is `!` and its name (cut to 7 characters) in orange, so the side does not rest on colour alone. The actor on stage is first and is yellow.
- **Prediction.** `predictOrder` (B1a) from the clock: every living combatant's gauge and fill time, `waiting` = the actor on stage, then the queue's actors, then the ready heroes in ready-list order; each action taken as `meanStage` seconds. It is a model: it does not know what an enemy will choose, a lost turn, or how long the player keeps a ready hero waiting.
- **Module.** `src/scenes/battle/remix/remixTimeline.ts` (about 70 lines): `timelineOrder(machine, count)` (pure, tested without a renderer) and `RemixTimeline` (the row; redraws only when the order's text changes). `RemixBattleScene` adds it to the field layer and updates it each battle frame; it hides in the intro and at the end.
- **Not now.** Icons (an art ask), cast markers (there is no cast time before B2), a Config switch to hide enemy slots (S10 of the system plan: enemy slots show).

### 13.3 Acceptance

1. `tests/core` settings: `battleMode` defaults to `wait`, round-trips, and an invalid stored value falls back with one warning. Config scene test: the third row toggles and saves; the help line changes with the row.
2. Scene, Wait: time stops with the spell list open (exists). Scene, Active: with the spell list open and with a target cursor up, `clock.time` advances and an enemy action takes the stage; Pause still stops it.
3. Scene, Active: a hero that falls while its spell list is open loses the list, and the menu opens for the next ready hero.
4. `timelineOrder`: the actor on stage is first, queued actors follow in queue order, then ready heroes; a fallen or stoned combatant never appears; 8 entries when at least one combatant can act.
5. Over 40 seeded autoplay battles (party R against four on-level enemies, G2 and G5, orders given the moment a hero is ready), the timeline's first entry not on stage is the next actor to take the stage in at least 85 % of the actions (reported guardrail, re-baselined with its measured value; the misses are the model's limits named in 13.2).
6. Layout: the row is inside the field, under the message window, and its widest text (8 entries of 8 characters) fits the screen width.
7. Browser: `remix_atb_boss` in Active mode (the gauges move with the spell list open); the timeline in both scenarios; `npm run play`.

### 13.4 Review (Momus, 2026-12-22) and what changed

1. A target cursor did not follow its target when the list changed under it (only possible in Active): `BattleFieldTargeting` now keeps the cursor on the same id, or on the nearest one left, for enemies and allies alike. Tested.
2. Acceptance 5 as first written checked the queue against itself. It now scores the first predicted actor **beyond** the known line (the stage, the queue, the ready heroes) against the next such actor to take the stage; headless, on the machine, `tests/scenes/battle/remix/remixTimeline.test.ts` (play tier).
3. The prediction takes what is left of the action on stage (`stage.left`) for the first step, and a held gauge (first strike) counts as out of play (`AtbClock.isHeld`). Its limits, stated: an actor's choice, a lost turn, Haste or Slow running out, the scale changing when someone falls, the player's delay.
4. Config is reached from the field menu only; the row still shows in both modes (one Config screen). The scene's row count, its fall-through to message speed and its window height were two-row code and are now three-row.
5. A missing `battleMode` in stored settings is silent (every existing player); an invalid one warns. Setter: `setBattleMode`.
6. A timeline name keeps the letter that tells two of a kind apart ("Gobli B"). Font: `FONT_SIZE` (24); the widest row is 86 characters and fits the screen width (tested).
7. Items: one menu is open at a time, so no reservation changes under an open item list. Silence or confusion arriving while a list is open keeps the list (the order is settled at the turn boundary, as built in B1a).
8. Active tests reset the settings cache after each test.

## 14. B1c result (2026-12-22)

Built as section 13 with the changes of 13.4.

**A defect of B1a found by the timeline's check, and fixed.** The machine brought full gauges into its lists only when an action ended, in id order (heroes, then enemies by index), so everyone whose gauge filled during the same action queued by id, not by who filled first. With a stage that is busy 80 to 90 % of the time that was most of the queue. Two faults came out of it: the predictor, which broke ties in the same id order, was right 63 % (G2) and 50 % (G5) of the time; and a hero whose gauge filled during an action got its menu only when that action ended, behind every enemy that filled in the same action. Now the machine settles its lists on every step (a gauge joins when it fills) and the predictor lets a full gauge keep how long it has been full. The prediction is right 98.5 % (G2) and 93.5 % (G5) of the time (guardrail 90 %).

**The fit moved with it (re-baselined, `tests/balance/remixAtb.test.ts`).** Heroes no longer lose places to id order, so the fast heroes' advantage rose (thief per warrior 1.61 / 1.60 / 1.72 at `busy` 2.1, outside the band). `busy` is now **2.5**:

| | G2 | G5 | G8 |
|---|---|---|---|
| thief per warrior action | 1.45 | 1.47 | 1.58 |
| hero per enemy action | 1.18 | 1.01 | 1.07 |
| median fight, s | 16.0 | 25.2 | 16.6 |
| mean wait in the queue, s | 1.76 | 2.38 | 2.45 |
| stage busy | 0.84 | 0.90 | 0.85 |

G8's cap is over 1.55: a higher `busy` brings it down (1.48 at 3.0) but takes the wait to 2.8 s, and section 7 puts the wait first (the cap is then taken up to 1.65). The guardrail's band is 1.35 to 1.65.

The reference fights on ATB (win %, S / R; before the fix in brackets): Astos 65.5 / 43.5 (52.5 / 31), Vampire 92.5 / 97.5 (89.5 / 96.5), Lich 32.5 / 12 (20 / 7), Ashen Queen 89.5 / 76 (82 / 63.5); Garland, the pirates, the Tusk King and Nocturne stay at 100. About half of the gap to the turn-based reference at the caster bosses was this ordering fault; the rest is B2's (boss `tempo`, formulas, HP).

**Checks.** Settings and Config tests (13.3.1); scene tests for Active mode: time runs with a cursor up and a list open, Pause still stops it, the cursor follows its target, a hero put to sleep loses its list and the next menu waits out the confirm guard; `timelineOrder` and the layout; a machine test for the fill order. Browser (headless, `?mute=1`): Active mode with a target cursor up for 1.5 s, battle time moved and an enemy acted; the timeline row in both scenarios. `npm run play`.

**Not done:** the Config row has no browser screenshot (its scene test covers it).
