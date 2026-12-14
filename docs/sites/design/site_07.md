# Site 7 (cs07): Webwood, design sheet (CS-2, lesson L7)

Band B3 (S6-S9, both maps B3). Tier 1: two maps, one mechanic, webs that block passages until a torch burns them (M2
levers with `requiredFlag`). Plan rows: 7.1 site 7, 9.3. Atlas: section 4 site 7 (a thicket and hollow trees; the
Broodmother, the insect family) and section 5 (Apothecary: gather bitter webwort from the burned hollow).

## 1. Concept and story

Elfheim's woodcutters cut their oak in the river-cut wood west of the marsh road. One spring a brood came up out of
the delta, and webs as thick as rope closed the cart track. The woodcutters fought back with pitch torches. Then the
camp went quiet. Their tents are stitched to the ground with silk, their boots stand empty at the doors, and long
bundles hang from the branches. At the wood's heart, the great hollow oak the woodcutters never dared to fell is
sheeted over with web. Under it, in the roots, the Broodmother has made her nest.

This site is about what you can see and must clear: the webs stand in plain view, and the torch is the answer. That
sets it apart from the barrow, where the doors are hidden, and from the Gloam, where you cannot go back.

## 2. Where it is and how it is reached

- **Door.** A world door. The `webwood_thicket` icon (art piece 3, 2x2) stands on the east edge of the river-cut wood
  west of the marsh road, about (84-85, 205-206). Its door is the walkable cell under it, about (85, 207); the build
  picks it with `world_pin.py`.
  - The wood is in Elfheim's walking component, about 70 steps from the gate on foot (measured on the committed
    source). It lies in `elf_fields`.
  - The road it faces is the king's road from Elfheim round the fells (`elf_marsh`).
  - Spot `elf_s_webwood` (`land`), with an `extra` site entrance, a `later_doors.DOORS` row, and the object in
    `elf/world_sites_cs.py`.
- **Reach.** On foot (S6 on), on the way to or back from the Marsh Cave, 12 or more cells off the road.
- **Keep clear** of the `elfheim-marsh` approach (the last 8 steps into the Marsh Cave come from the west, far to the
  south at y 229) and of the corridor's fords. Re-run `approaches`, `prewalk`, `routes`, `fords`, `sites` and
  `coverage`.
- **Clues** (optional under L5; proposed):
  - Elfheim's gardener (`elfheim_gardener`), a line on each branch: "My best webwort came from the woodcutters' camp in
    the west wood, past the marsh road. Then webs as thick as rope came up from the delta, and the camp went quiet.";
  - a world look cell beside the icon: "Dark trees, their crowns sheeted grey with web. A cart track runs into the
    gloom under them.";
  - in `sites.yaml` `clues`: the gardener (`says: "woodcutters' camp"`) and the look cell.

## 3. Floors

Rough sketches. Legend:

| Mark | Meaning |
|------|---------|
| `T` | tree wall (the webbed canopy) |
| `.` | leaf litter |
| `,` | the old cart track |
| `W` | a web, 1x1 (`CS07_WEB_*`) |
| `YY` | the brood web, 1x2 |
| `GG` | the great web in the oak's mouth |
| `O` | the great oak (4x4) |
| `R` | the torch rack (`CS07_TORCH`) |
| `n` | the woodcutters' board (the hint) |
| `c` | the cold campfire |
| `k` | a chopping block or a cocoon |
| `t` | a tent |
| `!` | the brood ambush cell |
| `C` | a chest |
| `B` | the boss cell |
| `K` | the boss chest |
| `A` | an anchor |
| `D` | the door |

### Ground, `elf-webwood` (56x44): the thicket

```
      0         1         2         3         4         5
      01234567890123456789012345678901234567890123456789012345
   0  TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
   1  TTTTTTTTTTTTTTTTTTTTTTOOOOTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
   2  TTTTTTTTTTTTTTTTTTTTTTOOOOTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT   the great oak; its hollow (GG) is the only way
   3  TTTTTTTTTTTTTTTTTTTTTTOGGOTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT     down, the root steps inside it
   4  TTTTTTTTTTTTTTTTTTTTTTOGGOTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT     (CS07_GREAT_WEB)
   5  TTTTTTTTTTTTTTT......................TTTTTTTTTTTTTTTTTTT
   6  TTTTC..!...YY..........................W.....k...C.TTTTT   west: the brood web YY (CS07_WEB_BROOD) to the
   7  TTTT.........TTT......................TTTTTk...kk...TTTTT     nursery: the ambush cell ! and chest 3
   8  TTTT..k......TTTTTTT.......H........TTTTTTTTTT......TTTTT   east: the glade web W (CS07_WEB_GLADE) to the
   9  TTTTTTTTTTTTTTTTTTTTTTTT.....TTTTTTTTTTTTTTTTTTTTTTTTTTTT     cocoon glade: chest 2
  10  TTTTTTTTTTTTTTTTTTTTTTTTT,TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT   the heart clearing, H = the scorched stump
  11  TTTTTTTTTTTTTTTTTTTTTTTTTWTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT   W = the track web (CS07_WEB_TRACK), in a
  12  TTTTTTTTTTTTTTTTTTTTTTTT,,,TTTTTTTTTTTTTTTTTTTTTTTTTTTTT     one-cell gap between two great trunks
  13  TTTTTTTTTTTTTTTTTTTTTTT,,n,,TTTTTTTTTTTTTTTTTTTTTTTTTTTT   n = the woodcutters' board: "camp west"
  14  TTTTTTTTTTTTTTTTTTTTTTT,,,,,TTTTTTTTTTTTTTTTTTTTTTTTTTTT
  15  TTTTTTTTTTT............,,,,TTTTTTTTTTTTTTTTTTTTTTTTTTTTT   the junction: a deer path west
  16  TTTTTTTTTT..TTTTTTTTTTT,,,TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
  17  TTTTT.....t...t.TTTTTTT,,,TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT   the woodcutters' camp (a dead end):
  18  TTTTT..R...c..k.TTTTTTT,,,,TTTTTTTTTTTTTTTTTTTTTTTTTTTTT     tents t, the cold campfire c, the chopping
  19  TTTTT..C........TTTTTTTT,,,,,TTTTTTTTTTTTTTTTTTTTTTTTTTT     block k, the torch rack R, chest 1
  20  TTTTTTTTTTTTTTTTTTTTTTTTT,,,,,,TTTTTTTTTTTTTTTTTTTTTTTTT
  ..  (rows 21-41: the cart track winds south-east through the wood, fights on the way, a stream
  ..   to ford by a fallen trunk)
  42  TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT,,,TTTTTTTTT
  43  TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTDTTTTTTTTTT   D = the door from the world
```

### Below, `elf-webwood-b1` (40x32): the hollow, the roots under the oak

```
      0         1         2         3
      0123456789012345678901234567890123456789
   0  ########################################
   1  ##################<#####################   < the root steps up into the oak
   2  #################...####################
   3  #################...######......########
   4  #################....W.......A..C.######   east: the hollow web W (CS07_WEB_HOLLOW) to the
   5  ##################..#######......#######     burned hollow: webwort, chest 4, A = the
   6  ##################..####################     apothecary anchor
   7  ##########.......#..####################
   8  ##########..C....#..####################   west: the root cellar (open): chest 5
   9  ##########...........###################
  10  ###################..###################
  11  ###.....#########....###################
  12  ###..C..........#....###################   far west: the deep tunnel (open): chest 6,
  13  ###.....#########.W.#####################     the site's last chest (gear)
  14  ##################.#######################   W = the nest web (CS07_WEB_NEST)
  15  ##################B#####################   B = the boss cell, the nest's one way in
  16  ##############..........################
  17  ##############..NN..K...################   the nest chamber: NN = the brood nest, K = the boss chest
  18  ##############..NN.A....################   A = the beastmaster anchor (the nest's edge)
  19  ##############..........################
  ..
  31  ########################################
```

## 4. The route from the door to the boss

1. From the world door, follow the cart track north-west, with insect fights on the way.
2. Where the track meets two great trunks, the track web blocks the way. The woodcutters' board beside it, half webbed
   over, points west: "CAMP WEST. KEEP A TORCH LIT."
3. Take the deer path west to the woodcutters' camp and take the one dry torch from the rack (`CS07_TORCH`).
4. Back at the track web, burn it (`CS07_WEB_TRACK`) and go north into the heart clearing.
5. Two optional webs open off the clearing: east, the glade web to the cocoon glade (chest 2), and west, the brood web
   to the nursery, where an ambush of spiders guards chest 3.
6. Burn the great web over the hollow oak's mouth (`CS07_GREAT_WEB`) and go down the root steps.
7. **B1.** The root tunnel goes south. The hollow web (east, optional) opens on the burned hollow: webwort, chest 4
   and the apothecary anchor. The root cellar (chest 5) and the deep tunnel (chest 6) are open side ways.
8. Burn the nest web (`CS07_WEB_NEST`). The boss cell beyond it: the Broodmother and two black widows. Then the nest:
   the boss chest and the beastmaster anchor.
9. The way out is back up the root steps and the track, or EXIT.

## 5. The mechanic: the torch and the webs (M2 with `requiredFlag`)

**What it does.**
- The torch rack is a lever: `setFlag: CS07_TORCH`, `once`.
- Each web is a lever on its own blocking cell (an inspect cell with `requiredFlag: CS07_TORCH`, `setFlag:
  CS07_WEB_<n>`, `once`, and `blockedText`). A patch on its flag turns the cell to walkable ground and draws the
  burned web.
- The great web is a 2x2 lever on the oak's mouth. Its patch opens the hollow and the root-step transition to B1,
  which also carries `requiredFlag: CS07_GREAT_WEB`.
- The brood ambush is an existing scripted encounter (M14) on the nursery's first cell past the brood web: black
  widows x3 and a tarantula, `isBoss: false`, its own flag `CS07_BROOD`, once.

**The torch rack.**

| When | Text |
|------|------|
| before | "A rack of pitch torches by the cold fire. Three are black with damp. One is still dry." / "Take it?" |
| on the pull | "You light the torch from your tinderbox. It spits and roars, and the webs nearby curl from the heat." |
| after | "Only the rotten torches are left in the rack." |

**A web.**

| When | Text |
|------|------|
| without the torch (`blockedText`) | "A web as thick as rope closes the way, from trunk to trunk." / "Steel only tangles in it. It would take fire to clear." |
| with the torch | "The web hangs across the way. Burn it?" |
| on the pull | "The web flares and shrivels to black threads. The way is clear." |
| after | "Burned threads hang from the trunks." |

**The brood web.**

| When | Text |
|------|------|
| without the torch | "This web is hung with pale sacs the size of a fist. Something moves inside them." / "You would need fire to get past it." |
| with the torch | "...Burn it?" |
| on the pull | "The sacs pop and hiss in the flames. Beyond the smoke, something stirs." |

The ambush is on the next cell (`CS07_BROOD`): "Spiders pour out of the ashes!"

**The great web.** Before: "Layer on layer of web fills the oak's hollow like a sail." / "Burn it?" On the pull:
"The great web goes up in a sheet of flame. Root steps lead down into the dark of the oak."

**Visible states (L4).**

| Prop | Flag | Pair |
|------|------|------|
| the rack | `CS07_TORCH` | full / taken (pieces 17 and 18) |
| each web | its flag | whole / burned (pieces 19 and 20) |
| the great web | `CS07_GREAT_WEB` | whole / burned (pieces 21 and 22) |
| the brood web | `CS07_WEB_BROOD` | whole / burned (pieces 23 and 24) |

**Hints (L5, within 6 cells).**
- The woodcutters' board at the track web: "A woodcutters' board, half webbed over. An arrow points west: CAMP. Under
  it, in a hurried hand: KEEP A TORCH LIT."
- At the camp, the cold campfire beside the rack: "A ring of stones and cold ash. Charred torch ends lie in it. The
  woodcutters fought back with fire."
- Each web's own text is its hint (the A1 rule, CS-L37: the plate's hint is the plate).

**What each flag gates (L3), and why there is no bypass.**

| Flag | Gates | Why there is no other way |
|------|-------|---------------------------|
| `CS07_TORCH` | every web, so everything past the track web: 6 of the 7 chests, the boss and both anchors | The rack is reached from the door with no web on the way. The camp is a dead end off the junction, south of the track web |
| `CS07_WEB_TRACK` | the heart clearing and all beyond it | The clearing is closed by tree wall on every side but this gap, the glade web, the brood web and the oak's mouth. The glade and the nursery are dead ends. The camp's deer path joins the track only at the junction, south of the web |
| `CS07_WEB_GLADE` | chest 2 | |
| `CS07_WEB_BROOD` | chest 3 (and the ambush) | |
| `CS07_GREAT_WEB` | all of B1: the boss, chests 4, 5, 6 and K, both anchors | The root steps are B1's only link to the thicket |
| `CS07_WEB_HOLLOW` | chest 4 and the apothecary anchor | |
| `CS07_WEB_NEST` | the boss, chest K and the beastmaster anchor | |

**The bypass to watch: walk-behind tree tops.** An outdoor wood is built from tall tree props. The compiler's
walk-behind rule (`walk_behind.settle`) opens a tall prop's top rows when that joins cells no more than 8 steps
apart, so a tree top beside a web could let the party step round it. Build the gates' walls from wall ground (the
canopy material), not from deco trees. Give every tall prop within 2 cells of a web, and the great oak, `behind_rows:
0`. The solver's S6 reads the compiled map, so it would catch a bypass. This is the A1 beacon lesson, applied before
the build.

## 6. Reloads and stranding

- Every flag is saved: the torch, every burned web and the ambush. Nothing is in memory, so a reload changes nothing,
  and no web grows back.
- The camp and the rack are always reachable from the door. Every web is burned from the side the party stands on,
  and nothing closes.
- S2 and S2' hold from every state, and EXIT works on both maps.

## 7. Fights and chests

`encounterChance: 8` on both maps. Insects from the S6-S9 pool (the band pool keeps S4's and S5's kin):

| Map | Rows |
|-----|------|
| thicket | black_widow x2-4 / tarantula x1-2 / crawler x1-2 / cobra x1 + tarantula x1 / scorpion x1 |
| hollow | black_widow x3-5 / tarantula x2-3 / crawler x2 / scorpion x1-2 / gigas_worm x1 |

The ambush (scripted, once) is black_widow x3 and tarantula x1. No `tableExceptions` entry is needed.

**Chests: 7, band B3** (gold 250-900, gear cap 2, consumables up to 150):

| Map | Chests |
|-----|--------|
| thicket | the camp's strongbox, the cocoon glade, the nursery |
| hollow | the burned hollow, the root cellar; the deep tunnel (the site's last chest: gear, tier 1-2); the boss chest (gear, tier 3) |

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `broodmother`, **135 Broodmother**, `baseEnemy: tarantula`, `tuned: true`, sprite `broodmother` |
| Description | "A pale spider as broad as a cart, mother of every web in the wood. Her silk holds what is left of the woodcutters." |
| Escort | two `black_widow`, glossy black with a red hourglass at 2.0: 90 x 170 px on screen against the Broodmother's 127 x 230. Both are in the band's tables |
| Stats | At the target level, L13 (index Q1): hp 1,300, str 16, agi 12, int 1, vit 10, luck 5, attack 26, defense 16, magicDefense 50, accuracy 20, hits 2, evade 26. `attackStatus: [poison]` (the tarantula's venom). xp 1,400, gold 800 |
| Phase | at 50 %, "The Broodmother rears up and spits venom!" (hits 3) |
| Encounter | `isBoss`, flag `CS07_BOSS`. Its message: "The Broodmother drops from the dark above her nest!" |
| Look (A+C) | Two ramps: the tarantula's six orange-browns `#734231 #8c5239 #944221 #9c6339 #bd6b39 #ce8c5a` to ash-white silk `#5a635a #737b73 #848c84 #a5ada5 #c6cec6 #e7efe7`; its dark browns `#291818 #422121 #4a2929 #633931` to venom violet-black `#211029 #311839 #422152 #52296b`. Scale 2.4 (1.2x the tarantula's 2), despur plus Scale2x. A ghost-pale mother over two black daughters |

## 9. Place types, materials and inspect flavour

**Place type `thicket`** (new, outdoor, the ground map):

| Material | Placeholder | Pack piece |
|----------|-------------|------------|
| floor | `ar_dirt`, shaded | 65 |
| track | `ar_dirt`, a lighter shade with ruts | |
| wall top | `ar_forest`, dark and grey-tinted | 66 |
| wall face | `temple_wall_face`, shaded dark brown | 67 |

Props: the webs, the great oak, the tent, the campfire, the chopping block, the rack, the cocoon, the board,
`ar_bone_pile`, `ar_skull`, `ar_cobweb` and `ar_mushrooms_glow`.

**Place type `hollow`** (new, below):

| Material | Placeholder | Pack piece |
|----------|-------------|------------|
| floor | `ar_wood_floor`, darkened | 68 |
| wall face | `temple_wall_face`, brown | 69 |

Props: the webs, the root steps, the webwort, the brood nest, the cocoon, `ar_bone_pile`, `ar_skull`.

**Default lines** (L1):

| Prop | Line |
|------|------|
| tent | "A woodcutter's tent, its flap stitched to the ground with web." / "Inside: a bedroll, and a pair of boots with no one in them." |
| chopping block | "An axe is still sunk in the block. Threads bind its handle." / "Someone left in a hurry." |
| cocoon | "A long bundle of web hangs from a branch, the size of a man." / "You do not open it." |
| campfire | the hint line above |
| board | the hint line above |
| burned web | "Burned threads hang from the trunks." |
| great oak | "The great oak of the wood, too old and too broad to fell." / "Its bark is grey with web up to the crown." |
| webwort | "Pale, bitter-smelling fronds push up through the ash where the web burned." / "Webwort. Elfheim's gardener would want some." (the apothecary anchor) |
| brood nest | "A nest of silk and small bones, wider than a cart." / "Scraps of a woodcutter's coat are woven into it." |

**Special lines** (Q8):
- The scorched stump H in the clearing: "A stump burned black. Torch ends lie round it in a ring." / "The woodcutters
  made their stand here."
- A woodcutter's tally on the camp tent's pole: "Cut into the pole: a tally of days, eleven marks, then nothing."

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs07_anchor_apothecary` | B1, the burned hollow where the webwort grows (behind `CS07_WEB_HOLLOW`) |
| `cs07_anchor_beastmaster` | B1, the edge of the brood nest (past the boss cell) |

## 11. Risks and open questions

| # | Question | Recommendation |
|---|----------|----------------|
| Q-7.1 | Placement: the river-cut wood west of the marsh road (about 70 steps from Elfheim, where two streams braid through the trees to the west coast), or the delta wood by the little tarn just south-west of the Marsh Cave (about 94 steps). | **The west wood.** It is farther from the Marsh Cave's approach, so `approaches` stays clear, and it is bigger |
| Q-7.2 | The brood ambush: a scripted fight behind the optional brood web. It is not a second mechanic (M14 exists), but it is a fight the party cannot avoid once it goes in. | **Keep it.** It is the wood's one surprise, behind an optional web, and the chest pays for it |
| Q-7.3 | Should the torch be lost when the party leaves the wood? Plan 8 rule 7 models carried objects as flags, and a lost torch would need a timer (M11, CS-6). | **No.** The torch is a saved flag, as A1's levers are |
| Risk | Walk-behind trees opening a way round a web (section 5). | Gate walls of wall ground, `behind_rows: 0` near webs, S6 on the compiled map |
