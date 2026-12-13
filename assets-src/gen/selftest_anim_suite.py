"""The monster-animation part of gen/selftest.py (`test_monster_anim`, `--anim`) as a table of sections.

docs/ENEMY_ANIM_PLAN.md 6.3: every animation check RED on an injected defect, then the generator and build locks. TS2
follow-up (docs/TEST_SPEED_PLAN_2.md): each row is one section of the selftest's process pool (`selftest_par.py`),
run in its own process; the rows, their titles and their order are those of the old serial body.

A row is (key, title, calls). A call is (module, function, pre) for `module.function(check)` (`pre`: inside
`selftest_efix.pre_msr_tree`, pass MSR L14), or ("cut", module, message) for a pack cutter's `selftest()`, whose
reasons are checked one by one as before.
"""
from __future__ import annotations

import importlib

_CUT = "a synthetic pair cut, realigned, its drift set back"

ANIM_SECTIONS: list[tuple[str, str, list[tuple]]] = [
    ("anim_checks", "monster animation checks", [("selftest_anim", "run_checks", False)]),
    ("anim_generator", "monster animation generator", [("selftest_anim", "run_generator", False)]),
    ("beasts", "monster body templates (quadruped, bird)", [("selftest_beasts", "run_beasts", False)]),
    ("naga", "monster naga template (FW-3: coil contacts, arm lists, half_hand)", [("selftest_naga", "run_naga", False)]),
    ("floating", "monster floating template (FW-1: float band, whole-body drift, swimmer preset)",
     [("selftest_floating", "run_floating", False)]),
    ("blob", "monster blob template (FW-6: squash op, blob sag, idle_b tweaks with a 1 px cap)",
     [("selftest_blob", "run_blob", False)]),
    ("serpent", "monster serpent template and rooted preset (FW-2: coil contacts, attack-only tail, lead tentacles)",
     [("selftest_serpent", "run_serpent", False)]),
    ("arthropod", "monster arthropod template (FW-4: leg chains, every tip pinned, IK knees, tail and claws)",
     [("selftest_arthropod", "run_arthropod", False)]),
    ("fixes", "monster framework fixes (per-foot feet, IoU bound, pinned reach, cloth chains)",
     [("selftest_fixes", "run_fixes", False)]),
    ("efix", "monster wave-0 framework (F1-F7, efix_gates, fx allowlist; FW-P keyframe paint)",
     [("selftest_efix", "run_efix", False)]),
    ("daze", "monster pass F framework (daze recipe, head joints, hold fallback, heavy raise)",
     [("selftest_daze", "run_daze", False)]),
    ("roster", "roster pass R budget guard (285 build + 15 fix, 3 per sheet, closed passes, only_approved)",
     [("selftest_roster", "run_roster", False)]),
    ("passv", "pass V budget guard (FW-V0: 50 new, 3 per sheet, only_ids, only_sheets, consistency, history never read)",
     [("selftest_passv", "run_passv", False)]),
    ("retire", "retired sprites (FW-RT: retire.py archive / prune / move-rig / revive, approve gate, exclusion proof)",
     [("selftest_retire", "run_retire", False)]),
    ("msr", "pass MSR (monster_sheet.py: format refusals, cut, approve gates, byte-for-byte check; drawn and hybrid "
     "rigs)", [("selftest_msr", "run_msr", False)]),
    ("prompts", "roster pass R prompt fields (FW-9: idle_negative, body, base; every approved key unchanged)",
     [("selftest_roster", "run_prompts", False)]),
    ("fw5", "FW-5 templates (biped wings, extra arm pairs, multi-head necks, preset mechanical)",
     [("selftest_fw5", "run_fw5", False)]),
    ("fixmeasure", "roster fix pass measurements (FW-M: fixmeasure.py reproduces the fix plan's RED numbers)",
     [("selftest_fixmeasure", "run_fixmeasure", False)]),
    ("cs2_cut", "CS-2 pack import (renders of any size to native px by majority colour, magenta keyed; placeholders)",
     [("cut", "cs2_art_cut", "x1, x2, x3.7, x4 renders re-cut pixel for pixel; a fitted render foot down")]),
    ("cs4_cut", "CS-4 pack import (blobs to boxes, majority native px, pairs realigned and localised to their OFF)",
     [("cut", "cs4_art_cut", _CUT)]),
    ("cs5_cut", "CS-5 pack import (the CS-4 cutter's rule; the gust decals mirrored)", [("cut", "cs5_art_cut", _CUT)]),
    ("cs6_cut", "CS-6 pack import (the WATER sites' renders: blobs to boxes, pairs realigned to their OFF)",
     [("cut", "cs6_art_cut", _CUT)]),
    ("cs7_cut", "CS-7 pack import (the WIND sites' renders: blobs to boxes, pairs realigned to their OFF)",
     [("cut", "cs7_art_cut", _CUT)]),
    ("ice_cut", "Ice Cavern pack import (playtest fix 4: blobs to boxes, the plinth pair realigned to its OFF)",
     [("cut", "ice_art_cut", _CUT)]),
    ("cla_cut", "classic pass A pack import (the keep, marsh and dwelling props: blobs to boxes, the bier pair "
     "realigned)", [("cut", "cla_art_cut", _CUT)]),
    ("earth_cut", "Cavern of Earth pack import (classic pass B: blobs to boxes, the seal / bier / altar pairs "
     "realigned)", [("cut", "earth_art_cut", _CUT)]),
    ("cld_cut", "classic pass D pack import (the Waterfall Cave, Sea Shrine and Mirage props: blobs to boxes, pairs "
     "realigned)", [("cut", "cld_art_cut", _CUT)]),
    ("cl_e_cut", "classic pass E pack import (the Sky Castle's and the Fiends' props: blobs to boxes, pairs realigned)",
     [("cut", "cl_e_art_cut", _CUT)]),
    ("r4b_cut", "playtest fix 4 pack import (the boss approaches: each crossing's column cut whole on its own grid)",
     [("cut", "r4b_art_cut", "a synthetic column cut on its grid, split into its cells")]),
    ("titan", "titan band (FW-T: 300 cell / feet 292, fail-closed cut, probe, approve, titan page group)",
     [("selftest_titan", "run_titan", False)]),
    ("pieces", "cutter option keep_pieces (cut: {keep_pieces: all_in_cell}: every in-cell piece kept; R298; default "
     "unchanged)", [("selftest_pieces", "run_pieces", False)]),
    ("headroom", "cutter option headroom (cut: {fit: headroom, top_margin: N}: a figure reaching above row N shrunk to "
     "fit; R309, R310-R312; default unchanged)", [("selftest_headroom", "run_headroom", False)]),
    ("match", "cutter option match_height (cut: {match_height: idle, tolerance: t}: an action pose scaled to the "
     "idle's height +- t; user ruling 2026-11-16, R328; default unchanged)", [("selftest_match", "run_match", False)]),
    ("hurtfrom", "rig option hurt_from (FW-H: hurt_from: idle builds a boss's missing hurt key from the idle; "
     "HURT_FROM_ALLOW)", [("selftest_hurtfrom", "run_hurt_from", True)]),
    ("colossus", "pass C colossus framework (FW-C: BR ledger + gate inside bedrock.invoke, budget --check, pix, "
     "layers, glow, bake, locks, the colossus stage, approve / retire --colossus, stage_rim)",
     [("selftest_colossus", "run_colossus", False)]),
    ("pages", "monster atlas pages (FW-8: page groups, MAX_PAGE 2048, check's no-rig line; FW-A anchors, FW-R raise: "
     "false; FW-A2 idleBox; FW-S display scale)", [("selftest_pages", "run_pages", True)]),
    ("hires", "EF-A hi-res monster textures (Scale2x upscale, despur, table, hi-res pages, round trip)",
     [("selftest_hires", "run_hires", False)]),
    ("monster_hr", "EF-G puppet-then-repaint (prep / puppet determinism and recorded sha256, yaml, EF4 budget, keys, "
     "approve shape)", [("selftest_monster_hr", "run_monster_hr", False)]),
    ("monster_hr_ef6", "EF-G amendment B0 (EF6: targets schema, nobg body, remove_bg prep, mirror, prompt_pose "
     "rewrite, EF6 budget)", [("selftest_monster_hr_ef6", "run_monster_hr_ef6", False)]),
    ("monster_user", "EF-H user-rendered sheets (monster_user.py: split, scale, place, house palette, approve, "
     "re-import check)", [("selftest_monster_user", "run_monster_user", False)]),
    ("field_user", "pass PT user-rendered field sheets (field_user.py: split, A1 placement, scale, hop, outline, "
     "refusals, check)", [("selftest_field_user", "run_field_user", False)]),
    ("vehicle_user", "pass PT user-rendered ship end views (vehicle_user.py: wake, split, snap, outline, centroid "
     "rule, check)", [("selftest_vehicle_user", "run_vehicle_user", False)]),
    ("hero_user", "pass CB user-rendered hero class sheets (hero_user.py: cut, house palette, refusals, approve, "
     "check; kneel_ok source user; puppet alias_frames, part_boxes, weapon_f)",
     [("selftest_hero_user", "run_hero_user", False)]),
    ("hero_lance", "pass CL oversize lance sheets (cut, per-row palette, body box, lance mask, refusals; puppet_lance "
     "L1-L8)", [("selftest_hero_lance", "run_hero_lance", False), ("selftest_hero_replace", "run_hero_replace", False)]),
    ("class_field_pack", "pass CFP class field walk-sheet packs (class_field_pack.py: crops, stand-in rows, prompt "
     "lines, refusals, determinism)", [("selftest_class_field_pack", "run_class_field_pack", False)]),
    ("kneel", "pass K kneel (opt-in key, K-checks, variants, TS tables, kneelSink / preload, heroes)",
     [("selftest_kneel", "run_kneel", False)]),
    ("kneel_ai", "pass KA AI kneel (bodies, gate, budget, guides, lists, calibration, cut, fixtures)",
     [("selftest_kneel_ai", "run_kneel_ai", True)]),
    ("kneel_bridge", "pass KT kneel bridge (one-source frames, seams, K-order, bridge checks, source ai)",
     [("selftest_kneel_bridge", "run_kneel_bridge", True)]),
    ("facing", "pass HF hero facing fix (battle.json facing_fix: figure / head mirrors, validation, joint mirror + n/f "
     "swap)", [("selftest_facing", "run_facing", False)]),
    ("review_daze", "EF-I review daze GIF (the in-game kneel track, constants pinned to kneelChoreography.ts, legacy "
     "strip)", [("selftest_review_daze", "run_review_daze", False)]),
    ("gemini_batch", "pass KA-G Gemini kneel (batch tool on a fake client, arm g, guard, KG1-KG8)",
     [("selftest_gemini_batch", "run_gemini_batch", True)]),
    ("orbit", "EF-D idle orbit (rig `orbit`: chaos only, orbit frames and checks, mutations RED, idleOrbit, anchors)",
     [("selftest_orbit", "run_orbit", True)]),
    ("kneel_orbs", "EF-J kneel orbs (rig `kneel_orbs`: chaos only, the orbs fall in the bridge and rest on the "
     "ground, mutations RED)", [("selftest_kneel_orbs", "run_kneel_orbs", True)]),
    ("build_locks", "monster atlas build locks", [("selftest_anim", "run_build_locks", False)]),
]


def run_row(calls: list[tuple], check) -> None:
    """Run one row's calls in order with the selftest's `check`."""
    for call in calls:
        if call[0] == "cut":
            mod = importlib.import_module(f"gen.{call[1]}")
            for why in mod.selftest() or [None]:
                check(why is None, f"{call[1]}: {why or call[2]}")
            continue
        mod_name, fn_name, pre = call
        fn = getattr(importlib.import_module(f"gen.{mod_name}"), fn_name)
        if pre:
            from gen.selftest_efix import pre_msr_tree
            with pre_msr_tree():
                fn(check)
        else:
            fn(check)
