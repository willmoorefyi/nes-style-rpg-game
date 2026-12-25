# TODO (feature backlog)

Items the user asked for that have no plan yet. Each needs a planner (plan doc, momus review) before agents build it.

## T-1: "Mode 7" airship flight view (user, 2026-11-19)

> **For the owner's review (closeout, 2026-12-13; T-9 below):** this entry looks stale. Mode 7 shipped
> (`docs/MODE7_PLAN.md`, `src/scenes/mode7/`), and the brief still names a 192x192 world. Left as written.

**Want:** when the airship takes off, the field switches to a perspective view like the later 16-bit Final Fantasy
airships. The world map is drawn as a ground plane tilted away from the camera, so the land curves back toward a
horizon as you fly, with a sky band above it. Landing returns to the normal top-down view.

**Planner brief** (write `docs/MODE7_PLAN.md`; this is a significant change):
- **Rendering.** How to draw the tilted, curved world in PixiJS 8:
  - candidates: a mesh or shader that maps the 192x192 world (its compiled chunk textures) onto a perspective plane with a curvature term, versus per-scanline affine strips like the SNES;
  - the cost of streaming the chunk textures;
  - the frame budget on this machine;
  - nearest filtering at distance, or mipmaps / fog.
- **Camera and controls.** Turning versus the classic 4-direction movement:
  - does the view rotate with the heading, or keep north up;
  - speed, the take-off and landing transitions (tilt in and out), and the zoom and altitude;
  - how the airship sprite sits in the view (it will need the front and back views, see T-2).
- **Gameplay rules that must not change:**
  - `fieldRules` (landing only on grass, `canLand`), encounters (none while flying), the save position, and `CANT_LAND`;
  - the verifier's model (`src/progression/`) is unaffected, because it is only a view.
- **What shows in the view:** the landmarks and towns (their art) drawn as upright billboards or flattened into the plane; the parked ship; clouds and shadows.
- **Fallback.** A setting or `?mode7=0` to fly in today's top-down view; a low-end and WebGL-context-loss path.
- **Tests:** the pure maths (projection, the inverse for picking the landing cell) without PixiJS, plus browser checks.
- **Tranches, risks, file-size limits** (`ExplorationScene.ts` is near its ceiling: put this in a new module under `src/scenes/exploration/` or `src/rendering/`).

## T-2: airship front and back views (user, 2026-11-19) ✅ done 2026-11-22 (pass AV)

**Done:** the airship has back and front 3/4 views and two turn frames, drawn top-down and in Mode 7; plan and result
in `docs/AIRSHIP_VIEWS_PLAN.md`, art in `docs/art/airship_views/`. The art is self-approved under the integrator's R6
ruling; the user may veto it (T-2 then reopens). The history follows.

Flying away from (up) and toward (down) the camera could use their own airship art to match the approved side view
(`assets-src/gen/approved/vehicles/airship.png`, LM2 b_7). Pass LM3 (33 free Bedrock calls) tried text prompts,
style_guide and control_sketch; the best picks (`~/temp/ff-game/landmark_pilot/round3/`, back sketch4_7, front sketch3_5)
read as round balloons, not an end-on airship. **User ruling 2026-11-19: use b_7's side view for every heading for now;
revisit after live testing.** If it comes back, the next try is 3/4 views (from above and behind or in front) traced
from b_7's outline. Mode 7 (T-1) would need the back view most.

## Closeout follow-ups (owner's rulings, 2026-12-13)

The scratch folder `~/temp/ff-game` was split three ways on branch `temp-closeout` (AGENTS.md "Where things live"):
the game repo, the tools repo `~/personal/terminal-fantasy-tools` and the work folder `~/personal/terminal-fantasy-wip`
(`TF_WIP_DIR`). These items are what the split left open.

### T-3: split `assets-src/gen` between the game repo and terminal-fantasy-tools

**Want (owner's ruling 2026-12-13):** tools that generate assets belong in the tools repo.

- **Proposed line:** what the game's own gates run (`npm run play`, `npm run verify`: the cutters' `--check`, the
  importers' re-import checks, `gen/selftest.py`, the build stages) stays here; the request-side generators (prompt
  and pack builders, the Bedrock / Gemini callers) and the review tools move.
- **When:** after pass HW merges. `hw-p2-wrap` changes 174 files, 134 of them under `assets-src/gen`, and a move
  before it would conflict with them. `scripts/verify.sh` was kept in the game repo for the same reason (and
  because it is the game's own gate).
- **Needs a plan:** which module is on which side (many are imported by both), and how the tools repo imports the
  game's `gen` package (`TF_GAME_REPO`).
- **Finished-pass tools that read git tags:** `monster_roster_report.py --calibrate` names `roster-r0`, and
  `kneel_ai_pilot.py` names `archive/kneel-k3-0` (as does a comment in `kneel_ai_plan.py` beside its hard-coded
  `/tmp/ka1/k3-0`, also the `--derived-root` example of `kneel_ai.py`), as revisions to pass by hand. All four tags are
  local only (origin has none); `archive/kneel-k2-a` and `-k2-c` are named by no tool. The tools go to the tools
  repo's `deprecated/` with this split, and the four tags are pushed or dropped then.

### T-4: cutover after `temp-closeout` merges into `mainline`

All in one sitting, the merge included: the merge deletes `scripts/nightly-verify.sh`, the script the installed
launchd agent runs, so until step 6 the nightly has nothing to run. In this order (the tools repo's README,
"Cutover", has the commands):

1. Merge `temp-closeout` into `mainline`.
2. Delete the main checkout's leftover `assets-src/gen/refs` (no code reads it since the closeout (bdc118c2); `.gitignore` still
   ignores it, so it can never be committed).
3. Remove the old nightly worktree: `git worktree remove --force .claude/worktrees/nightly`. The nightly script
   re-creates it, so it starts from a clean checkout with no leftover ignored renders.
4. Move the verify state, `~/temp/ff-game/verify` to `$TF_WIP_DIR/verify` (reports, `latest.txt`, `last-green`),
   before installing; or copy it with `rsync -au`, so that a newer `latest.txt` or `last-green` is never overwritten.
5. Re-sync `jobs/jobs.json` and the HW tools into the tools repo (its README, "Cutover").
6. `terminal-fantasy-tools/nightly/nightly-install.sh install` (it replaces the old launchd agent, same label).
7. Once the owner confirms, delete `~/temp/ff-game` (but `hw/` and `review/` while pass HW runs: T-5),
   `~/temp/heroes` and `~/temp/ffgame-assets`.

Every markdown and text note of the scratch folder is already in `$TF_WIP_DIR/archive/job-packs/`, under its old
relative path: the notes that code comments and plans still cite (`cs2_art_pack/README.md`,
`cs2_texture_pack/README.md`, `classic_pass/audit.md`, `classic_pass/tranche_<X>.md` and `packs.md`,
`cs1l/art_needed.md`, which AGENTS.md names there) are not lost by step 7. Before step 7, check that the archive also
holds the review sheets (images) of `ar/npcs/`, `dwarves/`, `cardia/impl/npcs/` and
`playtest2/town_dress/review/net/`, which are cited too, or decide to drop them. The bestiary spec
`Final_Fantasy_I_Complete_Bestiary.md` (cited by `src/types/enemyRoster.ts`) has a parked copy in
`$TF_WIP_DIR/archive/ffgame-assets/`; track it under `docs/orig-facts/` if it is to outlive the archive.

### T-5: HW pass scratch

`~/temp/ff-game/hw`, `~/temp/ff-game/review` and `/tmp/hw-p2` move under `$TF_WIP_DIR` (`hw/`, `review/hw/`) when pass
HW ends. The 8 doc lines `hw-p2-wrap` adds that name those folders get repointed then, and with them
`docs/HERO_WEAPON_PLAN.md`'s remaining `~/temp/ff-game/hw/p1/` line (its lines 22 and 340 already say
`$TF_WIP_DIR/hw/`).

### T-6: `assets-src/gen/out`

907 MB of untracked generator scratch sits inside the repo (`assets-src/gen/out`, git-ignored). Of it, `out/hr`
(21 MB) is sha-pinned by `gen/monster_hr.yaml`. **Decide:** track `out/hr` (or move those files under
`gen/user_art/`-style tracked sources), and send the rest to `$TF_WIP_DIR` through `gen/wip.py`, or keep `out/` as it
is.

### T-7: archive cutters

`npc_field_cut.py --check` and `vehicle_view_cut.py --check` rebuild `_retired` sheets from superseded renders, which
are now parked outside the repo (`$TF_WIP_DIR/archive/render-cache-unused/`), so both report a cache miss in a clean
checkout. No gate runs them. **Decide:** retire the two checks, or move the cutters with T-3.

### T-8: battle background sources

The 32 `assets-src/backgrounds/hd/*.png` are repaintings that follow the compositions of FF1 (GBA) battle backgrounds
(that folder's README, "Provenance note"). **Owner to decide:** keep or replace.

### T-9: stale T-1

T-1 asks for a Mode 7 plan for a 192x192 world, although Mode 7 shipped and the world is 256x256. For the owner's
review: mark T-1 done or rewrite what is still wanted. It was not rewritten here.

### T-10: code that depends on a git hash ✅ done 2026-12-14

**Done:** `kneel_ai.py converted --check-archive` and its pinned commit are removed: the flag was an audit nothing ran,
and it passed on its last run (33 converted sprites, 18 with a derived kneel at the old base, all 18 archived). The
git tags the finished-pass tools read moved to T-3.

## Deferred, needs the user

- The cheats menu (an XP and gold boost, like the remasters).
- A sitting pose for the canoe (today the standing frames are masked below the gunwale).
- A paid art pass for the placeholders Bedrock does not cover (the fairy and mermaid NPC sheets).
