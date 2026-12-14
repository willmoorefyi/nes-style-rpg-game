# Site 15 (cs15): The Frost Shrine, design sheet (CS-4, lesson L7)

Band B5. Two floors, 8 chests. Mechanic: **sliding ice** (M5, new to the engine): a step onto glare ice slides the
party on in that direction until something stops it. Plan rows: 7.1 site 15, 9.5 ("ice slides stop at blockers, and
S2 holds"). Atlas: section 3 site 15 (by the Rime Hollow on the Frost Shore tundra; sliding ice floors; the Ice
spirit), section 4 (Summoner: the Ice spirit; a Release scroll in a chest).

**Status: self-approved (the user's ruling of 2026-12-09).**

## 1. Concept and story

In the Rime Hollow, the frozen tarn behind the Ice Cavern, the frost-keepers (the fire-keepers' cold kin) cut a shrine
into the glacier to hold the north's winter spirit. Its floors are glare ice the keepers walked in iron crampons; they
set stone posts and snow banks where a walker should stop. A white wyrm of the high ice, the **Rime Wyrm**, came down
the glacier and coiled round the spirit's altar.

## 2. Where it is and how it is reached

- **Placement (CS-L65).** The atlas puts it "by the Rime Hollow on the Frost Shore tundra". The Frost Shore is open to
  the ship from S10 (the fir_ice dock), which would put a S16-S18 shrine in reach eight stages early (rule 15). So the
  shrine is **in the Rime Hollow itself**, beside the Ice Cavern (S16's place), on the same canoe-only approach (the
  Rime Gorge from the fir_ice dock).
- **Door.** A 2x2 world icon on the Rime Tarn's north shore, south of the Ice Cavern's mouth: a glacier face with a carved ice
  portal and two frost-rimed posts (`frost_shrine`, icon (225, 103), door (226, 104), arrival (227, 104); moved off
  the ice_ring cut as built, CS-L72); the door has one open side (OW-2). Spot `fir_s_frost`. The Ice Cavern's icon and door (225, 99) and the ice
  floe at (223, 102) are not touched.
- **Approach.** By ship to the fir_ice dock, then canoe up the Rime Gorge to the tarn (the Ice Cavern's way, D-NW2-3).
- **Why the difficulty fits.** Boss level **L24**: the Ice Cavern's neighbour (S16, [21, 24]), the last of the four.
- **Clues:**
  - a Crescent sage (from `CANOE_GIVEN`): "Past the Ice Cavern the frost-keepers cut a shrine in the glacier. They
    walked its glare ice in crampons, and set stone posts where a walker should stop.";
  - the look at the door: "An ice portal cut in the glacier. Rime-white posts stand either side.";
  - `sites.yaml` `clues`: `{map: crescent, npc: ..., from: [CANOE_GIVEN], says: "stone posts where a walker should stop"}`,
    `{map: overworld, near: fir_s_frost, says: "An ice portal"}`.

## 3. How the ice works (read this first; engine M5)

- A map's `slick` rects (new `MapData.slick`, `[x0, y0, x1, y1]` inclusive) mark the glare ice; it is drawn with the
  frost set's ground 2 (`_`), glossy blue-white with streaks, plainly different from the snow-dusted flagstones (`-`).
- A step that **ends on a slick cell** carries the party on, cell by cell in the same direction, while the next cell can
  be entered; it stops on the first cell that is **not slick**, or in front of anything that blocks (a wall, an ice
  pillar, a snow bank, a chest, a statue, an NPC). A transition on the way is taken. A slide is one move: no random
  fight rolls on slick cells (they are encounter-free, like the rails' cells), so a slide is never cut short.
- **Stoppers:** squat stone posts (standing 1x1, `ice_post`), snow banks (lying 1x1, `snow_bank`), frozen pilgrims
  (statues), and snow floor islands.
- **Hint:** the keepers' stele at the entrance ("THE FLOOR RUNS LIKE WATER. ONLY STONE AND SNOW WILL HOLD YOU.") and a
  frozen pilgrim's last note beside the first field ("I tried to cross straight. Should have aimed for the posts.").
- **S2 (way out) is a design rule:** every slick field's every stop has a slide (or a walk) back to the field's entry
  edge; the solver proves it (S2 from every state, S2' from the reload).
- **No bypass:** the fields fill their rooms wall to wall; the stairs and chests stand on snow islands reached only by
  the right slides.

## 4. Floors (the scripts are authoritative)

### B1, `fir-frost-shrine-b1` (48x38), the Hall of Posts

Three slick fields north of the entry hall: the **first field** (a short one: one post to aim at, the pilgrim's note),
the **long hall** (posts in a pattern: the way north to the stair island takes three slides), and the **side field**
(a chest on a snow island in its corner). Chests 4: the entry hall's (walked), the side field's island, the long
hall's middle island, the stair landing's.

### B2, `fir-frost-shrine-b2` (44x36), the Altar of Winter

The stair foot, the **cross field** (four snow islands, one chest), the frozen colonnade (walked, a chest), the
**altar field**: slides to the altar's dais where the Rime Wyrm coils (`CS15_BOSS`); the boss chest behind the dais;
the Summoner's anchor `cs15_anchor_summoner` (the Ice spirit) on the altar. Chests 4 (one the Ice Release scroll's
place for the later Ninja row: a plain chest now).

## 5. Mechanics, states and texts

| Mechanic | Flag | Visible | Hint | No bypass |
|---|---|---|---|---|
| Glare ice (M5) | none | glare ice vs snow flags; posts, banks, statues stand up from it | the stele; the pilgrim's note | the fields fill their rooms |

M5 adds: `src/systems/fieldRulesIce.ts` (pure: `slideFrom`), `MapData.slick` (schema, compiler passthrough), the
scene (`FieldSites`: a step ending on ice starts a slide, drawn as a glide in the facing pose, input held), the solver
(`siteGraph`: a step onto ice yields the slide's end), the encounter-free tiles, scenario `cs0_ice` and the tests.

## 6. Boss: 144 Rime Wyrm (base white_dragon)

- **Look (A + C).** The white dragon's sheet with its scales shifted to glacier blue and its belly to rime white
  (two ramps), scale **2.4** (base 2, its tall-frame user sheet; 1.2x). Escorts **two Winter Wolves** (2.5, small):
  the wyrm's height over theirs measured in the review sheet.
- **Fight.** Tuned for L24, one phase at 50 %: "The Rime Wyrm draws the cold of the glacier into its lungs!" (one more
  hit); weak to fire as its base.
- **Reward.** Boss chest.
