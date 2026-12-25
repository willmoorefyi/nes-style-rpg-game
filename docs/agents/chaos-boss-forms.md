# Boss forms and the Chaos fight (pass C)

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### Boss Forms and the Chaos Fight (pass C)

Chaos is a four-form fight (`docs/CHAOS_FORMS_PLAN.md`, rulings D-U2/D-U3; C7 fix round `docs/CHAOS_FIX_PLAN.md`):
one shared HP pool (**20000**, user ruling U-3, which overrides D-U3's 6000 and U-1's 12000) with form swaps at
0.70 / 0.40 / 0.15, F1 the Sovereign (`chaos`, the atlas sprite), F2 the Orrery (`chaos_orrery`), F3 the Last Horizon
(`chaos_horizon`) and F4 the Core Laid Bare (`chaos_horizon_core`, F3's art with `colossusVariant: {core: open}`).
- **Data:** `BossPhase.form` (the record to become) and `BossPhase.interlude` (a script id in
  `assets/data/battle-interludes.yaml`; a non-form phase may name one too: F3's 0.25 phase plays `chaos_crack`). Form
  records have `formOf: chaos` and no `num` (the bestiary lists them as sub-entries of Chaos), `colossus: <art id>`
  and, for F3 only, `slam: {targets: 2}` (one physical attack on two heroes; the `slam` AI action). Logic in
  `src/battle/bossForms.ts` (phase buffs removed, the queued Chaos command re-chosen), the single HP write path
  `enemyHp.ts`, and `slamAttack.ts`. A scenario `enemyAi` override is dropped at the first form change. Retry restarts
  at F1 (D-U8).
- **Floors and gated phases (C7, `CHAOS_FIX_PLAN.md` 2.4 M1-M3):** a boss phase is **gated** when it has `form` or
  `interlude`. Every gated phase has one rounding rule: its floor and its reach are both `f = ceil(t x pool)`, at
  t = 0.70 / 0.40 / 0.25 (F3's crack) / 0.15; at pool 20000 that is 14000 / 8000 / 5000 / 3000 (the current example
  only; the formula is the rule). While a gated phase is uncrossed, HP never drops below the floor of the highest one;
  the phase is reached at `hp <= f`. A reached form phase changes the form right after the action; a reached non-form
  gated phase (the crack) is crossed by `checkBossPhases` at the **next round start**, and only then does the 0.15
  floor apply, so the crack always plays before F4. Phases without an interlude keep `hp / pool <= t` (Garland, the
  Seraph unchanged).
- **Arrival turn (M6):** a form phase with `arrivalTurn: true` (only allowed together with `form`; F2-F4 set it) puts
  the new form's action at the front of the queue right after the change (re-chosen queued slots draw the RNG first),
  if a hero lives. So every form acts at once, even when it appears late in a round.
- **Round-start change (M4):** a form reached by a direct HP write is changed by `prepareRound` (no arrival); the
  result is the public getter `BattleStateMachine.roundFormChange` (cleared at the next `prepareRound`), and
  `BattleScene.executeRound` plays its interlude before the round's first announcement.
- **HP writes (M5 and 2.4):** `setEnemyHp` writes `max(hp, min(floor, currentHp))`: damage from above a floor stops
  at it, but a write never lifts HP up to a floor (C7-N1). Two semantics for probes: (a) a direct write
  `enemy.currentHp = n` (stress case: writing 1 at the command phase gives i1 at that round's start, i2 and the F3
  arrival after the first action, the crack at the next round start, then i3 and the F4 arrival, each once); (b)
  `setEnemyHp(enemy, n)` clamps at the current floor, so each nudge moves **one form**. Use (b) to step through the forms.
- **Music (music tranche 2, `docs/MUSIC_PLAN.md` 12):** the fight's track is the records' `music` (`chaos` on F1 and F2,
  `chaos_final` on F3 and F4; `src/systems/battleMusic.ts`). `chaos_i2` switches to `chaos_final` by a `music` step right
  after its swap; `chaos_i3` has none (F3 and F4 share the track). A form change to a record with another track needs that
  step (`tests/data/interludes.test.ts`).
- **Run:** `canRun` is false for a battle with a form chain unless its `bossConfig.canRun` says otherwise
  (`BattleTrigger`, D-C7-6).
- **Stats (B3-20k, re-tuned by pass S1's S1-5 for pass EQ's gear of the original, `tests/balance/chaos.test.ts`):** all four
  records hp 20000; defense 140 / 200 / 180 / 150 (was 100 / 160 / 140 / 110), agility 22 (roster rule) / 160 / 160 /
  160, attack 60 / 60 / 45 / 55 (was 50 / 50 / 35 / 45) (F1 / F2 / F3 / F4; strength and vitality derived by the
  rosterData rule). Measured at level 40 (typical / aggressive policy): win 94.8 / 91.8 %, median 13 rounds, every form
  acts >= 2 times in 98.4 / 98.1 % of wins, median party hit 554 / 540 (U-3 target >= 500). The level cliff
  (35 / 38 / 42 / 45) is reported, not pinned: at 42+ F1 mostly acts once.
- **View:** a colossus form bypasses the layout engine and draws in the `colossus` layer (between `bg` and `ui`,
  `BattleLayers`) through `ColossusView` / `ColossusPoseController` (`src/scenes/battle/colossus/`; timelines in
  `colossusChoreography.ts`: breathing, glow pulse 1 <-> 0.7, slam, beam, cast, hurt flash, dying). An invisible proxy
  at `targetRect` stands in for the enemy sprite (numbers, cursor, status row, fx, melee point). Interludes
  (`formInterlude.ts`: message, flash, shake, tint, fade, dissolve, swap, rise, pose, variant, pan) play at each
  change; while F3 / F4 show, the `bg` is dimmed to 0.6 (reset on victory, defeat, retry and the next battle).
  Textures load at battle start (`ColossusArt`, F2 released after its swap) and are destroyed at battle end.
- **Orrery orbits (EF-E):** F2's four orbs travel its two gold rings. Layer kinds `orb`, `orb_glow` (`<orb>_glow`,
  additive by kind) and `ring_back`; the yaml's `rings` (fitted ellipses: centre, axes, tilt, dir) and `orbits` (ring,
  phase0, period_ms; A 9 s, B 7 s, opposite ways) go into colossus.json (`colossusOrbits.ts`). Draw order: ring_back <
  far orbs (sin t <= 0) < body < near orbs < glow; the orbit clock holds while an interlude poses the form. The art is
  cut offline by `gen/colossus/chaos_orrery_orbs.py` (no model) from `_retired/chaos_orrery_v2`. Tests:
  `tests/scenes/battle/colossusOrbits.test.ts`, `colossusContract.test.ts`.
- **Arena:** `assets/backgrounds/rim.webp` (staged by `tools/stage_rim.py`; `rim_floor.webp` is committed but unused).
- **Scenarios:** `chaos_forms` (F1 -> F4; the `&chaos_party` anchor is a **level-40** party, user ruling U-2:
  KNGT / NINJ / MSTR / WWIZ, max HP 666 / 420 / 586 / 303), `chaos_final` (F3 alone, poison + blind preset for the
  status row; with `&enemyAnim=loop | step`), `chaos_interlude_1..3` (start on the form before interlude N; `&slow=N`).
  The debug key `enemyHp: {<index>: <fraction>}` starts an enemy at `ceil(fraction x stats.hp)`, a fraction of its own
  pool (an unknown index or a fraction outside (0, 1] logs `console.error` and is dropped). Presets, each just above
  the next floor at any pool: `chaos_interlude_1` F1 at 0.705, `_2` F2 at 0.405, `_3` F3 at 0.155 (the crack plays at
  the first round start, then the next hit reaches i3), `chaos_final` F3 at 0.26; each reaches its interlude within 2
  rounds.
- **Bestiary:** the three form records are sub-entries listed right after "128 Chaos", in chain order ("128 Chaos
  (Orrery)", "128 Chaos (Horizon)"), sharing number 128; the title total counts top-level entries only (150: the original's 128 plus pass CS's site bosses, 129 Grave Warden .. 150 Jarl Hrimgar, each its own entry, `docs/CLASSIC_SITES_PLAN.md` D-CS8). **Site-boss looks (CS-L30, user ruling 2026-12-06, option A+C):** each site boss (`baseEnemy`) wears its own sheet, a `monsters.yaml` palette `variant` of its base's sprite (one or two ramps, 15-bit) at a scale in `monster_scale.yaml` big enough to read above its escorts (A1 about 1.2x: 2.4 for a scale-2 base, 2.95 for a 2.5 one, exactly 3 would leave the tier layout rule; CS-2's Barrow King 2.95 and Gloam Gaoler 3.5 on scale-2 bases, CS-L47), smoothed by the EF rule; `tests/data/siteBossLook.test.ts` pins the ramps, the scales, each boss's height over its escorts and each boss fight's `formationFits`. F4 is not an
  entry: it is the Horizon entry's last pages (F3 stats, info, lore, then F4 stats and info, title "128 Chaos (Core)",
  preview `colossus/chaos_horizon_core/preview.png`). In `mode: seen` a sub-entry and the F4 pages show `???` until
  `SEEN:<id>` is set at the swap. All four stand on the `rim` background, and a form phase's line reads "At 70% HP
  becomes the Orrery" (`templates.phaseForm`, `formTitles`). Deep links: `?bestiary=chaos | chaos_orrery |
  chaos_horizon | chaos_horizon_core` (the last opens the Horizon entry on F4's first page).
- **Tests:** `tests/battle/bossForms.test.ts` (synthetic pool 6000 / 6001 by design), `tests/balance/chaos.test.ts`
  (22 tests: the 2.5 bounds for both policies plus two invariants, the crack before F4 and the chain order), and the
  C7 scene tests (`roundFormChange`, `colossusNumbers`, `colossusSlamMotion`, `colossusStatusRow`,
  `colossusTargetLabel`, `spawnOverlap`, `enemyAnimPreviewColossus`, `bestiarySceneForms`). Full suite at C7: 258
  files, 4962 tests.
- **View fixes (C7):** numbers on a colossus use a light outline (`FLOAT_OUTLINE_LIGHT` 0xf8f8f8, crit
  `FLOAT_CRIT_ON_DARK`); the slam dips 48 / drops 40 px (clamped per form by the border rule: F4 dip 5) and says
  "Chaos slams down!"; colossus status icons are 36 px on a dark plated 44 px row; the colossus target label has a dark
  plate; the i2 fade covers the field rect only; numbers of one `spawn` call never overlap; `&enemyAnim=loop` moves a
  colossus whose view became ready late; i1 reads "The Sovereign's robe flares and burns away!" with two orange flashes.
