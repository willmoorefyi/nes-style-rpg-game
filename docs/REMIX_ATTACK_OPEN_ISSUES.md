# Pass RA open issues (the one list a future agent works from)

Everything still open after the import rounds of pass RA (`docs/REMIX_ATTACK_PLAN.md`), as of 2026-12-22: 44 live classes on the branch `ra`. The sources were `$TF_WIP_DIR/review/ra/NOTES.txt`, `RENDER_LEDGER.md`, `HAND_AUDIT.md` and `REVIEW.html`; they are work-folder files and not the record. This file and its part 2 are.

- Part 2, `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`: section 1, art defects per class (RA-I-001 to RA-I-098).
- This file: sections 2 to 6 (engine and importer gaps, missing items, tool follow-ups, process items, closed rulings).

## How to use

1. **Acceptance rules first.** The one authority for what is a defect is the tools repo's `hw/webui/newclass/ACCEPTANCE.md` (N1 to N5 are not defects, D1 to D4 are, J1 to J4 say how to judge). Read it before acting on any row.
2. **No single-figure fix renders** unless the defect breaks play, and then batched per class when ChatGPT is available again (Sunday 2026-12-27). A defect every attempt shares is a wording problem (J2): fix the card or the prompt words before any render. Nothing prepares fix packs by default.
3. **Closed rulings are not reopened** (section 6). Do not chase them, re-render them or list them as defects again.
4. **Ids are stable**: RA-I-0xx art, 1xx engine and importer, 2xx items, 3xx tools, 4xx process, 6xx closed. Never renumber; append the next free number of the block; change only the status (open, needs user, deferred, closed) and say how a row was closed.
5. **Every import round** appends its new defects here and closes the ones it fixed (the rule is in `docs/agents/heroes.md`).
6. "unverified" marks a statement the sources do not settle: check it before acting.
7. No commit hashes: name the round, the ruling or the date.

## 2. Engine and importer gaps

| Id | Area | What is wrong | Classes | Proposed fix | Status |
|----|------|---------------|---------|--------------|--------|
| RA-I-101 | Layers | There is no shield-over-weapon layer: where the drawing has the shaft behind the shield, the weapon is drawn across the shield's face (strike keys 1, 2, 4 and DEFEND). The user liked the weapon hiding behind the shield on the legionnaire. | shieldmaiden, valkyrie (and any shield class) | A per-sheet shield patch drawn over the weapon, as the fist patch is | open |
| RA-I-102 | Shared rod | A derived hold group has no layer of its own: it takes the base rod's layer per key, so each class needs hand-sets (`grips.<key>.z`, `types_z` for a kept copy) where a short weapon vanishes or the walk reads on two layers. | every shared-rod class | A per-group layer rule in `sharedRod` (short groups in front where the base is behind) | open |
| RA-I-103 | Bridges | Bridges that fail their checks show the whole key instead: clockmaker `mv_tick_thrust_b2` / `b3`, tinker `mv_bonk_b3`, plague_doctor `mv_cane_rap_b2`, druid `cast_gather` (READY shown), fencer `mv_lunge_b2`, duelist `kneel_in2`, void_walker `kneel_in2`. | as listed | None needed in play (a held frame); a bridge redraw only if the snap shows | deferred |
| RA-I-104 | Bridges | Bridges that keep the carried grip because the fist moved far from it (px, from the atlas build of 2026-12-22): witch_hunter cast and kneel bridges, `mv_fire_b1` / `b2`, `mv_backhand_b1` (23 to 57); tinker cast, kneel, `mv_bonk_b1`, `mv_fire_b1` to `b3` (14 to 55); dragoon cast, kneel, `mv_plunge_b1` to `b3` (11 to 52); dancer_hero cast, `kneel_in1`, the three moves' `b1`, pirouette and lash `b3` (14 to 38); legionnaire `kneel_in2` (31); mystic_warrior cast rise and release, `kneel_in2`, `mv_salute_sweep_b2` / `b3` (15 to 49; the hand fit finds armour, RA-I-096); necromancer `mv_reap_b2` (11); abyssal_knight `kneel_in1` / `in2`, `mv_anchor_drop_b2` / `b3` (11 to 26); inquisitor cast rise and release, `mv_overhead_b3`, `mv_lash_b3` (12 to 24); machinist cast, `mv_bonk_b1`, `mv_hip_fire_b1` (10 to 22); chronomancer `cast_gather` and the three moves' `b1` (12 to 13). Look for a weapon jump there. | as listed | Refit the hand on the bridge from the next key's grip when the carried one is over a limit | open |
| RA-I-105 | Bridges | The same with a small move (5 to 7 px), not expected to show: aeronaut, apothecary, arquebusier, blade_dancer, clockmaker, duelist, fencer, shaman, bard `kneel_in*`, plague_doctor `mv_lob_b2`, bard `mv_strum_b3` (10) and `mv_flourish_cut_b3`, shaman `mv_stamp_sweep_b2`, druid `mv_vine_lash_b2`, mystic_warrior `kneel_in1` and `mv_salute_sweep_b1`, necromancer `cast_gather`, `kneel_in1` and the four moves' `b1` (hand patch), arquebusier `mv_fire_b2`, paladin `mv_sky_cut_b3`, samurai `mv_draw_cut_b2`, centurion `mv_overhand_b1` (hand patch). | as listed | None | deferred |
| RA-I-106 | `rest: hidden` | The ronin and the samurai hide the weapon outside a move (the scabbard is painted), but their sheets draw the rod out in the hand on the walk, CAST, VICTORY and the item keys: the game shows an empty fist there. `rest: shown` is one word per class. | ronin, samurai | The user's choice: shown or hidden | needs user |
| RA-I-107 | Long gun | The long gun is drawn on the bow pose's body: the atlas has one body cell a key, so the gun takes the copy's angle and fist place only; the second hand is not on the gun. Per-group body cells are not built. | hunter, ranger | Per-group body cells for the firing keys, or accept | deferred |
| RA-I-108 | `record` | A re-run of `record` drops recipe fields set by hand on a row: the berserker's sheet A `marker_tol 125` is the known case ("set it again"). Other hand-sets (`grips`, `types`, `types_z`, `key_scale`, `oversize`, `recolour`, `palette_skip`, `rod_angles`, `second_rod.near`, `off_z`, `known`) were kept by the re-records done so far; not tested field by field. | every class with hand-sets | A selftest that re-records a class and compares the recipe | open |
| RA-I-109 | Marked grip | A hand-marked grip on a key (`grips.<key>: {at, angle}`) takes the hand fit's angle; the given angle is only its prior (paladin READY_GAUGE asked 39, got 349). A key's angle cannot be relied on when set by hand (the shieldmaiden's CHANT_B kept its 330: the fist is hidden there). | paladin; any marked key | Let a marked `angle` stand when `fixed: true` is given | open |
| RA-I-110 | Bare copy | The wide search for the body-only copy (48 px) runs for shared-rod classes only; an older class with the same fault keeps it (berserker `mv_leap_cross_k2`, 8 px; aeronaut EVADE, 8 px). | berserker, aeronaut | Allow `wide` per recipe row | open |
| RA-I-111 | Float classes | `mv_hover_strike_b2` turns the weapon from level to upright in one step (fallback weapons only). The review pages do not draw the flight or the blink. | gravity_adept, void_walker | None | deferred |
| RA-I-112 | Dual classes | KNEEL carries no off grip (the off weapon is not drawn there); one-weapon moves of a two-rod class have no off grip on their bridges. | sky_captain, blade_dancer | An off grip on KNEEL once RA-I-045 is redrawn | deferred |
| RA-I-113 | Lance pair | The new 80 x 80 `@hw` sheets are what a battle shows while the weapon overlay is on; pass CL's oversize 160 x 144 lance sheets stay live as the `?weapons=0` sheets. Two looks for one class. | landsknecht, dragoon | See RA-I-405 | needs user |
| RA-I-115 | Copy registration | A kept copy whose rod reaches far past the figure on both sides is compared with the base at a small search bound and fails (plague_doctor sheet W's pole copy, IoU 0.50 to 0.56). The wide search exists for the body-only copy only. | plague_doctor | The wide search for kept copies too | open |
| RA-I-114 | Whip frames | The inquisitor's lash is plain (no named whip wind / snap frames), and a flail has none either. | inquisitor; flail classes | With the flail art (RA-I-203) | deferred |

## 3. Missing items and weapon art

A move is wired for each family below, but no item of `assets/data/items.yaml` has that family, so no party can equip one in play. "Preview" means a shape exists in `assets/sprites/weapons-ai.json` (`preview_<family>`) for review pages and debug scenarios only.

| Id | Family | Art | Classes and moves it blocks | Proposed fix | Status |
|----|--------|-----|-----------------------------|--------------|--------|
| RA-I-201 | gun | none (the preview crossbow stands in and is short for a long gun) | arquebusier fire, rifleman kneel_fire, aeronaut fire, sky_captain flourish_fire | Items and overlay art (plan question Q5: how many items a family) | open |
| RA-I-202 | pistol | none (scenarios use a knife or the crossbow; the shot flies with no pistol sprite) | arquebusier fire, rifleman kneel_fire, duelist side_shot, aeronaut fire, sky_captain point_fire, witch_hunter fire, inquisitor fire, machinist hip_fire | As RA-I-201 | open |
| RA-I-203 | flail | none (pages use a stand-in weapon) | inquisitor lash, cleric lash, paladin lash, clockmaker pendulum, chronomancer pendulum, plague_doctor censer_swing | As RA-I-201, with whip-style frames | open |
| RA-I-204 | harpoon | none (the preview spear stands in) | diver harpoon_throw, abyssal_knight harpoon_throw | As RA-I-201 | open |
| RA-I-205 | polearm | none | landsknecht braced_thrust, dragoon plunge | As RA-I-201 | open |
| RA-I-206 | tool | none | tinker bonk, machinist bonk, apothecary flick, plague_doctor flick (a knife plays the same move) | As RA-I-201 | open |
| RA-I-207 | fan | none (the throw flies the preview chakram) | dancer_hero pirouette, blade_dancer double_spin | As RA-I-201 | open |
| RA-I-216 | flask | none | apothecary lob, plague_doctor lob | As RA-I-201 | open |
| RA-I-217 | instrument | none (pages show a rapier or a staff on the instrument's grips) | bard strum, virtuoso windmill_strum | As RA-I-201 | open |
| RA-I-218 | scythe | none | druid hook_pull (a knife plays the same move), necromancer reap (nothing plays it: pages show a great sword on its grips) | As RA-I-201 | open |
| RA-I-219 | tome | none | warlock invoke, necromancer invoke (the preview orb plays the same move) | As RA-I-201 | open |
| RA-I-208 | chakram | preview | gravity_adept hover_strike, void_walker rift_strike, dancer_hero throw, clockmaker gear_throw, chronomancer gear_throw | Items; final art | open |
| RA-I-209 | whip | preview (the nunchaku's art, wind / snap frames) | beastmaster lash, summoner lash, fencer lash, duelist lash, dancer_hero ribbon_lash, blade_dancer ribbon_lash, druid vine_lash | Items; final art | open |
| RA-I-210 | crossbow | preview (a rod shape) | hunter shoot, ranger kneel_shot, arquebusier fire, rifleman kneel_fire, witch_hunter fire, inquisitor fire, tinker fire, machinist hip_fire | Items; final art | open |
| RA-I-211 | bow | preview (a staff shape held at its middle) | hunter shoot, ranger kneel_shot, samurai overhead_draw | Items; final art | open |
| RA-I-212 | spear | preview (a staff shape) | legionnaire stab, centurion overhand, ranger throw, samurai thrust, diver lunge, abyssal_knight lunge, landsknecht braced_thrust, dragoon plunge, shieldmaiden shield_strike, valkyrie turn_strike, shaman stamp_sweep, druid thump, rune_knight rune_cut, mystic_warrior salute_sweep | Items; final art | open |
| RA-I-213 | mace | preview | gravity_adept hover_strike, void_walker rift_strike, inquisitor overhead, shieldmaiden shield_strike, valkyrie turn_strike, cleric overhead, paladin sky_cut, shaman stamp_sweep, druid thump, rune_knight rune_cut, mystic_warrior salute_sweep | Items; final art | open |
| RA-I-214 | orb | preview | gravity_adept hover_strike, void_walker rift_strike, warlock invoke, necromancer invoke | Items; final art | open |
| RA-I-215 | off-hand items | none beyond the barbarian line's slot | sky_captain, blade_dancer are two-rod classes with no off-hand slot (plan question Q4) | The user's decision | needs user |

## 4. Tool and prompt follow-ups (tools repo, `hw/webui/newclass/`)

| Id | Tool | What is wrong | Proposed fix | Status |
|----|------|---------------|--------------|--------|
| RA-I-301 | Card wording | A key whose weapon fist is described at the rear hip or behind the head with the other arm forward is drawn with the rear arm, on both providers (ranger throw K1, beastmaster and summoner cut K1, sky_captain swoop K1; cured on the aeronaut, fencer, duelist, samurai by the h2 words). | Apply the h2 wording to the cards still open (RA-I-008, 021, 022, 046) | open |
| RA-I-302 | Card wording | Shield arms swap inside a strike (valkyrie turn strike K2; the shieldmaiden's first attempt). | Name the shield arm and the rod arm in every key of the row | open |
| RA-I-303 | Card wording | A two-rod class's KNEEL trails both rods from one fist (sky_captain); DEFEND drew two green rods in one fist (blade_dancer). The coordinator's list also names the KNEEL guide's fist position. | State one rod a fist on KNEEL and DEFEND; check where the guide puts KNEEL's fist | unverified |
| RA-I-304 | Card wording | The walk of a robed or long-coated class is drawn hip-length over trousers (chronomancer W; plague_doctor W stride frames, in both attempts). | State the hem length on sheet W, in every frame | open |
| RA-I-305 | `copies.py` | The long-gun copy of a non-firing key asked for the shoulder hold in both hands. Later copies (ranger r3, aeronaut r2, sky_captain) carry it one-handed, so the wording appears changed. | Confirm in `copies.py` | unverified |
| RA-I-306 | `copies.py`, cards | The one-hand copy of a two-hand row says "the same hand or hands", and the tool's REAR fist contradicted the card's `copy_notes` FRONT hand (arquebusier card): ChatGPT stopped to ask each time. The r2 copies used the front fist. | Drop "or hands"; make the card and the tool agree | unverified |
| RA-I-307 | Gemini | Follow-ups in the drawing's own chat fail ("unavailable in this turn"): every copy goes by the attach form in a new chat. | Keep `--attach` the default for `--via gemini` | open |
| RA-I-308 | Gemini | Figures whose rod hand is placed by words against the guide (sheet A CAST, sheet D CHANT_B and ITEM of a thief-based card) come out with the rod unheld or a third hand, the same on every attempt. | Draw those sheets on ChatGPT, or put the rod in the guide | open |
| RA-I-309 | Gemini | Content refusals ("interests of third-party content providers" unless said): the chronomancer's sheet D pole copy, twice (`D-rod_pole.png` is missing, RA-I-080); warlock sheet A once (accepted after the card was reworded) and its pole copies on A and W (D's not sent, RA-I-097); dark_fighter_hero sheet A once; sage_hero sheet A twice ("Sorry I can't help with that image": the message is about an attached image, not the text). A class with no sheet A cannot be drawn at all (RA-I-407). | Change the wording or the attached image, or draw these on ChatGPT from 2026-12-27 | open |
| RA-I-310 | Gemini | Rods drawn loose: lengths +20 to +140 %, thick, sometimes with sword guards (duelist C, clockmaker C first attempts); output is 2048 px or larger JPEG. Length is not a reject reason (N3). | None; note for whoever reads `checks.py rods` | deferred |
| RA-I-311 | Gemini | An extra rod stub in no fist (shieldmaiden, valkyrie DEFEND; shieldmaiden KNEEL on one attempt). The guide now draws the rod at the card's angle and the prompt asks for exactly one rod; not seen since. | Watch DEFEND on the next shield class | deferred |
| RA-I-312 | Gemini | A bare copy drew a green flask in the fist (clockmaker A, first attempt). | None; re-roll when later sheets attach the file | deferred |
| RA-I-313 | `checks.py skeleton` | Hands are points: it passed an arm swap (beastmaster cut K1), three hands (fencer D first attempt), an unheld rod (aeronaut CAST), and passed and failed the same drawing (samurai C). Trust the limb trace. | Keep the limb-trace review; no tool change planned | open |
| RA-I-314 | `checks.py skeleton` | Noise: "sequence changes arms" on every two-handed row; a wounded KNEEL fails against the stock upright kneel where the card has no `skeleton_keys` (arquebusier); a cyan tip outside the read column (ronin C K2). | `skeleton_keys` for the KNEEL override; skip the arm line on two-hand rows | open |
| RA-I-315 | `checks.py rods` | Fix drawings and their same-chat copies come back with dull green rods ("no rod found"); the importer reads them (tolerances to 190). | Attach-form copies give bright rods; no check change | deferred |
| RA-I-316 | `fix.py` | Pole copies of a fix pack come out at about twice the stated length (legionnaire A and D fixes). | Not needed under J4 (no copies); fix if copies return | deferred |
| RA-I-317 | Sprite lint | Known false errors: `side` on the shieldmaiden's strike keys (the shield thrust forward, same arm) and on the rune knight's cut keys 2 and 3 (2 errors; the mystic warrior's sweep 3 warnings: the shield before the body on READY, on the rear arm in the cut, same arm by eye); thin band on the samurai's thrust keys (the scabbard). | A per-sheet allow list with a reason | open |

## 5. Process items awaiting the user

| Id | Item | State | Status |
|----|------|-------|--------|
| RA-I-401 | Merge of `ra` to `mainline` | Nothing is pushed. Each import round passed `npm run play`; `npm run verify` has never been run on the branch. Merge only on the user's visual sign-off of `REVIEW.html`. | needs user |
| RA-I-402 | Remaining classes | Six classes are not imported. scholar_hero is rendered and waits for its pair; automaton is in progress per the ledger (sheet D's bare copy next), android after it. Blocked: sage_hero, dark_fighter_hero, death_knight_hero (RA-I-407). ChatGPT is out until 2026-12-27. | open |
| RA-I-403 | Disk cleanup | `$TF_WIP_DIR/packs` is 3.6 GB (duplicate packs, rejected attempts `_a`, `_b`, parked `_x` files); the tracked renders under `assets-src/gen/user_art/` could be recompressed losslessly before the merge; sender scratch sits in the main checkout's `.playwright-mcp/ra/`. Nothing is deleted without the user. | needs user |
| RA-I-404 | Combined rod-and-bare image | The idea of one image carrying the rod drawing and the bare copy (halving the requests) is untested. From the coordinator's list; not in the sources. | unverified |
| RA-I-405 | Lance pair: new sheets or the oversize art | The landsknecht and the dragoon show the new 80 x 80 sheets with the overlay on and pass CL's oversize lance sheets with `?weapons=0` (the old copies are archived under `approved/_retired/`). The user chooses which is the class's look. | needs user |
| RA-I-406 | Fix batch of 2026-12-27 | Candidates if the user wants them, one pack a class: RA-I-008, 021, 022, 045, 046, 047, 051, 066, 068, 071, 073, 079, 082, 085; RA-I-014 and 018 on request. | needs user |
| RA-I-407 | Classes blocked by Gemini's content refusals | sage_hero sheet A was refused twice (for an attached image) and dark_fighter_hero sheet A once (2026-12-22), so neither class has a body-only copy to draw sheets W, D, C from; death_knight_hero is held (its sheet A redraws the dark fighter's); scholar_hero is complete but waits for sage_hero. Blocked until ChatGPT returns (2026-12-27) or the wording changes. Not blocked any more: warlock (sheet A accepted after the card was reworded, the move now `dagger_stab`; imported without its pole copies, RA-I-097) and necromancer. Still missing for the same reason: the chronomancer's sheet D pole copy (RA-I-080) and the warlock's three. | needs user |

## 6. Closed by the user's ruling (do not chase)

| Id | Subject | Ruling |
|----|---------|--------|
| RA-I-601 | The weapon in another hand between READY and a separate pose or sequence (CAST, CHANT, ITEM, a move, the victory poses) | Not a defect (N1; 2026-12-16, restated 2026-12-21) |
| RA-I-602 | A figure facing the other way | Not a defect: the importer mirrors (N2) |
| RA-I-603 | Figure size, rod length | Not a defect: normalised in the cutter (N3) |
| RA-I-604 | A pole or long rod below the ground line | Not a defect (N4; 2026-12-20) |
| RA-I-605 | beastmaster walk | Fine as it is: the contacts alternate to the user's eye (2026-12-20) |
| RA-I-606 | berserker OFFHAND | Fine as it is (2026-12-20) |
| RA-I-607 | legionnaire READY and the CHANT_B bow | READY is fine: the weapon partly hidden behind the shield is liked; the slight bow is accepted (2026-12-20) |
| RA-I-608 | void_walker shards on KNEEL and VICTORY_B | Not a problem (2026-12-20) |
| RA-I-609 | summoner lighter frames (sheet C, WALK_C) and the WALK_C knife | Acceptable (2026-12-20) |
| RA-I-610 | centurion overhand K2 crouch | Accepted (2026-12-20; from the coordinator's list, NOTES records only "visible: partly") |
| RA-I-611 | Group copies | New classes are drawn with one rod; drawn copies only for `pole` (staff classes) and `longgun` on sheets A, W, D (shared rod, 2026-12-21). Do not render other copies. |
| RA-I-612 | Fixed and imported, listed so they are not raised again | hunter and ranger CAST, CHANT_B, ITEM, cut K1 (h1); barbarian and berserker OFFHAND and CHANT_B both weapons (h1); beastmaster and summoner CAST and lash K1 (h1); fencer and duelist lash K1, samurai thrust K1 / K3, aeronaut CAST, CHANT_B, ITEM, swoop K1 (h2); arquebusier D knife copies; ranger trousers (sheet C2); barbarian cross K4 arms (C7) |
