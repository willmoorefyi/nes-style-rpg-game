# Site 5 (cs05): the Elfheim Royal Barrow, design sheet (CS-2, lesson L7)

Band B2 (S4-S7, all three maps B2). Tier 1, with three floors as the plan's 7.3 exception allows. One mechanic: dark
halls lit by a carried elven lamp. The lamp's light is also what shows the barrow's hidden doors, which makes the lamp a
real gate (L3). Plan rows: 7.1 site 5, 9.3. Atlas: section 4 site 5 (the Barrow King, Mummy servant) and section 5
(Bard: the dirge at the king's bier).

## 1. Concept and story

Before the hedges were sung up from seed, the first kings of Elfheim were laid under the castle rise in the Royal
Barrow. Each was laid with an elven lamp, so he could find his way home in the dark. The lamps burned for an age. On
the night Astos laid his sleep on the prince, every lamp in the barrow went out. In the dark the oldest king woke. He
does not know that his heir sleeps. He knows only that the light of his line has failed, and he walks his halls with
his barrow-guard so that no one else comes in.

The barrow tells its story through its dead. The mourners' antechamber is still lit. Beyond it is the Long Dark, the
burial gallery. Then come the Hall of Sleepers, where Elfheim's honoured dead lie on moonstone biers (Lirael
Leafwarden, whose stone stands in the graveyard above, is one of them), and last the king's own hall, lit by cold
grave-fire round an empty bier.

## 2. Where it is and how it is reached

- **Door.** A town door in Elfheim's graveyard (the 2026-12-03 landmark, `elf/town_elfheim.py` `GRAVES`). A low barrow
  mound (art piece 1, 3x2) stands at the head of the grave path, about (40-42, 2-3), just north of the elf lamp (41,
  5-6). Its door is the bottom-middle cell (41, 3). The dirt path is extended round the lamp to it, (40-42, 4). Named
  entrance `elfheim_barrow` in the `elfheim` map. The site's arrival is `arrival` on B1 under the stair. A new helper,
  `elf/town_elfheim_barrow.py`, keeps the town script's edit small (plan R11).
- **Reach.** By ship to `elf_port` from S2, then on foot (S4 on). No new world element, no new spot (a town door adds
  none), and no world compile.
- **Clues** (L5 does not require one here, since the site has no world element, but each ELF site gets one):
  - a sign at the mound's door: "THE ROYAL BARROW. Here sleep the kings of Elfheim. Bear the hedges' light, or do not
    go down.";
  - Elfheim's lamplighter (`elfheim_lamplighter`), a line added to each of his branches: "The old kings sleep in the
    barrow under the rise, past the graves. Their lamps went out the night the prince fell asleep. If you go down,
    take a lamp from the mourners' stand. Nothing else gives light in that dark.";
  - in `sites.yaml` `clues`: `{map: elfheim, npc: elfheim_lamplighter, says: "take a lamp"}` and
    `{map: elfheim, near: elfheim_barrow, says: "Bear the hedges' light"}`.

## 3. Floors

Rough sketches; the cells move in the build. Legend:

| Mark | Meaning |
|------|---------|
| `#` | rock |
| `.` | floor in the dark |
| `:` | lit floor (outside the dark rects) |
| `<` `>` | stairs up and down |
| `L` | the lamp stand (`CS05_LAMP`) |
| `S` | a lamp seam, a hidden door |
| `SS` | the king's door |
| `g` | a glyph, the hint carving by a seam |
| `H` | an inscription |
| `n` | grave niches |
| `s` | an elven sarcophagus |
| `b` | an elven bier |
| `t` | a warden statue |
| `C` | a chest |
| `B` | the boss cell |
| `K` | the boss chest |
| `k` | the king's bier |
| `A` | an anchor |
| `f` | a grave-fire brazier |

### B1, `elf-royal-barrow-b1` (44x36): the Mourners' Gallery

```
      0         1         2         3         4
      01234567890123456789012345678901234567890123
   0  ############################################
   1  ####################<#######################   < up to the mound (Elfheim)
   2  ##############:::::::::::::#################   the antechamber (lit: two lit elven sconces,
   3  ##############::H::::::::::####.........####     the mourners' bench, inscription H)
   4  ##############:::::::::::::####...>..C..####   the stair room (dark): stair down, chest 3
   5  ####################:##########.........####
   6  ####################:############g#S########   S = CS05_SEAM_GALLERY in the gallery's north wall
   7  ###.........................................#
   8  ###.n.n.n.n.n.n.n.n.n.n.n.n.n.n.n.n.n.n.n.#.#   the Long Dark (dark): the burial gallery,
   9  ###.......................................#.#     niches on both walls
  10  ###.#######.#######################.###...#.#
  11  ###.#######.#######################.###.#####
  12  ###.####.........#################.......####
  13  ###.####.s..s..s.#################.b.b.b.####   west: the tomb of the lesser kings (chest 1)
  14  ###.####....C....#################.......####   east: the mourners' row (chest 2),
  15  ###.####.s..s..s.#################...C...####     Lirael Leafwarden's bier
  16  ###.####.........#################.......####
  17  ###.########################################
  18  ###....#####################################   the dark stair-corridor west and south,
  19  ######.#####################################     one turn after another (radius 1 here)
  20  ######.......###############################
  21  ############.###############################
  22  #........#...###############################
  23  #:::::::::.#################################
  24  #:::::::::##################################   the lamp chapel (lit: one sconce, seen
  25  #:L:H:::::##################################     from the dark corridor as a green glow)
  26  #:::::::::##################################   L = the lamp stand, H = the chapel carving
  27  ############################################
```

The south part of the map (rows 28-35) holds a second loop of the dark corridor with niches and one dead-end ossuary
of bones. The build adds it to reach the plan's floor size. It has no chest, so nothing is hidden in it.

### B2, `elf-royal-barrow-b2` (48x38): the Hall of Sleepers

```
      0         1         2         3         4
      012345678901234567890123456789012345678901234567
   0  ################################################
   1  ###################################......#######
   2  ###################################..<...#######   < up to B1's stair room
   3  ###################################......#######
   4  ######.....##########################.##########
   5  ######..C..S##.......................######.....#
   6  ######.....###.b..b..b..b..b..b..b..b..######.C.#   west: the lamp-wrights' vault behind
   7  ######..C..###.......................######.....#     S = CS05_SEAM_VAULT (chests 4, 5)
   8  ############g#.b..b..b..b..b..b..b..b..........##   the Hall of Sleepers (dark): 16 biers,
   9  ##############.......................######.####     the grave goods and niches on the walls
  10  ##############.b..b..b..b..b..b..b..b..#########   east: a side crypt, open (chest 6)
  11  ##############.......................###########
  12  ######################g#S#######################   S = CS05_SEAM_SLEEPERS in the hall's south wall
  13  ########################.#######################
  14  ########################.......#################   the passage south (dark), a dog-leg
  ..  ..............................                    (rows 15-30: the passage winds down)
  31  ##################.........#####################
  32  ##################....>....#####################   > down to B3
  33  ################################################
```

### B3, `elf-royal-barrow-b3` (44x36): the King's Barrow

```
      0         1         2         3         4
      01234567890123456789012345678901234567890123
   0  ############################################
   1  ###############::::::::::::::###############
   2  ###############:f:::kk::K::f:###############   the king's hall (lit by cold blue grave-fire f)
   3  ###############:::::kk:::::::###############   kk = the king's empty bier (2x2), K = boss chest
   4  ###############:::::A::::::::###############   A = cs05_anchor_bard, at the bier's foot
   5  ###############::::::::::::::###############
   6  #####################B######################   B = the boss cell, the hall's one arch
   7  ###################......###################   the vestibule
   8  ###################......###################
   9  ####################SS######################   SS = CS05_KING_DOOR (2 wide)
  10  ###################g..g#####################
  11  ###################t..t#####################   the processional (dark), warden statues t
  12  ###################....#####################
  13  ###################t..t###########......####
  14  ###################.......................##   east: the champion's tomb, open (chest 8, the
  15  ###################t..t###########...C..####     site's last chest: gear)
  16  ###################....#####################
  17  ###.....####.......t..t#####################   west: the harper's tomb, open (chest 7)
  18  ###..C..............####   ...
  19  ###.....####.......t..t#
  ..                    ....                        the processional runs south
  33  ###################..<.#####################   < up to B2
  34  ############################################
```

## 4. The route from the door to the boss

1. In Elfheim, take the grave path north past the lamp to the barrow mound, and go down.
2. **B1.** In the lit antechamber, inscription H reads: "Beyond this arch the kings sleep in the long dark. Carry the
   light of the hedges, or go no further." Go south into the Long Dark, where the light radius is 1.
3. West along the gallery, then down the dark stair-corridor. The chapel's green glow shows ahead, because the chapel
   is outside the dark rects. In the lamp chapel, take the lamp from the stand. `CS05_LAMP` is set and the light radius
   becomes 4.
4. Back up the corridor and east along the gallery. In lamplight the glyph `g` shows by the north wall, and the seam
   beside it. Open it (`CS05_SEAM_GALLERY`), cross the stair room and go down to B2.
5. **B2.** Cross the Hall of Sleepers, find the glyph by the south wall, open the seam (`CS05_SEAM_SLEEPERS`) and go
   down the passage to B3. The west seam to the vault (`CS05_SEAM_VAULT`) is optional.
6. **B3.** Go up the processional to the king's door. The lamp shows the door, and you open it
   (`CS05_KING_DOOR`). Step through the vestibule onto the boss cell: the Barrow King and two wights. Then the king's
   hall: the boss chest and the bier.
7. The way out is back up the stairs, or EXIT, which lands on the map's `exit`, the barrow door in Elfheim.

## 5. The mechanic: the dark, the lamp and the seams

**What it does.**
- Each floor has `dark: {rects, lightFlag: CS05_LAMP, radius: 4, radiusUnlit: 1}` (M7). The dark rects are:
  - B1: everything but the antechamber and the lamp chapel;
  - B2: everything;
  - B3: everything but the king's hall.
- The dark changes only what is drawn (M7 does not change walking). The gate is the seams: inspect cells on a wall
  face (M2) with `requiredFlag: CS05_LAMP`, `setFlag: CS05_SEAM_<n>` and `once`, each opening a floor patch with its
  `_face` companion (CS-L22). The king's door is a 2-wide seam with the flag `CS05_KING_DOOR`.

**The lamp stand.** A lever with `setFlag: CS05_LAMP` and `once`.

| When | Text |
|------|------|
| before | "Elven lamps hang on a silver stand, their glass the green of young leaves. One still holds a little light." / "Take it?" |
| on the pull | "You lift the lamp from its hook. Green light spills over the floor, and the dark draws back." |
| after | "One hook on the stand is empty. Its lamp is in your hand." |

**A seam.**

| When | Text |
|------|------|
| without the lamp (`blockedText`) | "Cold stone, smooth under your hand." / "In this dark you can make out nothing more." |
| with the lamp (`text`) | "In the lamp's light a hair-thin seam shows in the stone, an arch round a carved leaf." / "Press the leaf?" |
| on the press | "The leaf sinks under your thumb, and the stone swings inward without a sound." |
| after | "The hidden door stands open." |

**The king's door.**

| When | Text |
|------|------|
| without the lamp | "A wall, colder than the rest. Something on the far side is waiting." |
| with the lamp | "The lamp shows a great door in the stone, carved with a tree whose roots curl into a crown." / "Open it?" |
| on the pull | "The two leaves part. Pale blue fire burns beyond, round an empty bier." |

**Visible states (L4).**

| Prop | Flag | Pair |
|------|------|------|
| the lamp stand | `CS05_LAMP` | full / taken (pieces 5 and 6) |
| each seam | its `CS05_SEAM_*` | closed / open (pieces 7 and 8) |
| the king's door | `CS05_KING_DOOR` | closed / open (pieces 9 and 10) |
| the light circle | `CS05_LAMP` | 1 / 4 (the overlay) |

**Hints (L5, within 6 cells).**
- The chapel carving H beside the stand: "Carved on the wall: an elf holds a lamp up to a blank wall, and in the wall,
  where the light falls, a door."
- A glyph look cell 1 or 2 cells from each seam: "A carving at eye height: a leaf, and over it a lamp. The leaf's stem
  points along the wall."
- The antechamber inscription.

**What each flag gates (L3), and why there is no bypass.**

| Flag | Gates | Why there is no other way |
|------|-------|---------------------------|
| `CS05_LAMP` | every seam (all three set their flags only with it), so B1's stair room and all of B2 and B3: 6 of the 9 chests, the boss and the anchor | The stand is reached from the door with no seam on the way |
| `CS05_SEAM_GALLERY` | the stair room (chest 3) and every floor below | The stair room is closed rock but for the seam and the stair down. B2 and B3 join B1 by that one stair. No shaft, pit or second stair |
| `CS05_SEAM_SLEEPERS` | the passage, B3, the boss and chests 7, 8 and K | B3 joins B2 by that one stair, and the passage is closed rock |
| `CS05_SEAM_VAULT` | chests 4 and 5 | The vault is a dead end, closed on three sides |
| `CS05_KING_DOOR` | the vestibule, the boss, chest K and the bard anchor | The hall is closed rock. The boss cell is its one arch (CS-L15) |

Watch in the build: the solver's S6 must report each flag as gating, with no group bypassed. In the hall of biers,
keep `behind_rows: 0` on any tall prop that stands against a seam's wall, so that walk-behind never opens a cell
beside a seam.

## 6. Reloads and stranding

- Every flag is saved. A reload inside the barrow keeps the lamp, so the light radius is still 4, and keeps every
  opened seam. There are no timers and no in-memory counters (D-CS6).
- A fresh party with no lamp can always walk from the door to the chapel, because the dark does not change walking.
- Every seam opens from the side the party stands on and never closes. Every stair is two-way. So S2 and S2' hold from
  every state, and EXIT works on all three floors.

## 7. Fights and chests

`encounterChance: 8` on all three floors. Tables of five rows (weights 3, 2, 2, 2, 1), from the band's undead (the
`band_pool` of S4-S7, which includes S5's Marsh Cave):

| Floor | Rows |
|-------|------|
| B1 | skeleton x2-4 / zombie x2-3 + ghoul x1 / ghoul x2-3 / ghast x1-2 / shadow x1-2 |
| B2 | ghast x2-3 / ghoul x2-4 / skeleton x3-4 + ghast x1 / shadow x2 / bloodbones x1 |
| B3 | ghast x2-3 / ghoul x3-4 / shadow x2 + ghast x1 / skeleton x4-5 / bloodbones x1 + shadow x1 |

Shadows suit the dark. None of these needs a `tableExceptions` entry.

**Chests: 9, band B2** (plan 5; the draw is seeded at build, `sha256("CS|cs05|<chest>")`):

| Floor | Chests |
|-------|--------|
| B1 | the tomb of the lesser kings, the mourners' row, the stair room |
| B2 | the vault x2, the side crypt |
| B3 | the harper's tomb; the champion's tomb (the site's last chest: gear); the boss chest |

- Expected mix: about 4 or 5 gold (150-600 G each), 2 or 3 consumables (Potion, Antidote, Tent), and gear.
- The last chest is gear of tier 1-2, for example an Iron Helm, a Sabre or a Mythril Sword.
- The boss chest is tier 3 gear: one of a Long Sword, Falchion, Mythril Armor, Great Helm, Iron Gauntlet, Copper
  Gauntlet or Silver Armlet.

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `barrow_king`, **133 Barrow King**, `baseEnemy: mummy`, `tuned: true`, sprite `barrow_king` |
| Description | "The first king of Elfheim, wound in grave-silk and crowned with tarnished gold. His lamp went out, and he woke." |
| Escort | two `wight` (his barrow-guard: corroded mail and a sword, 146 px on screen against the king's 215). The wight is outside the S4-S7 tables (num 43): a reasoned exception, see Q-5.2 |
| Stats | At the target level, L11 (Q-5.1): hp 1,100, str 20, agi 8, int 1, vit 12, luck 5, attack 30, defense 16, magicDefense 50, accuracy 18, hits 2, evade 14. `attackStatus: [sleep]` (the mummy's touch). Protect status, poison_stone, death. Weak to fire, resist ice, undead. xp 1,100, gold 650 (the band's undead give 30-300) |
| Phase | `bossPhases`: at 50 %, "The Barrow King's grave-silk tears away, and his blade quickens!" (hits 3) |
| Encounter | `isBoss`, flag `CS05_BOSS`. Its message: "The Barrow King rises before his empty bier!" |
| Look (A+C) | Two ramps: the mummy's five tan wrappings `#847363 #94846b #a5947b #b5a58c #c6b59c` to silver-blue grave-silk `#636b84 #737b94 #8c94a5 #a5adbd #c6cede`; its two dark bands `#5a4a4a #735a5a` to tarnished elven gold `#7b5a29 #a57b39`. Scale 2.95 (1.18x the mummy's 2.5, the Grave Warden's rule), despur plus a Scale2x texture (EF rule). It must read as different from the Grave Warden (the same mummy in moss green): silver and gold, not green |
| Sim targets | D-CS8: 85-95 % at the target level, 55-75 % one below. L9: also report two below, a careless-play rate and one real fight at the walkthrough party's level |

## 9. Place type, materials and inspect flavour

**Place type `barrow`** (new in `site_places.json`, L10):

| Material | Placeholder until the art arrives | Pack piece |
|----------|-----------------------------------|------------|
| floor | `ar_temple_floor_cool`, tinted green | 59 |
| rubble | `ar_temple_rubble_cool` | |
| wall top | `temple_wall_top`, shade 0.3 | |
| wall face | `temple_wall_face`, tinted pale green-grey | 60 |
| carpet (the processional runner) | a lighter shade of the floor | |
| grave-fire | the AR `brazier_tall` with flame style `cyan` | |

- Props: the pack's lamp stand, seams, king's door, biers, king's bier, sarcophagus, niches, sconces, grave goods and
  warden statue; `ar_stone_coffin`, `ar_skull`, `ar_bone_pile`, `ar_cobweb` and `ar_brazier_tall`.
- Not crypt slate (that is Erdrick's).

**Default lines** (L1, `site_props.json`):

| Prop | Line |
|------|------|
| elven bier | "An elf lies on a moonstone bier under a shroud of silver leaves." / "The face beneath is calm, as if only sleeping." |
| elven sarcophagus | "A moonstone sarcophagus, its lid carved with leaves and a slim crown." / "The name on it has been worn smooth by many hands." |
| grave niches | "Niches cut in the wall, each with a shrouded form and a silver cup." / "The cups are dry." |
| cold sconce | "An elven wall lamp, its green glass dark." / "It has not burned since the night the prince fell asleep." |
| lit sconce | "An elven lamp burns on the wall with a still green flame." / "It gives no heat at all." |
| grave goods | "A small silver harp and two urns, left for the dead." / "One string of the harp is still taut." |
| warden statue | "A moonstone warden leaning on a spear, its face worn away." / "Its spear points to the floor at its feet." |
| grave-fire | "Blue fire burns in an iron bowl." / "It is as cold as the stone round it." |

**Special lines** (Q8, the story):

| Place | Line |
|-------|------|
| the mourners' row bier | "Lirael Leafwarden lies here, a broken bow on her breast. She went west after the dark elf and came home on a bier." (Her stone stands in the graveyard above.) |
| a sarcophagus in the lesser kings' tomb | "This lid bears a small sleeping fox among the leaves." / "Cut round its edge: \"He slept lightly, and woke for his people.\"" (a nod to the sleeping prince) |
| the king's bier | "The king's bier is empty. Its shroud of silver leaves lies torn on the floor." / "A harp lies broken at its foot. Someone once played the dirge here." (the bard anchor) |
| the antechamber bench | "A stone bench for mourners. Wax from a thousand candles has run over its edge." |
| after the boss, at the bier | "The bier is cold. Somewhere far above, the prince sleeps on." (Before `PRINCE_AWAKE`. After it: "...the prince is awake. Perhaps the old king knew.") This is text only, because a site map reads `PRINCE_AWAKE` only in a text condition (S4 is outside it) |

The build gives each map 3 to 8 look cells (plan 6), so B1's ossuary and B2's walls get bone and harp lines.

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs05_anchor_bard` | B3, the foot of the king's bier (the dirge) |
| boss cell `B` | The Necromancer's Mummy servant (the Barrow King) is the boss itself. Like site 1, it needs no anchor of its own. The plan's row lists only the bard |

## 11. Risks and open questions

| # | Question | Recommendation |
|---|----------|----------------|
| Q-5.1 | Boss level: D-CS8 says "the band's top level". Read literally that is L13 (S6-S7's top) for every ELF site, but the curve party reaches S4-S7 at L8.6-10.9. | **L11**, the target for this site, with a graduated table across the wave (index Q1) |
| Q-5.2 | Escorts: the plan says "mummy with wight", but the wight is not in the S4-S7 tables. Two `ghast` (in the band, purple ghouls at 175 px) are the alternative. | **Two wights**: the king's barrow-guard is the better story, they are boss escorts (not a table) and they read as lesser (146 px) |
| Q-5.3 | Are the lamp-revealed seams a second mechanic? The dark alone gates nothing (M7 never changes walking), so without the seams the lamp fails L3. | **Yes, keep the seams.** They are the lamp's own effect: the light shows the doors. One mechanic, one carried object |
| Q-5.4 | The door: a barrow mound at the path's head north of the elf lamp, or a hatch between the graves. | **The mound.** It reads as a tomb, it uses the lamp already standing there, and it moves no grave. `townLandmarks` is updated (plan 9.3) |
| Q-5.5 | Two mummy-based bosses (the Grave Warden and the Barrow King). | **Keep**, as the atlas has it. The silver-and-gold ramps keep them apart, and the review sheet (L2) shows both side by side |
| Risk | The atlas page budget grows by about a page for the four ELF bosses. | Measured in the build, as CS-L30 did. `MAX_EXTRA_PAGES` may move by 1 |
