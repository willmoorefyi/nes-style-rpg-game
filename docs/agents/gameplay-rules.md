# Classic rules of the original, Boosts, Game Over, escape run

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### Classic rules of the original (pass CG, `docs/CLASSIC_GAPS_PLAN.md`)

The NES original's facts behind them are cited in the plan (DIS: the disassembly; MECH: the mechanics FAQ; both in the bibliography, `docs/orig-facts/facts.md`).

- **The manifest.** `assets/data/orig-manifest.yaml` lists the original's content: the 80 gear, the consumables, the key items,
  the 64 spells with their learn lists, the 128 bestiary enemies and the music tracks.
  - Each row is mapped to a game id. `tests/data/origManifest.test.ts` fails on any absent row.
  - New gear without a counterpart in the original goes in that test's `ADDED_GEAR` list.
- **Statuses after a battle.** Only dead, stone and poison leave a battle, one of them, by dead > stone > poison; a
  0-HP member counts as dead (`StatusTracker.leaveBattle`, called in `BattleStateMachine.finish` and on save load).
  - A mid-battle dispel (`clearBattleState`) leaves ailments alone.
  - MUTE blocks the Item command, consumables and worn items alike.
  - A paralysed hero recovers at 25 % per turn, and a sleeping hero wakes when rand(0..80) < its max HP.
- **Enemy touches.** `attackStatus` rolls once per connecting hit: max(1, 100 - magic defence) out of rand[0, 200]
  (`src/battle/attackStatus.ts`). A hero whose armour covers the status's protection category is missed.
  - A party that is all fallen or stone is defeated.
- **Ambush and first strike.** Only random battles that can be run from roll (`src/battle/openingRound.ts`,
  `TriggerOptions.random`). A formation's rate is the highest `surprise` of its enemies (`enemies.yaml`, default 4).
- **Field poison.** 1 HP per step, never below 1, on every map; on the world map only on foot (`fieldPoison.ts`).
- **Spells and charges.** `spells.yaml` `learnBy` is the original's per-spell list, and `canLearn` honours it for the classic
  classes and their copies; the other homage classes keep the level rule. `classes.yaml` `maxCharges` (4) caps the
  Knight, the Ninja and their copies.
- **CONF.** It confuses enemies (`src/battle/confusion.ts`): 25 % recovery each turn, else FIRE on a monster of its own
  side.
- **Gear.** The original's 16 missing items are in their chests of the original (facts §10, the randomizer's table) (`tests/data/cgChests.test.ts`). The Ice Armor's chest is
  a monster-in-a-box (`MapNPC.guard`, `FieldNpcActions`).
- **Music.** `assets/data/music-map.yaml` gives the track by NES place group, and on the world map by vehicle.
  `src/scenes/exploration/fieldMusic.ts` resolves it every free field frame.
  - The cutscene step `{type: music, track}` plays a track until the cutscene ends.
  - The field menu plays `menu`, and the end card plays `ending`.
  - A key item reaching the bag plays `keyitem` once (`fieldMusic.ts`'s `tick`, which watches the bag: `keyItemWatch.ts`); the field's track waits 3.2 s and returns, under the dialog if it is still open.
  - The 11 new songs were `assets-src/audio/songs_{travel,caves,halls,heights,story}.py`; `songs_caves.py` and `songs_halls.py` are gone since music tranche 6 and its tidy (`docs/MUSIC_PLAN.md` 15): the live `cave`, `volcano` and `temple` are `songs_depths.py` and `songs_lairs.py`, the old ones are kept unregistered in `songs_legacy_depths.py`. Since music tranche 3 (`docs/MUSIC_PLAN.md` 9) `menu` and `opening` are `songs_front.py` (with `title`), `shop` and the inn's jingle `inn` are `songs_rooms.py`; the old four are kept unregistered in `songs_legacy_front.py`. Since tranche 5 (`docs/MUSIC_PLAN.md` 10) `overworld`, `ship` and `airship` are the SNES-route songs of `songs_travel.py` (the old three unregistered in `songs_legacy_travel.py`), and `keyitem` (`songs_jingles.py`) is the key-item fanfare.
- **Piranha.** Bestiary 51 (NES CARIBE) is the user's own ChatGPT render since 2026-12-02 (EF-H:
  `gen/user_art/piranha/`, recipe in `gen/monster_user.yaml`, a small floating sheet, rig `anim/monsters/piranha.yaml`
  with `kneel: {source: ai}`, `monster_scale.yaml` `{scale: 2, tex: 2, smooth: [despur, edges]}`); the red_piranha
  palette swap is gone and `monsters.yaml`'s only variants are pass CS's four site bosses (below). So the silver piranha reads as the smaller kin, the
  red piranha is shown at 2.5 (Scale2x, its sheet untouched; open for the user's veto). Its pack is the tools repo's
  `specs/piranha_pack/`.

- **FAST and SLOW (fixed 2026-12-21, found by pass TD).** They wrote an `agility` buff that nothing read, so they did nothing. They now drive the original's hit multiplier (`HIT_MULT`, `hitsUnder` in `CombatStats.ts`; facts "Buffs/debuffs"): FAST doubles the target's hits (two casts are still x2), SLOW and SLO2 take an attack down to one hit; both end with the battle and work for either side. Lich, Astos, the Clay Golem and Chaos cast FAST on themselves, so those fights are harder: the Chaos win bands were re-baselined (typical 94.8 -> 61.5 %, aggressive 91.8 -> 56.8 %; the test's policies never cast FAST for the party); the other balance bounds held. `tests/battle/hitMultiplier.test.ts`.

### Boosts (pass CHT)

Player-side "cheats" in the Pixel Remaster style: field menu > **Cheats** (QF, playtest 2026-11-22: the user looked
for "cheats" and missed the old "Boosts" label; the screen is titled "Cheats (Boosts)", its first rows read "Gold
multiplier" and "XP multiplier"; `src/scenes/BoostsScene.ts`, lazy `boosts`;
up / down move, left / right change and stop at the ends, confirm steps forward and wraps, cancel closes). Rules and
steps live in the pure `src/core/Boosts.ts` (no PixiJS); the values are `Game.boosts`.
- **Options** (defaults x1, Escape Off): Gold and XP multipliers x0 / x0.5 / x1 / x2 / x3 / x4 (the x0.5 steps go beyond
  the user's "x0 to x4"); Encounters Off / x0.5 / x1 / x2; Battle speed x1 / x2 / x4; Walk speed x1 / x2; Escape
  Off / On.
- **Hook points:** gold and XP in `BattleStateMachine.finish` (`BattleConfig.boosts`, `scaleReward` rounds down: x0.5
  of 7 G is 3 G; the victory line shows the boosted numbers, `BattleTrigger.onBattleEnd` grants them); the encounter
  rate in `ExplorationScene` (`EncounterSystem.setRateMultiplier(mode x boost)`; Off rolls no random battle, scripted
  and boss battles still start); battle speed as one time scale on `BattleScene.update`'s `dt` (messages, waits and
  animations); walk speed in `PlayerController.speedBoost` (on foot, ship and canoe; **not the airship**, user ruling
  2026-11-22: it flies at its own `AIRSHIP_SPEED` 3.0 x walking, `src/entities/AirshipMode.ts`, raised from 2.0 by QF;
  measured at QF on the M4 Pro: 15 tiles/s, top-down no placeholder chunk, Mode 7 full 0 late draws and frame p95
  9.8 ms, low 7 late draws as at 2.0, p95 10.1 ms); escape in the Run check of
  `BattleStateMachine.executeCommand` (certain, but `canRun` false still refuses: bosses, the Chaos form chain).
  `BattleTrigger` passes `battleBoosts(game.boosts)` in the scene config.
- **Storage:** per playthrough in the save (v3, `SaveData.boosts`, `parseBoosts`; a v1 / v2 save loads the defaults,
  a malformed value logs and takes its default). A new game (`Game.resetState`) starts from the defaults; a battle
  retry keeps them (`restoreState` without `boosts` leaves them, they cannot change in battle).
- **Indicator:** any value off its default shows `BOOST G x4 ENC Off ...` (`boostSummary`) at the bottom right of the
  field menu's party panel (`PartyPanel.setBoostTag`).
- **Verifier:** the progression verifier and the curve model (`src/progression/`, `questCurve.ts`) assume the default
  rates and never read the boosts; balance tests (`tests/balance/`) run without them. Leave them so.
- **Tests:** `tests/core/Boosts.test.ts`, `tests/battle/boostsBattle.test.ts`, `tests/systems/boostsSave.test.ts`,
  `tests/scenes/BoostsScene.test.ts`, `tests/scenes/boostsField.test.ts`. A game mock that reaches the field menu, the
  field update or a battle trigger needs `boosts: defaultBoosts()` (`createMockGame` has it).

### Game Over

`GameOverScene` offers **Retry Battle** and **Return to Field** (both restore the pre-battle snapshot `game.battleRetry`; Return to Field puts the party where the fight began with no battle queued), then Load Game and Title. With no snapshot only the last two show. `retryAdvice()` (`src/systems/BattleRetry.ts`) calls the party weak when anyone was fallen or under 25 % HP; then a hint shows and the cursor starts on Return to Field.

### Escape run (RUN-AWAY, `docs/RUN_AWAY.md`)

A successful Run plays the escape run before the end prompt (UI state `escaping`): the living, non-stone heroes turn (a horizontal mirror of the ready pose about the body box; the atlas has no right-facing or run frames) and scurry off the right edge nearly together with a quick bob and dust (user ruling 2026-12-07: the later games' scurry, not the original's turn only). Pure timing `src/scenes/battle/runAwayChoreography.ts`, view `RunAwayView.ts`; on the scene's `dt` (the Battle speed boost scales it), confirm skips it, capped at `RUN_MAX_FRAMES`; a failed Run is unchanged and `src/battle/` is untouched. Preview `?mute=1&scenario=run_away` (a scenario may set `boosts`, e.g. `{ alwaysEscape: true }`). Tests: `tests/scenes/battle/runAwayChoreography.test.ts`, `runAwayScene.test.ts`.
