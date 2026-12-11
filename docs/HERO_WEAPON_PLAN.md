# Pass HW: hero redraw, ATB keys and classic weapon visuals (rev 3.1, 2026-12-10: Momus reviews 1-3 folded in; review 3 OKAY)

Two goals in one redraw, so no hero is drawn twice:
1. **ATB-ready hero sheets.** Every hero gets the Tier 1 keys of `terminal-fantasy-tools/specs/atb_art_framework.md` section 3.
2. **Classic weapon visuals (option B1).** A hero is drawn with an empty grip, and the equipped weapon is a separate
   sprite at the hand. A warrior holding a staff swings a staff, a monk with nunchaku whirls them, and a thief stabs
   with a knife. Each weapon family has its own attack motion.

The pilot is the classic 12 (six pairs). These are the last Gemini hero sheets, and they are the classes whose FF1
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
| U8 | Plan approved; open questions 1-3 taken as recommended (weapon in every holding pose; P4 walk sheets yes, after P3; FF1's equip lists kept). All three are two-way doors | user 2026-12-10 |
| S2 | The user signs off the new look and the motions in the browser before P2, the warrior / knight first (P1) | art-join rule, U4 |

## 1. What exists today (measured at 05d0519c)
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
- **Data.** `items.yaml` has 43 FF1 weapons with no family field. `usableBy` lists only the 12 classic classes, and a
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

**z comes from the layout guide, not from measurement.** The guide of each job marks every cell's grip as
`front`, `back`, `two_hand`, `drop`, `guided` or `none`, drawn from the old sheet's pose and the profile's intent; the
importer records it.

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
- **How they're drawn.** On ChatGPT sheets at the hero's native scale, facing left, horizontal, on magenta, with the
  same cyan / yellow marker at the hilt (it gives the grip point and the blade direction).
- **Nunchaku.** It has 5 drawn frames, each with its own grip point, not rotated: `rest` (folded, for every
  non-flail gripping key), `wind` (`flail_wind`, `flail_b1`), `whirl_a` / `whirl_b` (alternating every 3 frames on
  `flail_whirl`), `snap` (`flail_snap`, `flail_b2`, `flail_b3`).
- **Recolours.** Every other weapon is a recolour of its shape, one or two 15-bit ramps per weapon (the NES way, as
  in `monsters.yaml` variants). A **stone** ramp per shape covers the stone status (2.9).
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
- `http://localhost:5180/?mute=1&weapons=1&scenario=hw_weapons`: the warrior cycling every FF1 weapon;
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
   strict FF1 look)? **Recommended: every gripping key**, so the hero shows what is equipped.
2. P4: redraw the classic 12's walk sheets too? **Recommended: yes, after P3.**
3. A knight can swing a staff (FF1's lists). Accept it? **Recommended: yes.**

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
- **D-HW22 (stowed).** `item` shows no weapon (its gripping hand holds the potion; FF1 shows none on Item either).
  A grip override may set `z` (warrior `thrust_draw`: `z: back`, the blade behind the body, the user's note).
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
