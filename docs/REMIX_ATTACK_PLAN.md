# Remix attack art for the 25 variant pairs (pass RA)

Game repo `/Users/wlmmoor/personal/ff-game` (branch `mainline`). Tools repo `~/personal/terminal-fantasy-tools`. Work folder `~/personal/terminal-fantasy-wip`. Reviewed twice by Momus (reject, then approve with changes, applied); accepted by the user on 2026-12-20 with the decisions of section 0, which win over anything below that disagrees.

Related documents (game repo): `docs/REMIX_MODE_PLAN.md` (pass RX: abilities section 7, weapon families 8.2, phases 13), `docs/HERO_NEW_CLASS_ART_PLAN.md` and `docs/HERO_NEW_CLASS_ART_HANDOFF.md` (the on-hold render process, decisions N1 to N5), `docs/HERO_WEAPON_PLAN.md` (pass HW), `docs/agents/heroes.md`.

Open issues after the import rounds (art defects per class, engine and importer gaps, missing items, tool follow-ups, items awaiting the user, closed rulings): `docs/REMIX_ATTACK_OPEN_ISSUES.md` and its part 2 `docs/REMIX_ATTACK_OPEN_ISSUES_ART.md`. That list, not the work folder's notes, is what a later agent works from.

Revision 2 answered the first review and revision 3 the second (section 10 lists both).

## 0. The user's decisions (2026-12-20)

- **D-RA1** (Q6 below): a variant with its new sheet shows it in Classic too, with its copied gear and its fallback move.
- **D-RA2** (Q1): the barbarian line holds any family, "it will be funny but appropriate for a barbarian to smash with random weapons". Every weapon sprite therefore needs a butt grip (R6 accepted).
- **D-RA3** (Q4): the blade dancer and the sky captain get an off-hand slot as well as the barbarian line (beside D-RX36). Blade dancer: the double spin with two blades, either blade any of fan, knife, sword. Sky captain: the sabre pointed and a pistol fired from the other hand (main hand sword or knife, off hand pistol). Both use `place: dual`; their drawings carry two rods. Their base classes (dancer, aeronaut) stay one-handed.
- **D-RA4** (Q2): the six classic pairs get new weapon families in Remix. Their lists and moves are a separate proposal (RA-C), not part of RA1 to RA3; their Classic attacks do not change.
- **D-RA5** (Q3): the full lists of section 4 are kept.
- **D-RA6** (Q5, items per family): left open by the user. Nothing in RA1 to RA5 needs it: those phases use one preview item per family. It is decided with RX5.
- RA1, RA2 and RA3 are to proceed, rendered through the ChatGPT pipeline with Playwright.

## 1. Goal and scope

Give each of the 25 variant pairs (50 classes, rows 7 to 31 of RX section 7) its own attack motions and its own list of weapon families, for Remix mode, and say what art and what engine work that needs.

In scope: the family list, each class's moves and weapons, the art method and its render count, the engine changes, the phases.

Out of scope: the six classic pairs (their attacks stay as pass HW built them), the jester pair (no weapon), ability effects (RX section 14), weapon stats and balance (RX5), the ATB engine.

**What changes in Classic.** The 12 classic classes do not change. A variant class does: once it has its new sheet, Classic battles show it too (there is no mode switch to hide it behind, F1), with its `copyOf` class's gear and the fallback of 5.1. This replaces the handoff's "the mapped classes do not show custom weapons in Classic". Question Q6 asks the user to confirm.

**Terms.**
- *Family*: a weapon's gameplay tag (`items.yaml` `family`).
- *Hold group*: the families one rod render can stand for (section 3). It decides art only.
- *Move*: one attack animation of one class (section 5.1). It decides motion only. The code already uses "attack style" for the path a hero takes to the enemy (lunge, dash, leap), so this plan does not use that name.

## 2. Facts (read from the repo on 2026-12-20; checked by the reviewer)

- F1. No Remix code exists: no mode switch, overlay loader or Remix battle machine in `src/`. RX0 to RX7 are plans only.
- F2. `src/types/weapons.ts` lists 16 families (10 in use, plus `spear`, `bow`, `gun`, `instrument`, `tome`, `tool` with no item) and 8 motion profiles. Seven have three drawn keys each; `bludgeon` draws none and plays the slash keys. No sheet draws `bow` or `gun` keys. The frame names are closed TypeScript unions (`ProfileFrame`, and `BridgeFrame` in `heroFrames.ts`).
- F3. `weapon-motion.yaml` maps family to profile globally. A class may override it (`classes.<id>.override`); the legionnaire, centurion, fencer and duelist carry `override: {sword: thrust}`. A copy class does not inherit an override.
- F4. In battle only a profile's **keys** are used. Its `advance`, `frames` (timing) and `effect` are not:
  - the path to the enemy is picked at random for each Fight (`pickAttackStyle`, `BattleAnimationController.ts`) and always runs in;
  - the timing is the path's fixed segment timing (`attackChoreography.ts`); `frames` is read only by the in-place preview (`heroMotionPreview.ts`);
  - every party Fight draws the same slash on the target (`numbers.slashTargets`); `profileEffects.effectFor` is called only by a test;
  - the action resolves when the advance ends, so there is no timeline for an in-place attack or a projectile.
- F5. `HeroWeaponView` draws one weapon and one fist patch per hero at the grip recorded per frame. The nunchaku is the one flexible weapon. On every frame but its attack keys it is two sticks and a chain (`twoStick.ts`). On its attack keys the overlay switches to the **item's own drawn frames** (`rest`, `wind`, `whirl_a`, `whirl_b`, `snap`; `gripPlacement.ts` `namedFrame`), so each nunchaku keeps its own look while it is swung.
- F6. `Character` has five slots: weapon, armor, shield, helmet, hands. What a class may equip is the item's `usableBy` list, read through `copyOf`.
- F7. Every variant pair has one user sheet of 7 poses at 80 x 80 with its signature weapon painted in, and no `@hw` sheet. Two exceptions in size: the landsknecht and dragoon share 160 x 144 lance cells, and the dark fighter and death knight have one replaced pose in a larger cell.
- F8. The on-hold art plan counts 8 renders a class for four sheets (10 for the ninja copies' five), plus 3 for each weapon type after the first. Its tooling is committed in the tools repo; the importer change for a new-class recipe is not started.
- F9. D-RX36 (user, 2026-12-03): in Remix the barbarian line has two weapon slots and no shield or hands slot; both weapons strike in one Fight, the off hand at x0.75.
- F10. The preview loop (`heroMotionPreview.ts`) is driven by a debug scenario's `heroAnim` field. It loops every weapon the class can equip through `usableBy` and `copyOf`; it cannot be given a weapon the class cannot equip. A family with no item has no sprite in the weapon atlas.
- F11. Hold groups already exist: every `@hw` sheet carries `bladeHold.groups` named sword, knife, fencing, heavy, pole, nunchaku and fist. The axe is in `heavy` today.
- F12. File ceilings: `BattleAnimationController.ts` is 305 lines against a pinned 308; `HeroWeaponView.ts` is 248 against the 250-line guideline (not pinned); `src/types/index.ts` is at its ceiling.

## 3. Families and hold groups

Existing families: sword, katana, great_sword, rapier, knife, axe, hammer, staff, nunchaku, claw, spear, bow, gun (the musket and rifle), instrument, tome, tool.

New families (13): polearm, crossbow, pistol, whip, flail, mace, kusarigama, scythe, chakram, fan, harpoon, flask, orb.

Hold groups keep the names the atlas already uses (F11) and add five. Each family has one **default** group; a class may name another for a family on its card (written `family>group` in section 4).

| Hold group | Default families | Rod |
|---|---|---|
| knife | knife, pistol, fan, chakram, tool, flask | existing knife rod |
| sword | sword, katana, mace | existing slashing rod |
| fencing | rapier | existing fencing rod |
| heavy | great_sword, hammer, axe, scythe | existing heavy rod |
| pole | staff, spear, polearm, harpoon | existing pole rod |
| nunchaku | nunchaku, flail, whip, kusarigama | existing nunchaku rod (the handle) |
| fist | claw | none (no rod; the punch keys) |
| longgun (new) | gun, crossbow | a pole-length rod held at the shoulder with two hands |
| bow (new) | bow | a rod standing for the bow stave, held at its middle |
| object (new) | tome, orb, instrument | a short rod along the object's long side |
| float (new) | whatever the gravity line levitates | a rod with no hand on it |
| mount (new) | whatever the automaton line mounts | a rod along the forearm |

## 4. The proposal, class by class

Each move lists the families it plays for. M is the number of moves, G the number of hold groups that need a rod (`fist` needs none). "In place" means the hero does not run in. Each class also names a fallback move for weapons outside its list (5.1).

Changes from the version the user saw: no class but the barbarian line uses two items at once (the sky captain, summoner, sage and plague doctor rows are reworded, and the blade dancer spins one blade); the rifleman's bayonet and the abyssal knight's anchor chain are dropped; the witch hunter's crossbow is shouldered.

### 4.1 Fighters (warrior and knight copies)

| Class | Moves (families) | M | Hold groups | G |
|---|---|---|---|---|
| Barbarian | Crossing slash of both weapons (any; Q1) | 1 | sword (every weapon gripped at the butt like a club, both hands) | 1 |
| Berserker | The same from a leap, both arms overhead | 1 | sword | 1 |
| Landsknecht | Two-handed braced thrust (spear, polearm, great_sword) | 1 | pole, heavy | 2 |
| Dragoon | Short hop and downward plunge (the same) | 1 | pole, heavy | 2 |
| Dark fighter | Blade dragged on the ground, rising one-armed cut (great_sword, sword, axe, scythe) | 1 | heavy, sword | 2 |
| Death knight | Wide level sweep (the same) | 1 | heavy, sword | 2 |
| Legionnaire | Short stab from behind the shield (sword, spear) | 1 | sword, pole | 2 |
| Centurion | Shield-first step and stab (sword); overhand stab (spear) | 2 | sword, pole | 2 |
| Shieldmaiden | Shield punch, then a strike over the rim (spear, sword, mace, axe>sword) | 1 | pole, sword | 2 |
| Valkyrie | The same with a full turn, wings flaring | 1 | pole, sword | 2 |
| Diver | Slow weighted lunge (spear, knife, hammer); harpoon thrown on a line and hauled back (harpoon) | 2 | pole, knife, heavy | 3 |
| Abyssal knight | Lunge (spear, knife); throw and haul (harpoon); two-handed anchor drop (hammer) | 3 | pole, knife, heavy | 3 |

### 4.2 Rogues (thief and ninja copies)

| Class | Moves (families) | M | Hold groups | G |
|---|---|---|---|---|
| Hunter | Shoot, in place (bow, crossbow); quick cut (knife) | 2 | bow, longgun, knife | 3 |
| Ranger | Kneeling shot, in place (bow, crossbow); cut (knife, sword); thrown spear (spear) | 3 | bow, longgun, knife, sword, pole | 5 |
| Ronin | Draw-cut: sheathed at ready, dash, cut, resheathe (katana, great_sword) | 1 | sword, heavy | 2 |
| Samurai | Draw-cut with a held pause (katana, great_sword); bow drawn overhead, in place (bow); thrust (spear) | 3 | sword, heavy, bow, pole | 4 |
| Arquebusier | Shoulder, fire, recoil, in place (gun, crossbow, pistol); cut (knife) | 2 | longgun, knife | 2 |
| Rifleman | Kneeling aimed shot, in place (gun, crossbow, pistol); cut (knife) | 2 | longgun, knife | 2 |
| Fencer | Full lunge, back arm raised (rapier, knife); lash (whip) | 2 | fencing, knife, nunchaku | 3 |
| Duelist | Feint then lunge (rapier, knife); lash (whip); pistol side-on at arm's length, in place (pistol) | 3 | fencing, knife, nunchaku | 3 |
| Aeronaut | Hop and swooping cut (sword, knife); fire, in place (pistol, gun) | 2 | sword, knife, longgun | 3 |
| Sky captain | Sabre pointed, pistol fired from the other hand, in place (main sword or knife, off hand pistol; D-RA3); fire with a flourish, in place (gun) | 2 | sword, knife, longgun | 3 |

### 4.3 Brawlers (monk and master copies)

| Class | Moves (families) | M | Hold groups | G |
|---|---|---|---|---|
| Beastmaster | Whip crack, in place (whip); cut (knife, axe>sword); rake (claw) | 3 | nunchaku, knife, sword (+ fist) | 3 |
| Summoner | The same three; staff pointed as a command, in place (staff) | 4 | nunchaku, knife, sword, pole (+ fist) | 4 |
| Tinker | Clumsy overhead bonk (tool, hammer); fire, in place (crossbow) | 2 | knife, heavy, longgun | 3 |
| Machinist | Bonk (tool, hammer); fired from the hip, in place (crossbow, pistol) | 2 | knife, heavy, longgun | 3 |
| Witch hunter | Fire, in place (crossbow, pistol); backhand cut (sword, knife) | 2 | longgun, knife, sword | 3 |
| Inquisitor | Fire, in place (crossbow, pistol); slow overhead blow (sword, knife, mace); lash (flail) | 3 | longgun, knife, sword, nunchaku | 4 |
| Dancer | Pirouette, weapon trailing (fan, knife); ribbon lash (whip); thrown (chakram) | 3 | knife, nunchaku | 2 |
| Blade dancer | Double spin with two blades (fan, knife, sword in either hand; D-RA3); lash (whip); thrown (chakram) | 3 | knife, nunchaku, sword | 3 |

### 4.4 Casters (mage and wizard copies)

| Class | Moves (families) | M | Hold groups | G |
|---|---|---|---|---|
| Cleric | Two-handed overhead blunt blow (mace, hammer, staff); lash (flail) | 2 | sword, heavy, pole, nunchaku | 4 |
| Paladin | Weapon raised to the sky, then cut down (mace, hammer, staff, sword); lash (flail) | 2 | sword, heavy, pole, nunchaku | 4 |
| Clockmaker | Precise thrust on the tick (rapier); pendulum swing (flail); thrown gear (chakram) | 3 | fencing, nunchaku, knife | 3 |
| Chronomancer | The thrust played twice with a frozen beat (rapier, staff); pendulum (flail); gear (chakram) | 3 | fencing, nunchaku, knife, pole | 4 |
| Shaman | Stamp, then a low sweeping swing (staff, mace, spear, knife) | 1 | pole, sword, knife | 3 |
| Druid | Staff thumped down (staff, mace, spear); hook-and-pull (knife, scythe); vine lash (whip) | 3 | pole, sword, knife, heavy, nunchaku | 5 |
| Warlock | Overhand ritual stab (knife); butt struck on the ground (staff); invoke, in place (tome, orb) | 3 | knife, pole, object | 3 |
| Necromancer | The same three; reaped towards the body (scythe) | 4 | knife, pole, object, heavy | 4 |
| Gravity adept | Weapon hovers before open hands, flies out, strikes, returns (staff, orb, sword, great_sword, hammer, mace, chakram) | 1 | float | 1 |
| Void walker | Weapon vanishes and strikes from beside the enemy (the same) | 1 | float | 1 |
| Rune knight | Traces a rune with the tip, then cuts through it (sword, great_sword, katana, mace, spear) | 1 | sword, heavy, pole | 3 |
| Mystic warrior | Blade upright at the face, then a sweeping release (the same) | 1 | sword, heavy, pole | 3 |
| Scholar | Opens the tome and gestures, in place (tome, orb); awkward prod (staff) | 2 | object, pole | 2 |
| Sage | Tome raised open overhead, in place (tome, orb); prod (staff) | 2 | object, pole | 2 |
| Bard | Strum, in place (instrument); flourish cut (rapier, knife) | 2 | object, fencing, knife | 3 |
| Virtuoso | Windmill strum, in place (instrument); flourish cut (rapier, knife) | 2 | object, fencing, knife | 3 |
| Apothecary | Underarm lob (flask); precise flick (knife, tool) | 2 | knife | 1 |
| Plague doctor | Lob (flask); flick (knife, tool); cane rap (staff); censer swing (flail) | 4 | knife, pole, nunchaku | 3 |
| Automaton | Weapon on the forearm, rigid piston thrust (claw, hammer, tool, pistol, sword) | 1 | mount | 1 |
| Android | Forearm weapon unfolds into a smooth cut (the same) | 1 | mount | 1 |

Totals from these tables: G = 60 across the base classes and 73 across the promoted classes, 133 in all. Three classes have more than three moves (summoner, necromancer, plague doctor).

This section changes which families a class line uses against RX 8.2 (there the dancer line is unarmed, the legionnaire has swords only, and 22 new items are budgeted for six families). Once the user settles RA0, section 4 replaces the class column of RX 8.2 and that table is updated.

## 5. How one class's attacks are drawn and played

### 5.1 The data model: moves per class

```yaml
# assets/data/weapon-motion.yaml (one file for both modes; no Remix overlay)
classFamilies:                      # section 4, as data
  hunter: [bow, crossbow, knife]
attackMoves:
  hunter:
    fallback: cut                   # the move for a family no move lists
    fallbackGroup: knife            # the hold group whose grips that weapon then uses
    rest: shown                     # the overlay state on READY and the other non-attack frames
    moves:
      shoot:
        families: [bow, crossbow]
        path: place                 # place | lunge | dash | leap
        sequence: [{key: 1, frames: 10}, {key: 2, frames: 12, overlay: drawn}, {key: 3, frames: 8}]
        effects: [{step: arrival, effect: arrow}]
        place: held
        projectile: {sprite: arrow, fromStep: 3}
      cut:
        families: [knife]
        path: dash
        sequence: [{key: 1, frames: 6}, {key: 2, frames: 6}, {key: 3, frames: 8}]
        effects: [{step: 2, effect: slash}]
        place: held
```

- **Choice.** A class with an `attackMoves` row plays the move whose `families` contains the equipped weapon's family. A family may appear in one move only (the validator refuses two). A class with no row (the classic 12) keeps today's family-to-profile map, today's random path and today's one slash effect.
- **Fallback.** A family in no move (a Classic variant with its `copyOf` gear) plays the class's `fallback` move with the grips of its `fallbackGroup`. The validator refuses a fallback move that is in place, has a projectile, or needs an overlay state: it is always a plain melee move (RA4: but a class whose `rest` is `hidden`, the ronin line, may hide a fallback step: its weapon is sheathed on the draw's first key). A class with no such move (the gravity and automaton lines, the scholar line) names its plainest move and the card says how copied gear looks on it. So a Classic hunter with a sabre cuts with it; it never fires an arrow.
- **Bare hands.** The class's move for `claw` if it has one (the beastmaster's rake), else the fallback move with no overlay. Never a projectile.
- **Precedence.** A class with an `attackMoves` row ignores `classes.<id>.override`; the validator refuses a class that has both, so the legionnaire, centurion, fencer and duelist overrides are deleted when their moves land.
- **Frames.** A move draws three keys named after its id, `mv_<id>_k1` to `mv_<id>_k3` (`mv_shoot_k1`), with bridges `mv_<id>_b1` to `mv_<id>_b3` made by the existing in-between generator. Reordering moves renames nothing. A `sequence` may repeat a key and hold it (the chronomancer: `k1, k2, k2 held, k1, k2, k3`). First feedback round (RA-F, 2026-12-20; the engine half is built): a move may draw up to six keys, `mv_<id>_k1` to `k<n>`, n the highest key its sequence names and every key 1 to n shown at least once; bridges `b1` (READY to key 1) and `b<i>` after each key from the second on (to the next key, or to READY after the last), so a three-key move keeps `b1`, `b2`, `b3`. Only `b1` is shown in battle. A sheet that lacks a key of the move plays the family's profile keys down to the core attack key on the move's timing (keys 4 to 6 as a second strike and its follow), so a six-key row goes live only with its sheet.
- **Path.** `path` fixes how the hero reaches the enemy, so the ronin always dashes and the dragoon always leaps. `place` is new: no advance.
- **Effects.** Each hit effect names the sequence step it lands on (not the key, since a key may repeat), or `arrival` for a projectile. Two effects give the shield punch and strike. RA-F: the action is computed as the first effect's step starts (`hitStep`; the advance ends there) and presented as the move's optional `resolve` step starts (default: the same step): the number, Miss, the result line, the sounds and the enemy's reaction all wait for it, while each effect is drawn on its own step (none on a miss). An effect of a `place: dual` move may name its `hand`: `main` is drawn once at the target, `off` once at the dual offset and only when the off hand holds an item; without `hand` both are drawn on the same step, as before. The validator refuses a `resolve` before the first effect's step or after the last, a `resolve` beside an `arrival` first effect, and a `hand` outside a dual move.
- **Rest.** `rest` is the overlay state outside a move: `hidden` for the ronin line (the scabbard is painted on the body) and for the android's folded blade.
- **Hold group.** The grip for the equipped weapon comes from the class's rod copy of that family's hold group (the class's regroupings, `axe>sword`, are written into the sheet's `bladeHold.groups` by the importer). A family whose group the class has no copy for uses `fallbackGroup`.
- **Path.** Section 4 describes each move; its `path` value is fixed on the pair's card. The pilot's: the legionnaire's stab is `lunge`.
- **Ranged.** A move with `path: place` and a projectile is a ranged attack for RX's row rule (D-RX41).

### 5.2 Placement and overlay

| `place` | Used by | What the engine does |
|---|---|---|
| held | most classes | As today: the weapon at the frame's recorded grip, fist patch over it |
| dual | barbarian line (D-RX36), blade dancer, sky captain (D-RA3) | Two recorded grips per frame, two weapons drawn, one per hand |
| float | gravity line | Weapon at a recorded point with no fist patch, a slow bob at rest. On the strike key it travels to the target and back; the void walker's is hidden, shown at the target, hidden, shown at rest |
| mount | automaton line | Weapon at a recorded forearm point, no fist patch |

Per key of a sequence, an `overlay` state:

| State | Used by | Meaning |
|---|---|---|
| shown (default) | | The weapon's normal sprite |
| hidden | ronin line while sheathed; android before the blade unfolds (also as the class's `rest` state) | No overlay on this key |
| drawn | bow | The item's second sprite (the bent bow) |
| named | whip, flail, kusarigama | The item's own drawn frames (`rest`, `wind`, `whirl_a`, `whirl_b`, `snap`), as the nunchaku has today (F5) |

Projectiles: an arrow, a shot, or the weapon's own sprite (harpoon, spear, chakram, flask) leaves on a named key, travels to the target, and the hit lands on arrival. `returns: true` brings it back to the hand (harpoon, chakram, the gravity line). `tether: true` draws a line from the hand to it (harpoon). A thrown weapon that does not return (the ranger's spear, the flask) is back in the hand when the hero is next shown at ready.

Chain weapons on every frame but their attack keys: a handle, chain links and a head, the general form of `twoStick` (flail, kusarigama). The whip shows its `rest` frame (coiled) at the grip instead.

The barbarian line's two weapons strike on the same step and produce two hit effects and, in Remix, two damage events (E13). Until the off-hand slot exists (E10) a barbarian has one item: its second hand shows an empty fist in Classic, and the RA3 scenario gives it a debug-only second item.

### 5.3 Art method

The on-hold process stands (rod drawing, bare copy, the promoted class drawn from the base's accepted drawing, no run sheet), with these changes:

1. A rod copy is made per **hold group**, not per weapon type. This restates N1 and the user's ruling of 2026-12-17, which were written when a type and a hold were the same thing.
2. The attack sheet holds one row per move. Three moves fill one 3 x 3 sheet; the three classes with four moves get a second attack sheet.
3. A group copy covers four sheets: A (static), W (walk), D (actions) and the attack sheet, because one move may serve several groups (the legionnaire's stab needs a sword grip and a pole grip on the same three keys).
4. The barbarian line carries two rods in one drawing, the second in a second marker colour pair that is not in the outfit palette and is not the first rod's green and cyan or the review magenta.

**Render count (an upper bound).** 50 classes x 8 (four sheets, a rod drawing and a bare copy each), plus 4 x (133 - 50) group copies, plus 2 for each of the three classes with a second attack sheet: 400 + 332 + 6 = **738 planned renders**. Fewer where a group's move is its own row (the hunter's knife cut is drawn with the knife rod, so that group needs no attack-sheet copy). Retries are on top; RA4 restates the count from the pilots.

**Weapon art** is separate and is not in that count:
- one drawn shape per family before a class that uses it can be reviewed: 19 shapes (13 new families plus spear, bow, gun, instrument, tome, tool);
- the bow needs a second sprite (bent); each chain family needs the five named frames, a handle and a head;
- how many items each family gets is a Remix balance decision (Q5); each item later needs its overlay sprite and its card picture through the existing weapon and item-art pipelines.

## 6. Engine changes

| # | Change | Touches | Before Remix? |
|---|---|---|---|
| E1 | 13 new families, each family's default hold group, `classFamilies`; one preview-only item and one shape per family as it is first needed. The items live in a new `assets/data/preview-weapons.yaml` with its own loader and validator, read only by the preview (E9), never by the Classic item registry; each has a `weapons:` row so the weapon atlas carries its sprite | `src/types/weapons.ts`, `schemaValidationWeaponMotion.ts`, `DataLoader`, a new validator, `weapon-motion.yaml`, `assets-src/gen/weapons.yaml`, `weapon_shapes.yaml`, the weapon cut stage | Yes |
| E2 | Moves (5.1): types, loader, validator (one move per family, no `override` beside a row); the fallback rules; open frame names for `mv_<id>_*` (a sheet with only move keys is resolved before the profile lookup); the hands table accepts them; the group fallback and regrouped families; `npm run hero-profiles` lists moves | `src/types/weapons.ts`, `bladeHold.ts`, `hero_hw_blade_place.py`, `schemaValidationWeaponMotion.ts`, `schemaValidationWeaponHands.ts`, `heroFrames.ts`, `weaponProfiles.ts`, `profileChoreography.ts`, `partySpriteView.ts`, `src/data/heroProfiles.ts`, `tests/data/heroProfiles.test.ts` | Yes |
| E3 | A move drives the battle: its path instead of the random pick, its sequence timing, `place` (no advance), and the hit resolved on the effect's key or on arrival. The party attack timeline moves out of `BattleAnimationController.ts` into its own module first (F12) | `BattleAnimationController.ts`, new `partyAttackTimeline.ts`, `attackChoreography.ts` | Yes |
| E4 | Projectiles: sprite, travel, arrival, return, tether | new module under `src/scenes/battle/weapon/`, `fx/ActionFx.ts` | Yes |
| E5 | For a class with moves only, the move's hit effects are drawn (stab, blunt, arrow, shot, ...) in place of the one slash, several per attack; a class without moves keeps the slash | `profileEffects.ts`, `actionNumbers.ts`, `fx/ActionFx.ts` | Yes |
| E6 | Overlay states by step and at rest (hidden, drawn, named) and `place: float`, `mount`. `HeroWeaponView.ts` is split first (F12) | `HeroWeaponView.ts`, `gripPlacement.ts`, weapon atlas | Yes |
| E7 | `place: dual`: a second grip per frame under its own field (the atlas grip's `second` already means the second hand of a two-handed hold), a second weapon view, and the one-hand-per-animation rule relaxed for a dual class | atlas format, `hero_hw_atlas.py`, `HeroWeaponView.ts`, `weaponHands.ts`, `schemaValidationWeaponHands.ts`, `hero_weapon_lint.py` | Yes for the view; the slot is E10 |
| E8 | Chain weapons: `twoStick` made general (handle, links, head); named frames for any chain item | `twoStick.ts`, `TwoStickSprites.ts`, `gripPlacement.ts`, `weapon_shapes.yaml`, the weapon cut stage | Yes |
| E9 | Preview: `heroAnim` plays a class's moves with the preview items of its `classFamilies`, not only what `usableBy` allows | `heroMotionPreview.ts`, debug scenarios | Yes |
| E10 | Off-hand slot for the barbarian line (D-RX36): `Character`, save data, Equip scene, quick equip, the item card's "can equip". The slot type goes in a new types file (F12) | `Character.ts`, `SaveManager`, `EquipScene.ts`, `ItemMenuEquip.ts` | No: needs RX0 so Classic is untouched |
| E11 | Equip by family in Remix: a class's weapons are its `classFamilies` | Remix overlay loader, `Character.canEquip` | No: RX0, RX5 |
| E12 | The real weapon items, shops and chests | Remix item data | No: RX5 |
| E13 | Two damage events for the barbarian line, the off hand at x0.75 (built 2026-12-24 for every two-weapon class: `docs/agents/remix-world.md` "The off hand's strike") | Remix battle machine | No: RX1 |
| E14 | Importer: the new-class recipe (bare copy as the body source, `scheme: rod`), group copies, the new rods, a second rod, `mv_<id>` keys and their bridges | `hero_hw.py`, `hero_hw_atlas.py`, `hero_hw_hands.py`, `hero_hw_review.py`, `hero_drawn.py`, tools repo `hw/webui/newclass/` | Yes |

E1 to E9 and E14 are display work on the existing battle scene and are built and reviewed through debug scenarios. E10 to E13 belong to Remix phases; they are listed so the art is not built on an assumption the engine later breaks.

**Isolation test.** One new test pins, before and after E2 and E3: for each of the 12 classic classes and every weapon it can equip, the same profile, keys and path rule; and for three variants in Classic holding a family none of their moves lists, that the fallback move plays with the fallback group and no projectile: the legionnaire with an axe, the hunter with a sabre (its listed moves start with a ranged one), and the bard with a sword. It also pins bare hands for the hunter and the beastmaster.

## 7. Phases

Every phase ends with: the touched tests, `npm run play` green, `sprite_lint.py` and the sprite-reviewer agent on each imported sheet, and a review page on magenta for the user. Every pilot pair's card is agreed with the user before its first render.

| Phase | Needs | Content | Done when (besides the common gate) |
|---|---|---|---|
| RA0 | | The user settles section 4 and Q1 to Q6 | The plan is in `docs/`; RX 8.2 updated |
| RA1 | RA0 | E1 (spear shape and preview item), E2, E3, E9, E14 (single rod, group copies). Pair A: legionnaire / centurion, 2 classes x (8 + 4) = 24 renders | A debug scenario loops both classes' moves with a sword and the preview spear; the legionnaire always lunges; the isolation test passes |
| RA2 | RA1 | E4, E5, E6 (`drawn`, `hidden`), E1 (bow, crossbow shapes). Pair B: hunter / ranger, (8 + 8) + (8 + 16) = 40 renders | A test asserts the arrow leaves on the release key and the hit resolves on arrival; the ranger's thrown spear is absent until ready |
| RA3 | RA2 | E6 (`float`, `named`), E7, E8, E14 (second rod), E1 (whip, orb, mace, chakram shapes). Pairs C, D, E: barbarian / berserker (16), gravity adept / void walker (16), beastmaster / summoner (16 + 22) | A scenario for each; tests for two grips per frame, for the float travel and return, and for named frames on the lash keys |
| RA4 | RA3 | Measure renders per class and the atlas page count and load time; restate the count | The user confirms the rollout |
| RA5 | RA4 | The other 20 pairs in five batches of four. Before a batch's first render, the shapes of every family that batch uses are drawn and cut | Each batch passes the common gate |
| RA6 | RX0, RX1, RX5 | E10 to E13 | Outside this pass's acceptance |

## 8. Risks

- R1. Where a painted signature weapon becomes an equipped overlay, the bare copy must remove it cleanly; the classic passes needed second copies on five sheets.
- R2. Two rods in one drawing is untried. Fallback: two single-rod copies of the same drawing (4 more renders for each barbarian-line class).
- R3. A rod with no hand on it (`float`) and a rod along a forearm (`mount`) are untried.
- R4. The rod and bare-copy route is untried on the oversize lance cells (landsknecht, dragoon) and on the dark fighter line's larger replaced pose. The gravity adept's sheet is imported without in-betweens today; its move bridges need that switched on or the bridges drawn.
- R5. Shields: the legionnaire and shieldmaiden lines carry a painted shield. It stays part of the body; an equipped shield item does not change it. Accepted limit.
- R6. The barbarian's "any type" held as a club needs a butt grip on every weapon sprite; a bow, chakram, fan or orb will look odd. Q1.
- R7. Fifty classes of new keys enlarge the hero atlas; measured at RA4.
- R8. A Classic variant holding a family outside its list plays its fallback move with the fallback group's grips (5.1). The weapon may sit oddly in the hand until Remix restricts its gear; it never plays a ranged or in-place move.

## 9. Questions put to the user (answered in section 0)

- Q1. The barbarian line's "any type": every family, or melee families only?
- Q2. Do the six classic pairs get the new families in Remix (the ninja and the kusarigama, for instance)? This plan assumes not.
- Q3. Section 4 gives 133 hold groups and about 738 renders. Trim the lists, or keep them?
- Q4. Only the barbarian line holds two items. Should any other class (blade dancer, sky captain) get an off-hand slot as well? That would be a new decision beside D-RX36.
- Q5. How many weapon items per new family? This sets the overlay and card-picture count and belongs with RX5.
- Q6. A variant with a new sheet shows it in Classic too, with its copied gear (section 1). Confirm, or keep the old 7-pose sheet in Classic until Remix mode exists (which delays any in-game view of the new art until RX0).

## 10. Changes by revision

Revision 2 (first review: reject, revise):

1. F5 corrected: the nunchaku's attack keys show the item's own drawn frames. The `painted` mode is replaced by the `named` overlay state; the old Q4 and R5 are gone.
2. Moves are chosen by family, not by hold group; one move per family; a default move for everything else.
3. F4 rewritten: timing, effect and path are also unread in battle. Moves gain `path`; E3 to E5 widened; the controller is split first.
4. `dual` is the barbarian line only; five rows reworded; new Q4.
5. Group copies now cover the attack sheet (4 renders, not 3); an M column added; count restated as 738; the comparison with 875 removed.
6. Hold groups reuse the atlas's names; a class may regroup a family (`axe>sword`); rows corrected (tinker's hammer, witch hunter's crossbow, claw in `fist`).
7. Classic: the variants' look does change; where moves live, precedence over `override`, and the fallback are defined; the isolation test pins a variant too.
8. Preview items, shapes and `classFamilies` are assigned to phases (E1, RA1 to RA3, RA5).
9. Overlay states, tether, sequence repeats and the thrown weapon's return are defined; the two-item motions are removed.
10. Touches columns completed; file ceilings noted (F12).
11. F2, F7, F8, F10 made precise; F11 and F12 added.
12. Section 4 states that it replaces RX 8.2's class column; ranged tied to D-RX41.
13. "Attack style" renamed "move"; key names defined.
14. Each phase lists what it needs and a checkable gate.

Revision 3 (second review: approve with changes; arithmetic confirmed):

15. An explicit `fallback` move and `fallbackGroup` per class, never ranged or in place; bare hands use the claw move or the fallback, never a projectile.
16. Keys are named by move id (`mv_<id>_k1`); effects land on a sequence step; a per-class `rest` overlay state.
17. `bladeHold.ts`, `hero_hw_blade_place.py` and the preview items' loader added to the Touches; E5 scoped to classes with moves.
18. RA3 draws the mace and chakram shapes too; the barbarian's second hand before the off-hand slot is defined; the pilot's path is named.
19. The isolation test also pins the hunter and the bard in Classic, and bare hands.
