# Site 8 (cs08): the Gloam Caverns, design sheet (CS-2, lesson L7)

Band B3 (S6-S9, all three maps B3). Tier 1, with three floors as the plan's 7.3 exception allows. One mechanic: shafts
and one-way drops (M4), and no lamp (review S14). Plan rows: 7.1 site 8, 9.3. Atlas: section 4 site 8 (three levels
in the cliff behind the Western Keep; the Bat King, the Bat Swarm servant; ninja trial 1) and section 5 (Ninja:
cross the shafts unseen).

## 1. Concept and story

The crag the Western Keep stands on is hollow. Rain has cut sinkholes through it, and the keep's builders found them
useful. They ran an iron chute down from the keep's cellars into the caverns, and they dropped their prisoners down
the shafts: thieves to the Throat, debtors to the Well, deserters to the Chimney, and murderers to the Gullet, and
from the Gullet to the deepest cells, where the Gaoler kept them. The keep is a ruin now. The bats have the caverns.
The Gaoler is still down there in the chains of his office, keeping his cells for prisoners who are only bones.

The Gloam is the wave's "no way back" site. Every drop is one way, every pocket below has a rope back up, and the
gaolers' own ledger tells you which shaft goes deepest.

## 2. Where it is and how it is reached

- **Door.** A world door on rock (plan 7.2 rule 4). The `gloam_mouth` icon (art piece 4, 2x2) is drawn over the crag's
  rock just west of the Western Keep's icon, about (95-96, 176-177). Its door is the grass cell under its left column,
  about (95, 178), 4-5 steps west of the keep's door (98, 179). The cell is about 76 steps from Elfheim's gate on foot.
  - The object writes **no ground** in a wall line, massif, barrier or ridge mask. Its art covers rock only.
  - Spot `elf_s_gloam` (`land`), with an `extra` site entrance, a `later_doors.DOORS` row, and the object in
    `elf/world_sites_cs.py`.
- **Reach.** On foot (S6 on) up the moor road to the keep.
- **The keep's approaches stay unchanged** (plan 9.3's acceptance). `elfheim-keep` comes into the keep's door from the
  south, round the moor scarp's foot, and its last 8 steps run up the road east of the door cell. The door cell (95,
  178) is not on that path, and the icon blocks only rock. Re-run `approaches`, `walls` (`W_arm` and its minimal cut),
  `barriers` (`elf_moor_scarp`), `ranges`, `prewalk`, `sites` and `coverage`. The pass-W fixtures stay frozen.
- **Owner to confirm** in CS-2-W. On the committed source, the cell (95, 178) falls inside the rect of the EARTH
  encounter zone `ert_isthmus`, which overlaps the keep's moor there. The `sites` line needs the door on ELF land, so
  `world.py --owned-chunks elf` must list it. If it does not, the fallback is the keep crag's south-west foot, 2-4
  cells further south-west by the river bend.
- **Clues** (optional under L5; proposed):
  - Elfheim's scout (`elfheim_scout`), a line on each branch: "Under the keep's crag, west of its door, there's a
    cleft the soldiers called the Gloam. They dropped their prisoners down its shafts. Every shaft lands somewhere
    else, they say, and none climbs back the way it fell.";
  - a world look cell on the cleft's rock: "A narrow cleft in the crag. Cold air and the smell of bats breathe out of
    it.";
  - in `sites.yaml` `clues`: the scout (`says: "the Gloam"`) and the look cell.

## 3. Floors

Rough sketches. Legend:

| Mark | Meaning |
|------|---------|
| `#` | rock |
| `.` | floor |
| `O` | a shaft, a one-way drop |
| `OO` | the Gullet, the great shaft |
| `m` | a shaft marker plaque |
| `L` | the gaolers' ledger (the hint) |
| `^` | a shaft landing |
| `R` | a rope up, one way |
| `r` | a rope top on the gallery (blocking, never a transition) |
| `j` | the gallery's jump down, a one-way same-map drop |
| `u` | the prison chute |
| `b` | a bat roost |
| `c` | a cell or cage |
| `C` | a chest |
| `B` | the boss cell |
| `K` | the boss chest |
| `A` | an anchor |
| `D` | the door |

### B1, `elf-gloam-b1` (48x38): the Rim

```
      0         1         2         3         4
      012345678901234567890123456789012345678901234567
   0  ################################################
   1  ##..r...r...r...r...r..........#################   the gaolers' gallery (a high ledge): the rope
   2  ##.........................j####################     tops r and the jump down j. Reached only up
   3  ###########################.####################     the ropes from below (section 5)
   4  ###############b###########.####################
   5  #######......................................###
   6  #######..m....m....m......mm.................###   the Rim: the four shafts in a row on a broad
   7  #######..O....O....O......OO......L...C......###     ledge, a marker m behind each (the Throat, the
   8  #######...................OO....A............###     Well, the Chimney, the Gullet). L = the ledger
   9  #######......................................###     (the hint), chest 1 at the gaolers' post.
  10  ###########.......#####################.....####     A = cs08_anchor_ninja (on the rim, between the
  11  ###########.......#####################.....####     Chimney and the Gullet)
  12  ###########...u...####...........b......#######   the chute cave (u: the keep's prison chute,
  13  ###########.......####...C........##############     bones); the bat cave (chest 2)
  14  ###########.........................############
  15  ##############################.#################
  ..                                .                   the entrance passage winds south
  35  ##############################.#################
  36  ##############################D#################   D = the door's arrival (the world mouth)
  37  ################################################
```

The jump down `j` lands on the entrance passage, near the door, at the entrance `from_gallery`. From the B1 floor
nothing leads back up to the gallery.

### B2, `elf-gloam-b2` (44x34): the Pockets (four, closed off from each other)

```
      0         1         2         3         4
      01234567890123456789012345678901234567890123
   0  ############################################
   1  #..........####..........####......#########
   2  #...^...b..####....^.....####..^...#########   P1 the Throat (west): a guano cave with bats b,
   3  #..........####...~~~~...####......#########     chest 3, rope R up
   4  #..C.......####...~~~~...####..#.###########   P2 the Well (middle): a dripping pool ~,
   5  #.......R..####......C.R.####..#.###########     chest 4, rope R
   6  #############################..#.###########   P3 the Chimney (east): a tall, narrow pocket,
   7  #############################..C.###########     chest 5, rope R
   8  #############################.R..###########
   9  ############################################
  10  ###############............^...............#   P4 the Gullet (south, the widest): chest 6,
  11  ###############.......................C....#     the Last Drop O to B3, rope R up
  12  ###############....O..............R........#
  13  ############################################
```

The real map is larger (44x34). Each pocket is a closed cave of 60-120 cells with its own fights. The four never
touch, and a test pins that (section 5). Each `^` is the landing under its B1 shaft, and each `R` climbs to its own
gallery cell on B1.

### B3, `elf-gloam-b3` (40x32): the Gaoler's Cells

```
      0         1         2         3
      0123456789012345678901234567890123456789
   0  ########################################
   1  ################..^...##################   ^ = the landing under the Last Drop
   2  ################......##################
   3  ##########c.c.c.c.c.c.c.c.##############   the row of cells c (bar gates, cages, bones)
   4  ##########................##############
   5  ##########c.c.c.c.c.c.c.c.####.....#####   east: one cell stands open: chest 7 (the site's
   6  ##########...............c....C..######     last chest: gear)
   7  #####################.##########.....###
   8  #####################B##################   B = the boss cell, the gaoler's chamber's one door
   9  ###############...........##############
  10  ###############....K......######....####   the gaoler's chamber: K = the boss chest
  11  ###############...........R.....A.b.####   R = the gaolers' rope up to B1's gallery
  12  ###############...........######....####   A = cs08_anchor_necromancer (the bat roost b)
  13  ########################################
```

## 4. The route from the door to the boss

1. Enter the cleft and go up the entrance passage, past the chute cave (the keep's iron chute and its bones), to the
   Rim.
2. At the gaolers' post, read the ledger: "Thieves to the Throat. Debtors to the Well. Deserters to the Chimney.
   Murderers to the Gullet, and from the Gullet to the Gaoler's own cells." Each shaft's marker gives its name.
3. Drop down the Gullet to B2 P4. (The other three shafts each land in a dead-end pocket with a chest and a rope that
   climbs back to B1's gallery, and from there a jump down to the entrance passage. A wrong shaft costs a walk and pays
   a chest.)
4. In P4, drop down the Last Drop into B3. Go along the row of cells to the gaoler's chamber door, the boss cell: the
   Gloam Gaoler and two skeletons. In the chamber: the boss chest and the roost.
5. The way out: the gaolers' rope up to B1's gallery, the jump down, then the passage to the mouth. Or EXIT.

## 5. The mechanic: shafts, one-way drops and the ropes (M4, with M8's same-map transition)

**What it does.**
- A shaft is a transition on a drawn hole (`shaft_small` 1x1, the Gullet `shaft_great` 2x2). Each targets a landing
  entrance on the floor below. No transition leads back up from the landing.
- A rope is a transition on the rope's foot cell that targets a gallery entrance on B1. There are five: P1-P4 and B3.
- The gallery's rope tops are blocking props, never transitions. So a rope is one way, up.
- The gallery's one exit is `j`, a same-map one-way transition (M8, proved in the CS-0 spike) to the entrance
  passage.
- No flags at all: the drops are layout (M4), as Howling Hollow's are.

**Visible states.** No flag-driven prop, so no L4 pair. Every drop and rope is drawn: shaft holes, landing heaps,
knotted ropes and rope tops (pieces 49-53). The landing tells you that you fell, and the rope tells you the way up.
`siteMechanicsVisible.test.ts` counts the drops as mechanics and wants a hint within 6 cells of each.

**Hints (L5).**

| Where | Line |
|-------|------|
| the ledger L (within 6 cells of the Gullet; the first mechanic on the walkthrough route) | "A gaoler's ledger, chained to its desk. Most pages have rotted." / "One survives: \"Thieves to the Throat. Debtors to the Well. Deserters to the Chimney. Murderers to the Gullet, and from the Gullet to the Gaoler's own cells.\"" |
| each marker m, beside its shaft, the Throat | "Cut into the rock: THE THROAT. A tally of marks runs under it." / "A cold draught breathes up from the hole." |
| the Well | "...THE WELL. You hear water far below." |
| the Chimney | "...THE CHIMNEY. The hole is narrow and very dark." |
| the Gullet | "...THE GULLET. Below the name another hand has scratched: \"the long way down\"." |
| a landing | "A heap of rubble and old bones where you landed. Grey light falls from the shaft far above." / "There is no climbing back that way." |
| a rope | "A prisoner's rope, knotted every arm's length, climbs to a crack in the roof." |
| a rope top on the gallery | "The rope's knots are frayed almost through. It held your climb, but it would not hold another." |
| the jump `j` | "The gallery ends in a drop to the passage below. You could jump it, but not climb back." |

**What it gates (L3), and why there is no bypass.** L3's S6 is about flags, and the Gloam has none, so the drops are
pinned by a structural test in `tests/sites/cs08.test.ts` (Q-8.1).
- With the Gullet's transitions removed, the boss, chest K, chest 7 and the necromancer anchor become unreachable.
- With the Last Drop removed, the same.
- B2's four pockets are four separate walking components.
- B3 joins the rest only by the Last Drop in and the rope out.
- No gallery cell is a transition down. The gallery is unreachable from B1's floor.

Without the last two rules, the gallery would be a hub: up from any pocket, then down a rope into P4. The Gullet would
be bypassed. That is the A1 beacon-stair fault, closed here by making every rope one way.

## 6. Reloads and stranding

- No flags, timers or counters. A reload puts the party where it saved, with nothing changed.
- From every cell there is a way out without EXIT:

| Where | Way out |
|-------|---------|
| B1's floor | the passage to the mouth |
| the gallery | the jump down |
| each pocket | its rope |
| B3 | the gaolers' rope |

- S2 and S2' hold, and EXIT works on all three floors.
- The only one-way cost is the walk: a party that drops the wrong shaft climbs out and walks round, about 40 steps.

## 7. Fights and chests

`encounterChance: 8` on all three floors. Undead and winged things from the S6-S9 pool (the original has no bat enemy; the
gargoyle is the band's winged thing; the bats are the field sheet's, flavour only, Q-8.3):

| Floor | Rows |
|-------|------|
| B1 | skeleton x3-4 / shadow x1-3 / ghoul x2-3 / gargoyle x1-2 / crawler x1 |
| B2 | ghast x2-3 / shadow x2 + ghast x1 / gray_ooze x1-2 / gargoyle x2 / bloodbones x1 |
| B3 | ghast x2-3 / skeleton x4-5 / shadow x2 / ghoul x3 + ghast x1 / bloodbones x1 + shadow x2 |

No `tableExceptions` entry is needed.

**Chests: 8, band B3** (gold 250-900, gear cap 2, consumables up to 150):

| Floor | Chests |
|-------|--------|
| B1 | the gaolers' post, the bat cave |
| B2 | P1, P2, P3, P4 (one each) |
| B3 | the open cell (the site's last chest: gear, tier 1-2); the boss chest (gear, tier 3) |

Every wrong shaft is paid with a chest.

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `gloam_gaoler`, **136 Gloam Gaoler**, `baseEnemy: wraith`, `tuned: true`, sprite `gloam_gaoler` |
| Description | "The Western Keep's last gaoler, bound in the chains of his office. He still keeps his cells, though his prisoners are only bones." |
| Escort | two `skeleton` (his prisoners' bones, still in their fetters): 136 px on screen against the Gaoler's 173. **Not the plan's two `shadow`**: the shadow sheet draws at 2.5 and stands 190 x 158 px, larger than a 1.2x wraith (173 x 84), so the escorts would read as grander than the boss, the Deserter Mate fault (Q-8.2) |
| Stats | At the target level, L13 (index Q1): hp 1,200, str 20, agi 22, int 1, vit 6, luck 5, attack 30, defense 8, magicDefense 60, accuracy 24, hits 2, evade 70 (the wraith's 90, eased). `attackStatus: [stun]` (the wraith's cold grip). Protect status, poison_stone, death, earth. Weak to fire, resist ice, undead. xp 1,400, gold 800 |
| Phase | at 50 %, "The Gaoler's chains whip loose, and he strikes faster!" (hits 3) |
| Encounter | `isBoss`, flag `CS08_BOSS`. Its message: "The Gloam Gaoler rises in his chains! \"Back to your cells!\"" |
| Look (A+C) | One ramp, the wraith's eight blue robes `#182942 #29394a #394a63 #4a5a73 #5a6b84 #6b8c9c #84a5bd #9cc6d6` to dusk violet ("gloam") `#211831 #312942 #42395a #524a6b #635a84 #7b739c #9c94b5 #bdb5d6`. The rust-red chains are kept as they are: they are his office. Scale 2.4 (1.2x the wraith's 2), despur plus Scale2x |

## 9. Place type, materials and inspect flavour

**Place type `cavern`** (new):

| Material | Placeholder | Pack piece |
|----------|-------------|------------|
| floor | `ar_cave`, tinted violet | 70 |
| rubble | `ar_temple_rubble_cool` | |
| wall face | `temple_wall_face`, cave tint, violet | 71 |
| wall top | `temple_wall_top`, shade 0.3 | |

Props: the shafts, landings, ropes, rope tops, bat roosts, guano, markers, the gaoler's desk, the prison chute,
`ar_cage_floor`, `ar_cage_hanging`, `ar_bar_gate`, `ar_wall_chains`, `ar_bone_pile`, `ar_skull`,
`ar_skeleton_slumped`, `ar_stalagmite`, `ar_cobweb`. No torches: the light is the dusk that falls down the shafts.

**Default lines** (L1):

| Prop | Line |
|------|------|
| shaft (seen from a neighbour; the shaft itself is a drop) | its marker's line |
| bat roost | "Bats hang from the rock in hundreds, wrapped in their wings." / "One opens an eye at you." |
| guano | "A heap of bat droppings, ankle-deep." / "The smell is beyond words." |
| prison chute | "A rusted iron chute comes down through the rock from somewhere above." / "From the Western Keep's cellars. This is where its prisoners came out." |
| cell / bar gate | "A cell cut in the rock, its bars rusted open." / "A name is scratched on the wall inside, over and over." |
| desk | the ledger line |

**Special lines** (Q8):

| Place | Line |
|-------|------|
| the chute's bone heap | "Bones lie heaped under the chute's mouth, some still in fetters." |
| the open cell on B3 | "This cell's door has been torn from its hinges, from the inside." |
| the gaoler's chamber | "A ring of keys hangs on a nail, every key rusted solid." / "The Gaoler never needed them. Nothing here ever left." |

**Flavour NPCs** (Q-8.3): two or three wandering bats (the existing `bat` field sheet, the keep's), only in B1's wide
caverns and P1. They have a line ("The bat squeaks and flits off into the dark.") and no action, and stand clear of
`no_static_chokepoints`.

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs08_anchor_ninja` | B1, the narrow rim between the Chimney and the Gullet ("cross the shafts unseen") |
| `cs08_anchor_necromancer` | B3, the bat roost off the gaoler's chamber (the Bat King's roost in Remix) |

## 11. Risks and open questions

| # | Question | Recommendation |
|---|----------|----------------|
| Q-8.1 | L3 for drops: S6 checks only flags, so a bypassed drop would pass `npm run sites`. Option: a structural assertion in `tests/sites/cs08.test.ts` (with a drop removed the boss is lost; the pockets are separate; no gallery transition down), with a RED fixture of a two-way rope. Or a general S6 extension to intra-site one-way transitions. | **The per-site test now**, and the general S6 extension when CS-3 (site 28's drops) needs it too |
| Q-8.2 | Escorts: skeletons in place of the plan's shadows, because the shadows would out-size the boss. The alternative is the Gaoler at 2.95 (1.47x the wraith, outside the "about 1.2x" rule). | **Two skeletons** |
| Q-8.3 | Wandering bats as flavour NPCs: the user's own keep bats, and the atlas's Bat King. | **Yes**, two or three, wide caverns only |
| Q-8.4 | The boss's name: the atlas's Bat King is the Remix signature foe. Classic reuses the wraith's art, and a wraith named "Bat King" would read wrong. | **Gloam Gaoler** in Classic. The Bat King stays the Remix foe at the same cell |
| Q-8.5 | The door's owner (section 2): the cell beside the keep lies in an EARTH zone rect. | Confirm in CS-2-W, with the south-west fallback |
| Risk | The mouth sits 2 cells from the LM5 keep icon. | The brief asks for the keep's slate tones and a narrow cleft, so the two read as one crag |
