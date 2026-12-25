# Site 10 (cs10): the Melmond Undercroft, design sheet (CS-3, lesson L7)

Band B4 on both maps (S11-S13 in the atlas). Tier 1: two floors, 8 chests. One mechanic: **the rot mist, cleared at
the fonts** (M2 levers that open patches). Plan rows: 7.1 site 10, D-CS19 (a hatch in each ruin), 9.4. Atlas: section 4
site 10 (the renegade witch, Coven step 2), section 5 (Warlock: the Plague Curse hex).

**Status: approved (user, 2026-12-08)**, every recommendation accepted (index Q1-Q12).

## 1. Concept and story

Melmond is dying from the root up. The townsfolk say it is the Vampire in the Cavern of Earth; the truth (the original's) is the
rotting Earth crystal. Under the two houses that fell in the first winter of the rot are their cellars, and under the
cellars the old **plague crypt**, where Melmond laid its dead in a sickness two hundred years ago. The crypt's fonts
were fed by the town spring and kept the rot down there. When the crystal began to rot, the spring failed, the fonts ran
dry, and the rot mist rose through the crypt into the cellars until the houses above came down.

Someone went down to master it rather than cure it: a Melmond apothecary who studied with the Coven of Rotting Row
(site 2). He breathes the mist and calls it power. The cellars tell the families' story (the north ruin's family "went
south to Pravoka", the south ruin's "GONE TO THE QUAY", both in the existing ruin texts); the crypt tells the old plague's
and his.

## 2. Where it is and how it is reached

- **Doors (D-CS19).** A cellar hatch inside each of Melmond's two ruins (`earth/town_melmond.py` `RUINS`, 5x4
  footprints at (31, 3) and (36, 21)). The hatch is the ruin's free floor cell at (dx 2, dy 2): (33, 5) and (38, 23),
  entered from (dx 2, dy 3) in front of it. A new helper `earth/town_melmond_undercroft.py` keeps the town script's edit
  small. Named entrances `melmond_undercroft_a` (north) and `_b` (south), both into `ert-undercroft-b1`; they share
  `melmond`'s walking component (4.2 item 2; the `sites` line checks the town's labelling with and without them).
  `townLandmarks.test.ts` is updated (the ruins' plans gain one cell each; their texts stay and gain a line).
- **Reach.** Melmond opens at S10 (`opensAfter: [S10]`: the canal, then by ship to `ert_melmond`). A town door, so no
  spot and no world compile.
- **Why the difficulty fits.** Boss level **L14** (index Q1). A town door sits at its town's own distance: the party
  arrives in Melmond at the end of S10 (band top 14), before the Vampire (S11, top 16). So the Undercroft's boss is at
  the arrival level, not the Vampire's. It is no harder than the Deepmine, which a party has usually done first.
  No story-flag gate is needed: the town is reached only after the canal.
- **Clues** (L5):
  - `melmond_well_keeper` (by the dry well on the green): "The well went dry the year the houses fell. My grandmother said
    the old fonts under the town were fed from the same spring. Now the rot comes up through the cellars instead.";
  - a new look line on each ruin's hatch: "A cellar hatch, its boards furred with grey rot. A sour mist breathes up through
    the cracks.";
  - `sites.yaml` `clues`: `{map: melmond, npc: melmond_well_keeper, says: "fed from the same spring"}`,
    `{map: melmond, near: melmond_undercroft_a, says: "sour mist"}`.

## 3. Floors

`#` ceiling, `F` a face row (every wall over a floor is ceiling + 2 face rows, L23). Legend:

| Mark | Meaning | Mark | Meaning |
|------|---------|------|---------|
| `.` | cellar / crypt floor | `,` | rot-crusted floor (ground 2) |
| `M` | a mist bank (thick rot mist: blocks) | `f` | a font, on the wall face above (a wall prop facing south) |
| `g` | the font's gutter (a floor channel) | `<` `>` | the hatch ladders / stairs |
| `n` | burial shelves (wall props) | `o` | an ossuary pit (lying, blocks) |
| `C` | chest | `B` / `K` | boss cell / boss chest |
| `A` | anchor | `H` | hint |

### B1, `ert-undercroft-b1` (44x34): the Cellars

```
      0         1         2         3         4
      01234567890123456789012345678901234567890123
   0  ############################################
   1  #####FFFFFFFFFFF##############FFFFFFFFF#####
   2  #####FFFFFFFFFFF##############FFFFFFFFF#####   north: the cellar under the north ruin
   3  #####..<....C..##############.....f...#####     (< hatch A; chest 1 among the wine racks)
   4  #####..........FFFFFFFFFFFFFFF.....g...#####   north-east: the old cistern room and font 1 (f):
   5  #####..........FFFFFFFFFFFFFFF.....g...#####     dry until you turn its tap (CS10_FONT_1)
   6  #####..H...........................g...#####   the gutter (g) runs south to the mist bank
   7  ###########.##################.....g...#####
   8  ###########.###########FFFFFFFFFF##MMM######   M = mist bank 1, filling the crypt stair's
   9  ###########.###########FFFFFFFFFF##MMM######     passage wall to wall (cleared by font 1)
  10  #####FFFFFF.FFFFFFF####.........##...>######   > the crypt stair down to B2
  11  #####FFFFFF.FFFFFFF####...C.....##...#######   the cooper's store (chest 2)
  12  #####......,,......####.........#############
  13  #####..<...,,...C..####.##################       south: the cellar under the south ruin
  14  #####......,,......#####                          (< hatch B; chest 3 by the coal chute)
  15  #####..............#                              (rows 15-33: the old drain and a dead-end
                                                       tunnel with a rat nest; no chest)
```

The two cellars join by the tunnel at x 11 (no mist): the two hatches are two ways into one floor. Font 1 is in the
cistern room, reached from either cellar; its gutter runs into mist bank 1 over the crypt stair.

### B2, `ert-undercroft-b2` (48x38): the Plague Crypt

```
      0         1         2         3         4
      012345678901234567890123456789012345678901234567
   0  ################################################
   1  ################FFFFFFFFFFFFFFFF################
   2  ################FFFFFFFFFFFFFFFF################
   3  ################..<.....f.......################   < up to B1; font 2 (f) in the entry hall
   4  ################........g.......################
   5  ####FFFFFFFFFFFF........g.......FFFFFFFFFFFF####
   6  ####FFFFFFFFFFFF........g.......FFFFFFFFFFFF####
   7  ####.n.n.n.n.n.MMM......g.......MMM.n.n.n.n.####   the bone aisles west and east, each behind
   8  ####....C......MMM......g.......MMM.......C.####     its own mist bank (2W, 2E) cleared by font 2:
   9  ####.n.n.n.n.n.#####FFFFgFFFF#######n.n.n.n.####     chests 4 and 5
  10  ####...........#####FFFFgFFFF#####..........####
  11  ####.....f.....#####....g....#####..........####   font 3 (west aisle's end) clears bank 3 on the
  12  ####.....g.....#####..ooooo..#####..........####     ossuary's south arch
  13  ####.....g.....#####..ooooo..#####..........####   the ossuary (o, a bone pit) in the middle
  14  #########g##########.........##################
  15  #########ggggggggggggMMMMMMMMM###################   M = bank 3 across the south arch
  16  #########FFFFFFFFFFFF.........FFFFFFFFF#########
  17  #########FFFFFFFFFFFF.........FFFFFFFFF#########
  18  #########............,,,,,,,,,..f......#########   the rot hall (ground 2 crusted); font 4 (f)
  19  #########..C.........,,,,,,,,,..g...C..#########     clears bank 4 before the sanctum;
  20  #########............,,,,,,,,,..g......#########     chests 6 and 7 (7: the site's last, gear)
  21  ###############################MMMg#############   M = bank 4
  22  ##########################FFFFF...FFFFFF########
  23  ##########################FFFFF...FFFFFF########
  24  ##########################.....B........########   B = the boss cell, the sanctum's one arch
  25  ##########################..A.....K.....########   the sanctum: the Magus's alembics (A = warlock
  26  ##########################..............########     anchor), K = the boss chest
  27  ################################################
```

## 4. The route from the door to the boss

1. Melmond: either ruin's hatch (both lead into B1).
2. **B1.** The hint by hatch A (H): the ruined family's note. Find the cistern room; turn font 1's tap
   (`CS10_FONT_1`): clean water runs into its basin and down the gutter, and mist bank 1 thins away. Down the crypt stair.
3. **B2.** Font 2 in the entry hall clears the two aisle banks (`CS10_FONT_2`): chests 4 and 5, and the west aisle's
   end, where font 3 (`CS10_FONT_3`) clears the ossuary's south arch. The rot hall: font 4 (`CS10_FONT_4`) clears
   the last bank. The boss cell: the Plague Magus and two ghouls. The sanctum's chest.
4. Out: back up the stairs and either hatch, or EXIT (to `melmond`, hatch A's arrival).

## 5. The mechanic: the rot mist and the fonts

**What it does.** A mist bank is a set of floor cells drawn under thick rot mist and **blocked** (terrain Wall) while
its font is dry: "You choke on the mist and back away." A font is a wall prop facing south (L24: reached only from the
cell below it, solid wall behind) with an inspect lever: `setFlag: CS10_FONT_<n>`, `once`. Its flag opens patches: the
font's basin and spout drawn flowing, its gutter drawn wet, and the bank's cells turned to plain floor (the mist gone;
L22, nothing left behind). One flag per font, so each gate is exactly one patch group.

Why it reads in play: the gutter is a visible stone channel on the floor from the font to the mist bank, so the player
sees the water run to the mist before it clears: a physical cause, no teleport of state. Font 2 feeds two gutters,
one to each aisle.

**A font.**

| When | Text |
|------|------|
| before (`text`) | "A stone font under a bronze spout shaped like a lily. Its basin is dry and furred with grey rot." / "A tap is set under the spout. Turn it?" |
| on the pull | "Far off, pipes knock. Then water, clear and cold, runs from the spout into the basin and down the gutter." / "Where it runs, the mist draws back." |
| after | "Clean water runs from the spout. The air round it smells of rain." |

**A mist bank** (look line on its first cell, inspected from the cell in front):

| When | Text |
|------|------|
| unflagged | "Grey-green mist fills the passage from wall to wall. Its breath is sour and thick." / "You cannot go on in it." |
| flagged | (the passage; no look) |

**The mist's look.** A tileable 2x2 overlay of thick, sickly mist with a darker heart, drawn over the bank's cells and
code-feathered at its edges (L19). Index Q4 asks whether it also drifts (a slow ambient, as the smoke and the water
shimmer); I recommend yes.

**Visible states (L4, L20).**

| Prop | Flag | Pair |
|------|------|------|
| each font (4) | `CS10_FONT_<n>` | dry and crusted / flowing (`cs3-undercroft`: `font_dry` / `font_flowing`) |
| each gutter (about 30 cells) | `CS10_FONT_<n>` | dry channel / water running, north-south and east-west (`gutter_ns_dry` / `_wet`, `gutter_ew_dry` / `_wet`) |
| each mist bank (5 banks, 22 cells) | `CS10_FONT_<n>` | mist / carved passage (`mist_bank`; the ON frame is the floor itself) |

**Hints (L5).**
- By hatch A, a note pinned to a cask: "The fonts kept it down when the spring ran. Find the cistern." (6 cells from
  font 1's path; the font is 13 cells away, so a second hint sits by the cistern room's door).
- Carved over the cistern room's door: "WHERE THE CLEAN WATER RUNS, THE ROT WILL NOT STAY."
- A bronze plaque under every font: "FONT OF THE SPRING. KEEP IT RUNNING."

**What each flag gates (L3), and why there is no bypass.**

| Flag | Gates | Why there is no other way |
|------|-------|---------------------------|
| `CS10_FONT_1` | the crypt stair, so all of B2: 5 chests, the boss, the anchor | B2 joins B1 by that one stair; bank 1 fills the stair passage wall to wall |
| `CS10_FONT_2` | the two aisles (chests 4, 5) and font 3 (so the rest of B2) | Each aisle is closed rock but for its bank |
| `CS10_FONT_3` | the ossuary's south arch, the rot hall: chests 6, 7, font 4 | The ossuary pit blocks the hall's middle; the arch is the hall's only way south |
| `CS10_FONT_4` | the sanctum, the boss, chest K, the anchor | The sanctum is closed rock but for bank 4 and the boss arch (CS-L15) |

Watch in the build: S6 must report each font flag as gating, no group bypassed. The mist's blocked cells must be a
patch on the base terrain Wall (not a prop), so walk-behind never opens a cell beside a bank.

## 6. Reloads and stranding

- Every flag is saved, no counters. A font, once running, stays running.
- Every font is reached from the side the party stands on, and opening a bank never closes one. Both hatches lead
  into the same floor; every stair is two-way. S2 and S2' hold from every state. EXIT works on both floors.

## 7. Fights and chests

`encounterChance: 8` on both floors. Plague dead from the band pool (which holds the earlier bands' undead, CS-L3):

| Floor | Rows |
|-------|------|
| B1 | ghoul x3-4 / ghast x2-3 / wight x2-3 / ochre_jelly x1-2 / zombie x3 + ghast x1 |
| B2 | mummy x2-3 / wraith x2 / wight x3 + ghast x1 / ochre_jelly x2 / mummy x1 + wraith x2 |

**Chests: 8, band B4**: B1 the north cellar's wine racks, the cooper's store, the south cellar's coal chute; B2 the
west aisle, the east aisle, the rot hall west, the rot hall east (the site's last chest: gear); the boss chest.

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `plague_magus`, **138 Plague Magus**, `baseEnemy: dark_wizard`, `tuned: true`, sprite `plague_magus`, size large |
| Description | "A Melmond apothecary who went down to cure the rot and stayed to drink it. The mist answers to him now." |
| Escort | two `ghoul` (the crypt's plague dead; 136 px against his 269) |
| Stats (L14) | hp 1,300, str 16, agi 18, int 22, vit 14, luck 5, attack 24, defense 30, magicDefense 120, accuracy 26, hits 1, evade 60. `attackStatus: [poison]`. Spells (AI rate 0.5): FIR2, LIT2, SLOW, HOLD (the base's FIR3, LIT3, BANE and RUB are too strong at L14). xp 2,200, gold 1,400 |
| Phase | at 50 %: "The Plague Magus breathes in the rot mist, and his spells come faster!" (AI rate 0.75) |
| Encounter | `isBoss`, flag `CS10_BOSS`; message "The Plague Magus rises from his alembics!" |
| Look (A+C) | Two ramps: the robe's six blues `#101821 #182131 #212939 #293952 #29425a #31526b` to bruise plum `#180818 #211021 #312131 #422942 #4a3152 #5a3963`; the staff's and hands' green glow `#6b8429 #737b52 #94ad31 #9ca563 #a5ce18` to plague yellow `#846b21 #7b7352 #b59c29 #a59c63 #d6c618`. Scale 2.4 (1.2x the base's 2), despur and Scale2x |
| Why it reads | 269 px against 136 px ghouls; plum and yellow, so not the base (blue and green) nor the Fever Wight (a yellow-green tabard on a wight) |
| Sim targets | D-CS8 at L14 / L13; L9's extras |

## 9. Place type, materials and inspect flavour

**Place type `undercroft`** (new; matched set `cs3-tex-undercroft`) for both floors:

| Piece | What |
|-------|------|
| ceiling | packed earth and old rubble-stone from above, grey-green with rot |
| wall face | old brick and grey fieldstone in courses, grey rot fungus in the joints, a cap of rotten timber |
| floor | cracked grey flagstones |
| ground 2 (`,`) | rot crust: a grey-green scab over the flags, a little fungus |
| water | the fonts' and the cistern's clean water (small), pale and clear |
| rubble | fallen brick, a split cask stave, a bone |

Melmond's own greys (`@mel_siege_rot`, docs/TOWN_THEMES.md) so the cellars match the ruins above. The cellars and the
crypt share the set; the cellars are told apart by their props (racks, casks, coal), the crypt by its shelves and the
ossuary. (A1's `cellar` type is AR material without a matched set; this set could later serve it.)

**Default lines** (L1):

| Prop | Line |
|------|------|
| wine rack | "A rack of wine from Melmond's vines, the bottles grey with dust." / "The labels say the year before the rot." |
| cask | "A cask, its hoops rusted through." / "It smells of vinegar now." |
| coal heap | "A heap of coal under the chute from the street." |
| burial shelf | "Shelves cut in the wall, each with a shrouded body and a clay plague-token." / "The tokens are all stamped with the same year." |
| ossuary pit | "A pit of bones, sorted by the old sextons: skulls, then long bones." / "The rot has not touched them. There is nothing left to rot." |
| font | the font's text in 5 |
| alembic table | "Glass and copper stills, bubbling with grey liquor." / "The steam that comes off them is the same mist." |

**Special lines** (Q8): the family note in the north cellar ("To whoever finds this: we have gone to Pravoka. Do not
open the crypt door."), the south cellar's chalk ("GONE TO THE QUAY", the ruin's own words, written here first), the
sexton's bench in the crypt ("A ledger of the old plague. The last page: 'The spring runs again. Praise the fonts.'"),
the sanctum's notebook ("It is not a sickness. It is the earth itself, rotting. I can drink it."). After
`EARTH_CRYSTAL_LIT` (text only, outside S4): the fonts' after line becomes "The spring runs strong again. The mist is
gone from the whole crypt."

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs10_anchor_warlock` | B2, the sanctum's alembic table (the renegade witch's Plague Curse; Coven step 2) |

## 11. Risks and open questions

| # | Question or risk | Recommendation |
|---|------------------|----------------|
| Q-10.1 | Boss level: S11's band says up to 16, but the town is met at the S10 end. | **L14**, the arrival level (index Q1) |
| Q-10.2 | The Classic boss: the atlas's Remix foe is a renegade witch; the base sheet (`dark_wizard`) is a horned man. | **The Plague Magus** in Classic; the witch comes later at the same cell with her own art |
| Q-10.3 | The mist: static art, or a slow drift (a new ambient kind `mist`, drawn like the water shimmer)? | **Drift**: rule 2 wants a state that reads; a drifting mist reads as a gas, a still one as a grey wall |
| Q-10.4 | A "carry, then use" pattern repeats across the wave? | No: the fonts carry nothing. The gutters make the cause visible |
| Risk | Two town doors in one map, each a hatch on a ruin cell that the landmark pass called "no way inside". | The front of each ruin is open rubble (the plan's cells dx 2-3, dy 3 are walkable); the ruins' texts stay, each gains the hatch line |
| Risk | The dark_wizard sheet is a user render in the EF-H tall frame. | Its variant goes through the same palette pipeline; checked on the review sheet |
