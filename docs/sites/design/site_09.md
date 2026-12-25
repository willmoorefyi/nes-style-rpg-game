# Site 9 (cs09): Duergar Deepmine, design sheet (CS-3, lesson L7)

Band B4 on all four maps (the plan's 7.1 row; the atlas opens it S10-S13). Tier 2: four floors, 12 chests. Two
mechanics that belong together: **mine-cart rails** (M5, new in CS-3-M) and **blasting caved tunnels** with charges
from the powder magazine (M2 with `requiredFlag`). Plan rows: 7.1 site 9, 9.4. Atlas: section 4 site 9 (the Earth
spirit), section 5 (Tinker: blast the caved tunnels and recover the schematics; Ninja: reach the cart yard unseen).

Read with: `index.md` (wave summary and the questions), `world_duergar_lobe.png` (the ground round the door),
`boss_bases.png` (the four base sprites).

**Status: approved (user, 2026-12-08)**, every recommendation accepted (index Q1-Q12).

## 1. Concept and story

The Deepmine was the dwarves' silver mine under Mount Duergar, long before Nerrick's canal. Its deep levels were dug by
clay golems that the dwarves shaped and woke with a rune on the brow (the original's Clay Golem's own glyph). The eldest golem,
the Deep Delver, was set to "dig until the lode runs out". The lode never ran out. Forty years ago it broke into the
Heart, a vein of living clay, and the roof of the haulage way came down behind it. The dwarves blasted the upper
tunnels shut, left the powder in the magazine and the carts on the rails, and sealed the mouth.

The mine tells it in order: the office ledger and the shift board on B1 (the day the bell rang and no one came up), the
miners' dead in the galleries (the region's own mummies and wraiths), the golem workshop and its rune moulds on B3,
and at the bottom the Delver, still digging round the Heart.

## 2. Where it is and how it is reached

- **Door.** A timbered mine mouth on the west face of the Duergar range, at the north-east corner of Mount Duergar's
  lobe: art over the range's rock about (100-101, 97-98), the door the forest cell (99, 98) in front of it. It writes no
  ground in the range's mask (rule 7.2-4), so `barriers` / `ranges` print unchanged cuts. Spot `ert_s_deepmine`.
  The plan's words "the east face of the lobe" fit: the lobe's east edge is the range's west face.
- **Approach.** By ship to the dwarf quay (`ert_dwarf`), then on foot: **25 steps** from the hall's door (measured on the
  compiled world), north across the lobe's grass and into the forest. A worn miners' track (EARTH's road router, as
  Melmond's QW tracks) runs from the hall's door to the mouth, so the door is found, not lost in the forest (the
  Webwood lesson). The mouth is 17 rows north of the hall: never on the hall's screen (20 x 11 cells).
- **Gate in time (index Q2).** The dwarf quay is reachable by ship from S2, when a party is L4-9. I recommend the door's
  transition needs `CANAL_OPEN` (a story-flag-gated site door, which 4.2 item 3 excuses). Before it the mouth is barred
  and its look cell says so: "Planks nailed across the adit, and a dwarf rune: CLOSED BY ORDER OF THE HALL." After
  Nerrick's blast the planks are gone (Nerrick: "Blasting the canal shook the old Deepmine open. Its powder's still
  in the magazine. Mind the carts."). The world icon needs a pair for this (job `cs3-deepmine-pairs`: `deepmine_mouth_boarded` / `_open`).
- **Why the difficulty fits.** Boss level **L14** (index Q1). The dwarf hall is S10's story place (band [11, 14], its
  top 14), and the mine is 25 steps beyond it. The Vampire, the next story boss, is S11's (top 16). So L14 is the band
  top at this distance, and the nearer Millrace (12 steps, site 28) takes L13. The curve party leaves S10 at L11.4
  (`steps_orig_base.json`), and S10's grind is 11.0, so the party is here to fight: report the walk-in level (L9).
- **Clues** (L5; the site has no world element, but every site gets one):
  - `ert_dwarf_miner_a` in the hall: "The Deepmine's up the north track, under the range. We left the powder in the
    magazine and the carts on the rails. The carts go where your legs can't, but they only go one way.";
  - the look cell at the mouth: "DUERGAR DEEPMINE. Ride the lines. Mind the blasting." (after `CANAL_OPEN`);
  - `sites.yaml` `clues`: `{map: dwarf-hall, npc: ert_dwarf_miner_a, from: [CANAL_OPEN], says: "carts go where your legs can't"}`,
    `{map: overworld, near: ert_s_deepmine, says: "Ride the lines"}`.

- **The hall's talk after the blast** (user addition, approved 2026-12-08; both lines conditional on `CANAL_OPEN`,
  the town clue for sites 9 and 28):
  - `ert_dwarf_miner_b`: "Did you feel that blast? Shook the whole mountain. Nerrick's powder's cracked open the old
    workings, I'd swear it: the Deepmine up the north track, and the millrace under the hogback. Nobody's been down there
    in forty years.";
  - `ert_dwarf_lookout`: "Since the canal went up, things come and go from the old mines at night. Deep things, from
    under the roots of the mountain. If you're going down there, go armed.";
  - `sites.yaml` `clues`: `{map: dwarf-hall, npc: ert_dwarf_miner_b, from: [CANAL_OPEN], says: "cracked open the old workings"}`,
    `{map: dwarf-hall, npc: ert_dwarf_lookout, from: [CANAL_OPEN], says: "Deep things"}`.

## 3. Floors

Rough sketches; cells move in the build. **Every wall over a floor is a ceiling row over two face rows** (L23): `#` is
ceiling (wall top), `F` a face row. Side walls are ceiling only. Legend:

| Mark | Meaning | Mark | Meaning |
|------|---------|------|---------|
| `.` | mine floor | `:` | haulage way (ground 2, packed ore dust) |
| `=` `|` | rails (east-west, north-south), drawn on the floor | `+` | a curve or the points |
| `c` | a parked cart (boarding cell) | `]` | buffer stop (the line's end) |
| `X` | a cave-in (blast point), blocking | `P` | the powder cache (`CS09_CHARGES`) |
| `L` | points lever (`CS09_POINTS`) | `v` | the incline mouth (ride down) |
| `^` `<` `>` | ladder / stairs | `~` | the Gap (a chasm, impassable) |
| `C` | chest | `B` / `K` | boss cell / boss chest |
| `A` | an anchor | `H` | a hint (look cell) |

### B1, `ert-deepmine-b1` (56x44): the Adit and the Cart Yard

```
      0         1         2         3         4         5
      01234567890123456789012345678901234567890123456789012345
   0  ########################################################
   1  #####################################FFFFFFFFFFFF#######
   2  ######FFFFFFFFFFFF###################FFFFFFFFFFFF#######
   3  ######FFFFFFFFFFFF###################.....c=====+######   the cart yard: three parked carts on
   4  ######..H...P..C.####################.A........|######     the yard's sidings (A = ninja anchor)
   5  ######...........###########FFFFFFFF.....C.....|######   lamp store (chest 2)
   6  ######.......................................v.|######   v = the incline mouth (ride, one way)
   7  ######...........###########......X............]######   X = cave-in 1 (CS09_BLAST_HAULAGE)
   8  #################FFFFFFFFFFFF#....::####################     opens the yard from the haulage way
   9  #####FFFFFFFF################:::::::#########FFFF#######
  10  #####FFFFFFFF################:##FF##:#########FFFF######
  11  #####...H.C..:::::::::::::::::##..##:::::::::::.^.######   ^ = the ladderway's trapdoor: it opens
  12  #####........################:##..##:#########...######     only from below (the way back from B2)
  13  ###########.#################:#######:##################
  14  ###########:::::::::::::::::::#######:##################   the office (west, chest 1 in the
  15  ###########:##########################:#################     tinker's desk), the magazine (north)
  16  ###########:############################################
  17  ###########<#  (rows 17-43: the adit winds south-west to the door's arrival, with the shift
                    board, the bell, a spoil heap and two miners' huts; no chest)
```

The office (rows 9-12, west): the shift board and the ledger (the first hint, `H`), the tinker's schematics desk
(`cs09_anchor_tinker`). The powder magazine (rows 1-7, west): the cache `P` and its notice. The haulage way runs east
to cave-in 1; behind it the cart yard holds the incline mouth and the ninja anchor.

### B2, `ert-deepmine-b2` (52x42): the Galleries and the Gap

```
      0         1         2         3         4         5
      0123456789012345678901234567890123456789012345678901
   0  ####################################################
   1  ####FFFFFFFFFFFFFF#########~~~~~~~#####FFFFFFFFF####
   2  ####FFFFFFFFFFFFFF#########~~~~~~~#####FFFFFFFFF####
   3  ####.....]=====c..#########~~~~~~~#####....C....####   the incline's foot (]), the old stope
   4  ####..^..........FFFFFFFFF#~~~~~~~#FFFF.........####   ^ the ladderway up to B1's yard (one
   5  ####.............FFFFFFFFF#~~~~~~~#FFFF..]=====c####     way: its trapdoor falls shut behind you)
   6  ####.......c==================================]...####   the trestle (=) over the Gap: a ride
   7  ####.....................#~~~~~~~#..............####     west -> east, cells open only to the
   8  ####...C.................#~~~~~~~#.......C......####     cart; the return ride east -> west
   9  #########X################~~~~~~~#######.#########       on the north line (row 5)
  10  #########:################~~~~~~~#######:#########   X = cave-in 2 (CS09_BLAST_STOPE): the
  11  ####FFFFF:FFFFF###########~~~~~~~#####FF:FFFFF####     old stope behind it (chests 3 and 4)
  12  ####FFFFF:FFFFF###########~~~~~~~#####FF:FFFFF####   east: the foreman's hut (chest 5),
  13  ####..C..:......##########~~~~~~~####......>..####     the east stope (chest 6), stair > to B3
  14  ################  (rows 14-41: the west galleries' dead ends and the Gap's lower reach)
```

The Gap is a north-south chasm across the whole floor (`~`, terrain Wall with a void texture), crossed only by the two
trestle lines. Walking cannot cross it: the trestle has no deck, only sleepers over the drop.

### B3, `ert-deepmine-b3` (52x42): the Golem Works and the Clay Sink

```
      0         1         2         3         4         5
      0123456789012345678901234567890123456789012345678901
   0  ####################################################
   1  #########FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF#############
   2  #########FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF#############
   3  #########......:::::<...........H......#############   < up to B2
   4  #########..C...:...............c+L.....#############   the works: rune moulds, the golem bench,
   5  #########......:..............|..|.....#############     chest 7; c+ = the points (L its lever)
   6  ####FFFFFFFFFFFFFFFFFFF########|##|#######FFFFFFF####
   7  ####FFFFFFFFFFFFFFFFFFF#ssssssss|ss|ssssss#FFFFFFF####   s = the clay sink (wet living clay,
   8  ####...C........]=====+=ssssssss|ss+======]......####     impassable); two lines cross it:
   9  ####............|.....#ssssssss|sss#....|........####     points LEFT  -> the west platform (chests 8, 9)
  10  ####....C.......|.....#ssssssss+=====]..|...X....####     points RIGHT -> the east platform and
  11  ##########.......=====]ssssssss#####....]...v....####     cave-in 3 (CS09_BLAST_DEEP) -> the stair
  12  ####################################################       down (v) to B4; a return line runs back
```

(The sketch compresses the sink; in the build it is a ring round the works' south side, 8-10 cells across.) Each
platform has a return cart to the works. The points lever is a standing lever by the junction.

### B4, `ert-deepmine-b4` (48x40): the Heart

```
      0         1         2         3         4
      012345678901234567890123456789012345678901234567
   0  ################################################
   1  ###############FFFFFFFFFFFFFFFFFF###############
   2  ###############FFFFFFFFFFFFFFFFFF###############
   3  ###############.......A..........###############   the Heart: a cavern of glowing ore and
   4  ###############......ooooo.....K.###############     raw clay (o = the ore seam, summoner anchor A)
   5  ###############..................###############   K = the boss chest
   6  #########################B######################   B = the boss cell, the Heart's one arch
   7  ##########FFFFFFFFFFFFF.....FFFFFFFFFFFF########
   8  ##########FFFFFFFFFFFFF.....FFFFFFFFFFFF########
   9  ##########..C.........................C.########   the Delver's diggings: chest 10 west,
  10  ##########....................................##     chest 11 east (the site's last chest: gear)
  ..  (rows 11-38: fresh-dug tunnels wind up to the stair from B3, with the Delver's claw marks)
  38  ######################^#########################
```

## 4. The route from the door to the boss

1. World: the miners' track from the hall to the mouth (after `CANAL_OPEN`).
2. **B1.** The adit to the office: the ledger (hint H) says "Charges from the magazine, for the falls. The carts run
   one way: climb back by the ladderway." Take the charges from the cache (`CS09_CHARGES`). Blast cave-in 1 on the haulage
   way (`CS09_BLAST_HAULAGE`). Into the cart yard; step into the incline's cart: it runs down to B2.
3. **B2.** The incline lands at the foot, beside the ladderway up (the way home, one way). Optional: blast cave-in 2
   (`CS09_BLAST_STOPE`) into the old stope. Ride the trestle east over the Gap. The east galleries: the foreman's hut,
   the stair down.
4. **B3.** The works. The points lever sets which line the junction cart takes. LEFT: the west platform's two chests,
   and a return cart. RIGHT: the east platform, cave-in 3 (`CS09_BLAST_DEEP`), the stair down.
5. **B4.** The Delver's diggings to the Heart's arch: the boss. Then the Heart's chest and the summoner anchor.
6. Out: back up the stairs, the return carts on B3 and B2, the ladderway from the incline's foot to the yard, the
   adit. Or EXIT.

## 5. The mechanics

### 5.1 The rails (M5), and how a forced ride is telegraphed

**What it does.** `MapData.conveyors: [{id, path, requiredFlag?}]`. Stepping onto `path[0]` (the parked cart's cell)
from any side boards; the party rolls cell by cell to `path[last]` with input held off, then steps out. No random
encounter rolls during the ride (one roll at its end). A transition on the path ends the ride and is taken (the
incline). Seven lines: the incline (B1 -> B2), the trestle out and back (B2), the points' two branches and two return
carts (B3).

**Two engine additions for CS-3-M** (index Q3):
- **Rail-only cells.** A path may cross cells that block walking (the trestle over the Gap, the lines over the clay
  sink). The validator requires each such cell to be on a conveyor path, and the compiler leaves them blocked. This is
  what makes a line a real gate.
- **Shared boarding cells.** Two lines may start on one cell; the first in the list whose `requiredFlag` holds is
  taken. The points: the LEFT line needs `CS09_POINTS`, the RIGHT line has none and comes second.

**How it reads in play (the telegraph):**

| Cue | What the player sees |
|-----|----------------------|
| The track | Rails are drawn on the floor along the whole path (straights, curves, the points, buffers), so the line's end is visible before boarding |
| The cart | A parked cart stands on every boarding cell, on its rails: the only cells with a cart are the ones that ride |
| Its look | Facing the cart: "An ore cart on the rails, its brake off. Climb in, and it runs down the line to the buffers." |
| Its signboard | Each line has a painted board by the cart: "INCLINE: No. 2 LEVEL. ONE WAY." / "TRESTLE: EAST GALLERIES." |
| The ride | The hero sits in the cart (cart sprite under him, its front rim over his legs) and rolls along the drawn rails cell by cell, the camera following; nothing is hidden |
| The end | The cart stops against the buffer stop with a jolt; the hero steps out on the platform. A spent cart stays at the buffer (drawn into the buffer piece) |
| One way | Buffers mark every end; an incline is a steep track into a dark sloping tunnel with a chevron board (the only line with a transition, so the floor change is a visible descent, not a jump) |
| Return | Every line that has a walking way back says so on its board; the others have a return cart at the far end |

**Why it gates.** The Gap and the clay sink are blocked to walking from wall to wall; their lines are the only ways
across. The incline is the only way down to B2. The way back up is the ladderway, whose trapdoor in the yard has no
ring on top (look: "A trapdoor in the yard floor, with no ring on this side. It opens from below."), so it is one way up
and never a way down: the Gloam's rope rule. (A flag-gated manway would fail S6 as bypassed, since its B1 end lies on
the main path.)

### 5.2 Blasting (M2, `requiredFlag: CS09_CHARGES`)

**The powder cache.** A lever with `setFlag: CS09_CHARGES` and `once`.

| When | Text |
|------|------|
| before | "A rack of powder kegs, dry under oiled canvas. A satchel of made-up charges hangs on the hook." / "Take the charges?" |
| on the pull | "You sling the satchel over your shoulder. Enough for every fall in the mine, by the ledger." |
| after | "The hook is empty. The kegs are too heavy to carry." |

**A cave-in.** A lever on the rubble (`requiredFlag: CS09_CHARGES`, `setFlag: CS09_BLAST_<n>`, `once`) that opens a floor
patch with its `_face` companion (CS-L22).

| When | Text |
|------|------|
| without the charges (`blockedText`) | "The tunnel is choked with fallen rock. Drill holes have been bored into it, painted round in red." / "Someone meant to blast it." |
| with them (`text`) | "Drill holes in the rock, painted round in red. A charge fits each one." / "Set the charges?" |
| on the pull | "You pack the holes and light the fuse, and get well back." / "The fall comes down in a roar of dust. The tunnel is clear." |
| after | (the passage; no look) |

**The points lever.** A toggle (`toggleFlag: CS09_POINTS`); `onText` "You throw the lever. The points clank over to the
LEFT line.", `offText` "...back to the RIGHT line."

### 5.3 Visible states (L4, L20)

| Prop | Flag | Pair |
|------|------|------|
| the mouth on the world map | `CANAL_OPEN` (Q2) | boarded / open (`cs3-deepmine-pairs`) |
| the powder cache | `CS09_CHARGES` | satchel on the hook / hook empty (`powder_cache_full` / `_taken`) |
| each cave-in (3) | `CS09_BLAST_*` | rock fall with red-ringed drill holes / the carved passage with a soot fan (`cavein_whole` / `_blasted`; L22: nothing left in the opening) |
| the ladderway trapdoor (B1) | none (one way, no flag) | shut, drawn in the yard floor (`cs3-deepmine-rails`) |
| the points (rail tile) | `CS09_POINTS` | blades RIGHT / LEFT (`points_right` / `_left`) |
| the points lever | `CS09_POINTS` | thrown right / left (`points_lever_right` / `_left`) |
| the carts | (none: not flag-driven) | parked; the ride sprite (`cs3-deepmine-rails`) |

### 5.4 Hints (L5, within 6 cells of the first mechanic)

- The office ledger (B1): "Charges in the magazine for the falls. Carts run one way: climb back by the ladderway." (6 cells
  from the cache).
- The magazine notice: "POWDER. NO NAKED LIGHTS." / "Made-up charges on the hook, for the haulage falls."
- A board by each line (the telegraph table).
- B3, by the points: "LEFT: WEST PLATFORM. RIGHT: DEEP WORKINGS." on the lever's plate.

### 5.5 What each flag gates (L3), and why there is no bypass

| Flag | Gates | Why there is no other way |
|------|-------|---------------------------|
| `CS09_CHARGES` | all three cave-ins, so everything past B1's office | The cache is reached from the door with no fall on the way |
| `CS09_BLAST_HAULAGE` | the cart yard, the incline, all of B2-B4, 10 chests, the boss, two anchors | The yard is closed rock but for the fall; the ladderway's trapdoor opens only from below |
| `CS09_BLAST_STOPE` | the old stope's two chests | The stope is closed rock but for its fall |
| `CS09_POINTS` | the west platform's two chests | Its only line starts at the points; the sink round it is rail-only. S6 is widened in CS-3-M so a line that needs a flag counts as a gate (bypassed if its far platform is reached with the flag off) |
| `CS09_BLAST_DEEP` | B4, the boss, 3 chests, the summoner anchor | B4 joins B3 by that one stair |

Watch in the build: S6 must report every flag as gating with no group bypassed; the solver must see rail-only cells as
crossable only along their path (a RED fixture: a trestle with a deck, walkable, fails).

## 6. Reloads and stranding

- Every flag is saved; carts and rails have no state (a line rides whenever its flag holds).
- A ride ends on a platform that always has a way back: a walking way (the ladderway, the B3 stairs) or a
  return cart. The trestle has a return line, each B3 platform its return cart. So S2 and S2' hold from every state.
- The incline is one way down, but its foot holds the ladderway up, so B2 is never a trap. EXIT works on every floor.

## 7. Fights and chests

`encounterChance: 8` on all four floors. Tables of five rows (3, 2, 2, 2, 1) from the band's pool (S11-S14 plus the
isthmus, whose `ert_isthmus` roster of mummies and wraiths is the lobe's own):

| Floor | Rows |
|-------|------|
| B1 | mummy x2-3 / wraith x1-3 / wight x2-3 / mummy x1 + wraith x1-2 / cockatrice x2 |
| B2 | wight x3-4 / mummy x2-4 / troll x1-2 / ochre_jelly x1-2 / minotaur x1 |
| B3 | minotaur x1-2 / troll x2 / earth_elemental x1 / wraith x3 / ochre_jelly x2 |
| B4 | earth_elemental x1 / hill_gigas x1 / minotaur x2 / mummy x3-4 / wight x2 + wraith x1 |

No `tableExceptions`.

**Chests: 12, band B4** (gold 500-1,600 G; gear tier 2-3; the boss chest tier 4), seeded `sha256("CS|cs09|<chest>")`:

| Floor | Chests |
|-------|--------|
| B1 | the tinker's desk; the lamp store |
| B2 | the old stope x2 (behind cave-in 2); the foreman's hut; the east stope |
| B3 | the works bench; the west platform x2 (behind the points) |
| B4 | the west diggings; the east diggings (the site's last chest: gear); the boss chest |

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `deep_delver`, **137 Deep Delver**, `baseEnemy: clay_golem`, `tuned: true`, sprite `deep_delver`, size large |
| Description | "The eldest of the dwarves' clay diggers, told to dig until the lode ran out. The rune on its brow still burns." |
| Escort | two `mummy` (the miners' dead, the lobe's own roster; 182 px on screen against the Delver's 339) |
| Stats (L14) | hp 2,400, str 30, agi 6, int 4, vit 16, luck 5, attack 40, defense 24, magicDefense 94, accuracy 30, hits 1 (2 at 50 %), evade 10. The base's `protect` (status, poison_stone, death), resist fire / ice / lightning, `attackStatus: [poison]`, its `fast` spell (AI rate 0.2). xp 2,400, gold 1,200 |
| Phase | at 50 %: "The Delver's rune flares white. It swings with both fists!" (hits 2) |
| Encounter | `isBoss`, flag `CS09_BOSS`; message "The Deep Delver turns from the Heart, still digging!" |
| Look (A+C) | Two ramps: the clay's eight reds and its highlight `#733131 #7b3939 #8c4242 #9c4242 #a54a42 #b55a4a #bd6352 #c66b5a #e7a584` to the Heart's yellow ochre clay `#5a4218 #6b5221 #7b6329 #8c7331 #9c8439 #ad9442 #bda552 #c6ad63 #e7d69c`; its four dark shades `#422129 #522931 #5a3139 #632931` to umber `#291810 #312118 #422918 #4a3121`. The cream rune and eyes stay. Scale 2.9 (1.16x the golem's 2.5), despur and Scale2x (EF rule) |
| Why it reads | 339 px against 182 px mummies (1.86x the escorts); an ochre golem is not the red base nor the grey stone golem |
| Sim targets | D-CS8: 85-95 % at L14, 55-75 % at L13; L9: two below, careless play, and one real fight at the walk-in level (about L12) |

The resist-all-elements base makes this a physical fight; the two mummies (fire-weak) give the mages a target.

## 9. Place type, materials and inspect flavour

**Place type `mine`** (new; matched set job `cs3-tex-mine`):

| Piece | What |
|-------|------|
| ceiling | dark brown-grey rock from above, faint ore glints |
| wall face | rough-hewn rock held up by timber sets (posts and cap beams every 48 px, the repeat), a lamp ledge |
| floor | trodden gravel and rock dust |
| ground 2 (`:`) | the haulage way: packed pale ore dust, cart-worn |
| rubble | spoil, a broken pit prop, a pick head |
| edges | soft (E1 ragged blend), no water (B3's clay sink is its own piece in the props job, drawn as ground) |

Not the Cavern of Earth's materials (that is the main dungeon next door): a working mine, timbered and ruled.

**Default lines** (L1):

| Prop | Line |
|------|------|
| ore cart (parked) | the cart's look in 5.1 |
| buffer stop | "A buffer of timber and iron at the end of the line. A spent cart rests against it." |
| rail signboard | its own text per line |
| timber pit prop | "A post of old oak holds up the roof. Someone has carved a tally of shifts in it." |
| ore bin | "A bin of grey ore, never hauled up." / "The silver in it still shines when the lamp falls on it." |
| miner's lantern hook | "An iron hook for a lantern. The lantern is gone." |
| golem mould (B3) | "A clay mould of a great hand, the size of a door." / "A rune is cut in its palm." |
| rune bench (B3) | "Clay tablets, each with one rune. One is cracked across." / "Under it, in chalk: NEVER THE STOP-RUNE AGAIN." |
| dead miner | "A dwarf in a leather cap, his pick still in his hand." / "He fell facing the way up." |
| ore seam (B4) | "A seam of ore that glows from inside, like a coal under ash." / "The clay round it moves when you are not looking." |

**Special lines** (Q8): the shift board ("SHIFT 9 DOWN: 31. UP: 0." in chalk), the bell by the adit ("The shift bell.
Its rope is cut."), the foreman's hut ("A cot, a kettle and a letter never sent: 'The Delver will not stop.'"), the
Heart's arch ("The rock here is not cut. It was dug by hands.").

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs09_anchor_tinker` | B1, the schematics desk in the office (the tinker's blasting and schematics task) |
| `cs09_anchor_ninja` | B1, the cart yard (trial 2: reach the yard unseen) |
| `cs09_anchor_summoner` | B4, the glowing ore seam in the Heart (the Earth spirit) |

## 11. Risks and open questions

| # | Question or risk | Recommendation |
|---|------------------|----------------|
| Q-9.1 | The rails need two engine additions (rail-only cells, shared boarding cells). | **Build both in CS-3-M**, with RED fixtures (a walkable trestle, two lines on one cell in the wrong order) |
| Q-9.2 | The ride sprite: the hero in a cart needs a cart drawn under him and its rim over his legs. | **A `ride: cart` field on the conveyor**; `FieldSites` draws the two layers while forced. Fallback if it is too much: the hero rides without a cart and the rails alone telegraph (I do not recommend it) |
| Q-9.3 | The door before `CANAL_OPEN` (see 2). | **Gate it on `CANAL_OPEN`**, with the boarded / open pair on the world icon (index Q2) |
| Q-9.4 | The look: ochre clay, or slate grey with silver rune light. | **Ochre**: slate grey reads as the original's stone golem |
| Q-9.5 | Two blasting sites with "carry, then use" (5's lamp, 7's torch, 9's charges). | Accept: here the carry is a step; the rails are the site's character |
| Risk | Accidental boarding: a hero steps into a cart while exploring. | Every boarding cell is the end of a short spur with the cart in it, and every ride has a way back, so a stray ride costs a few steps, never a soft-lock |
| Risk | Four large boss formations (a 339 px golem with two mummies) may fail `formationFits`. | Measured in the build; the fallback is 2.85 (1.14x is under the 1.15x floor, so not lower) or one escort |
