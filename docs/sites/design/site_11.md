# Site 11 (cs11): the Basilisk Mire, design sheet (CS-3, lesson L7)

Band B4 on both maps (S12-S14 in the atlas). Tier 2 by its row: a fen (60x46) and a sunken temple (44x36), 8 chests.
One mechanic: **gaze corridors crossed behind cover** (D-CS9: hazard rects with cover outside them), made readable and
worth respecting by a blink: the statues' eyes open and shut, and the gaze hurts only while they are open. Plan rows: 7.1
site 11, 9.4. Atlas: section 4 site 11, section 5 (Druid: Serpent shape from the Basilisk; Beastmaster: carry an
unbroken egg from the temple's brood pool to the fen's warm shallows).

**Status: approved (user, 2026-12-08)**, every recommendation accepted (index Q1-Q12).

## 1. Concept and story

West of the Giant's Tunnel, on Sarda's wet coast, a lake has silted into a fen. The fen-folk who lived there before
Melmond carved basilisks as wardens and set them along their causeways with eyes of green glass; a basilisk's gaze kept
thieves off the road to their temple. The fen-folk are gone and the temple has half sunk into the peat, but the wardens'
eyes still open and shut, and the living basilisks have come back to nest in the temple's flooded halls. The oldest of
them, Stonegaze, lies on the temple's sunning stone among the stone shapes of everything that ever met its eyes.

Sarda (S12, his cave on the same cape) knows the fen: "The fen-folk's wardens still watch the causeways. Wait in their
blind side till the eyes close, then go."

## 2. Where it is and how it is reached

- **Door.** The fen's edge on the north-west shore of the cape's lake, about (15, 158): a reed-gap icon (job
  `cs3-mire`: `mire_reed_gap`) over grass, the lake south of it, the cape's west forest beyond. Spot `ert_s_mire`.
  (The plan's "south of the giant's tunnel's east mouth" is replaced, index Q5: that ground is Melmond's side, 45-64
  steps from town, nearer than the Vampire's cave and within a few cells of it; the river pocket south of the east
  mouth is walk-unreachable.)
- **Approach.** The cape is reached only through the Giant's Tunnel once the giant is fed (`TITAN_FED`, S12), or by
  airship later. From the giant's west mouth: **23 steps** north-west over the cape's grass (measured). Chebyshev 12 from
  the west mouth, 41 from Sarda's cave: never on either's screen.
- **Why the difficulty fits.** Boss level **L16**. The site sits past the S12 story gate (the giant) on the way to Sarda
  (S12's band [15, 17], top 17); the Lich (S13, top 19) is deeper still in the Cavern. L16 is a step below the band top
  for a site this close to the tunnel. It is the wave's hardest site and the last one in story order.
- **Clues** (L5):
  - Sarda (`ert_sarda`) gains a line (after `TITAN_FED`): the one quoted in 1;
  - `melmond_giant_hint` gains a tail: "Past the giant, on the wet side, there's a fen the old folk carved up with stone
    lizards. Folk who went there came back stiff as statues, if they came back.";
  - a look cell at the reed gap: "BASILISK MIRE. A fen-folk boundary stone: an eye, and under it a closed eye.";
  - `sites.yaml` `clues`: `{map: sage-cave, npc: ert_sarda, from: [TITAN_FED], says: "till the eyes close"}`,
    `{map: overworld, near: ert_s_mire, says: "a closed eye"}`.

## 3. Floors

`#` ceiling (in the fen: the reed and willow mass seen from above), `F` a face row (the reed wall or the temple's
stone); every wall over a floor is ceiling + 2 faces (L23). Legend:

| Mark | Meaning | Mark | Meaning |
|------|---------|------|---------|
| `.` | peat floor / temple flags | `,` | ground 2: sedge tussock (fen) / silted flags (temple) |
| `~` | open water (blocks; it shimmers, L28) | `=` | boardwalk (bridge planks over water) |
| `S` | a warden statue (standing, 1x2; its eyes open / shut) | `*` | a gaze lane cell (hazard while the eyes are open) |
| `c` | cover: a standing stone or reed hummock beside the lane, out of the gaze | `v` | the stair down into the temple |
| `C` | chest | `B` / `K` | boss / boss chest |
| `A` | anchor | `H` | hint |

### The fen, `ert-basilisk-mire` (60x46)

```
      0         1         2         3         4         5
      012345678901234567890123456789012345678901234567890123456789
   0  ############################################################
   1  ##FFFFFFFFFF################################################
   2  ##FFFFFFFFFF#######FFFFFFFFFFFFFFFFFFFFFFFFFF################
   3  ##....<..H.#######FFFFFFFFFFFFFFFFFFFFFFFFFF################   < the reed gap (world door); H the
   4  ##.........FFFFFFF.......~~~~~~~~~~~~~~~~~~S.#############     boundary stone's hint
   5  ##.........FFFFFFF..c..c.=*=*=*=*=*=*=*=*=*..#############   lane 1: a boardwalk east with the
   6  ##..........................~~~~~~~~~~~~~~~~..##FFFFFF####     warden S at its end staring west;
   7  ######.....,,,,.............~~~~~~~~~~~~~~~~....FFFFFF####     cover: the reed hummocks c on its
   8  ######.....,,,,.....C.......~~~~~~~~~~~~~~~~..........####     north side (one every 4 cells)
   9  ######FFFFF.##########~~~~~~~~~~~~~~~~~~~~~~...,,...C.####   east: the fowler's hut (chest 2)
  10  ######FFFFF.##########~~~~~~~~~~~~~~~~~~~~~~...,,.....####
  11  ######......#####S....~~~~~~~~~~~~~~~~~~~~~~..........####
  12  ######......#####*....~~~~c~~~~c~~~~c~~~~~~~...H......####   lane 2: north-south, warden S at
  13  ######......#####*....~~~~=~~~~=~~~~=~~~~~~~##########          its top; ...
  ..  (rows 14-45: lane 2 runs south down a causeway of hummocks; lane 3 crosses the fen's black pool on
       a long boardwalk to the temple's half-sunk roof, its warden on the roof's ridge staring north up the
       boardwalk; cover stones every 4-5 cells; the warm shallows (beastmaster) at the pool's sunny south rim;
       chests 1 (a drowned cart) and 3 (a heron's nest island off lane 3, reached by a side plank behind cover);
       the stair v down into the temple at the boardwalk's end)
```

Three gaze lanes, each the only way onward: lane 1 (east along the north water), lane 2 (south down the causeway), lane 3
(the long boardwalk to the temple). Each lane's warden stands at one end and stares down its length; cover cells sit
**beside** the lane, out of the gaze (a hummock, a fallen stone, a reed clump), one every 4-5 cells, so a party that
moves on the shut eyes and waits in cover on the open ones takes nothing.

### The temple, `ert-basilisk-temple` (44x36)

```
      0         1         2         3         4
      01234567890123456789012345678901234567890123
   0  ############################################
   1  ##############FFFFFFFFFFFFFFFF##############
   2  ##############FFFFFFFFFFFFFFFF##############
   3  ##############.......^........##############   ^ up to the fen (the boardwalk's end)
   4  ##############.,,,,,,,,,,,,,,.##############   the drowned narthex: ankle-deep silted flags
   5  #####FFFFFFFFF.,,,,,,,,,,,,,,.FFFFFFFFF#####
   6  #####FFFFFFFFF....c......c....FFFFFFFFF#####
   7  #####S*******************************S######   the hall of eyes: two wall wardens (S, wall
   8  #####...c....c.....c.....c.....c...C.#######     reliefs facing the hall from its end walls)
   9  #########.##########################.#######     gaze along the hall; pillars c are cover;
  10  #########.######FFFFFFFFFFFF########.#######     chest 4 in the east bay
  11  ####FFFF.FFFF###FFFFFFFFFFFF###FFFF.FFFF####
  12  ####FFFF.FFFF###.....~~~~...###FFFF.FFFF####
  13  ####.........###..C..~~~~..A###..........###   the brood pool (A = beastmaster anchor: the
  14  ####...C.....###.....~~~~...###....C.....###     eggs); chests 5 (west vestry), 6 (brood pool),
  15  ####.........###............###..........###     7 (east vestry, the site's last chest: gear)
  16  ##########.################.########.#######
  17  ##########..................................   the processional to the sunning court
  18  #####################B######################   B = the boss cell, the court's one arch
  19  ##################FFFFFFFF##################
  20  ##################FFFFFFFF##################
  21  ##################..A..K..##################   the sunning court: the basilisk's stone (A =
  22  ##################........##################     druid anchor), petrified shapes, K = boss chest
  23  ############################################   (rows 23-35: the court's ring of stone shapes)
```

## 4. The route from the door to the boss

1. World: through the Giant's Tunnel (S12) to the cape, north-west to the reed gap.
2. **The fen.** The boundary stone's hint (H). Lane 1 east: watch the warden's eyes, go on the shut, wait in a hummock's
   lee on the open. The fowler's hut (chest 2). Lane 2 south. Lane 3: the long boardwalk to the temple's roof
   (the heron's island chest off it), and down the stair.
3. **The temple.** The hall of eyes (two wardens gazing from both ends, pillars for cover). The vestries and the brood
   pool. The processional to the court's arch: Stonegaze and two cockatrices. The boss chest.
4. Out: back up the stair and across the lanes (the eyes still blink, so the way back is the same care), or EXIT (to
   the reed gap).

## 5. The mechanic: gaze corridors and cover

**What it does.**
- A lane is a `hazards` rect (damage per walking step to every living member, never below 1 HP: the existing rule).
  New in CS-3-M: a hazard may carry `requiredFlag`, and each warden has a **blink clock** in `FieldSites`, which sets
  that derived flag while its eyes are open (in memory, never saved: D-CS22 widened to name hazards). The clock is real
  time: eyes **open 2.0 s, shut 2.5 s, with a 0.5 s flicker before they open**; each warden starts at its own phase.
- Damage **24 per step per member** while open (about 8 % of a L16 fighter's HP, 15 % of a mage's): a party that walks a
  12-cell lane straight through in the open loses 100-290 HP each; a party that waits in cover loses none.
- Cover is simply floor outside the rect, beside the lane, every 4-5 cells (walking speed covers 4-5 cells in about a
  second, well inside a 2.5 s shut).
- The solver ignores hazards (they never block). What makes the mechanic necessary is the layout: each lane is the only
  way onward. A structural test (as site 8's drops) pins it: with each lane's cells removed, the boss and the temple
  are lost; every lane cell has cover within 5 steps; every cover cell is outside every gaze rect.

**How it reads in play (per-step feedback, rule 19):**

| State | Shown |
|-------|-------|
| eyes shut | the warden's eyes are dark stone slits; the lane is plain boardwalk or flags |
| warning (0.5 s) | the eyes flicker green twice |
| eyes open | the eyes glow green and a pale green glare lies along every lane cell (an overlay drawn over the rect) |
| a step in the open glare | a short green-grey flash of the screen and each member's HP drops (the existing hazard numbers); first time on the map, a line: "The warden's eyes burn into you. Your limbs stiffen." |
| in cover | the glare stops at the lane's edge; the cover cell is outside it |

**The warden's look** (each statue answers from its faced cells, L16):

| When | Text |
|------|------|
| look | "A basilisk carved in green-black stone, its eyes two disks of old glass." / "They open and close, slow as breathing. When they are open, the road in front of them glares." |
| the boundary stone (hint) | "A fen-folk stone: an open eye, and under it a closed one, and a small figure crouched behind a tussock." |

**Visible states (L4, L20).** The warden pair (eyes shut / open, `cs3-mire`: `warden_shut` / `_open`, `warden_wall_shut` / `_open`),
and the glare overlay (`gaze_glare`). None is a saved flag; `sites:walk` checks one blink per lane on screen (it diffs the
warden before and after the open flag).

## 6. Reloads and stranding

No saved flags at all: the clocks start fresh on every map load. Hazards never block and never kill, so nothing can
strand. S2 / S2' hold (the solver sees an open map). EXIT works on both maps.

## 7. Fights and chests

`encounterChance: 8` on both maps. Reptiles and gazers from the band pool (S11-S14: `ert_sarda_coast`, the Cavern):

| Map | Rows |
|-----|------|
| fen | cockatrice x2 / anaconda x1-2 / ogre_mage x1 / sphinx x1 / cockatrice x1 + anaconda x1 |
| temple | cockatrice x2-3 / sphinx x1-2 / anaconda x2 / earth_elemental x1 / ogre_mage x2 |

Basilisks are not in the band's tables (the original meets them in the Ice Cavern): one row on the temple may hold a single
`basilisk` as a `tableExceptions` entry ("the temple's own brood"), index Q7.

**Chests: 8, band B4** (the boss chest included, as the plan counts): fen 3 (the drowned cart, the fowler's hut, the
heron's island); temple 5 (the hall of eyes' bay, the west vestry, the brood pool, the east vestry: the site's last
chest, gear; the boss chest).

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `stonegaze`, **139 Stonegaze**, `baseEnemy: basilisk`, `tuned: true`, sprite `stonegaze`, size small (the base's) |
| Description | "The oldest basilisk of the fen, black-green and broad as a boat. The temple's court is full of what it has looked at." |
| Escort | two `cockatrice` (the band's own gazers, 120 px against its 175) |
| Stats (L16) | hp 2,600, str 26, agi 10, int 1, vit 16, luck 5, attack 36, defense 26, magicDefense 92, accuracy 40, hits 2 (3 at 50 %), evade 24. The base's `glance` (stone) at rate 0.2 (the base's 0.5 is too much with two cockatrices). xp 3,000, gold 1,400 |
| Phase | at 50 %: "Stonegaze rears up, and its eyes blaze green!" (hits 3) |
| Encounter | `isBoss`, flag `CS11_BOSS`; message "Stonegaze lifts its head from the sunning stone!" |
| Look (A+C) | Two ramps: the body's eight grey-greens `#313139 #424242 #4a5252 #52635a #636b63 #6b7b6b #738473 #8c9484` to fen black-green `#212918 #313921 #394229 #4a5231 #5a6339 #6b7342 #7b844a #949c5a`; the eyes' gold `#7b6b31 #bda54a` to blood red `#7b1818 #d63131`. The white crest stays. Scale **3.5** (1.75x the base's 2, the top valid step under the 1.8 cap): the base is only 100 px tall, so 1.2x would stand below its escorts |
| Why it reads | 175 px against 120 px cockatrices (1.46x); black-green and red-eyed, not the grey base |
| Sim targets | D-CS8 at L16 / L15; L9's extras. Stone risk: the party can buy Softs since Elfheim (S6) |

## 9. Place types, materials and inspect flavour

Two new place types and matched sets:

| Type | Job | Ceiling | Face | Floor | Ground 2 | Water |
|------|-----|---------|------|-------|----------|-------|
| `fen` (the mire) | `cs3-tex-fen` | dense reeds and fen willow crowns from above | the reed-bed wall, stems close over a peat foot | wet peat and moss | sedge tussock | black fen water with duckweed |
| `sunken_temple` | `cs3-tex-temple` | mossy capstones from above | green-black stone carved with coiled lizard reliefs, a silt line | sunken flags | ankle-deep silted flags | the brood pool's green water |

Boardwalks are the kit's bridge ground (`=`) drawn in the fen set's wood (the job asks for a plank texture as its
rubble-row extra). Water shimmers (L28); the fen's banks get the code shore (L19, `foam: glint`).

**Default lines** (L1):

| Prop | Line |
|------|------|
| warden statue | 5's look |
| reed hummock (cover) | "A hummock of sedge, tall enough to crouch behind." |
| fen-folk standing stone | "A stone with a carved eye, worn almost smooth." |
| drowned cart | "A cart sunk to its axles in the peat. Its load was salt." |
| petrified shape (court) | "A man of stone, one arm over his eyes." / variants: a heron, a fox, a dwarf with a pack |
| egg clutch | "A clutch of leathery eggs in warm silt, each the size of a fist." / "One is rocking." |
| basilisk relief (wall) | "Lizards coil round the stone, every one with its eyes shut." |

**Special lines** (Q8): the fowler's hut ("A last note: 'Never look back on the causeway.'"), the narthex inscription
("THE GUARDIANS SEE ONLY THE ROAD."), the sunning stone ("The stone is warm. Round it the shapes all face it.").

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs11_anchor_druid` | the temple court's sunning stone (the Serpent shape, Stonegaze's fight) |
| `cs11_anchor_beastmaster` | the temple's brood pool (the egg) |
| `cs11_anchor_beastmaster_shallows` | the fen's warm shallows, where the egg is carried (index Q8: one extra anchor) |

## 11. Risks and open questions

| # | Question or risk | Recommendation |
|---|------------------|----------------|
| Q-11.1 | A hazard is not a flag gate: is "damage, avoided by timing" enough for rule 4? | **Yes, with the blink and the structural test**: skipping the cover costs a third of the party's HP per lane. The alternative (the gaze stones the leader) is harsher and could chain with the boss's glance |
| Q-11.2 | Blink by real time or by steps? | **Real time**: standing still in cover is the natural move; a step clock would make the player pace. Damage never decides solvability, so the solver is untouched |
| Q-11.3 | The door's move to Sarda's cape (index Q5). | **Yes**: past the S12 gate, 23 steps from the tunnel, by a real lake that reads as a fen |
| Q-11.4 | Two cockatrices with a petrifying boss. | **Keep**, and drop to two `lizard` (108 px) only if the sim misses 85 % |
| Risk | The glare overlay over boardwalk and flags must read in both texture sets. | The overlay is one pale-green piece with binary alpha drawn over any ground; its two frames are in the pack |
| Risk | The engine needs `hazards[].requiredFlag`, the blink clocks and the warden display. | CS-3-M, with tests: the clock's phases, damage only while open, the walk's blink diff |
