# Battle art for the 52 new classes: the fewest ChatGPT renders (revision 4: approved by Momus; the user's decisions N1 to N5 of 2026-12-18 applied, section 0)

Game repo `/Users/wlmmoor/personal/ff-game` (branch `mainline`; pass HW, `docs/HERO_WEAPON_PLAN.md`, P5 "the 52 user classes"). Tools repo `~/personal/terminal-fantasy-tools` (process spec `specs/chatgpt_hero_sprites.md` rev 3.2; helpers `hw/webui/`). Work folder `~/personal/terminal-fantasy-wip`.

This plan defines the **process** only. A per-hero action plan (personality, props, motion overrides) is agreed with the user for each pair before its renders; its inputs are section 5's card.

## 0. The user's decisions (2026-12-18; they override anything below that disagrees)

- **N1: a rod copy per weapon type the class can equip** (the ruling of 2026-12-17 stands), "with my feedback for advanced characters (all keep slash, some have other variations)": every class keeps the slash type; which other types a promoted class gets copies for is settled on its card with the user. So the first render of a sheet is the rod drawing in the class's base type, and each further type is a rod copy of it made in the same chat (the rod changed, nothing else), on the weapon-holding non-attack sheets (A, W, D's action keys). Rod types: knife, slashing blade, fencing blade, heavy, pole, nunchaku (spec 0.2); claw has none.
- **N2: the promoted class is drawn from the base's accepted drawing.**
- **N3: painted signature weapons and props are kept case by case**; the user says which on each card.
- **N4: no real-weapon drawing.**
- **N5: no run sheet.** The run keys play the walk keys faster (a runtime change: `run_a..d` alias `walk_a..d` at a shorter frame time for a class without run keys).

**The count with these decisions.** Sheets a class: A, W, C, D (ninja copies also E). Renders = sheets x 2 (rod drawing + bare copy) + 3 x (types - 1) type copies:

| Model class | Types | Renders a class | Classes (less the lance pair) | Planned |
|---|---|---|---|---|
| warrior, knight | 5 | 8 + 12 = 20 | 10 | 200 |
| red mage, red wizard | 5 | 20 | 10 | 200 |
| thief | 3 | 8 + 6 = 14 | 5 | 70 |
| monk, master | 3 | 14 | 10 | 140 |
| black mage, black wizard | 3 | 14 | 6 | 84 |
| white mage, white wizard | 3 | 14 | 4 | 56 |
| ninja | 6 | 10 + 15 = 25 | 5 | 125 |

**875 planned renders for 50 classes at most**; fewer wherever a promoted class's card drops a type. The pilot (barbarian 20, berserker 20, hunter 14, ranger 25) is 79. Sections 2, 7 and 8 below were written before these decisions: where they say one rod per sheet, a run sheet (R), 10 renders a class or 510 planned, this section wins.

## 1. Facts (measured today)

- `assets/data/classes.yaml`: 64 classes = the classic 12 + 52 new = 26 pairs (base + promoted). Every new class has `copyOf` one classic class and equips that class's gear. `npm run hero-profiles` already lists each one's drawn profiles: warrior and red-mage copies draw slash, heavy, thrust, punch (12 attack keys); thief and black-mage copies slash, thrust, punch (9); monk copies slash, flail, punch (9); white-mage copies slash, heavy, punch (9); the five ninja copies add flail and heavy (15, as the ninja). Copies per model: warrior 6, knight 6, thief 5, ninja 5, monk 5, master 5, red mage 5, red wizard 5, black mage 3, black wizard 3, white mage 2, white wizard 2. Every thief copy promotes to a ninja copy, so its promoted class draws two more attack profiles than its base.
- Art today: each pair has one user sheet `assets-src/gen/user_art/<base>/battle_<date>.png`, 7 poses x 2 rows at 80 x 80 (idle, attack, cast, hurt, down, victory, kneel; base above promoted, the same poses), with the signature weapon painted in (barbarian's two axes, hunter's bow, bard's lute, automaton's spear, valkyrie's wings and spear). No new class has an `@hw` sheet, so none shows an equipped weapon or a weapon-specific attack.
- What a classic class cost (recipes `assets-src/gen/hero_hw.yaml`): 7 to 10 drawings (S1 3 x 3; S2 2 x 2; walk 2 x 2; run 2 x 2; one 3-in-a-row sheet per attack profile), a rod copy of each, up to 16 more rod copies per weapon type (knight), 1 to 6 no-weapon ("bare") copies added later to fix leftover hilts, hidden faces and hollow fists, and fix renders. That is roughly 20 to 40 renders a class; at that rate the 52 classes would need 1,000 to 2,000.
- 7 of the 12 classic classes (warrior, thief, ninja and the four white / black mages) run in the game today on **one** rod copy per sheet (no per-type copies; D-HW42b; the knight, monk, master, red mage and red wizard carry type copies): the other weapon types take their hand and angle from that rod and their own length and grip from data.
- Lessons that hold (spec sections 0, 1, 6; D-HW41 to D-HW44): a strict ~1,000-word prompt with every outfit colour as hex; reference images with stated roles; a copy made in the same chat keeps the figures in place; the stricter rod wording worked at the first try; the bare copy mostly did, but not always (D-HW44: CAST's open hand was closed on four classes, ITEM's bottle was lost or greyed on five classes, five sheets needed a second copy, the black mages' copies came back at 0.61 to 0.63 of the canvas, DOWN was never taken from a bare copy); fixes re-render the whole sheet, so a render is judged whole; a one-figure-per-chat redraw fixes one leg; walk and run legs are judged by the hip line and need the mannequin guide; the 2 x 2 run is a known failure (spec 6.3) and a run drawn from the walk copies the walk; the classic drawings averaged about 3 renders a sheet (spec 9.2); a copy may come back on a smaller canvas (resized by nearest in the importer); a locked palette keeps a later sheet on the first sheet's colours.

## 2. The idea: two renders per sheet, nine figures per sheet

Per class, every drawn key is produced by **one drawing and one copy**:

1. **The rod drawing (render 1).** The hero is drawn holding the marker rod (green #00FF00 shaft, cyan #00FFFF tip at the business end) instead of a real weapon, in the pose the key needs. There is no real-weapon drawing at all: the game overlays the weapon, so a painted one is never used. This render gives every frame's hand point and angle.
2. **The bare copy (render 2), in the same chat.** "The same sheet, every rod removed, each gripping hand a solid closed fist, whatever the rod hid drawn in." This render gives every frame's body pixels. It is the proven bare prompt (D-HW44) applied to a rod instead of a weapon.

The classic route was drawing -> rod copy -> (later) bare copy -> per-type rod copies. This route drops the first and the last.

- **One rod per sheet, types by data** (the D-HW42b classes' route): a class's other weapon types take hand and angle from the one rod and length / grip from `weapon-motion.yaml`. A per-type rod copy is made only where a hold reads wrong in review (one extra copy, that sheet only). This departs from the user's ruling of 2026-12-17 ("one rod render per character per equippable weapon type") and needs the user's word (N1).
- **Attack profiles packed three to a 3 x 3 sheet** (one profile per row: wind, strike, follow) instead of one sheet each; 3 x 3 is the S1 layout, which came back right most often.

Sheets per class (keys as in the spec's section 2). **Walk and run stay separate 2 x 2 sheets**, as the spec rules (6.3, 10.1); packing them was considered and dropped:

| Sheet | Grid | Keys |
|---|---|---|
| A static | 3 x 3 | READY, CAST, HURT, DOWN, VICTORY, KNEEL, READY_GAUGE, VICTORY_B, DEFEND |
| W walk | 2 x 2 | contact 1, pass 1, contact 2, pass 2 (mannequin attached) |
| R run | 2 x 2 | the run's four keys (mannequin attached; the walk is NOT attached) |
| C attack 1 | 3 x 3 | three attack profiles, one per row (wind, strike, follow) |
| D actions (+ attack 2) | see below | OFFHAND, CHANT_B, ITEM, EVADE, and a fourth profile where the class draws one |

| Model class of the copy | Classes | C holds | D holds | E |
|---|---|---|---|---|
| warrior, knight, red mage, red wizard | 22 | slash, heavy, thrust | 3 x 3 with two cells empty: the four actions + punch | none |
| thief, monk, master, black mages, white mages | 25 | all three profiles | 2 x 2: the four actions | none |
| ninja | 5 | slash, heavy, thrust | 3 x 3 with two cells empty: the four actions + punch | flail, 3 in a row |

Keys not drawn, on purpose: the mages' staff swing (not wired, D-HW42b); the "optional heavy" of the monk and black-mage copies (their staff plays the slash keys, as their models' does); `idle_b`, `walk_c / _d`, `run_c / _d` and the bridges are made by `hero_drawn.py` as for the classic 12. DOWN is drawn with the rod lying on the floor (the drop grip needs it, spec 6.5); its body comes from the bare copy like every other key, and if the copy fails on DOWN the rod is keyed out by the importer's `clean` rows instead.

**Render count.** 5 sheets x 2 = **10 renders a class** (12 for the five ninja copies): 47 x 10 + 5 x 12 = 530. The landsknecht and dragoon keep their 160 x 144 lance sheets until spears ship (plan P5), so they are out: **510 planned renders for 50 classes**. Fixes: a drawing is tried at most 3 times and a copy at most 2. If the new route fixes as often as the classic sheets did (about 3 renders a sheet, rod copy included, against 2 planned here), the total is near 750; the pilot measures the real rate and the count is restated from it. The classic route for the same 50 classes (about 9 drawings at 3 tries, a rod copy each, type copies and bare copies) would be 1,800 to 2,500.

**Promoted classes** are drawn from the base class's accepted rod drawing where the keys are the same: "the same figures in the same poses, redrawn as <promoted look>" (the user's pair sheets already draw both in the same poses). It is still a render each; what it saves is pose design and retries. Limits: a thief copy's promoted class is a ninja copy, so its heavy and flail rows are drawn fresh, and its pose guide for sheets C and D is re-composed from the base's rows (slash and thrust rows from the base's C, the punch row and the four actions from the base's C and D) with the classic ninja's heavy row filling the gap; walk and run are traced on every class, promoted included (a re-render changes 3 to 8 % of figures and has lost leg swaps, spec 6.6); a promoted class that needs its own pose says so on its card.

**Rod size and place, stated in the prompt** (there is no weapon drawing to measure the rod against; a departure from spec 0.4 and 6.5, decision N4): on a sword-base class the rod is as long as the long sword at the sheet's scale and the fist holds it near the butt end; on a pole-base class (the white- and black-mage copies; red-mage copies are sword-base; the base is the model class's `scheme: rod` `base`) it is as long as the staff, "the fist is NOT at the end of the rod", held a third of the way up. The rod check measures each rod's length against that figure (within 15 %).

## 3. Inputs per render

Rod drawing (new chat, opened from the "game" project; GPT-6.2, medium thinking):
1. the look: the class's row of the pair sheet, enlarged x8 nearest (identity, outfit, colours; "ignore the painted weapon");
2. the pose guide: the classic model class's approved sheet for the same keys, composed into the same 3 x 3 grid with its rods drawn (poses to follow unless the card says otherwise; "a different character, copy only the poses");
3. sheets W and R only: the walk or run mannequin (`hw/webui/classes/skel/`);
4. every sheet after A: the class's accepted sheet A bare copy ("the hero already drawn in this style").

The prompt is generated per class from the card (section 5) by a new `hw/webui/prompts/cg_newclass.py` on the model of `cg_classes.py`: outfit parts with hex colours (read from the pair sheet's palette), style rules, the hand rule by screen side, one pose paragraph per figure (the guide's pose plus the card's deviations), the rod description, the anatomy self-check, the hem rule for walk and run.

Bare copy: the proven bare text with "rod" for "weapon", plus the two clauses that fixed ITEM and CAST: a hand holding the potion keeps it red and full; an open casting hand stays open.

## 4. Checks (each render, before the next one is asked for)

Automatic (scripts exist unless marked new):
- layout: the planned number of figures (`figs.py` counts and crops them); **new**: each figure inside its layout box and its feet within 6 render px of the row line;
- rod drawing: exactly one rod per weapon-holding figure, none on HURT / the punch keys / the casting hand; green and cyan nowhere else; rod straight (the importer's marker pass); **new**: each rod's length within 15 % of the stated length;
- bare copy against its rod drawing: **new** mode of `rodcheck.py` (today it stops on a size difference and hard-codes the `hw` worktree path; both are fixed): the copy is scaled to the drawing by nearest, then at most 2 % of a figure's pixels may change outside its rod band and fist boxes; no green or cyan left; figure boxes within 2 px;
- walk and run (manual, by the `sprite-reviewer` agent and me; no script exists): the hip-line trace per frame with a confidence, legs alternate across the cycle, the carry hand is the same on both sheets; any frame under 0.6, or any disagreement, goes to the user with the traced line (spec 0.5);
- the look (`hero_identity.py`, the U4 check) against the pair sheet;
- (manual) punch rows of the classes that reach a claw (knight, ninja, black wizard and red wizard copies): the spec 6.1 claw check;
- palette: after sheet A is accepted its `palette` and `hand_colours` are written into the class recipe as locks (an explicit step; `hero_hw_bare.load` refuses to run without them); the other sheets are mapped to them;
- after import: `sprite_lint.py` on the class, `hero_hw.py check <class>`, `hero_hw_frames.py check`, the HW tests, `npm run play`; the `sprite-reviewer` agent on each class sheet (limb trace).

By eye, once per sheet at 4x: the limb trace (two arms, two legs, weapon hand does not swap inside a sequence), the face drawn on DEFEND, solid fists, the look against the pair sheet.

Judging rule (unchanged): a render is redone only for a defect that shows in play; a defect every attempt shares is accepted and reported; a single bad figure is fixed by a one-figure chat and pasted back, not by a new sheet.

## 5. The per-hero card (the action plan the user agrees per pair)

One page per pair, written before its renders:
- model class and drawn profiles (from `npm run hero-profiles`);
- personality in one line each for READY, the walk, and each attack profile (how this hero swings, stabs, punches; e.g. the fencer and the legionnaire stab with a sword, U3);
- motion overrides to enter in `weapon-motion.yaml` (a family's profile for this class);
- props that stay painted because they are not the equipped weapon (shield, instrument, jester's balls, wings) and what happens to the painted signature weapon (dropped, or kept as a prop on named keys);
- cell size: 80 x 80, or oversize (wings; the landsknecht / dragoon lance sheets stay as they are until spears ship, plan P5);
- what the promoted class changes beyond the outfit.

## 6. Importer and game work (once, before the pilot's import)

- **Recipes.** A new class's recipe is `scheme: rod` with the `base` of its model class (sword or pole, D-HW42b). The body of every key comes from the bare copy (today an optional per-key list; it becomes the default for these classes) and the grips from the rod drawing. No hold tables.
- **Per-class data has no `copyOf` fall-back today** (`weaponHands.ts`, `twoStick.ts`, `previewWeapon.ts`, `idleHold.ts`, `midGrip.ts` look a class up by its own id). One resolver change: a class without a row reads its `copyOf` class's row. Rows that are measured on the class's own drawing are still written per class: the nunchaku tuck points on READY (monk, master and ninja copies) and the party-creation `preview`. `idleHold` and `midGrip` have no class rows today, so nothing is inherited there.
- **Tests that pin the classic 12** are widened, not weakened: `tests/data/hwAtlas.test.ts`, `hwGroundParity.test.ts`, `tests/scenes/battle/weapon/idleHold.test.ts` and `midGrip.test.ts` take their class list from the `@hw` sheets that have a recipe (so the new sheets are tested too); `carryGrip.ts` gets the same `copyOf` fall-back; `tests/data/heroProfiles.test.ts` gains the new class's row.
- **The pair sheets are kept** (not retired): with `?weapons=0` the game still reads `<class>`. They are retired only if the switch is removed.
- **Atlas.** A classic `@hw` sheet has 51 to 63 frames; the page budget and party-based page loading are re-measured after the pilot pair, before the tranches.
- **Out of scope:** field (walk-about) sheets, the 22 Remix weapons, the lance pair.

## 7. Order

1. **Pilot: two pairs.** Barbarian / berserker (warrior -> knight copy, four profiles, sword base) and hunter / ranger (thief -> ninja copy: the promotion that adds two profiles, and a claw on the punch row). Goals, each measured: (a) rod-first drawings pose as well as weapon drawings (each figure against its pose guide, spec 6.2); (b) the bare copy of a rod drawing passes the copy check at the first try; (c) the 3 x 3 attack sheet holds three profiles without swapped hands; (d) the promoted class from the base's drawing keeps the poses (`samepose.py` against the base); (e) renders used against the 42 planned (barbarian 10, berserker 10, hunter 10, ranger 12); (f) walk and run: legs alternate by the hip line on every class, the same carry hand, and how many one-figure fixes the run needed. The user reviews the pilot in the game and on a review page before anything else is rendered.
2. If (a) fails, fall back for that sheet type to drawing-with-weapon -> rod copy -> bare copy (3 renders); if (c) fails, attacks go back to one profile per sheet. The plan's count is then restated before the tranches.
3. Tranches by model class (the pose guides and prompt skeleton are shared inside one): warrior -> knight copies (6 pairs, less the lance pair), thief -> ninja (5), monk -> master (5; the first of these also proves the nunchaku tuck), red mage (5), black mage (3; pole base), white mage (2; pole base). One pair is finished (imported, linted, on the review page) before the next starts; a usage limit, sign-in or CAPTCHA stops the run and is reported.

The pilot does not test the pole (staff) rod hold; it is first tried on the first black-mage pair, which is reviewed like a pilot.

## 8. Decisions for the user (named N so they do not collide with the HW plan's U numbers)

- N1. One rod per sheet with the other weapon types by data (recommended; 10 renders a class), or a rod copy per weapon type as ruled on 2026-12-17 (about 10 + 4 x (types - 1): near 26 for a warrior copy). A per-type copy is still added wherever a hold reads wrong in review.
- N2. The promoted class drawn from the base's accepted drawing in the same poses (recommended), or drawn fresh.
- N3. The painted signature weapons (bow, lute, two axes): dropped from the `@hw` sheets since the equipped weapon is overlaid, with props kept case by case on the card (recommended), or kept.
- N4. No real-weapon drawing: the rod drawing is the first render and its rod is checked against a stated length instead of a drawn weapon (recommended; it is what halves the count). The fall-back if the pilot shows stiff poses is drawing -> rod copy -> bare copy for that sheet type.
- N5. The run: drawn as its own 2 x 2 sheet with one-figure fixes (recommended, as the classic 12), or not drawn for new classes (the walk keys played faster), which saves 2 planned renders a class and the sheet that fails most.

## 9. Acceptance (the process is "ready" when)

- Both pilot pairs are imported with every drawn key from this route; section 4's checks pass (`hero_hw.py check` OK, `sprite_lint` 0 errors, the HW tests and `npm run play` green); the user has accepted them on the review page and in the game (`?mute=1&scenario=<a pilot scenario with the four pilot classes>`).
- The renders used and the fixes needed are reported against the plan, and the count for the remaining 23 pairs is restated.
- The prompt generator, the copy check and the importer changes are committed; the card template exists.

## 10. Risks

- A hero asked to hold a plain rod may pose stiffly or the rod may be styled: the pilot's goal (a); fall-back in 7.2.
- Nine attack figures in one image may swap hands between rows: the prompt names the hand per row; goal (c).
- Types by data may look wrong for a pole or a two-handed weapon on carry frames: the heavy and staff attacks have their own drawn rows; a per-type copy is added only where review shows it.
- Promoted-from-base may carry a base defect into both: the base is accepted first.
- ChatGPT usage limits are unknown: the run stops and reports; nothing depends on a day's quota.
