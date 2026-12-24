# Pass RA open issues (the one list a future agent works from)

Everything still open after the import rounds of pass RA (`docs/REMIX_ATTACK_PLAN.md`), as of 2026-12-23: 50 live classes (every class of the plan) on the branch `ra`. The sources were `$TF_WIP_DIR/review/ra/NOTES.txt`, `RENDER_LEDGER.md`, `HAND_AUDIT.md` and `REVIEW.html`; they are work-folder files and not the record. This file and its part 2 are.

- Part 2, `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`: section 1, art defects per class (RA-I-001 to RA-I-099, then RA-I-701 on).
- This file: sections 2 to 9 (engine and importer gaps, missing items, tool follow-ups, process items, closed rulings, the re-render queue, the next tasks, the browser battle pass of 2026-12-24).

Rulings of 2026-12-22 (the user's review of `12-22-review.html`): written into the rows they close or change ("Ruling 2026-12-22: ..."), the redraw list is RA-I-406.

## How to use

1. **Acceptance rules first.** The one authority for what is a defect is the tools repo's `hw/webui/newclass/ACCEPTANCE.md` (N1 to N5 are not defects, D1 to D4 are, J1 to J4 say how to judge). Read it before acting on any row.
2. **No single-figure fix renders** unless the defect breaks play, and then batched per class when ChatGPT is available again (Sunday 2026-12-27). A defect every attempt shares is a wording problem (J2): fix the card or the prompt words before any render. Nothing prepares fix packs by default.
3. **Closed rulings are not reopened** (section 6). Do not chase them, re-render them or list them as defects again.
4. **Ids are stable**: RA-I-0xx and 7xx art, 1xx engine and importer, 2xx items, 3xx tools, 4xx process, 6xx closed. Never renumber; append the next free number of the block; change only the status (open, needs user, deferred, closed) and say how a row was closed.
5. **Every import round** appends its new defects here and closes the ones it fixed (the rule is in `docs/agents/heroes.md`).
6. "unverified" marks a statement the sources do not settle: check it before acting.
7. No commit hashes: name the round, the ruling or the date.

## 2. Engine and importer gaps

| Id | Area | What is wrong | Classes | Proposed fix | Status |
|----|------|---------------|---------|--------------|--------|
| RA-I-101 | Layers | There is no shield-over-weapon layer: where the drawing has the shaft behind the shield, the weapon is drawn across the shield's face (strike keys 1, 2, 4 and DEFEND). The user liked the weapon hiding behind the shield on the legionnaire. | shieldmaiden, valkyrie (and any shield class) | A per-sheet shield patch drawn over the weapon, as the fist patch is Ruling 2026-12-22: leave, no layer (confirmed). | closed |
| RA-I-102 | Shared rod | A derived hold group has no layer of its own: it takes the base rod's layer per key, so each class needs hand-sets (`grips.<key>.z`, `types_z` for a kept copy) where a short weapon vanishes or the walk reads on two layers. | every shared-rod class | A per-group layer rule in `sharedRod` (short groups in front where the base is behind) | open |
| RA-I-103 | Bridges | Bridges that fail their checks show the whole key instead: clockmaker `mv_tick_thrust_b2` / `b3`, tinker `mv_bonk_b3`, plague_doctor `mv_cane_rap_b2`, druid `cast_gather` (READY shown), fencer `mv_lunge_b2`, duelist `kneel_in2`, void_walker `kneel_in2`. | as listed | None needed in play (a held frame); a bridge redraw only if the snap shows | deferred |
| RA-I-104 | Bridges | Bridges that keep the carried grip because the fist moved far from it (px, from the atlas build of 2026-12-22): witch_hunter cast and kneel bridges, `mv_fire_b1` / `b2`, `mv_backhand_b1` (23 to 57); tinker cast, kneel, `mv_bonk_b1`, `mv_fire_b1` to `b3` (14 to 55); dragoon cast, kneel, `mv_plunge_b1` to `b3` (11 to 52); dancer_hero cast, `kneel_in1`, the three moves' `b1`, pirouette and lash `b3` (14 to 38); legionnaire `kneel_in2` (31); mystic_warrior cast rise and release, `kneel_in2`, `mv_salute_sweep_b2` / `b3` (15 to 49; the hand fit finds armour, RA-I-096); necromancer `mv_reap_b2` (11); abyssal_knight `kneel_in1` / `in2`, `mv_anchor_drop_b2` / `b3` (11 to 26); inquisitor cast rise and release, `mv_overhead_b3`, `mv_lash_b3` (12 to 24); machinist cast, `mv_bonk_b1`, `mv_hip_fire_b1` (10 to 22); chronomancer `cast_gather` and the three moves' `b1` (12 to 13). Look for a weapon jump there. | as listed | Refit the hand on the bridge from the next key's grip when the carried one is over a limit | open |
| RA-I-105 | Bridges | The same with a small move (5 to 7 px), not expected to show: aeronaut, apothecary, arquebusier, blade_dancer, clockmaker, duelist, fencer, shaman, bard `kneel_in*`, plague_doctor `mv_lob_b2`, bard `mv_strum_b3` (10) and `mv_flourish_cut_b3`, shaman `mv_stamp_sweep_b2`, druid `mv_vine_lash_b2`, mystic_warrior `kneel_in1` and `mv_salute_sweep_b1`, necromancer `cast_gather`, `kneel_in1` and the four moves' `b1` (hand patch), arquebusier `mv_fire_b2`, paladin `mv_sky_cut_b3`, samurai `mv_draw_cut_b2`, centurion `mv_overhand_b1` (hand patch). | as listed | None | deferred |
| RA-I-106 | `rest: hidden` | The ronin and the samurai hide the weapon outside a move (the scabbard is painted), but their sheets draw the rod out in the hand on the walk, CAST, VICTORY and the item keys: the game shows an empty fist there. `rest: shown` is one word per class. | ronin, samurai | The user's choice: shown or hidden Ruling 2026-12-22: shown. Both rows are `rest: shown` and the draw cut's key 1 no longer hides the weapon; READY and the four walk keys (both), READY_GAUGE and CHANT_B (ronin) and KNEEL (samurai) are hand-set in front of the body so a short Classic weapon does not lie wholly behind the hip (H9; picture `$TF_WIP_DIR/review/ra/r1222/A1_A2_ronin_samurai_shown.png`); the engine keeps `rest: hidden` for a later class. Confirmed by the user 2026-12-23 (A10). | closed |
| RA-I-107 | Long gun | The long gun is drawn on the bow pose's body: the atlas has one body cell a key, so the gun takes the copy's angle and fist place only; the second hand is not on the gun. Per-group body cells are not built. | hunter, ranger | Per-group body cells for the firing keys, or accept | deferred |
| RA-I-108 | `record` | A re-run of `record` drops recipe fields set by hand on a row: the berserker's sheet A `marker_tol 125` is the known case ("set it again"). Other hand-sets (`grips`, `types`, `types_z`, `key_scale`, `oversize`, `recolour`, `palette_skip`, `rod_angles`, `second_rod.near`, `off_z`, `known`) were kept by the re-records done so far; not tested field by field. | every class with hand-sets | A selftest that re-records a class and compares the recipe | open |
| RA-I-109 | Marked grip | A hand-marked grip on a key (`grips.<key>: {at, angle}`) takes the hand fit's angle; the given angle is only its prior (paladin READY_GAUGE asked 39, got 349). A key's angle cannot be relied on when set by hand (the shieldmaiden's CHANT_B kept its 330: the fist is hidden there). | paladin; any marked key | Let a marked `angle` stand when `fixed: true` is given Ruling 2026-12-22: `lock: true` on a marked grip makes its point and angle stand (the recipe's existing switch; paladin READY_GAUGE, inquisitor WALK_A). | closed |
| RA-I-110 | Bare copy | The wide search for the body-only copy (48 px) runs for shared-rod classes only; an older class with the same fault keeps it (berserker `mv_leap_cross_k2`, 8 px; aeronaut EVADE, 8 px). | berserker, aeronaut | Allow `wide` per recipe row | open |
| RA-I-111 | Float classes | `mv_hover_strike_b2` turns the weapon from level to upright in one step (fallback weapons only). The review pages do not draw the flight or the blink. | gravity_adept, void_walker | None | deferred |
| RA-I-112 | Dual classes | KNEEL carries no off grip (the off weapon is not drawn there); one-weapon moves of a two-rod class have no off grip on their bridges. | sky_captain, blade_dancer | An off grip on KNEEL once RA-I-045 is redrawn | deferred |
| RA-I-113 | Lance pair | The new 80 x 80 `@hw` sheets are what a battle shows while the weapon overlay is on; pass CL's oversize 160 x 144 lance sheets stay live as the `?weapons=0` sheets. Two looks for one class. | landsknecht, dragoon | See RA-I-405 Ruling 2026-12-22: the new sheets are the class's look (RA-I-405). | closed |
| RA-I-115 | Copy registration | A kept copy whose rod reaches far past the figure on both sides is compared with the base at a small search bound and fails (plague_doctor sheet W's pole copy, IoU 0.50 to 0.56). The wide search exists for the body-only copy only. | plague_doctor | The wide search for kept copies too | open |
| RA-I-114 | Whip frames | The inquisitor's lash is plain (no named whip wind / snap frames), and a flail has none either. | inquisitor; flail classes | With the flail art (RA-I-203) | closed (pass RW: the whips' named frames; a flail is handle, link and head, the whole flail taut on a strike) |
| RA-I-116 | Unplayed keys | The `cut` keys of the beastmaster and the summoner (`mv_cut_k1..3` and bridges) stay on their sheets and in the atlas after the ruling of 2026-12-22 took the move away; nothing plays them. With the rake as the fallback, a weapon outside the class's families (a Classic knife or sword) is held at rest and not drawn during the move (the rake's keys hold no rod; the beastmaster's rake frames are listed in `weaponHands.hiddenStaff`). In play that is the monk line's staves on the beastmaster and the masamune on both. Browser pass of 2026-12-24: the summoner's cat claw (a weapon of its own families) is likewise drawn at READY and not on the rake's keys, so the rake looks bare-handed (screenshot `$TF_WIP_DIR/review/ra/browser-pass/faults/RA-I-116_summoner_cat_claw_not_drawn.png`). | beastmaster, summoner | Drop the row at the class's next re-record; none before | deferred |
| RA-I-117 | Remix battles do not play the moves | The Remix stage (`remixStage.ts`, pass RG and the abilities) picks the classic attack styles and the ranged motion; a new class in a Remix battle does not play its attack moves. | every RA class in Remix mode | Teach the Remix stage `moveOf` (as `BattleAnimationController` does) | closed (pass RW: `remixMovePlayer.ts` plays the move inside the stage time) |
| RA-I-118 | Review pages | `hero_hw_poses.py --moves` draws every key with the plain weapon: it does not apply a move step's `overlay` (hidden, drawn, named) nor the flail's taut strike frame, and it uses fixed key times. The 2026-12-23 weapon pictures were built with a scratch wrapper that applies them; the older move GIFs were not. Projectiles are never drawn | every class with such a step | Read the move's sequence in `hero_hw_poses.moves` (the two files are over 250 lines: split first) | open |
| RA-I-119 | Weapon gone after the strike | Seen in the browser pass of 2026-12-24 (section 9): on four moves the weapon is not drawn from the end of the strike to the step back, about 100 frames in which the hero stands empty-handed while the number shows. The void walker's orb after the blink (gone from the frame after the hit until the walk home); the whaler's harpoon and the fishing harpoon after they reel back (the tether also ends about 20 px off the fist); the plague doctor's knife after the flick (hands at the belt, no knife). The move's last key is held through the whole result phase, so a key that hides or tucks the weapon shows for that long. Screenshots: `$TF_WIP_DIR/review/ra/browser-pass/faults/RA-I-119_*.png`. | void_walker, abyssal_knight, diver, plague_doctor | Show the weapon again on the held last key (an `overlay` on the last step, or return to READY when the sequence ends); the tether's end follows the fist | open |
| RA-I-120 | Two-weapon moves, empty off hand | A hero of a two-weapon class with nothing in the off hand still plays the off-hand swing: the main weapon's slash lands, the goblin does not react, and the number and the recoil come 12 frames later on an empty-fist swing with no effect (`resolve: 4` in `weapon-motion.yaml`, by the data's own comment). Seen on the barbarian with one hand axe and the blade dancer with a nunchaku; the berserker's one-axe hero plays the same row. Screenshots: `$TF_WIP_DIR/review/ra/browser-pass/faults/RA-I-120_*.png`. | barbarian, berserker, blade_dancer, sky_captain | With an empty off hand resolve on the main weapon's step (and skip or shorten the off swing) | open |
| RA-I-121 | Off-hand weapon at rest | The sky captain's off-hand weapon is not drawn at READY or on key 1: SKYC's knife (the pistol's stand-in) appears on key 2 only, and the shot starts at the sabre's tip; SKYC2's second knife is never drawn (`swoop_cut` is a one-weapon move). The barbarian line and the blade dancer's two fans do show both weapons at rest. Seen after the off-hand slot (T2) merged; RA-I-112 is the same gap on KNEEL and the bridges. Screenshot: `$TF_WIP_DIR/review/ra/browser-pass/faults/RA-I-121_sky_captain_offhand_rest.png`. | sky_captain | An off grip on the sky captain's READY (and the shot from the off hand's muzzle) | open |
| RA-I-122 | Thump reach | The druid's `thump` (staff, cudgel) plants the weapon upright at the druid's own feet; the blunt box and the number land on the goblin about 50 px away with nothing between them, so it reads as a hit at a distance. The shaman's sweep on the same lunge path reaches the goblin. Screenshot: `$TF_WIP_DIR/review/ra/browser-pass/faults/RA-I-122_druid_thump_short.png`. | druid | A longer lunge (`distance`) for the thump, or a ground effect that travels | open |

## 3. Missing items and weapon art

A move is wired for each family below. Classic (`assets/data/items.yaml`) has no item of these families by design; since the merge with pass RG (2026-12-23) the Remix items (`assets/data/remix/items.yaml`) cover most of them with drawn art, and the debug scenarios, the move loops and the review pages show those items (`src/data/PreviewWeapons.ts`: a family's first Remix item). Still without any item: harpoon, fan, flask, tool, tome, instrument and the plain gun. `preview-weapons.yaml` keeps one stand-in, the whip.

| Id | Family | Art | Classes and moves it blocks | Proposed fix | Status |
|----|--------|-----|-----------------------------|--------------|--------|
| RA-I-201 | gun | none: pass RG's long guns are the `musket` family (matchlock to long_rifle, drawn), which no RA class or move lists; RA's `gun` has no item. Scenarios show the light crossbow | arquebusier fire, rifleman kneel_fire, aeronaut fire, sky_captain flourish_fire | Rename RA's `gun` to `musket` in `classFamilies`, the moves and the `longgun` copies (RA-I-220; the coordinator's call) | closed (the long gun is the musket, 2026-12-23) |
| RA-I-202 | pistol | drawn Remix items (flintlock, duelling_pistol, gravity_pistol and more); the move loops show the flintlock, the fight scenarios still a knife or a crossbow | arquebusier fire, rifleman kneel_fire, duelist side_shot, aeronaut fire, sky_captain point_fire, witch_hunter fire, inquisitor fire, machinist hip_fire, automaton piston, android unfold_cut | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-203 | flail | drawn Remix items (threshing_flail to the last); no named wind / snap frames (RA-I-114) | inquisitor lash, cleric lash, paladin lash, clockmaker pendulum, chronomancer pendulum, plague_doctor censer_swing | Pass RG (merged 2026-12-23): covered | closed (pass RW: see RA-I-114) |
| RA-I-204 | harpoon | none: not a pass RG family (the javelin stands in) | diver harpoon_throw, abyssal_knight harpoon_throw | As RA-I-201 | closed (pass RW: three harpoons, sheet w30) |
| RA-I-205 | polearm | drawn Remix items (pike, halberd, naginata, dragon_lance, holy_lance) | landsknecht braced_thrust, dragoon plunge | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-206 | tool | none | tinker bonk, machinist bonk, apothecary flick, plague_doctor flick (a knife plays the same move), automaton piston, android unfold_cut | As RA-I-201 | closed (pass RW: the kit line drawn as family `tool`, sheet w29; a shield-slot piece, `shownPiece`) |
| RA-I-207 | fan | none: not a pass RG family (the throw flies the throwing ring) | dancer_hero pirouette, blade_dancer double_spin | As RA-I-201 | closed (pass RW: the fans drawn, sheet w29b; a shield-slot piece, the blade dancer shows two) |
| RA-I-216 | flask | none: not a pass RG family | apothecary lob, plague_doctor lob | As RA-I-201 | closed (pass RW: three flasks, sheet w30) |
| RA-I-217 | instrument | none (pages show a rapier or a staff on the instrument's grips) | bard strum, virtuoso windmill_strum | As RA-I-201 | closed (pass RW: the instruments drawn, sheet w28; a shield-slot piece) |
| RA-I-218 | scythe | drawn Remix items (harvest_sickle, reapers_scythe, soul_scythe); the necromancer's reap now has a weapon to play it | druid hook_pull (a knife plays the same move), necromancer reap (nothing plays it: pages show a great sword on its grips) | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-219 | tome | none (the crystal orb plays the same move) | warlock invoke, necromancer invoke, scholar_hero gesture, sage_hero raise_tome | As RA-I-201 | closed (pass RW: the tomes drawn, sheet w28; a shield-slot piece) |
| RA-I-208 | chakram | drawn Remix items (throwing_ring to rising_sun); scenarios show the throwing ring | gravity_adept hover_strike, void_walker rift_strike, dancer_hero throw, clockmaker gear_throw, chronomancer gear_throw | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-209 | whip | drawn Remix items (leather_whip and more), but without the lash's named frames (coiled, wind, snap): `preview_whip` (the nunchaku's art) is kept, the one stand-in left in `preview-weapons.yaml` | beastmaster lash, summoner lash, fencer lash, duelist lash, dancer_hero ribbon_lash, blade_dancer ribbon_lash, druid vine_lash | Named frames for the drawn whips, then drop the stand-in | closed (pass RW: every whip has rest, wind and snap frames, sheets w31, w32; `preview_whip` removed 2026-12-23, `preview-weapons.yaml` is an empty list; see RA-I-221) |
| RA-I-210 | crossbow | drawn Remix items (light_crossbow to gastraphetes); scenarios show the light crossbow | hunter shoot, ranger kneel_shot, arquebusier fire, rifleman kneel_fire, witch_hunter fire, inquisitor fire, tinker fire, machinist hip_fire | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-211 | bow | drawn Remix items (short_bow to artemis_bow), but drawn 16 to 24 px long with the grip at the middle, against the staff-length bow RA's sheets were drawn for: on the hunter, the ranger and the samurai the short bow is hidden behind the fist and the others show as a small piece lying across it. Scenarios and pages show the long bow (24 px). The arrow lands one frame sooner than with the stand-in (pins of the hunter and the samurai) | hunter shoot, ranger kneel_shot, samurai overhead_draw | Bow art at the hold's length (about 50 px, upright), or a cut scale for the bow shapes in `weapon_shapes.yaml` (the gear session's call) | closed (pass RW: sheets w27, w27b; a bow's length, a drawn set) |
| RA-I-212 | spear | drawn Remix items (javelin to gungnir); scenarios show the javelin | legionnaire stab, centurion overhand, ranger throw, samurai thrust, diver lunge, abyssal_knight lunge, landsknecht braced_thrust, dragoon plunge, shieldmaiden shield_strike, valkyrie turn_strike, shaman stamp_sweep, druid thump, rune_knight rune_cut, mystic_warrior salute_sweep | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-213 | mace | drawn Remix items (cudgel, iron_mace and more); scenarios show the cudgel | gravity_adept hover_strike, void_walker rift_strike, inquisitor overhead, shieldmaiden shield_strike, valkyrie turn_strike, cleric overhead, paladin sky_cut, shaman stamp_sweep, druid thump, rune_knight rune_cut, mystic_warrior salute_sweep | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-214 | orb | drawn Remix items (crystal_orb, chrono_orb, palantir); scenarios show the crystal orb | gravity_adept hover_strike, void_walker rift_strike, warlock invoke, necromancer invoke, scholar_hero gesture, sage_hero raise_tome | Pass RG (merged 2026-12-23): covered | closed |
| RA-I-215 | off-hand items | none beyond the barbarian line's slot | sky_captain, blade_dancer are two-rod classes with no off-hand slot (plan question Q4) | The user's decision The user, 2026-12-23: a task to complete next (section 8, T2). Done 2026-12-24: the slot exists for both (and the barbarian line). | closed |
| RA-I-220 | family names (RA against pass RG) | see 3.1 | every class of 3.1 | The coordinator decides the renames; nothing is renamed yet | needs user |
| RA-I-221 | whip | the coil at rest is very small (11 x 18 at the fist) and hard to read as a whip. Snap is good. (The wound-back frame lying over the head on the lash's key 1 is not a defect: ruling 2026-12-23, RA-I-613.) | beastmaster, summoner, fencer, duelist, dancer_hero, blade_dancer, druid | A larger coil on a redraw | closed (2026-12-23: the `_rest` rows of `weapon_shapes.yaml` are cut at scale 1.3 from the same sheet w31, was 0.775; the coil is 16 to 18 px wide and 29 px tall, a ring under the handle on every hold frame; no redraw, no pinned fight moved) |
| RA-I-222 | flail | on a move's keys the flail is its taut `drawn` set, one straight 36 to 38 px piece: it reads as a thin spear, and on the last key it lies level on the ground line. At rest the handle, chain and hanging head read like a nunchaku | cleric, paladin, inquisitor lash; clockmaker, chronomancer pendulum; plague_doctor censer_swing | A bent chain on the strike frame (a head hung past the handle's tip at the swing's angle) | closed (2026-12-23, factory bead tf-0y2): on a move's frames the handle follows the hand and the head swings on its link, trailing the handle's turn and kept above the ground line (`src/scenes/battle/weapon/chainSwing.ts`, weapon-motion.yaml `twoStick.swing`); the taut whole sprite shows on the hit key only. A class without moves keeps the taut sprite on its profile keys. Left: the pendulum's hit key points the taut flail at the ground (the clockmaker pair) |
| RA-I-223 | instrument | held by the neck like a club: at READY it hangs below the fist, on the strum's keys it is out in front at head height, body forward; nothing lies across the chest to strum. The harps' strings are lost at this size (the gear plan's note) | bard strum, virtuoso windmill_strum | A grip on the body with the neck up and back (the art's grip point and angle), or strum keys drawn round the instrument | open |
| RA-I-224 | fan | on the pirouette's key 1 the open fan (18 x 26) lies over the face; fine at READY and on the cut | dancer_hero pirouette; blade_dancer double_spin to check | The back layer on that key, or a closed fan outside the cut (`overlay: drawn` on the cut steps) | closed (ruling 2026-12-23: a weapon covering the face is not a defect, RA-I-613) |
| RA-I-225 | tool | the spanner and the wrench are 22 to 24 px long but 1 to 2 px thick (cut at scale 0.33 to 0.35): they read as wire | tinker, machinist bonk; apothecary, plague_doctor flick; the automaton pair | A thicker redraw | open |
| RA-I-226 | tome | reads as a plain brown block: no page edge or clasp survives at 16 x 12 | warlock, necromancer invoke; scholar_hero gesture; sage_hero raise_tome | A lighter page edge on the redraw; optional open-book `drawn` set | deferred |
| RA-I-227 | flask | on the lob's key 2 the flask is behind the fist (the grip's back layer) and only its tip shows | apothecary, plague_doctor lob | `z: front` for the knife group on that key, or accept | deferred |
| RA-I-228 | musket | the matchlock (38 px) ends about 10 px past the forward hand on the fire keys (rods of 49 px and more): known, the gear plan 14.5 (musket lengths). Scenarios of the four gun classes now show it | arquebusier, rifleman, aeronaut, sky_captain | Longer muskets (46 to 52 px) | open |
| RA-I-229 | bow | the long bow's `drawn` picture is orange / red-brown while its rest picture has dark green limbs, so the bow changes colour on the full-draw key and back on the release (browser pass of 2026-12-24). Place and hand are right. Screenshot: `$TF_WIP_DIR/review/ra/browser-pass/faults/RA-I-229_hunter_bow_drawn_colour.png` | hunter (any class that draws the long bow) | Recolour the `drawn` picture from the rest picture | open |

### 3.1 Family mismatches between pass RA and pass RG (listed 2026-12-23, nothing renamed)

- `WEAPON_FAMILIES` is now RA's 29 plus pass RG's `musket` (30). Pass RG has no `fan`, `harpoon` or `flask`; RA has no class or move for `musket` (5 items) or `kusarigama` (3 items).
- RA's `gun` (arquebusier, rifleman, aeronaut, sky_captain: `classFamilies`, their fire moves, `sharedRod.longgun.copy`) is pass RG's `musket`. The `longgun` hold group lists both, so a musket is held as a long gun, but it plays the class's fallback, not its fire move.
- Pass RG's family rows of `weapon-motion.yaml` `families` replaced RA's for whip, chakram, crossbow, pistol, orb, polearm, scythe, flail, mace and kusarigama (they drive a class WITHOUT moves; an RA class's moves are untouched).
- The Remix stage (`src/scenes/battle/remix/remixStage.ts`) plays the classic choreography and pass RG's ranged motion, not RA's moves (RA-I-117).
- `classFamilies` (the families a class has a move for) against `assets/data/remix/access.yaml` (the families its line may equip in Remix). "RA only": a move no Remix item reaches; "Remix only": a weapon the class may equip that plays its fallback. The classic twelve, dark_fighter_hero and death_knight_hero have no `classFamilies` row; the barbarian line holds `any`.

| Class | RA only | Remix only |
|-------|---------|------------|
| abyssal_knight | claw, hammer, harpoon | - |
| aeronaut | gun, knife, pistol | chakram |
| android | pistol, sword, tool | - |
| apothecary | flask, tool | staff |
| arquebusier | crossbow, gun, pistol | musket |
| automaton | pistol, sword, tool | - |
| bard | instrument | - |
| beastmaster | claw | staff |
| blade_dancer | fan, knife, whip | chakram |
| chronomancer | chakram, flail, rapier | hammer, orb |
| clockmaker | chakram, flail, rapier | hammer, staff |
| dancer_hero | fan, knife, whip | - |
| diver | hammer, harpoon | - |
| druid | knife, mace, spear, whip | - |
| duelist | whip | - |
| fencer | whip | - |
| gravity_adept | chakram, great_sword, hammer, mace, orb, sword | knife |
| inquisitor | knife, pistol, sword | - |
| machinist | pistol, tool | - |
| mystic_warrior | katana, mace, spear | - |
| necromancer | tome | - |
| plague_doctor | flail, flask, tool | - |
| ranger | spear, sword | - |
| rifleman | crossbow, gun | musket |
| ronin | great_sword | bow, polearm |
| rune_knight | katana, mace, spear | - |
| sage_hero | tome | knife |
| samurai | great_sword, spear | polearm |
| scholar_hero | orb, tome | knife |
| shaman | knife, mace, spear | - |
| shieldmaiden | mace | - |
| sky_captain | gun, knife | chakram |
| summoner | claw | - |
| tinker | tool | - |
| valkyrie | mace | - |
| virtuoso | instrument | - |
| void_walker | chakram, great_sword, hammer, mace, sword | knife, pistol |
| warlock | orb, tome | - |
| witch_hunter | knife, pistol, sword | flail, mace |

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
| RA-I-309 | Gemini | Content refusals ("interests of third-party content providers" unless said): the chronomancer's sheet D pole copy, twice (`D-rod_pole.png` is missing, RA-I-080); warlock sheet A once (accepted after the card was reworded) and its pole copies on A and W (D's not sent, RA-I-097); dark_fighter_hero sheet A twice (drawn on 2026-12-23 without the concept picture; sheets W and D then drew in a new chat with one READY figure attached, sheet C only as a follow-up in sheet A's chat); death_knight_hero drew every sheet as a follow-up in the dark fighter's sheet A chat; sage_hero sheet A twice ("Sorry I can't help with that image": the message is about an attached image, not the text). A class with no sheet A cannot be drawn at all (RA-I-407). | Change the wording or the attached image, or draw these on ChatGPT from 2026-12-27 | open |
| RA-I-310 | Gemini | Rods drawn loose: lengths +20 to +140 %, thick, sometimes with sword guards (duelist C, clockmaker C first attempts); output is 2048 px or larger JPEG. Length is not a reject reason (N3). | None; note for whoever reads `checks.py rods` | deferred |
| RA-I-311 | Gemini | An extra rod stub in no fist (shieldmaiden, valkyrie DEFEND; shieldmaiden KNEEL on one attempt). The guide now draws the rod at the card's angle and the prompt asks for exactly one rod; not seen since. | Watch DEFEND on the next shield class | deferred |
| RA-I-312 | Gemini | A bare copy drew a green flask in the fist (clockmaker A, first attempt). | None; re-roll when later sheets attach the file | deferred |
| RA-I-313 | `checks.py skeleton` | Hands are points: it passed an arm swap (beastmaster cut K1), three hands (fencer D first attempt), an unheld rod (aeronaut CAST), and passed and failed the same drawing (samurai C). Trust the limb trace. | Keep the limb-trace review; no tool change planned | open |
| RA-I-314 | `checks.py skeleton` | Noise: "sequence changes arms" on every two-handed row; a wounded KNEEL fails against the stock upright kneel where the card has no `skeleton_keys` (arquebusier); a cyan tip outside the read column (ronin C K2). | `skeleton_keys` for the KNEEL override; skip the arm line on two-hand rows | open |
| RA-I-315 | `checks.py rods` | Fix drawings and their same-chat copies come back with dull green rods ("no rod found"); the importer reads them (tolerances to 190). | Attach-form copies give bright rods; no check change | deferred |
| RA-I-316 | `fix.py` | Pole copies of a fix pack come out at about twice the stated length (legionnaire A and D fixes). | Not needed under J4 (no copies); fix if copies return | deferred |
| RA-I-317 | Sprite lint | Known false errors: `side` on the shieldmaiden's strike keys (the shield thrust forward, same arm) and on the rune knight's cut keys 2 and 3 (2 errors; the mystic warrior's sweep 3 warnings: the shield before the body on READY, on the rear arm in the cut, same arm by eye); thin band on the samurai's thrust keys (the scabbard). | A per-sheet allow list with a reason | closed 2026-12-23: `assets-src/gen/sprite_lint_allow.py` (11 rows; the four sheets lint at 0 errors, the allowed flags printed as notes with their reasons). The samurai's `ready_gauge` warning (the same scabbard) is not listed and stays a warning |

## 5. Process items awaiting the user

| Id | Item | State | Status |
|----|------|-------|--------|
| RA-I-401 | Merge of `ra` to `mainline` | Nothing is pushed. Each import round passed `npm run play`; `npm run verify` has never been run on the branch. Merge only on the user's visual sign-off of `REVIEW.html`. | needs user |
| RA-I-402 | Remaining classes | None: all 50 classes are imported. dark_fighter_hero and death_knight_hero were imported on 2026-12-23 (shared rod, one sword rod; the drag cut, the level sweep), after the scholar pair and the automaton pair. | closed |
| RA-I-403 | Disk cleanup | `$TF_WIP_DIR/packs` is 3.6 GB (duplicate packs, rejected attempts `_a`, `_b`, parked `_x` files); the tracked renders under `assets-src/gen/user_art/` could be recompressed losslessly before the merge; sender scratch sits in the main checkout's `.playwright-mcp/ra/`. Nothing is deleted without the user. | needs user |
| RA-I-404 | Combined rod-and-bare image | The idea of one image carrying the rod drawing and the bare copy (halving the requests) is untested. From the coordinator's list; not in the sources. | unverified |
| RA-I-405 | Lance pair: new sheets or the oversize art | The landsknecht and the dragoon show the new 80 x 80 sheets with the overlay on and pass CL's oversize lance sheets with `?weapons=0` (the old copies are archived under `approved/_retired/`). The user chooses which is the class's look. Ruling 2026-12-22: the new 80 x 80 sheets are the class's look. The oversize art stays as it is (retired copies kept under `approved/_retired/`, the `?weapons=0` sheets unchanged). | closed |
| RA-I-406 | Redraw list (the user's rulings, 2026-12-22) | Recorded; one pack a class when ChatGPT is back (2026-12-27), Gemini before that where it can. (1) abyssal knight: a new punch move with the drill hand, sheet E `drill_punch` (claw family, bare-hand group; RA-I-064). (2) chronomancer sheet W (RA-I-079). (3) druid sheet A, the antlers (RA-I-085). (4) valkyrie turn strike K2 (RA-I-068). (5) sky captain swoop K1 (RA-I-046). (6) blade dancer sheet D (RA-I-052). (7) paladin CHANT_B only (RA-I-073). (8) ranger throw K1, two arms on one side (RA-I-008). (9) apothecary WALK_C, legs opposite to WALK_A (RA-I-081). (10) necromancer, all sheets nearer the concept, more detail and colour, WALK_A the closest: last in the Gemini queue, and only if ChatGPT is not back first (RA-I-091). Not on it: the beastmaster and summoner cut rows (the move is gone, RA-I-021 / 022), the plague doctor's sheet W (keep, RA-I-082), the inquisitor's WALK_A (placed by data, RA-I-047). Open question: the sky captain's KNEEL (RA-I-045). Imported 2026-12-23: (3) druid A2, (5) sky captain swoop K1, (6) blade dancer D2. Second import of 2026-12-23: (7) paladin CHANT_B, (8) ranger throw K1, (9) apothecary WALK_C (the legs still not clearly opposite: RA-I-081, for the user), (1) abyssal knight sheet E with `drill_punch` wired, (4) valkyrie K2 (fix u2: a jab, the hit there now a stab), (10) necromancer A2, W2, D2, E2. Third import of 2026-12-23: (2) chronomancer W2 and the necromancer's C2 (Gemini drew both on a later try), and the warlock's sheet D pole copy. Every numbered item is imported. Still for the user: the apothecary's legs (RA-I-081), the necromancer's coat on A2 / C2 against the robe (RA-I-713), the sky captain's KNEEL (RA-I-045). | open |
| RA-I-407 | Classes blocked by Gemini's content refusals | No class is blocked. dark_fighter_hero (sheet A drawn without the concept picture, W and D from one attached READY figure, C in sheet A's chat) and death_knight_hero (every sheet as a follow-up in that chat) are imported; sage_hero was unblocked by drawing every sheet without the concept picture (RA-I-703). The refused pole copies stay under RA-I-309. | closed |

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
| RA-I-613 | A weapon drawn over the face or the head | Not a defect (the user, 2026-12-23: "I don't care about weapons covering faces"). Do not flag, log or redraw for it: the fan on the pirouette's key 1 (RA-I-224), the whip's wound-back frame on the lash's key 1 (RA-I-221), the clockmaker's blade across the face (RA-I-078) and any later case. |

## 7. Re-render queue (accepted for now, user 2026-12-23)

The user's rulings on the approvals sheet (`$TF_WIP_DIR/review/ra/12-23-approvals.html`, entries A1 to A13) of 2026-12-23. Everything here is live and merged as it is; each row is art to draw again later. The factory (the tools repo's `factory/`) is to consume this list. Order is the priority. The rows of the two lists keep the detail; this table is the queue.

| Q | Id | Class | Sheet / keys | What is wrong | Route | The user's words |
|---|----|-------|--------------|---------------|-------|------------------|
| Q1 | RA-I-047 | inquisitor | sheet W, the walk (WALK_A to WALK_D) | A real defect: the sword changes hand inside the walk sequence. WALK_A's rod drawing has three fists and its rod ends 5 px ahead of the belt fist. The data fix in place (`grips.walk_a`, hand-marked and locked in `hero_hw.yaml`) only puts the weapon on the belt fist of that key; it does not change which hand is drawn holding it. | For the factory to fix: the walk redrawn with one weapon hand on all four keys; then the `grips.walk_a` hand-set goes | A6: "This is a real defect. Document it for the factory to fix. The sword needs to stay in the same hand throughout the animation sequence." |
| Q2 | RA-I-713 | necromancer | sheets A2 and C2 | Two looks in one class: A2 (READY, CAST and the rest of sheet A) and C2 (the dagger stab, the staff strike, the invocation) wear a brown-trimmed dark coat; W2, D2, E2 wear the concept's black ragged robe. | ChatGPT: A2 and C2 again in the robe, with their copies | A3: "document as a defect and keep for now." |
| Q3 | RA-I-716 | dark_fighter_hero | sheet C (the drag cut, keys 1 to 3) | Drawn a sixth small and with a slimmer build than sheet A (narrower shoulders, smaller helm, longer legs); sized up by `key_scale`, the body still narrows as the move starts. | ChatGPT: sheet C at sheet A's build (the drawing and its body-only copy); then the `key_scale` and `rod_angles` hand-sets go | A12: "another defect, accept for now and mark for re-rendering with chatgpt." |
| Q4 | RA-I-718 | death_knight_hero | sheet C (the level sweep, keys 1 to 3) | Came back at twice the planned size in finer pixels; sized by `key_scale`, the figures stand upright and narrower than READY with finer shading. On key 1 the blade is behind the helm, so a sword shows only above the head. | ChatGPT: sheet C at sheet A's size and pixel grid, key 1 with the blade clear of the helm; then the `key_scale` hand-set goes | A13: "Another defect, accept for now and mark for re-rendering with chatgpt." |
| Q5 | RA-I-703 | sage_hero | all sheets (A, W, C, D) | Every sheet was drawn without the concept picture (the renderer refused it), so the look is only near the concept. | ChatGPT, with the concept attached | A8: "Again mark as a defect for chatgpt, and accept what we have." |
| Q6 | RA-I-707 | automaton, android | all sheets | The look of the two mount classes (the figure, and the weapon riding the forearm: a long weapon reaches well past the fist). The android's sheet C was also drawn 1.55x too large and is sized down. | ChatGPT; the weapon's place on the arm is data and can change without a render | A9: "Same as A8. Accept and merge, and document as a defect to re-render later." |
| Q7 | RA-I-081 | apothecary | sheet W, WALK_C | Accepted, not perfect: the lit green leg is forward in both WALK_A and the redrawn WALK_C, so the legs do not clearly alternate. | Low priority. ChatGPT: WALK_C with the dark leg forward | A2: "Fine for now, not perfect, note as such but accept for this round." |
| Q8 | RA-I-045 | sky_captain | sheet A, KNEEL | Left: both rods trail from one fist and the other fist is empty, so the off-hand weapon is not drawn on KNEEL. | None until the user asks; then KNEEL reworded for a two-rod class and drawn once | A1: "leave for now." |

Accepted or confirmed on the same sheet, closed: RA-I-068 (A4, the valkyrie's changed key 2), RA-I-074 (A7, the paladin's READY_GAUGE), RA-I-106 (A10, the ronin pair's blade at rest), RA-I-093 and RA-I-088 (A11, ITEM with the weapon hidden; the bard pair's fencing hold). RA-I-053 (A5): the throw is off the blade dancer's card.

## 8. Next tasks (user 2026-12-23: "Mark the rest as tasks to complete next")

| T | Task | State | Ids |
|---|------|-------|-----|
| T1 | Weapon access against the attack moves: for 40 classes the families a class may equip in Remix (`assets/data/remix/access.yaml`) differ from the families it has a move for (`classFamilies`). Decide which table wins, then bring the moves' family lists (or the access rows) into line by data and list any family that needs a new drawn row. | to do; the user picks the winning table | section 3.1 |
| T2 | The off-hand slot: the sky captain and the blade dancer fight with two weapons, the second fixed by a debug scenario. Add the slot (equip screen, save field, access rows) in the gear session. | done 2026-12-24 (factory task tf-q2v): in Remix the shield slot of the barbarian line, the blade dancer and the sky captain is the off hand and takes a second weapon (`access.yaml` `offhand`; `docs/agents/remix-world.md` "The off-hand slot"); the battle view draws the worn piece; scenario `remix_offhand`. The second weapon adds no strike yet (plan E13) | RA-I-215 |
| T3 | Weapon look faults: the whip's very small rest coil (done: RA-I-221 closed), the flail that reads as a thin spear when taut, the instrument held like a club, the wire-thin tools, the tome as a plain block, the flask behind the fist on the lob's key 2, the short matchlock. Weapon art and placement data, the gear session's. | to do | RA-I-221, 222, 223, 225, 226, 227, 228 |
| T4 | The three refused pole copies: the warlock's sheets A and W and the chronomancer's sheet D have no drawn staff copy; the staff is placed by the rule. Stay on the rule, or draw the three on ChatGPT. | to do; the rule stands until drawn. The browser pass of 2026-12-24 shows the warlock's hold is wrong on its staff strike (RA-I-097): draw the warlock's two | RA-I-309, 080, 097 |
| T5 | Disk cleanup: the packs folder (2.8 GB, 485 duplicate render files), the browser scratch `.playwright-mcp` (1.4 GB), the tracked source PNGs (637 MB; lossless recompression, the pinned hashes recorded again). | blocked: nothing is deleted before the user says yes | - |
| T6 | `npm run verify` on the merged tree (about 1 h 20 min; detached, under a timeout). | to do | - |
| T7 | A browser battle pass over the 50 classes' `ra_*` scenarios (`?mute=1&scenario=<id>`): only the ranger had been watched in a running battle. | done 2026-12-24 (factory task tf-ku5): section 9 | RA-I-119 to 122, 229; notes on RA-I-050, 097, 116 |

## 9. The browser battle pass (T7, 2026-12-24)

Every hero of the 45 `ra_*_fight` scenarios (163 heroes, the 50 classes) was watched attacking once in a running browser battle of the dev build, and using a Potion; the goblins' attack on the party was watched once a scenario.

How it was watched: a headless Chromium on a dev server of the merged source (after the off-hand slot, T2), the battle on its step clock (`?battleStep=1`), a scratch recorder (not in the repo) choosing Fight for one hero and Item for the others and keeping the frames of the round: every 2nd frame of the approach and the strike, then sparser, as contact sheets under `$TF_WIP_DIR/review/ra/browser-pass/` (`<scenario>_f<hero>_p<page>.png`; `_zoom_` pages are full size). Reviewer agents read every sheet; every finding below was looked at again at full size.

| Class | Scenario | Heroes watched (weapon) | Result |
|-------|----------|-------------------------|--------|
| legionnaire | `ra_legionnaire_fight` | LEGN (long_sword) | clean |
| centurion | `ra_legionnaire_fight` | CENT (javelin) | clean |
| hunter | `ra_hunter_fight` | HUNT (long_bow) | HUNT: RA-I-229: the long bow turns orange on the full-draw key |
| ranger | `ra_hunter_fight` | RNGR (javelin) | clean |
| barbarian | `ra_barbarian_fight` | BARB (long_sword+hand_axe), BARB2 (hand_axe) | BARB2: RA-I-120: with one axe the number lands on the empty second swing; the others clean |
| berserker | `ra_berserker_fight` | BERS (long_sword+hand_axe), BERS2 (hand_axe) | clean |
| gravity_adept | `ra_gravity_fight` | GRAV (staff), GRAV2 (small_knife) | clean |
| void_walker | `ra_gravity_fight` | VOID (crystal_orb) | VOID: RA-I-119: the orb is not drawn after the blink until the step back |
| beastmaster | `ra_beastmaster_fight` | BEAS (leather_whip), BEAS2 (wooden_nunchaku), BEAS3 (leather_armor) | clean |
| summoner | `ra_summoner_fight` | SUMM (leather_whip), SUMM2 (staff), SUMM3 (cat_claw), SUMM4 (leather_armor) | SUMM3: RA-I-116: the cat claw is not drawn on the rake keys; the others clean |
| arquebusier | `ra_arquebusier_fight` | ARQB (matchlock), ARQB2 (small_knife) | clean |
| rifleman | `ra_rifleman_fight` | RIFL (matchlock), RIFL2 (small_knife), RIFL3 (wooden_nunchaku) | clean |
| ronin | `ra_ronin_fight` | RONN (katana), RONN2 (giant_sword) | clean |
| samurai | `ra_samurai_fight` | SAMR (katana), SAMR2 (long_bow), SAMR3 (javelin), SAMR4 (wooden_nunchaku) | clean |
| fencer | `ra_fencer_fight` | FENC (rapier), FENC2 (small_knife), FENC3 (leather_whip) | clean |
| duelist | `ra_duelist_fight` | DUEL (rapier), DUEL2 (small_knife), DUEL3 (leather_whip), DUEL4 (wooden_nunchaku) | clean |
| aeronaut | `ra_aeronaut_fight` | AERO (long_sword), AERO2 (small_knife), AERO3 (matchlock) | clean |
| sky_captain | `ra_sky_captain_fight` | SKYC (long_sword+small_knife), SKYC2 (small_knife+small_knife), SKYC3 (matchlock), SKYC4 (wooden_nunchaku) | SKYC: RA-I-121: the off-hand knife is drawn on key 2 only; SKYC2: RA-I-121: the second knife is never drawn; the others clean |
| witch_hunter | `ra_witch_hunter_fight` | WTCH (light_crossbow), WTCH2 (long_sword), WTCH3 (small_knife), WTCH4 (wooden_nunchaku) | clean |
| inquisitor | `ra_inquisitor_fight` | INQS (light_crossbow), INQS2 (long_sword), INQS3 (cudgel), INQS4 (wooden_nunchaku) | clean |
| dancer_hero | `ra_dancer_hero_fight` | DNCR (paper_fan), DNCR2 (leather_whip), DNCR3 (throwing_ring), DNCR4 (wooden_nunchaku) | DNCR: RA-I-050 (fan, the same, half size); DNCR4: RA-I-050: the nunchaku changes hands between keys 2 and 3 of the pirouette; the others clean |
| blade_dancer | `ra_blade_dancer_fight` | BLDN (long_sword+small_knife), BLDN2 (paper_fan+paper_fan), BLDN3 (leather_whip), BLDN4 (wooden_nunchaku) | BLDN4: RA-I-120: with no off-hand weapon the number lands on the empty jab; the others clean |
| diver | `ra_diver_fight` | DIVR (javelin), DIVR2 (fishing_harpoon), DIVR3 (mythril_hammer), DIVR4 (long_sword) | DIVR2: RA-I-119: empty hand after the harpoon reels back; the others clean |
| abyssal_knight | `ra_abyssal_knight_fight` | ABYS (javelin), ABYS2 (whalers_harpoon), ABYS3 (mythril_hammer), ABYS4 (cat_claw) | ABYS2: RA-I-119: empty hand after the harpoon reels back; ABYS4: clean (the claw on the fist at rest not judged at half size); the others clean |
| landsknecht | `ra_landsknecht_fight` | LANZ (javelin), LANZ2 (giant_sword), LANZ3 (long_sword), LANZ4 (mythril_hammer) | clean |
| dragoon | `ra_dragoon_fight` | DRGN (javelin), DRGN2 (giant_sword), DRGN3 (long_sword), DRGN4 (mythril_hammer) | clean |
| shieldmaiden | `ra_shieldmaiden_fight` | SHLD (javelin), SHLD2 (long_sword), SHLD3 (cudgel), SHLD4 (hand_axe) | clean |
| valkyrie | `ra_valkyrie_fight` | VALK (javelin), VALK2 (long_sword), VALK3 (cudgel), VALK4 (hand_axe) | clean |
| tinker | `ra_tinker_fight` | TINK (light_crossbow), TINK2 (mythril_hammer), TINK3 (tool_roll), TINK4 (wooden_nunchaku) | clean |
| machinist | `ra_machinist_fight` | MACH (light_crossbow), MACH2 (mythril_hammer), MACH3 (mythril_tools), MACH4 (wooden_nunchaku) | MACH4: clean (the strike itself at half size); the others clean |
| cleric | `ra_cleric_fight` | CLRC (cudgel), CLRC2 (mythril_hammer), CLRC3 (staff), CLRC4 (threshing_flail) | clean |
| paladin | `ra_paladin_fight` | PLDN (long_sword), PLDN2 (cudgel), PLDN3 (morning_star), PLDN4 (staff) | PLDN4: clean (the staff lies across the chest on the crouch; its layer not confirmed); the others clean |
| clockmaker | `ra_clockmaker_fight` | CLOK (rapier), CLOK2 (throwing_ring), CLOK3 (staff), CLOK4 (threshing_flail) | clean |
| chronomancer | `ra_chronomancer_fight` | CHRN (rapier), CHRN2 (staff), CHRN3 (throwing_ring), CHRN4 (morning_star) | clean |
| apothecary | `ra_apothecary_fight` | APTH (small_knife), APTH2 (acid_flask), APTH3 (long_sword), APTH4 (staff) | clean |
| plague_doctor | `ra_plague_doctor_fight` | PLGD (staff), PLGD2 (small_knife), PLGD3 (fire_flask), PLGD4 (threshing_flail) | PLGD2: RA-I-119: the knife is not drawn after the flick until the step back; the others clean |
| shaman | `ra_shaman_fight` | SHMN (staff), SHMN2 (cudgel), SHMN3 (javelin), SHMN4 (small_knife) | clean |
| druid | `ra_druid_fight` | DRUD (staff), DRUD2 (small_knife), DRUD3 (leather_whip), DRUD4 (cudgel) | DRUD: RA-I-122: the thump lands about 50 px short of the goblin; DRUD4: RA-I-122 (cudgel, the same); the others clean |
| bard | `ra_bard_fight` | BARD (rapier), BARD2 (small_knife), BARD3 (mandolin), BARD4 (staff) | clean |
| virtuoso | `ra_virtuoso_fight` | VIRT (rapier), VIRT2 (small_knife), VIRT3 (silver_harp), VIRT4 (staff) | clean |
| rune_knight | `ra_rune_knight_fight` | RUNE (long_sword), RUNE2 (giant_sword), RUNE3 (katana), RUNE4 (javelin) | clean |
| mystic_warrior | `ra_mystic_warrior_fight` | MYSTC (mythril_sword), MYST2 (giant_sword), MYST3 (cudgel), MYST4 (javelin) | clean |
| warlock | `ra_warlock_fight` | WRLK (small_knife), WRLK2 (staff), WRLK3 (crystal_orb), WRLK4 (primer) | WRLK2: RA-I-097: the staff strike is thrown with an empty hand, the staff upright in the other; WRLK4: clean (WRLK4 seen from the shoulders up only); the others clean |
| necromancer | `ra_necromancer_fight` | NECRO (rune_knife), NECR2 (staff), NECR3 (grimoire), NECR4 (harvest_sickle) | clean |
| scholar_hero | `ra_scholar_fight` | SCHOL (crystal_orb), SCHOL2 (staff), SCHOL3 (primer) | clean |
| sage_hero | `ra_scholar_fight` | SAGE (grimoire) | clean |
| automaton | `ra_automaton_fight` | AUTO (long_sword), AUTO2 (hammer), AUTO3 (cat_claw) | clean |
| android | `ra_automaton_fight` | ANDRD (long_sword) | clean |
| dark_fighter_hero | `ra_dark_fighter_fight` | DARK (long_sword), DRK2 (giant_sword), DRK3 (hand_axe), DRK4 (harvest_sickle) | clean |
| death_knight_hero | `ra_death_knight_fight` | DKNT (sun_blade), DKN2 (giant_sword), DKN3 (hand_axe), DKN4 (harvest_sickle) | clean |

Findings: RA-I-119 (the weapon not drawn after the strike), RA-I-120 (the number on an empty off-hand swing), RA-I-121 (the sky captain's off hand at rest), RA-I-122 (the druid's thump lands short), RA-I-229 (the long bow's drawn picture), and notes on RA-I-116 (the summoner's claw), RA-I-050 (the dancer's pirouette) and RA-I-097 (the warlock's staff strike) in part 2. Screenshots: `$TF_WIP_DIR/review/ra/browser-pass/faults/`, one or more a row, named by the id.

Looked at and not a fault:

- The weapon turning as a hero raises a Potion: the READY pose gives way to the ITEM pose, body and weapon on the same frame (the legionnaire pair at every 2nd frame).
- No weapon on the hit reaction (the virtuoso, the centurion): the HURT key has no grip, by the rule of `docs/HERO_WEAPON_PLAN.md` ("No grip").
- No projectile on the orb and the tome: `invoke` is in place with an impact, by its row. The necromancer's tome on its strike is held by the raised rear hand (hard to read over the next hero); the sage's tome is in a hand on every frame.
- The blade behind the head on a wind-up (the witch hunter's long sword, the death knight's sun blade and sickle): the fist is behind the head; the hilt and the tip stay visible.
- The shieldmaiden's cudgel on the strike keys: drawn, level at the waist.
- Known looks seen again: the instrument held like a club (RA-I-222), the short matchlock, which also reads shorter at arm's length than shouldered (RA-I-228), the wire-thin tools (RA-I-225), the apothecary's long sword as a 1 px line on the thrust.
- No error bar and no console or page error in any run; every effect and number came on the strike frame or on the projectile's arrival, and no goblin faded before its hit.

Not watched, or only in part:

- No scenario party has a spell, so no cast was watched.
- The battle ran on its step clock, frame by frame: the pace of a move at full speed was not judged, and nothing was watched in the user's own browser.
- A hit on a hero was recorded for about ten heroes only (the goblins mostly missed); the reaction of the other classes was not seen.
- The fourth hero of a four-hero party is cut at the shoulders on the Potion sheets: its item pose was seen whole for the sage and the android only (the first three heroes of those parties are the same class with another weapon, except in the scholar and automaton scenarios).
- Most of the "clean" heroes were judged from half-size sheets only (thin weapons at that size are a few pixels); the zoomed ones are named in the reviewers' reports, which are work files and not kept.
- KNEEL, DEFEND, EVADE, the victory pose and a hero's death were not played.
