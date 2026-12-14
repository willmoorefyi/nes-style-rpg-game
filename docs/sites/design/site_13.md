# Site 13 (cs13): Mistwood and the Shadow Glen, design sheet (CS-4, lesson L7)

Band B5 for the site (its reach, CS-L64); treasure B4 in Mistwood, B5 in the Shadow Glen. Two maps, 8 chests.
Mechanic: **the lost woods** (M8, same-map transitions, layout only, as `cs0_maze`): every wrong exit of a glade walks
into a mist bank and out again in the first glade. Plan rows: 7.1 site 13, 9.5 ("one right path through the maze, and
every wrong cell returns to the start"). Atlas: section 3 site 13 (lost-woods maze, then the hidden ninja village),
section 4 (Ninja: reach the village by the right turns; Dancer: follow the lights to the glade, Crescent's Glade Dance).

**Status: self-approved (the user's ruling of 2026-12-09).**

## 1. Concept and story

South of the volcano, west of the river out of the Cinder lake, lies a dark wood where mist never lifts. Crescent's
woodcutters go in only one way, by a rhyme their grandmothers taught them: **"stump, then stone, then willow, then
bones"**. Past the fourth glade a ravine drops into the **Shadow Glen**, the hidden village of the ninja guild. The
guild has fled up into the cliffs: a weretiger the villagers call **Mistfang** came down the ravine and made the dojo's
court its den. The two ninjas who stayed watch from the roofs.

## 2. Where it is and how it is reached

- **Door.** A 2x2 world icon on the forest south of the volcano, west of the river: a dark knot of old trees with a
  mist-hung gap and a woodcutter's marker post (`mistwood_gap`, art on forest at about (178-179, 216-217)); the door the
  gap's foot cell, closed on its other sides by a copse deco and the icon so it has one open side (OW-2). Spot
  `fir_s_mistwood`. Exact cells chosen in `fire/world_sites_cs.py` against the compiled ground.
- **Approach.** By canoe (S14): from Crescent's dock across the lake, down its outflow river: **148 canoe steps**, the
  nearest of the four.
- **Why the difficulty fits.** Boss level **L20**: the first site a fresh canoe reaches (S14's band [17, 20]); the
  maze is the long part, the fight a S14 party's top.
- **Clues:**
  - a Crescent woodcutter's widow (from `CANOE_GIVEN`): "My man went into the Mistwood by the rhyme: stump, then
    stone, then willow, then bones. Turn by each in that order, and nowhere else.";
  - the marker post at the door: "A woodcutter's post. Cut into it: a stump, a stone, a willow leaf, a skull.";
  - in the first glade a sign: "Lost? The mist brings you back here. Mind the rhyme.";
  - `sites.yaml` `clues`: `{map: crescent, npc: ..., from: [CANOE_GIVEN], says: "stump, then stone"}`,
    `{map: overworld, near: fir_s_mistwood, says: "a stump, a stone, a willow leaf, a skull"}`.

## 3. How the lost woods work (read this first)

Mistwood is five glades in a chain (G0 the first glade, then G1-G4) plus the lights glade. Each of G1-G4 has **three
exits** besides the one the party came by, each a two-cell gap in the tree wall with a short path into **a mist bank**
(the mist art over its last cells). Beside exactly one exit stands that glade's landmark (G1 a cut stump, G2 a standing
stone, G3 a weeping willow, G4 a heap of bones). That exit's path goes on through the mist into the next glade; every
other exit's mist cells are **transitions back to G0** (`lost`, a same-map entrance; the inspect cell beside it says
"The mist parts. You are back in the first glade."). From G0 the way in to G1 is plain.

- **Visible:** every exit looks the same (the same mist art), only the landmark differs (L20: the landmark stands
  beside the gap, not under the hero's head; the mist sits over the path, drawn as a decal, never hiding a wall).
- **Hint:** the rhyme (Crescent, the post, the sign) and the landmarks themselves (each has a look line).
- **No bypass:** the glades are walled by trees (the mistwood ceiling); the only ways between them are the exits.
- **Off the route:** G2's wrong east exit is replaced by a nook with a chest seen through the trees (reached from G2
  only); the **lights glade** is entered by a fifth gap in G4 where three will-o'-wisp lanterns hang (the Dancer's
  anchor `cs13_anchor_dancer`, "follow the lights"): a dead end with a chest.

## 4. Maps (the scripts are authoritative for the cells)

### `fir-mistwood` (64x48), place `mistwood`

```
            G4 (bones) ----> the ravine -> fir-shadow-glen
             |    \__ lights glade (anchor, chest)
            G3 (willow)
             |
            G2 (stone) -- nook (chest)
             |
            G1 (stump)
             |
            G0 (sign, chest) <- arrival from the world (south)
```

Chests: G0's hollow log, G2's nook, G3's fallen hut, the lights glade (4, B4).

### `fir-shadow-glen` (44x34), place `glen`

The ravine stair comes down at the glen's south gate. The village: a torii-like gate, four shuttered houses (facades,
no doors), the storehouse (open, a chest), the koi pool with stepping stones to its islet (a chest), the dojo on the
north terrace (its court is Mistfang's den: the boss, `CS13_BOSS`; the boss chest in the dojo's shrine behind it; the
guild's anchor `cs13_anchor_ninja_guild` on the dojo's floor). Two ninja NPCs on the roofs' edges (a line each, which
changes after the boss). Chests: storehouse, islet, the gate shrine, boss chest (4, B5).

## 5. Mechanics, states and texts

| Mechanic | Flag | Visible | Hint | No bypass |
|---|---|---|---|---|
| Lost woods (M8) | none | the mist banks on every exit; one landmark per glade | the rhyme (Crescent, post, sign); each landmark's look | tree walls; the exits are the only ways |

The S6 gate check needs no flag here; the solver's S1 (every chest and the boss from the door) and S2 (a way out from
every cell) hold, and `tests/sites/lostWoods.test.ts`'s idea is repeated for this map (one right path; every wrong exit
returns to G0).

## 6. Boss: 142 Mistfang (base weretiger)

- **Look (A + C).** The weretiger's sheet recoloured smoke-grey with pale mist stripes (one ramp: orange -> ash grey,
  one: the stripes dark -> pale blue-grey), scale **2.95** (the weretiger is 2.5; 1.18x), so it stands 10 %+ over its
  escorts. Escorts **two Werewolves** (2.5, the glen's were-pack).
- **Fight.** Tuned for L20, one phase at 50 %: "Mistfang melts into the mist and strikes from behind!" (one more hit).
- **Reward.** Boss chest; the ninjas' lines turn: "The tiger is gone. The guild will come down from the cliffs."
