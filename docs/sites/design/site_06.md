# Site 6 (cs06): the Moonwell Circle, design sheet (CS-2, lesson L7)

Band B2 (S5-S8, both maps B2). Tier 1: two maps, one mechanic, ordered standing stones (M3). Plan rows: 7.1 site 6,
9.3. Atlas: section 4 site 6 (a forest stone ring and a well cave; the Grove circle's totem) and section 5 (Shaman:
step the stones in order and drink at the well).

## 1. Concept and story

On the heath at the foot of the low fells, south-east of Elfheim, a ring of pale birches hides the Moon Ring. Five
standing stones are carved with the moon's faces, and a sixth stone is carved with a sun. Inside the ring is a well
that is always full. The grove circle, Elfheim's old fellowship of moon-watchers, walked the stones from the dark
moon to the full, and the well's water sank to let them down to the moon pool below, where they drank. The circle
has not walked them in a long age. Their stone sentinels still keep the pool. They have forgotten whom they serve,
and they wake for anyone who comes down.

This is the sunlit site of the wave, open and quiet against the three dark ones. Its puzzle is a reading puzzle: the
order is carved in the circle's own shrine.

## 2. Where it is and how it is reached

- **Door.** A world door. The `moonwell_grove` icon (art piece 2, 3x3) stands on the heath south-east of Elfheim's
  gate, at the foot of the low fells' east end, by the stream that runs off the fells into the firth: about
  (141-143, 218-220), with its door at the bottom-middle cell.
  - The heath is in Elfheim's walking component, about 18 steps from the gate on foot (measured on the committed
    source). It lies in `elf_fields`.
  - Spot `elf_s_moonwell` (kind `land`). Its entrance is an `extra` site in `world_specs/elf.py`'s `sites(...)` call
    and its door a `later_doors.DOORS` row. The object is placed by a new `elf/world_sites_cs.py`, called from ELF's
    content hook (the `_mouth` pattern, plan 7.2).
- **Reach.** On foot from Elfheim (the ship to `elf_port`, S2 on). Open from S5 for the whole game.
- **Keep clear** of the `pravoka-elfheim` approach (its last 8 steps come into the gate from the north) and of the
  `dock_towns` figure (elfheim to `elf_port`: 6 steps). The icon is south-east of both. The build re-runs `world.py`'s
  `approaches`, `prewalk`, `dock_towns`, `sites` and `coverage` lines.
- **Clues** (optional under L5; proposed):
  - Elfheim's elder (`elfheim_elder`), a line on each branch: "On the heath past the south gate stands the moon ring.
    My grandmother walked its stones as the moon walks, from her dark to her fullness, and the well opened for her.";
  - a world look cell beside the icon: "A ring of birches. Through the trunks you glimpse standing stones, and water
    shining between them.";
  - in `sites.yaml` `clues`: the elder (`says: "as the moon walks"`) and the look cell (`near: elf_s_moonwell`).

## 3. Floors

Rough sketches. Legend:

| Mark | Meaning |
|------|---------|
| `T` | the grove's tree wall |
| `.` | grass and moss |
| `,` | the old flagstone path |
| `~` | the stream or water |
| `=` | a footbridge, or the pool's causeway |
| `1`-`5` | the moonstones: 1 new, 2 crescent, 3 half, 4 gibbous, 5 full |
| `*` | the sun stone |
| `o` | a moon step, the plate you step on |
| `WW` | the moonwell |
| `H` | the lintel stone (the hint) |
| `M` | the moon tablet (the clue) |
| `f` | the fallen watchstone |
| `C` | a chest |
| `B` | the boss cell |
| `K` | the boss chest |
| `PP` | the moon pool |
| `A` | an anchor |
| `D` | the door |

### Ground, `elf-moonwell` (52x40): the grove and the Moon Ring

```
      0         1         2         3         4         5
      0123456789012345678901234567890123456789012345678901
   0  TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
   1  TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
   2  TTTTTTTTTTTTTTTTTT.................TTTTTTTTTTTTTTTT
   3  TTTTTTTTTTTTTTTTT.....5.......1.....TTTTTTTTTTTTTTT   the Moon Ring, a clearing ringed by birches:
   4  TTTTTTTTTTTTTTTT......o.......o......TTTTTTTTTTTTTT     the stones stand round it, their moon steps
   5  TTTTTTTTTTTTTTT..*.......WW.......o4..TTTTTTTTTTTTT     o face the well. Clockwise from the top
   6  TTTTTTTTTTTTTTT..........WW...........TTTTTTTTTTTTT     left: 5 full, 1 new, 4 gibbous, 2 crescent,
   7  TTTTTTTTTTTTTTTT...3o..........o2....TTTTTTTTTTTTTT     3 half, and the sun stone * (no step)
   8  TTTTTTTTTTTTTTTTT...................TTTTTTTTTTTTTTT
   9  TTTTTTTTTTTTTTTTTTTTTTTT.H.TTTTTTTTTTTTTTTTTTTTTTTTT   H = the lintel stone at the ring's one gap
  10  TTTTTTTTTTTTTTTTTTTTTTTT,,,TTTTTTTTTTTTTTTTTTTTTTTTT
  11  TTTTTTTTTTTTTTTTTTTTTTTTT,TTTTTTTTTTTTTTTTTTTTTTTTTT
  12  TTTTTTTT......TTTTTTTTTTT,TTTTTTTTTTTTT.....TTTTTTTT
  13  TTTTTTT..M.....,,,,,,,,,,,,,,,,,,,,,,,,,..f..TTTTTTT   west: the grove circle's shrine, the moon tablet
  14  TTTTTTT..C.....TTTTTTTTTT,TTTTTTTTTTTTT..C..TTTTTTT     M and chest 1; east: the fallen watchstone f
  15  TTTTTTTT......TTTTTTTTTTT,TTTTTTTTTTTTT.....TTTTTTTT     and chest 2
  16  TTTTTTTTTTTTTTTTTTTTTTTTT,TTTTTTTTTTTTTTTTTTTTTTTTTT
  ..  (rows 17-37: the path winds south through birch stands and glades, fights on the way;
  ..   the stream crosses at about row 24 under a footbridge =)
  38  TTTTTTTTTTTTTTTTTTTTTTTTT,TTTTTTTTTTTTTTTTTTTTTTTTTT
  39  TTTTTTTTTTTTTTTTTTTTTTTTTDTTTTTTTTTTTTTTTTTTTTTTTTTT   D = the door from the world (the arrival above it)
```

The walking order 1, 2, 3, 4, 5 zig-zags across the ring: top right, bottom right, bottom left, right, top left. So
the ring's own order round the circle never gives the answer. No moon step lies on the line from the gap to the well,
or on the open ground the path crosses. The ring is wide enough (19 x 6 cells inside) to walk round any step.

### Below, `elf-moonwell-b1` (36x28): the well cave

```
      0         1         2         3
      012345678901234567890123456789012345
   0  ####################################
   1  ################<###################   < the well's steps up (open while CS06_WELL)
   2  ###############...##################   the well shaft: a spiral ledge, moonlight falling
   3  ##############..#..#################     from the well mouth above
   4  ##############.###.##########.....##
   5  ##############.....###########..C..##   east: the drip grotto (chest 3)
   6  #########...#######.##########.....##
   7  #########.C.#######.............#####   west: the ledge cave (chest 4, the site's last chest: gear)
   8  #########...........###########.####
   9  ###################.##########...###
  ..                    ..........          the ledge winds down the cavern wall
  16  ######~~~~~~~~~~~~~~~~~~~~~~~~~#####   the moon cavern: a still lake ~
  17  ######~~~~~~~...........~~~~~~~#####   the island in the lake
  18  ######~~~~~~~=B.........~~~~~~~#####   = the stepping-stone causeway, B = the boss cell (its last stone)
  19  ######~~~~~~~~..PP...K..~~~~~~~#####   PP = the moon pool, K = the boss chest
  20  ######~~~~~~~~..PP.A....~~~~~~~#####   A = cs06_anchor_shaman (the pool's edge)
  21  ######~~~~~~~~~.........~~~~~~~~####
  ..
  27  ####################################
```

## 4. The route from the door to the boss

1. From the world door, walk the grove path north, with fights among the birches.
2. Either side trip on the cross path explains the ring. The shrine of the grove circle (west) holds the moon tablet,
   the clue, and chest 1. The fallen watchstone (east) holds chest 2.
3. At the ring's gap, the lintel stone says: "Walk as the Lady walks."
4. Step on the moon steps in order: new (1), crescent (2), half (3), gibbous (4), full (5). The five stones wake,
   and the well's water sinks to show steps (`CS06_WELL`).
5. Go down the well's steps to the well cave. Follow the spiral ledge (with the grotto and the ledge cave on the way)
   down to the moon cavern, then cross the causeway. Its last stone is the boss cell: the Moon Sentinel and two
   gargoyles. On the island are the boss chest and the moon pool.
6. The way out is up the ledge and the well's steps to the ring and the grove path, or EXIT.

## 5. The mechanic: the ordered stones (M3)

**What it does.** `MapData.sequences: [{id: cs06_moon_walk, cells: [step1, step2, step3, step4, step5], flag:
CS06_WELL, text: [...]}]`.
- Stepping on the next moon step advances the progress, which lives in memory.
- Stepping on a moon step out of order resets it (to 1 if that step is the first).
- The fifth step sets `CS06_WELL`.
- Cells off the sequence change nothing, so walking round the ring is safe. The sun stone has no step at all: it is
  the story's odd one out, not a trap.

**On the fifth step** (`text`): "The full moon's stone hums under your feet, and all five stones answer it." / "Water
drains from the well with a long sigh, and steps show in its side."

**Feedback on each step** (a small M3 extension, Q-6.1): a correct step says "The stone hums under your feet." A wrong
step that resets says "The hum dies away. The stones are silent." As built today, M3 says nothing until the fifth
step.

**Visible states (L4).**

| Prop | Flag | Pair |
|------|------|------|
| the five moonstones | `CS06_WELL` | dormant / awake (pieces 11 and 12, a patch drawing the awake stones) |
| the five moon steps | `CS06_WELL` | plain / lit (pieces 13 and 14) |
| the well | `CS06_WELL` | sealed / open (pieces 15 and 16; the patch turns its water to stair cells) |

The sun stone (piece 34) never changes.

**Hints (L5).**
- The lintel stone H, 3 cells from the first step: "A lintel stone stands at the ring's gap, carved with a line of
  moons from dark to full." / "Under them, in worn letters: \"Walk as the Lady walks.\""
- Each stone's own line, for example "A standing stone carved with a thin crescent moon. A flat stone lies at its
  foot, worn hollow by feet." The new moon's line: "...carved with an empty ring: the moon's dark."
- The sun stone: "This stone bears a sun, not a moon. No flat stone lies at its foot, and the grass round it grows
  wild."
- The moon tablet M, the full clue: "An old tablet of the grove circle. Five moons are carved across it: the dark
  moon, a thin crescent, the half, the gibbous, the full." / "Beneath: \"From her dark to her fullness the Lady
  walks, and the well wakes to her steps.\""

**What it gates (L3).** `CS06_WELL` gates the whole well cave: the boss, chests 3, 4 and K, and the shaman anchor.
That is 3 of the 5 chests, the boss and the anchor.

**Why there is no bypass.**
- The well is the cave's only way in: the transition on its stair cell has `requiredFlag: CS06_WELL`, and the cell is
  Water until the patch.
- The cave has no other transition, and the grove has no other way down.
- The grove's tree wall closes the map but for the door.
- Walk-behind tops on the birches cannot reach the well, which stands in the open middle of the ring. Nothing walks
  round a gate here, because the gate is a hole in the ground.

## 6. Reloads and stranding

- The progress is in memory. A map load or a save load resets it to 0, so the party walks the five steps again
  (D-CS6). `CS06_WELL` is saved once set, so a reload in the cave keeps the steps up open.
- No state blocks a cell. S2 and S2' hold: the grove's door is always open, and the cave's stair is open whenever the
  party is in the cave (it could only get there with the flag set).
- EXIT works on both maps.

## 7. Fights and chests

`encounterChance: 8` on both maps. Forest beasts and stone guardians from the S5-S8 pool:

| Map | Rows |
|-----|------|
| grove | wolf x2-4 / gr_wolf x1-2 / werewolf x1-2 / cobra x1-2 + wolf x1 / gargoyle x1 |
| well cave | gargoyle x1-2 / crawler x1-2 / gray_ooze x1 / gargoyle x2 / gargoyle x1 + crawler x1 |

No `tableExceptions` entry is needed.

**Chests: 5, band B2.**

| Map | Chests |
|-----|--------|
| grove | the shrine, the watchstone |
| well cave | the drip grotto; the ledge cave (the site's last chest: gear, tier 1-2); the boss chest (gear, tier 3) |

The rest is about 55 % gold (150-600 G) and 30 % consumables (Potion, Antidote, Tent), seeded at build.

## 8. The boss (L2, D-CS8)

| Field | Proposal |
|-------|----------|
| Record | `moon_sentinel`, **134 Moon Sentinel**, `baseEnemy: gargoyle`, `tuned: true`, sprite `moon_sentinel` |
| Description | "A gargoyle of moonstone, carved by the grove circle to keep their well. It no longer remembers whom it keeps it for." |
| Escort | two `gargoyle`, plain grey stone at 2.5, 172 px on screen against the Sentinel's 203. Both are in the band's tables. The plan's row says "two gargoyle", now a named lead and its two |
| Stats | At the target level, L12 (index Q1): hp 1,000, str 14, agi 16, int 1, vit 8, luck 5, attack 18, defense 14, magicDefense 60, accuracy 22, **hits 4** (the gargoyle's four quick blows), evade 40. Protect earth, family magical. xp 1,200, gold 700 |
| Phase | at 50 %, "Moonlight floods the Sentinel's eyes, and it strikes faster!" (hits 5) |
| Encounter | `isBoss`, flag `CS06_BOSS`. Its message: "The Moon Sentinel unfolds its wings above the pool!" |
| Look (A+C) | Two ramps: the gargoyle's nine greys `#292939 #39424a #4a525a #5a5a63 #636b6b #737b7b #848c8c #949494 #a5ada5` to moonstone white-blue `#21314a #31425a #42526b #52637b #63738c #7b8ca5 #94a5bd #a5b5ce #c6d6e7` (in that order); its orange eyes `#de8c39` to moon cyan `#9cefff`. Scale 2.95 (1.18x the gargoyle's 2.5), despur plus Scale2x |
| Risk | Three four-hit attackers. If the seeded sim falls under 85 % at the target level, cut the escort to one gargoyle before touching the stats (Q-6.3) |

## 9. Place types, materials and inspect flavour

**Place type `grove`** (new, outdoor, the ground map):

| Material | Placeholder | Pack piece |
|----------|-------------|------------|
| floor | `ar_grass`, a cooler shade | 61 |
| path | `ar_temple_floor`, shaded and sunk (old flagstones) | |
| wall top | `ar_forest`, a birch tint | |
| wall face | `temple_wall_face`, shaded | 62 |
| water | `water_calm` | |

Props: the moonstones, moon steps, well, sun stone, moon tablet, birch, fallen watchstone, flowers and bushes, and
the common torch-free set.

**Place type `well_cave`** (new, below):

| Material | Placeholder | Pack piece |
|----------|-------------|------------|
| floor | `ar_cave`, tinted blue | 63 |
| wall face | `temple_wall_face`, cave tint | 64 |
| water | `water_calm` | |

Props: the moon pool, `ar_crystal_cluster`, `ar_stalagmite`, `ar_mushrooms_glow`.

**Default lines** (L1):

| Prop | Line |
|------|------|
| moonstone | its phase line (section 5) |
| moon step | "A flat stone, worn hollow by feet, with a ring carved round its edge." |
| awake moonstone | "The carving glows with a still, white light." |
| well, sealed | "A stone well brimming with still water. A full moon shines in it, though the sky above is not night." |
| well, open | "The water has sunk away. Steps wind down the well's side into the dark." |
| birch | "A white birch. Someone has cut a small moon into its bark, long ago." |
| fallen watchstone | "A standing stone lies toppled in the grass, its moon carving turned to the sky." / "Its foot is cracked clean through." |
| moon pool | "A pool that glows like moonlight." / "Its water is cold and sweet. Your heart slows as you drink." (the shaman anchor) |
| crystal | "A cluster of pale crystals catching the pool's light." |

**Special lines** (Q8):
- In the shrine: "Moss-grown seats circle the tablet. Twelve of them, and one more set apart." / "The grove circle met
  here, and their eldest sat alone."
- On the causeway's first stone: "Stepping stones cross the lake to an island. Something stone-grey crouches at the
  far end."

## 10. Remix anchors

| Anchor | Where |
|--------|-------|
| `cs06_anchor_shaman` | b1, the edge of the moon pool on the island ("step the stones in order and drink at the well") |

## 11. Risks and open questions

| # | Question | Recommendation |
|---|----------|----------------|
| Q-6.1 | Per-step feedback. As built, M3 shows lines only on completion, so a wrong order fails silently and the player cannot tell how far they got. Option (b): an optional `stepText` / `resetText` on a sequence (pure-rule change in `sequenceStep`, about 10 lines, tests and solver unchanged). Option (c): per-stone glow as the walk advances, which needs an in-memory art view and is bigger. | **(b)** |
| Q-6.2 | Placement: the heath south-east of the gate (about 18 steps, by the stream under the fells' east end), or the grass under the east fells (about 30 steps, by the firth). | **The heath.** It is closer to the plan's "on the fells south-east of Elfheim", and a new party in S5 meets it first |
| Q-6.3 | The escort count. Two gargoyles, as the plan says, may be too strong with the boss's four hits. | Start with **two**, and cut to one if the sim misses 85 % |
| Q-6.4 | The sun stone is story only (no step), because M3 ignores cells outside the sequence. A decoy that resets would need `resetCells`. | **Story only.** The tablet already makes the order fair |
| Risk | The world icon must not read as the LM4 `standing_stones`, the Circle of Sages' islet. | The art brief asks for a grove first, with the stones half hidden |
