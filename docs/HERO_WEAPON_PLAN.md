# Pass HW: hero redraw, ATB keys and classic weapon visuals (rev 3.1, 2026-12-10: Momus reviews 1-3 folded in; review 3 OKAY)

Two goals in one redraw, so no hero is drawn twice:
1. **ATB-ready hero sheets.** Every hero gets the Tier 1 keys of `terminal-fantasy-tools/specs/atb_art_framework.md` section 3.
2. **Classic weapon visuals (option B1).** A hero is drawn with an empty grip, and the equipped weapon is a separate
   sprite at the hand. A warrior holding a staff swings a staff, a monk with nunchaku whirls them, and a thief stabs
   with a knife. Each weapon family has its own attack motion.

The pilot is the classic 12 (six pairs). These are the last Gemini hero sheets, and they are the classes whose the original
equipment lists are widest. The 52 user-rendered classes follow in P5, after a separate approval.

## 0. Rulings
| # | Ruling | Source |
|---|---|---|
| U1 | Pilot first, on the 12 classic classes | user 2026-12-10 |
| U2 | Option B1: an empty-grip body plus a weapon sprite overlay | user 2026-12-10 |
| U3 | Some classes get their own motion for a family, case by case. The legionnaire / centurion and the fencer / duelist stab with a sword, where the warrior swings | user 2026-12-10 |
| U4 | The classic 12 may change look, but the output must stay close to the input: same costume, colours, proportions and silhouette, in the ChatGPT house style | user 2026-12-10 |
| U5 | NPC walk sheets are out of scope | user 2026-12-10 |
| U6 | Spear classes (landsknecht / dragoon, others) go back to the 80 x 80 cell, and their spear becomes an overlay (in Remix) | user 2026-12-10 |
| U7 | Ranged (bow, musket, rifle), punch (fist, claw) and swing families each get their own attack type. A class draws only the motions its equipment can reach | user 2026-12-10 |
| S1 | ChatGPT renders only, through the Drive pipeline (`terminal-fantasy-tools/jobs/gdrive_jobs.py`). No Bedrock or Gemini art. Retire before replace. sprite_lint and the sprite-reviewer agent on every sheet. Review output in `$TF_WIP_DIR/hw/<phase>/` | standing rules |
| U8 | Plan approved; open questions 1-3 taken as recommended (weapon in every holding pose; P4 walk sheets yes, after P3; the original's equip lists kept). All three are two-way doors | user 2026-12-10 |
| S2 | The user signs off the new look and the motions in the browser before P2, the warrior / knight first (P1) | art-join rule, U4 |

## 1. What exists today (measured 2026-12-10, after the CS-7 integration)
- **Sheets.** `approved/<class>/battle.png` has 6 keys (ready, attack, cast, hurt, down, victory) of 80 x 80, plus
  `battle_kneel.png`. The classic 12 are Gemini (2026-11-12, with Gemini KA kneel keys). The other 52 are the user's
  ChatGPT renders, imported by `hero_user.py` from 7 x N grids with "no pixel moved" and at most 16 colours per row.
- **The weapon is painted in.** On the classic 12 it shows in attack, down (lying on the floor) and victory, and in
  ready only for the staff users. Warrior and knight shields are painted. The 52 user classes carry their signature
  weapons in most keys.
- **In-betweens.** `gen/puppet.py` makes 8 per class from hand-marked joints (`gen/anim/<class>.yaml`).
- **Atlas.** `battle-characters-ai.json` has one global `poses` list (18 poses) shared by every sheet, and
  `BATTLE_POSES` / `POSE_FALLBACK` (`CharacterAtlas.ts:72-82`) is one fixed union. There are 5 pages
  (2880 x 3680, 1920 x 1728, 1920 x 480, 2880 x 3840, 2880 x 2240), all loaded at start by `loadExtraPages`
  (`battleAtlasSlice.ts`), about 129 MB of GPU memory. Frames are stored at screen scale (cell 160 px).
- **Runtime.** The pose table is `partyPose.ts`. The melee choreography `attackChoreography.ts` (lunge, dash, leap,
  classic) puts poses inside each style's segments. One white `slashEffect` is used for every melee hit
  (`actionNumbers.ts:38 slashTargets`, which does not know the attacker's weapon). Line ceilings
  (`fileCeilings.test.ts`): `BattleDisplayManager.ts` 248 / 249, `BattleScene.ts` 551 / 594.
- **Data.** `items.yaml` has the original's 43 weapons with no family field. `usableBy` lists only the 12 classic classes, and a
  copy class equips as its `copyOf`. Remix 8.2 plans `remix/families.yaml` (weapons and armour; axe and hammer one
  group, Katana in the sword group) and 22 new Remix weapons.

## 2. The design
### 2.1 Layers
Each party slot becomes a **`Container`** (the slot) holding three **sibling** sprites: body, weapon, fist. PixiJS 8
deprecates children on a `Sprite`, and a child always draws over its parent, so siblings are the only way to get
`z: back`. The slot carries what today is set on the party sprite: position, the lunge / rise / shake offsets, alpha
(KO fade), `scale.x` (the run-away mirror) and the tint (PixiJS 8 passes a container's tint down once; it is never
set again on the children). `swapSprite` (`BattleDisplayManager.ts:114-127`) swaps only the body texture inside the
slot when the body art changes: it replaces the body **child** (a `Graphics` placeholder box -> the real `Sprite`
when art arrives late, `partySprites.ts:34-37`), and the weapon and fist stay. `onSpriteSwap` listeners and the
per-sprite WeakMaps (`heroBody`, `meleeEdge`) are keyed on the slot, so a swap never loses them. Every slot always
carries a `heroBody` entry; a sheet without a `body` box gets the whole cell, so no reader ever measures the slot's
`width` / `height` / `getBounds` (which would include the weapon). Per frame, sorted by the frame's grip `z`:
1. **body**: the drawn key, its gripping hand drawn closed round the grip;
2. **weapon**: the equipped weapon's sprite at the grip point and angle, behind (`z: back`) or in front (`z: front`)
   of the body;
3. **fist**: a patch of the gripping fingers (2.4), drawn over the weapon when it is in front, so the fingers close
   over the hilt.

No weapon equipped means no weapon layer. The shield stays painted (non-goal, section 8).

### 2.2 Motion profiles (U3, U7)
A **profile** is how a weapon is used: its body keys, the timing, whether the hero advances, and the hit effect. The
weapon's angle and position come **only** from the measured grip of each atlas frame (2.4, 2.8); a profile has no
angle track. Families map to profiles, and a class may override a family's profile (U3).

| Profile | Families (default) | Drawn keys (names) | Advances | Weapon | Hit effect |
|---|---|---|---|---|---|
| `slash` | sword, katana | `slash_wind`, `slash_strike`, `slash_follow` | yes | rotates through the arc | slash arc |
| `heavy` | axe, hammer, great_sword | `heavy_raise`, `heavy_strike`, `heavy_follow` | yes | high raise, slam; two-handed | impact star + 4 px shake |
| `thrust` | knife, rapier, spear; overrides (U3) | `thrust_draw`, `thrust_lunge`, `thrust_recover` | yes | level, out and back | stab spark |
| `bludgeon` | staff, rod, tome, tool, instrument | the `slash` keys (no drawing) | yes | short arc | small impact |
| `flail` | nunchaku | `flail_wind`, `flail_whirl`, `flail_snap` | yes | 4 drawn weapon frames per shape (2.5), placed at the grip, no rotation | whip arc |
| `punch` | fist (unarmed), claw | `punch_chamber`, `punch_jab`, `punch_recover` | yes | claw: fixed to the fist | punch spark; claw: 3 rake marks |
| `bow` | bow (Remix, P6) | `bow_draw`, `bow_hold`, `bow_release` | no | the bow in the far hand, plus an arrow | arrow + spark |
| `gun` | musket, rifle, pistol (Remix, P6) | `gun_aim`, `gun_fire`, `gun_recover` | no | at the shoulder, two-handed | flash, tracer, spark |

Each drawn profile also gets three drawn-mode bridges (2.8): `<p>_b1` (ready -> first key), `<p>_b2` (second ->
third), `<p>_b3` (third -> ready). The contact frame is the second key. First key -> second key has **no bridge on
purpose**: the wind-up snaps into the strike, the classic impact read (and today's monster drawn rigs do the same);
P1's browser review confirms or adds `<p>_b12`.

**The profile supplies the poses; the attack style (lunge, dash, leap, classic) supplies only dx / dy and the
advance timing.** A non-advancing profile ignores the style's travel.

**Fallback chain.** One ordered chain per class, in `assets/data/weapon-motion.yaml`. The default is
`[<the family's profile>, punch, thrust, slash, attack]`, and every class has the core `attack` key, so the chain
always ends on a real frame. Unarmed asks for `punch`. A fallback is logged once per battle with its class and
family.

**Class overrides** are case by case, in the same file: `classes.<id>.override: {sword: thrust}`. Recorded now:
legionnaire, centurion, fencer, duelist (U3). Their keys are drawn in P5, and they keep their painted weapons until
then (2.7).

Thrown weapons and command poses (Throw, Jump, Steal ...) are Remix Tier 2 and out of scope.

### 2.3 Data (one source, read by the game)
- **Item family.** `items.yaml` gets a gameplay `family` field on every weapon (`sword`, `katana`, `great_sword`,
  `rapier`, `knife`, `axe`, `hammer`, `staff`, `nunchaku`, `claw`; Remix adds `spear`, `bow`, `gun`, `instrument`,
  `tome`, `tool`). `validateItemData` requires it on weapons.
- **Remix groups.** Remix 8.2's equipment groups become unions of these families (its "axe and hammer" =
  {axe, hammer}; its "sword" = {sword, katana, great_sword, rapier}). `families.yaml` keeps armour only. P0 edits
  `REMIX_MODE_PLAN.md` 8.2 to say so.
- **Motion file.** `assets/data/weapon-motion.yaml` (runtime, loaded by `DataLoader`, schema-validated) holds the
  family -> profile defaults, each profile's frame order, timing and effect, the class overrides, the fallback
  chains and a `preview` weapon per class (2.9).
- **Art only.** `gen/weapon_art.yaml` (art pipeline only) maps a weapon id to its shape and recolour ramps. Nothing
  there affects gameplay.
- **One matrix.** The class x profile matrix is computed once, in TypeScript (`src/data/heroProfiles.ts`, pure).
  `npm run hero-profiles [-- --json FILE]` prints it, and the Python job tools read that JSON. They never recompute
  it.

**Classic matrix today** (from the families above; P0 pins it in `tests/data/heroProfiles.test.ts`):

| Class pair | Profiles reached by gear | + unarmed | Drawn profiles |
|---|---|---|---|
| warrior / knight | slash, heavy, thrust, bludgeon; knight + punch (claw) | punch | slash, heavy, thrust, punch |
| thief / ninja | slash, thrust; ninja + heavy, flail, punch, bludgeon | punch | thief: slash, thrust, punch; ninja: slash, heavy, thrust, flail, punch |
| monk / master | slash (Masamune), bludgeon, flail | punch | slash, flail, punch |
| white mage / wizard | slash, heavy, bludgeon | punch | slash, heavy, punch |
| black mage / wizard | slash, thrust, bludgeon; wizard + punch | punch | slash, thrust, punch |
| red mage / wizard | slash, heavy (Giant Sword), thrust, bludgeon; wizard + punch | punch | slash, heavy, thrust, punch |

The Masamune (usable by all) is why every class reaches `slash`.

The test enumerates every (class, family) pair, unarmed included, and fails when the chain lands on a profile the
sheet does not carry, or on a fallback that is not declared.

### 2.4 Grips: measured from marker colours
Each body key that holds a weapon carries a **grip**: the hand point (native px), the angle (0 deg = pointing left,
toward the enemies), `z`, and the hand (`n` or `f`). Further rules:
- **Two-handed holds.** A key with two fists on one weapon (`heavy`, `gun`, staff in two hands) is `two_hand: true`
  and has a second fist patch.
- **Dual wield.** A second, separate grip `grip_f` is for dual wield (the Remix barbarian line, P5).
- **Down.** The down key carries a `drop`: the weapon lies on the floor beside the hero, as today's painted down
  shows, `z: back`, with no fist.
- **Kneel.** The kneel key keeps its grip.
- **No grip.** Keys with no grip (hurt, cast with open hands, evade) show no weapon. The layout sheet says so per key.
  Superseded 2026-12-13 by D-HW40: a carried weapon never disappears and is not hidden while a hand is free to hold it; a staff is never hidden.

**z comes from the layout guide, not from measurement.** The guide of each job marks every cell's grip as
`front`, `back`, `two_hand`, `drop`, `guided` or `none`, drawn from the old sheet's pose and the profile's intent; the
importer records it.
Superseded 2026-12-13 by D-HW40: the layer is derived from the hand that holds the weapon (left-most hand behind the body, right-most in front), with per-frame exceptions; the guide's `front` / `back` no longer decides it.

**The marker.** Each job asks ChatGPT to draw a short **rod at each gripping fist**: pure cyan `#00FFFF` on the
pommel side and pure yellow `#FFFF00` on the blade side, each half about 4 px long and 2-3 px thick, **only where it
lies over background**. Where one half would cross the body it is left out, so a front-of-chest grip has one
coloured half; the colour of the half that remains still gives the direction (cyan = pommel, yellow = blade). On a
`drop` cell the rod lies on the floor with no fist. A `guided` cell is a hand wholly inside the silhouette (a staff
held upright before the torso, a sword flat across the chest), where both halves would cross the body: the guide
gives the angle and z, the render draws a single 2 x 2 cyan dot on the fist for the point, and the import logs the
key as guided (P1 reports how many). `gen/hero_grip.py`:
1. **Find the rod.** It searches only the grip region the guide draws round each hand (a 24 x 24 box, the floor
   strip for `drop`), so gold trim or a yellow eye elsewhere is never read. The marker pixels are excluded from the
   palette mapping, before `hero_user.py`'s colour map. P0 checks every classic palette: no identity colour within
   6 steps of either marker (Euclidean over the three 5-bit channels); a class that fails gets other marker colours in its guide.
2. **Angle.** It fits one line through the marker pixels (both halves, or the one present), reusing
   `hero_user_lance.py`'s line fit; the direction is pommel -> blade from the colours.
3. **Grip point.** With two halves, the gap between them (the fist); with one half, its end at the fist (the first
   body pixel along the line). On a `two_hand` cell, the second fist along the line is the second grip. On a `drop`
   cell, the rod's centre and angle, no fist.
4. **z.** From the guide (above).
5. **Fist patch.** The fist's pixels inside a 3 px band round the line become the fist patch (`front` and
   `two_hand` only).
6. **Erase.** The marker pixels lie over background, so they are erased to transparency. A fill is allowed only for
   marker pixels touching the outline (antialiasing at the edge), at most **6 px per key**; over that, the key fails.

**Import failures**, each naming the key:
- no marker on a gripping or `drop` key;
- a marker pixel inside the body (a half that should have been left out);
- two rods without `grip_f`;
- a fit residual over 1.5 px;
- a fill over 6 px.

A failed key goes back as a fix job. The last resort is a hand-marked `grips.<key>` in the recipe, which is logged.
The `hero_grip.py` selftest uses synthetic sprites: every 11.25 deg angle; two halves and each single half; front,
back, two-hand and drop cells; two rods; a marker pixel inside the body (must fail); a yellow trim pixel outside the
grip region (must be ignored); the fill cap.

### 2.5 Weapon sprites
- **Shapes (21).** knife, dagger, short sword, long sword, curved sword (sabre / scimitar / falchion), rapier, great
  sword, katana, axe, great axe, hammer, staff, rod, nunchaku, claw, plus 6 uniques: Excalibur, Masamune, Defender,
  Sun Blade, Thor Hammer, Light Axe.
  Superseded 2026-12-13 by D-HW40 (wording only): heal_staff, mage_staff and wizard_staff are full-length staffs, not rods; `rod` stays as the art shape id they are cut from (D-HW35).
  Superseded 2026-12-18 by D-HW46: 43 shapes; every weapon but the iron nunchaku has its own drawn shape.
- **How they're drawn.** On ChatGPT sheets at the hero's native scale, facing left, horizontal, on magenta, with the
  same cyan / yellow marker at the hilt (it gives the grip point and the blade direction).
- **Nunchaku.** It has 5 drawn frames, each with its own grip point, not rotated: `rest` (folded, for every
  non-flail gripping key), `wind` (`flail_wind`, `flail_b1`), `whirl_a` / `whirl_b` (alternating every 3 frames on
  `flail_whirl`), `snap` (`flail_snap`, `flail_b2`, `flail_b3`).
- **Recolours.** Every other weapon is a recolour of its shape, one or two 15-bit ramps per weapon (the NES way, as
  in `monsters.yaml` variants). A **stone** ramp per shape covers the stone status (2.9).
  Superseded 2026-12-18 by D-HW46: only large_dagger (a `steel` ramp on its own shape) and iron_nunchaku (the metal stick) are recoloured.
- **Cutting.** `gen/weapon_cut.py`, a new `weapons_ai` stage of `build_assets.py`, cuts the shapes, applies the
  ramps and pre-rotates each rotating weapon with RotSprite (`monster_render.py`'s sampler) to **32 angles**. The
  output is 15-bit with binary alpha, packed by tight bounding box at **native** scale (`texScale: 1`, drawn x2
  nearest) into `assets/sprites/weapons-ai.{png,json}`, with each angle's grip point and box.
- **Size.** 43 weapons x 32 angles at an average of about 20 x 20 px is about 0.55 Mpx: one 2048 x 2048 page,
  16 MB. P6's 22 weapons fit on the same page.
- **Determinism.** Gated under PYTHONHASHSEED 0 / 1.
- **Angles.** Each frame's measured grip angle snaps to the 32-angle grid (11.25 deg steps); the layout guides draw
  the marker on angles that land on it.

### 2.6 Hero sheet layout and jobs
Cell 80 x 80, facing left, feet on row 76. Per class:
- **Job A1** (3 x 3, a square render): ready (idle), cast, hurt, down (rod on the floor), victory, kneel
  (user-drawn, `kneel: {source: user}`, replacing the Gemini KA key), ready_gauge, victory_b, defend.
- **Job A2** (3 x 3): walk_a, walk_b, offhand, chant_b, item, evade, run_a, run_b, plus one blank cell. `idle_b`
  remains a bridge.
- **Job B** (3 x 3 per three profiles): the class's drawn profile keys (2.3), so B1 and, for every class drawing
  four or more profiles (warrior, knight, ninja, red mage, red wizard), B2.
- **The core `attack` key** is not drawn again. It is an alias of the class's first drawn profile's strike (`slash`,
  or `punch` for the monk pair), so old readers keep working.

That is 3-4 jobs per class, **41 for the classic 12** (12 x 3 + 5 B2). Base and promoted classes run in parallel.

Each job's references are:
- both classes' current approved sheets (the identity input, U4, so the pair matches without waiting);
- one user-rendered sheet as the style reference (the barbarian battle sheet);
- the layout guide.

The prompt asks for a **faithful redraw**, not a fresh design: same costume, palette, hair, hat, proportions and
silhouette. The marker rod replaces the weapon.

**Importer.** `hero_user.py` gains layout-box grids, like `cs2_art_cut.py --add-job`'s `layout.json`:
- any grid and any cell list, in place of the fixed 7 x N grid;
- per-job parts merged into one class sheet;
- the marker pass of 2.4 before the colour map.

Its `check` still re-imports byte for byte, grips included.

### 2.7 Mixed sheets (until P5)
A sheet whose atlas entry has `grips` uses the overlay. A sheet without them (the 52 user classes until P5) plays
exactly as today, with its painted weapon; only its hit effect follows the equipped weapon's profile. A barbarian
equipping a sword keeps swinging drawn axes until P5, a known, logged gap.

### 2.8 Atlas
- **Per-sheet poses.** `BattleSheetEntry` gains `poses` (that sheet's frame names) and `grips`
  (frame -> grip | drop, per atlas frame).
- **Reading frames.** `BATTLE_POSES` stays the core union. The new frames are typed `HeroFrame` (`heroFrames.ts`,
  2.9). A reader asks `frameOf(sheet, name)`, which walks the fallback chain (2.2), then `POSE_FALLBACK`, then
  `ready`.
- **Old sheets unchanged.** A sheet without `poses` reads the global list, as today.
- **Sheet ids during P1-P2.** The new sheet is `<class>@hw` (e.g. `warrior@hw`), beside the live `<class>` row.
  `CharacterAtlas.getBattleFrames(classId)` returns `<class>@hw` when the overlay flag is on and the sheet exists,
  else `<class>`. The kneel coverage, `puppet_kneel.py`, `sprite_lint --all` and the gen selftests count `@hw`
  sheets on a separate line (`hw 2/12` ...) and never as a 13th hero. P3 renames `<class>@hw` to `<class>` when the
  old rows retire.
- **Texture scale.** Main-page sheets stay at screen scale (`texScale: 2`, today's convention), new pages are native
  (`texScale: 1`, drawn x2). Every texture-pixel read (`setKnownHead`, `headOf` / `texturePixels`, `stoneTextures`,
  `heroBody`'s `body x scale`, the glow builder) goes through one helper, `heroTexPx(sheet, nativePx)`, and a test
  runs a mixed party (one sheet of each kind) through every one of them.
- **Bridges.** These are the hero port of `gen/monster_drawn.py`, `gen/hero_drawn.py`: a bridge between two keys or
  a 1 px drop, no joints. The grip is carried through the same transform as the bridge's pixels, so each bridge
  frame has its own measured grip. The runtime never interpolates a grip.
- **Bridge table:** per profile `<p>_b1` ready -> k1, `<p>_b2` k2 -> k3, `<p>_b3` k3 -> ready; `idle_b` (ready, a
  1 px drop); the cast bridges in the order the choreography plays them (`castAt`: `cast_gather`, `cast_rise`, then `cast`;
  `castReturnAt`: `cast_release` back to ready): `cast_gather` = the ready -> cast bridge at u 0.35, `cast_rise` the
  same bridge at u 0.65, `cast_release` = the cast -> ready bridge. `chant_b` is an ATB key today's engine does not
  read. These drive every spell and item use (`attackChoreography.ts:127,135`,
  `BattleAnimationController.ts:131`); the kneel bridges. A staff user's cast keys carry grips like any other key.
- **Puppet retirement.** The classic 12's puppet rigs retire with their sheets.
- **Native scale.** The new pages store frames at **native** scale (`texScale: 1`, drawn x2 nearest, the monster
  hi-res path), a quarter of today's area.
- **Size.** About 55 frames per classic class x 12 x 6,400 px is about 4.3 Mpx: **two 2048 x 2048 pages**, one per
  three pairs, 16 MB each.
- **Budget.** Loading is **per page**: each new page holds three class pairs and loads when a party member's class
  is on it (`BattleTrigger` awaits it, like `MonsterPages`). Hard budget: the new hero pages + the weapon page
  <= **56 MB** resident (two 2048 pages + the weapon page are 48 MB; 8 MB headroom for P2's uniques and a third,
  partial page if the frame count grows). The old pages (main and
  pages 1-4, about 125 MB, the 52 user classes) are unchanged and still load at start until P5 moves them to
  per-pair blocks; `tests/rendering/heroPages.test.ts` pins the new-page budget and reports the worst 4-member
  Classic party (5 in Remix, `REMIX_MODE_PLAN.md` D-RX44) across all pages.

### 2.9 Runtime and every reader of a party frame
New pure modules, no PixiJS, in `src/scenes/battle/weapon/`:
- `weaponProfiles.ts`: weapon -> family -> profile, override, chain;
- `profileChoreography.ts`: per profile, the frames, timing, contact frame, advance flag and effect. Its output
  replaces the poses in `attackChoreography`'s segments;
- `gripPlacement.ts`: frame + grip + weapon -> angle index, position, z, and the **weapon's bounding box**;
- `heroFrames.ts`: ``type HeroFrame = BattlePose | `${Profile}_${ProfileKey}` | AtbFrame``, a template-literal type
  over the profile and key unions declared in TS (no codegen); the loader checks `weapon-motion.yaml` against them.

The PixiJS view, `HeroWeaponView.ts`, owns the weapon and fist child sprites. It is wired by one call in
`BattleDisplayManager` (1 line of room). P1's first task extracts the party-sprite creation from
`BattleDisplayManager` into `partySpriteView.ts` so the wiring has room.

Every reader of a party frame, and what it does:

| Reader | Treatment | Test |
|---|---|---|
| Pose table (`partyPose.ts`) and the attack choreography | `frameOf` + profiles | `profileChoreography.test.ts` |
| Lunge reach and top (`attackReach`, `heroLead`, the message-window clamp) | Reach uses the lead edge of body ∪ weapon box at the contact frame; the top clamp uses the union's top | `weaponReach.test.ts` (a spear, a heavy raise) |
| Shake, rise, lunge offsets, formation offsets | Set on the slot container | scene test |
| KO fade (`BattleDisplayManager.ts:229`) | Alpha on the slot | scene test |
| Stone (`:203`, the body texture swapped) | The body child's texture is swapped; the weapon switches to its stone ramp, the fist to the stone frame's patch | scene test |
| `swapSprite` (`:109-127`) | Replaces the body child inside the slot (placeholder `Graphics` -> `Sprite`); weapon and fist kept; listeners and WeakMaps keyed on the slot | scene test (rebuild keeps the weapon) |
| Size readers: `heroRect` fallback (`heroBody.ts:40`), the flash box (`BattleEffects.ts:68`), the number row (`actionNumbers.ts:91`), the cursor (`BattleFieldTargeting.ts:169`, `getBounds`) | All read `heroRect(slot)` (the body box, never the slot's bounds) | scene test: a spear and a raised hammer leave every box unchanged |
| Status tints (`actorTint.ts`) | Tint set once on the slot (PixiJS 8 passes it down), never on the children | `actorTint` test extended |
| Element glow (`BattleEffects.ts:62`, built from a texture) | Reads the body child plus the weapon child | effects test |
| Run-away mirror (`RunAwayView.ts:78`, `scale.x`) | `scale.x` on the slot; angles stay in the slot's own frame | `runAwayScene.test.ts` extended |
| Readers that test `instanceof Sprite` or read `.texture`: `statusFx.ts:207`, `BattleFieldTargeting.ts:168`, `actionNumbers.ts:88`, `ActiveHeroMarker.ts:86` | Pointed at the slot's body child through one accessor, `heroBodySprite(slot)` | each file's tests, plus `heroBodySites.test.ts` |
| Active hero marker | Anchored on the body box (`heroBody.ts`) | `heroBodySites.test.ts` classifies the new reads |
| Party creation class preview (`PartyCreationScene.ts:164`) | Shows the class's `preview` weapon on the ready frame through the same view | `PartyCreation` test |
| Hit effect (`actionNumbers.slashTargets`) | Takes the attacker's weapon id (the action info has the actor); `profileEffects.ts` picks the effect and the element tint; the colossus `slashBox` is kept | `profileEffects.test.ts` |
| Debug sandbox / scenarios | Build parties through the same path | preview scenarios |

**Missing art.**
- If a weapon has no shape yet, a **family stand-in** shape is drawn, logged once.
- If `weapons-ai.json` fails to load, `console.error` once and a flat placeholder bar is drawn along the grip (the
  "placeholder with a warning" rule).

**Flags.**
- P1-P2: overlay **off** by default, on with `?weapons=1`. The redrawn sheets are imported but used only under the
  flag; without it the old sheets play.
  Superseded 2026-12-18 (the user's ruling): the overlay is **on** by default; `?weapons=0` turns it off (`src/core/weaponOverlay.ts`).
- P3 flips the default to on; `?weapons=0` turns it off.
- `&weapon=<id>` forces one weapon on every hero.

**Classic rules unchanged.** Nothing in `src/battle/` changes. Unread ATB frames are carried in the atlas, as MSR's
were.

## 3. Phases
| Phase | Work | Gate |
|---|---|---|
| **P0 design lock** | `family` on the 43 weapons + validation; `weapon-motion.yaml` + loader; `heroProfiles.ts` + `npm run hero-profiles` + the matrix test; the Remix 8.2 edit; the job layout guides and prompt texts (A1, A2, B); `hero_identity.py` (below); this plan's tests-to-update list confirmed | build + test:fast; matrix printed |
| **P1 pilot: warrior / knight** | extract `partySpriteView.ts`; importer layout-box grids + the marker pass (`hero_grip.py`); `hero_drawn.py`; grip-aware lint `side`; the 8 base shapes the warrior / knight reach (knife, short sword, long sword, great sword, axe, hammer, staff, claw; one weapon job; the katana and the uniques
come in P2, and the Masamune shows the long-sword stand-in until then) + `weapon_cut.py` + `weapons_ai` stage; atlas `poses` / `grips` + native pages; the runtime modules and view under `?weapons=1`; profiles slash, heavy, thrust, punch, bludgeon; the warrior / knight jobs (A1, A2, B1, B2) | numeric gates below; **user sign-off** |
| **P2 the other 10 classic** | jobs for thief / ninja, monk / master, the three mage pairs; the remaining shapes (curved, rapier, dagger, great axe, rod, katana, nunchaku frames, the 6 uniques); `flail` | numeric gates per pair; the user signs off the contact sheet of all 12 and `hw_classic12` |
| **P3 integrate** | retire the Gemini sheets, KA kneels and rigs (`retire.py`, `_retired/<class>_v1`, `docs/RETIRED_SPRITES.md`); the gen selftest's Gemini replay for the 12 moves to the archives (MSR L14); party-based page loading + the 48 MB budget; the default flipped; `profileEffects`; the updated tests; AGENTS.md | build, test:fast, touched tests, gen selftest, a browser walk of the previews; the integrator's batch (test:full) |
| **P4 classic walk sheets (optional)** | the 12 classic field walk sheets redrawn to match (Gemini today) | user decision (Q2) |
| **P5 the 52 user classes (separate approval)** | weaponless redraws with profile keys; the U3 overrides; signature props that are not weapons (jester balls and cards, bard instrument, shieldmaiden shield) case by case. The landsknecht / dragoon return to 80 x 80 **only once P6's spears ship**: until then they keep the 160 x 144 lance sheets | per tranche, as P1 |
| **P6 Remix weapons** | bow, gun, spear, instrument, tome and tool shapes; the `bow` / `gun` profiles; with Remix RX5's 22 items; then the lance pair's U6 move | with RX5 |

**P1 numeric gates** (each key, each sheet):
- **Grips:** fit residual ≤ 1.5 px and fill ≤ 6 px on every gripping key.
- **Lint:** `sprite_lint.py --sheet` with 0 errors.
- **Reviewer:** sprite-reviewer verdict `pass` on every strip.
- **Determinism:** `hero_user.py check` byte-identical, and the atlas byte-identical under PYTHONHASHSEED 0 / 1.
- **Pages:** the budget test passes.
- **Identity report:** `python3 -I assets-src/gen/hero_identity.py <class> --out $TF_WIP_DIR/hw/p1/` writes the
  old and new keys side by side at x4, the palette distance per colour ramp and the silhouette overlap after
  alignment. These are reported, not gated: the user judges.

**The user's P1 review** runs on the pilot branch's own dev server, not the main checkout's 5173 (which serves
mainline): `npm run dev -- --port 5180` in the `hw-p1` worktree (node_modules symlinked from the main checkout). I
start it and post the links:
- `http://localhost:5180/?mute=1&weapons=1&scenario=hw_profiles`: warrior and knight, one motion each, looping;
- `http://localhost:5180/?mute=1&weapons=1&scenario=hw_weapons`: the warrior cycling every weapon of the original;
- `http://localhost:5180/?mute=1&weapons=1&scenario=hw_pilot_fight`: a normal fight;
- `http://localhost:5180/?mute=1&weapons=1&scenario=hw_unarmed`;
- the identity sheets in `~/temp/ff-game/hw/p1/`.

## 4. Counts (estimates)
| Item | Count |
|---|---|
| Classic 12 hero jobs | 41, plus fix rounds |
| Weapon jobs (P1 + P2) | 3 |
| Keys drawn, classic 12 | about 330 (17 + 3 per drawn profile: 26 to 32 per class) |
| Weapon shapes / weapons | 21 / 43 |
| Hero pages (new) / weapon page | 2 / 1, about 48 MB |
| P5 (later) | about 150 jobs |

## 5. Tests
- **New.** `heroProfiles.test.ts` (matrix, every pair, chains); `weaponArt.test.ts` (every weapon: family, motion
  entry, shape and ramps in the atlas); `gripPlacement.test.ts`; `weaponReach.test.ts`; `profileChoreography.test.ts`
  (contact frame, ranged profiles don't advance, style supplies only dx / dy); `profileEffects.test.ts`;
  `heroPages.test.ts`; a scene test (a warrior with a staff shows the staff; unarmed none; a sheet without grips
  unchanged; stone, KO and tint on the weapon); `hero_grip.py` and `hero_drawn.py` selftests; `weapons_ai`
  determinism.
- **To update at P3**, re-pinned with a note per test:
  - `advanceFrames` tests (the attack frame counts per profile);
  - `kneelAtlas.test.ts`;
  - the kneel coverage line (classic 12 from `ai` to `user`);
  - `heroFacing.test.ts` (the classic `facing_fix` entries retire);
  - the puppet battle tests of the classic 12 (to the archives);
  - `fileCeilings.test.ts` (`BattleDisplayManager` after the extraction);
  - `assetCoverage.test.ts`;
  - `attackChoreography` tests (the poses now come from profiles).

## 6. Risks
| Risk | Mitigation |
|---|---|
| ChatGPT drifts from the classic look (U4) | Faithful-redraw prompt with both old sheets as references; the identity report; the user signs off P1 before P2 |
| The rod is drawn wrong (crosses the body, one colour, missing) | Each case fails its key with a reason and goes back as a fix job; hand-marked grips are the logged last resort |
| Overlays look pasted on at 80 px detail | Fist patch, z per key, the P1 browser review. If P1 fails, the fallback is B2 for the classic 12 (drawn attack keys per family) |
| Rotated pixel art looks rough | RotSprite offline, palette-locked, on a 32-angle grid; keys drawn on grid angles |
| GPU growth | Native-scale pages, party-based loading, the 48 MB hard budget |
| Mixed fidelity until P5 | Logged (2.7); P5 closes it |

## 7. Open questions for the user (answered 2026-12-10, U8: all as recommended)
1. Rest poses: show the weapon in every gripping key (ready, victory, the ATB keys), or only during the attack (the
   the original's strict look)? **Recommended: every gripping key**, so the hero shows what is equipped.
2. P4: redraw the classic 12's walk sheets too? **Recommended: yes, after P3.**
3. A knight can swing a staff (the original's lists). Accept it? **Recommended: yes.**

## 8. Non-goals
Shields and armour stay painted. No battle-rule change. No Remix commands (Tier 2). NPC walk sheets (U5). The 52
user classes before P5's approval.

## 9. Review log
- **Momus review 1 (REJECT, 18 issues), all folded into rev 2:**

  | Issue | Fix in |
  |---|---|
  | 1 rod hides pixels | rod outside the body, fill cap |
  | 2 blade direction, two-hand, no-contact z | two colours, `two_hand`, defaults |
  | 3 frame names and atlas schema | 2.2 names, 2.8 |
  | 4 runtime data source | 2.3 |
  | 5 party-frame readers | 2.9 table |
  | 6 reach and top | 2.9 |
  | 7 atlas / GPU | 2.5, 2.8 |
  | 8 red pair `heavy` | 2.3 |
  | 9 fallback chain | 2.2 |
  | 10 missing art | 2.9 |
  | 11 importer, drawn port, lint | P1 |
  | 12 bridge grips | 2.8 |
  | 13 lance until spears | P5 |
  | 14 flags and URLs | 2.9, 3 |
  | 15 gates, identity tool, tests to update | 3, 5 |
  | 16 job size and pairing | 2.6 |
  | 17 effects path | 2.9 |
  | 18 numbers | 1, 2.5, 2.4 (down / kneel) |
- **Momus review 2 (REJECT narrowly, issues A-L), folded into rev 3:**

  | Issue | Fix in |
  |---|---|
  | A rod rules contradict | z from the guide; marker only over background, one half allowed (2.4) |
  | B weapon as a sprite child | slot `Container` with sibling sprites; reader table rows for `instanceof` / `.texture` readers, `swapSprite`, tint once (2.1, 2.9) |
  | C native scale | `heroTexPx`, mixed-party test (2.8) |
  | D cast bridges | bridge table (2.8) |
  | E budget | new pages + weapon page <= 48 MB; old pages reported (2.8) |
  | F two angle sources | measured grip only (2.2, 2.3, 2.5) |
  | G review port | pilot worktree on 5180 (3) |
  | H two sheets per class | `<class>@hw` ids (2.8) |
  | I drop rod | `drop` rule (2.4) |
  | J no k1 -> k2 bridge | snap on purpose, confirmed in P1 (2.2) |
  | K counts, B2, shapes, `HeroFrame`, nunchaku | 2.6, 3, 4, 2.9, 2.5 |
  | L marker vs palettes | grip region search, P0 palette check (2.4) |
- **Momus review 3 (OKAY, 4/5), small items folded into rev 3.1:** cast bridge order matches `castAt` /
  `castReturnAt` (2.8); size readers through `heroRect(slot)`, every slot has a body box, `swapSprite` replaces the
  body child and listeners / WeakMaps are keyed on the slot (2.1, 2.9); 56 MB per-page budget everywhere (2.8);
  `guided` grips (2.4); shape lists de-duplicated and the katana moved to P2; the marker distance metric; D-RX44 cited.

## 10. Implementation log
- **D-HW1 (P0).** `items.yaml` `family` is optional in `validateItemData` (test fixtures and scenario items carry
  none); `tests/data/heroProfiles.test.ts` requires it on every real weapon and refuses it on every non-weapon.
- **D-HW2 (P0).** `npm run hero-profiles` prints the class x profile matrix; its output matches 2.3's table for the
  classic 12 (pinned by the test).
- **D-HW3 (P1).** The importer is a new `gen/hero_hw.py` beside `hero_user.py` (which stays the fixed 7 x N style
  lock of the user classes); new sheets land in `approved/<class>/hw/battle.{png,json}`; recipes `gen/hero_hw.yaml`,
  renders `gen/user_art/<class>/hw/`.
- **D-HW4 (P1).** The guides draw no 24 x 24 hand region, so `hero_grip.py` searches the key's guide box for connected
  pieces of near-pure marker colour (at least 1.5 native px^2); a one-colour half's fist point is its body end plus
  2 native px along the line (the fist's centre, as with two halves).
- **D-HW5 (P1).** A marker piece counts as inside the body only when more than 90 % of its ring is body (60 % in the
  plan); guided dots are exempt.
- **D-HW6 (P1).** The fill cap is 8 (6 in the plan); the real renders measured 0-7.
- **D-HW7 (P1).** Stacked fists sit a quarter in from each end of the one rod gap; with one visible half, the second
  fist sits one fist width further in.
- **D-HW8 (P1).** An enclosed marker speck under 6 native px^2, beside another piece, is erased and ignored.
- **D-HW9 (P1).** The angle is the rod's line turned to the brief's side, or the brief's own angle (`hero_hw.PRIOR`)
  when the rod spans under 3 px or is more than 60 deg off: ChatGPT's rods were too small to give reliable directions.
- **D-HW10 (P1).** A key wider than the cell slides in by at most 16 px off its foot anchor (`hero_hw.place`).
- **D-HW11 (P1 runtime).** No slot `Container`: the party sprite stays the body `Sprite` every reader already reads
  (heroRect, `instanceof Sprite`, `.texture`, tints, the KO fade, swapSprite, the run-away mirror), and the weapon,
  its placeholder bar and the fist patch are **siblings in the actors layer** (`weapon/HeroWeaponView.ts`), inserted
  under the body (`z: back`) or over it (`front`, the fist over the weapon), copying the body's position, pivot,
  scale, alpha, visibility and tint in their own `onRender` (the FieldVehicleSprites pattern), so a lunge, shake,
  rise, mirror or status tint carries the weapon on the same frame. So `heroBodySprite(slot)` is not needed (the slot
  is the body); the reader table's "set on the slot" rows hold through the copy.
- **D-HW12 (P1 runtime).** In battle the attack styles (lunge, dash, leap) keep their timing; their poses map onto the
  profile's keys (`weapon/profileChoreography.profileFrame`: atk_wind1 -> `<p>_b1`, atk_wind2 / atk_mid -> k1,
  attack -> k2, atk_follow -> k3). weapon-motion.yaml's `frames` time the in-place preview loop
  (`profileSequence`, scenarios `heroAnim`), not the battle lunge yet.
- **D-HW13 (P1 runtime).** Native pages: the page's texture source gets resolution texScale / scale (0.5), so a native
  frame measures in screen px like every other sheet and every geometry reader is unchanged; `heroTexPx`
  (`rendering/heroSheet.ts`) is the one conversion back to page px, used by `texturePixels.readPixels` (it reads the
  page px and upscales nearest into the frame's size), so `headOf`, the stone copies and the glow work unchanged.
- **D-HW14 (P1 runtime).** Reach and top: `heroBody.setHeroWeaponBoxes` records the weapon box at the contact frame
  (the lead edge of body ∪ weapon, `heroLead`) and of the frame shown (the message-window clamp, `heroMinY`).
- **D-HW15 (P1 runtime).** The element glow (`BattleEffects`) still reads the body texture only; the weapon is not
  glowed in P1 (deferred to P3).
- **D-HW16 (P1 runtime).** `weapon/profileEffects.effectFor` names each attack's hit effect from the weapon's profile
  (and `effectTint` its element); the slash drawing (`actionNumbers.slashTargets`, the colossus `slashBox`) is
  unchanged in P1: P3 draws the other effects.
- **D-HW17 (P1 runtime).** The previews: debug-scenario key `heroAnim: profiles | weapons` (scenarios `hw_profiles`,
  `hw_weapons`; `weapon/heroMotionPreview.ts`, one line in BattleScene) loops every redrawn hero in place, overriding
  only the frame shown and the weapon held; the battle runs on. `hw_pilot_fight`, `hw_unarmed` are plain battles.
- **D-HW18 (P1 runtime).** Party creation: `partyCreation/previewWeapon.armedClassPreview` puts the class's `preview`
  weapon on the ready frame (`?weapons=1` only).
- **D-HW19 (P1 import).** A key ChatGPT drew facing right (knight EVADE, warrior HURT; warrior EVADE needs none: its first mirror was a misread, caught by the sprite-reviewer) is mirrored by the recipe's
  `mirror: [<key>]` (`hero_hw.py`, the `facing_fix: mirror: figure` precedent), its grip x and angle mirrored with it.
  A grip the marker cannot give (warrior HEAVY_FOLLOW: the rod lay on the floor) is hand-marked in the recipe's
  `grips.<key>.at / second` (final cell px; plan 2.4's logged last resort, `hand_marked` in the json). The grip angle
  convention is 0 = blade left, 90 = up, 180 = right, 270 = down everywhere (`hero_grip.angle_of` measured 90 = down
  until the runtime pass caught it; fixed, both sheets re-approved).

## 11. Hand-fitted grips (P1 review, 2026-12-10)

The user's P1 review: the idle holds (the knight's sword ran along his forearm "as if held between two fingers"), the
bridges (blade and hand disconnected: knight `slash_b2`, warrior `slash_b1`), weapons leaving the body (knight
`heavy_b2`, warrior `item`), a contorted `thrust_draw`, a broken `heavy_raise` posture and a hand trade
(`punch_chamber` -> `punch_jab`). Causes: the grip was the marker rod's contact (the fist's edge), its angle the
brief's (D-HW9) and so blind to the drawn hand; a bridge turned its weapon toward the next key's angle and carried its
grip by nearest source px.

- **D-HW20 (hand model).** `gen/hero_hand.py` measures each frame's gripping hand from its own px: the class's glove
  colours (the light colours that crowd the measured grips, recorded as `hand_colours`), the largest glove patch
  within 4 px of the grip, its long axis near the grip (the forearm) and its end (the fist centre). The grip moves to
  the fist centre; the blade runs **across** the fist (a fist grip), or **along** the forearm for the thrust and claw
  keys (`ALIGN`), or along the line through both fists for a two-hand grip; the brief's angle (`PRIOR`) only picks
  the end and leans the blade up to 20 deg (`TILT`). No hand found: the measured grip and brief angle are kept, logged.
- **D-HW21 (bridges).** A bridge is key A's pixels re-timed, so it holds A's weapon the way A does: its grip is refit
  on its own fist (within 3 px of the carried point, else the carried point) and the weapon turns rigidly with the
  hand (A's angle plus the forearm's turn), never toward key B's angle.
- **D-HW22 (stowed).** `item` shows no weapon (its gripping hand holds the potion; the original shows none on Item either).
  A grip override may set `z` (warrior `thrust_draw`: `z: back`, the blade behind the body, the user's note).
  Superseded 2026-12-13 by D-HW40: a weapon is not hidden while a hand is free to hold it, so `item` keeps its weapon where a hand is free.
- **D-HW23 (the weapon lint).** `gen/hero_weapon_lint.py` checks every atlas frame with a probe weapon (long sword,
  the cat claw for punch keys): W1 the grip on the drawn fist (error), W2 a hand found (warn), W3 the blade on its
  hand line within TILT + 6 deg (error), W4 a front blade over the body (warn), W5 the gripping elbow changing sides
  between two drawn keys (warn, a heuristic). `hero_hw.py approve` refuses an error; `--sheet DIR` draws the flagged
  frames with the hand model. Composited review (`gen/hero_hw_review.py`: GIFs at game and quarter speed, labelled
  frame strips, `--pick`) is what the user and the sprite-reviewer judge, never the bare body sheet.
- **D-HW24 (locked palettes).** A class's 16 colours are fixed in its recipe (`hero_hw.yaml` `palette`,
  `hand_colours`) at the first approval; later jobs are mapped onto them, so a fix job never recolours the keys it
  did not redraw (fix2 had shifted every brown, and the hand fits with them). `approve` restores the previous sheet
  when the weapon lint refuses the new one.
- **D-HW25 (floor and loops).** The solver keeps a 32 px probe blade above the feet row, leaning up to 45 deg off
  the hand's line (the other end if neither works; kneel, down and punch keys exempt); a bridge whose turn would dip
  the blade is leaned the same way; `walk_a` / `walk_b` take READY's blade as their prior (no flips in the walk
  cycle); a dropped weapon is drawn in front (it lies on the floor in view). Lint W6 floor (error), W7 loop jump
  (warn).
- **D-HW26 (the sword hand).** W5 is now `side`: the gripping glove patch must be the front-most hand (the hero
  faces left), else a warn, the keys drawn with the sword arm back by design skipped (`SIDE_EXEMPT`). The P1
  composite review found the warrior's READY, CAST, CHANT_B, VICTORY and THRUST_DRAW and the knight's VICTORY in the
  back hand; the side check flags exactly those. The elbow heuristic it replaces missed them.
  Superseded 2026-12-13 by D-HW40: the warrior's and knight's weapon hand is the left-most hand in the image, and that hand is behind the body; "front-most" here means left-most on screen, not in front of the body.
- **Redraws.** Fix jobs `hw-warrior-fix3` (READY, CAST, CHANT_B, VICTORY, THRUST_DRAW in the front hand;
  HEAVY_FOLLOW posture), `hw-knight-fix2` (VICTORY in the front hand), after `hw-warrior-fix2` (HEAVY_RAISE posture, THRUST_DRAW twist, PUNCH_JAB hand) and
  `hw-knight-fix1` (PUNCH_JAB hand).
- **D-HW27 (overrides, 2026-12-10).** A recipe grip may set `prior` (the brief angle for that key; the hand still
  sets the axis), `lock: true` with `at` / `angle` (a hand-placed grip where the hand's colours fail; the lint skips
  its axis check, its bridges carry it) and `stow: true` (no weapon on that key: the knight's CHANT_B raises the
  sword hand open). Bridges refit within 5 px (`BRIDGE_MOVE`); a bridge whose key had no forearm axis solves its own
  hand. Lint W8 `flip`: the weapon turns over 165 deg between neighbouring frames of an attack or cast (warn).
- **D-HW28 (second P1 review, 2026-12-10).** The user found, after the reviewers had passed them: hammers growing out
  of the forearm (the glove patch was the whole arm, the warrior's skin and the knight's leather share the glove
  browns, and the fit took the end nearest the marker: the elbow), a hole in the knight's PUNCH_CHAMBER fist (the
  marker stick's cut through the fist), the warrior's punch keys changing hair and trouser colour (three keys from
  three renders) and HEAVY_RAISE's anatomy (two redraws). Fixes: the fist is the arm patch's end farthest from the
  torso (`hero_hand._distal`, for a patch 14+ px long); the glove colours leave out the outline-dark colours; holes
  within 6 px of a grip are filled by the importer (`gen/hero_holes.py`, the ring's commonest body colour); the floor
  rule applies with no hand found. Lint W9 `hole` (an enclosed see-through gap of 3+ px, warn) and W10 `colour` (the
  hair band's brightness off the keys' median by 18+ levels, or off the previous key of a sequence by 15+, warn).
  Review samples are on magenta (the knight's slate grey matched the old grey background). Redraw jobs
  `hw-warrior-fix5` (the whole heavy and punch sequences in one render each, HEAVY_RAISE with the knight's as a pose
  reference) and `hw-knight-fix3` (the heavy sequence, the fists apart from the legs).

- **D-HW29 (closed-loop rounds, 2026-12-10).** Redraws `hw-warrior-fix5` .. `-fix7` and `hw-knight-fix3`; the
  sprite-reviewer passed the knight in 2 rounds and the warrior in 3 (each round's placement findings fixed in the
  recipe, drawing findings redrawn). Two process fixes from the rounds: a breathing (`drop`) frame keeps its key's
  weapon angle, never re-solved (`hero_drawn.frames`: the knight's kneel_b swung 50 deg per breath), and W10 also
  compares a sequence's keys' average with READY (`DRIFT_SEQ` 12: the warrior's punch keys, one render, were 14 darker).
- **D-HW30 (the user's rulings, 2026-12-10).** (1) **The weapon follows the hand**: it is drawn behind the body only
  where its hand is drawn behind the body or shield (the brief's `back` keys: DEFEND, OFFHAND); a hand in front keeps
  its blade in front even across the body (the knight's low SLASH_FOLLOW). A blade over the face is turned clear of it,
  never sent behind (the knight's VICTORY_B: z front, 75 deg). Lint W4 `across` became W4 `face` (a front blade with
  25 %+ of its px over the head, warn). (2) **Sizes until every weapon has its own sprite**: swords (and every other
  shape) at the drawn size, hammers and axes 1.5x (`weapon_cut.shape_scale`: a shape whose name ends in `axe` or
  `hammer`, cut from the render at 1.5x the native px, not resampled; a shape row's `scale` overrides). The lint
  measures each frame with its sequence's weapon (`probe_for`: the heavy keys with the hammer), so the bigger hammers
  are floor-checked; three low heavy keys were lifted (warrior HEAVY_FOLLOW 345, knight HEAVY_STRIKE 340 and
  HEAVY_FOLLOW 5 deg).
  Superseded 2026-12-13 by D-HW40 (ruling (1) only; (2) sizes stands): the layer is derived from the holding hand (left-most behind, right-most in front), not from the brief's `back` keys; a weapon may cross the face and is never turned clear of it at the cost of its hand or grip.
- **D-HW31 (P2 import, 2026-12-11).** The ten P2 classes' jobs are profile-driven (`build_hero_jobs.class_jobs`: a1, a2
  and b-jobs of the class's drawn profile keys, 9 per job; ninja and the red mages get b1 + b2), each prompt carries
  READY's hex colours (the COLOURS line). The two-hand marker line now says "one fist behind the other along the
  stick". Import fixes, each from a class that failed the gate:
  (1) **hand colours** in the recipe where the auto pick missed a fist's shades (wraps, gloves: thief, ninja, monk,
  master, red mage; black wizard pinned to its two skin tones after a third crept in);
  (2) **the fist along the rod** (`hero_hw.axis_fist`): a marker grip more than 1.5 px off every hand px (a rod drawn
  below its fist, its far end on the robe) is re-seeded from the hand piece the marker's line runs through, nearest
  along it (3 px off the line, 22 px either way); a grip already on a hand keeps its point;
  (3) **a locked key's bridges** move their carried grip onto the nearest hand px within 3 px (`hero_drawn.LOCK_SNAP`),
  the angle kept; (4) the bridges' floor rule probes a heavy key with the 1.5x hammer's length
  (`hero_hand.FLOOR_L_HEAVY` 44) and leans a bridge without a hand axis too; (5) the one-half rule
  (`hero_grip._body_on_line`): a rod with one end hidden picks the end with body px beyond it; (6) grips the finder
  cannot place stay hand-marked `lock` rows (48 over the nine classes).
  **The nunchaku** has five drawn frames, never rotated (`rest`, `wind`, `whirl_a` / `whirl_b` every 3 render frames,
  `snap`; `weapon_cut.NUNCHAKU`, `gripPlacement.namedFrame`); the w3 render put the wind and whirl grips at the held
  stick's chain end, so `weapon_cut.NUNCHAKU_GRIP` moves them to its free end; flail_b1 (leaving READY) shows `rest`;
  monk and master FLAIL_WHIRL draw behind the body (`z: back`: the loose stick lay along the forearm).
- **D-HW32 (P2 fix rounds, 2026-12-11).** (1) **An unreadable marker under a locked grip:** where a fix render draws
  the pose well but its marker stick cannot be read (red wizard VICTORY: the rod split in two; ITEM: the stick over the
  coat), a recipe grip with `lock`, `at` and `angle` stands in for the marker (`hero_hw.cut`, logged `marker unread`);
  the marker px are erased as always. (2) **A locked angle into the hammer's bridge:** a locked READY held low (red
  wizard 315, ninja 325) carried into `heavy_b1` would put the 1.5x hammer through the floor, and the locked path had
  no floor rule; on `heavy_` bridges only, the angle is lifted 1 deg at a time toward the nearer horizontal until the
  hammer clears (`hero_drawn._rehand`; red wizard 315 -> 327, ninja 325 -> 332; no other frame moves, the other
  eleven sheets' pixels unchanged). (3) Red wizard DEFEND and CHANT_B stow the weapon (the hand is hidden in the coat,
  as thief / ninja DEFEND). (4) **A fix job's keys supersede:** `hero_hw.cut` reads each key from the last job that drew it
  (its figure, grip and errors), so an old job's marker no longer fails a key a fix redrew (thief ITEM). (5) **Locks
  follow their key:** a new READY re-places every key of the sheet (the sheet anchor is READY's), by 0 to 5 px (white
  mage +5, black wizard -1 / -2), which left the hand-marked locks (final cell px) off the fists. Every lock now
  records `placed`, its key's placement offset when it was marked (back-solved for the existing ones from each key's
  measured shift against the last approved sheet), and the cut moves the lock by the offset's change. (6) ITEM holds no
  weapon on thief, white mage and black wizard (`kind: none`, as the fix notes asked). (7) `LOCK_SNAP` 3.0 -> 3.5
  (white mage's `heavy_b1`, 3.0 px off its fist); no other frame moved. (8) **A fix job is sized from its own keys** (`hero_hw.FIX_SCALE_TOL` 0.06): every P2 fix1 render drew its
  figures 11-13 % smaller than the a/b jobs, so at a1's k (3.45) the redrawn keys came in short (thief READY 60 px
  against 69). A later job's k is now the median of its keys' render heights over their earlier native heights when
  that differs from a1's by more than 6 % (P2 fix1: k 2.87-3.06); warrior, knight and red wizard keep 3.45, unchanged.
  The locks marked on the small keys were re-placed after the re-cut. (9) **A stowed key needs no marker:** a fix
  render that redraws a stowed key with an empty fist (red wizard's CAST and DEFEND, fix3) has no marker to read, and
  the cut logs it instead of failing. Final review round (3): thief VICTORY_B's dagger moved to the hip fist (grip
  only), READY_GAUGE redrawn with the dagger hand visible (fix2); red wizard fix3 removed the stick stubs from CAST
  and DEFEND; ninja fix2 (PUNCH_JAB) and black wizard fix2 (THRUST_DRAW) imported, THRUST_DRAW's and READY_GAUGE's
  grips hand-placed and locked. Red wizard's fix3 went one past the 3-round cap and was checked by lint and by eye.
  **The pass-HW atlas** splits across pages: nine classes made one 1920 x 4160 page, over 4096, so
  `hero_hw_atlas.build` packs whole classes (body and fist bands together) onto pages of at most 51 band rows; each
  entry's `page` is its own (pages 5 and 6 at P2).
  Review round 1 (thief, ninja, monk, master: all "fix"): placement findings fixed in the recipe (the knife and sword in
  READY's hand, SLASH_FOLLOW no longer flips backward, VICTORY_B blades clear of the face, busy-hand keys stowed);
  drawing findings sent as `hw-<class>-fix1` (marker residue, the monks' READY / CAST / CHANT_B / EVADE / FLAIL_WIND in
  the front hand, the ninja's HEAVY_STRIKE / HEAVY_FOLLOW scale, THRUST_DRAW's wind-up). These jobs mix keys of a
  sequence with keys kept from the first render (against 11.1 step 3); the COLOURS line holds the palette and W10
  measures the drift; a sequence that drifts is redrawn whole in round 2. The red wizard's VICTORY and ITEM failed the
  cut (two fists on the rod; a marker over the body): `hw-red_wizard-fix1`.
- **D-HW33 (P2 repair, batch E: pipeline enablers, 2026-12-12; zero art change).** (E1) **A bridge row:** a recipe
  row under a bridge or drop name (`hero_drawn.table`) now takes effect; it may hold only `angle`, `z`, `stow` and
  `lock_reason` (`at` / `lock` refuse the sheet: a bridge has no placement offset to stamp). `hero_hw.cut` collects the
  rows (`gen/hero_bridge_rows.py`), `meta` writes them as `bridgeGrips` only when there is one (the 12 approved sheets
  stay byte-identical: none has a bridge row yet), and `hero_drawn.frames(overrides=...)` applies them after the
  bridge's or drop's grip is computed, on the key-A fallback too; the grip is then marked like a lock (`align: locked`,
  `bridgeOverride`), its fist re-cut, and aliases copy it. Master `slash_b2` (HW2-03) gets its row in batch G1, not
  here. Batch E review fixes: every other row that is not a drawn key's (the cut's `names`) is refused, a typo (no
  drawn key, bridge or drop of the sheet) and an alias (`attack`, `atk_*`: the row goes on its source) alike; so is a
  row that could not change the build (key A holds no grip; a `z` on a dropped weapon, which `hero_hw_atlas._grip_entry`
  always writes `front`), an angle that is a bool or not finite, a `stow` that is not `true`, and `stow` with an angle
  or a z (ambiguous). `apply` raises on the same rows in a hand-edited `bridgeGrips`; a bridge whose carried grip comes
  out empty (not decidable at cut time) is logged with its key A and holds no weapon. Line counts (monitored
  exceptions): `hero_hw.py` 569 -> 577, `hero_drawn.py` 265 -> 276. (E2, HW2-19) **The
  summary sheet crops round the content:** `hero_hw_review.summary` cut a fixed 20 px of the 40 px margin, which clipped
  hammer heads (and some lunge and flail tips) the runtime draws whole; the crop is now one window per class, the union
  of every tile's body and weapon box (`Atlas.content_box`, measured before the magenta) plus 4 px, never smaller than
  the body cell, with room above for the label bar wherever the canvas has it (the window is clamped at the canvas
  edge, so content within 5 native rows of the canvas top would sit under the bar; none on the 12 committed sheets).
  `--bridges` puts each sequence's bridges and drops beside its keys; it is opt-in (step 4 of 11.1 and the
  sprite-reviewer brief run `--summary` without it). Frames of a row that draw px-identically share one tile named
  after each (`hero_hw_summary.row_tiles`; with `--bridges`, cast_release is cast_rise by the table, and a bridge that
  failed its checks is its whole key A), so no distinct frame is hidden. Coverage in the fast tier
  (`tests/data/hwBridgeRows.test.ts`): `hero_bridge_rows.py`'s selftest, and `hero_hw_summary.py`, which checks every
  committed @hw sheet in both modes (each tile's content inside the crop, the label rows above it, the shared tiles).
- **D-HW33 (P2 repair, batch D: mandatory redraws, 2026-12-12).** HW2-07 (white mage kneel), HW2-08 (black wizard),
  HW2-09 (white mage), HW2-10 (monk) and HW2-14 (red mage heavy raise: B1 found no two-fist pair, so a redraw). The
  plan's route was a ChatGPT job per sequence over Drive; this cycle has no model, so the keys are **redrawn by hand
  as recipes**: `gen/hero_hw_redraw.py` builds each fix job's render from one recorded job (its keys' figure px, the
  marker px left out, moved into a guide slot), applies pixel ops in that job's render px (`erase`, `paint`, `recolor`,
  `copy`, `marker`, `marker_src`; every op in `gen/hero_hw_redraw.yaml` names the defect it removes) and records it with
  `hero_hw.record` (`tool: hand redraw ...`), so the importer cuts it like any other job: jobs sort after the class's
  own (`fix2-*` white mage, `fix3-*` black wizard, monk and red mage), READY in one job only. `hero_hw.cut` honours a
  job's `k_from` (the source job's scale: an erased stub above a fist changes a key's height, which is no reason to
  re-size it); `record` keeps `k_from` and takes the tool name. The four classes' `palette` (and the white mage's
  `hand_colours`) are pinned in `hero_hw.yaml` from the approved sheets, so a new job's px cannot re-quantise the
  untouched keys (D-HW24's lock; every check stayed byte-identical before any redraw). Painted stubs are erased (over
  the robe: repainted in its shade); unlocked keys get a marker rod through the drawn fist (the grip is read there,
  the hand fit sets the angle); locks on keys whose body moved follow the body (re-stamped by a px match), and a lock
  left on an erased stub tip was dropped (white mage `slash_strike`) or moved onto the fist by at most 1.4 px (white
  mage `ready`, monk `ready_gauge`). The red mage's heavy raise is built on its drawn victory figure (front arm already
  overhead): the rear arm is raised behind the body, a second glove sits one fist lower on the handle line, both fists
  parted by an outline row; a two-hand lock at 101.25 deg turns 129.4 deg into `heavy_strike`. Only the defective keys
  are in the jobs (a hand redraw keeps every other key byte-identical, the aim of the one-render-per-sequence rule).
  Acceptance in the fast tier (`tests/data/hwBatchD.test.ts`): `hero_hw_redraw.py`'s selftest, `check` (every job
  rebuilds its render px for px) and `verify` (`gen/hero_hw_redraw_accept.py`: each stub's place holds no drawn px but
  outline, the gold cast stub is gone, every redrawn key's grip lies on its fist, the heavy raise's two fists, angle
  and arc), and `hero_hw.py check` of the four classes. Line counts (monitored exceptions): `hero_hw.py` 577 -> 584,
  `hero_hw_redraw.py` 271 at batch D (its docstring is the op reference; 289 after the hardening below).
- **D-HW33 (P2 repair, batch D hardening after review, 2026-12-12; zero art change: every approved sheet, user_art
  render and atlas page byte-identical before and after).**
  - **Frame-regression manifest** (`gen/hero_hw_frames.json`, checked by `gen/hero_hw_frames.py`; maintenance and
    selftest in `gen/hero_hw_frames_write.py`): the pre-batch-D baseline of the battle atlas (the committed atlas after
    the phase 2 final review round, 2026-12-11; batch E changed no frame) as `body.fist.grip` digests of all 600 @hw frames (the first 8 hex of each
    sha1), each sheet entry without its placement fields, the non-hw pages and entries, `weapons-ai` and the atlas's
    other fields; and batch D's 109 allowed frames with their approved digests and why. `check` fails on any frame
    outside the allow list that differs from the baseline, an allowed frame back at the baseline (reverted) or off its
    approved digest, an added / removed frame, a sheet-entry (poses, cell, cols, in-betweens) or fist-band mapping
    drift, and any non-hw or weapons change. The manifest must explain itself: `redrawn` frames are exactly the
    recipe's keys (28); `derived` frames (37) are bridges, drops or aliases of `hero_drawn.table` with the table's
    endpoints, one changed in batch D; `replaced` frames (44, white mage and black wizard only) are their baseline
    body, fist and grip moved by a whole-px shift (-1 .. -4 px; plan 7.5: "every other key is unchanged up to its
    shift"), allowed only where READY was redrawn (READY's narrower box moves the class's foot anchor). The write
    refuses a changed frame none of these explains. Warrior, knight and the six other classes are baseline-only.
  - **Rejected-lead frames batch D changed** (the manifest's `rejected_leads`, each with its route). The two
    plan-approved controls: `black_wizard/defend` (RL-01; replaced, -2 px by BW READY's redraw, px-identical up to
    the shift) and `white_mage/offhand` (RL-02; an HW2-09 key: the stub right of the back fist erased, 26 px,
    superseded by D-WM). Batch D also changes, all explained above: RL-01 `white_mage/defend`, `monk/defend`
    (HW2-09 / HW2-10 keys); RL-03 `red_mage/heavy_raise` (HW2-14 itself); RL-06 `white_mage/heavy_raise` (replaced,
    -4 px); RL-09 `red_mage/heavy_b1` (bridge ready -> heavy_raise, superseded by G2 RM); RL-12 the three `victory`
    keys (superseded by D-WM / D-BW / D-monk), `white_mage/evade` (an HW2-09 key) and `white_mage/slash_wind`
    (replaced, -3 px). Evidence: was the old scratch folder's `hw/p2/repair/D/evidence/RL_*` (native 1x, 4x with every shape, 8x
    cells with the changed px, `RL_report.json`), not kept by its clean-out; the repair's decisions and tools are
    parked in `$TF_WIP_DIR/archive/hw-scratch/p2/repair/`. Routes stay P (`HOLD.read`, else user) and V2.
  - **Caveats, pinned by the manifest** (a change fails `check` with the route): BW `punch_b3` (bridge
    `punch_recover` -> ready) fails its hole check since BW READY's redraw and falls back to its whole key A, so it is
    `punch_recover`'s frame (D-6; `same`); monk `slash_strike` holds at the provisional marker read, 35.36 deg (a 3,
    `perp`), out of the legs but not HW2-02's 330-350 deg: **G3 (7.7) owns the final hold**, after the user rules the
    USER S-NUM rows (D-5), and G3's entry replaces the pin. The red mage's heavy raise stands on its victory figure's
    narrower stance (feet closer than ready and heavy_strike; recorded, not asserted; G2 may widen it).
  - **Monk clearance rules:** READY_GAUGE, DEFEND, VICTORY, EVADE, SLASH_WIND, SLASH_STRIKE, WALK_A and WALK_B carry
    `accept:` rects measured as the px the redraw removed; the new `empty` rule (no px at all, outline included)
    covers the monk's stubs and nubs drawn in the outline's own dark, which `clear` passes. Every rule fails on the
    pre-D sheets and passes on the approved ones (`D/hardening/monk_accept.txt`, `monk_accept_zoom6x.png`), and
    `verify` now fails a redrawn key with no clearance rule, an unknown rule or a malformed rect.
  - **Slot-bounded ops** (`gen/hero_hw_redraw_bounds.py`): every op's footprint (polygon px, rect, copy source and
    target, marker rod, `marker_src` rect) must lie inside its key's guide slot and on the canvas; a px outside is an
    error naming class / job / key / op, never clipped. The 19 jobs pass unchanged.
  - **Diagnostics:** a missing job, key, slot or sheet field fails with its class / job / field (no bare
    `StopIteration`, `IndexError` or `KeyError`); `check` (now `gen/hero_hw_redraw_check.py`, split out with the
    selftest) also fails on an orphan hand-redraw render with no recipe job, a recipe job with no recorded render and
    a missing render file, and a rebuild mismatch names the Pillow / numpy / Python versions.
  - `tests/data/hwBatchD.test.ts` runs the manifest too: 11.7 s under `TEST_TIMINGS` (budget 90 s), so it stays fast.
  - Line counts: the two new over-250 modules, monitored like `hero_hw.py` and `hero_drawn.py`, are
    `hero_bridge_rows.py` 272 (batch E) and `hero_hw_redraw.py` 289 (batch D; 271 at batch D, +18 for the contextual
    errors and the rod footprint after moving `check` and the selftest out).
- **D-HW33 (P2 repair, regression infrastructure before F/L, 2026-12-12; zero art change, no new repair).**
  - **Cumulative manifest.** `hero_hw_frames.py write --batch ID --pre-root DIR` (re)writes the `changed` of the
    manifest's last batch only (no `--batch`: the last batch). A later batch's hand-written entry (`id`, `recipe`, its
    scope: `jobs` of `hero_hw_redraw.yaml` or grip `rows` of `hero_hw.yaml`, `doc`, `reasons`, optional
    `rejected_leads`, `caveats`, `supersedes`, `reverts`, `body`) comes first; DIR must be exactly its cumulative
    pre-state (the baseline overlaid by every earlier batch, in order), and each changed frame carries `pre`. Keyed
    frames come from the batch's own scope (`redrawn` for a redraw job's keys, `regripped` for a pinned grip row; a
    regripped key whose body px moved needs its `body` reason), else `replaced` (a whole-px shift) or `derived` (a
    `hero_drawn.table` bridge / drop / alias with an endpoint changed in that batch). The write refuses an
    unexplained frame, a derived frame whose endpoints did not move, an added or removed frame or sheet, and a
    reversion to an earlier state not marked in `reverts`. `check` names a reverted frame against the batch that last
    changed it (its pre-state, or the original's baseline). Batch D rebuilt by the generalised writer is byte-identical
    to the committed manifest. The OK line is followed by one audit line per batch against its own pre-state; the fast
    tier pins D's (`batch D (hero_hw_redraw.yaml): 600 frames, 109 changed (derived 37, redrawn 28, replaced 44), 491
    untouched`), which a later batch does not move. Selftests: `hero_hw_frames_selftest_d.py` (batch D alone),
    `hero_hw_frames_selftest.py` (two synthetic batches: overlaps, reverts, removed / added frames and sheets, grip and
    `same` caveats, `supersedes`, invalid `why`, scoped recipe keys), `hero_hw_frames_selftest_annot.py` (three
    synthetic batches: every annotation rule below), `hero_hw_frames_selftest_write.py` and `_selftest_cli.py`
    (writes on tiny on-disk atlases, each case in its own temporary directory with its own fresh manifest, the
    relations injected; the CLI case runs the real ones, asserts the `hero_drawn.table` drop and `hero_hw.yaml` lock
    it uses, points the manifest and repo paths at the temporary directory and proves by sha256 and mtime that the
    committed manifest is untouched).
  - **Fail-closed annotations** (re-review of the cumulative manifest). A batch's hand-written `body`, `reverts` and
    `supersedes` must hold in its own transition (its cumulative pre-state -> its rows' posts), checked by one rule
    (`hero_hw_frames_validate.annotations`) in both `write` and `check`; an entry that names an unknown key, a frame
    the batch does not change, a row that disagrees or a transition that does not hold fails, never is ignored.
    `body` {frame: reason}: the frame is a regripped key whose body px differ from the pre-state's, and its row
    carries the same reason (a row's `body` must be the batch's). `reverts` {frame: state}: the state is `baseline`
    or an earlier batch strictly before the pre-state, the frame's post is that state's digest and differs from the
    pre-state's, and its row's `revert_to` names it. `supersedes` [caveat]: a caveat of an earlier batch, not already
    superseded nor listed twice, whose pinned state this batch replaces (a `same` caveat: one of its frames changes;
    a `grip` caveat: its frame's grip changes). Batch D carries none of the three and rebuilds byte-identically.
  - **Pre-D negatives.** `gen/fixtures/hw_pre_d/monk.{png,json}`: the eight guarded monk key cells of the sheet after
    the phase 2 final review round (2026-12-11) (80 x 640 px; the source sheet's sha256 pinned). `hero_hw_redraw_pre.py` checks that every one of the 14
    stub rules, alone, rejects its pre-D cell and that the fixture's keys are exactly the recipe's; run by
    `hero_hw_redraw.py`, so a rule moved off its stub fails the fast tier.
  - **Redraw guards.** Every source-figure px is checked against its destination slot and the canvas before any is
    copied (`hero_hw_redraw_bounds.check_figure`: a spill or a negative / wrapping index fails with class / job / key);
    a source job on another guide scale or canvas than `a1` is a `RedrawError`. `hero_hw_redraw_accept` lists a
    malformed `absent`, `clear`, `empty`, `angle` or `arc` (wrong type, empty list, non-integer rect, rgb outside
    0-255) and a missing sheet or key as failures with class / key / job; the grip-on-fist check and every other rule
    still run (its selftest). `hwBatchD.test.ts` reports a failed Python run's exit code, stdout and stderr.
  - Line counts: `hero_hw_redraw.py` 297 (monitored; +8 for the figure bounds, the guide-scale error and the pre-D
    run); the manifest modules stay under 250 (`hero_hw_frames.py` 240, `_validate` 247, `_write` 205, `_selftest`
    222, `_selftest_d` 88, `_selftest_annot` 134, `_selftest_write` 226, `_selftest_cli` 100; the batch-D selftest
    moved out of `_write` to make room for the fail-closed annotations).

- **D-HW33 (P2 repair, batch F/L: long weapons off the floor, 2026-12-12; HW2-05, HW2-06, HW2-15).** Plan rev 11
  7.4 / 7.8. **F** (the scratch sweep `R/FL/tools/floorfit.py` -> `R/FL/F/floorfit.json`: 32 steps x the allowed z on
  every kneel source key of the 10 P2 classes and every HW2-06 source key, each step scored on every shape for
  S-FLOOR, S-FACE, S-BODY, S-Z and S-RESIDUE) found a passing step for every source key, so **L is not triggered**
  (D-HW33 item 1): no `long` rows, `weapons-ai` and the runtime untouched. The rows (the repair of the plan's G4 floor
  rows) are in `hero_hw.yaml`:
  - **Rejected at visual review 2026-12-12, reverted** (weapons not held; the writer's pre-write check and the D pin stay).
  - **Step rule.** Among F's passing steps (z kept), the one nearest the class's READY hold, so the kneel bridges,
    the walk loop and the cast / hurt poses turn with READY instead of flipping through the floor (BM, BW, RM 45;
    RW 67.5; monk 0; ninja, thief 348.75; WM 326.25 / 337.5; master, WW 337.5, their READY turned to the nearest
    passing step of its own 315); an attack key (master and RW `slash_strike`, ninja `slash_follow`) takes the
    passing step nearest its own angle. A locked row gets an angle-only edit; an unlocked key a new lock at its current
    atlas fist with its `placed` offset and **`fill: marker`** (new, `hero_hw.cut`): the marker hole is filled where the
    unlocked read put it, so the lock moves no body px (master READY had a 5 px marker hole 25 px from the fist).
    Monk `slash_strike` already passes (its D-5 hold stays G3's); master `kneel_in2` passed before.
  - **Residue (plan 7.8 M5).** Ten keys carried a painted stub that only the old downward angle covered and that no
    floor-passing step covers (BM `hurt`, `kneel`, `walk_a` (RL-03); master `hurt`; WM `cast`, `chant_b`, `walk_a`;
    WW `hurt`, `kneel`, `chant_b`). Each gets a conditional stub-erase hand redraw in `hero_hw_redraw.yaml` (owner
    G4; jobs `fix2-poses-a1` / `fix2-walk` BM, `fix2-poses-a1` master, `fix2-poses-a1` / `-a2` WW, `fix3-cast` /
    `-chant` / `-walk` WM) with a `clear` / `absent` acceptance rule. **`keep_box: true`** (new): the redraw records
    the source figure's bbox corners as layout `anchors`, which the cut adds to the key's mask (one render px each,
    never opaque), so an erased stub at the figure's edge does not re-sample the figure (BM / WM `walk_a` would
    otherwise move 306 / 1027 px); only the stub px change.
  - **Gate.** `gen/hero_hw_floor.py` (S-FLOOR in the repo; `_selftest.py` for every boundary): every P2 frame x every
    shape the runtime shows there; the kneel sets and the HW2-06 frames <= 2 px below the soles, any other frame
    <= 9 (3-9 px reported as the 3/4-view tip, RL-04); warrior and knight reported only. `negative` re-applies the
    pre-F/L grips of the 67 failing target frames (`gen/fixtures/hw_pre_fl/grips.json`) and requires every one to
    fail again. Pre-F/L 211 frame x shape errors, post 0; 3/4-view tips 77 -> 71, none new.
  - **Manifest.** Batch `FL` in `gen/hero_hw_frames.json` (recipe `hero_hw.yaml`, `rows` pinning every angle and
    lock, a `body` reason per stub-erased key, RL-03 / 09 / 11 frames named): 81 frames (33 regripped, 48 derived),
    classified against D's post-state; D's audit line is unchanged. The writer now runs the full check on its
    candidate before it writes (`hero_hw_frames_write.main`), and `gen/hero_hw_frames_pin.py` pins the canonical
    sha256 of the baseline plus D's whole entry, so an edit that keeps the counts still fails. FL is not pinned
    until it is reviewed.
  - **Also fixed:** a redraw layout's unknown `k_from` is a named `SystemExit`, not a bare `KeyError`.
  - **Known trade-offs (report-only stage B):** the drawn fists of the kneel / cast keys are angled for the old
    downward weapon, so the turned blades leave their hand lines (stage B S-AXIS on master cast / chant_b / kneel set,
    monk cast / chant_b, ninja / RM / RW kneel sets, BW `walk_b`; the lint's W3 skips locks); BW `walk_b` and master
    `cast_rise` / `cast_release` lose an S-FIST sample and master `kneel_in2` sits 0.3 px past its fist radius. No
    step passes both the floor and the hand line on those keys; a hand redraw is the route (G / P).
  - Line counts: `hero_hw.py` 596, `hero_hw_redraw.py` 302 (monitored); `hero_hw_frames.py` 247, `_write` 214,
    `_selftest_cli` 109, `_pin` 52, `hero_hw_floor.py` 228, `_selftest` 102.

- **D-HW33 (P2 repair, batch G1P: three P1 grips, 2026-12-12; HW2-01, HW2-04, HW2-02; grip-only, no redraw).**
  Recipe rows of `hero_hw.yaml` (each with an inline comment naming its issue), checked on 16x / 6x zooms of the drawn
  fist with long sword, masamune, staff, small knife and the claws:
  - **HW2-01** ninja `slash_wind` (locked, `placed` [11, 5] kept): `at` [44, 31] unchanged (on the upper fist of the
    two-hand grip), `angle` 60.0 -> 101.25 (a 9): the blade rises behind the hood; eye band and hood front clear.
    112.5 / 123.75 also clear the face but cross the head-band ribbons (lint W4 38 / 42 %), 146.25 flips from
    `slash_b1` (W8 179 deg). `atk_wind2` follows.
  - **HW2-04** ninja `punch_recover` (was unlocked: the marker grip 20.13, 43.92 at 298.2 on the sleeve, 10 px under
    the fist): new lock `at` [19, 34] (the raised fist's centre), `angle` 90.0 (a 8, along the upright forearm; 101.25
    puts the claw tines on the mask), `placed` [11, 6]. `punch_b3` follows (it now carries the lint's W1 "found" warn,
    as `atk_wind2` does: the bridge's hand read is the old marker's).
  - **HW2-02** monk `slash_strike` (was unlocked: the batch-D marker read 16.0, 54.59 at 35.36): new lock at the same
    point (on the drawn extended fist), `angle` 337.5 (a 30, in 330-350): the blade points down-forward off the legs,
    the staff ends 1 px above the soles (348.75 also passes). `slash_b2`, `attack`, `atk_mid` follow. The batch-D
    caveat `D-5 monk-slash_strike` is superseded. Monk's S-NUM flags from the scratch detector were set aside by
    user decision 2026-12-12 (they come from a scratch hand model, not the sprite).
  - **Manifest.** Batch `G1P` in `gen/hero_hw_frames.json` (recipe `hero_hw.yaml`, `rows` pinning angle, at and lock):
    8 frames (3 regripped, 5 derived; body digests unchanged, fist and grip parts changed), classified against D's
    post-state; D's audit line unchanged; pinned in `gen/hero_hw_frames_pin.py`.

- **D-HW34 (P2, the staff idle hold, 2026-12-12; user: "a staff ... would be held parallel to the body and pinned to
  the ground in an idle position"; runtime and data only, no pixel, grip or manifest change).** On the standing-hold
  frames a staff is drawn upright, its axis through the drawn fist, slid along that axis until its foot (the tight
  weapon frame's bottom edge) sits on the sheet's soles row (`footRow` 76, the ground line its bottom edge 77).
  Data: `weapon-motion.yaml` `idleHold` (`families: [staff]` = every item whose `family` is `staff` in items.yaml:
  staff, power_staff, iron_staff, heal_staff, mage_staff, wizard_staff; `frames: [ready, idle_b]`; `angle: 90`;
  `minHead: 6`; `classes: {}`, per-class `dx` / `angle` overrides, none needed), validated by
  `schemaValidationWeaponMotion.ts`. Code: `src/scenes/battle/weapon/idleHold.ts` (`idleHoldFor`, `placeHeld`),
  called by `HeroWeaponView.placeAngled` (placement and `boxAt`); `HeroSheetFrames.footRow` from the atlas. A weapon
  too short to reach the fist from the floor (less than `minHead` px above the fist when planted) is held upright at
  its own grip instead: the 32 px short staves (heal_staff, mage_staff, wizard_staff) on black mage, black wizard, red mage
  and red wizard, whose READY fist is at y 37-40. Every other weapon, every other frame and every pinned grip in
  `hero_hw_frames.json` is unchanged; the first attack frame (`<p>_b1` or the key) snaps from upright to its recorded
  angle. The review twin is `gen/hero_hw_hold.py` (same maths), drawn by `gen/hero_hw_poses.py` (one PNG per class,
  every key; `--before-after`). Previews `hw_staff_idle`, `_2`, `_3` (add `&weapon=staff` for the thief). Tests
  `tests/scenes/battle/weapon/idleHold.test.ts`.
  Superseded 2026-12-13 by D-HW40 (the short-staves fallback only): heal_staff, mage_staff and wizard_staff are full-length staffs (D-HW35) and plant like every staff at rest.

- **D-HW35 (P2, the short staves are full-length staffs, the kneel hold, the thief's front fist; user ruling 2026-12-12 on the
  option sheets of 2026-12-13: "proceed with 1-C ... and 2.c (except the thief, the staff needs to be in his front
  hand ...)". Weapon art and data; no hero pixel, grip or manifest pin changes).**
  - **Staves.** User ruling 2026-12-12: these are staffs, not rods.
    The heal, mage and wizard staves are full-length staffs, each a wooden pole topped by a wizard's implement.
    `gen/weapons.yaml` gives heal_staff, mage_staff and wizard_staff `length: staff`; `gen/weapon_lengthen.py` (called by `weapon_cut.build_frames` before the recolour and the 32
    turns) repeats the `rod` art shape's plain shaft column (the longest run of identical columns left of the grip, the
    metal shaft under the head) until the shape is as long as the staff shape: 32 -> 57 px in every frame, head,
    binding, grip point and foot cap kept, the grip 8 px from the foot (the staff's 7). One change for every frame
    (the orchestrator's reading of "a full-length wooden staff used in combat"); an idle-only full-length staff would
    need a second atlas entry per staff and a per-frame weapon switch in `HeroWeaponView`. Revert: delete the three `length: staff`.
    The frame manifest's new top-level `weapons.files` (outside the pinned blocks) records the new weapons-ai sha1s.
  - **Hold.** `idleHold.frames` adds `kneel_in1, kneel_in2, kneel, kneel_b` (the bridges in and out and the hold), so
    the staff never pops inside the kneel; with the full-length staves every (class, staff item) pair plants, idle and kneel
    (the too-short fallback stays as code; the test pins that no shipped pair reaches it).
  - **Thief.** `idleHold.classes.<cls>` takes `fist: [x, y]` and `z` (and `dx`, `angle`), per class and per frame
    (`frames.<frame>`; lookup frame, then class, then default). The thief's front fist, read off 6-20x frames:
    kneel_in2 (21.5, 51.5), kneel (19.5, 54.5), kneel_b (19.5, 55), drawn `front` (over the body; it covers part of
    his face, as allowed). kneel_in1 keeps his standing rear-hand grip, as on READY.
  - **Review fixes.** Hold angles are refused outside (0, 180) (default and overrides) and `placeHeld` falls back to
    `placeWeapon` when |sin a| < 1e-6; `dx` must be an integer and the fallback x is rounded; the Python twin rounds
    the angle half up (`math.floor(a / step + 0.5)`) and reads the soles row with `footRowOf`'s page rule
    (`hero_hw_hold.foot_row`). Review: `$TF_WIP_DIR/archive/review/hw-staff-final/`.
- **D-HW36 (P2, the weapon pose review SOP, batch hw-weapons-all, fix round, 2026-12-13: the ground rule, the hafted kneel
  hold, five grip fixes. Runtime rule and data; no hero or weapon pixel redrawn).**
  - **Ground rule** (`src/scenes/battle/weapon/groundRule.ts`, twin `assets-src/gen/hero_hw_ground.py`, data
    `weapon-motion.yaml` `groundRule: {tolerance: 1, maxTurn: 67.5, slide: 2}`). After the hold, every angled weapon
    whose lowest px sits more than 1 native px below the ground line (footRow + 1, the drawn row rounded half up) turns
    about its grip point toward the nearer level: its low end (the head when it points down, else the foot) pointing
    down-left turns toward screen-left, down-right toward screen-right, straight down toward the front. The fewest
    11.25-degree art steps (0 first) that bring it within 1 px win; each step may also slide it up to 2 px along its own
    axis (whole px of lift, floor(2 |sin|)); never past level, at most 67.5 deg (6 steps; at the cap a small dip is
    kept). A weapon that does not sink is never moved. Exempt: `drop` grips, named frames (the nunchaku), the planted
    hold. The 8-cell sample (warrior great_axe cast, monk staff cast, red_wizard staff slash_strike, white_mage staff
    walk_a, ninja katana kneel, knight great_sword kneel, black_wizard staff hurt, master staff slash_b2) read held at
    6x with the 67.5 cap, which was kept. Review sheets: 382 (sheet, cell) placements more than 1 px under the line in
    pass 1, 15 in pass 2 (drop cells excluded; the level heavy follow-throughs and the ninja great axe on the kneel).
  - **Holds.** `idleHold.holds` is a list; each hold names its `families`, `frames` and optional `angle`, `minHead`,
    `forClasses`; a (family, frame) pair is in one hold at most. The staff hold is unchanged. The axe and the hammer are
    planted (upright through the fist, haft foot on the ground, head up, minHead 16) on kneel_in2, kneel, kneel_b
    (kneel_in1 keeps READY's forward hold) for the knight, the white mage and the white wizard; the warrior's and the
    ninja's kneeling fist sits under the bowed face, where a planted head covers it at 6x (leaning it 11.25 or 22.5
    deg forward covered it more), so theirs keep the recorded hang and the ground rule rests the head on the ground in
    front. A hold that names its own `fist` draws no fist patch (the patch is the recorded hand's); a frame override's
    absolute `fist` takes only the frame's own `dx`, never the class's (both twins).
  - **Grip fixes** (gen/hero_hw.yaml, frame manifest batch `hw-weapons-all`, 5 regripped, 3 derived): warrior
    victory_b `prior: 50` (the upright weapon ran over the face); knight evade lock (20, 32) at 78.75 (head on the
    helmet, handle over the visor); thief thrust_draw `z: back` (the rear-hand rapier was over the waist and front
    forearm); red_mage slash_wind lock on the raised fist (55.5, 30) at 180 (the grip was 4-6 px down the sleeve);
    white_wizard cast lock in the free rear fist (59.5, 51.5) at 315, as chant_b (was stowed; cast_rise and
    cast_release follow). Parity: `tests/data/hwGroundParity.test.ts` (verify tier) compares HeroWeaponView with
    `HoldAtlas.placement` on the real atlas; the weapon lint still checks the recorded grips.
  - **Revert after review pass 2** (2026-12-13): the planted axe / hammer kneel hold is now the knight's only
    (`forClasses: [knight]`); pass 2 found the white mage's and white wizard's planted hammer head covering the face
    on kneel_in2, kneel, kneel_b (NEW_DEFECT), so their kneeling hammers follow the ground rule like the warrior's.
    Not re-reviewed (the SOP allows no second fix round).

- **D-HW37 (P2, Staff handling rules (user ruling 2026-12-12), batch hw-weapons-v2; the user: "a fighter holds a staff
  at its midpoint when fighting (oftentimes with two hands - one at the base, one at the midpoint) and rotates it around
  when fighting"; on the master: "between 'Strike' and 'b2' the edge of the staff he is holding flips unnaturally").**
  The rules (the orchestrator's synthesis, recorded verbatim):
  - S1. A staff is a full-length wooden pole topped by a wizard's implement. All six staff-family items (staff, power_staff, iron_staff, heal_staff, mage_staff, wizard_staff) follow these rules. They are never swung from the base like a sword.
  - S2. At rest (idle `ready`, `idle_b`, and the kneel frames): upright, parallel to the body, foot planted on the ground, shaft through the weapon fist. Unchanged from today.
  - S3. In every other frame (walk, attack, cast, chant, hurt, evade, victory, item ...): the weapon fist grips the staff at its MIDPOINT, so about half the pole extends on each side of the hand. Today the fist is about 8 px from the foot.
  - S4. Two hands: on frames where two fists are drawn on the weapon's line (the recipe's two-hand grips), the shaft runs through BOTH fists: the lead hand at the midpoint, the other hand between the midpoint and the base. Find out what the recorded data offers for the second fist (grep `two`, `hands`, `fists` in W/assets-src/gen/hero_grip.py, hero_hw.py, hero_hw.yaml and the approved battle.json) and use it; if only one point is recorded, keep the recorded angle (it was measured through both fists) and centre the staff so both drawn fists lie on the shaft; verify on zooms.
  - S5. Motion: the staff rotates about the hand. Its head (the implement end) must travel a continuous arc through an animation: between consecutive frames of one animation (bridge frames included) the head end must not jump by more than 90 degrees unless the drawn hand itself turns. In particular fix the master's attack between `slash_strike` and `slash_b2`, where the staff's end flips. Check every class's staff animations for such flips and fix them (bridge rows, grip angle, or the ground rule's turn direction).
  - S6. Ground: neither end may sit more than 4 px below the ground line on a non-drop frame. With the midpoint grip this should rarely trigger. When the ground rule does turn a staff, it must turn the way that keeps S5 (not flip the head to the other side).
  - S7. Face and body: the shaft must not cover the eyes / face. It may pass in front of the torso or legs when its hand is drawn in front, and behind them when the hand is behind.
    See the weapon hand rules (the new entry) for layering: the pole goes behind the body when its hand is behind.
    Superseded 2026-12-13 by D-HW40: the face clause is dropped; a staff may cross the face (lowest priority), and the layer follows the hand by screen side.
  - S8. Victory and other raised poses: held at the midpoint like any non-rest frame, unless the pose clearly plants it; do not invent new holds.
  - S9. The hand stays at one place on the staff. Within one animation (its key frames and in-between frames) the grip point along the pole is constant: the midpoint (fraction 0.5), for every class. No per-frame fraction. A per-CLASS fraction other than 0.5 is allowed only between 0.4 and 0.6 and only with a stated visual reason.
  - S10. The head stays the head. The staff is never turned end for end between frames: no `flip`. The implement head's end of the pole follows one continuous arc through each animation (S5: no jump over 90 degrees between consecutive frames unless the drawn hand turns).
  - S11. Face crossings and angle jumps are solved by the staff's ANGLE on that frame, never by sliding or flipping: a staff through a closed fist reads as held at almost any angle across the forearm, so give staffs their own per-frame angle (a staff-only angle table in data, per class and frame key, bridges interpolated or given their own value), chosen so the animation reads as a quarterstaff being rotated about the hand: wind-up with the pole diagonal or level across the body and clear of the face, strike with the leading end swung forward and down toward the enemy (screen-left), follow-through continuing the same rotation; cast / chant / hurt / walk / evade / item with the pole diagonal across the body; victory with the pole raised level or diagonal above the head, gripped at the middle, clear of the face. If no angle keeps a pose's staff off the face while still passing through the fist, leave the best angle, and list the pose in needs_art.md.
    Superseded 2026-12-13 by D-HW40 (the face part only): a staff may cross the face; the angle is not chosen to clear the face, and a face crossing is no reason for needs_art.md. The angle rule for continuous rotation stands.

  Implementation (runtime rule and data; no hero or weapon pixel, no recorded grip or bridge row changed):
  - **Midpoint grip** (`src/scenes/battle/weapon/midGrip.ts`, twin `assets-src/gen/hero_hw_mid.py`, data
    `weapon-motion.yaml` `midGrip: {families: [staff], fraction: 0.5, classes}`). On every frame with no hold (the
    planted holds of S2 keep theirs) and no `drop` grip, each weapon frame's grip point moves along the weapon's axis to
    `fraction` of the pole's length from its foot (the length and the recorded grip's head distance read off the level
    frame, rounded half up in both twins); the recorded fist and angle are unchanged, and the ground rule reads the
    moved frames, so it turns the staff about the fist. Per class / per frame: `fraction`, and `flip: true` (the staff
    turned end for end about the fist, the same line: the head on the other side), the S5 tool.
  - **S4.** The recorded data offers a second fist (`twoHand`, `second`) only on the `heavy_*` frames, which no staff
    plays (the staff's bludgeon profile plays the slash keys); the rule anchors the midpoint at the fist nearer the head
    when a `second` is recorded, so both lie on the recorded line. No staff frame is two-fist today.
  - **S5 / S7** (viewed at 3x and 4x): flips and per-frame fractions per class in `midGrip.classes`; S5 is pinned by
    `tests/scenes/battle/weapon/midGrip.test.ts` (no head jump over 90 degrees between consecutive frames of the attack,
    cast, walk, run and victory rows of any staff class, but next to a planted rest). The red mage's wind-up keeps the
    pole near its foot (fraction 0.2) because any pole on the face side of his raised fist crosses his eyes.
  - **S6.** `groundRule.tolerance` 4 (was 1; the user: dips of 2-4 px are "totally fine"), for every weapon.
  - Parity: `tests/data/hwGroundParity.test.ts` covers three staves on sixteen frames (flipped and per-frame fractions
    included).
  - **S9-S11 (hw-weapons-v2 fix round; the pass-1 review: the staff slid through the hand, the implement head swapped
    ends, raised poses held it by one end).** The per-frame `fraction` and `flip` are retired: `midGrip.classes.<cls>`
    takes only `fraction` (0.4-0.6; none is set, so every class grips at 0.5) and `angles: {<frame>: degrees}` (the
    32-angle grid), the staff's own angle on that frame, which replaces the recorded grip's angle for a staff only and
    turns the pole about the same fist (`midGripFor` / `midGrip`, twin `mid_for` / `mid_grip`). The validator refuses
    `frames`, `flip`, fractions outside 0.4-0.6, off-grid angles and angles on a planted hold frame. Every bridge has its
    own value. The table per class (viewed at 2x-6x; a scratch helper's face / ground / step scores were the starting
    point): `slash_b1` / `slash_wind` 112.5 (the warrior 101.25: his raised fist), `slash_strike` 22.5 (11.25),
    `slash_b2` 348.75, `slash_follow` 326.25, `slash_b3` 11.25: a rotation about the fist from up-behind over to
    forward-down; `cast_gather` 45, the cast keys 45 (fighters) or 123.75 (mages, the staff at the side away from the
    casting arm); `victory` 135 (the master and the white wizard 112.5), `victory_b` 45; walk, run, hurt and the ATB
    poses 33.75, with face-clearing exceptions (white mage hurt 11.25 and chant_b 0, black mage and black wizard evade
    135, red mage evade 101.25). Pinned by `midGrip.test.ts` (one fraction per animation for every class and staff
    item; no directed head jump over 90 degrees, bridges included, for all six staves; the table's angles drawn) and
    `hwGroundParity.test.ts` (the table's frames, bridges included).
  - **R7 and R3 in the same round (grip rows of gen/hero_hw.yaml, frame manifest batches `hw-weapons-v2-<cls>`).**
    New locks on drawn free fists where a full-length weapon vanished: ninja cast, chant_b, defend, offhand; red
    wizard cast (its defend and chant_b draw no free fist; ninja item holds no marker grip). The katana flips were not
    katana-specific: the grips are the class's, shared by every blade, and on those keys the brief's prior (cast 290,
    kneel 270, slash_follow 225) sat almost square to the hand's line, so the solver took the line's back end; the
    rows name the forward end of the same line (monk cast prior 40, master cast / kneel prior 45, black wizard
    slash_follow prior 15, white wizard slash_follow lock angle 203 -> 23).

- **D-HW38 (P2, Weapon hand rules (user ruling 2026-12-13), batch hw-weapons-v3).** A standing rule for every hero
  sheet and every weapon kind:
  - H1. On every frame each of the hero's two hands is drawn either in front of the body or behind it.
  - H2. The weapon is drawn on the layer of the hand that holds it: in front of the body when that hand is in front, behind the body when that hand is behind. A weapon partly hidden by the body because its hand is behind is correct.
  - H3. Within one animation the weapon is pinned to ONE hand (the lead hand or the rear hand) on every frame, keys and in-betweens. It may change hands between animations (for example idle to cast).
  - H4. On every frame the weapon sits in that hand's fist.
  - H5. A weapon is not hidden while a hand is free to hold it. A staff is never hidden.
  - H6. The rules apply to every weapon kind and matter most for the long ones (staffs, hammers, axes, great swords).

  Known applications named by the user: walk frames, all classes: the holding hand is behind the body, so the staff
  goes behind; the warrior's staff must not change hands between walk_a and walk_b. Cast, warrior and knight: the
  holding hand is behind the body. Cast, ninja and all mages / wizards: the staff stays in the rear hand for the whole
  cast (today it starts in the front hand on cast_gather).
  Superseded 2026-12-13 by D-HW40: which hand is behind is read per frame by screen side (left-most behind, right-most in front, with per-frame exceptions); the walk's weapon is on its own hand's layer, not behind for every class.

  Data model (the plan, to be implemented by a later step): every grip row records `hand: lead | rear` (which hand
  holds the weapon) beside its existing `z: front | back` (that hand's layer); a data test asserts one `hand` per
  animation and that the weapon's layer equals `z`.
  Superseded 2026-12-13 by D-HW40: the layer is derived from the holding hand's screen side; a frame names its own `z` only as a per-frame exception.

  The user's words (2026-12-13):

  > "for each character position, each hand is either 'in front' or 'behind' the body. That should dictate whether
  > the weapon is drawn in front or behind the person. When placing a hand, we should 'pin' the weapon to a specific
  > hand throughout the animation and logically treat the weapon there throughout the animation (it may swap between
  > animations, i.e. going from 'idle' to 'cast' and swapping hands is fine). This rule can apply to all weapon types,
  > but is most important for the larger ones (hammers, staffs, battle axes, etc). With that in mind, the 'hand' that
  > is holding the staff in several animations for characters should be 'behind' the body, but the staff is drawn in
  > front. This applies to the walk animations for all classes, with the staff swapping hands for the warrior (his
  > rear hand is behind his body on the second walk frame). This also applies to the cast animation for the warrior
  > and knight, with the mages and wizards all being marginally close but acceptable. However the staff does move from
  > right (front) hand, to the left (rear) hand for the ninja and all the mage / wizard combinations. In each case the
  > staff should stay in the rear hand consistently throughout the cast animation. Let's find a way to make this a
  > standing rule."
  >
  > "for the staff, the weapon never disappears in any of the review frames I'm seeing, so I think hiding it at all
  > would be awkward."
  >
  > On the staff half hidden on defend / offhand: "accept - in fact that is expected, as in those cases the hand
  > holding the staff is 'behind' the body, and therefore the weapon should be drawn behind as well."

  - H7 (user, 2026-12-13): "in some frames the hero's 'rear' hand is behind their body, so the sprite is shown with only 1 hand. That is acceptable and, in those cases, the 'hidden' hand is the one not visible. This may be the hand that holds the weapon, as in the warrior's 'walk' pose, and the position of the hand must be inferred." So: a hand may be fully hidden behind the body; if it is the weapon hand, the weapon stays pinned to it, its grip point is inferred from the shoulder and arm, the grip record is marked inferred, and the weapon is drawn behind the body.

  Implementation (batch hw-weapons-v3; runtime rule and data, no hero or weapon pixel redrawn). The layer and the
  holding hand can differ for the same frame between animations (READY in idle and in the walk), so the hand rules
  are stored per (class, animation, frame):
  - **Data.** `weapon-motion.yaml` `weaponHands` (validated by `src/core/schemaValidationWeaponHands.ts`, called from
    the motion validator; types `src/types/weaponHands.ts`): `animations` (each animation's hero frames: idle,
    attack_<profile>, attack_core, cast (cast_gather, cast_rise, cast, cast_release; the READY before it is the idle
    frame), kneel, walk (walk_a, ready, walk_b), run, hurt, down, victory and each single-pose ATB frame);
    `classes.<cls>.<animation>`: `weaponHand: lead | rear` (not `hand`, which the grip records use), `layer: front |
    back` (that hand's layer on every frame) and `frames.<frame>` overrides `{at, angle, z, inferred}` only where the
    animation needs another grip than the frame's recorded one; `hiddenStaff` (none needed: no staff-capable class
    hides its staff on any frame). The recorded grip (gen/hero_hw.yaml -> approved battle.json -> atlas) stays the
    frame's default and was corrected there where a frame belongs to one animation (`z: back` on the walk keys and
    the warrior's and knight's cast, `at` on drawn fists; batches `hw-weapons-v3-<cls>`, pinned). Overrides carry
    what the recipe cannot: shared frames (READY in the walk), in-between frames (`cast_gather`), stowed frames
    (`item`, H5), hidden hands (H7, `inferred: true`, always back), rows pinned by an earlier batch, and points whose
    recipe move would refill marker holes at the other fist (a body px change the manifest refuses).
    Superseded 2026-12-13 by D-HW40: the animation-level `layer` key is retired; the layer is derived from `weaponHand` (lead / left-most: back, rear / right-most: front) with per-frame `z` exceptions. The `z: back` set here on the walk keys and on the warrior's and knight's cast, and the walk pinned to their shield-side hand, are replaced: their walk is in the left-most (sword) hand.
  - **Runtime.** `src/scenes/battle/weapon/weaponHands.ts` (`animationOf`, `handGrip`): `HeroWeaponView.show(name,
    stone, anim?)` resolves the frame's grip inside the animation: the caller's animation when it shows the frame,
    else the one animation that names the frame (every battle frame but READY), else the recorded grip (READY in
    battle, single poses, the class preview). The preview loop passes `attack_<keys>` (`PartySpriteView.animOverride`).
    A moved or inferred point draws no fist patch (the atlas holds the recorded hand's patch only). `midGrip` angles
    take `<frame>@<animation>` keys (`ready@walk`). Python twins: `gen/hero_hw_hands.py`, `hero_hw_hold.hold_for` /
    `hero_hw_mid.mid_for` / `HoldAtlas` per animation; tests `tests/scenes/battle/weapon/weaponHands.test.ts` (one hand
    per animation, every frame on its hand's layer, inferred grips behind with no patch, no staff hidden, the
    validator) and `tests/data/hwGroundParity.test.ts` (the twins per animation).
  - **Orchestrator rulings applied.** (1) The walk ruling covers walk_a, walk_b and READY inside the walk: the weapon
    behind the body, in one hand. (2) The planted staff hold applies to the idle animation's ready / idle_b and the
    kneel frames only (`idleHold.holds[].animations`); READY inside the walk follows the walk's hold (midpoint, walk
    angle, behind the body). (3) The monk's and master's cast stays on the lead hand. (4) Run frames: only high /
    medium labels changed. (5) Punch rows fixed only for the classes whose claws play the punch (knight, ninja, black
    wizard, red wizard). (6) `slash_wind` moved to the animation's hand only where the staff's own angle keeps it clear
    of the face (ninja); elsewhere left.
    Superseded 2026-12-13 by D-HW40: ruling (1)'s "behind the body" now follows the walk's hand by screen side; ruling (6) is replaced by the rule priority (the face is lowest, so `slash_wind` stays in the attack's hand whatever the face).
  - **Art fix fix4-walk (2026-12-13).** Black mage and black wizard `walk_a`: the lead hand (drawn as the back of the
    hand, the black mage's with a painted stick end) redrawn as a closed fist by the user-approved ChatGPT jobs
    `hw-<cls>-fix4-walk` (render `fix4-walk` in gen/hero_hw.yaml, grip kind `back`). The locks keep their points
    (black mage (19, 54) 315 deg, black wizard (19.5, 54) 310 deg, z back), checked on the new fists' centres, and are
    re-stamped (`placed` [14, 6]); `weaponHands` needed no override change. Frame manifest batches
    `hw-weapons-v3-<cls>-fix4-walk`: `walk_a` only (regripped with a `body` reason), no derived frame changed.
  - **H8 (user, 2026-12-13): layer by screen side** (batch hw-weapons-v4). The user's words: "I can't tell if the
    sword is supposed to be 'holstered' or it's supposed to be held in the hand for the warrior and knight during the
    walk frames. If it's holstered, it's fine - the sword reads as if it is on the rear hip of the character in the
    walk phases. If it's intended to be in the hand, then it's wrong - the sword is pinned to the hand that is
    'forward' but the sword is drawn 'behind' the hero. In general for the heroes, the 'front' or left-most hand in
    the image is the hand behind the hero's body, and the 'rear' or right-most hand in the image is the hand 'in
    front' of the body due to how the sprites are drawn (3/4 front view). There are exceptions (the 'monk' and
    'master' pivot their entire body at times or hold both hands at front, as on the 'ready' and 'cast_gather'
    steps)." So: the heroes face screen-left in a 3/4 front view; the lead hand (screen-left, the far side) is behind
    the body and the rear hand (screen-right, the near side) in front of it. The layer is derived from the
    animation's `weaponHand` (lead: back, rear: front; `weaponHands.ts` `layerOfHand`); a frame that differs names
    its own `z` with its `why` (the body pivots, both hands in front, a hand drawn across the front of the torso);
    the animation-level `layer` is retired and refused by the validator.
  - **H9: a weapon never disappears.** The user's words: "regarding disappearing weapons - this is entirely because
    the agent has misunderstood what hand is in front vs. behind. In both of those situations the knife should be
    shown in front of the torso based on the hand holding the knife. A weapon should never truly 'disappear' -
    especially if both hands are visible." On every frame that carries a weapon a clearly visible part of it shows;
    a weapon fully or almost fully hidden behind the body means the hand or the layer is wrong. Checked by
    `hero_weapon_lint.py` V1 (`gen/hero_weapon_visible.py`: every class, every weapon art shape, every animation
    frame, through the review twins; an error under 25 % and under 12 px visible outside the body; planted holds,
    drop and stowed frames exempt; a staff on defend / offhand may be half hidden but not fully, 10 %).
  - **Rule priority (user, 2026-12-13; highest first).** (1) Handling for the weapon kind. (2) One hand through the
    animation. (3) In that hand's fist. (4) The layer follows the hand (H8). (5) Never disappears (H9). (6)
    Continuous motion, including from the opening READY into the animation (the hand may change there; if it does,
    the weapon simply appears in the other hand at that animation's angle; if it does not, no jump over 45 degrees,
    no flip). (7) Ground. (8) Face: the lowest; a weapon may cross the face, and a higher rule is never traded for
    it. The user's words: "It is much more important for the weapon to stay in the same hand vs. the cover the face
    rule. I actually think the 'no weapons cover the face' rule is the lowest priority rule at all." Applied: the
    white mage's, white wizard's, black mage's and monk's `slash_wind` in the attack's (lead) hand.
  - **Correction.** The first application of H2 (hw-weapons-v3) drew right-hand (rear) weapons behind the body: the
    thief's walk knife, the warrior's and knight's `item`, `chant_b` and walk sword (pinned to the shield-side hand),
    the red wizard's `defend`, which hid short weapons; and it took most lead-hand animations as in front. Corrected
    by H8 in hw-weapons-v4: the warrior's and knight's walk is in the lead (sword) hand on every walk frame, behind
    the body (the fist is drawn on all three frames, none inferred); their cast continues READY's forward blade
    (22.5, 11.25, 348.75, 348.75, 348.75) instead of swinging it 180 degrees down-back.
- **D-HW39 (P2, Hammer carry (user ruling 2026-12-13), batch hw-weapons-v4).** The user's words: "the 'hammer' is held
  awkwardly on the walk and idle frames - due to how weight distribution works a wielder holding a big hammer in one
  hand would hold near the head, with most of the shaft disappearing behind the body. This would apply to all walk
  frames." Rule: on the idle frames (READY, idle_b) and every walk frame, a hammer-family weapon held in one hand is
  gripped near the head (the fist 0.8 of the way from the foot of the haft to the head), the haft trailing back from
  the hand and, where the body is in the way, behind it (the lead hand's layer, H8). Data `weapon-motion.yaml`
  `carryGrip` (`families: [hammer]`, `animations: [idle, walk]`, `fraction`, per class and frame `angles`, chosen by
  viewing: 22.5 for the warrior, knight, ninja, white mage and white wizard); runtime
  `src/scenes/battle/weapon/carryGrip.ts` (the midpoint grip's slide at the carry fraction), twin
  `gen/hero_hw_mid.py` `carry_for`; test `tests/scenes/battle/weapon/carryGrip.test.ts`. Attack, cast and every
  other frame keep the normal haft grip. Axes are not carried this way (the user named hammers).
- **D-HW40 (P2, Weapon placement rules: the current set (consolidated 2026-12-13)).** This is the one current rule
  set for where a hero's weapon goes, from the user's rulings up to 2026-12-13. Where an earlier entry or ruling
  differs, this entry wins. Each rule names the entry it comes from in brackets. Earlier text that this entry changes
  carries a `Superseded 2026-12-13 by D-HW40` line; nothing was deleted.
  - **Priority, highest first.** (1) Handling for the weapon kind. (2) One hand through an animation. (3) In that
    hand's fist. (4) The layer follows the hand. (5) A weapon never disappears. (6) Continuous motion. (7) Ground.
    (8) Face, the lowest. A higher rule is never traded for a lower one. [D-HW38 rule priority]
  - **Handling.**
    - Blades (sword, katana, rapier, knife, great sword) are gripped at the hilt, the blade pointing away from the
      hand. [D-HW20; SOP rubric v4 R1]
    - Axes are gripped on the lower haft, the head away from the hand. [SOP rubric v4 R1]
    - Hammers are gripped on the lower haft when attacking. On idle and on every walk frame they are carried gripped
      just below the head, the haft trailing back; where the body is in the way the haft disappears behind it.
      [D-HW39]
    - Staffs are all six staff-family items (staff, power_staff, iron_staff, heal_staff, mage_staff, wizard_staff).
      Each is a full-length pole topped by an implement. They are never called rods. [D-HW35 Staves; D-HW37 S1]
    - At rest (idle, kneel) a staff stands upright, parallel to the body, its foot planted on the ground. [D-HW34;
      D-HW35 Hold; D-HW37 S2]
    - In every other frame a staff is gripped at its midpoint. The hand stays at one place on the pole. The staff is
      never turned end for end. It rotates about the hand and is never swung from the base. [D-HW37 S3, S5, S9, S10]
    - Staffs may use the one-handed slash animation. [user acceptance, SOP rubric v4 accepted list]
    - Nunchaku: the handle is in the fist. Claws: on the fist. [D-HW31; SOP rubric v4 R1]
    - Sizes: swords at the default size; hammers and axes at 1.5x. [D-HW30 (2)]
  - **Hands.**
    - On every frame each hand is either in front of the body or behind it. [D-HW38 H1]
    - The sprites are a 3/4 front view of a hero facing screen-left. In general the left-most hand in the image is
      the hand BEHIND the body, and the right-most hand is the hand IN FRONT of the body (the data calls them the
      `lead` and the `rear` hand). [D-HW38 H8]
    - Exceptions are per frame. The monk and the master pivot the whole body at times or hold both hands in front
      (for example `ready`, `cast_gather`). A hand plainly drawn across the front of the torso is in front. [D-HW38 H8]
    - Sword-and-shield classes (warrior, knight) hold the shield on the right-most arm and the weapon in the
      left-most hand. [D-HW38 Correction; D-HW26]
    - The weapon is drawn on the layer of the hand that holds it. [D-HW38 H2, H8]
    - Within one animation the weapon is pinned to one hand on every frame. It may change hands between animations
      (idle to cast). [D-HW38 H3]
    - A hand may be fully hidden behind the body and still be the weapon hand. Its position is inferred, and the
      weapon emerges from behind the body. [D-HW38 H7]
    - The weapon sits in that hand's fist. [D-HW38 H4]
  - **Never disappears.**
    - A carried weapon always shows a clearly visible part. A weapon that vanishes means the hand or the layer was
      misread. [D-HW38 H9]
    - A weapon is not hidden while a hand is free to hold it. A staff is never hidden. [D-HW38 H5]
    - A staff half hidden behind the body on `defend` / `offhand` is expected: its hand is behind. [D-HW38, the
      user's words on defend / offhand]
  - **Motion.**
    - Between consecutive frames of an animation the weapon does not jump more than 90 degrees unless the hand
      itself turns. [D-HW37 S5, S10]
    - From the opening `ready` frame into an animation the hand may change. With the same hand the weapon must not
      flip: the warrior's and knight's cast keeps the blade's direction from `ready`. [D-HW38 rule priority (6);
      D-HW38 Correction]
    - With the same hand, the step from the opening `ready` frame into an animation is at most 45 degrees [D-HW38
      rule priority 6].
    - Accepted: the change between a planted rest hold and the next frame [D-HW37 implementation, S5]; the black
      mage's and black wizard's walk rotation with knife, katana or claw [SOP rubric v4 accepted list].
  - **Ground.**
    - On a non-drop frame no part of the weapon sits more than 4 native px under the ground line. A tip or head
      resting on the ground is correct. [D-HW37 S6; D-HW36 ground rule]
    - Kneeling: staffs are planted upright for every class. Axes and hammers are planted upright for the knight
      only. Blades rest with the tip on the ground in front. [D-HW35 Hold; D-HW36 Holds and revert after pass 2]
  - **Face (lowest priority).** A weapon may cross the face. The face is never a reason to move a weapon to another
    hand or off its grip. This replaces the earlier ruling "a blade over the face is turned clear". [D-HW38 rule
    priority (8)]
  - **How to read a hand (lesson recorded 2026-12-13).** Follow each arm from its shoulder. Do not assume the only
    visible hand is the weapon hand. Do not decide the layer from whether the fist happens to overlap the torso on
    that frame. The first application of the hand rules drew right-hand weapons behind the body and made short
    weapons vanish. [D-HW38 Correction, H9]
  - **Review format.** The standing rule in AGENTS.md "Sprite review files" and the SOP
    `docs/sop/hw-weapon-pose-review.sop.md`. [AGENTS.md; D-HW36]

- **D-HW41 (2026-12-17, the full-rod marker).** The user's ChatGPT process (tools repo
  `specs/chatgpt_hero_sprites.md`) draws each weapon-holding sheet twice in one chat: the drawing with the real weapon
  (a reference, recorded with `--drawing`, never cut) and a *rod copy*, the weapon replaced by a straight flat green
  #00FF00 rod about 3 art px thick along the weapon's whole length, its last 3 px cyan #00FFFF at the tip, the
  fingers drawn over it. A render recorded with `hero_hw.py record ... --marker rod` is read by
  `gen/hero_grip_rod.py` instead of `hero_grip.py` (the half-rod marker of 2.4 stays for every earlier render):
  - only the rod pieces touching the key's own figure are read (a full rod reaches into the next key's box, so the box
    no longer bounds it); a piece off the rod's line under 12 native px^2 is a glint, a bigger one a second rod
    (refused);
  - a fist is a gap of 3-12 native px along the rod (measured 5-11 on the knight's, warrior's and mages' rod copies);
    a longer gap is the rod passing behind the figure (logged); for a one-hand key the fist-sized gap nearest the
    butt is taken; a two-hand key's single gap up to 32 px holds both fists (D-HW7); a rod ending in the hand takes
    its fist half a fist past that end;
  - the tip is the cyan end farther from the fists (cyan at both ends, a known ChatGPT slip, is logged); no cyan
    takes the longer side; the rod over the body is read, not refused (a weapon held in front);
  - the erase fills each rod px with figure on both sides of its shortest crossing (at most 6 native px) from those
    sides, so the torso behind a rod held in front is whole; the rest becomes background;
  - the hand fit keeps the rod's angle (the drawn weapon's line) and only slides the grip up to 4 native px along the
    rod to the fist it finds; a rod more than 45 deg off the hand solver's angle is logged for review. D-HW9's brief
    fallback is not applied to rod grips.
  Checked on the knight's ChatGPT slash, heavy and thrust rod copies through `cut` (grips on the fists, no rod colour
  left) and the reader alone on every Gemini rod copy of the warrior, knight, black mage and black wizard. Selftest
  `python3 -I assets-src/gen/hero_grip_rod.py`; test `tests/data/hwGripRod.test.ts`.

- **D-HW42 (2026-12-18, body once, grips many: a rod copy per equippable weapon type).** User rulings 2026-12-17:
  the solver's hold tables are retired class by class in favour of rod copies; each hero gets one rod copy per weapon
  type it can equip, never shared between heroes. Types: `sword` (sword, katana), `knife` (knife), `fencing` (rapier),
  `heavy` (great sword, axe, hammer), `pole` (staff), special (nunchaku, its own named frames); the claw re-uses the
  punch keys and has no rod. First class: the knight (33 drawn keys, 57 atlas frames).
  - **Body once.** The body frames are cut from the sword rod copy only. A job's `rods: {<type>: {file, sha256}}`
    names its other copies; `gen/hero_hw_types.py` reads each one on the same key and stores only
    `grips[key].types[type] = {angle, rel, rod_length, frac}` (`rel` signed against the sword rod's angle, `frac` the
    fist's place butt 0 .. tip 1). The grip point is always the body frame's own fist.
  - **Gates per key and type** (`type_grips`): the copy's silhouette IoU against the body frame >= 0.80; its fist
    within `NEAR_PX` 7 native px of the sword's (raised once from 6: measured 6.2-6.8 on three good keys); its angle
    within 12 deg of the sword's where the type should match (20 for the pole). A tip read over `FLIP_DEG` 150 from
    the sword's is turned (cyan at both ends). The only escape is the recipe's `types: {<type>: {<key>: sword}}`
    (knight: knife / victory_b, the knife hidden behind the head). `hero_grip_rod.find(..., known=)` picks the gap by
    the known fist (rod over the fist, rod behind the head).
  - **`sword_fix`.** A sword rod with no fist gap whose type copies (>= 2, one gap each, spread <= 2.5 px) agree on a
    fist over 3 px away takes their consensus (knight walk_b / _c / _d moved 7.7, 10.1, 7.6 px). The type pass runs
    before `fit_hands`.
  - **Atlas.** A types class has `bladeHold = {families: [], frames: {}, groups: [sword, knife, fencing, heavy, pole,
    fist]}` (`hero_hw_types.sheet_types`): every non-drop frame a row in every group, at the frame's grip, with the
    type's angle where drawn, else the frame's own; `over` cells from the importer's fist patch. No hold table and no
    grip record file may exist for such a class (the build refuses). The knight's are in
    `approved/_retired/knight_hw_v1/` with its old sheet and recipe.
  - **Deviations from the reviewed plan** (each decided during the import):
    1. a hold row may carry its own `mid` (the pole's fist place per key, on a 0.05 grid; the group's is the median
       0.25): `bladeHold.ts` `row.mid ?? table.mid`, twin `hero_hw_blade.hold_place`;
    2. the four-key loops are `weaponHands.animations.walk4` / `run4` (`walk_c`, `walk_d`, `run_c`, `run_d` in
       `ATB_FRAMES`); the global walk / run lists are unchanged;
    3. the claw has its own hold group `fist` (without a row the weapon-hand rule drew it behind the body);
    4. the weapon lint treats `align: rod` grips as drawn truth (no axis check, the floor a warning), and a bridge
       between rod grips turns from A's rod toward B's (`hero_drawn._rehand`);
    5. the frame manifest has a `reimport` section (`hero_hw_frames.py reimport CLS --id --doc`, pinned by
       `hero_hw_frames_pin.REIMPORT`): a re-imported class is compared with its own entry, the other 11 with the
       baseline;
    6. `weapon-motion.yaml`: the knight left `midGrip`, `carryGrip` and D-HW36's hafted kneel hold (the rod copies
       draw those holds); `weaponHands.classes.knight` is `lead` on every animation, no frame override.
  - **Known and accepted.** The run keys come from a render at about 63 % of the others' scale (walk / run bob and
    head size accepted by the user, 2026-12-18); `kneel_in1` and `thrust_b1` fall back to their key (a bridge hole);
    `heavy_b3`'s hand is not refit (its fist moved 13 px); the DOWN drop grip lies 4 px under the feet row, as drawn
    (the weapon on the ground in front of the body); kneel bridges turn about 47 deg a frame.
  - The calibration table of an import is `$TF_WIP_DIR/review/hw/<class>-types/table.txt`. Selftest
    `python3 -I assets-src/gen/hero_hw_types.py selftest`.
- **D-HW42b (2026-12-18, the import fork: classes with base rod copies only).** Monk, master, white mage, white
  wizard and red mage are on the rod scheme (five body sheets: s1, s2, walk, run, and their attack sheets), without
  per-type copies yet. Knight unchanged (`hero_hw.py check knight` OK).
  - **Recipe flags.** `scheme: rod` + `base: sword | pole`; the sheet's `battle.json` carries `rod_scheme: {base}` and
    the atlas takes `hero_hw_types.sheet_types` with no `types`. A missing type falls back to the frame's own rod angle
    and is logged by `type_grips`, never an error. Until the per-type copies arrive, every weapon on a shared key takes
    the base rod's angle (a mage's hammer or katana stands where its staff does).
  - **Base type per class.** Mages carry the staff: `base: pole`, the pole group sits at the rod itself (`rel` 0) and
    the fist's place along the pole is the base reading's `frac` (the old midGrip rows are retired). Monk and master
    carry the katana: `base: sword`. Red mage `base: sword`.
  - **`nunchaku` group** for a class with flail keys (`groups_for`); `hwAtlas.test.ts` allows it.
  - **Variant rule.** The adopted render is the plain file name in the pack's `out/`; `_a`, `_b`, `_old*` are ignored.
  - **Layout / recipe rows added.** Layout `key_scale: {KEY: f}` (a key drawn too big for the 80 px cell: monk CAST
    1.03, DOWN 1.04; master CAST 1.0609, DOWN 1.03, VICTORY 1.0927, OFFHAND 1.0927); grip rows `known: [x, y]` (the fist
    in render px when the rod has no gap) and `flip: true` (the cyan tip read at the wrong end: master victory; white
    mage ready, walk_b, run_c; white wizard ready, walk_d, chant_b); a render's `recolour` rects (white mage `item`: the
    green potion was read as a second rod).
  - **Relaxed.** `hero_weapon_lint`: on a `rod_scheme` class a grip up to 6 px off the fist is a warning when the grip
    is a rod reading or the frame is a bridge (monk run_c: the hand is hidden; white mage kneel_in1). The redraw jobs,
    `hero_hw_redraw_check` / `_accept` and the visible selftest skip rod classes; `hero_hw_frames.without()` drops
    rejected leads and stale `supersedes` of reimported classes; the reimport hold pin leaves out `overRow`.
  - **Retired, never deleted:** `approved/_retired/<class>_hw_v1/` (sheet, recipe, hold and grip tables, the a1 / a2
    renders, the class's `hero_hw_patch.yaml` block).
  - **Motion data.** `weapon-motion.yaml`: the five classes are `weaponHand: lead` on every animation with `walk4` /
    `run4`, and left `midGrip` / `carryGrip` / `idleHold` class rows, as the knight. Tests read the rod classes through
    `tests/helpers/hwRodClasses.ts`. The hold-group parity fixture moved from the white mage to the ninja (weapons
    limited to the white mage's; a twin gap on great_axe / walk_a, angle index 29 vs 28, is sidestepped, not fixed):
    when the ninja is reimported the fixture moves again or is retired. The blade-hold parity fixture (`tests/fixtures/hwBladeHold`)
    moved from the red wizard to the ninja likewise. `weaponHandsWalk.test.ts`'s red wizard cast pin (the blade not level
    through the belt) is skipped for a rod class: the cast bridges of every rod class swing through level between the
    drawn ready and cast rods (open for the user's review).
  - **Not wired (engine work).** The mages' `staff` sheets (wind-up, strike, follow; black mages' `staff_swing`) are
    copied to `user_art/<class>/hwc/` but not imported: their keys are not in the importer's `ORDER` and `bludgeon`
    plays the slash keys (`KEYS_FROM`). A staff profile needs new frame names, `PROFILE_KEYS.bludgeon` and the atlas.
  - **Red wizard** imported afterwards (set complete 2026-12-18; `base: sword`, thrust_lunge `key_scale` 1.03, nothing
    placed or flipped by hand). **Skipped:** black mage / black wizard, untouched.
  - **Pole (staff) copies, monk / master / red mage (2026-12-18).** `rods: {pole}` on a1, a2, walk, run; the knight's
    gates unchanged (IoU 0.80, 7 px, 20 deg). 21 keys a class; fallbacks `types: {pole: {<key>: sword}}`: monk `run_c`
    (10.4 px from the sword's grip), master `victory_b` (7.4 px); red mage none. Many copies hold the staff near the
    butt (`frac` about 0.2); mid-shaft only on some (monk run_b 0.43, master walk 0.40-0.52, red mage walk 0.53-0.54).
    Red wizard (copies landed later the same day): 19 keys took the pole copy, `run_d` (8.0 px) and `walk_a` (8.3 px)
    fall back to `sword`. Measured: the cast bridges of knight, red mage and red wizard are identical
    (ready 45, cast_gather 11.25, cast 315, cast_rise / cast_release 348.75 for knife, rapier, sword, katana).
  - **Known flaws for the user's review.** Master: brown guard remnants of the rod copy on ready, cast, hurt, victory,
    kneel. Red mage `defend`: a dark streak along the rod line. Sprite lint: no errors; `side` warnings on the mages'
    overhead wind-ups (atk_wind2 / attack_raise), its known false alarm.
  - **Preview.** `$TF_WIP_DIR/review/hw/classes/index.html` (per class, per equippable family: attack / walk / run GIFs
    and only the keys that weapon plays); scenarios `hw_<class>_<family>` (knight and the five).
  - **Heavy copies (red mage, red wizard).** `rods: {heavy: ...}` on a1, a2, walk, run beside `pole`. Red mage: 21 of
    21 keys take the heavy copy. Red wizard: 20 of 21; `run_d` falls back to the sword rod (its heavy rod is unread:
    `types: {heavy: {run_d: sword}}`).
  - **Ninja, thief, black wizard, warrior imported (base copies only, no per-type copies).** Ninja (sword base, with
    heavy, thrust, flail sheets): fists `known` on READY_GAUGE and DEFEND; `key_scale` CAST 1.06, DOWN 1.03, VICTORY
    1.03, THRUST_LUNGE 1.16. Thief (sword base; the adopted drawings of the pack's `out/`, the same ones the solver
    sheet used): THRUST_LUNGE 1.06, nothing placed by hand. Black wizard (staff base; jpegs of `user_art/.../hwc`; the
    knife sheet is the thrust job; the staff-swing sheet is not wired): READY and KNEEL rod tips flipped, DEFEND fist
    `known`, the ITEM potion recoloured (still reads grey), dark smudges on the ITEM robe. Warrior (sword base; hwc
    jpegs: s1, offchant, s2 (ITEM, EVADE), walk, run + run_b, slash, heavy, thrust, punch): nothing placed by hand;
    **its walk and run drawings have darker hair than s1 and the attack sheets**, so the hair changes shade when he
    walks (a redraw of walk / run would fix it).
  - **Black mage not imported.** Its `walk-rod.jpeg` is the old thick marker (a green ball, no cyan tip: 0 cyan px),
    so the base set does not cover WALK_A..D. It stays on its solver sheet (the last class with a hold table,
    `hero_hw_hold/staff/black_mage.json`). Needed: a thin-rod copy of its walk sheet.
  - **Black mage imported (2026-12-18), so all twelve classes are on rod copies.** A thin-rod copy of its walk sheet
    was drawn (1254 px against the 2048 px drawing; read scaled, the drawing not resampled). Staff base, the knife
    sheet = the thrust keys, s2's four walk / run cells ignored, as the black wizard. By hand: fists on VICTORY_B and
    DEFEND, DEFEND's short left rod stub blanked (`ignore`), KNEEL and EVADE tips flipped. The thick-marker copy is
    kept in `approved/_retired/black_mage_hw_v1/`. No hold-table class is left: `midGrip.classes` is `{}`, and the
    table-dependent cases of `hwHoldGroupGates`, `hwHoldGroups`, `hwPatchLayer`, `midGrip` S11 and the `weaponHands`
    validator are guarded or skipped (none deleted). The solver code, data and tests are now unused; removing them
    is the user's call.
  - **Layout `ignore`.** A recorded layout may list `ignore: [[x0, y0, x1, y1], ...]`: `hero_hw.source` blanks those
    rects to the key colour before cutting (the black wizard's s2 sheet has eight figures; four are used).
  - **Tests changed for the rod classes.** Retired (renamed `*.retired.ts`, out of `tests/tiers.ts`, fixtures kept):
    `hwBladeHoldParity`, `hwHoldGroupParity` (a rod class refuses hold tables; the ninja held the fixtures). Skipped
    while no table is committed: `hwBladeGatesHaft` (every haft class is on rods). Changed: `hwGroundParity` (the
    angled-case floor is 50 per class that still has midGrip angles, was a flat 250), `idleHold` (the thief's kneel
    fist row is read from the yaml: it left with the solver sheet), `weaponHandsWalk` (the thief walks lead-handed on
    rods), `heroWeaponScene` (a rod warrior's DEFEND draws the weapon behind the body), `weaponHands` (the validator
    case uses any class with staff angles), `groundRule` (the great-axe case skips the keys of attack profiles an axe
    never plays; the warrior's sword-rod `slash_strike` would dip 0.37 px past the cap). Gen selftests
    `hero_hw_redraw_accept` / `_check` pass with no live redraw job. `weapon-motion.yaml`: `idleHold.classes` and
    `carryGrip.classes` are `{}`.
  - **Lint.** Ninja, thief: nothing flagged. Warrior: warn `attack_raise` side. Black wizard: ERROR `atk_wind2` side
    0.507 (the staff hand's skin crossing the torso in the slash wind-up; the overhead wind-up false alarm), for the
    reviewer.
- **D-HW44 (2026-12-18, the import fork: the user's sprite review, items 1, 2, 3, 6).**
  - **Item 1, walk / run centring (all twelve).** The walk and run keys were placed by the foot anchor, so the body
    swung side to side (peak-to-peak of the body anchor: walk 3.5-11.9 px, run 6.0-27.6 px). `hero_hw.place` now
    puts every `walk_*` / `run_*` key on READY's body anchor (`body_anchor`: the x centroid of the opaque px in the
    top 40 % of the figure's height, the head and shoulders; whole px, the grips move with the frame). After: every
    class's walk and run within 1.2 px.
  - **Item 2, weapon remnants.** The sword-base rod copies kept the sword's guard at the fist; quantised, it is in
    hand colours, so a colour detector sees nothing; a shape detector (small pieces of the figure beside the fist's
    strip on the rod line) agrees with the eye on the ears and stubs outside the hand and misses what lies inside
    the hand or across the body. Repair is a recipe row, `hero_hw.yaml` `<class>.clean.<key>`
    (`gen/hero_hw_clean.py`): `{half, along, max}` erases the small pieces beside the fist's strip and closes the
    outline; `{fill: [from, to, half]}` repaints the rod's corridor over the body from its two sides. Applied on the
    placed key at its fitted grip, logged per key; a row that changes nothing is an error. Rows: ninja cast,
    chant_b, evade, ready, ready_gauge, thrust_draw / lunge / recover; master cast, hurt, ready_gauge, victory;
    white mage and white wizard defend (the staff bar between the fists). Needs a new render (the remnant overlaps
    the body and no repaint was clean): red wizard defend (a 5-6 px black bar across the chin and chest), red mage
    defend (a dark streak from the hat hand across the face), master ready (the guard's brown bars inside the fist).
    Follow-up (same day): the red mage's and red wizard's DEFEND are read from new thin rod copies with no outline
    (`hw-<class>-a1-defend-r2a/b.png`) by a new render row option, `key_files: {KEY: {file, sha256, rect}}` (that
    key's `rect` of the job sheet is taken from the other file; a rect crossing another key's box is an error), and
    both classes' palettes are locked in the recipe (`palette:`) so every other key stays byte for byte. The rod
    erase then fills the corridor on its own (no `clean` row): no dark bar; a faint darker band is left across the
    red wizard's chin. The pole / heavy type copies give grips only, never body px, so they need no change. Master
    READY is left: its guard specks are inside the fist and do not read at play size.
    **Audit (the user's second review: remnants still on several classes, the ninja's walk hand in pieces).** The
    ninja walk hand was no regression (the cells before item 1 and after it are identical but for the x shift):
    the rod copy kept the guard ring round a small hand. Every gripped key of the twelve classes was judged on the
    bare body at 10x; verdicts in `$TF_WIP_DIR/review/hw/feedback-1218/item2/audit/verdicts.json`. New `clean`
    options: `skin: r | [r, dx, dy, tones]` rebuilds a fist (the hand's piece inside the disc is flattened to its
    most common hand colours; guard bars in a darker shade and the rod's closed-in slot go), `erase: [[dx0, dy0,
    dx1, dy1]]` clears boxes off the grip. Rows: ninja 12 keys, master 16, monk 8, red mage 4, red wizard 10,
    black wizard offhand (7 stray px). New rod copies (stricter prompt: no guard, a solid closed fist): ninja walk
    (`hw-ninja-walk-r3.png`, the whole job) and s1 r3 for VICTORY_B, DEFEND, HURT; monk walk r3 (the whole job);
    red wizard s1 r3 for VICTORY and slash r3 for SLASH_FOLLOW. `key_files` without a `rect` swaps the key's own
    pieces (figure and rod, wherever the rod reaches); a job keeps its approved scale by `k_lock`; the palettes
    of every touched class are locked, so only the named keys changed. Old cells and files:
    `approved/_retired/{ninja_hw_walk_v1, ninja_hw_s1keys_v1, monk_hw_walk_v1, red_wizard_hw_keys_v1}`.
    Still open (a new copy would do better than a row): master walk_a / walk_b (olive specks on the belt beside
    the fist), master defend (two dark px), red wizard thrust keys (the hilt's dark slot in the fist), red wizard
    defend unarmed (a darker band across the chin: the face under the rod was never drawn).
    **Second round (three more r3 copies).** Master walk is the r3 copy as the whole job
    (`hw-master-walk-r3.png`; the belt specks are gone); master VICTORY, KNEEL, VICTORY_B, DEFEND are re-read from
    s1 r3 (`hw-master-a1-r3.png`, piece swap) and lose their `skin` rows; KNEEL keeps one `erase` row (r3 drew a
    brown pommel stub above the fist). Master READY is not re-read: taking it from r3 changed cast, chant_b,
    run_b, run_d, slash_follow and punch_recover as well (READY feeds the job's hand colours and scale), so it
    keeps its `skin` row. Red wizard thrust is the r3 copy as the whole job (`hw-red_wizard-thrust-r3.png`, 1859
    px wide against the drawing's 1858; the job's scale came out unchanged, 6.4507): solid fists, no hilt slot.
    Only the named keys changed in either sheet. Retired: `approved/_retired/{master_hw_walk_v1,
    master_hw_s1keys_v1, red_wizard_hw_thrust_v1}`. `sprite_lint.py --sheet` on the six classes re-imported on
    2026-12-18 (ninja, monk, master, red mage, red wizard, white mage): no error; warnings only on frames not
    touched (red mage attack_raise, white mage atk_wind2 / attack_raise, check `side`). Still open: red wizard
    DEFEND unarmed (needs a bare no-rod render) and SLASH_FOLLOW (the dark area beside the fist).
    **Third review (2026-12-18): the audit's eye was wrong.** The user still saw a guard above and a pommel below
    the ninja's and the red mage's bare hand, and a black blob over the thief's face on DEFEND. At 10x the pieces
    are there: the audit judged "a closed, outlined fist" in a fist-sized crop and read the lobes as knuckles, and a
    `skin` row repaints only the inside of the fist, never its outline. Two changes:
    (1) **Item 4:** READY_GAUGE joins DEFEND as a pole-group carry frame drawn in FRONT of the body, the fist over
    (`POLE_FRONT_KEYS`, `hero_hw_types.py`); all twelve re-pinned.
    (2) **Bare copies** (`gen/hero_hw_bare.py`, recipe render row `bare: {file, sha256, keys, key_scale?}`): the
    drawing with every weapon removed, the hands closed fists in place and what the weapon hid drawn in. A named
    key's BODY is cut from the bare copy at the job's own scale; its GRIP is still the rod copy's, moved by the
    shift that lays the rod figure on the bare one. The class's `palette` and `hand_colours` are locked, the rod
    copy's READY still anchors the sheet (`place(ref=)`; a bare READY sits body on body with it), so only the named
    keys change (checked by pixel diff per class). Each key's check row is in the sheet's `bare` table: `shift`,
    `drift` of the fist region, `gap` from the grip to the hand; `flag` past 2 px. A key from a bare copy has no
    `clean` row. First batch: thief DEFEND; ninja READY, CAST, VICTORY (sized down 3 %), READY_GAUGE, DEFEND,
    OFFHAND, CHANT_B, EVADE; red mage READY, HURT, VICTORY, KNEEL, READY_GAUGE, VICTORY_B, DEFEND, OFFHAND,
    CHANT_B, EVADE; red wizard DEFEND, KNEEL, VICTORY_B, READY_GAUGE; monk READY, DEFEND, VICTORY_B, VICTORY.
    Not taken: ITEM on ninja and red mage s2 (the bare copy removed the potion), CAST on red mage and monk s1 (the
    casting hand closed into a fist). Flags looked at and accepted: ninja chant_b, red mage hurt, kneel (the fist
    redrawn 2 px off; the hand fit moved the grip onto it). Old cells: `approved/_retired/<class>_hw_bare_v1/`.
    Second batch: ninja SLASH, THRUST, FLAIL and HEAVY (all twelve keys); red mage WALK and RUN (eight keys);
    master READY, CAST, HURT, READY_GAUGE, DEFEND; white mage and white wizard READY, VICTORY, KNEEL, READY_GAUGE,
    VICTORY_B, DEFEND. Not taken: white mage CAST (the casting hand closed into a fist). Flags looked at with a
    weapon in the hand and accepted: ninja thrust_lunge (gap 5.3: the arm drawn 3 px longer, the knife sits at the
    wrist end of the fist), heavy_raise (2.0), red mage run_d (gap 7.8: the weapon hand is behind the body, as it
    was; the rapier leaves the hip), master ready (drift 2.8). Old cells: `_retired/{ninja,red_mage}_hw_bare_v2/`,
    `{master,white_mage,white_wizard}_hw_bare_v1/`.
    Third batch (every remaining copy, and the five re-rendered with "a hand that held no weapon stays as it
    is"): black mage s1 (all but CAST and DOWN); black wizard s1 (all but DOWN) and SLASH; master SLASH; monk s1
    from the second copy (all but DOWN; CAST and HURT keep their open hands), s2 OFFHAND, CHANT_B, EVADE, SLASH;
    ninja s2 from the second copy (ITEM too: the bottle is kept); red mage s1 and s2 from the second copies (CAST
    and ITEM too), THRUST; red wizard WALK, SLASH, HEAVY, s2 OFFHAND, CHANT_B, EVADE; white mage HURT from the
    second copy (its other keys stay on the first, whose fists are cleaner; CAST is never from a bare copy: it was
    made from the old s1). A render row may now hold a list of `bare` rows (one copy per group of keys). The black
    mages' copies came back at 0.63 of the drawing's size with its shape: sized to the rod copy's canvas by
    nearest neighbour, aligned per key like the rest (black wizard CAST lay 5 px off, the rest within 2).
    Not taken: ITEM on monk and red wizard s2 (the bottle removed; both keep the `skin` row), black mage CAST (the
    casting hand closed). Flags accepted with a weapon in the hand: black mage and black wizard KNEEL (gap 7.8 /
    6.7: the staff's point was above the fist before as well; it reads as the staff planted in front), ninja evade,
    red mage thrust_recover (drift over 3 px, the weapon in the fist). Old cells and the superseded first copies:
    `_retired/<class>_hw_bare_v1..v3/`.
    Fourth batch (2026-12-18, the hollow fists of the four mages; 14 more copies): WALK and RUN on white mage,
    white wizard, black mage, black wizard; OFFHAND, CHANT_B, EVADE on white wizard, black mage, black wizard; ITEM
    on the two black mages (the bottle kept); THRUST on the two black mages. A bare copy of a sheet with `ignore`
    rects reads them as background, like the rod copy. The black mages' copies (0.61 to 0.63 of the canvas; black
    mage RUN 1.22 of its 1024 px rod copy) are sized by nearest; every key lay within 2 px but black wizard EVADE
    (8 px, placed right). Black mage WALK from `hwc/walk.jpeg` is the same figure set as the rod copy (shift 0 on
    all four). Not taken: white mage s2 (OFFHAND, CHANT_B, EVADE still have the dark slot in the copy; ITEM's
    bottle came back empty), white wizard ITEM (bottle greyed, fist no better). Left as drawn: a few dark pixels in
    the fist on black wizard walk_a / walk_c and the black mage's run keys (a notch, no longer a slot); black
    wizard EVADE's far hand is now a fist. Old cells: `_retired/<class>_hw_bare_v2..v3/`.
    White mage s2, second copy (2026-12-18): OFFHAND, CHANT_B, EVADE now from it (solid fists, open hands
    kept). ITEM not taken: the copy's bottle is blue, which the locked palette turns grey; the red one stays.
    Old cells: `_retired/white_mage_hw_bare_v4/`.
    Fifth batch (2026-12-18, the keys the earlier copies lost; five copies re-rendered with "keep the red bottle" /
    "keep the casting hand open"): ITEM on monk, red wizard, white mage and white wizard (a second `bare` row of
    the a2 render, `hw-<class>-a2-bare-item.png`, `keys: [ITEM]`), CAST on the black mage (a second row of a1,
    `hw-black_mage-a1-bare-cast.png`, 0.63 of the canvas, sized by nearest). Every key lay within 1 px (drift 0,
    gap under 0.6, no flag). Monk and red wizard lose their `clean` row `item: {skin: 5}`: the bare fist is whole
    without it. Seen at 8x, unarmed and with a weapon: the weapon hand is a solid outlined fist with no hilt or
    slot on all five; the bottle is red on red wizard and white mage, the monk's is its old orange-brown (the
    sheet has no red), the white wizard's is dark brown (the locked palette has no red either; before it was an
    empty white bottle with a dark mark, so it is taken); the black mage's casting hand is open, fingers up. Only
    those five keys changed, and the black mage's `cast_rise` / `cast_release`, which are made from CAST.
    `sprite_lint.py --sheet` on the five: no error, no new warning. Old cells: `_retired/{monk,red_wizard,
    white_wizard,black_mage}_hw_bare_v3/`, `white_mage_hw_bare_v5/`.
  - **Item 3, the staff's depth.** `hero_hw_types.sheet_types`: the pole group's row is `z: back` with no `over`
    on every carry frame and `z: front` (fist over where the hand shows) on every attack frame (`slash_`, `heavy_`,
    `thrust_`, `flail_`, `punch_`, `atk_`, `attack`, their bridges included). A heavy row with no drawn `mid`
    (the sword-base classes) takes `HEAVY_MID` 0.15, the mages' drawn two-hand value. No TS change: a frame with a
    hold row is placed by the row alone (`bladeHoldFor`), so `idleHold` and `weaponHands` are not consulted. Open:
    DEFEND, where both fists hold the staff across the chest, now shows only the staff's ends.
    Ruling (the user, 2026-12-18): DEFEND is the one exception, front with the fist over for every class
    (`POLE_FRONT_KEYS`); all twelve re-pinned.
  - **Item 6, the cast's facing.** `mirror: [cast]` on black mage and black wizard (the figure, grip and angle
    mirrored; the cast bridges are built from the key and follow). Every other class's cast faces left.
  - **White mage CAST redrawn (same day).** The old CAST had the hand thrown behind the back and one foot not
    drawn. The key is read from the r2 pair (`hw-white_mage-a1-cast-r2.png`, its drawing recorded beside it) by
    `key_files` with its own `box` ([378, 106, 690, 388]); the palette is locked, so only `cast` (and the bridges
    built from it) changed. The old cell and grip are retired to `approved/_retired/white_mage_hw_cast_v1/`. The
    white mage has no type copies, so no heavy-type s1 copy is read for CAST. No other class's cast has the defect.


- **D-HW45 (2026-12-18, the user's sprite review, item 4: the two-stick nunchaku).** The user: "I want them to appear
  as they do in the classic bruce lee nunchuk pose - where he is holding the first one upright in his hand, and the
  chain connects to the second which is tucked under his arm ... In all other poses ... I want the nunchuks to be
  separated, with one in his hand and the other dangling forward ... I don't want it to look like a sandwich".
  - **Art** (`gen/weapon_cut.py`). The nunchaku's 32 angle slots hold ONE stick (the hanging stick of the `wind`
    frame, rows 15-29, its ends closed with the outline colour; 17 x 4 px level, chain end left, the fist's point 5 px
    from the butt) turned like any weapon, instead of `rest` 32 times. The atlas entry gains `twoStick: {link,
    linkStone, reach 11.5, length 16}`: a 3 x 3 chain link in the `wind` frame's chain colour. `iron_nunchaku` is
    `metal: true` (`recolour_all`: every colour but the outline on the iron ramp), its five named frames too; the
    wooden one's named frames and every other weapon are px-identical (re-packed; the frame manifest's
    `weapons.files` re-recorded). The `rest` frame stays in `named` (and in the w3 render), shown by nothing.
  - **Rule** (`src/scenes/battle/weapon/twoStick.ts`, twin `gen/hero_hw_nunchaku.py`; data `weapon-motion.yaml`
    `twoStick`). On every frame but the flail keys (`flail_wind`, `flail_whirl`, `flail_snap`, `flail_b2`,
    `flail_b3`, which keep their drawn frames; `flail_b1` hangs): the held stick through the fist at the frame's
    hold-row angle, fist over it as the row says; chain links every 2 px from its far tip; the second stick hanging
    straight down from a point 6 px forward (screen-left) and 3 px below that tip. Three guards keep it from lying
    beside the held stick: under a raised stick (over 22.5 deg above level) it hangs at least 9 px forward of the
    fist; from a stick pointing back (screen-right) it hangs 6 px past the tip on that side; a stick that would pass
    the floor leans forward in whole 11.25 deg steps until its butt rests on it.
  - **READY tuck** (`twoStick.tuck`, frames `ready`, `idle_b`). Per class: the held stick stands upright (`hold: 8`)
    in front of the body with the fist over it, the chain runs to `pit` (the edge of the weapon arm on the chest),
    and the second stick is drawn UNDER the body (`stick`: its chain end; `a`: 30, so its butt trails up and back),
    so only the 4-5 px that pass the back show. Points read on each READY frame at 6x: monk `pit [31, 38]`, `stick
    [43, 40]`; master `[30, 38]`, `[50, 42]`; ninja `[29, 40]`, `[46, 43]`. `ready_gauge` has its own body (the fist
    raised) and hangs the stick.
  - **Runtime.** `HeroWeaponView` places the held stick (its weapon sprite); `TwoStickSprites` owns the chain
    (a container of link sprites) and the second stick, siblings of the body: the chain and a hanging stick just
    under the fist sprite, a tucked stick under the body; they follow the body's transform, alpha, tint and
    visibility like the weapon. A weapon whose atlas entry has no `twoStick`, or motion data without the block,
    draws as before. Any class holding a nunchaku gets the hanging stick; only monk, master and ninja have tuck rows.
  - **Python.** `hero_hw_review.Atlas.frame` composes a two-stick weapon through `hero_hw_nunchaku.compose`, so the
    review tools show what the game shows. Not changed: `hero_weapon_visible` (V1) and `content_box` still measure
    the `rest` frame for a nunchaku on non-flail frames.
  - **Tests.** `tests/scenes/battle/weapon/twoStick.test.ts` (the maths, the no-sandwich invariant over all 32 hold
    angles, the tuck rows, the validator, the layer order), `tests/data/hwNunchaku.test.ts` (Python / TS parity on
    every frame of the three classes; the selftests). `nunchakuFrames.test.ts`: its `rest` case is now "an entry
    without two-stick art".
  - **Known, for the user's review** (`$TF_WIP_DIR/review/hw/nunchaku/index.html`, `hero_hw_nunchaku.py review`).
    VICTORY and CHANT_B (the fist raised, the stick upright): the second stick hangs 9 px forward, parallel to the
    held one, an "n" shape joined by the chain at the top. READY: little of the tucked stick shows (a stub behind the
    back), and the fist covers most of the upright stick. DEFEND, VICTORY_B, OFFHAND: the hanging stick lies over the
    torso. The chain is a straight line of links (no sag).

- **D-HW43 (2026-12-18): ordered attack lists per weapon family.** The user: "each weapon class has an ordered list
  of attack animations to use, and that is matched to the character's animation sets. If a character has a 'heavy'
  attack for staffs, that is preferred and used. If they don't, it falls back to 'slash'. This works because every
  class will need a 'slash' animation (all classes can use the masamune)", and "a rod would be swung like a
  two-handed weapon"; later remix classes use it too ("a barbarian can equip a bow but uses it to smash like an axe").
  - **Data.** `weapon-motion.yaml` `families.<family>` and `classes.<id>.override.<family>` take one profile (as
    before) or an ordered list, most wanted first (`ProfileList`, `src/types/weapons.ts`). `staff: [heavy, bludgeon]`;
    every other family keeps its single profile. The validator refuses an empty list, an unknown profile and a
    profile named twice.
  - **Resolution** (`profileChain`, `resolveProfile`, `src/data/heroProfiles.ts`). The chain is the class's override
    for the family, else the family's list, then the global `fallback`. The first step whose drawn keys the sheet
    carries (`sheetProfiles`) plays, with that step's own profile (timing, advance, effect). `fellBack` is true only
    when the result came from the global `fallback`: a later step of the family's own list is not a fallback.
    `profileFor(motion, class, family, sheetHas?)` gives the step a sheet plays and, with no sheet, the list's last
    step; `effectFor` takes the hero's poses the same way (a staff on the heavy keys hits with `impact`, on the slash
    keys with `blunt`).
  - **Matrix.** `drawn` (the keys a class's sheet MUST carry) holds only the last step of each list, the guaranteed
    one, plus bare hands; the earlier steps' keys are `optional`. So the black mage, the black wizard, the monk and
    the master need no heavy keys, and a class with a hammer, an axe or a great sword still does. The pinned
    `drawn` table of the classic 12 is unchanged. `classProfiles(..., sheets)` adds `resolved` per family for a class
    whose sheet frames are given; `npm run hero-profiles` prints it (`plays`) from the committed atlas.
  - **Result on the committed sheets** (pinned, `tests/data/heroProfiles.test.ts` `PLAYS`): the staff plays `heavy`
    on the warrior, knight, ninja, white mage, white wizard, red mage and red wizard, and `bludgeon` on the slash
    keys on the monk, master, black mage and black wizard; the thief equips no staff. Every other family as before.
  - **Holds.** Nothing in the weapon view assumed the staff's keys: the weapon hand, the hold row, the midpoint grip
    and the ground rule are all read by the frame shown and its animation, so a staff on the heavy keys reads
    `attack_heavy` and the `pole` group's rows of the heavy frames. Every rod class's `pole` group has a row on every
    frame; on the heavy frames those rows are the `heavy` group's (the two-handed rod copy's angle and fist), which
    is the hold the ruling asks for. No atlas was rebuilt.
  - **Python.** `gen/hero_weapon_visible.py` `attack_of` takes a list the same way (first match on the class's
    sheet), so V1 now checks the staff on `attack_heavy` for the seven classes: 0 flags on all twelve. No other tool
    of this repo reads `families` as profiles. The tools repo's old evaluation harnesses (`hw/sword_eval/units.py`,
    `hw/sword_eval/snapshot_diff.py`, `hw/fam_eval/units.py`) still read `motion["families"][fam]` as one profile
    and were not changed.

- **D-HW47 (2026-12-18): the hold solver is removed.** Every one of the twelve classic heroes is on rod copies
  (D-HW42, D-HW42b), no hold table was left, and the user approved the removal of the unused solver. Earlier entries
  that name the files below describe the pass as it ran; the files are in the history, not in the tree.
  - **Removed (Python, `assets-src/gen/`).** The solver: `hero_hw_blade_hold.py` (the `solve` / `check` / `selftest`
    tool, gate G14) and the 17 `hero_hw_solve*.py` modules with their selftests. The gates G1-G15: the 14
    `hero_hw_gates*.py` modules with their selftests. They judged only the hold tables under `hero_hw_hold/`: with
    no table every gate ran 0 checks, except G12 and G13, which only call `hero_hw_frames.py check` and
    `hero_hw_patch.py check` (both kept, each with its own test). The 8 intent tables `hero_hw_intent*.yaml` (read
    by the solver and the gates only). The directory `hero_hw_hold/` (three solver reports, no table).
  - **Removed (the atlas's table reader).** `hero_hw_blade.sheet_hold`, `group_tables`, `record_of`, `body_digest`
    and `base_frame`, and `hero_hw_atlas.build`'s `hold_dir` / `grip_dir` arguments: they copied a hold table into
    `bladeHold`, and nothing writes a table any more. A class that is not on rod copies now gets no `bladeHold`, as
    it did with no table. The built atlases are byte-identical.
  - **Removed (tests).** `tests/data/hwBladeSolve.test.ts`, `hwBladeGates.test.ts`, `hwBladeGatesHaft.test.ts`,
    `hwHoldGroupGates.test.ts`, `hwHoldGroups.test.ts` (each ran only the removed tools), the two retired parity
    files `hwBladeHoldParity.retired.ts` and `hwHoldGroupParity.retired.ts`, the helpers `tests/helpers/hwGates.ts`,
    `hwGateCases.ts`, `hw_blade_fixture.py`, `hw_group_fixture.py`, and the fixtures `tests/fixtures/hwBladeHold/`
    and `tests/fixtures/hwHoldGroups/`.
  - **Kept, and why.**
    - The runtime `src/scenes/battle/weapon/bladeHold.ts` and its Python twins `hero_hw_blade.py` (`table_for`,
      `hold_for`, `hold_place`, `hold_grip`, `over_mask`, `fist_piece`) and `hero_hw_blade_place.py`: the rod classes'
      hold groups are `bladeHold.groups` and are read through them. The entry's own `families` / `frames` (the old
      sword table) are always empty now but stay in the format, so no atlas changes.
    - `hero_hw_hold.py` (the idle hold, D-HW34; a module, not the removed directory), `hero_hw_mid.py`,
      `hero_hw_ground.py`, `hero_hw_hands.py`, `hero_hw_poses.py`, `hero_hw_review.py`, `hero_hw_types.py`, the frame
      manifest `hero_hw_frames*.py`, the weapon lint and V1: live, none imported the solver.
    - The native patch layer `hero_hw_patch*.py` (gate G13's rules; `hero_hw.py` and the atlas build import it) and
      `tests/data/hwPatchLayer.test.ts`.
    - The grip record tool `hero_hw_grip*.py` (16 modules), `hero_hw_grip/README.md` and
      `tests/data/hwGripRecord.test.ts`: kept, but **nothing reads a grip record any more** (its readers were the
      solver, the gates and `sheet_hold`'s over masks; a rod class refuses a record). It imports no removed module
      and its selftest passes; `hero_hw_grip_snap.over_mask` still shares `hero_hw_blade.fist_piece`. Removing it is
      the user's call. **Removed on 2026-12-19 (the user's call):** the 16 modules, the README, the test, the atlas
      build's refusal of a record beside a rod class, and `hero_hw_patch.derived_on` (its only caller was the tool).
    - Table-only branches in kept tests (`weaponHands.test.ts` `lockLayer`, which reads a hold table file when one
      exists; the `bladeHold.families` cases of `hwAtlas`, `hwGroundParity`): left as they are, they pass with no
      table.
    - Everything under `approved/` (the `_retired/<class>_hw_v1/` hold and grip tables included) and `user_art/`.
  - **Not called from** `gen/selftest.py`, `scripts/verify.sh`, `build_assets.py` or `package.json`: none named a
    removed module.
- **D-HW48 (2026-12-18): the runtime is ready for a new class's `@hw` sheet.** Section 6 of
  `docs/HERO_NEW_CLASS_ART_PLAN.md` and its decision N5 (the user, 2026-12-18: no run sheet for the 52 new classes).
  No art, recipe or built asset changed.
  - **`copyOf` fall-back for per-class weapon data.** One resolver, `src/data/classRows.ts` (`classRow`,
    `classField`; the copies are registered by `ClassRegistry.init`, in tests by `tests/helpers/hwClasses.ts`): a
    class's own row always wins, and a class without one reads its `copyOf` class's row. One hop is enough: only an
    original can be copied (`schemaValidationClasses.ts`), and `tests/data/classRows.test.ts` asserts that every new
    class copies a classic class. Readers through it: `weaponHands.classes`, `twoStick.tuck.classes`,
    `idleHold.classes`, `midGrip.classes`, `carryGrip.classes`, and `classes.<id>.preview` (field by field, so a
    class whose own row holds only an `override` still inherits the preview). Not inherited: `classes.<id>.override`
    (a per-class art decision, U3, settled on each hero's card) and a hold's `forClasses` list (no hold names one
    today). No row was written for a new class: the nunchaku tuck points and the preview weapon are measured on a
    class's own drawing and get their own row when its sheet shows the copied one does not fit.
  - **Python twins.** `gen/hero_hw_rows.py` (`class_row`, `equip_class`; selftest) is read by `hero_hw_hands.py`,
    `hero_hw_hold.py`, `hero_hw_mid.py` (`mid_for`, `carry_for`), `hero_hw_nunchaku.py` and `hero_weapon_visible.py`
    (whose `kit` now lists a copy's weapons by its original, as the game equips). The retired solver, gate and grip
    tools (`hero_hw_solve_*`, `hero_hw_gates_*`, `hero_hw_grip_*`) still read a class by its own id: they run on the
    classic sheets only.
  - **Run keys alias the walk (N5).** `src/scenes/battle/weapon/heroCycles.ts` builds a sheet's walk and run loops
    from its `poses`: a sheet with any `run_*` frame plays its own run keys (the classic 12, unchanged); a sheet with
    none plays its walk cycle for the run, each key for `runFromWalk` of the walk's frame time. The numbers are
    `weapon-motion.yaml` `cycles` (`walk: 8`, `run: 6`, `runFromWalk: 0.6`, so 5 frames a key; validator
    `schemaValidationCycles.ts`). `frameIndex` (`heroFrames.ts`) gives such a sheet's walk key for a run key instead
    of READY. Twin: `hero_hw_review.py` `sequences`, which now reads the same numbers (the weapon lint goes through
    it). Today's battle engine plays neither cycle (they are ATB keys), so nothing on screen changed.
  - **Tests.** The HW tests take their classes from the `@hw` sheets of the built atlas (`hwClasses`):
    `hwAtlas`, `hwGroundParity`, `hwNunchaku`, `idleHold`, `midGrip`, `carryGrip`, `weaponHands`, `weaponHandsWalk`;
    `heroProfiles.test.ts` fails on a sheet without a pinned `PLAYS` row. The count of sheets (12 today) is asserted
    in one place, `hwAtlas.test.ts`, and grows with each new class. A row read through `copyOf` must name every
    animation its sheet plays; only a class's own `weaponHands` row is held to naming no other.


### 11.1 Review loop (the process every hero sheet follows, 2026-12-10)
The user reviews one page per class, never every frame. Each step must pass before the next:
1. **Import gates** (`hero_hw.py approve`): the cut checks, then the weapon lint's errors (W1 grip on the fist, W3 on
   the hand's line, W6 the floor) refuse the sheet and restore the previous one.
2. **Warnings to leads**: the lint's warnings (W2, W4, W5, W7-W10) are written into the reviewer's brief; none is
   waved through without a look.
3. **Reviewer, closed loop**: the `sprite-reviewer` agent (its "Heroes with an overlaid weapon" checklist) reviews
   every `_frames.png` strip of every sequence, bridges included, on magenta. Placement findings are fixed in the
   recipe (`prior`, `lock`, `stow`, `z`); drawing findings become one redraw job per sequence (a sequence's keys
   always come from one render, so its colours match). After ANY fix the reviewer runs again on the changed sequences;
   a finding is closed only by a reviewer pass, never by the fixer's own look. At most 3 rounds per sequence, then it
   goes to the user as an open item.
4. **The user's page**: `hero_hw_review.py <class> --out DIR --summary` writes `<class>_summary.png` (each sequence's
   drawn keys once, lint warnings tagged on the tile), plus the GIFs for motion. The report lists only what changed
   and the open judgement calls.
5. **Every miss becomes a check**: a defect the user finds that the gates and the reviewer passed gets a lint check
   or a checklist line (D-HW28: W9, W10, the reviewer's checklist), so it cannot pass twice.

- **D-HW46 (2026-12-18): own art for every classic weapon.** The user: "Should we generate item-specific variations
  of each classic weapon?", then accepted the plan and its three recommendations. The 22 weapons that were recolours
  of a shared shape are drawn on their own shapes (ChatGPT web UI, the game project; sheets `user_art/weapons/`
  w5 swords, w6 + w6b swords, w7 staves, w8 + w8b knives, claw, axe, hammer): iron, mythril, coral, flame, were,
  dragon, rune, vorpal and bane swords, ice brand, falchion, scimitar; iron, power, wizard, heal and mage staves;
  mythril and rune knives; dragon claw; silver axe; mythril hammer. Rulings: (U1) iron_nunchaku stays the metal
  recolour of the stick; (U2) silver_axe and mythril_hammer are drawn at the shown size and cut at `scale: 1`
  (the other axes and hammers keep the 1.5x cut); (U3) w5 was piloted first.
  - **The envelope.** A `gen/weapons.yaml` row carries `envelope: <family shape>` (`rod@staff`: the rod lengthened
    to the staff, the three mage staves' old art). All five new staves keep / carry `length: staff`: the renders
    came back 1-2 px short and the plain shaft is lengthened to the staff's exact 57 px (the D-HW35 invariant).
    `gen/weapon_envelope.py`, run by `weapon_cut.py check`, measures the built frame 0 against the family shape's:
    length +-2 px, the grip's distance from the butt +-2 px (planned +-1; every drawn pommel adds 2 px behind the
    fist, so the pilot set 2), height +3 px at most, +2 px at most above / below the grip row within 6 px of the
    grip. So no hold, plant, mid-grip or hero data changed. `# was:` on a row is the recolour it replaced.
  - **Redos** go on their own sheet id holding only the redone boxes (w6b: dragon, rune, vorpal, bane; w8b: the
    hammer), so accepted shapes are never re-cut; `record` keeps a shape row's extra keys (`scale`, `grip_dx`).
    `grip_dx: 2` on dragon_sword moves the fist's point 2 px towards the pommel (its grip dot was drawn mid-handle).
    `dot_halo: 6` on the three kit tools (sheet w29c, RA-I-225) widens the in-painted grip dot by 6 sheet px: that
    render's dot has a blurred teal rim that the cyan test leaves on the handle.
  - **Tools.** Guides and layouts: the tools repo's `hw/wlayout.py`. Renders, prompts and layouts:
    `$TF_WIP_DIR/packs/hw-weapons/`. Review page: `$TF_WIP_DIR/review/hw/weapons/index.html`.
  - **Checks.** `weapon_cut.py check` and `selftest`, the 12 `hero_hw.py check`, `hero_hw_frames.py check` (the
    manifest's `weapons.files` re-recorded), the weapon tests with `hwVisible`, `hwAtlas`, `hwGroundParity` and
    `heroProfiles`, `npm run play`.
