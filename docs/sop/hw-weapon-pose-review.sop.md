# HW Weapon Pose Review

## Overview

This SOP builds review sheets of how each classic hero holds every weapon family it can equip in battle. An adversarial reviewer checks them, data-only fixes follow, and the result is published as flat PNGs for the user. The run makes at most 2 review passes and one fix round, and it always publishes. The user's sign-off is the final gate; the internal review only decides what is ready to show.

Use it for a pass HW weapon-pose batch in a `hw-*` worktree of the FF1 game. Angles follow the handoff convention: 0 = screen-left, 90 = up, 180 = right, 270 = down.

## Parameters

- **batch** (required): Folder-safe batch name, e.g. `wp1`. Names the scratch folder `$TF_WIP_DIR/hw/<batch>/`, the publish folder `$TF_WIP_DIR/review/<batch>/` and the commit prefix `hw-<batch>:`.
- **worktree** (required): Absolute path of the git worktree to work in, e.g. `/Users/wlmmoor/personal/ff-game/.claude/worktrees/hw-p2-wrap`.
- **classes** (optional, default: `warrior, knight, thief, ninja, monk, master, white_mage, white_wizard, black_mage, black_wizard, red_mage, red_wizard`): Comma-separated class ids with an approved `<class>@hw` sheet.
- **max_review_passes** (optional, default: 2): 1 or 2. Values above 2 are clamped to 2.
- **time_budget_hours** (optional, default: 3): Wall-clock budget for the whole run.

**Constraints for parameter acquisition:**
- If all required parameters are already provided, You MUST proceed to the Steps
- If any required parameters are missing, You MUST ask for them before proceeding
- When asking for parameters, You MUST request all parameters in a single prompt
- When asking for parameters, You MUST use the exact parameter names as defined
- You MUST clamp `max_review_passes` to 2 and record the clamp in the final report

## Run-wide Constraints

These apply to every step. Paths below are relative to `worktree` unless absolute. S = `$TF_WIP_DIR/hw/<batch>/` (scratch), P = `$TF_WIP_DIR/review/<batch>/` (publish); `TF_WIP_DIR` is the work folder (AGENTS.md "Where things live").

- You MUST use absolute paths in every command, because the shell's working directory resets to the main checkout.
- You MUST NOT build new detectors, canaries, gate-calibration suites, signature schemes or review protocols during a run, because an earlier run spent a day on them and shipped nothing. Propose them in the final report instead.
- You MUST NOT revise this SOP or write a plan document during a run, because plan growth replaced work last time. Deviations go in the final report.
- You MUST stop reviewing after `max_review_passes` and publish, because unbounded review loops (ten reviews of one spec) produced no output.
- You MUST append each step's end time to `S/timeline.tsv` and compare elapsed time with the budget after each step. At 75 % of `time_budget_hours` you MUST skip to step 8 with what exists, because a partial preview the user can see beats a complete one that never arrives.
- You MUST NOT turn a failing grip into a lock or waiver to make a lint pass, because that hid visible defects from the gate last time. A lock needs a visual reason stated in the findings file.
- You MUST put every question for the user in the final report as a short numbered list. You MUST NOT record a decision as "per the user" unless the user stated it, because parked and misattributed rulings stalled the earlier run.
- You MUST do deterministic work (matrix, rendering, measurements, schema checks) with scripts, and judgment (does it look held) with a reviewer looking at images.
- You MUST keep reviewer and implementer as different subagents with separate contexts, because a reviewer that shares the author's context tends to agree with it.
- You MUST keep scratch scripts under `S/tools/`, never in the worktree, because AGENTS.md keeps scratch code out of the repo.
- You MUST NOT run `git push`, because publishing is the user's decision.

## Steps

### 1. Preflight

Confirm the worktree is clean and the baseline gates are green, then record the start time.

**Constraints:**
- You MUST check `git -C <worktree> status --porcelain` is empty, and hard stop with the listed files if it is not, because a dirty tree cannot be split into per-class commits.
- You MUST run, from the worktree: `python3 -I assets-src/gen/hero_weapon_lint.py --all` (0 errors; warnings are leads, not failures), `python3 -I assets-src/gen/hero_hw_frames.py check`, and `npx vitest run tests/scenes/battle/weapon/`.
- If any baseline gate is red, You MUST stop and report the failing gate and its first error lines. You MUST NOT start repairs on a red baseline, because the run would then fix someone else's breakage instead of reviewing poses.
- You MUST create `S/` and write `S/run.json` with the start time (`date +%s`), the HEAD sha and the resolved parameters.

### 2. Build the review matrix

A script lists every (class, weapon family) unit and picks representative weapons. No LLM counting.

**Constraints:**
- You MUST write `S/tools/matrix.py` to read `assets/data/items.yaml` (`type: weapon`, `family`, `usableBy`) and list every (class, family) the class can equip, for the classes in `classes`.
- The script MUST pick one representative weapon per distinct weapon art shape inside each family. It MUST compare every weapon of the family with the representative on art size and grip point (from the weapon atlas `assets/sprites/weapons-ai.json`) and add a second representative when they differ.
- The script MUST write `S/matrix.json` (units, representatives, per-family weapon lists) and print the totals. The expected totals today are 43 weapons, 10 families, 210 class x weapon pairs and 62 class x family units.
- If a total differs from the expected one, You MUST continue with the script's numbers and note the difference in the final report, because the item data is the source of truth.

### 3. Render the pass-1 sheets

A script renders one flat PNG per unit into `S/pass1/`.

**Constraints:**
- You MUST write `S/tools/render.py` on top of the existing composition code (`hero_hw_review.Atlas` and `hero_hw_hold`), because the sheet must show the weapon exactly as the game places it. You MUST NOT reimplement grip placement, because a second implementation would review its own bugs instead of the game's.
- Each sheet `S/pass1/<class>__<family>.png` MUST show every pose of the class with the representative weapon: one row per animation in playback order, bridge and in-between frames included, each tile labelled with its key name in a legible TTF font, magenta (#FF00FF) background, integer nearest-neighbour upscale, a 1 px ground line.
- The script MUST also write `--overview` sheets `<class>__overview.png`: each family's idle and main attack key side by side.
- You MUST check with the script that every unit in `S/matrix.json` has a sheet, and re-run the missing ones once before continuing.

### 4. Review pass 1 (fan-out)

Four reviewer subagents judge the sheets in parallel and write findings files.

**Constraints:**
- You MUST dispatch 4 subagents in parallel, 3 classes each, using the `sprite-reviewer` agent definition (`.claude/agents/sprite-reviewer.md`), batch numbers 1-4 assigned by you.
- Each prompt MUST contain only: the literal absolute paths of its classes' sheets, the rubric below, and the literal output paths `S/review1/findings_<class>.json`. You MUST NOT pass implementer notes, plan decisions or earlier verdicts, because a reviewer that reads the author's reasoning tends to agree with it.
- The rubric MUST be the following text (rubric v4, the user's weapon hand rules of 2026-12-13 with the layer by hand side, H8, the never-disappears rule, H9, the hammer carry, D-HW39, and the rule priority, D-HW38), quoted in full in every reviewer prompt:

  > Judge each sheet the way the user does: at game scale first (would a player notice it in battle?), then zoom in only to confirm. The heroes are drawn in a 3/4 front view facing screen-left: the screen-left hand is the far hand, BEHIND the body; the screen-right hand is the near hand, IN FRONT of the body. Criteria, in priority order (a higher rule is never traded for a lower one):
  >
  > R1 HANDLING. The weapon is used the way that kind of weapon is used. Swords, katanas, rapiers, knives, great swords: gripped at the hilt, blade pointing away from the hand. Axes and hammers: gripped on the lower haft, head away from the hand; may rest head-down or be planted when kneeling. Hammers on the idle and walk frames: gripped near the head (the hand just below the head), most of the haft trailing back from the hand, possibly hidden behind the body. Staffs (all six, full-length poles): at rest (idle, kneel) upright and planted; in every other frame gripped at the midpoint, with two hands where two fists are drawn, rotating about the hand, never swung from the base. Nunchaku: handle in the fist. Claws: on the fist. A weapon handled wrongly for its kind is a BLOCKER.
  >
  > R2 ONE HAND. Within one animation the weapon stays in the SAME hand on every frame; a change of hand inside an animation is a BLOCKER. Changing hands between animations is fine.
  >
  > R3 IN THE FIST. The weapon sits in the drawn fist and leaves it along the hand at a plausible wrist angle (detached, gripped by the sleeve, or 3+ px out of the fist: BLOCKER). A hand may be fully hidden behind the body and still hold the weapon (label `inf`): the weapon then emerges from behind the body where that hand would be.
  >
  > R4 LAYER BY HAND SIDE. The weapon is drawn on its hand's layer: a weapon in the screen-left hand behind the body, a weapon in the screen-right hand in front of it. Exceptions are correct where the body pivots to the viewer or both hands are held at the front (the monk and the master, e.g. `ready`, `cast_gather`), or where the holding arm is plainly drawn across the front of the torso. A weapon on the wrong layer for its hand: BLOCKER for a long weapon (staff, hammer, axe, great sword), MINOR for a short one. A weapon partly hidden behind the body because its hand is behind is CORRECT. A weapon in front of the legs, robe or knees while its hand is in front is CORRECT.
  >
  > R5 NEVER DISAPPEARS. On every frame that carries a weapon a clearly visible part of it shows. A carried weapon with no clearly visible part (hidden behind the body or its own fist): BLOCKER.
  >
  > R6 MOTION. Read each row left to right as an animation. The weapon's leading end follows a continuous arc; a jump of the leading end of more than 90 degrees between consecutive frames, without the hand itself turning, is a BLOCKER. From the opening `ready` frame into the animation: the hand may change (the weapon then simply appears in the other hand at the animation's angle); with the same hand the blade must not flip direction. Each cell label shows the weapon's angle to help. Accepted: the one-frame change between a planted rest hold and its neighbouring frame.
  >
  > R7 GROUND. More than 4 px below the ground line on a non-drop frame: BLOCKER. 1-4 px: not a defect, do not report. A blade tip or weapon head resting on the ground is correct.
  >
  > R8 FACE (lowest priority). A weapon crossing the face, hat or hood: MINOR at most, never a BLOCKER, and never a reason to move the weapon to another hand or off its layer.
  >
  > Size: swords default size; hammers and axes 1.5x: MINOR.
  >
  > ACCEPTED BY THE USER, never report: weapons across the legs with the hand in front (red mage cast / hurt, red wizard hurt); a blade kneeling with its tip on the ground in front; axes and hammers upright for the knight only when kneeling and resting on the ground for others; the white wizard's kneeling hammer across her knees; dips of 4 px or less under the ground; the pole touching the chin, hat brim or face edge on `slash_b1` or `slash_wind`; staffs using the one-handed slash animation (no two-handed staff art); a staff half hidden behind the body on `defend` / `offhand` (but not fully hidden); the weapon changing hands between the opening `ready` frame of a row and the first frame of the animation proper (for example `ready` -> `cast_gather`): that is a change between animations, which the user allows; the black mage's and black wizard's weapon turning on the walk (knife, katana, claw).
  >
  > Severity: BLOCKER = a player would notice at game scale. MINOR = visible only when zoomed or arguable. Do not measure and report pixel depths that the rubric says to ignore; do not act as a detector.
  >
  > Angles in the cell labels: 0 = screen-left, 90 = up, 180 = screen-right, 270 = down; heroes face screen-left. Labels: key, drawn angle, F / B = weapon in front of / behind the body, L / R = the animation's weapon hand (lead = screen-left, rear = screen-right), inf = inferred grip (hidden hand), gN.NN = grip fraction (staff midpoint, hammer carry).

- Each findings file MUST hold `sheets_read` (every sheet path opened), at most 15 rows per class, most severe first, each `{class, family, key, defect, severity: BLOCKER|MINOR, fix_class: DATA|ART}` with a one-sentence defect, and a verdict per (class, family): `PASS`, `PASS_WITH_NOTES` or `FAIL`.
- The prompt MUST tell the reviewer to Read every sheet image, because a verdict from metrics or lint alone is invalid.
- You MUST validate every file with `S/tools/check_findings.py` (valid JSON, required fields, allowed values, row cap, a verdict for every unit, every unit's sheet in `sheets_read`). An invalid or missing file follows Failure Handling.
- You MUST merge the files with the same script into `S/review1/findings.json` and print the verdict and BLOCKER counts.

### 5. Fix round

Data-only fixes for BLOCKER rows with `fix_class: DATA`, applied and committed one class at a time.

**Constraints:**
- If pass 1 has no DATA BLOCKER, You MUST skip to step 8.
- You MUST write every ART row, and any BLOCKER a data edit cannot fix, to `S/needs_art.md`. You MUST NOT redraw pixels unless the user asked for redraws in this batch, because hand redraws need the user's art review.
- You MUST dispatch one implementer subagent per affected class, in parallel (not a `sprite-reviewer`). Each gets its class's BLOCKER rows and its sheets, may inspect with the zoom tools in the tools repo's `hw/` (`~/personal/terminal-fantasy-tools/hw/`: `rwkeys.py`, `zoom.py`), and writes only `S/fix/<class>.patch` against HEAD plus `S/fix/<class>.md` (one line per row: the edit and the visual reason). It MUST NOT write in the worktree, because parallel edits to the shared recipe and atlas collide.
- Allowed edits: grip rows in `assets-src/gen/hero_hw.yaml` (`at`, `angle`, `lock`, `z`, `stow`, `kind`), bridge rows (`angle`, `z`, `stow`, `lock_reason` only), hold overrides in `assets/data/weapon-motion.yaml` `idleHold.classes`.
- You MUST then, for one class at a time: `git apply` the patch; stamp new locks (`stamp.py <cls> HEAD <keys>`); run `python3 -I assets-src/gen/hero_hw.py approve <cls>` and `python3 -I assets-src/build_assets.py battle_ai`; register the changed frames with `python3 -I assets-src/gen/hero_hw_frames.py write --batch hw-<batch>-<cls> --pre-root <pre-state dir>`; run lint, the manifest check and the weapon tests; commit `hw-<batch>: <cls> grip fixes` with a pathspec.
- You MUST NOT edit the digests in `hero_hw_frames.json` by hand, because the manifest's own writer is what keeps it explainable.
- You MUST commit after each class, because a 33-hour uncommitted worktree could not be split or reviewed.
- If a class's patch does not apply or its checks go red, You MUST restore that class's files (`git checkout -- <paths>`), list the class in the report, and move to the next class.

### 6. Gates after the fix round

Run the full per-merge gate on the fixed tree.

**Constraints:**
- You MUST run lint (0 errors), the manifest check, `npx vitest run tests/scenes/battle/weapon/` and `npm run play`.
- If a gate is red because of a fix, You MUST fix it within the same data scope or `git revert` that class's commit, then re-run the gates. You MUST NOT proceed to other work on red, because a red tree makes every later render untrustworthy.
- If the gates are still red after one fix-or-revert cycle, You MUST revert all fix commits of this run, list them, and go to step 8.

### 7. Review pass 2

A fresh reviewer checks the pass-1 blockers and every changed frame.

**Constraints:**
- You MUST skip this step if pass 1 had no BLOCKER, or if `max_review_passes` is 1.
- You MUST re-render only the changed units into `S/pass2/` with `S/tools/render.py`.
- You MUST dispatch ONE fresh `sprite-reviewer` subagent that did not take part in pass 1. Its prompt holds the pass-2 sheets, the rubric, the pass-1 BLOCKER rows (`S/review1/findings.json`) and the output path `S/review2/recheck.json`. You MUST NOT pass `S/fix/*.md`, because the reviewer must judge the image, not the stated intent.
- The reviewer MUST mark each pass-1 BLOCKER and each changed frame `FIXED`, `NOT_FIXED` or `NEW_DEFECT` in that file; you MUST validate it with `check_findings.py --recheck`.
- You MUST NOT start a third review pass or a second fix round, because the cap is what guarantees output. Every NOT_FIXED and NEW_DEFECT row becomes a known issue.

### 8. Publish for the user

⚠️ MANDATORY OUTPUT STEP. This step always runs, even with blockers left or the budget spent.

**Constraints:**
- You MUST render the final sheets from the current atlas with `S/tools/render.py` straight into P: `<class>__<family>.png` for every unit and `<class>__overview.png` per class.
- P MUST be ONE flat folder: no subfolders, no GIF-only content, no scratch files, because the user's review format (AGENTS.md "Sprite review files") requires it.
- You MUST write `P/README.txt` with a script from the findings files: a per-class table (verdict per family, blockers fixed, known issues, needs art, UNREVIEWED units) and how to preview in the game: `http://localhost:<port>/?mute=1&weapons=1&scenario=hw_classic12` (also `_2`, `_3`), with a dev server started from the worktree on a free port other than 5173, 5185 and 5191.
- You MUST check with the script that every unit in `S/matrix.json` has its PNG in P before reporting.

### 9. Commit and report

Leave the work committed locally and report.

**Constraints:**
- You MUST commit any remaining tracked change in small `hw-<batch>:` commits and confirm `git status --porcelain` is empty.
- You MUST report: units reviewed, verdict counts, fixes made (class, key, commit), known issues, the needs-art list, wall time per step from `S/timeline.tsv`, deviations from this SOP, and the numbered questions for the user.
- You MUST report the publish folder path P and not paste the README content, because the user reads the folder.

## Failure Handling

- A reviewer that returns no file or an invalid one is re-run once with the validation error. If it fails again, its classes are marked UNREVIEWED in the README and the run continues.
- An implementer whose patch is missing or does not apply is re-run once against the current HEAD; then its rows become known issues.
- A class whose fix breaks a gate is reverted (`git revert`) and listed in the report.
- A render script failure is fixed in `S/tools/` once; units that still fail are listed as not rendered.
- The run never ends without step 8.

## Examples

### Example 1: Default batch

**Input:** batch `wp1`, worktree `/Users/wlmmoor/personal/ff-game/.claude/worktrees/hw-p2-wrap`.

**Expected behavior:** 62 unit sheets in `S/pass1/`, 4 parallel reviews, data fixes for DATA BLOCKERs committed per class, one fresh recheck, and P holding 62 unit PNGs, 12 overviews and `README.txt`.

### Example 2: Budget runs out

**Input:** batch `wp2`, `time_budget_hours` 1.

**Expected behavior:** after step 4 the run passes 45 minutes, skips steps 5-7, publishes the pass-1 state with the findings in the README, and reports the skipped steps.

## Troubleshooting

### Sheets show no weapon

The composition reads the built atlas. Rebuild with `python3 -I assets-src/build_assets.py battle_ai`; in the browser, the URL needs `&weapons=1`.

### A reviewer gives an angle that looks wrong

Reviewers sometimes use another angle convention. Check every angle against a 6x render (`rwkeys.py`) before writing a row.

### The manifest writer refuses a frame

It refuses unexplained frames. Check that the batch entry names the class's edited rows; if the edit moved body pixels, the fix is out of data scope and goes to `needs_art.md`.
