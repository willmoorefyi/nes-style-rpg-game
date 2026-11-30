# Playtest 2026-11-30 (Cornelia -> Elfheim): plan PT3

Pictures: `north_bridge.png` (the 1-cell bridge at (164,133) and act 1's straight ranges), `world.png` (the whole
world), `fords.png` (the other bridges, which are fine).

## 1. Rooms with doors (FF1 style), lockable

**Finding.** There is no door or room system. The Temple of Fiends' Mystic Key "alcove" is a floor gap with an
invisible key gate on it (`a1/temple.py:127`); the field animates the step onto the gate and snaps back
(`ExplorationScene.ts:463`), hence the "pushed back, no door" feel. The AR door props (iron door, bar gate, portcullis)
are wall dressing with no logic.

**Plan.**
- D1, the mechanism:
  - **Map data.** A map gets `rooms: [{id, cells (rects), doors: [{x, y, locked?: requiredItem}]}]`. A door is a walkable
    cell in the room's wall, drawn with door art (closed, plus an open frame while someone stands in it).
  - **Locked doors** are ordinary `keyItemGates` (`requiredItem: mystic_key`), so the verifier and the mutation suite
    are unchanged. Optional loot rooms get `nonLoadBearing` rows.
  - **The FF1 view.** From outside, a room's interior is covered by its roof (the map's wall-top material, baked by the
    compiler as a per-room overlay, like the patches). Step through the door and the roof lifts while everything
    outside the room goes black, as on the NES.
  - **No bounce.** A shut gate refuses the step in place ("Locked." / its message) instead of moving the hero in and
    back. This applies to every gate in the game, the bridge gate too.
- D2: FF1's Mystic Key rooms:
  - Temple of Fiends (the treasury becomes a walled room with a locked door; the other side rooms as FF1 has them);
  - Cornelia Castle treasury (`castle.py` is at its line ceiling: extract first);
  - the Elfheim castle vault;
  - the Western Keep treasury;
  - Marsh Cave B3's locked room;
  - the Dwarves' strongroom.
- D3 (user ruling 2026-11-30: all FF1 rooms): FF1's unlocked door rooms, in Marsh Cave B2/B3, the Sea Shrine, the Sky Castle, the Temple of the Past and the
  castles' side rooms.
- **Art.** The approved AR iron door is the locked door and a plain door comes from the castle kit, so nothing new is
  needed. User ruling 2026-11-30: existing art now; a ChatGPT pack for per-dungeon doors (stone, wood, temple, sky) is made for later.

## 2. The bridge to nowhere north of the Cornelia bridge

**Finding.** It is at (164,133). When a road corridor meets a river's dry tail, `hydro.crossing` falls back to bridging
it anyway (`worldgen/hydro.py:118`), leaving a bridge with grass on both flanks. It is the only such case: the other 5
hits of a whole-world scan are the north bridge's own ends, Pravoka's jetty, and two fords over diagonal rivers that
read correctly.

**Plan.**
- A crossing must have river on both flanks; with none, the river's stub under the corridor is filled as land
  instead.
- A new `world.py` gate, `fords`: every `=` cell outside the pinned bridges, piers and patches has water on both
  flanks of its crossing.

## 3. Mountain ranges as straight lines

**Finding.** Confirmed (see `world.png`). Act 1's FF1 route barriers from pass S1 are axis-aligned 2-cell rectangles in
the template (`A1_WALLS`, `world_a1_pins.py:86`): the north-shore ridge (about 70 cells straight), the vale wall,
Matoya's three-sided "box" and the spur. A few other spec walls are straight too: the east wall `W_east`, FIRE's
L-shaped ranges round Crescent and Gurgu, and the channelled river beside them. The warped ridges elsewhere (ELF,
EARTH) are uniform 2-cell ribbons.

**Plan.** A massif pass in the generator (`worldgen/relief.py`), for every wall, barrier and ridge:
- a noise-warped centreline;
- a guaranteed impassable core 2 cells wide (so every barrier's minimum cut is unchanged or larger);
- flank mass of 0-4 more cells by low-frequency noise, so ranges swell into massifs and pinch at saddles;
- spurs branching off the main line, ragged tapered ends of scattered peaks, and forest or hill skirts on the foothills.

Act 1's rectangles become polylines through the same corridors (Matoya's box becomes a horseshoe of cliffs open to the
south). The flanks never cover the keep mask (roads, sites, doors, pins, corridors).

**Gates that must hold.** Barrier cuts, `approaches` (each FF1 detour still forced), `ff1_legs` and travel windows,
`prewalk`, act 1's walks, land in [33k, 40k], and G-NW1..3. Then the full recompile, the mutation suite and a re-fit of
the grind for the stages whose routes move.

## 4. Sea encounter rate too low

**Finding.** Ship zones roll FF1's 3/256 per step. The Pravoka -> Elfheim voyage is 133 sea steps: 1.6 battles on
average, and no battle at all on about 1 voyage in 5. You hit that case, so the rate works as designed.

**Plan.** Raise the ship chance to 6/256 (user ruling 2026-11-30): about 3.1 sea battles on that voyage, and a calm crossing only about 1 in 25.
This goes in `world_balance.py` (one constant), `ff1-travel.yaml` notes and the D-S2 note. Then re-fit the grind of the
voyage stages (S2, S4, S10, S14, ...); under the standing rule, any guardrail that trips is logged and reported.

## 5 + 6. Beds are 1 cell; the sleeping prince does not lie in a bed

**Finding.**
- The approved Gemini bed is 32x58 px in a 48x96 footprint and blocks only its top cell, so it reads as about 1.2
  cells beside 2-cell people. There are 49 bed placements on 42 maps.
- The prince stands upright on a carpet "bier". Field NPCs have no lying pose.
- How to wake him: the Crown from Marsh Cave B3 -> the "king" of the Western Keep (Astos; win the fight, get the
  Crystal Eye) -> Matoya (the Herb) -> talk to the prince.

**Plan.**
- **A full-length bed** (head at the top cell, blanket over the second; blocks both cells). It is made from the approved
  bed by lengthening its blanket rows (whole-row repeats, no new colours, crisp; the same seam method as the kneel
  bridge), so no AI call is needed.
- **Every bed placement** is re-checked: the compiler's reachability check catches any room the longer bed blocks, and
  those rooms get the bed moved.
- **The sleeping prince** is a new static field sprite, `elf_prince_asleep`: his approved head on the pillow, the
  blanket over him (composited from approved pixels). It is drawn as the NPC on the bed's foot cell, so talking works
  as now. Awake, he stands beside the bed, which is empty again.
- **The chamber** gets the bed between the two orbs instead of the bier.
- **Hint audit** of the herb chain: every step (crown -> keep -> eye -> Matoya -> herb -> prince) gets a pointer line
  in Elfheim, the keep or Matoya where one is missing.
- **Optional.** A ChatGPT pack (single and double bed, a sick bed, the prince asleep) to replace the interim art later.

## 7. A real port

**Finding.**
- A dock is one unmarked Water cell (`stamps.docks`).
- The ship may land only from that exact cell (`fieldRulesVehicles.ts:90`).
- Pravoka has a 2-cell plank quay and two posts; Elfheim and the dwarves have one post each; Melmond, Crescent and the
  Frost Shore have nothing.

**Plan.**
- **A harbour stamp per dock** (all 6):
  - a small bay carved into the coast beside the town, 3-5 cells wide and 4-6 deep, open to the sea by a short mouth;
  - a stone quay (walkable, `ar_cobble` edging) round its head;
  - a plank pier with mooring posts;
  - a lantern post, and a moored fishing boat where there is room.
- **Every water cell along the quay is a berth.** `docks` cells become lists, and the ship lands from any berth. The
  verifier reads the same docks.
- **Gates.** The quay's straight edges go on the exemption list (440 of the 600 cap used). `docks` and `dock_towns`
  (gate within 12 steps) stay, and the ship legs stay in their windows.
- **Art.** Existing pieces only (cobble, planks, `dock_post`, `fishing_boat`, `lighthouse`). A ChatGPT harbour pack
  (crane, warehouse, pier head) is optional later.

## Order, review, merge

| Branch | Items | Size |
|---|---|---|
| `pt3-world` | 2, 3, 4, 7 (one world recompile, the grind re-fit) | large |
| `pt3-rooms` | 1 (D1-D3) | large |
| `pt3-beds` | 5, 6 | medium |

- **Process:**
  - Momus reviews this plan;
  - each branch gets a code review plus a browser check (`?mute=1`), with screenshots to `~/temp/ff-game/playtest2/`;
  - one integration batch with every gate;
  - then fast-forward `mainline` and push.
- **No stops.** Balance guardrails never stop the build (the standing rule); every relaxed guardrail is reported at the
  end.
