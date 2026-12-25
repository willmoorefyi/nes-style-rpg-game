# Escape run (RUN-AWAY, 2026-12-07)

User request: "escape — in [the classic games] the characters turn and run away. Can we do the same?"

## What it does

On a successful Run the living, non-stone heroes turn their backs on the enemies and scurry off the right edge of the
screen; then the end prompt shows and confirm ends the battle as an escape, as before (BattleTrigger pops back to the
field). The fallen and the stone stay where they are. A failed Run is unchanged. The battle logic (`src/battle/`) is
untouched: the run is presentation only.

- Timing, pure: `src/scenes/battle/runAwayChoreography.ts` (who runs, the stagger, the ramp, the bob, the dust, the
  cap `RUN_MAX_FRAMES`). On screen: `src/scenes/battle/RunAwayView.ts`. Wired in `BattleScene.resolveRound` (UI state
  `escaping`, between the last result line and `end`).
- About 0.4 s at the battle's own speed (four slots: 25-32 frames). It runs on the scene's `dt`, so the Battle speed
  boost (and the dev `&slow=N`) scale it. Confirm skips straight to its end. It never holds the end: nobody able to
  run, or no sprites, goes straight to the end prompt, and it can never last past `RUN_MAX_FRAMES` (120).
- Preview: `?mute=1&scenario=run_away` (Debug on the title; the scenario sets the Escape boost, so any Run succeeds,
  and B.MAG starts fallen to show who stays behind). Captures: `~/temp/ff-game/run_away/`.
- Tests: `tests/scenes/battle/runAwayChoreography.test.ts`, `tests/scenes/battle/runAwayScene.test.ts`,
  `tests/systems/DebugScenarioBattle.test.ts` (the scenario's boosts).

## Decisions

- **D-RA1, user ruling 2026-12-07: the later games' scurry, not the original's turn.** The NES original only turns the party. The user
  wants the later games' behaviour: the party actually scurries off. So the heroes go nearly together (a
  3-frame stagger in party order), turn for 4 frames, ramp to 30 px per frame over 6 frames (about three times a walk
  across the plain), bob 6 px on a 5-frame step and kick up a dust puff at each footfall.
- **D-RA2: the turn is a horizontal mirror of the ready pose.** The battle atlas has no right-facing poses and no walk
  or run cycle (`ready`, `attack`, `cast`, `hurt`, `down`, `victory` and their in-betweens and kneels, all facing
  left). The field sheets have real right-facing walk frames, but a field figure is a 48 x 96 chibi in another
  proportion and palette: swapping it in mid-battle would change the hero's look at once, which is the more jarring
  choice. Mirroring keeps the same figure. Checked on every class's ready pose (`mirror_check_*.png` in the capture
  folder): the ready poses are near-frontal 3/4 views with fists up, so a mirror reads as the same hero turned. What
  does swap sides is held gear: the white mage's staff, the warrior's shield, the lance pair's lances (which then
  point the way they run). In a 0.4 s run this does not read as wrong. The project already mirrors hero figures where
  a pose faced the wrong way (pass HF `facing_fix`). The mirror is about the body box's centre, so an oversize hero
  (the lance pair) turns in place.
- **D-RA3: a bob on the ready pose instead of a run cycle.** With no run frames, the scurry is the ready pose bobbing
  on a quick step, plus dust. Real run frames would be a user ChatGPT pack later; the view only needs a pose name
  per frame.
- **D-RA4: dust in the house style.** 15-bit colours, binary alpha, a three-lobed tan cluster with a darker rim that
  swells, then shrinks away (no alpha fade), on the 2x art grid, drawn in the fx layer.
