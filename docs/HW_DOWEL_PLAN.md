# Experiment HW-D: dowel renders, cut weapons (rev 3.1, 2026-12-15: Momus reviews 1-3 folded in; review 3 OKAY)

**Question.** Do heroes that ChatGPT renders *holding a thin dowel* in place of each weapon give better weapon-overlay
sprites than pass HW's method? The dowel is removed by local image editing, and its line gives the hold. Pass HW
draws an empty fist with a short cyan/yellow marker stick, then fits weapons with a grip solver, hand labels, hold
tables and native patches. The user compares the two side by side and picks the path for hero weapon sprites.

**Hypothesis.** A weapon-length dowel makes ChatGPT draw a real hold: a hand gripping a weapon-shaped object, at a
weapon's length and angle, at the right layer. The 4 px marker stick did not (D-HW9: "rods too small to give
reliable directions"; the ninja kneel slot B7; the staff and hammer findings of `HW_FAM_HANDOFF.md` 1). A 2 px dowel
hides little of the body, so removing it costs few pixels.

## 0. Rules
| # | Rule | Source |
|---|---|---|
| E1 | **Branch and worktree.** Branch `hw-dowel` in worktree `.claude/worktrees/hw-dowel`, cut from `hw-fam` bd512701 (it has all 21 weapon shapes in `weapons-ai`, `hero_hw*.py`, `hero_drawn.py` and the HW sheets of the 12 classes). Local commits only. Never push. Never merge into `mainline`, `hw-sword`, `hw-fam` or `hw-fam-haft`; those worktrees are read-only here. In the tools repo, only `jobs/jobs.json` is committed, after each submit batch. | user 2026-12-15; R25 |
| E2 | **Renders.** ChatGPT renders only, through `terminal-fantasy-tools/jobs/gdrive_jobs.py`; the user's request of 2026-12-15 authorises submitting this experiment's jobs. Job names `hwd-<class>-<set>-<job>[-fixN]`, never reused. Never move or delete anything on the Drive, and never touch another session's jobs. No Bedrock, Gemini or OpenAI API art. | user; S1 |
| E3 | **What changes.** No game runtime change, and no edit to any approved sheet, the atlas or `hero_hw.yaml`. Code goes in new files under `assets-src/gen/hwd/` (committed). The renders, which are inputs, go in `assets-src/gen/user_art/<class>/hwd/` (committed). Everything the cut, the compositor and the judges write goes under `$TF_WIP_DIR/hw/dowel/` (untracked). | AGENTS "where things live" |
| E4 | **Review output.** Flat PNGs and GIFs, every frame visible, a magenta background, legible labels, one folder `$TF_WIP_DIR/review/hw-dowel-v1/` with no subfolders. | standing rules |
| E5 | **No help for the dowel arm.** At most 2 fix jobs per job (`-fix1`, `-fix2`). The dowel arm gets no hand-set grips, no solver, no hold tables and no native patches: a key the cut cannot measure is a failure of the method and is reported. | memory; honesty |
| E6 | **Long waits** run detached under `caffeinate -i`. `npm run play` before the handoff. The sprite-reviewer agent and `sprite_lint` run on every composed dowel sheet (S1). | AGENTS; S1 |
| E7 | **The user's hold rules are kept as intent:** D-HW40 (the hand mapping; a weapon behind the body only when its hand is, D-HW30; a weapon may cross the face); R13 (planted kneel); R23 (haft: the hand on the lower haft, the head away, idle a ready hold); R24 (staffs: full length; idle and kneel upright and planted; elsewhere gripped at the middle, never end for end, never hidden). The dowel arm measures the layer from the render (3.2) and is never overridden; the prompt asks for the hold "as a real weapon would be held", with pass HW's own pose texts, so D-HW40 enters only through the pose texts both arms share. (No per-frame D-HW40 comparison: `hero_hw_hands` reads hand labels made on the HW bodies, which do not exist for the new renders.) | rulings.md; D-HW40 |

## 1. Arms, sets and units
- **Baseline (arm B).** The HW sheets as built today, composed by the parity-checked
  `terminal-fantasy-tools/hw/fam_eval/compose.py` (R19) from their own worktrees:
  - swords: `hw-sword` ded7ee91;
  - staffs: `hw-fam` bd512701;
  - hammers and axes: `hw-fam-haft` 92a5cf3d.
- **Dowel (arm D).** New renders (section 2), cut by `hwd_cut.py` (section 3) and composed by `hwd_compose.py`
  (section 4) with the same weapon sprites and the same placement primitives. The only differences between the arms
  are the body art and where its grips come from.
- **Hold sets.** One set of renders per class and set:

| Set | Dowel (native px; lengths from `weapons-ai.json` level frames) | Profile keys in its `b` job | Classes |
|---|---|---|---|
| `blade` | 34 (`long_sword` 34 x 11, grip 29 from the tip), held at one end, a 3 px pommel stub past the fist | slash, thrust, punch (punch: a bare fist) | all 12 |
| `staff` | 57 (`staff` 57 x 6), held at the middle; on idle and kneel upright and planted, the hand at about two thirds up | slash (the staff's bludgeon uses the slash keys) | the 11 classes with staff sheets (all but thief) |
| `haft` | 45 (`hammer` 45, `hand_axe` 46; the grip 9 px from the butt), held near the butt, the head end capped | heavy | warrior, knight, ninja, white_mage, white_wizard |
| `flail` | two 10 px sticks joined by a 6 px cord, one stick held | flail | monk, master, ninja |

  - Each key is rendered exactly once per set, which settles the overlaps. The flail keys are drawn only in `flail`,
    the heavy keys only in `haft`, and the punch keys only in `blade`.
  - A class's heavy keys for the Giant Sword (red mage pair) are not rendered. The great sword is out of this
    experiment, as it is out of the baseline review sheets.
  - Spears and lances are not in the classic 12 (U6).

- **Units** (class x weapon id), each compared on the set's drawn keys:
  - `blade`:
    - `long_sword` for warrior, knight, thief, ninja, red_mage and red_wizard;
    - `masamune` for all 12;
    - `small_knife` on the thrust keys of thief, ninja, black_mage, black_wizard, red_mage and red_wizard (dowel arm only);
    - `cat_claw` on the punch keys of knight, ninja, black_wizard and red_wizard (dowel arm only).
  - `staff`: `staff` for the 11 classes, plus `mage_staff`, `wizard_staff` and `heal_staff` where the baseline sheets
    have them.
  - `haft`:
    - `hammer` for all 5 classes;
    - `hand_axe`, `great_axe`, `light_axe` and `thor_hammer` where `fam/haft/sheets` has them (white_mage and
      white_wizard have no `hand_axe` baseline, so their axe units are dowel arm only).
  - `flail`: `iron_nunchaku`, dowel arm only. Its frames are named pictures, placed by point only, never by angle.
  - **Judged weapon per class and set** (every other weapon is composed on the sheets, not judged): blade `long_sword`
    where the class has it, else `masamune`; staff `staff`; haft `hammer`. So the judged units are 12 blade + 11
    staff + 5 haft = 28.
- **One body per set, and its cost.** The dowel method gives a class up to four bodies (blade, staff, haft, flail). In
  game, a weapon change would then change the hero's drawing, and the atlas would grow.
  - Measured, not gated: the cross-set identity (5) and the atlas size.
  - This is a deciding factor, stated in the report.
  - The alternative, one body: the staff a1 job's common keys (CAST, HURT, ITEM, CHANT_B, EVADE where drawn) are
    compared with the blade a1 / a2 job's on the same class (first in stage 2, black mage; then every class). "Near
    identical" = silhouette IoU >= 0.90 after alignment and mean palette distance <= 3 (5-bit steps) per key, with the
    dowel removed. If every compared key is, the report proposes rendering the common keys once.

## 2. Renders
### 2.1 The dowel rule (replaces pass HW's MARKER text)
- **The dowel.** One straight, round wooden dowel per held weapon, at the set's length. It is painted flat pure green
  #00FF00, 2 art px thick, with no outline and no shading. Its far end (the blade tip, the axe or hammer head end, the
  staff's top, the flail stick's free end) has a 2 art px cap of pure cyan #00FFFF.
  - Measured on every classic HW sheet, the nearest palette colours are 21.1 steps from green (thief (90,132,82)) and
    22.8 steps from cyan (knight (49,99,165)), in 5-bit RGB.
- **The grip.** The hand really grips the dowel: the fingers wrap round it and are drawn over it, and the dowel comes
  out of both sides of the fist.
- **Drawn whole.** The dowel is drawn in front of the body or behind it, as the pose would hold a real weapon. Behind
  a limb or the torso it is hidden by them; in front it is drawn over them. Never cut a gap in the body or the
  background for it.
- **The ruler.** The guide draws the dowel's length as a green ruler beside each box. On idle and kneel the staff
  dowel's lower end rests on the ground line.
- **Special keys.**
  - Down: the dowel lies flat on the ground line in front of the hero, cap toward the enemies, and no hand holds it.
  - Two-handed keys (heavy, a staff held in two hands): both fists on one dowel, one behind the other along it.
  - Punch keys: no dowel, a bare closed fist.

### 2.2 Packs (`assets-src/gen/hwd/build_jobs.py`, new)
- **Reused from `terminal-fantasy-tools/packs/build_hero_jobs.py`:** only `LOOK`, `PAIRS`, `KEYS`, `NO_SHIELD`,
  `A_JOBS`, `labelled`, `palette_hex` and `font`. It is imported with `TF_GAME_REPO` set to this worktree before the
  import, because the module fixes `REPO` when it loads.
- **New code:**
  - `hw_keys(cls)`: loads `approved/<cls>/hw/battle.{png,json}`, the HW sheet that all 12 classes have, and cuts out
    the drawn keys it shows: READY, CAST, HURT, VICTORY, KNEEL, DEFEND and the set's attack keys. These go in image 1,
    so both arms start from the same identity.
  - `guide(keys, tags, ruler_px)`: the 3 x 3 layout with the ruler and only three tags, none of which names a layer:
    "one dowel, both fists" (HW grip `two_hand`), "dowel on the ground" (`drop`), "bare fist, no dowel" (`guided`).
    Every other key is untagged: the layer is the render's, as 2.1 says. The pose texts are pass HW's, the same text
    the baseline renders were given.
  - The prompt: pass HW's text with the MARKER block replaced by 2.1, "the weapon" read as "the dowel", plus the set's
    hold clause (blade: D-HW40's "the blade pointing away from the hand"; staff: R24; haft: R23).
- **Images:**
  - 1: this hero's HW sheet;
  - 2: the partner's HW sheet;
  - 3: the barbarian style sheet (as pass HW);
  - 4: the guide.
- **Jobs per set:** a1, a2 (`A_JOBS`, all keys holding the set's dowel) and one `b` job with the set's profile keys
  (from `$TF_WIP_DIR/hw/p1/profiles.json` "drawn", which P0 regenerated today for all 64 classes). `flail` is one job:
  the 3 flail keys plus READY, VICTORY, KNEEL, WALK_A, RUN_A and DEFEND.
  - Totals: blade 12 x 3 = 36, staff 11 x 3 = 33, haft 5 x 3 = 15, flail 3: **87 jobs**.
  - For scale, pass HW used 74 `hw-*` jobs plus its solver, hand labels and patches.

### 2.3 Stages
**Stage 1, the pilot.** 4 jobs:
- `hwd-warrior-blade-a1` and `hwd-warrior-blade-b1`: 9 + 9 keys (b1: slash, thrust, punch);
- `hwd-black_mage-staff-a1`: 9 keys;
- `hwd-knight-haft-b1`: 3 keys;
- plus the edit probe below.

That is **30 keys, 27 of them holding a dowel** (the 3 punch keys hold none), chosen to cover the shield class, the baseline's worst staff (black mage ready) and its
"held by the head" hammers.
- **The edit probe** `hwd-warrior-blade-a1-edit`: blade a1's render sent back to ChatGPT, asking it to remove the
  green dowels and change nothing else. Each key of the edited image is registered on the original by the best
  integer offset (+-6 render px) of the figure masks, and the probe measures `outside` = the px that changed outside
  the dowel band (the dowel px grown 2 art px), as a share of the figure.
  - **The edit wins** if `outside` <= 1 % on at least 8 of the 9 keys and no dowel colour is left. Then stage 2 adds
    an arm D' (ChatGPT removal) for its 4 units. Otherwise the local removal stays the only removal.
- **G-P (governs the go to stage 2).** Two criteria, both measured:
  - **(a)** at least 24 of the 27 dowel keys pass every cut check that applies to them (3.4), with no hand-set value
    (E5);
  - **(b)** blind judging of the pilot keys, each composed with a weapon its profile plays: the warrior's a1 and
    slash keys with `long_sword`, its thrust keys with `rapier`; its 3 punch keys (no warrior claw) are judged as
    poses with no weapon; the black mage's with `staff`; the knight's with `hammer` (5); where the dowel arm's fail count is at most the baseline's + 2 on the same keys.
  - If G-P fails: one revision of 2.1 and a repeat of stage 1. If it fails again, the experiment stops and reports the
    pilot as its result. My own look at the frames is reported as an opinion, not a gate.

**Stage 2, the full units.** Completes 4 units:
- warrior blade: a2;
- black_mage staff: a2, b;
- knight haft: a1, a2;
- monk flail: 1 job.

That is **6 jobs** (12 if the edit probe won: one ChatGPT removal job per stage-2 job, for arm D'). Then compose, blind judging and the sprite-reviewer.
- **G-2 (governs stage 3).** Over the 3 judged units that have a baseline (warrior `long_sword`, black mage `staff`,
  knight `hammer`), the dowel arm's total blind fail count is no
  higher than the baseline's, and its cut failures are under 10 % of keys. If G-2 fails, stage 3 is not run, and the
  report presents stages 1-2 as the result with their evidence. The user's "examples of each sprite" is then answered
  by the stage-2 classes, and the report says so.

**Stage 3, the rollout.** The other 77 jobs in one batch, with fixes after each fetch.
- The Drive assistant takes jobs in 30-minute rounds. One detached wait loop polls every 10 minutes for at most 8
  hours.
- A unit with a job still missing at the end is dropped from every total and listed as incomplete. It is never
  compared half-done.

## 3. The cut (`assets-src/gen/hwd/hwd_cut.py`, new, deterministic)
It works on the render at render px (ChatGPT's renders are on a 3 render px art grid, measured on the HW renders),
before the downscale.

### 3.1 Segment
- **Dowel px.** Exact #00FF00 and #00FFFF, plus a fringe: px within `MARK_GROW` 6 render px of an exact px (as
  `hero_hw._marker_all`) that are **closer to the dowel colour than to any colour of the class's palette** and
  within a per-class tolerance `tol = min(120, 0.6 x d)` (8-bit RGB), where `d` is the class's nearest palette
  colour's distance to that dowel colour (knight about 175 and thief about 173 to green, so 105 and 104). pass HW's
  `MARK_FRINGE` 200 was calibrated for cyan and yellow and would take those costumes.
- **One dowel or two.** Pieces whose px lie within 1.5 art px of one joint line fit are one dowel. Two non-collinear
  dowels in one key fail the key, unless it is a flail key: its two sticks are joined by the cord, whose px are
  dowel-coloured too.

### 3.2 Measure (per dowel)
- **Line.** A least-squares fit through every dowel px. The residual must be under 1.0 art px.
- **Direction.** The cyan cap marks the far end, so the line runs from the plain end to the cap: pommel -> tip, butt
  -> head, foot -> top. Angles use pass HW's convention (0 = left, 90 = up). The raw angle is kept, and the weapon
  frame is the nearest of the 32.
- **Hand colours.** The class's `hand_colours` in its HW `battle.json` (recorded for all 12 classes: 2-5 colours),
  plus the outline colour. Render px are first mapped to the class's nearest palette colour (within 60 RGB; else
  unclassified), then tested.
- **Fist width.** The larger side of the bounding box of the HW READY grip's `fist` px, in art px.
- **Gaps.** A gap is a stretch of the line between two dowel pieces. It is a **hand gap** when at least 50 % of its
  line px (the line grown 1 art px) are hand colours, and **body occlusion** otherwise.
- **Grip point.**
  - Blade, haft, flail: the hand gap nearest the plain end, at its middle.
  - Staff: the hand gap nearest the dowel's middle; its fraction along the dowel (0 = foot, 1 = cap) is recorded.
  - Two-hand keys (HW grip `two_hand`): the two hand gaps. If there is one hand gap at least 1.6 fist widths long,
    it is split at a quarter in from each end (D-HW7).
  - A dowel with no hand gap fails the key ("not held").
- **Layer.**
  - `front`: dowel px lie over body px next to the fist (body px on both sides across the line, within 3 art px of
    the grip).
  - `back`: body occlusion touches the hand gap.
  - Neither (a dowel held out over magenta, as on a lunge or a strike): `front`, flagged `free`, not a failure.
  - Both: the key fails.
  - The down key is `drop`.
- **Reach.** The visible dowel length, reported only.

### 3.3 Remove (the image editing)
- **Over magenta.** Dowel px over magenta become background.
- **Over the body.** Dowel px over the body (front segments, and the px between the fingers) are filled per px from
  the nearest non-dowel px across the line on each side: that colour where both sides agree, otherwise the darker
  side's, so outlines close. Where the dowel crossed the silhouette edge, the gap is closed with the outline colour.
- **Counts.** Every key reports `bg_px` and `filled_px` (art px).
- **The fist patch.** The hand-colour px within a 3 art px band of the line round each grip point, one connected
  piece each (R11). It is used, as in pass HW, over a `front` weapon.

### 3.4 Downscale, place, check
- **Reused functions.** Pass HW's own: `monster_sheet_cut.figure_mask`, `scaled_boxes`, `assign` and `native`;
  `monster_sheet_place.scale` and `opaque_height`; the class's locked HW palette (`approved/<cls>/hw/battle.json`
  `palette`, so both arms share the colours); and `hero_hw.place` (READY centred, feet on row 76, the 16 px slide).
- **Not reused.** `hero_hw.cut` itself cannot be: it is driven by `hero_hw.yaml` recipes, which E3 keeps untouched.
  So `hwd_cut` re-implements `cut()`'s scale logic (`hero_hw.py:151-200`):
  - a1 READY at the guide scale when its height, measured after the dowel is removed, is within 10 % of the HW
    READY's;
  - the other jobs at a1's scale;
  - a job whose keys differ more than 6 % from their HW heights is sized from its own keys.
- **Mapping.** Grip points and fist patches are mapped by the same transform.
- **Cut checks** (each named in the report; punch keys hold no dowel and take only checks 10-11; the down key takes
  all but 4 and 5):
  1. dowel found;
  2. residual under 1.0 art px;
  3. cap present;
  4. held (a hand gap);
  5. layer decided;
  6. `filled_px` <= 40;
  7. one fist piece;
  8. after removal and before quantising, no px inside the dowel band that the 3.1 fringe rule (per-class `tol`, closer to the dowel colour than to any palette colour) would take as dowel;
  9. at most 4 art px of "green-shifted" body px in the band (G - max(R, B) > 60);
  10. the cleaned figure's bounding box lies inside the bounding box of the pre-removal non-dowel px, grown by 1 px;
  11. the cleaned figure does not gain px outside the dowel band.
- **`hwd_cut.py selftest`.** Synthetic renders on a 3 px grid cover:
  - every 11.25 deg angle;
  - front, back, free, two-hand, drop and staff mid grips;
  - a dowel crossing the torso, and a fringe blend;
  - a green costume (thief's (90,132,82)) beside the dowel: never taken as dowel;
  - a dowel behind an armoured arm in a hand colour (knight browns): body occlusion, not a hand gap;
  - a missing cap, an unheld dowel, two dowels, and a gap in the body.

  Each case must give its expected grip, angle within 1 deg, the expected layer, or the expected failure.
- **Output.** Per class and set, `$TF_WIP_DIR/hw/dowel/cut/<class>/<set>/`:
  - `battle.png` (8-column native sheet);
  - `battle.json` (the HW sheet format: `poses`, `grips` with `at`, `angle`, `z`, `hand`, `fist`, `two_hand`, plus
    `counts` and `checks`, and what `hero_hw_atlas.sheet_frames` reads: `layout`, `hand_colours`, a drop grip as
    `{"drop": {"at", "angle"}}`).

  This is the format `sprite_lint.py --sheet` reads (the body-only sheet); P1 verifies it. For the compositor the
  cut also writes a scratch atlas entry (4).

## 4. Compose (`assets-src/gen/hwd/hwd_compose.py`, new)
- **Input.** The cut's sheet is turned into an atlas entry by `hero_hw_atlas.sheet_frames(d, patch=False)` (never
  with patches: `hero_hw_patch.yaml`'s repairs are the baseline's, E5) and `_grip_entry`, called directly;
  `hwd_compose` lays out the page bands itself (body rows and a fist band on a scratch page under
  `$TF_WIP_DIR/hw/dowel/atlas/`); `build()` is not called. The grips become the entry format (`x`, `y` native px,
  `a` the 32-angle index, `z`, the fist band's patch), so `Atlas._layers` reads it unchanged.
- **The class.** A `hero_hw_poses.HoldAtlas` subclass over that entry, with `on = False`, `mid = None`, empty `hands`,
  `carry` and hold tables (no `bladeHold` or HW-F rows in the entry). It overrides `placement()` to apply the staff
  grip move itself (below). It places the weapon with the same primitives:
  - the atlas frame nearest the angle, its grip point on the fist point;
  - `z`, and the fist patch over a `front` weapon;
  - on two-hand keys, the fist band from the cut's fist patch, which covers both grip points (the baseline's R17 over
    mask exists only through `bladeHold.overRow`, which the dowel entry has none of).
- **Rules it applies:**
  - D-HW36 the ground rule (`hero_hw_ground`, `HD.load_rule()`), unchanged;
  - D-HW37's staff grip move, through `hero_hw_mid.mid_frames` / `mid_grip` called directly (not `mid_for`, which
    would add `weapon-motion.yaml`'s per-class angle overrides), at the **measured** fraction of every staff key
    (3.2), planted or not. The report gives each key's fraction and its distance from the baseline's 0.5.
- **Rules it does not apply,** because they are the baseline's hand-made corrections (E5):
  - the per-class hold tables (`hold`, `bladeHold`, HW-F tables);
  - the hammer carry (retired by R23 in any case);
  - the D-HW38 hand overrides;
  - the per-animation rows (R4/R5).

  Each frame where the baseline used one of these is marked in the comparison.
- **Weapons longer or shorter than their dowel.** The grip point and the angle come from the dowel; the length is the
  weapon's own. The ground rule then rests a long weapon's tip on the ground as it does in the baseline.
- **Parity (P1), two parts.**
  - Against the baseline: the subclass is fed the baseline's own atlas entry for the blade frames that have no
    hold-table row **and** no hand override (selected by code on `hw-sword`, which leaves out `down`, overridden on
    every class; all of them, at least 10). It must reproduce `compose.py`'s frames px for px. Staff and haft frames cannot be checked
    this way: every staff frame has a table row, and the haft frames without one are keys a hammer never plays.
  - The staff and ground path: a synthetic unit test feeds the same hand-built grips (a staff at 0.5 and at 0.66, a
    hammer resting angled, a planted staff) to the subclass and to `HoldAtlas.placement` with the same switches off,
    and requires equal placements; it also covers the `placement()` override at the measured fraction.
  - A difference is fixed before any comparison is built.

## 5. Compare and score
- **The review folder** `$TF_WIP_DIR/review/hw-dowel-v1/`:
  - `<class>__<weapon>__SIDE.png`: one row per drawn key, with columns baseline | dowel | dowel body only | dowel
    render crop (with the dowel). 4x, magenta, the ground line, the key name and the dowel arm's cut numbers under
    each frame.
  - `<class>__<weapon>__attack_{baseline,dowel}.gif`: the profile's drawn keys at pass HW's timings (ready, wind,
    strike, follow).
  - `__DOWEL.png` for the dowel-only units.
  - `00_README.txt`, `00_SCORES.tsv`, `00_PILOT.txt` and `00_REPORT.md`.
  - Bridges (`_b1` .. `_b3`, `idle_b`, the kneel bridges) are not compared: both arms would make them with the same
    `hero_drawn.py`.
- **Blind judges** (`assets-src/gen/hwd/hwd_packets.py`, new). It reuses the harness's rubric renderer
  `fam_eval/rubric.py --family <family>` (sword family: the frozen R1 rubric `hw/sword_eval/rubric.md` revision 4)
  and its judge prompt `JUDGE_TASK.md`.
  - **Packets.** One packet per unit: that unit's drawn keys of **both** arms (at most 2 x 26 frames). Each frame has
    a random id, and an answer key outside the packet maps ids to arms.
  - **Controls.** Made with the harness's own control kinds (`angle`, `offset`, `hidden`, plus the family kinds:
    `head_grip` and `reversed` for haft; `end_grip` and `float` for staff) at the harness's share: 15 %, at least 4.
  - **Judges.** Two fresh judges per unit; a frame fails when either judge fails it (as the staff1 / haft1 rounds). A
    judge that misses a control is re-run once.
  - **Coverage.** Judged units are:
    - the pilot keys (3 units, partial);
    - the 3 stage-2 units complete;
    - in stage 3, the other 25 judged units (1): 28 units in all, 56 judge runs plus the pilot's 6, in batches.
- **Machine numbers per unit and arm** (`00_SCORES.tsv`):
  - keys drawn;
  - cut-check failures (dowel arm);
  - Drive jobs and fix jobs used per class (the baseline from `jobs.json` `hw-*`);
  - frames placed by a hand-made hold-table row, a lock or the hand override, and native patches applied (baseline,
    each its own column; the dowel arm has none by rule, and that is the method's cost saving, not a score);
  - `filled_px` mean and max;
  - `sprite_lint --sheet` errors on the body-only cut sheet and on the composed frames, which are written as their own
    sheet directory `$TF_WIP_DIR/hw/dowel/composed/<class>__<weapon>/battle.{png,json}`;
  - the sprite-reviewer verdict (dowel arm).
- **Identity (reported).** Per class:
  - READY of each dowel set against the HW READY and the pre-HW approved READY: palette distance and silhouette IoU
    after alignment;
  - **across sets** (blade vs staff vs haft vs flail READY and their common keys);
  - the extra atlas area the per-set bodies would need.
- **The report `00_REPORT.md`:**
  - the blind results per unit and in total;
  - the machine numbers;
  - jobs, fixes and time;
  - the method's failures by kind;
  - the layers measured (`front`, `back`, `free`) per key, against the baseline's;
  - the one-body question (1);
  - a recommendation with its evidence.

  The decision is the user's.

## 6. Steps
| Step | Output | Done when |
|---|---|---|
| P0 | the worktree; the dowel colours measured; `profiles.json` regenerated (all 12 classes, 17:55) | done |
| P1 | `build_jobs.py`, `hwd_cut.py` + selftest, `hwd_compose.py` + parity, `hwd_packets.py`; the stage-1 packs, looked at | the selftest green, parity 0 px on 20 frames, the packs' guides and prompts read |
| P2 | stage 1 submitted, fetched, cut, composed, judged | G-P decided and written in `00_PILOT.txt`; the user gets a short status |
| P3 | stage 2 | G-2 decided and written; the user gets a short status |
| P4 | stage 3 + fixes, compose, judges | every complete unit has its sheet; incomplete units listed |
| P5 | the report, commits on `hw-dowel`, `npm run play` | the report written, play green; the user gets the folder and the summary |

## 7. Risks
| Risk | Answer |
|---|---|
| ChatGPT draws a real weapon instead of the dowel, or ignores the colour | the key fails "dowel found"; a fix job quotes 2.1; counted against the method |
| Green tinge on the costume | checks 8 and 9; the locked palette; the identity numbers |
| A dowel drawn wide across the torso | the `filled_px` cap fails the key, reported with its count |
| A visible seam where the real weapon is shorter or thinner than the dowel (a knife on a blade dowel) | the composed sheets show it; the judges score it |
| A separate body per set drifts in look | the cross-set identity; the one-body test in the pilot |
| Drive turnaround | stages; an 8 h ceiling; incomplete units dropped, not half-compared |
| Differences other than the hold method (a new drawing) | stated in the report; the identity numbers; the user judges the look |

## 8. Review log
- **Momus 3 (OKAY).** Folded in: check 8 on the per-class rule (1); `sheet_frames(patch=False)` and `_grip_entry`
  direct, the extra json fields (2); `mid = None` and the `placement()` override (3); the two-hand fist band (4); the
  parity wording (5); each pilot key judged with a weapon its profile plays (6). Point 7 (real renders separating
  gloves from arms) is what the pilot measures.
- **Momus 2 (REJECT, 12 points).** Folded into rev 3: the pilot's 30 / 27 keys and the checks per key kind (1); the
  judged weapon per class and set, 28 units (2); parity on frames it can check plus a synthetic staff / ground test,
  the switches off (3); the atlas-entry conversion, `mid_frames` direct (4); the per-class fringe tolerance and the
  green-costume test (5); no layer tags in the guide (6); the D-HW40 per-frame comparison dropped (7); `free` dowels
  (8); render px mapped to the palette before the hand test, the armoured-arm test (9); the measured staff fraction
  everywhere (10); the one-body thresholds and arm D's job count (11); the composed frames written as a lintable
  sheet (12).
- **Momus 1 (REJECT, 22 points).** Folded into rev 2:
  - the reused functions named truly, and the sheet loader written new (1, 2);
  - the lengths and weapon ids from the atlas (3, 5);
  - the pilot's 27 keys, with G-P measured and blind (4, 20);
  - the rubric per family (6); P0 (7);
  - the `HoldAtlas` rules listed, with parity on recorded-grip frames (8);
  - the layer measured, with D-HW40 disagreements reported (9);
  - the harness's control kinds and share (10);
  - `hwd_packets.py` with two judges per unit (11);
  - cost-of-method columns (12), and the one-body cost and test (13);
  - HW's fringe values and checks that can fail (14-16);
  - the output path (17), each key in one set (18), and a decision rule for the edit probe (19);
  - stages 1-3 with gates and the partial-unit rule (21);
  - `jobs.json`, the sheet format, the sprite-reviewer, and the dowel-only axe units (22).

## 9. Decisions made while running (D-HWD-n)
- **D-HWD-1.** The staff and haft sets get their own pose wording ("the staff" / "the haft"; "its grip", not "its
  hilt"); the staff's READY and KNEEL are upright and planted, the hand about two thirds up (R24).
- **D-HWD-2.** A job with no a1 READY (knight haft-b1 in the pilot) takes a1's k when the set has one, else the guide's
  k corrected by the fix rule against the HW sheet's native heights of the same keys (`FIX_SCALE_TOL`); a set with no
  READY is placed on the HW sheet's READY anchor (hero_hw.place needs one).
- **D-HWD-3.** The art-px thresholds of 3.2 are applied in native px through the job's k (render px = native px x k).
- **D-HWD-4.** A fist round the very plain end (no dowel px beyond it) is a hand gap: the hand run along the line
  past the plain end, at least half a fist width, searched up to two fist widths.
- **D-HWD-5.** Guided (punch) keys draw no dowel and have no fist point to measure: they take checks 10-11 only, and
  the dowel-only `cat_claw` units are dropped (nothing to place a claw by).
- **D-HWD-6.** The worker runs as a fork that may not spawn agents: the blind judges and the sprite-reviewer are not
  run by it. It builds the packets (`hwd_packets.py`) and the lint strips and leaves the judging to the parent
  session; G-P(b) and G-2's blind half are recorded as pending until then.
- **D-HWD-7.** A gap that is not 50 % hand px but starts (or ends) with a fist run of at least half a fist width is
  split into that hand gap and an occlusion (the dowel passing behind the body straight from the fist: the `back`
  evidence of 3.2).
- **D-HWD-8.** The baseline arm is read from the three baseline worktrees as the plan names them (`main` at mainline
  811e479b lacks the HW tools): blade units from `hw-sword` ded7ee91, staff units from `hw-fam` bd512701, haft units
  from `hw-fam-haft` 92a5cf3d, one process each.
- **D-HWD-9.** Parity 1 as worded is empty: every blade frame of the HW atlas has a hold-table row or a hand rule.
  The twin is switched to the dowel arm's empty tables instead (bladeHold dropped, hold off, no mid, carry or hand
  rules) and parity 1 compares every non-`down`, non-drop frame of warrior, knight and thief: 145 frames, 0 px differ.
  Parity 2 (the staff override at fractions 0.3 / 0.5 / 0.62 against HoldAtlas.placement with a mid table): 0 differ.
- **D-HWD-10.** A set cut without its READY (the pilot's knight haft-b1) keeps the HW sheet's READY in the cut sheet,
  body only and with no grip, so hero_drawn can build its bridges; it is never judged (`borrowed` in the json) and a
  later job's dowel READY replaces it.
- **D-HWD-11.** Check 12, added after the pilot renders came back: no hole along the dowel in the native figure (a
  transparent px in the dowel band with opaque px on both sides; at least `SEAM_MAX` 4 fails). The black mage CAST
  render drew a magenta seam beside the dowel through the robe, which checks 8-11 do not see; art pockets give 0-3 on
  the pilot. The pilot count without it is 25 of 27. Also: the hand run at the plain end tolerates one native px of
  non-hand colour (a glove's inner line), the measured staff fraction is clamped to [0, 1], and bridges take their
  keys' fraction (interpolated at the bridge's u).
- **D-HWD-12 (the one revision round of G-P).** Round 1 of the blind pilot (16 judges): real-frame FAILs baseline 7
  (sword 0, staff 7, rapier 0, hammer 0), dowel 27 (sword 8, staff 15, rapier 1, hammer 3); G-P(b) failed. Four
  packets (both rapier B, both hammer B) had no control and their judges were void. The judges' reasons were read
  for method defects; every fix below is applied to every frame alike (E5: no per-frame tweak):
  1. Below the ground. The staff's grip was mapped as a fraction of the DRAWN dowel onto the 57 px art, so a 49 px
     dowel pushed the foot 6 px under the line; the hand is now placed `foot` native px up from the staff's foot (the
     measured distance on the dowel), so a planted dowel stays planted. The dowel arm's ground rule takes tolerance
     1 (the game's rule says 4; the HW arm meets its planted frames through hold tables the dowel arm does not have).
  2. Pole over the fingers. The fist patch was pass HW's +-3 px box on the line; it is now the whole fist round each
     grip point (`hwd_cut.fist_px`: the hand-coloured pieces reaching the point, cut to a disc of 0.75 fist widths),
     on keys and bridges.
  3. Weapon missing. A frame bridged from a borrowed key (D-HWD-10) has no dowel grip: it is listed
     (`borrowedFrames`) and never judged. A key that failed the cut is still composed as cut, and the SIDE sheet
     names its failure in red on the dowel tile.
  4. Bridges. hero_drawn re-solved each bridge's angle with pass HW's hand solver (against E5); the dowel arm builds
     its bridges with no hand colours: the angle is key A's turned the shorter way toward key B's, the grip point
     carried, the measured `foot` interpolated.
  5. Render faults go to -fix1 jobs with the revised prompt (2.1: the fingers over the dowel in every box, never
     along a forearm or across the chest; the cap at the far end; no background line beside the dowel): warrior
     a1-fix1 VICTORY_B; black mage a1-fix1 VICTORY_B, CAST, DEFEND (held by its end, not its middle); knight b1-fix1
     HEAVY_RAISE, HEAVY_FOLLOW.
  6. Packets: a unit with fewer than four control groups deals its frames to the two pools one by one, with a floor
     of 2 controls a packet (`hwd_packets.small_unit_controls`); a packet with fewer stops the build. Pilot 2 has a
     new seed. Selftests: `hwd_compose.py selftest` (the four fixes), `hwd_cut.py selftest`; parity re-run.

**D-HWD-13 (2026-12-15): G-P failed twice; the experiment stopped at the pilot.** Round 2 (seed 2026, 16 of 16
judges valid, every control caught): real-frame FAILs baseline 3 against dowel 14 (sword 4, staff 7, rapier 3,
hammer 0), above the gate's baseline + 2 = 5; strips baseline 0, dowel 5 FAIL. Round 1 was 7 against 27. G-P(a)
passed both rounds (24/27, 28/30). Per section 6 stage 2 was not submitted and no further jobs were sent. The
remaining fails are mostly render faults the revised prompt did not cure (pose drift between keys: hands and grip
places along the dowel; the staff's robe holes) and bridge frames between far-apart keys; the method also costs one
whole hero body per render set against pass HW's one per class. The edit probe (D') won by its measure but was a
scripted key-colour recolour, not a model edit. Final deliverable and analysis: `$TF_WIP_DIR/review/hw-dowel-v1/`
(`00_REPORT.md`). Recommendation: keep pass HW's method; keep the cut tools as a hold-measurement aid.
