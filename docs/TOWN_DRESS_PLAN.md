# Town dress: Onrac and Gaia (pass TD)

User ruling 2026-12-04: Onrac (50x44, 31 decos) and Gaia (52x46, 46 decos) are large enough but sparsely dressed next
to Elfheim and Crescent. "Don't just recycle whatever decorations exist for Onrac and Gaia. Create thematically
appropriate decorations; if necessary use Bedrock to generate new static sprites that fit the theme. Do NOT use paid
image generation tools (Gemini, OpenAI) for this pass."

The themes are the approved ones of `docs/TOWN_THEMES.md` (concept art in `docs/art/town_themes/<town>/`):
- **Onrac** (section 8): the whitewashed coral-stone tidal pilgrim harbour. In the layout it is also a cold fishing
  port with cod racks, a tar yard, a shingle quay and two plank piers. Palette: whitewash, coral pink, sea glass
  teal, dark stilt wood, tidal sand.
- **Gaia** (section 9): the turf-roof fieldstone wind town of weather-watchers, on four terraces in the snow. It has
  prayer flags, kites, storm glass, a wind shrine and windmills that do not turn. Palette: grey fieldstone, turf
  green, shutter blue, the five flag colours, brass and heather.

## 1. Inventory before TD

| Town | Objects | Buildings | Dressing | Themed pieces (AR-W2) |
|------|---------|-----------|----------|------------------------|
| Onrac | 69 | 14 | 55 (31 decos: firs, boulders, dock posts, boats, tower; plus barrels, crates, benches, fences, a well) | `onr_netrack`, `onr_shells`, `onr_lantern` x2 |
| Gaia | 92 | 13 | 79 (46 decos: windmills, pines, crops, tufts; plus bushes, barrels, crates, fences) | `gai_kite`, `gai_flagpole`, `gai_shrine` (`gai_glass` cut but unused) |
| Elfheim | 639 | 13 | 626 (522 hedge cells, 15 oaks, 11 trees; about 90 other pieces) | |

So the comparison that matters is Elfheim's dressing other than trees and hedge lines: about 90 pieces. The target is
about 60-90 new placements per town, using the new props first.

**Kept:** every building, NPC, door, sign, inspect cell, transition, key-item gate, the landmark decos (bell tower,
submarine, fishing boat, dock posts, windmills, grotto mouth), the AR-W2 set pieces (`onr_*`, `gai_*`) and the
generic pieces already placed (snowy firs and pines, boulders, crops, tufts, wells, benches, lamps, signposts, the
fold's fence). Onrac's two generic fence "cod racks" are replaced by the new cod-drying racks. The beekeeper's two
crates are replaced by the new skep hives. Nothing else is removed.

## 2. The new props (static sprites, Stability on Bedrock)

Each prop is one Stable Image Ultra render of a 2x2 grid of four variations on white, the AR-P prop method. The best
variant is picked and cut offline at 48 px per cell: a 15-bit k-means palette, binary alpha, a selective outline and
bottom alignment (`gen/landmark_pix.pix`, the cutter `gen/prop_cut.objects`). Cells are `td_<id>_<r>_<c>` in
`assets-src/gen/approved/town/props_td.{png,json}`, which every `town` kit loads. Props two or more cells tall
follow the walk-behind rule: their family is listed in `tools/walk_behind.py` `FAMILY_ROWS`.

### Onrac (16)

| id | cells | what | placement intent |
|----|-------|------|------------------|
| `td_onr_codrack` | 2x2 | timber drying frame hung with split cod | Salt Row's drying ground (replaces the fence racks) |
| `td_onr_netpile` | 1x1 | heap of fishing net with cork floats | quay edge, by the netmender and the net store |
| `td_onr_crabpots` | 1x1 | stacked wicker crab and lobster pots | piers' heads and the quay |
| `td_onr_ropecoil` | 1x1 | coil of tarred rope | quay, piers, the dry dock walkways |
| `td_onr_anchor` | 1x1 | big iron anchor on its side, barnacled | quay corners, the dry dock |
| `td_onr_buoys` | 1x1 | painted teal and white floats on a pole | pier heads |
| `td_onr_figurehead` | 1x2 | carved mermaid figurehead on a coral-stone plinth | Bell Square, facing the sea |
| `td_onr_whalebone` | 2x2 | whale-jaw arch of bleached bone | the drying ground, a yard landmark |
| `td_onr_fishstall` | 2x2 | fish market stall, teal and white awning, fish on ice | the quay market by the square |
| `td_onr_shrine` | 1x2 | whitewashed pilgrim wayside shrine, sea-glass shell, candles | lane corners facing the bay |
| `td_onr_tarpot` | 1x1 | black tar kettle on a stone hearth | the north tar yard |
| `td_onr_bollard` | 1x1 | iron mooring bollard with a rope | the quay's sea edge |
| `td_onr_rowboat` | 2x1 | upturned rowing boat on trestles | the shingle and the yards |
| `td_onr_fishbasket` | 1x1 | wicker baskets of silver fish | by the stall, doors, the quay |
| `td_onr_kelpbarrel` | 1x1 | barrel of dried kelp | the smoker's and the stores' doors |
| `td_onr_oars` | 1x2 | rack of oars and a boat hook | house walls by the quay |

### Gaia (16)

| id | cells | what | placement intent |
|----|-------|------|------------------|
| `td_gai_cairn` | 1x1 | stacked fieldstone cairn with a small cloth flag | terrace lips and the court |
| `td_gai_chimes` | 1x2 | wooden frame hung with brass wind chimes | by doors and on the lips |
| `td_gai_vane` | 1x2 | brass cup anemometer on a post | the court, the wind-reader's house |
| `td_gai_windsock` | 1x2 | striped red and white windsock on a pole | terrace ends, the footbridges' sides |
| `td_gai_heather` | 1x1 | fieldstone planter of purple heather | lanes and doors |
| `td_gai_drystone` | 2x1 | dry-stone wall piece with a turf cap | terrace lips |
| `td_gai_skep` | 1x1 | straw skep beehives on a stand | the beekeeper's yard (replaces the crates) |
| `td_gai_wool` | 1x1 | bales of fleece in a basket | the shepherd's fold, the spinner's door |
| `td_gai_spinwheel` | 1x1 | wooden spinning wheel | the spinner's door |
| `td_gai_kiterack` | 1x2 | A-frame rack with colourful diamond kites | the kite tower, the mill terrace |
| `td_gai_ropecoil` | 1x1 | coils of hemp rope on a peg stand | the ropemaker's yard |
| `td_gai_millstone` | 1x1 | spare millstone and flour sacks | the windmills and the windmiller |
| `td_gai_barometer` | 1x2 | stone pedestal with a brass storm dial | the court, the weather-watchers' lanes |
| `td_gai_trough` | 2x1 | timber water trough and hay | the fold |
| `td_gai_flagline` | 2x1 | short line of five-colour prayer flags on two posts | terrace lips, the court |
| `td_gai_herbs` | 1x1 | herb bed with a drying rack | the healer's |

## 3. Budget and the generation route

- **No Gemini, no OpenAI.** Only Stability on Bedrock (Stable Image Ultra), which the user ruled free.
- **As run (user ruling 2026-12-04, mid-pass):** "I don't need to track a ledger for Bedrock image calls as those are
  functionally free for me." The guard was relaxed in its own commit ("GEN: Bedrock image calls are unledgered and
  uncapped"). `bedrock.invoke` needs only `paid=True` and runs from any checkout, with no budget block, no cap and no
  ledger row. The render's sidecar records its provenance, and so does each approved prop (model, seed,
  `prompt_sha256`, `cache_key`, `render_sha256`), checked by `bedrock.provenance_ok`. The BR ledger is frozen
  history. So pass TD has **no** budget.json block. The plan's pass TD (cap 120) was dropped before any commit, and
  the 41 calls made before the ruling from the main checkout were taken out of its ledger again
  (`git checkout -- assets-src/gen/cache/bedrock_ledger.jsonl`). Their renders were copied here; untracked copies stay
  in the main checkout's cache.
- The driver is `gen/town_dress_gen.py` (`run <tag ...>`, `list`); the prompts and picks are `gen/town_dress_spec.py`;
  the cutter is `gen/town_dress_cut.py` (`--check`, `--native DIR`, `--review DIR [tags] [--tol N --rim N --pocket N]`).
  The renders the sheet reads are committed (`git add -f`).
- Review: every render as a x4 contact sheet in `~/temp/ff-game/playtest2/town_dress/review/`: every variant on grey
  and on grass, beside the raw render. A prop is kept only when it reads clearly at 96 screen px and matches its
  theme's palette and building language. Up to 3 tries per prop.

## 4. Dressing and gates

- Placements: market corners, the harbour edge, gardens, along the lanes and by doors. Never on a door cell or its
  approach, a shop counter, a transition, an inspect cell's only approach, an NPC's route chokepoint or a stair or
  bridge. `no_static_chokepoints` and `no_unreachable_walkable` stay on. Every placement is checked by the
  compiler's map checks.
- Look: `build_map.py --preview` before and after, plus a browser walk of both towns (dev server 127.0.0.1:5198,
  `?mute=1`). Screenshots go to `~/temp/ff-game/playtest2/town_dress/`.
- Gates: `town_dress_cut.py --check`, `python3 -I assets-src/gen/selftest.py`, the layout scripts re-run clean twice,
  `build_map.py` + `--check-determinism onrac gaia`, `npm run build`, `npm run test:fast`, `npm run quest --
  --strict`, `npm run travel`. Test: `tests/data/townDress.test.ts`.

## 5. Log

**Calls.** 41 Stable Image Ultra requests: 39 renders and 2 refused by Stability's prompt filter (`gai_ropecoil`,
`gai_ropecoil_2`, most likely the word "hemp"). Round 1: 32 renders, one per prop. Round 2: 7 re-rolls plus the 2
filtered rope prompts. No Gemini, no OpenAI.

**Picks** (render tag, variant #, cells; `gen/town_dress_spec.py` SPEC):
- Onrac (16): codrack #5 2x1 (planned 2x2; the frame is wide and low), netpile_2 #3 (round 1's read as a heap of
  potatoes), crabpots #1, ropecoil #0, anchor #0, buoys #0, figurehead_2 #0 (round 1 drew a nude figure with no tail),
  whalebone_2 #3 (round 1's two jaw bones did not meet), fishstall #0 2x2, shrine #1 1x1 (planned 1x2; squat),
  tarpot #2, bollard #2, rowboat #1 2x1, fishbasket #1, kelpbarrel #2, oars #3 1x2 (an oar post, not a rack).
- Gaia (15): cairn #1, chimes_2 #2 (round 1's frame came apart), vane #1, windsock #1, heather #0, drystone #1 2x1,
  skep #2, wool_2 #3 (white fleece on white: cut with tol 12, pocket 0, both new cut options), spinwheel #0,
  ropecoil_3 #3, millstone_2 #0 (round 1 drew sacks and urns, no millstone), barometer #0 1x2, trough #2 2x1,
  flagline #0 2x1, herbs #3.
- **Dropped:** `gai_kiterack`. After two tries the kites float free of the rail (round 1 drew pennant frames). The
  approved AR-W2 kite tower `gai_kite` already carries the motif. Gaia ships 15 props.

**Cut.** `approved/town/props_td.{png,json}`: 31 props, 768x288, 32 colours, 15-bit (bit-replicated, as props_ar),
binary alpha. `prop_cut.objects` gained a `pocket` option (default 6, so props_ar rebuilds unchanged).

**Placement.** `layouts/town_dress.py` places each prop as a `collide: alpha` deco with `alpha_min` 0.05. At the
default 0.25 the poles, posts and flag lines (10-20 % of a cell) were walk-through. The per-town tables are
`water/town_onrac_dress.py` and `wind/town_gaia_dress.py`, by intent.
- **Onrac: 70 placements.** The cod-drying ground replaces the two fence racks. Also the north tar yard, the fish
  market by Bell Square, the figurehead and the pilgrim shrines at the lane corners, the quay yards, the shingle
  beside both piers, and the dry dock walkways.
- **Gaia: 71 placements.** The beekeeper's skeps replace the two crates. Also the court's instruments, the spinner's
  wheel and fleece, the healer's herbs, the shepherd's trough and wool, millstones by the mills, the ropemaker's
  rope, and cairns, heather, dry-stone walls, flag lines, chimes and windsocks on every terrace and lip.
- Elfheim, for comparison: about 90 pieces other than its trees and 522 hedge cells.

The compiler caught and I fixed these on the way: props on house ridge rows (walkable roof rows), pier planks (no
object may stand on a bridge), a fir's crown and the AR-W2 shells; and five sealed pockets (`no_unreachable_walkable`)
behind the windmill, the beekeeper's nook, the fold's strip, column 33 by the gorge and (48, 38). Tall props
(figurehead, oars, whale-bone arch, fish stall, chimes, vane, windsock, barometer) are walk-behind families.

## 6. Pass TDR: five re-rolls and walk-behind by default (user ruling 2026-12-04)

**Re-rolls** (Stable Image Ultra on Bedrock only, no Gemini / OpenAI; every candidate reviewed at x4, contact sheets
in `~/temp/ff-game/playtest2/town_dress/review/reroll/`, `_contact_old_new.png` old against new). 17 requests, 16
renders and 1 refused by the prompt filter (`gai_ropecoil_5`: "rope hanging from a peg", most likely; reworded as
`gai_ropecoil_6`):

| prop | feedback | tries | pick | cells |
|------|----------|-------|------|-------|
| `onr_buoys` | read as a small lamp post | `_2` (single big striped spheres), `_3` | `onr_buoys_3` #0: red, white and red buoys roped round a stump | 1x1 |
| `onr_netpile` | a small dark blob, the net did not read | `_3` (a soil mound under a net cone), `_4` (joined drying frames, mesh lost), `_5`, `_6` (net sacks) | `onr_netpile_5` #2: a wide heap of netting, its mesh in the folds, orange cork floats on its edge rope | 2x1 |
| `gai_ropecoil` | a bare post with a scrap of rope | `_4`, `_5` (filtered), `_6` (a post, the coil lost) | `gai_ropecoil_4` #0: a big spiralled coil of pale rope on a low wooden stand | 1x1 |
| `gai_vane` | the arrow too small: a pole | `_2` (rooster, long pole), `_3` (came apart), `_4` | `gai_vane_4` #0: a big rooster on a bold arrow, the N E S W cross, a short post on fieldstone | 1x2 |
| `onr_shrine` | fine but tiny | `_2` (bell arches, doors), `_3` | `onr_shrine_3` #0: a whitewashed shrine under a sea-green tiled roof, a bronze bell, stone steps | 2x2 |

The old picks are archived (never deleted): `gen/town_dress_spec.py` `RETIRED` (tag, object, cells, feedback) and
`gen/approved/_retired/props_td_v1/` (the sheet before TDR and each old prop at native size); their renders stay
in the tracked cache. Placements: the netpile grew to 2x1 and the shrine to 2x2, so `water/town_onrac_dress.py`
moved two net heaps (one off the shipwright's wall, one off the lamp) and keeps three shrines (Bell Square's lane,
the market lane, the east lip) where four 1x1 ones stood; the healer's corner has no 2x2 room. Onrac places 69 TD
props.

**Walk-behind by default.** `tools/walk_behind.py` no longer lists the families that walk behind: every deco two or
more rows tall on a non-world map walks behind all its rows but the base (its `EXCEPT` and `ROWS` tables and the
opt-outs are listed there with their reasons; the survey of what opened is
`~/temp/ff-game/playtest2/town_dress/walkbehind_default.md`). Most TD props already walked behind (they were listed);
the default adds the thrones, the sea shrine's bookshelves, the windmills' and the bell tower's middle rows, the
Lufenia aqueducts, Melmond's barricade and the elf tree's trunk row.

## 7. Pass TDN: the net hung to dry (user ruling 2026-12-04)

The user: `onr_netpile` "still kind of looks like a disaster". It is replaced by **`onr_netframe`** (2x2), a net
hung to dry on a frame, built as a hybrid. **The frame** is a Stable Image Ultra render on Bedrock (no Gemini /
OpenAI): `onr_netframe` #0 (two weathered driftwood posts, a crossbar strung with orange cork floats, a net bundle at
the right post's foot); `_2` (clean but wide and low, half a 2x2) and `_3` (posts too tall over a low bar) were not
picked. **The net** is drawn in code by `gen/town_dress_net.py`, called by the cutter on the cut frame (`SPEC`
option `net`, settings `town_dress_spec.NETFRAME`, recorded in the sheet json as the prop's `mesh`): the cloth the
render drew between the posts and the ground shadow are erased and the post edges they touched mended; a 1-px
diamond lattice (4 x 6 px cells, Bresenham strands between knots, so every strand stays connected) hangs from a head
rope under the floats, bowing 8 px at the middle, with a ragged foot (seeded); orange-brown cord, the '/' strands
lit in the floats' orange, the foot in the bundle's dark brown (all three from the frame's own palette, checked); the
net lies behind every frame pixel and the ground shows through its holes (binary alpha). Pitch, sag and colours
were picked from x4 / x2 review sheets (pitch 3 read as cloth, 6 x 8 as loose string; the darker brown cord was lost
on grass), `~/temp/ff-game/playtest2/town_dress/review/net/`. `town_dress_cut.py --check` rebuilds it byte for byte.

The old pick (`onr_netpile_5` #2) is archived in `gen/approved/_retired/props_td_v2/` (the sheet before TDN and its
native cut) and `town_dress_spec.RETIRED_V2`. Placements (`water/town_onrac_dress.py`): six heaps became three
frames, each base row where a heap stood or beside the racks: between the cod racks (8, 15), the west quay yard
(17, 24) and the east quay yard (30, 25; the fish basket there went); Onrac places 65 TD props.

## 8. Pass TDU: the user's own renders (user ruling 2026-12-06)

The user re-rendered all 31 props in ChatGPT from six prop-sheet packs (`~/temp/ff-game/prop_packs/`: per sheet a
numbered collage of the Bedrock props in the wanted layout, the town's concept board and an in-game screenshot; one
prompt per sheet, 4-8 props each, on flat #FF00FF) and judged each a better fit for a 16-bit RPG. The renders are
tracked in `gen/user_art/props_td/<pack>.png` and decoded by `gen/town_dress_user.py`: the sheets came back as true
pixel art on an exact grid (6, 4 or 8 screen px per art px, every block one colour) at the game's own scale, so each
prop is read off its grid without resampling (15-bit snap, binary alpha), centred in its footprint with its base on
the second-last row like the Bedrock cut; a sheet whose piece count differs from its layout, a non-uniform block or a
figure over its footprint is refused. Art sizes: 1x1 props 36-47 px, 2x2 90 px, 1x2 42-44 x 84-88, 2x1 84-88 x 42-44;
26-34 colours each (the Bedrock cut used 14). `town_dress_cut.py` builds the same sheet layout and cell names from
them (`backend: user`; `--check` and the gen selftest re-import every render byte for byte), so no map changed. The
Bedrock sheet is archived in `gen/approved/_retired/props_td_v3/`; `SPEC` keeps its picks (the layout and history).

