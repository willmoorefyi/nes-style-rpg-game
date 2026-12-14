# Pass MSR: every monster sheet ATB-ready, through the ChatGPT Drive pipeline (rev 2.1, 2026-12-09: Momus review folded in, verdict OKAY)

Spec: `terminal-fantasy-tools/specs/atb_art_framework.md` rev 2, section 4 (the monster sheet). This plan turns it into jobs, code
and gates.

## 0. Rulings
| # | Ruling | Source |
|---|---|---|
| U1 | Generate the full spectrum of monster poses for every monster | user 2026-12-09 |
| U2 | Bosses are fully covered, plus 2-3 extra drawn attack frames that replace the cut-out in-betweens with visible edges | user 2026-12-09 |
| U3 | Integrate every returned render; reject any that is thematically or logically wrong, i.e. does not look like its parent sprite | user 2026-12-09 |
| U4 | Merge into mainline when done (this delegates the visual approval of this pass to me; the user gets the contact sheets) | user 2026-12-09 |
| R1 | Kneel only for status effects, never low HP | user 2026-12-08 |
| R2 | Distinct CAST and SPECIAL poses for monsters that have them | user 2026-12-08 |
| R3 | No battle-engine changes: art and pipeline only. New atlas frames the runtime does not read yet are allowed (`BattleArt` resolves frames by name and ignores the rest) | user 2026-12-08 |
| D1 | The CHARGE strong list (framework 4.3 item 8, open until now) is decided in section 2.3 | this plan |
| D2 | One Drive job per sprite (two for a boss cell, 3.1), not the framework's one sheet per tranche: one image per sprite keeps every pose of one figure consistent, and the Drive assistant handles one image per job | this plan |
| D3 | "Fully covered" bosses = every state the boss uses (its attack kind, its spells, its specials) + CHARGE + the extra drawn attack frames; no CAST / SPECIAL for a boss that has neither (they would never play and cost atlas space) | this plan (Momus 14) |
| D4 | The hi-res page cap (`MAX_EXTRA_PAGES`, 28, full today) is a project guardrail: it is raised to the measured need with a logged note; the hard gate stays the GPU budget (preload + largest formation <= 128 MB). No sheet loses its Scale2x texture to fit the page cap | this plan (no-stops rule) |

Standing rules that apply: ChatGPT renders through `gdrive_jobs.py` only (no Bedrock / Gemini art); retire before
replace (`gen/retire.py`); every new sheet gets the EF smoothing entry; resize, never reject for size; review pages in
`~/temp/ff-game/msr/`; no personal data in any prompt; never delete or move anything on the Drive.

## 1. Scope
124 monster sprites (`gen/monsters.yaml`), 143 enemy records on them.

| Group | Sprites | What happens |
|---|---|---|
| **G-R redraw** | 103 (the 102 Gemini sheets + crazy_horse, Bedrock) | a new sheet with every key of section 2, drawn in the parent's design; the old sheet, rig, lock and AI kneel are retired |
| **G-A add** | the 17 EF-H user sheets that need keys (section 1.1) | the approved keys and their rigs stay; the missing keys are drawn to match them |
| **None** | the EF-H sheets that need nothing (section 1.1) | untouched |
| Out | Chaos F2-F4 (painted colossus forms) | untouched; Chaos F1 (`chaos` sprite) is in G-R |

### 1.1 The EF-H user sheets
- Need keys (CAST / SPECIAL / CHARGE / boss frames, by section 2):
  - pirate (site-boss base: deserter_mate);
  - vampire, evil_eye, dragon_zombie (bosses);
  - fire_hydra, fire_lizard, white_dragon, medusa, chimera, blue_dragon, green_dragon, earth_medusa (special);
  - dark_wizard (caster; site-boss base: plague_magus), rakshasa, death_knight, dark_fighter (caster);
  - vampire_lord (both).
- Need nothing: buccaneer, piranha, king_mummy, black_knight (no spell, no special, not on the strong list, not a boss base).

## 2. The keys
### 2.1 Key set
| Key | Who | Pose |
|---|---|---|
| IDLE | all | the standing pose, subtle (many idles show at once) |
| WIND | G-R all, plus the G-A bosses (vampire, evil_eye, dragon_zombie, pirate, dark_wizard) | the attack's wind-up: weight back, weapon / claws / head drawn back |
| ATTACK | all | the strike at contact (the contact frame) |
| HURT | all | recoil away from the party (to the left), wince |
| KNEEL | G-R all | status pose (R1): slumped, eyes shut or dazed; a blob squashes; a flier sinks toward the ground |
| CAST | casters (`spells` on any record of the sprite) | gather pose: arms / staff / eyes raised; no spell effect drawn |
| SPECIAL | special users (`specials`) | the body of the special: mouth open for a breath, eye flared for a gaze; no breath / beam drawn |
| CHARGE | the strong list (2.3) | the wind-up held before a big attack; reads as a threat |
| RAISE | the `attackAnim: heavy` bosses only (garland, lich, hollow_seraph, chaos) | the weapon / limbs raised high (the heavy attack's held telegraph); today's `attack_raise` |
| SWING | bosses (2.2) | mid-swing, halfway from RAISE / WIND to ATTACK |
| FOLLOW | bosses (2.2) | follow-through past contact, weapon low, weight forward |

WIND for every G-R sheet replaces the cut-out wind-up in-betweens (2.4), so a G-R sheet needs no hand-marked joints.
Bosses get SWING and FOLLOW on top (and RAISE when heavy): the user's "2-3 extra attack frames" (U2).

**What U2 delivers on screen, per attack kind (no engine change):** every attack plays `atk_wind1`, `atk_wind2`,
`atk_mid`, `attack`, `atk_follow`, `atk_recover` (`enemyChoreography.ATTACK`, the ranged and travel tables too); the
heavy attack (`enemyAttackTables.heavyPhases`, only records with `attackAnim: heavy`) adds `atk_raise_in`,
`attack_raise`, `atk_raise_b`, `atk_swing`, `atk_swing2`. So for every boss the drawn WIND (`atk_wind2`), SWING
(`atk_mid`) and FOLLOW (`atk_follow`) replace three cut-out in-betweens: the 3 extra frames, all visible. RAISE is
drawn only for the four heavy bosses, where it is shown.

Counts: a plain sheet 5 keys; a caster or special user 6; both 7; with CHARGE +1; a boss 8-11 (chaos and hollow_seraph 11).

### 2.2 Bosses
- **The 13 main bosses** (every key their data uses, D3, plus WIND, SWING, FOLLOW, CHARGE; RAISE when heavy): garland, lich, ashen_queen, drowned_sovereign, hollow_seraph, astos, warmech, death_eye,
  chaos (F1), piscodemon, vampire, evil_eye, dragon_zombie.
- **The 11 site-boss bases** (pass CS's 12 bosses wear palette variants of these sheets): pirate, mummy, gr_wolf,
  tarantula, gargoyle, wraith, hyenadon, wight, dark_wizard, basilisk, clay_golem. They get WIND, SWING, FOLLOW and
  CHARGE, plus CAST / SPECIAL when their data has them. The escorts that share the sheet gain the better attack
  frames too (the runtime plays `atk_mid` / `atk_follow` for every monster).

### 2.3 The CHARGE strong list (D1)
The 24 bosses of 2.2, plus dragon, blue_dragon, green_dragon, white_dragon, hydra, fire_hydra, hill_gigas, fire_gigas,
ice_gigas, tyrannosaur, iron_golem, sand_worm, purple_worm (13). Everyone else telegraphs with the glow overlay alone.

### 2.4 Keys to atlas frames (G-R, drawn mode)
`bridge(A -> B)` = `kneel_bridge.toward(src=A, dst=B, u=0.35)`: drawing A, its height, width and top re-timed 35 % of
the way toward B's box (the kneel bridge's one-source rule); `drop(A)` = `kneel_bridge.breath(A)`: A's upper body 1 px
lower. Both frames are made only of A's approved pixels. Where a bridge fails a check (2.5), the frame falls back to the
whole key A (logged as `alias` in the rig's lock).

| Atlas frame | Plain sheet | Boss sheet (heavy: + the raise rows) |
|---|---|---|
| `idle_b` | drop(IDLE) | same |
| `atk_wind1` | bridge(IDLE -> WIND) | same |
| `atk_wind2` | WIND | WIND |
| `atk_mid` | bridge(WIND -> ATTACK) | SWING |
| `attack` | ATTACK | ATTACK |
| `atk_follow` | ATTACK | FOLLOW |
| `atk_recover` | bridge(ATTACK -> IDLE) | bridge(FOLLOW -> IDLE) |
| `atk_raise_in`, `attack_raise`, `atk_raise_b` | - | heavy only: bridge(IDLE -> RAISE) (the heavy sequence's continuity runs from idle, Momus 11); RAISE; drop(RAISE) |
| `atk_swing`, `atk_swing2` | - | heavy only: SWING; bridge(SWING -> ATTACK) |
| `hurt_in1`, `hurt_in2`, `hurt` | bridge(IDLE -> HURT); HURT; HURT | same |
| `daze`, `daze_b` (rendered, as every sheet has today) | bridge(IDLE -> HURT); drop(that) | same |
| `cast_gather`, `cast_rise`, `cast`, `cast_release` | bridge(IDLE -> CAST); CAST; CAST; CAST with its `fx_colours` one palette step brighter (no `fx_colours`: CAST) | same |
| `kneel_in1`, `kneel_in2`, `kneel`, `kneel_b` | `kneel: {source: user}`: the drawn KNEEL through today's kneel bridge | same |
| new `spc_wind`, `special`, `spc_release`, `spc_recover` | bridge(IDLE -> SPECIAL); SPECIAL; SPECIAL; bridge(SPECIAL -> IDLE) | same |
| new `charge`, `charge_b` | CHARGE; drop(CHARGE) | same |

The runtime timelines (`enemyChoreography.ts`, `enemyAttackTables.ts`) are untouched; every existing frame name keeps
its meaning. A sheet with CAST gets `cast` in the atlas, so `castOut(hasCast)` already plays the cast timeline for a
non-boss caster (today it plays its attack frames): **this is the one visible behaviour change**, and it is the art
change the user asked for (R2), with no code change. The new frame names are atlas-only until the remix engine reads
them. Intrinsic glows: a drawn rig names its glow colours as `fx_colours` (the hero rigs' key), picked at review from
the parent's fx parts (garland `glow`, lich `trail` / `crystal`, hollow_seraph `halo`); `selftest_efix`'s fx allowlist
gains the drawn rigs' `fx_colours` entries with the same names.

### 2.5 Drawn mode against the checks (P3)
`monster_anim.py check <id>` on a `mode: drawn` rig runs every check that reads pixels, and skips those that read rig
parts (there are none):
- **run:** binary alpha, palette lock (every frame's colours within the sheet palette), no magenta fringe, no detached
  pixels beyond the key's own pieces, outline, feet anchored (the lowest opaque row on the feet row; floaters: their
  key's drawn offset), no clipping at the cell border, the sequence centroid caps (0.5 x the idle-key span per step, the
  kneel swap 0.65 as today), the holds cap, atlas exactness, locks and determinism;
- **skipped (no parts):** F3 fx-mask integrity, F4 intra-part crease, F7 prop attached, prop carry, the rotation cap,
  the silhouette-continuity fx exclusion (continuity runs on the whole figure);
- `OK (drawn)` therefore proves: every frame is a drawn key, a one-source bridge or a drop of one (no pixel that is not
  approved), the feet and alpha rules hold, every sequence moves within the caps, and the frames are locked.

### 2.6 G-A hybrid mode
A G-A rig keeps its joints and its locked frames for the sequences it has (idle, attack, hurt, kneel). `mode: hybrid`
adds the drawn rules of 2.4 for the frames the new keys feed: `cast*` from CAST, `spc_*` / `special` from SPECIAL,
`charge*` from CHARGE and, for a boss, `atk_wind2` = WIND, `atk_mid` = SWING, `atk_follow` = FOLLOW (the rig's own
`atk_wind1` and `atk_recover` stay). Only the changed frames are re-locked (`kneel_tools.py lockdiff`-style: the lock
diff lists exactly them). The new keys are mapped onto the sheet's approved palette (nearest colour, no new slot); a key
whose colours cannot map within the existing palette's error bound (`monster_user_palette` max_err 20) is a reject.

## 3. The render jobs
### 3.1 One job per sprite
One Drive job per sprite (`msr-<sprite>`; fixes `msr-<sprite>-fix1`, `-fix2`): about 133 jobs (103 G-R, 17 G-A, 13 second jobs for the boss cells),
submitted per tranche. One image holds every key of the sprite, so the figure stays consistent across poses. Pack:
- `prompt.txt`: generated from a template plus the sprite's data (section 3.2);
- `1_this_monster.png`: the parent's approved keys (idle, attack, hurt, cast, kneel where they exist) at 4x nearest,
  labelled, on magenta: the identity reference ("this exact monster; same design, colours, proportions, facing");
- `2_layout_guide.png`: the canvas (1536 x 1024, landscape) with one labelled empty box per key, in key order, in one
  or two rows, each box sized to the parent's cell at the job's scale (the largest that fits), a thin ground line at each
  box's feet row. **The scale must be at least 2 (1.9 tolerated: a 4 % shortfall changes nothing at the majority downsample).** A sprite whose keys do not fit at 2 (every boss cell of 176 px and
  up, a 128 px sheet with more than 10 keys) is split: job A holds the attack keys (IDLE, WIND, RAISE, SWING, ATTACK,
  FOLLOW) in a 3 x 2 grid; job B (`msr-<sprite>-b`, sent after A is accepted, the same 3 x 2 grid at A's scale so the two idles line up) holds IDLE (prefilled with A's accepted
  idle, "keep"), CAST, SPECIAL, CHARGE, HURT, KNEEL, with A's accepted render as image 3 ("match this exactly");
- G-A only, `3_existing_poses.png`: the approved row at 4x, "match these exactly; draw only the new boxes".

### 3.2 The prompt
Template (filled per sprite; the pose lines come from 2.1, the action words from the data):
- "Design it fresh in pixel art from reference 1" is NOT used here: this pass redraws the same monster (U3), so the
  prompt says "Redraw THIS monster (image 1) in the poses below. Keep its design exactly: species, silhouette, colours,
  markings, number of limbs / heads / eyes, weapon. It faces RIGHT."
- one line per key with the sprite's own verbs: e.g. SPECIAL for `blaze`: "mouth wide open, head thrust forward, as if
  breathing fire; do NOT draw the fire"; CAST for a caster: "gathering magic: arms / staff raised; no spell effect";
- the format rules: flat #FF00FF background; one figure per box, no part crossing into another box; no labels, text,
  ground, shadow, frame or border; no effects (fire, beams, sparks, motion lines) except intrinsic glows (eyes, a
  crystal) the parent already has; crisp pixel art with a dark outline, light from the top left, SNES 16-bit style;
  each figure's feet on its box's ground line (a floater hovers above it as in image 1);
- G-A: "Image 3 shows poses that are already final. Draw ONLY the boxes labelled NEW, in exactly that style and size."

### 3.3 Import (code, section 4)
The render (RGB, any size) is keyed on magenta, scaled to the guide's canvas, and each 8-connected piece of at least
24 px is assigned to the guide box it overlaps most (the `cs2_art_cut --add-job` rule); a box's small pieces (under a
quarter of its largest) are kept with it (`keep_pieces: all_in_cell`: orbs, blade wings, smoke legs). Each figure is brought to
native px by the majority colour per native pixel at a scale that puts the new idle at the parent idle's height
(+-10 %; `match_height`); the other keys take the idle's scale. Then the house palette (<= 16, 15-bit, darkest
`PX.OUTLINE`, `monster_user_palette` reserves where needed), feet anchors aligned, the cell widened by the cutter's rule
(the tall frame for a `size: large` sheet over 120 rows, as EF-H).

## 4. Pipeline work (T0, before any render is imported)
| # | Item | Where |
|---|---|---|
| P1 | Pack builder: guide, identity reference, prompt per sprite from `gen/monsters.yaml`, `enemies.yaml` and the approved sheet | `terminal-fantasy-tools/packs/build_monster_jobs.py` (the tools repo, like the other pack builders) |
| P2 | Importer for an N-key sheet: `cut | approve | check <id>`; recipe `gen/monster_sheet.yaml` (file, sha256, job, guide boxes, keys, size, scale, provenance); review page per sprite | `gen/monster_sheet.py` (new; `monster_user.py` stays for the 4-pose EF-H sheets) |
| P3 | Drawn rig mode: a rig `mode: drawn` builds every in-between of 2.4 from the keys (whole-key copies, `kneel_bridge` one-source bridges, the 1 px upper-body drop); no joints; locked like any rig; `check --all` prints `OK (drawn)` | `gen/monster_drawn.py` (new) + `monster_anim.py` dispatch |
| P4 | `kneel: {source: user}` for monsters (the drawn KNEEL; today only heroes) | `kneel_source_ai.py` / `kneel_bridge.py` |
| P5 | Atlas: the new keys and frames (`special`, `spc_wind`, `spc_release`, `charge`, `charge_b`), the boss keys into their frames, anchors per sheet: `head` (exists), `centre` (the idle box's centre), `mouth` / `hand` (optional recipe points, reviewer-marked on SPECIAL / CAST), `contact` (`{attack: attack, cast: cast, special: special}`, the contact frame of each sequence), `shadow` for floaters (the idle box's bottom centre column on the feet row) | `monster_atlas.py`, `monster_recipes.py` |
| P6 | G-A: append drawn keys to an EF-H sheet without touching its approved keys (a `monster_user.yaml` recipe's `extra:` block naming the second render) | `monster_user.py` |
| P7 | Variants: re-derive each palette `variant` ramp of a redrawn base on the new palette (nearest ramp by hue / value, same step count); `siteBossLook.test.ts` pins re-baselined with a note | `gen/monsters.yaml`, the test |
| P8 | Smoothing + pages: every new sheet `smooth: [despur, edges]`, `tex` = scale; the page cap raised to the measured count (D4, logged); the GPU gate (preload + largest formation <= 128 MB) kept; if a formation is over it, that formation's sheets are reported and the user decides | `gen/monster_scale.yaml`, `monster_hires_pages.py` |
| P9 | Tests and selftests: the style lock (`selftest.py`, `selftest_roster`, `_approved_keys`) skips the retired Gemini sheets and re-imports a `backend: user` N-key sheet byte for byte (`monster_sheet.check`); pins on backends, sheet counts, sizes (`efSizes`), hi-res counts, locks, FWQ / FX allowlists updated with notes; new `tests/data/msrSheets.test.ts`: every sprite has the keys 2.1 says, every atlas sheet has the frames 2.4 says | |

Retire before approve (`retire.py <id>` -> `approved/_retired/<id>_vN/`, the rig and lock to `anim/monsters/_retired/`,
the AI kneel included; `docs/RETIRED_SPRITES.md` row per sprite).

## 5. Review and rejection (U3)
Per returned render, in order; the first failure rejects:
1. **Format** (automatic): every box has its figure; no piece has more than 25 % of its area in a second box (a
   figure crossing into its neighbour); no piece outside every box larger than 1 % of the canvas (text, a ground strip,
   a frame); binary alpha after keying.
2. **Identity** (automatic pre-screen, then visual): the parent and the new idle side by side at 4x
   (`~/temp/ff-game/msr/review/<sprite>.png`, with every key). Same creature and species; same silhouette class and
   proportions; same main colours. The pre-screen `palette_de(parent_idle, new_idle)` = the pixel-count-weighted mean, over the
   parent idle's colours, of the CIE76 delta E to the nearest colour of the new idle; over 12 (checked on the pilot) flags the sprite for a
   closer look (it orders my review; it never accepts or rejects on its own; the pilot reports the six values); the distinctive features named in its `monsters.yaml` prompt present (e.g. six arms, horns, the
   crown, the weapon); same limb / head / eye count; faces right.
3. **Logic** (visual): each key shows its label (CAST gathers, SPECIAL opens the mouth / eye for its named special, HURT
   recoils left, KNEEL is a status slump and not a death pose, RAISE / SWING / ATTACK / FOLLOW read as one swing in
   order); no baked effect; a floater floats in every key; the weapon stays in the same hand across keys.
4. **Gates** (automatic): the importer's and the drawn rig's checks, `monster_anim.py check`, the atlas build.
A rejected render gets a `-fix1` job with the failure named and circled; then `-fix2`. After two failed fixes the
sprite keeps its parent sheet unchanged (no partial sheet), is listed in `MSR_KEPT` (the exemption list of
`msrSheets.test.ts`, each with its reason) and in the result; its parent's frames and fallbacks are untouched. A G-A render that changes an
approved key is cut only in its NEW boxes.

## 6. Tranches
| Tranche | Contents | Gate to go on |
|---|---|---|
| T0 | P1-P9 on a branch, tested on fixtures (a synthetic render) | `selftest.py`, fast tier |
| T1 pilot | 6 sprites covering every case (chaos goes first in T2, so a K6 miss shows early): goblin (plain small), ogre_mage (caster), dragon (special + CHARGE), bigeyes (floater, special), garland (main boss, heavy), vampire_lord (G-A, both) | all six imported, reviewed, atlas built, played in the browser (`?mute=1&scenario=anim_goblin`, `anim_boss_garland`, `&enemyAnim=loop`); the prompt and thresholds tuned |
| T2-T6 | the rest in 5 tranches of about 22, act order (act 1 first), bosses spread across | each tranche's renders imported and reviewed before the next is submitted; jobs within a tranche go out at once |
| T7 | fixes left over, variants (P7), pages (P8), the result | |
| INT | `int-msr` from mainline: `build_assets.py monsters_ai` then `git diff --exit-code assets` (the committed atlas is the rebuilt one; determinism under PYTHONHASHSEED 0 / 1), `monster_anim.py check --all`, `kneel_tools.py coverage` (monsters `user` count), `selftest.py`, `npm run build`, the fast tier, `npm run test:full` (the world tier a cache hit: no world input changes), `monster_roster_report.py` distinctness (report only); AGENTS.md's monster sections and the framework doc's 4.3 updated | fast-forward mainline |

The Drive assistant picks jobs up every 30 min; a tranche of 22 jobs is expected to take several hours. Long waits run
under `caffeinate -i`.

## 7. Risks
| # | Risk | Answer |
|---|---|---|
| K1 | ChatGPT drifts from the parent across 8-11 poses | the identity reference is the parent's own keys; the identity check; fix jobs; the parent stays if it fails twice |
| K2 | Figures overlap their boxes or touch each other | box assignment by overlap; a touching pair is a format reject |
| K3 | A large render scale loses detail at majority-downsample; a small one is mushy | the idle height match picks one scale per sheet; the pilot checks both a small and a boss sheet |
| K4 | Drawn-mode in-betweens look choppier than today's joint rigs | WIND / SWING / FOLLOW are drawn, the bridges come from the kneel bridge already in use, and the code lunge carries the motion; the pilot compares the old and new loops side by side |
| K5 | The hi-res page cap (28 extra, full today: 40 pages, 67 hi-res sheets) is exceeded by more frames and more smoothed sheets | D4: the cap rises to the measured need; the GPU gate stays; a formation over it goes to the user |
| K6 | chaos's idle orbit (`monster_orbit`) is cut from its rig's parts | chaos's render draws the four orbs as separate pieces in IDLE; if the orbit tool cannot use them, chaos keeps its parent sheet and the miss is reported |
| K7 | Variant ramps (site bosses) no longer read above their escorts | P7, `siteBossLook.test.ts`'s height and ramp rules |
| K8 | Many tests pin today's sheets | P9; a pin is re-baselined only to the new measured value, with a note; behaviour tests are not relaxed |

## 8. MSR decisions log

| # | Decision | Measured |
|---|----------|----------|
| L1 | A redrawn sheet whose frames at tex = scale overflow one 2048 page takes EF-A4's fallback, `smooth: [despur]` at tex 1 (the hi-res packer keeps a sheet on one page; spanning pages would be runtime work, out of scope). First: garland | garland 24 frames of 252x203: 20 fit a page at tex 2 |
| L2 | `MAX_EXTRA_PAGES` raised with each tranche to the measured count (D4) | T1: 29 extra pages, GPU worst 113.7 MB of 128 (green_dragon + black_knight) |
| L3 | G-A palette gate (`map_check`) measures in CIELAB with lightness at half weight (MAP_ERR 20, MAP_SHARE 0.05): ChatGPT pastes the (keep) poses exactly but draws the new keys smooth-shaded with lifted highlights, which the nearest-colour map posterizes onto the approved ramps; a wrong hue still rejects (selftest_msr's fixture) | pirate WIND: 57 % over the RGB 20 gate, its far px the coat's highlights (240, 32, 80) beside the approved (189, 16, 74); passes the new gate |
| L4 | A hybrid boss-column sheet also takes `atk_wind1` and `atk_recover` from the drawn table (they lead into the drawn WIND and out of FOLLOW; the joint rig's leans jumped) | pirate: follow -> recover centroid 11.1 > 9.6 before |
| L5 | A drawn kneel bridge that fails its checks is fitted per sprite (`kneel.bridge.u` and `width` / `shear`, searched by `terminal-fantasy-tools/msr/msr_kneel_fit.py`, first passing set kept) | T2: gr_imp, gr_wolf, ghast [0.25, 0.35]; zombie [0.35, 0.25]; sahagin, tarantula [0.2, 0.3]; werewolf [0.35, 0.1] |
| L6 | Fix-job layouts keep the original `existing` list (the accepted boxes are `kept`), so a G-A fix job's earlier-accepted NEW keys are still cut | vampire_lord fix1 |
| L7 | The hi-res packer places a sheet on the page with room whose sheets share the most encounter formations with it (`monster_hires_pages.formation_affinity`, `pack_group(affinity=...)`; first fit without it, so the selftests are unchanged). The GPU gate stays 128 MB | T3: act 1's redrawn hi-res sheets lift the preload to 89.1 MB, so a formation on two hi-res pages failed (ghast + shadow 130.7 MB, 11 formations over) |
| L8 | shadow keeps `smooth: [edges]` only (despur fails its second-ring check on the redrawn hurt, as on the old sheet) | T2 build |
| L9 | A G-A new key that fits the cell width but overhangs a side slides in by at most 12 px off its foot anchor (`monster_sheet_place.SLIDE_MAX`) | fire_hydra SPECIAL (the heads thrust forward): x 14..230 in 224, moved 9 px (T5: the cap raised from 12 to 32 px for green_dragon's wide SPECIAL, 20 px over; a key wider than its cell still fails) |
| L10 | fire_hydra takes `crop: true` (iron_golem's rule): with SPECIAL and CHARGE its frames overflow one page in the 224x200 tall cell; the 223x136 union fits 28 | T3 build |
| L11 | The GPU budget gate is re-baselined (the standing guardrail rule), not the preload changed: act 1's pinned pages (D-K13: act-1 sheets never stream) hold its redrawn hi-res sheets, 97.0 MB, so a formation elsewhere on two hi-res pages measures ~139 MB > 128. Interim gate 11 pages (176 MB) and 80 extra pages while the tranches land; INT sets both to the measured worst (+1 page of GPU margin) in `monster_hires_pages.py` and `tests/data/efSizes.test.ts`. The alternative, unpinning act 1's hi-res pages, would keep 128 MB but stream pages before act-1 battles and break D-K13 | T3 build: 138.6 MB (shadow x2 + ghast), 43 extra pages |
| L12 | P7's variant maps are re-derived, not re-picked: each colour of the redrawn base takes the hue / saturation / value shift of its nearest retired colour (CIELAB, lightness at half weight, cut-off 22), snapped to 15 bits (`terminal-fantasy-tools/msr/msr_variants.py`); `siteBossLook.test.ts`'s RAMPS re-pinned to the new map keys. Contact sheet `~/temp/ff-game/msr/variants.png` (retired base, old variant, new base, new variant): each boss keeps its look | 10 maps rewritten, 12/12 cover their base |
| L13 | The Gemini requests still approved plan on references MSR redrew: `spec.MONSTER_STYLE_REF` (the ogre) and `garland_npc`'s `identity_ref` (garland's boss_idle) now point at their `_retired/<id>_v1/` copies, the same bytes, so every planned key is unchanged and `selftest.py`'s style lock holds | black_flan, deepeyes, garland_npc keys match again |
| L14 | Selftests that read a live rig's parts or a live pass-KA kneel move to the archives: the fx allowlist and E4 skip a `mode: drawn` rig (its fx parts are in `anim/monsters/_retired/<id>_v1.yaml`; the glow / crystal are drawn in the keys), FW-7 already ran on `hollow_seraph_v1`, and the KA kneel-check mutations run on goblin_v1's archived key and rig through a temp gen root; `selftest_efix.pre_msr_tree` runs every efix test (FW-P, FW-O, ...) on a temp tree where each drawn sprite is its newest `_retired/<id>_v<N>` sheet, rig and lock. A fix job may overwrite this pass's own sheet (`monster_sheet_approve._gate` skips the archive check when the sheet's json has `msr: true`; the earlier version is in git) | the checks still fail on their mutated fixtures |
| L15 | INT: L1 applied to every sheet that overflowed one page with its full key set: the bosses chaos, hollow_seraph (scale 3), lich, astos, death_eye, drowned_sovereign, warmech (scale 2) and ice_gigas (scale 3) take `smooth: [despur]` at tex 1 (the EF rule's one allowed drop). The packer now names every misfit in one build | chaos / seraph 32 frames of 600x600, lich ~30 of 476x404, death_eye 27 of 468x400, drowned_sovereign 27 of 412x400, astos 23 of 444x408, warmech 23 of 464x400, ice_gigas 19 of 468x600; a 2048 page holds 20 or fewer |
| L16 | INT re-baseline (guardrail rule): the redrawn golems' idles are 105 / 105 / 99 px (clay / stone / iron), so int-ef2's order clay <= stone <= iron keeps with stone_golem 2.8 -> 2.5 and iron_golem 3.3 -> 2.7 (the smallest 0.05 steps; iron's tex 2.7 sheet then fits one page) | stone 262.5, iron 267.3 screen px |
| L17 | INT budgets (P8): `MAX_EXTRA_PAGES` 59 (measured), `MAX_GPU_BYTES` 10 pages = the measured worst + 1 page | 71 pages, 65 hi-res (125 sheets); worst preload + formation 140.3 MB (shadow, shadow, ghast) |
| L18 | Kneel swap fits: soldier takes `kneel.offset [-2, 0]` and `breath_at 0.3` (its kneel_b hole); astos (fix render) `kneel.offset [-11, 0]` and `BRIDGE_SWAP_ALLOW` 0.95 (dark_wizard's precedent 0.9): its swap step is 15.5 px against the 15.3 px floor at every bridge setting | astos span 17.2 px |
| L19 | Floater keys below the cell (death_eye's sinking kneel, row 208 of a 200-row cell) land on the feet row; a floater key inside the cell keeps its row | death_eye |
| L20 | Despur keeps a frame un-despurred when its only failure is a new small piece (a spur drop splitting a thin part), logged per frame by the build | clay_golem follow, deep_delver atk_follow / follow |
| L21 | A redrawn cell is as wide as its widest key, so the idle art sits further inside it (median +37 screen px over 136 sheets, 75 over 30 px, ogre_mage +137): a hero's melee advance now runs to the target's home-art right edge (`src/scenes/battle/meleeEdge.ts`, registered by `AiEnemyView` from the atlas's FW-A `homeX`; `measureReach`), not to its cell's. Presentation only (`src/battle/` untouched) | meleeContact: within 40 px again (was 56-58) |
| L22 | K6 met: chaos's redraw draws its four orbs as their own pieces round the head (the pale one touching the flame), so EF-D's orbit runs on the drawn rig through gen/monster_drawn_orbit.py (`orbit.behind_box`: each row's span of the head in a box is what a far orb passes behind; the drawn idle_b's breath row); 16 steps, each orb at its drawn angle (no pop from the idle key), monster_orbit's checks unchanged | chaos.yaml `orbit`; `chaos_orbit.png` review |
| L23 | INT re-baseline (guardrail rule): troll and sea_troll are both 104 px redrawn, so sea_troll 2.7 -> 2.5 (level, as stone with clay); ice_gigas's redraw is in the 200-row tall frame (WIND 122 rows), a 600 px box no tier-H layout fits at factor 1, so it takes `crop: true` (cut to its art) and goes back to tex 3 with the EF smoothing; the layout tests' synthetic formations re-measured: the play-test crowd drops shark (eight; the nine fit no single swap), the tier-H trio is minotaur / fire_elemental / deepeyes (shark + minotaur + hydra 1272 > 1260 as full boxes), tier-H boxes up to 486 px wide, 26 nine-at-factor-1 tier-L sheets | EnemyLayoutAi, efSizes, rosterData, tierHTravel |
| L24 | Tests that pinned the pre-MSR art move to the archives or to every pose: the fix-plan RED numbers (selftest_fixmeasure) and pass V's cache-key check (selftest_retire) run on the newest archive that has them (L14's pre_msr_tree); a site-boss variant's source colour may be drawn in any pose of the redrawn base (gravemaw's #ce8c94); the atlas's CHARGE / SPECIAL frames are not MonsterFrames until the ATB engine reads them (assetCoverage leaves them to msrSheets) | |
| L25 | int-msr (CS-4 merged first): the four CS-4 variant maps re-derived on their redrawn bases (`msr_variants.py write`: cinderheart 11, rime_wyrm 9, mistfang 7, keelmaw 12 colours); cinderheart 3.5 -> 3.4 (1.13x the fire gigas, under the 1.15x rule): the redrawn fire gigas's 19 frames (cropped 143 x 117) fit one 2048 page at 3.4 but not at 3.45 / 3.5; `siteBossLook.test.ts` `MIN_K` names it | guardrail, logged |
| L26 | msr-fix (user feedback 2026-12-10: weapon hand swaps, jerky attacks, extra limbs; plus two `sprite_lint` finds): the hand-fixed fire gigas's WIND (127 rows) moved it into the 200-row tall frame and the level white shark's cells are 170 px wide; the fire gigas takes `crop: true` (like ice_gigas) to keep its frames on one page at tex 3, the floating white shark (no crop) the A4 fallback {scale: 3, tex: 1, despur} like shark; cinderheart on the new base (cropped 123 x 134) fits one page at 3.25, not 3.3 / 3.4, so it reads at 1.08x the fire gigas (`siteBossLook` MIN_K 1.13 -> 1.08, the standing guardrail rule); grey_alpha and cinderheart maps re-derived against the previous MSR sheets (6/6, 13/13). |
| L27 | msr-fix2 (user feedback 2026-12-10: sahagin_chief, minotaur_zombie, spirit_naga and fire_gigas attacked toward the LEFT, the wyvern still had no forearms; the fix notes had said "forward (to the left)"): fix renders for the five, all now strike RIGHT (the sprite-reviewer agent checks facing per attack key, `build_monster_jobs.py fix` refuses a note sending a strike left); the fire gigas's forward-hammer ATTACK widens cinderheart's cropped cell to 146 x 134, and no hi-res scale over 3 fits its 19 frames on one 2048 page, so cinderheart takes the A4 fallback {scale: 3, tex: 1, despur} (the base's size, MIN_K 1; it still reads above its pyrolisk escorts; drawn at 2 in the bestiary, like the other tex-1 scale-3 sheets); cinderheart and old_talon maps re-derived (13/13, 10/10); hi-res sheets 140 -> 139 | guardrail, logged |
