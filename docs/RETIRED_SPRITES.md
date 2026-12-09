# Retired sprites

No replaced sprite is thrown away (user, 2026-11-16; `docs/REDESIGN_PLAN.md` 5). Before the first paid request for a
redesigned id, the generator archives its current assets with `assets-src/gen/retire.py <id>` and commits them:

| What | Archive (committed) |
|---|---|
| approved sheets + json | `assets-src/gen/approved/_retired/<id>_vN/*` (byte copies) |
| rig + lock | `assets-src/gen/anim/monsters/_retired/<id>_vN.yaml`, `.lock.json` |
| monsters.yaml entry | `assets-src/gen/retired/monsters_vN.yaml` (verbatim, `id` kept, plus `retired_as: <id>_vN`; not read by the generator) |
| cache keys / raws | the archived json's `cache_key`; `cache/<key>.png` and `.json` are git-tracked (`selftest_retire.py` checks it) |

The archive is never built or checked: every build and gate globs one level deep (`approved/<id>/...`,
`anim/monsters/<id>.*`), and `selftest_retire.py` fails on any recursive glob over those trees.

**Commands** (the generator runs them, in the main checkout):
- `retire.py <id> [--as <id>_vN]`: archive (default `_v1`; a later redesign of the same id uses `_v2`; the boss
  fallback archives the new poses as `<id>_v2_partial`). Idempotent; refuses if a target exists with different bytes.
  Prints this index's row.
- `retire.py --move-rig <id>`: removes the live rig and lock, in the commit that approves the id's first new sheet.
- `retire.py --prune <id> boss_attack boss_cast boss_hurt boss_attack_raise`: removes the old poses, in the commit that
  approves a boss's new `boss_idle`. Both refuse unless byte-identical archive copies exist.
- `approve.py` refuses to overwrite `approved/<id>/monster_*.png` / `boss_*.png` unless a byte-identical copy is archived.
- Colossus forms (`docs/CHAOS_FORMS_PLAN.md` 5.5): `retire.py --colossus <form> [--as <form>_vN]` archives
  `approved/chaos_forms/<form>/*` (master, `meta.json`, variants), `gen/colossus/<form>.yaml` + `.lock.json` and the
  cache files of `meta.json`'s `cache_keys` into `approved/_retired/<form>_vN/` (form ids carry the `chaos_` prefix,
  e.g. `chaos_horizon_v1`); `colossus.py approve` refuses to overwrite a master without a byte-identical archive copy.
  No rows are planned (F1 is kept).

**Reviving a retired sprite as a new enemy:** `python3 -I assets-src/gen/retire.py --revive <id>_vN --as <new_id>`
copies the archive to `approved/<new_id>/` (json `character: <new_id>`, `revived_from: <id>_vN`, `cache_key` kept as
provenance and checked against the committed cache file), the rig (`sprite: <new_id>`) and lock to
`anim/monsters/<new_id>.*`, and the entry to `monsters.yaml` (`id: <new_id>`, `revived_from`). It refuses an id that
already exists. Then: add `<new_id>` to a group in `gen/monster_pages.py`, add the enemy to `assets/data/enemies.yaml`
and the bestiary data, and run `monster_anim.py check <new_id>` (OK with the archived lock) and the `monsters_ai` build.

## Index

One row per retired sprite (the generator adds each row, from the line `retire.py` prints).

| Retired id | Original id | Sheets | Cache keys (R-rows) | Reason | Rig / lock | Revive |
|---|---|---|---|---|---|---|
| `crazy_horse_v1` | `crazy_horse` | monster_large | monster_large `39b9a7e6c503037dd8dbe059` (R82) | pass V redesign (REDESIGN_PLAN 3: an otherworldly horse, distinct from `nightmare`; the piebald wild horse is replaced) | rig + lock (locked) | `retire.py --revive crazy_horse_v1 --as <new_id>` |
| `piscodemon_v1` | `piscodemon` | monster_small | monster_small `a6f48aea1aa31985939c381c` (R60) | pass V redesign (REDESIGN_PLAN 3: a squat young deep-sea psychic horror; the anglerfish demon is replaced) | rig + lock (locked) | `retire.py --revive piscodemon_v1 --as <new_id>` |
| `black_knight_v1` | `black_knight` | monster_small | monster_small `091ec6a36700c923e32b1d8c` (R246) | pass V redesign (REDESIGN_PLAN 3: a terrifying horned knight in jagged plate; the plain, very dark knight is replaced) | rig + lock (locked, T-K) | `retire.py --revive black_knight_v1 --as <new_id>` |
| `guardian_v1` | `guardian` | monster_large | monster_large `0683f05fb008f4c9a7c686a8` (R253, best of 3) | pass V redesign (REDESIGN_PLAN 3: a four-legged hunter-killer war machine; the bronze hound sentinel is replaced) | rig + lock (locked) | `retire.py --revive guardian_v1 --as <new_id>` |
| `vampire_v1` | `vampire` | monster_small | monster_small `fdcaf07fd5789e2d402f4f7d` (act 1, `docs/ACT1_LOG.md`) | pass V redraw (REDESIGN_PLAN 3: the same young noble vampire, clean shapes; the act-1 sheet was pixelated and noisy) | rig + lock (locked; `slash` fx) | `retire.py --revive vampire_v1 --as <new_id>` |
| `hollow_seraph_v1` | `hollow_seraph` | boss_idle, boss_attack, boss_cast, boss_hurt, boss_attack_raise | boss_idle `d0a454c671a5aa6d6415d916` (R25); boss_attack `0cede2c0d74f95ac6c94bb20` (R28); boss_cast `b1755fc7de941893455877e5` (R29/R32); boss_hurt `ae3a5b995c782c9115f90312` (R37); boss_attack_raise `d6093d88bccd3a2763233363` (R38/R41, unused by the rig, FW-R) | pass V redesign (REDESIGN_PLAN 4.1: a steampunk angel of separate hovering plates with four blade-of-light wings; the white-and-gold six-feathered-wing seraph is replaced) | rig + lock (locked; `halo` fx, `raise: false`) | `retire.py --revive hollow_seraph_v1 --as <new_id>` |
| `chaos_v1` | `chaos` | boss_idle, boss_attack, boss_cast, boss_hurt, boss_attack_raise | boss_idle `fb4bd02e837ce1d90e7822d5` (R55); boss_attack `a53174205b082f2dd9915dd2` (R58/R59); boss_cast `d1d7f2cf7f40881cd74bd566` (R67); boss_hurt `b7905062c7067cc80e157701` (R68); boss_attack_raise `4231dfbf8167a1d0e608b9a8` (R70) | pass V redesign (REDESIGN_PLAN 4.2: a robed two-armed overlord with a flame crown and four orbs; the four-armed obsidian titan with shadow-flame wings is replaced) | rig + lock (locked; heavy raise set) | `retire.py --revive chaos_v1 --as <new_id>` |
| `dragon_v1` | `dragon` | monster_large | monster_large `4647a60ad314a1ce2f3b375b` (act 1, `docs/ACT1_LOG.md`) | pass V redesign (orchestrator ruling 2026-11-16: the low, wide red dragon (idle 55 px) cannot read as a size step at the rescale factor 3; redrawn tall and upright) | rig + lock (locked) | `retire.py --revive dragon_v1 --as <new_id>` |
| `crazy_horse_v2` | `crazy_horse` | monster_large | monster_large `8bc875977bdf6a8fbe2280ad` (R290) | V8 regeneration (REDESIGN_FIX_PLAN F1, P1-1: the pass-V ash-grey horse reads as an ordinary grey horse in idle and attack; dim olive cracks, a 2 px eye, no non-equine feature) | rig + lock (locked, V5) | `retire.py --revive crazy_horse_v2 --as <new_id>` |
| `cosmic_beast_v1` | (none: experiment) | single pose (idle-like), not a sheet | Stability AI Stable Image Core on Bedrock us-west-2, seed 4242, 21:9; not in the Gemini ledger (see `meta.json`, `prompt.md`) | kept by the user (2026-11-16) for a future monster: the best render of the chaos Stability experiment, a navy armoured horned beast with orange horns, spines and a spiked tail; raw, background-removed, and pixelized scale-2 / scale-3 sprites | none (not rigged) | needs multi-pose art (attack / hurt) before it can become an enemy; then approve under a new id and rig |
| `piscodemon_v2` | `piscodemon` | monster_small | monster_small `0d4cd6b25d7cad960dbab2b9` (R291) | V8 regeneration (REDESIGN_FIX_PLAN F2, P2-1: not terrifying; the yellow eyes cut to a round pale cream eye that reads sad, a soft low-contrast teal ramp) | rig + lock (locked, V5) | `retire.py --revive piscodemon_v2 --as <new_id>` |
| `hollow_seraph_v2` | `hollow_seraph` | boss_idle, boss_attack, boss_cast, boss_hurt | boss_idle `ea9c18f6205f82d369da51b5` (R309, approved as the R313 re-cut); boss_attack `9930651761e987e3df821a78` (R316); boss_cast `386f2a6c443b7316de22b370` (R318); boss_hurt `af6d027191f2ed6c5f40fe54` (R319) | V8 regeneration (REDESIGN_FIX_PLAN F4, P2-3, user D-U1 = b: the blade wings read as cream swords with hilts and cross-guards, the solid plates do not read hollow) | rig + lock (locked, V5; `halo` fx, `raise: false`) | `retire.py --revive hollow_seraph_v2 --as <new_id>` |
| `chaos_horizon_v1` | `chaos_horizon` (colossus F3) | master.png (900x362 pixel master), glow.png, variant_crack{,_glow,_mask}.png | structure `d95ade61d71a34a63f132b44` (C4), search_replace `1411f3b8f9ac434f8e17c2d6` (C6), remove_bg `2a8b813b7505e5aadf6cfef1` (C7); ROSTER_LOG Pass C - C3 | user ruling D-U10 (2026-11-16): colossus forms are full-resolution painted art; the pixel master (halved, 17 colours, 3x nearest, halo stripped) was rejected as overly pixelated (CHAOS_FORMS_PLAN 18.0) | none (no layer yaml was written) | `retire.py --revive chaos_horizon_v1 --as <id>` |
| `chaos_orrery_v1` | `chaos_orrery` (colossus F2) | master.png (440x300 pixel master) | structure `6ec8982726b6f02c0ba81070` / `29e22d7952891fa1359044d1` (C12/C13), remove_bg `b2cff3e92335d8e1960ca49d` (C16); ROSTER_LOG Pass C - C3 | user ruling D-U10 (2026-11-16): re-made at full resolution from its own full-res finish (CHAOS_FORMS_PLAN 18.2) | none | `retire.py --revive chaos_orrery_v1 --as <id>` |
| `chaos_horizon_v2` | `chaos_horizon` (colossus F3, painted) | master.png (2700x1080 painted body), glow.png, sky_base.png, core_crack.png (the first crack patch, canvas rows ~686-1000) | conservative upscale `506909aa09af9788357c7db5` (C20), inpaint `3f10084baf950ef269124a66` (C23); ROSTER_LOG Pass C - C3' | not a rejection: archived so the crack patch could move up into the visible chest band at F3's lowered rest (-527, -60) (D-U11; the approve gate needs a byte-identical archive); master, glow and sky_base unchanged | none | `retire.py --revive chaos_horizon_v2 --as <id>` |
| `chaos_orrery_v2` | `chaos_orrery` (colossus F2, painted) | master.png (1320x900 painted body with the four orbs baked in), glow.png (crown and orb halos), sky_base.png, the layer yaml and lock | structure `6ec8982726b6f02c0ba81070` / `29e22d7952891fa1359044d1`, remove_bg `b2cff3e92335d8e1960ca49d` (as v1); ROSTER_LOG Pass C - C3' | not a rejection: pass EF-E (ENEMY_FEEDBACK_PLAN) cut the orbs into their own layers so they travel along the rings; the new master is this one with the orb spots filled offline (`gen/colossus/chaos_orrery_orbs.py`, which reads this archive), and the far ring segments moved to `ring_back.png` | layer yaml + lock (2 layers: body, glow) | `retire.py --revive chaos_orrery_v2 --as <id>` |
| `crazy_horse_v3` | `crazy_horse` | kneel, monster_large | kneel `51e2f81ad52cfc4d793ccc8c` (KA-G); monster_large `c27aaedec151d608f5e3c33f` (R321) | EF-F Bedrock regeneration (ENEMY_FEEDBACK_PLAN F2: a living, enraged war horse on a rampage, not undead) | rig + lock (locked) | `retire.py --revive crazy_horse_v3 --as <new_id>` |
| `vampire_v2` | `vampire` | kneel, monster_small | kneel `0765b9fc87ec536ea46c3f90` (KA-G); monster_small `4482e264b1a1fbf8bcca14f6` (R296) | EF-F Bedrock regeneration (F2: a menacing young noble predator, not a cartoon) | rig + lock (locked) | `retire.py --revive vampire_v2 --as <new_id>` |
| `pirate_v1` | `pirate` | kneel, monster_small | kneel `aed52e52f62bb5e38524d909` (KA-G); monster_small `ea81887945373ac737407af2` (act 1) | EF-F Bedrock regeneration (F2: a menacing, realistic cutthroat, not a cartoon) | rig + lock (locked) | `retire.py --revive pirate_v1 --as <new_id>` |
| `dark_wizard_v1` | `dark_wizard` | kneel, monster_small | kneel `68743c294ff2c6ccaf77c2dd` (KA-G); monster_small `ed5254393b148a20d45c35ab` (R-roster) | EF-F Bedrock regeneration (F2: a sinister dark sorcerer, darker than the star-robed wizard) | rig + lock (locked) | `retire.py --revive dark_wizard_v1 --as <new_id>` |
| `fire_hydra_v1` | `fire_hydra` | kneel, monster_large | kneel (KA-G); monster_large `215d55f41092411f3f7f2bc8` (R181) | EF-H user-rendered sheet (tall frame, EF-H amendment A) | rig + lock (locked) | `retire.py --revive fire_hydra_v1 --as <new_id>` |
| `fire_lizard_v1` | `fire_lizard` | kneel, monster_large | kneel (KA-G); monster_large `73c1afc6cef7122a2712a7e2` | EF-H user-rendered sheet | rig + lock (locked) | `retire.py --revive fire_lizard_v1 --as <new_id>` |
| `black_knight_v2` | `black_knight` | kneel, monster_small | kneel (KA-G); monster_small `8b9bd381fc5e4851cfef270d` (pass V, V8 paint) | EF-H user-rendered sheet (now large) | rig + lock (locked) | `retire.py --revive black_knight_v2 --as <new_id>` |
| `chimera_v1` | `chimera` | kneel, monster_large | kneel (KA-G); monster_large `4d9375967aedd0303d70b172` | EF-H batch 3 user-rendered sheet (tall frame; three heads in every pose) | rig + lock (locked) | `retire.py --revive chimera_v1 --as <new_id>` |
| `buccaneer_v1` | `buccaneer` | kneel, monster_small | kneel (KA-G); monster_small `d6786b4946f2aefc5c4c13d7` | EF-H batch 3 user-rendered sheet (now large) | rig + lock (locked) | `retire.py --revive buccaneer_v1 --as <new_id>` |
| `blue_dragon_v1` | `blue_dragon` | kneel, monster_large | kneel (KA-G); monster_large `6eb6d4a73051d6cc8014be80` | EF-H batch 3 user-rendered sheet (tall frame) | rig + lock (locked) | `retire.py --revive blue_dragon_v1 --as <new_id>` |
| `dark_fighter_v1` | `dark_fighter` | kneel, monster_small | kneel (KA-G); monster_small `5ca85b3b11f2ce1e0df53640` | EF-H batch 3 user-rendered sheet (now large; eyes in the hood) | rig + lock (locked) | `retire.py --revive dark_fighter_v1 --as <new_id>` |
| `death_knight_v1` | `death_knight` | kneel, monster_small | kneel (KA-G); monster_small `c09afba6ef72619519085f3a` | EF-H batch 3 user-rendered sheet (now large, >= black_knight) | rig + lock (locked) | `retire.py --revive death_knight_v1 --as <new_id>` |
| `dragon_zombie_v1` | `dragon_zombie` | kneel, monster_large | kneel (KA-G); monster_large `6fe52702189d5abbb56bdd8f` | EF-H batch 3 user-rendered sheet (tall frame; bone-white ribs, skull, spine) | rig + lock (locked) | `retire.py --revive dragon_zombie_v1 --as <new_id>` |
| `medusa_v1` | `medusa` | kneel, monster_small | kneel (KA-G); monster_small `5a1d7035949d34af3c24a2b6` | EF-H batch 3 user-rendered sheet (now large) | rig + lock (locked) | `retire.py --revive medusa_v1 --as <new_id>` |
| `earth_medusa_v1` | `earth_medusa` | kneel, monster_small | kneel (KA-G); monster_small `21101bd2d66071596820c601` | EF-H batch 3 user-rendered sheet (now large, = medusa) | rig + lock (locked) | `retire.py --revive earth_medusa_v1 --as <new_id>` |
| `green_dragon_v1` | `green_dragon` | kneel, monster_large | kneel (KA-G); monster_large `39190bdb6b7c7b25b24d3d9e` | EF-H batch 3 user-rendered sheet (tall frame; no throat sacs, user ruling) | rig + lock (locked) | `retire.py --revive green_dragon_v1 --as <new_id>` |
| `evil_eye_v1` | `evil_eye` | kneel, monster_large | kneel (KA-G); monster_large `af20279b977795c051dbbc3c` | EF-H batch 3 user-rendered sheet (tall frame, floating, EF-H amendment B) | rig + lock (locked) | `retire.py --revive evil_eye_v1 --as <new_id>` |
| `white_dragon_v1` | `white_dragon` | kneel, monster_large | kneel (KA-G); monster_large `44754177e3609b50217452a9` | EF-H batch 3 user-rendered sheet (tall frame) | rig + lock (locked) | `retire.py --revive white_dragon_v1 --as <new_id>` |
| `king_mummy_v1` | `king_mummy` | kneel, monster_small | kneel (KA-G); monster_small `a55e4222381279b7b6e1f8dd` | EF-H batch 3 user-rendered sheet (now large, >= mummy) | rig + lock (locked) | `retire.py --revive king_mummy_v1 --as <new_id>` |
| `rakshasa_v1` | `rakshasa` | kneel, monster_small | kneel (KA-G); monster_small `8de7f96680fb0abe95811486` | EF-H batch 3 user-rendered sheet (now large) | rig + lock (locked) | `retire.py --revive rakshasa_v1 --as <new_id>` |
| `vampire_lord_v1` | `vampire_lord` | kneel, monster_small | kneel `83c42daaa1610a4c6d3dd50e` (KA-G); monster_small `6d8bdaf542eb3bac2e3d0915` (R-roster) | EF-F Bedrock regeneration (F2: a menacing ancient vampire lord, older and grander than the vampire) | rig + lock (locked) | `retire.py --revive vampire_lord_v1 --as <new_id>` |

## Replacements (pass V, integrated at V6)

Every retired id above has its replacement approved, rigged and locked under the same id (`ROSTER_LOG.md` "Pass V");
the archive copies are untouched and never built.

| Retired id | Replacement (approved R-rows) | Rig | Display |
|---|---|---|---|
| `crazy_horse_v1` | an ash-grey otherworldly horse, bone spines, yellow-green cracks (R290) | locked (V5) | scale 2, `large` |
| `piscodemon_v1` | a hunched octopus-headed deep-sea horror, six face tentacles (R291) | locked (V5) | scale 2, small |
| `black_knight_v1` | a horned knight in jagged black plate, red visor, greatsword (R293) | locked (V5) | scale 2, small |
| `guardian_v1` | a four-legged gunmetal war machine, three red eyes, scythe arms (R295) | locked (V5) | scale 2, `large` |
| `vampire_v1` | the young noble vampire redrawn clean, red-lined cape (R296; act-1 page 0) | locked (V5), no fx part | scale 2, small |
| `hollow_seraph_v1` | hovering black-steel and brass plates, clockwork heart, gear halo, four blade wings (idle R313 = R309 re-cut, attack R316, cast R318, hurt R319; no raise, D-V9) | locked (V5), `halo` fx | scale 2, `boss` |
| `chaos_v1` | a two-armed overlord in a star-flecked void robe, flame-crown head, four Fiend orbs (idle R299, attack R300, cast R302, hurt R304, raise R306) | locked (V5) | scale 3, `boss` (D-V6 = C2) |
| `dragon_v1` | the red dragon redrawn tall and upright (R320 = R312 re-cut with `fit: headroom`) | locked (V5) | scale 3, `huge` |

## Replacements (V8 fix round, integrated at W4)

`docs/REDESIGN_FIX_PLAN.md`; the `_v2` archives above hold the pass-V looks they replace, untouched and never built.

| Retired id | Replacement (approved R-rows) | Rig | Display |
|---|---|---|---|
| `crazy_horse_v2` | an otherworldly beast with a bare horse-skull head, ribs through the ash-grey hide, bone spines, bright yellow-green cracks in every pose, smoke-column legs (R321) | locked (V8 W3, ae5a0c1) | scale 2, `large` |
| `piscodemon_v2` | the squat octopus-headed horror in dark sea green, two narrow slanted yellow-orange eyes under a heavy brow (R323) | locked (V8 W3, ff9fab6) | scale 2, small |
| `hollow_seraph_v2` | floating empty brass armour, four hilt-less blade wings of cold light, gear halo and heart (idle R324, attack R326, cast R331 = R328 re-cut with `match_height: idle`; hurt derived from the idle, `hurt_from: idle`, orchestrator ruling b) | locked (V8 W3, ab909d9), `halo` fx, `raise: false` | scale 2, `boss` |

black_knight was not regenerated (the F3 keyframe paint passed IR; no `black_knight_v2`), and chaos keeps its pass-V
art (F5 is the rig's `raise: false`; no archive).

## Kneel archives (pass KA)

`retire_kneel.py` (docs/KNEEL_AI_PLAN.md 5); never built or checked.

| Archive | Id | Content |
|---|---|---|
| `goblin_kneel_v1` | `goblin` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `wolf_kneel_v1` | `wolf` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `blue_dragon_kneel_v1` | `blue_dragon` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `garland_kneel_v1` | `garland` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `warrior_kneel_v1` | `warrior` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `white_mage_kneel_v1` | `white_mage` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `mummy_kneel_v1` | `mummy` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `pirate_kneel_v1` | `pirate` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `piscodemon_kneel_v1` | `piscodemon` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `rakshasa_kneel_v1` | `rakshasa` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `sahagin_kneel_v1` | `sahagin` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `sahagin_chief_kneel_v1` | `sahagin_chief` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `sahagin_prince_kneel_v1` | `sahagin_prince` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `skeleton_kneel_v1` | `skeleton` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `vampire_kneel_v1` | `vampire` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `vampire_lord_kneel_v1` | `vampire_lord` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `weretiger_kneel_v1` | `weretiger` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `werewolf_kneel_v1` | `werewolf` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `wight_kneel_v1` | `wight` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `zombie_kneel_v1` | `zombie` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `minotaur_kneel_v1` | `minotaur` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `minotaur_zombie_kneel_v1` | `minotaur_zombie` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `ogre_kneel_v1` | `ogre` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `ogre_chief_kneel_v1` | `ogre_chief` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `ogre_mage_kneel_v1` | `ogre_mage` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `sea_troll_kneel_v1` | `sea_troll` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `stone_golem_kneel_v1` | `stone_golem` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `troll_kneel_v1` | `troll` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `iron_golem_kneel_v1` | `iron_golem` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `soldier_kneel_v1` | `soldier` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `warmech_kneel_v1` | `warmech` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `green_dragon_kneel_v1` | `green_dragon` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `hydra_kneel_v1` | `hydra` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `knight_kneel_v1` | `knight` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `thief_kneel_v1` | `thief` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `ninja_kneel_v1` | `ninja` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `monk_kneel_v1` | `monk` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `master_kneel_v1` | `master` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `red_mage_kneel_v1` | `red_mage` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `black_mage_kneel_v1` | `black_mage` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `black_wizard_kneel_v1` | `black_wizard` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `red_wizard_kneel_v1` | `red_wizard` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |
| `white_wizard_kneel_v1` | `white_wizard` | derived kneel (kneel, kneel_b, kneel_in1, kneel_in2), rig + lock |

## Town props (passes TDR, TDN)

| Archive | Replaced in | What | Why |
|---|---|---|---|
| `assets-src/gen/approved/_retired/props_td_v1/` | `approved/town/props_td.{png,json}` | the TD sheet before TDR (byte copies) and `native/<id>.png` of the five old picks: `onr_buoys`, `onr_netpile`, `gai_ropecoil`, `gai_vane`, `onr_shrine`; their render tags and cut in `gen/town_dress_spec.py` `RETIRED` | user playtest ruling 2026-12-04: each did not read at game scale (lamp post, dark blob, bare post, pole, too small) |
| `assets-src/gen/approved/_retired/props_td_v2/` | `approved/town/props_td.{png,json}` | the TD sheet before TDN (byte copies) and `native/onr_netpile.png`, TDR's net heap (`onr_netpile_5` #2); its tag and cut in `gen/town_dress_spec.py` `RETIRED_V2` | user ruling 2026-12-04: "still kind of looks like a disaster"; replaced by `onr_netframe`, a net hung on a frame (docs/TOWN_DRESS_PLAN.md 7) |
| `assets-src/gen/approved/_retired/props_td_v3/` | `approved/town/props_td.{png,json}` | the whole Bedrock TD sheet before TDU (byte copies: 31 Stable Image Ultra props of Onrac and Gaia, the TDN net frame included) and `native/<id>.png` of every prop; their renders, tags and cuts stay in `gen/cache` and `gen/town_dress_spec.py` `SPEC` | user ruling 2026-12-06: the user's own ChatGPT renders "better match the theme of a 16-bit RPG"; replaced by `gen/user_art/props_td/` (docs/TOWN_DRESS_PLAN.md 8) |
| `assets-src/gen/approved/_retired/landmarks_lm_v1/`, `landmarks_lm4_v1/`, `landmarks_lm5_v1/` | `approved/overworld/landmarks_lm{,4,5}.{png,json}` | the three Bedrock landmark sheets before OWA (byte copies: the 30 Stability Ultra icons of passes LM / LM2 / LM4 / LM5: landmarks, town icons, boats) and `native/<id>.png` of every icon; their renders, tags and cuts stay in `gen/cache` and `gen/landmark_cut.py` `SPEC` / `SPEC4` / `SPEC5` | user ruling 2026-12-06: "any overworld sprite previously generated by bedrock" redone in the ChatGPT pipeline (the windmill and the Western Keep first); replaced by `gen/user_art/landmarks/` |
| `assets-src/gen/approved/_retired/theme_<town>_v1/` (10 towns) and `theme_setpieces_v1_native/` | `approved/town/theme_<town>.{png,json}` | the ten Bedrock town-theme sheets before SPU (byte copies: house modules, inns, materials and set pieces) and `<piece>.png` of the 40 replaced set pieces; their renders and cuts stay in `gen/cache` and `gen/town_theme_spec.py` | user ruling 2026-12-06: the Bedrock set pieces redone in the ChatGPT pipeline (group 1); replaced by `gen/user_art/setpieces/`. The house modules, inns and materials on those sheets are unchanged |
| `assets-src/gen/approved/_retired/props_ar_v1/` | `approved/dungeon/props_ar.{png,json}` | the Bedrock dungeon-prop sheet before DPU (byte copies: the 51 Stability Ultra props of passes AR / AR-P2 / CD, their flame masks) and `native/<id>.png` of every prop; their renders, tags and cuts stay in `gen/cache` and `gen/prop_spec.py` | user ruling 2026-12-07: the dungeon props redone in the ChatGPT pipeline; replaced by `gen/user_art/dungeon/` |
| `assets-src/gen/approved/_retired/<id>_v1/` for the 26 NPCs (bahamut, dr_unne, the six dragon-kin, the eight dwarves, fairy, luf_citizen_f / _m, luf_senator, mermaid, robot_ancient, robot_sentry, sage_earth / _flame / _star) | `approved/<id>/field.{png,json}` | the Bedrock NPC field sheets before NPU (byte copies; `npc_field_cut.py --check` rebuilds them there) | user ruling 2026-12-07: redrawn in ChatGPT two per image (packs `~/temp/ff-game/npc_packs/`); their side rows faced right, so those NPCs walked backwards sideways; the new sheets face left |
| `assets-src/gen/approved/_retired/airship_v1/` | `approved/vehicles/airship{,_back,_back_turn,_front_turn,_front}.{png,json}` | the Bedrock airship before ASU: LM2's side frame b_7 and AR's four style-transfer views (byte copies; `vehicle_view_cut.py --check` rebuilds the views there) | user ruling 2026-12-07: the airship redrawn in ChatGPT, all five frames in one render (pack `~/temp/ff-game/airship_pack/`, through the Drive exchange); replaced by `gen/user_art/airship_views/` |
| `assets-src/gen/approved/_retired/theme_{cornelia,lufenia,pravoka}_v2/` | `approved/town/theme_<town>.{png,json}` | the three theme sheets before BDU (byte copies, with SPU's set pieces) | user ruling 2026-12-08: the eight buildings with doors (Cornelia's hall, Lufenia's four villas, Pravoka's two houses and the pirates' den) redesigned in ChatGPT (the "design fresh" v2 renders through the Drive exchange); replaced by `gen/user_art/setpieces/bldg-*-v2.png` |
| `assets-src/gen/approved/_retired/theme_pravoka_v3/` | `approved/town/theme_pravoka.{png,json}` | Pravoka's theme sheet before PVU (a byte copy, with BDU's buildings and the Bedrock inn) | user ruling 2026-12-08: every Pravoka house a bespoke building (12 houses and shops, four per Drive job, plus the inn); replaced by `gen/user_art/setpieces/pravoka-houses-{a,b,c}.png` and `pravoka-inn.png` |
| `assets-src/gen/approved/_retired/theme_cornelia_v3/` | `approved/town/theme_cornelia.{png,json}` | Cornelia's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Cornelia house a bespoke building (15 houses and shops plus the inn); replaced by `gen/user_art/setpieces/cornelia-houses-{a,b,c,d}.png` |
| `assets-src/gen/approved/_retired/theme_elfheim_v2/` | `approved/town/theme_elfheim.{png,json}` | Elfheim's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Elfheim house a bespoke building (11 houses and shops plus the inn); replaced by `gen/user_art/setpieces/elfheim-houses-{a,b,c}.png` |
| `assets-src/gen/approved/_retired/theme_melmond_v2/` | `approved/town/theme_melmond.{png,json}` | Melmond's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Melmond house a bespoke building (11 houses and shops (the boarded farmstead too) plus the inn); replaced by `gen/user_art/setpieces/melmond-houses-{a,b,c}` and `melmond-boarded.png` |
| `assets-src/gen/approved/_retired/theme_crescent_v2/` | `approved/town/theme_crescent.{png,json}` | Crescent's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Crescent house a bespoke building (17 houses and shops (the two boathouses too) plus the inn); replaced by `gen/user_art/setpieces/crescent-houses-{a,b,c,d,e}.png` |
| `assets-src/gen/approved/_retired/theme_onrac_v2/` | `approved/town/theme_onrac.{png,json}` | Onrac's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Onrac house a bespoke building (13 houses and shops plus the inn); replaced by `gen/user_art/setpieces/onrac-houses-{a,b,c,d}.png` |
| `assets-src/gen/approved/_retired/theme_gaia_v2/` | `approved/town/theme_gaia.{png,json}` | Gaia's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Gaia house a bespoke building (11 houses and shops, the shut wind-reader's house, plus the inn); replaced by `gen/user_art/setpieces/gaia-houses-{a,b,c}` and `gaia-shuttered.png` |
| `assets-src/gen/approved/_retired/theme_lufenia_v3/` | `approved/town/theme_lufenia.{png,json}` | Lufenia's theme sheet before town-houses (a byte copy) | user ruling 2026-12-08: every Lufenia house a bespoke building (the elder's house, the archive, the terrace house, the four row houses and the inn (its six villa prefabs were BDU's)); replaced by `gen/user_art/setpieces/lufenia-houses-{a,b}.png` |
| `assets-src/gen/approved/_retired/cs2_sites_v1/` | `approved/town/cs2_sites.{png,json}` | the CS-2 site sheet before beacon-2x3 (byte copies) and `native/beacon_tower.png`, `native/beacon_tower_lit.png`: the CS art import's 1x2 beacon tower OFF / ON (sheet `r2_icons` boxes 1, 2, job `cs-art-icons`) | user playtest ruling 2026-12-08: far too small on the world map; redrawn at 2x3, the lighthouse's footprint (sheet `r3_beacon`, job `cs-art-beacon-2x3`) |
