# New-class battle art: handoff (on hold since 2026-12-18)

**Status: on hold by the user's ruling of 2026-12-18.** The Remix plan is to be built out first. Until this resumes, the mapped (copy) classes do not show custom weapons in Classic mode; that is accepted. No ChatGPT render has been made for any new class.

The approved plan is `docs/HERO_NEW_CLASS_ART_PLAN.md` (reviewed by Momus twice, approved with minor edits, then accepted by the user with decisions N1 to N5 in its section 0). This document records what was built and where to pick up.

## The user's decisions (plan section 0)

- **N1** One rod copy per weapon type the class can equip. Promoted classes all keep slash; other types per the user's feedback, class by class.
- **N2** A promoted class is drawn from its base class's accepted drawing.
- **N3** Signature weapons and props are kept case by case; the user says which.
- **N4** No real-weapon drawing is made.
- **N5** No run frames: the walk is played faster.

## What is built

**Game repo (merged to mainline, decision D-HW48 in `docs/HERO_WEAPON_PLAN.md`):**
- `src/data/classRows.ts` (`classRow`, `classField`): a class without its own weapon rows reads the rows of the class it copies. Python twin: `assets-src/gen/hero_hw_rows.py`.
- `assets/data/weapon-motion.yaml` `cycles` (walk 8, run 6, runFromWalk 0.6) and `src/scenes/battle/weapon/heroCycles.ts`: a sheet with no run frames plays its walk frames at 0.6 of the walk's frame time. Nothing in the battle engine calls it yet.
- The HW tests take their class list from the sheets that exist (`tests/helpers/hwClasses.ts`); `heroProfiles.test.ts` fails on a sheet with no pinned row.

**Tools repo (`hw/webui/newclass/`, committed, its README has the commands):**
- `card.py new|check <base>`: the per-pair card, pre-filled from the game data.
- `guide.py <class> <sheet>`: pose guide, layout and look strip.
- `prompt.py <class> <sheet> [--attach]`: the prompts (drawing, bare copy, one per rod type) and their senders, written to the pack's `js/`.
- `checks.py layout|rods|bare|recipe-layout`: the checks of a render.
- Spec `specs/chatgpt_hero_sprites.md` rev 3.3, section 11.

**Work folder (not a source of truth):** draft guides and prompts under `$TF_WIP_DIR/packs/chatgpt-{barbarian,berserker,hunter,ranger}/`.

## Known limits of the tooling

- A drawing sender for sheets W, C, D, E is only written once `out/A-bare.png` exists.
- The promoted "same figures, redrawn" prompt needs the base class's accepted `out/<sheet>.png`; without it the prompt falls back to the model's poses and warns.
- Outfit lines on a card are written by a person (palette hexes are read, part names are not).
- The ITEM and CAST bare-copy clauses were reworded; the classic passes' sentences were not saved.
- The rod length check also accepts the stated length less the butt stub when the butt is hidden in the fist.
- The knight has no `scheme: rod` row, so a knight copy's base rod defaults to sword.

## Still to do when this resumes

1. Agree the two pilot cards with the user (below), then render the pilot: barbarian / berserker and hunter / ranger, 79 renders.
2. Importer changes for a new-class recipe in `hero_hw.py` (bare copy as the default body source, `scheme: rod` with the model's `base`). Not started.
3. Call `heroCycles.ts` from game code if walk or run cycles are to play in battle.
4. Not inherited by a copy today: `classes.<id>.override` and `forClasses`. An inherited `weaponHands` row may name animations the copy's sheet does not play.
5. Landsknecht and dragoon wait for spears.

## Pilot cards: proposals put to the user, not yet answered

Cards: tools repo `hw/webui/newclass/cards/barbarian.yaml` and `hunter.yaml` (personality, props and signature-weapon lines still TODO).

**Barbarian / berserker (20 + 20 renders).** Types: sword, knife, fencing, heavy, pole. The pair sheet paints twin axes: proposed dropped, the equipped weapon in the main hand, the off hand an empty fist held wide (alternative: a painted second axe). Kept: horned helmet, fur mantle, no shield. Personality: low wide crouch; heavy stomp; wild overhand chop; full two-handed overhead; shoulder-first lunge; haymaker. Berserker: about thirty with stubble, same poses redrawn from the barbarian.

**Hunter / ranger (14 + 25 renders).** Hunter: sword, knife, fencing. Ranger: those plus heavy, pole, nunchaku. The bow cannot be equipped: proposed kept slung on the back as a painted prop, never in the hand; quiver kept. Personality: upright, side-on, weight on the back foot; light quiet step; quick short cut; long precise lunge; straight jab. Ranger: about thirty, flail drawn calm and controlled.

**Open questions:** which weapon types the berserker and ranger keep (each type cut saves 3 renders); the barbarian's off hand; the bow slung or dropped; the personality lines.
