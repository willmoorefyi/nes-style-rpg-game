# Site 28 (cs28): Nerrick's Millrace, design sheet (CS-3, lesson L7)

Band B4 on all three maps (S10-S13 in the atlas, D-AT20 / D-AT24). Tier 2: three floors, 8 chests. Two mechanics:
**lock gates that raise and lower the water** in each chamber (M2 toggles, M6 patches) and **one-way drops** (M4: a
spillway chute down, a hatch that opens only upward). Plan rows: 7.1 site 28, 9.4. Atlas: section 4 site 28
(Gravemaw, the Burrower family), section 5 (Dancer: lower the water to the miners' stranded gallery, the Lantern
Dance).

**Status: approved (user, 2026-12-08)**, every recommendation accepted (index Q1-Q12).

## 1. Concept and story

Before the canal there was the millrace: a dwarf-built race of water under the hogback that turned the pump wheels of the
Deepmine and filled the locks of a canal the dwarves never finished. Nerrick's grandfather built it. When the mine was
sealed the race was shut off and silted. Nerrick's blast (S10) cracked the hogback, the race drained, and its culvert
burst open on the hogback's west foot. In the dry beds the party finds what the silt kept: a sunken barge, eel traps,
the lock-keeper's cabin, and on the lowest gallery a gang of miners who were cut off forty years ago (their lanterns
and their last tally on the wall). Something dug in from below to eat what the water left: a great grey hyenadon the
dwarves called **Gravemaw**, because it came up through the old graves.

## 2. Where it is and how it is reached

- **Door.** A dwarf-masonry culvert arch on the hogback's north-west foot: art over the rock about (88, 121), the door
  the grass cell (88, 122) below it, a short dry race channel (drawn as ground) running from the arch to the western
  sea's shore. Spot `ert_s_millrace`. Written ground: none in any mask.
- **The plan's spot is not buildable** (index Q6). "A culvert in the canal's north bank, beside the dwarf quay": since
  NW2-E the quay is 24 rows north of the canal; the canal's north bank is the hogback's rock; its cells turn to Water
  at S10, so a door on them would be under water; and the south bank is walkable from Elfland from S4. The hogback's
  west foot keeps the atlas's idea (a culvert of the dwarves' water works, by the quay, under the hogback that holds
  the canal) and is reached the same way.
- **Approach.** By ship to the dwarf quay, then on foot: **12 steps** from the hall's door (measured), south-west past
  the hall round the hogback's tip. Seven rows below the hall, so off its screen.
- **Gate in time (index Q2).** The door's transition needs `CANAL_OPEN`, which is also its story: before the blast the
  culvert is a silted arch with a rusted grate ("Silt to the arch's crown. Water trickles somewhere behind it."); after
  it the grate is burst and the race runs dry (`culvert_silted` / `culvert_burst`, job `cs3-millrace-pairs`).
- **Why the difficulty fits.** Boss level **L13**. The site is at the dwarf hall (S10's place, band top 14) and is the
  nearer of the two S10 sites, so it is a step below the Deepmine's L14. It is the first site a S10 party meets,
  right after the canal.
- **Clues** (L5):
  - Nerrick (`ert_nerrick`), after `CANAL_OPEN`: "That blast woke my grandfather's millrace. The culvert's burst on the
    hogback's west foot. The lock levers still work: drain a chamber to walk its bed, flood it to float the pontoons.";
  - the look cell at the culvert: "THE MILLRACE. Low water to walk the bed. High water to cross.";
  - `sites.yaml` `clues`: `{map: dwarf-hall, npc: ert_nerrick, from: [CANAL_OPEN], says: "float the pontoons"}`,
    `{map: overworld, near: ert_s_millrace, says: "Low water to walk the bed"}`.

- **The hall's talk after the blast** (user addition, approved 2026-12-08; both lines conditional on `CANAL_OPEN`,
  the town clue for sites 9 and 28):
  - `ert_dwarf_miner_b`: "Did you feel that blast? Shook the whole mountain. Nerrick's powder's cracked open the old
    workings, I'd swear it: the Deepmine up the north track, and the millrace under the hogback. Nobody's been down there
    in forty years.";
  - `ert_dwarf_lookout`: "Since the canal went up, things come and go from the old mines at night. Deep things, from
    under the roots of the mountain. If you're going down there, go armed.";
  - `sites.yaml` `clues`: `{map: dwarf-hall, npc: ert_dwarf_miner_b, from: [CANAL_OPEN], says: "cracked open the old workings"}`,
    `{map: dwarf-hall, npc: ert_dwarf_lookout, from: [CANAL_OPEN], says: "Deep things"}`.

## 3. How a lock chamber works (read this first)

Each chamber is a stone basin with a ledge on two sides. Its water has two states, one flag per chamber (D-CS16):

| | LOW (drained) | HIGH (flooded) |
|---|---|---|
| the basin | a dry bed of silt and pebbles, walkable, entered by its stone slipway (steps) | water, blocked (it shimmers, L28) |
| the pontoon | grounded on the bed, tilted in the silt: a lying prop, blocking | afloat at ledge level: bridge cells from ledge to ledge |
| the culverts in the basin's walls | dry tunnels, walkable | flooded, blocked |
| the gauge post | its red float at LOW | its float at HIGH |
| the lock gate (upstream wall) | shut | open, water pouring through |
| the lever (a sluice capstan on a ledge) | pointer at DRAIN | pointer at FLOOD |

The basin's rim is lined with an iron rail (standing props, blocking) except at the slipway and the pontoon's two
gangways. At LOW the gangways lead onto the grounded pontoon (blocked), so the bed is entered only by the slipway; at HIGH
the slipway leads into water (blocked), so the pontoon is the only way over. Both states always leave the lever's ledge
reachable from the chamber's entrance.

## 4. Floors

`#` ceiling, `F` a face row (every wall over a floor is ceiling + 2 faces, L23). Legend:

| Mark | Meaning | Mark | Meaning |
|------|---------|------|---------|
| `.` | ledge / walkway (dwarf flagstones) | `_` | the basin's bed (ground 2: silt) |
| `~` | the upper race (always water) | `r` | the iron rail on the rim (blocks) |
| `s` | the slipway (steps into the bed) | `p` | the pontoon (grounded at LOW / afloat at HIGH) |
| `G` | a lock gate (wall prop, upstream) | `W` | the sluice capstan (the chamber's lever) |
| `g` | the gauge post | `o` | a culvert in the basin wall (dry at LOW) |
| `\` | the spillway chute (one-way drop) | `^` | the hatch ladder up (one way) |
| `<` `>` | stairs | `C` / `B` / `K` | chest / boss / boss chest |

### B1, `ert-millrace-b1` (48x38): the Culvert and the Upper Lock

```
      0         1         2         3         4
      012345678901234567890123456789012345678901234567
   0  ################################################
   1  ##########FFFFFFFFFFFFFFFFFFFFFFFFFFF###########
   2  ##########FFFFFFFFFFFFGGFFFFFFFFFFFFF###########   G = lock gate A (upstream: the upper race
   3  ##########~~~~~~~~~~~~~~~~~~~~~~~~~~~###########     behind the wall, always full)
   4  ##########...W.g..rrrrrrrrrrrrrr......###########   W = lever A (CS28_LOCK_A, a toggle), g gauge
   5  ##########.H......r____________r......##########   chamber A: base LOW (the race drained by the
   6  ##########........s____________p......##########     blast); the pontoon p spans west -> east
   7  ##########........r____________p......##########     at HIGH
   8  ##########........r_____o______r..>...##########   o = the bed's culvert south to the eel store
   9  ##########........rrrrrr.rrrrrrr......##########   > stair down to B2 (on the east ledge)
  10  ##########.......#######.#######......##########
  11  ####FFFFFF.FFFFFF#FFFFFF.FFFFFF#..C...##########   the lock-keeper's cabin (east, chest 2)
  12  ####FFFFFF.FFFFFF#FFFFFF.FFFFFF#......##########
  13  ####.......<.....#......C......###############     the eel store (south, reached only through the
  14  ####.............#..............#                    bed's culvert at LOW: chest 1)
  ..  (rows 15-37: the culvert's arrival < in the west passage, the old race's mouth, the gatehouse)
```

### B2, `ert-millrace-b2` (52x40): the Pump Galleries

```
      0         1         2         3         4         5
      0123456789012345678901234567890123456789012345678901
   0  ####################################################
   1  ####FFFFFFFFFFGGFFFFFFFFFF######FFFFFFFFGGFFFFFF####
   2  ####FFFFFFFFFFFFFFFFFFFFFF######FFFFFFFFFFFFFFFF####
   3  ####.<..W.g.rrrrrrrrrr....######....W.g.rrrrrrr.####   chamber B (west), base LOW: lever B
   4  ####........r________rp...######........r_____r.####   chamber C (east), base HIGH: lever C
   5  ####.C......s________rp...FFFFFF........r_____p.####   (C's flag DRAINS it)
   6  ####........r____o___r....FFFFFF.....C..p_____p.####
   7  ####........rrrrr.rrrr........o.........r_____r.####   B's bed culvert o runs east under the
   8  ######.^.....######.######################\#######     gallery to C's ledge (the only dry way to
   9  ######.......######.######                             lever C)
  ..  (rows 10-39: the great wheel pit (the wheel loft over B, reached by B's pontoon at HIGH: chest 3);
       the sunken barge in B's bed (chest 4, LOW); C's culvert alcove (chest 5, reached by C's pontoon at
       HIGH); the spillway chute \ at C's bed's south end; the hatch ^ by the stair: its ladder from B3)
```

Here B and C ask for **opposite** states: B low (walk B's bed to C's ledge, pull C to drain it), then walk C's bed to
the spillway. Chests 3 and 5 want the other states (B high, C high).

### B3, `ert-millrace-b3` (44x34): the Lower Gallery and Gravemaw's den

```
      0         1         2         3         4
      01234567890123456789012345678901234567890123
   0  ############################################
   1  ######FFFFFFFFFFFFFFFFFFFF##################
   2  ######FFFFFFFFFFFFFFFFFFFF##################
   3  ######...\......W.g..^....##################   \ the chute's foot: a splash pool beside the
   4  ######..........rrrrrrrrrrrrrrrrr###########     landing; W = lever D (CS28_LOCK_D drains);
   5  ######.....H....r_______________p.....######     ^ the hatch ladder up to B2 (one way up)
   6  ######..........s_______________p.....######   chamber D, base HIGH: the pontoon east to the
   7  ######..........r__o____________r..B..######     den's ledge and the boss B
   8  ######..........rr|rrrrrrrrrrrrrr#####K#####   K = the boss chest in the den
   9  ##################|##########################
  10  ###########FFFFFF.FFFFFFFFF##################   o: the culvert from D's bed (LOW) south into
  11  ###########FFFFFF.FFFFFFFFF##################     the miners' stranded gallery
  12  ###########......C....A..C.##################   A = the dancer anchor (the miners' lanterns);
  13  ###########################################       chests 6 and 7 (7: the site's last, gear)
```

## 5. The route from the door to the boss

1. World: the dwarf quay, the hall, round the hogback's tip to the culvert (after `CANAL_OPEN`).
2. **B1.** The gatehouse board (H): the rules of 3. Chamber A is low: the bed and its culvert to the eel store (chest
   1). Pull lever A: the gate opens, the race pours in, the pontoon lifts; cross east to the cabin (chest 2) and the
   stair down.
3. **B2.** Chamber B is low: walk its bed (the barge, chest 4) and its culvert east to chamber C's ledge. Pull lever C:
   C drains. Walk C's bed south to the spillway and slide down. (Optional: B high for the wheel loft, C high again for
   the alcove.)
4. **B3.** The chute lands in the splash pool. Chamber D is high: the pontoon to the den's ledge: Gravemaw and two
   hyenadons. The den's chest. Pull lever D to drain D and walk its culvert to the miners' gallery (chests 6, 7, the
   dancer anchor).
5. Out: the hatch ladder up to B2 (it opens only from below and falls shut), the stair to B1, the culvert. Or EXIT.

## 6. The mechanics

### 6.1 The lock levers (M2 toggles, M6 patches)

`toggleFlag: CS28_LOCK_<A|B|C|D>` on the sluice capstan. The flag's patches: the basin's cells (bed <-> water), its
culverts, the pontoon (grounded prop <-> bridge cells), the gate's art, the gauge's float, the capstan's pointer. For A
and B the flag FLOODS (base low); for C and D it DRAINS (base high).

| When | Text |
|------|------|
| look | "A sluice capstan, its iron pointer at DRAIN." / "Turn it to FLOOD?" (or the other way round) |
| on flooding (`onText` / `offText`) | "Chains rattle. The lock gate swings open and the race pours in." / "The basin fills, and the pontoon lifts off the silt." |
| on draining | "The gate shuts with a boom. Down in the basin a sluice gurgles, and the water drains away." / "The pontoon settles on the silt." |

The change is instant in the rules (one patch flip); the art changes the same frame. Index Q9 asks for a short fill
and drain effect (the water rising over 3-4 frames); the recommendation is a 0.5 s crossfade of the patch, input held.

**Water motion (rule 20, L28).** Every water cell shimmers, and the shimmer must follow the patches: CS-3-M makes
`MapData.water` list each patch's water cells under its flag, so a drained bed stops shimmering. The open gate shows
water pouring through (its ON art, two frames for a simple loop, job `cs3-millrace-pairs`: `lock_gate_shut`, `_open_a`, `_open_b`).

### 6.2 The one-way drops (M4)

- **The spillway** (B2 -> B3): a steep slick stone chute at the south end of C's bed, drawn with chevron-cut steps of the
  dwarves' "do not climb" mark and a thin water sheet (cue for one way). Its look: "The spillway: slick stone, steep as a
  roof. It runs down into the dark. There is no climbing back up it." Stepping on its head cell slides down (a transition
  into B3's splash pool, drawn at the foot).
- **The hatch** (B3 -> B2): a ladder to a counterweighted trapdoor. From below: "A ladder up to a trapdoor. It lifts
  when you push." From above (B2): "A trapdoor with no ring on this side. It opens from below." Its transition exists
  only on B3, so it is one way up (the Gloam's rope rule), and the solver's S6 sees no gate to bypass.
- A structural test (as site 8's, generalised in CS-3 per CS-2's Q7): the chute is the only way into B3; the hatch has
  no transition on B2; with the chute removed the boss is lost.

### 6.3 Visible states (L4, L20)

| Prop | Flag | Pair |
|------|------|------|
| the culvert on the world map | `CANAL_OPEN` (Q2) | silted, grate shut / grate burst, race dry (`cs3-millrace-pairs`) |
| each lock gate (4) | its lock flag | shut / open, pouring (`lock_gate_shut`, `_open_a`, `_open_b`) |
| each sluice capstan (4) | its lock flag | DRAIN / FLOOD (`capstan_drain` / `_flood`) |
| each gauge post (4) | its lock flag | float LOW / HIGH (`gauge_low` / `_high`) |
| each pontoon (4) | its lock flag | grounded / afloat (`pontoon_grounded` / `_afloat`) |
| each basin | its lock flag | dry bed / water (the set's ground 2 / water, with the code shore) |

### 6.4 Hints (L5)

- B1's gatehouse board, by lever A (4 cells): "LOCK DRILL. Capstan to FLOOD: gate opens, basin fills, pontoon floats.
  Capstan to DRAIN: gate shuts, basin empties, walk the bed. Mind the culverts at high water."
- The gauge post's look: "A gauge post. The red float sits at LOW."
- B2: chalk by C's capstan: "C: keep it HIGH or the spill runs dry. - N." (Nerrick's grandfather; it tells the player
  that draining C opens the spillway).

### 6.5 What each flag gates (L3), and why there is no bypass

| Flag | With it (one state) | Without it (the other) | No bypass because |
|------|---------------------|------------------------|-------------------|
| `CS28_LOCK_A` (floods) | the pontoon: the cabin, the stair, all of B2-B3 | the bed: the eel store | the east ledge joins the west only by the pontoon; the store only by the bed's culvert |
| `CS28_LOCK_B` (floods) | the wheel loft (chest 3) | the bed: the barge, the culvert to C's ledge | the loft is over the basin; C's ledge is closed rock but for the culvert |
| `CS28_LOCK_C` (drains) | C's bed: the spillway, so B3, the boss | C's pontoon: the alcove (chest 5) | the chute's head is in the bed; the alcove's only way is the pontoon |
| `CS28_LOCK_D` (drains) | D's culvert: the miners' gallery, chests 6, 7, the dancer anchor | D's pontoon: the den, the boss, chest K | the den ledge and the gallery each join the landing by one of D's two states |

Every flag gates something in each state. S6 already handles toggles through `forbid`; the solver's flag search covers
every combination, and `patchStates.test.ts` (M6) proves no combination strands a chest or the exit: every lever's ledge
is reachable from its floor's entrance in both states, so a wrong pull is always undone.

## 7. Reloads and stranding

- The lock flags are saved, so a chamber stays as left. No counters.
- From any state every lever is reachable (6.5), the stair B1-B2 is two-way, and the hatch leads up from B3's landing
  (always reached from the chute). So S2 and S2' hold. EXIT works on all three floors.

## 8. Fights and chests

`encounterChance: 8` on all three floors. Water and cave things from the band pool (S10's isthmus and Aldi tables are
earlier stages of the pool):

| Floor | Rows |
|-------|------|
| B1 | sahagin_chief x2-3 / anaconda x1-2 / hyenadon x2 / ochre_jelly x1-2 / bigeyes x2-3 |
| B2 | sahagin_chief x3 / ochre_jelly x2 / anaconda x2 / troll x1 / wraith x2 |
| B3 | hyenadon x2-3 / troll x1-2 / anaconda x2 / ochre_jelly x2 / hyenadon x1 + troll x1 |

**Chests: 8, band B4**: B1 the eel store, the lock-keeper's cabin; B2 the wheel loft, the sunken barge, the culvert alcove;
B3 the miners' gallery, its far end (the site's last chest: gear), the boss chest.

## 9. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `gravemaw`, **140 Gravemaw**, `baseEnemy: hyenadon`, `tuned: true`, sprite `gravemaw`, size small |
| Description | "A great grey-backed hyenadon that dug up through the old graves under the hogback. The dwarves named it for what it eats." |
| Escort | two `hyenadon` (the plan's pair: its pack, 120 px against its 210) |
| Stats (L13) | hp 1,900, str 22, agi 16, int 1, vit 10, luck 5, attack 33, defense 14, magicDefense 70, accuracy 30, hits 2 (3 at 50 %), evade 44. `attackStatus: [stun]` (its bone-crushing bite, so it differs from its pack). xp 1,800, gold 950 |
| Phase | at 50 %: "Gravemaw cackles and lunges, jaws wide!" (hits 3) |
| Encounter | `isBoss`, flag `CS28_BOSS`; message "Gravemaw heaves up out of its burrow!" |
| Look (A+C) | Two ramps: the tan fur `#6b4a31 #ad7b5a #bd8c63 #ce9463 #ce9c6b` to grave grey `#4a4a52 #8c8c94 #a5a5ad #bdbdc6 #cecede`; the spots and brown shades `#523931 #634239 #735242 #845a42 #846352 #94634a #9c6b52` to charcoal `#212121 #292931 #313139 #393942 #42424a #4a4a4a #52525a`. Scale 3.5 (1.75x the base's 2) |
| Why it reads | 210 px against two 120 px tan-spotted hyenadons: grey and black, nearly twice their height |
| Number | 140: in build order (sites 9, 10, 11 take 137-139); site 12 will take 141 |
| Sim targets | D-CS8 at L13 / L12; L9's extras (the walk-in party at S10 is about L11.4) |

## 10. Place type, materials and inspect flavour

**Place type `millrace`** (new; matched set `cs3-tex-millrace`):

| Piece | What |
|-------|------|
| ceiling | the vault's top: dressed grey dwarf stone from above, joints in lines |
| wall face | dwarf ashlar in big even courses, a green waterline stain and moss below it, iron ring bolts |
| floor | worn dwarf flagstones (the ledges, the walkways) |
| ground 2 (`_`) | the drained bed: grey silt with pebbles, shells and small puddles |
| water | the race's water: green-grey, with flow lines along the channel |
| rubble | fallen ashlar, a rotten gate plank, an eel trap |
| edges | kerbed (E1 raised slab between the flags and the bed), `foam: glint`, the shore code (E2) on every basin |

Not the dwarf hall's own (the Hall is warm forge stone; the race is cold and wet) but from the same masons (the dwarf
hall concept board is the style reference).

**Default lines** (L1): eel trap ("A wicker eel trap, dry as paper. Something gnawed through it."), sunken barge ("A
flat dwarf barge sunk in the silt, its hold full of ore."), pump wheel ("The great pump wheel, its paddles green with
weed."), iron rail ("An iron rail along the basin's rim, cold and wet."), gauge post (6.4), miners' lanterns ("A row
of miners' lanterns, all burned out. Under them, scratched on the wall: forty tally marks."), ring bolt ("An iron ring for
mooring, worn bright on one side.").

**Special lines** (Q8): the lock-keeper's log ("Day the Deepmine shut: race closed by order. I've left the levers
greased."), the miners' tally ("We hear the water above. Someone, drain the lock."), the den ("Bones, and a burrow
going down into older bones.").

## 11. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs28_anchor_beastmaster` | B3, the den (Gravemaw: the Burrower family) |
| `cs28_anchor_dancer` | B3, the miners' gallery (lower the water, then the Lantern Dance) |

## 12. Risks and open questions

| # | Question or risk | Recommendation |
|---|------------------|----------------|
| Q-28.1 | The door's place (index Q6). | **The hogback's west foot**, 12 steps from the hall, gated on `CANAL_OPEN` |
| Q-28.2 | Water that drains and fills: instant, or a short effect? | **A 0.5 s crossfade** of the patch, input held; no rules change |
| Q-28.3 | Four chambers with two states each: too fiddly? | Each floor needs at most two pulls on its main path; the gatehouse board and the gauges say what each state does |
| Q-28.4 | The boss name: the atlas's Gravemaw is a Remix burrowing badger; the Classic base is a hyenadon. | **Gravemaw in both**: the name fits a grave-digging hyenadon, and the Remix art replaces the sprite later (`baseEnemy` stays) |
| Risk | The water shimmer must follow patches (a drained bed must not shimmer). | CS-3-M: `MapData.water` per patch flag, with a test (drain a basin, no ripple drawn on its cells) |
| Risk | The spillway's head lies in C's bed, which is Water at HIGH, and the compiler refuses a transition on a blocked cell (CS-L44). | As site 6's well: the head cell is floor in the base, kept out of C's water patch, under a `keyItemGates` entry on `CS28_LOCK_C` (message: "The spillway is under the water. Drain the chamber first."), its transition needing the flag |
| Risk | The rails of the rim as standing props must block, and walk-behind must not open a rim cell. | `behind_rows: 0` on the rail; S6 reads the compiled map |
