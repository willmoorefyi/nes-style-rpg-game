# Pass RA open issues, part 2: art defects per class

Section 1 of `docs/REMIX_ATTACK_OPEN_ISSUES.md` (read its "How to use" first: the acceptance rules, the no-fix-render rule, the closed rulings). One row per defect of a live class's `@hw` sheets, taken from `$TF_WIP_DIR/review/ra/NOTES.txt`, `RENDER_LEDGER.md`, `HAND_AUDIT.md` and `REVIEW.html` as they stood on 2026-12-22. Ids are stable: never renumber, append the next free number, change only the status.

Columns: kind is the acceptance rule it falls under (D1 weapon changes hands inside a sequence, D2 rod in no fist, D3 extra limb, D4 walk does not alternate; N1 to N5 are not defects by rule and are listed only where the user was asked to look) or `design` (outfit or prop drift between sheets), `style`, `importer`, `lint`. Status: open, needs user, deferred (no action under the present rules; revisit only if the user asks), closed. "unverified" marks a statement the sources do not settle.

Sheets: A stock poses, W walk, C attack moves, D action poses (OFFHAND, CHANT_B, ITEM, EVADE), E the summoner's command row.

## 1.1 First classes (legionnaire to void walker; ChatGPT sheets with group copies)

| Id | Class | Sheet / key | What is wrong | Kind | Proposed fix | Status |
|----|-------|-------------|---------------|------|--------------|--------|
| RA-I-001 | legionnaire | W, WALK_A..D | The two contact frames showed the same leg forward. The WALK_C fix render is imported; the correction shows partly (heel down, the rear thigh crossing in front; drawn softer and a little taller). | D4 | User judges the walk GIF; a new WALK_C only if it still reads as one foot | needs user |
| RA-I-002 | centurion | W, WALK_A..D | Same fault and same partial fix as the legionnaire's; the fix figure is drawn large (hand-set `key_scale` 1.07). | D4 | As RA-I-001 | needs user |
| RA-I-003 | centurion | A, READY | The rod hand is a 3 px nub at the shield's edge; short weapons show little of themselves. (The legionnaire's READY, the same look, was ruled fine: RA-I-607.) | style | Ask the user whether the legionnaire ruling covers it | needs user |
| RA-I-004 | centurion | D, CHANT_B pole copy | The copy's figure does not match the base (IoU 0.59): `types.pole.chant_b` keeps the base row, so a staff sits on the sword rod's grip there. | importer | None under rule J4 (no new copies) | deferred |
| RA-I-005 | hunter | A, READY and HURT | READY's head is about 10 % larger than on the walk and move sheets; HURT's head reads as turned away. | style | None | deferred |
| RA-I-006 | hunter | C, MV_SHOOT_K2 | The draw hand is a skin bulge behind the head, not a readable hand. | style | Redraw with the next sheet C render, if any | open |
| RA-I-007 | hunter | W | The arm swing differs between the two contact frames (WALK_A has both fists in front). | style | None | deferred |
| RA-I-008 | ranger | C, MV_THROW_K1 | The spear is in the raised rear arm on key 1 and in the forward arm on key 2. The h1 fix failed three attempts (all drew the rear arm). | D1 | Reword key 1 (the ledger's suggestion: the far arm drawn back low, or the whole throw on the near arm via `arm_by_sequence`), then one fix render | open |
| RA-I-009 | ranger | C, MV_CUT_K3 | NOTES lists cut K1 / K3 with the weapon in the rear fist; h1 fixed K1 only. | D1 | Check K3 against K2 on the pose page first | unverified |
| RA-I-010 | ranger | C, throw K1 / K2, cut K2 / K3 | Throw K1 is shaded lighter (+24 levels) and K2 darker than the other keys; cut K2 / K3 carry a thin cloak-edge band (sprite lint warning). | style | None | deferred |
| RA-I-011 | ranger | A, D: CAST, CHANT_B, ITEM (h1 figures) | The fix figures show less of the green cloak than the other keys. | design | User judges on `REVIEW.html` (h1 section) | needs user |
| RA-I-012 | ranger | A, READY and HURT | A stubble shadow the other keys lack; READY's head larger (as the hunter's). | style | None | deferred |
| RA-I-013 | ranger | W knife copy | Only WALK_A and WALK_C give a rod; WALK_B / WALK_D take the base rod's angle. | importer | None | deferred |
| RA-I-014 | barbarian, berserker | D, ITEM | The dual classes' ITEM still holds one weapon: the off-hand weapon is not drawn there. | D2 (off hand) | One ITEM fix per class in the 2026-12-27 batch if the user wants it | needs user |
| RA-I-015 | barbarian | D, OFFHAND and CHANT_B (h1 figures) | Both weapons are held now. The green (main) rod is on the rear side here and on the forward side in READY (the prompt's own placing); the coordinator's list calls OFFHAND a guide fault. | N1 | Confirm what the guide draws for OFFHAND before any render | unverified |
| RA-I-016 | barbarian | D, ITEM and EVADE | Fur on both shoulders (READY: one pelt). CHANT_B had it too before the h1 figure replaced it. | design | None | deferred |
| RA-I-017 | barbarian | A, VICTORY_B (fix) | A short green stub under the off rod's fist; both fix figures stand squarer than sheet A's. | style | None | deferred |
| RA-I-018 | berserker | A, VICTORY_B | The main fist is under the chin and the sword lies across the collar (the barbarian's was fixed; the berserker's fix pack covered DEFEND only). | style | One fix render if the user dislikes it | needs user |
| RA-I-019 | berserker | C, MV_LEAP_CROSS_K1 / K2 | K2's bare figure lies 8 px off the rod drawing's (the fist 3 px off the grip, importer FLAG); K1 is 53 px tall against READY's 69. | importer | Re-import with the wide bare search (now for shared-rod classes only) if the weapon visibly sits off the fist | open |
| RA-I-020 | berserker | W, WALK_C (fix) | Reads a little broader than the other three frames. | style | None | deferred |
| RA-I-021 | beastmaster | C, MV_CUT_K1 | The rod is low at the rear hip in the near arm, K2 / K3 in the far arm. Three fix attempts all drew it the same. | D1 | Reword key 1 (ledger: the forward-side arm holds the rod low in front of the front thigh), then one fix render | open |
| RA-I-022 | summoner | C, MV_CUT_K1 and K3 | As the beastmaster's key 1; the one fix attempt put K1 and K3 both on the near arm (not accepted). | D1 | With RA-I-021, same wording | open |
| RA-I-023 | beastmaster, summoner | C, MV_CUT_K2 | The weapon fist stops beside the face (the free fist is the one thrust forward): the cut reads short. | style | With RA-I-021 / 022 | deferred |
| RA-I-024 | beastmaster, summoner | cut keys and the carry, axe | An axe plays the knife's stab keys, and hangs head down and forward on the walk, CAST, ITEM, KNEEL (the classic carry). | design | The user's ruling: an axe move or hold of its own, or leave | needs user |
| RA-I-025 | beastmaster | A, DEFEND and ATK_FOLLOW | A thin dark band the idle lacks (the chest a muddy dark mass, the belt broken); sprite lint warning. Sheet A's face is a shadow band under the hood. | style | None | deferred |
| RA-I-026 | summoner | W, WALK_A..D | Both contacts lead with the same leg; the WALK_C fix shows partly, and the loincloth hides the hip join. | D4 | User judges the walk GIF | needs user |
| RA-I-027 | summoner | A, CAST (h1 figure) | A bare chest under the pelt where the other keys are covered. | design | User judges | needs user |
| RA-I-028 | summoner | A, CAST pole copy (h1) | The accepted copy grips the pole at its butt, not a third along. | N3 | None | deferred |
| RA-I-029 | summoner | E, command | K2 turns the head to a profile and the E figures read slimmer; the READY to command K1 bridge swings the staff through level. | style | None | deferred |
| RA-I-030 | gravity_adept, void_walker | A, VICTORY | The rod hovers above the raised hands (point y 3): a long weapon reaches off the top of the cell. | style | None | deferred |
| RA-I-031 | void_walker | W (W2), contacts | The two contacts look alike at the hips in the dark suit; the passes differ. | N5 / D4 | User judges the walk GIF | needs user |

## 1.2 Second classes (arquebusier to blade dancer; ChatGPT and Gemini, group copies)

| Id | Class | Sheet / key | What is wrong | Kind | Proposed fix | Status |
|----|-------|-------------|---------------|------|--------------|--------|
| RA-I-040 | arquebusier, rifleman | C, firing keys, knife copy | The knife copy was in the rear fist on the firing keys. The r2 copies put it in the front fist and are imported. | D1 | Done (r2 copies, 2026-12-21) | closed |
| RA-I-041 | samurai | C, MV_THRUST_K1 / K3 (h2 fix) | The arm is right now. The two fix figures stand taller than key 2's deep lunge, and sprite lint reports a thin band on both (the scabbard drawn level, a painted prop). | style, lint | None; the lint error is known | deferred |
| RA-I-042 | duelist | C, MV_LASH_K1 (h2 fix) | The arm is right now. The fix figure has a few black px on the chest and a profile face. | style | User judges | needs user |
| RA-I-043 | aeronaut | D, EVADE | The rod figure is 8 px off the bare figure; weapon lint warns that the fist is not where the grip is. | importer | Check the pose page; a hand-marked grip if the weapon floats | open |
| RA-I-044 | aeronaut | all (Gemini) | The figure is stockier and larger-headed than the ChatGPT classes (about 2.5 heads tall, a youthful face). | style | User judges (class promotion age rule) | needs user |
| RA-I-045 | sky_captain | A, KNEEL | Both rods trail from one fist, the other fist empty on the knee (both attempts). KNEEL carries no off grip, so the off weapon is not drawn there. | D2 | Reword KNEEL for a two-rod class, then one fix render | open |
| RA-I-046 | sky_captain | C, MV_SWOOP_CUT_K1 | The rod is raised in the rear arm, K2 / K3 use the forward arm (both attempts, after a rewording). | D1 | The aeronaut's h2 wording cured the same key: reuse it, one fix render | open |
| RA-I-047 | inquisitor | W, WALK_A | The rod drawing has three fists; the bare copy has two, and the grip is 4 px in front of the belt fist with no fist on it (sprite lint ERROR, "the grip at (28, 47) has no fist within 2.5 px"). | D3 | A fix render of WALK_A (it shows in every walk) | open |
| RA-I-048 | inquisitor | D, ITEM whip-handle copy | The copy reads 90 degrees where the others read 270. | importer | `types` to the base grip if it shows | open |
| RA-I-049 | dancer_hero | W, WALK_A / WALK_C | The contact frames read alike in the legs (wide trousers); the arms alternate and the passing frames both lift the rear foot. Side by side at 4x in `REVIEW.html`. | N5 / D4 | User judges | needs user |
| RA-I-050 | dancer_hero | A, VICTORY_B handle copy; C, MV_PIROUETTE_K3 | The handle copy's tip reads at the other end (348 against 167 degrees); the pirouette's key 3 holds the rod at the rear hip with its tip forward. | N1 / direction | None unless a whip visibly flips | deferred |
| RA-I-051 | blade_dancer | A, DEFEND | Two green rods crossed in the one fist plus the red rod. Read from the sword copy (one green rod) through `key_files`; the handle copy keeps the two rods. | D2 | One fix render of DEFEND | open |
| RA-I-052 | blade_dancer | D, all four | A top knot over the braid and a longer orange cape, where sheets A / W / C have the low braid only. | design | User judges; a sheet D redraw if disliked | needs user |
| RA-I-053 | blade_dancer | C, throw row | The card lists a throw; sheet C has no such row. The chakram plays double_spin and is left out of the class's families. | design | Render the row, or take the throw off the card | open |
| RA-I-054 | blade_dancer | A, VICTORY_B, READY_GAUGE, VICTORY | VICTORY_B's base rod reads 69 degrees where the brief asked 167 (the sword copy 331); READY_GAUGE's second rod is blue at both ends; VICTORY's second rod is half hidden behind the hip. | N1 / importer | None unless a weapon visibly flips | deferred |

## 1.3 Shared-rod classes (diver to virtuoso; one rod, mostly Gemini)

| Id | Class | Sheet / key | What is wrong | Kind | Proposed fix | Status |
|----|-------|-------------|---------------|------|--------------|--------|
| RA-I-060 | diver | A, KNEEL | The rod trails back and down (204 degrees) behind the figure: a knife shows its tip only. | style | None (the first kneel bridge is hand-set already) | deferred |
| RA-I-061 | diver | D ITEM, A VICTORY, hammer | On ITEM the hammer's head stands on the ground; on VICTORY it is far above the head. | N3 / N4 | None | deferred |
| RA-I-062 | abyssal_knight | D, EVADE | Drawn mirrored (lure and cape swap sides; the figure turns away). | N2 | User judges whether the turn reads wrong in play | needs user |
| RA-I-063 | abyssal_knight | C, MV_ANCHOR_DROP_K1 | The hammer is held far above the head. | style | None | deferred |
| RA-I-064 | diver, abyssal_knight | all | Both hands are plain gauntlets: the concept's drill forearm and anchor on a chain are left out by the card (`cards/diver.yaml`, "changes"). | design | The user's choice: keep, or a card change and a full redraw | needs user |
| RA-I-065 | landsknecht | D, CHANT_B | The free hand is a fist at the hip, not an open casting hand. | style | None | deferred |
| RA-I-066 | dragoon | C, MV_PLUNGE_K1 | Drawn without the dragon helm (bare blond head), and smaller than K2 / K3. | design | One fix render of key 1 if the user wants it | open |
| RA-I-067 | shieldmaiden, valkyrie | A, DEFEND | An extra green stub in no fist left of the shield. Turned to background by a `recolour` box on both. | D2 | Done at import (hand-set) | closed |
| RA-I-068 | valkyrie | C, MV_TURN_STRIKE_K2 | The shield is on the forward arm and the rod in the rear hand; K1, K3, K4, K5 the reverse (both attempts): the weapon jumps to the rear fist on key 2. | D1 | Reword key 2 (the shieldmaiden's second attempt kept the arms), then one fix render | open |
| RA-I-069 | valkyrie | D, CHANT_B, EVADE, ITEM | A thin dark band READY lacks (the cloak's lining edge); sprite lint warning. | lint | None | deferred |
| RA-I-070 | tinker | A, READY long-gun copy | The copy's rod is turned muzzle-down ahead of the figure and held two-handed on READY and CAST (CAST's copy is unread: the base grip stands). | N1 | User judges on the crossbow pose page; `types: {longgun: {ready: sword}}` if disliked | needs user |
| RA-I-071 | cleric | A, CAST, HURT, DOWN, KNEEL | The round shield is missing on these four figures (drawn before the shield wording). | design | A sheet A redraw with the new wording, or four figures in one fix pack | open |
| RA-I-072 | cleric | D, CHANT_B | The rod stands beside the open casting hand (importer FLAG). | N2 / D2 | Check the pose page; none if the weapon reads held | open |
| RA-I-073 | paladin | D, CHANT_B and ITEM | CHANT_B's shield floats in front of the open casting hand, on no arm; ITEM has no shield. | design | One fix pack of the two figures | open |
| RA-I-074 | paladin | A, READY_GAUGE | The rod was drawn reversed (from the raised fist down to the shield). The grip is hand-marked on the fist; the blade lies level and ahead (the hand fit's angle, 349), not along the drawn rod. | importer | User judges the pose page | needs user |
| RA-I-075 | paladin | C, MV_SKY_CUT_K2 / K3 | The grip is 2.6 to 2.9 px off the fist (FLAG). The ledger notes the rod arm's sleeve tinted blue on this row (not checked at game size). | importer | None unless visible | deferred |
| RA-I-076 | paladin | A, KNEEL | A thin pale band (the cloak's lining); sprite lint warning. | lint | None | deferred |
| RA-I-077 | paladin, chronomancer | A, DEFEND | The rod points ahead where the card asked it behind; read as drawn. | N1 | None | deferred |
| RA-I-078 | clockmaker | A, READY_GAUGE and VICTORY_B | The blade is held across the face. | style | User judges | needs user |
| RA-I-079 | chronomancer | W, WALK_A..D | Costume drift: sheet A wears a floor-length robe, the walk a hip-length coat over dark trousers. Strip at 4x in its `REVIEW.html` section. | design | Likely a sheet W redraw with the robe's hem stated | needs user |
| RA-I-080 | chronomancer | D, pole copy | Gemini refused the render (third-party content); the staff on sheet D's keys is placed by the rule from the base rod. | importer | Retry on ChatGPT only if the staff's hold on OFFHAND, CHANT_B, ITEM, EVADE looks wrong | deferred |
| RA-I-081 | apothecary | W, WALK_A..D | The contact frames WALK_A / WALK_C read much alike in the legs, and so do the passing frames WALK_B / WALK_D. Strip at 4x in its `REVIEW.html` section. | N5 / D4 | User judges | needs user |
| RA-I-082 | plague_doctor | W, WALK_A and WALK_C | Costume drift (both attempts): the stride frames draw the coat hip-length over trousers; the passing frames and sheet A have it knee-length. Strip at 4x in its `REVIEW.html` section. | design | Likely a sheet W redraw with the coat's hem stated (RA-I-304) | needs user |
| RA-I-083 | plague_doctor | W, pole copy | The copy's figures do not register on the base (IoU 0.50 to 0.56): the level pole reaches far out both sides. `types` gives the staff the knife rod's grip on the walk (the copy lies on the same line). | importer | None unless the staff's carry looks wrong; see RA-I-115 | deferred |
| RA-I-084 | plague_doctor | E, MV_CENSER_SWING_K2; C, MV_CANE_RAP_K1 / K3 | The body-only copy of censer swing K2 is one box 3 px off (found 19 px along); the fist is 3.3 px off the rod's grip (FLAG), 2.7 px on the cane rap's keys 1 and 3. | importer | None unless visible | deferred |
| RA-I-085 | druid | A, all nine keys | Wrong headdress: sheet A draws two curved horns (the shaman's); the card asks for branching stag antlers, which sheets W, D and C have. The headdress changes whenever the druid leaves READY. Strip at 4x in its `REVIEW.html` section. | design | Redraw sheet A (drawing and bare copy) with the antlers; re-record the class | open |
| RA-I-086 | druid | D, CHANT_B | The body-only copy lost the arm that reached across the rod (one fist left); the drawing has two fists on the staff. The grip reads on the lower hand (0.6 px). | D3 (bare copy) | With RA-I-085's redraw if the missing arm shows; else none | deferred |
| RA-I-087 | bard, virtuoso | A, KNEEL and DEFEND | The rods have cyan at both ends (KNEEL reads reversed at render); the reader takes the end farther from the fist as the tip. DEFEND's rod is opposite the card. | N1 | None | deferred |
| RA-I-088 | bard, virtuoso | A, READY and the carry | The base rod is the instrument's neck: with any other weapon the blade points down and back across the legs on READY (bard). No instrument exists to judge the hold it was drawn for. | design | Judge with an instrument shape (RA-I-217); a fencing hold by rule if blades look wrong | needs user |
| RA-I-089 | virtuoso | A, DOWN | The dropped rod runs under the fallen figure's hand; the piece on the hand's far side is turned to background by a `recolour` box so the rod reads as dropped. | importer | Done at import (hand-set) | closed |
| RA-I-090 | virtuoso | A bare (VICTORY), C bare (MV_FLOURISH_CUT_K3) | The body-only copies are one box 3 to 4 px off (logged at render); the importer registered both with no flag. | importer | None | closed |
