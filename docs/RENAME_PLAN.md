# Rename plan: the game becomes "Terminal Fantasy" (pass RN)

Status: **approved by the user on 2026-12-24, with every recommendation of section 4 and one change (the title screen's subtitle, section 4 "Rulings").** Nothing is renamed by this document; the steps of section 5 are filed as factory tasks. The user's request of 2026-12-23: rename the game "Terminal Fantasy" and scrub every reference to "Final Fantasy".

Counts were measured on 2026-12-24 with `git grep -I` over the 12,819 tracked files of this repo (about 5,800 of them text). They are "lines / files". The render cache `assets-src/gen/cache/` (hash file names that happen to contain `ff1`) and `package-lock.json` are left out unless said. A step re-measures before it starts; the guard test (section 6) is the real count from then on.

## 1. Summary

- The **words** "Final Fantasy" are rare: 31 lines in 20 files. One of them is the title screen (`src/scenes/TitleScene.ts:39`), the only place a player sees them.
- The **token** `FF1` is the bulk: about 2,420 lines in 415 files (documents 1,097 lines, data comments 485, tests 392, tools 252, source 156). Almost all of it cites the 1987 game as the design reference ("FF1's steps", "FF1's learn list").
- The **folder name** `ff-game` appears in 1,126 lines of 580 files, but 1,101 of those lines are the retired scratch path `~/temp/ff-game`, mostly recorded provenance in approved art recipes.
- Player-visible or machine-visible names (title, HTML title, package name, storage keys, environment variables) are a dozen files.
- Outside this repo: the tools repo (read only here), three launchd agents `dev.ffgame.*`, the Claude project memory folder, every worktree path, and the default of `TF_GAME_REPO`.

## 2. Inventory

### 2.1 In this repo

| # | Kind | Count (lines / files) | Examples |
|---|------|----------------------|----------|
| 1 | The words "Final Fantasy" (any case) | 31 / 20 | `src/scenes/TitleScene.ts:39` (`'FINAL FANTASY'`), `README.md:11`, `AGENTS.md:87`, `docs/DESIGN_DOCUMENT.md:19,25`, `docs/ff1-facts/ff1_facts.md` (9 lines, source titles and URLs), `src/scenes/battle/runAwayChoreography.ts:3` |
| 2 | Title screen and in-game text | 1 / 1 player-visible string, plus the canvas `aria-label` (`src/core/Game.ts`, "FF1-Style RPG Game") | No dialog, item, spell or cutscene text in `assets/data` or `assets/maps` contains the words or the token (the hits in data files are comments) |
| 3 | HTML title | 1 / 1 | `index.html:6` `<title>FF1-Style RPG</title>` |
| 4 | Package name | 3 / 2 | `package.json:2` `"name": "ff1-rpg"`, `package-lock.json` (2 lines) |
| 5 | npm scripts | 0 script names; 2 script arguments | `npm run grind-fit -- --check docs/steps_ff1_base.json` (`scripts/verify.sh:53`, AGENTS.md), `scripts/play.sh:15` (`ff1-travel` in `QUEST_PATHS`) |
| 6 | Storage keys (localStorage) | 5 keys; about 45 / 35 with tests and documents | `ff1_save_` (`src/systems/SaveManager.ts:11`), `ff.settings` (`src/core/Settings.ts:20`), `ff1_controlsSeen` (`src/ui/ControlsHint.ts:5`), `ff1_trace` (`src/core/diagnostics.ts:17`), `ff.debug.sandbox` (`src/scenes/debugSandbox/sandboxSession.ts:17`); 23 test files seed or read them |
| 7 | Environment variables | `FFG_*` 24 / 8, `FF_YAML_CACHE*` 7 / 4, `FF_REPO` 2 / 2 | `FFG_WORLD_LOCK_HELD`, `FFG_WORLD_LOCK_TIMEOUT`, `FF_YAML_CACHE_DIR` (`vite.config.ts:37`) |
| 8 | File and folder names | 24 tracked paths (8 more are cache hashes, not names) | `assets/data/ff1-travel.yaml`, `assets/data/ff1-manifest.yaml`, `docs/ff1-facts/` (8 files), `docs/STEPS_FF1_PLAN.md`, `docs/EQUIP_FF1_PLAN.md`, `docs/steps_ff1_base.json`, `docs/steps_ff1_feasibility.md`, `assets-src/tools/worldgen/gates_ff1.py`, 9 test files (`tests/data/ff1Chests.test.ts`, `ff1Items`, `ff1LegsAgree`, `ff1Manifest`, `ff1Shops`, `ff1Tables.ts`, `tests/battle/ff1Bonus.test.ts`, `tests/progression/ff1Approaches.test.ts`, `ff1Travel.test.ts`). 107 files refer to one of these names |
| 9 | Code identifiers and data keys | about 33 non-comment lines in `src`, about 40 files with tests, scripts, data and Python (estimate) | field `ff1` of a travel leg and dungeon (`src/progression/travelMeasure.ts`, `travelTargets.ts`, `travelDungeon.ts`), `ff1Detour`, `ff1Side`, `ff1_steps`, `ff1_detour`, `ff1_legs`, `FF1_WALKS`, `NON_FF1_ENEMIES`, the `'ff1':` column of `tests/data/ff1Tables.ts`, keys of `ff1-travel.yaml` |
| 10 | Comments in source | 34 comment lines with `FF1` in `src` (156 / 78 with identifiers) | `// pass CG-1: MUTE blocks Item (NES FF1)`, `// FF1's order within a level` |
| 11 | Tests | 392 / 145; test names (`it` / `describe` titles) 85 / 55 | `tests/data/ff1Shops.test.ts`, "every stage within ... of FF1" |
| 12 | Data files (comments) | 485 / 16 | `assets/data/ff1-manifest.yaml` 151, `classes.yaml` 119, `ff1-travel.yaml` 69, `spells.yaml` 64, `quest.yaml` 30, `enemies.yaml` 18 |
| 13 | Tools under `assets-src` | 252 / 91 | `assets-src/tools/worldgen/gates_ff1.py`, layout scripts' comments |
| 14 | `AGENTS.md` | 7 lines with `FF1`, 1 with the words, 1 with `ff-game` | title "FF1-Style NES RPG", "A Final Fantasy I (1987) homage", `npm run travel` ("against FF1's steps"), the guide table |
| 15 | `docs/agents/*` | 57 / 13 | `gameplay-rules.md` ("Classic FF1 rules (pass CG)"), `steps-encounters.md`, `factory.md:40`, `test-tiers.md:22` |
| 16 | Other documents | about 1,040 / 62 | the pass plans (`STEPS_FF1_PLAN.md` is cited 82 times, `EQUIP_FF1_PLAN.md` 30), playtest logs, `README.md`, `ASSET_RESEARCH.md` |
| 17 | "FF1-style" and its kin | `FF1-style` 64 mentions / 26 files; `FF1-faithful` 7, `FF1-size` 5, `FF1-like` 4, `FF1-length` 3, `non-FF1` 17 | README, AGENTS.md, plans |
| 18 | Other games of the series | `FF6` 8 / 6, `FFT` 4 / 2, other numbered 4 / 2, bare `FF` in prose 19 lines, `FF-style` 5 / 5 | `docs/MODE7_PLAN.md:43`, `docs/REMIX_MODE_PLAN.md:5`, `assets-src/audio/__init__.py:1` |
| 19 | Names of outside sources | `FF1Disassembly` 10, `FF1Lib` 10, `FF1Randomizer` 8, `FFR` 31 / 4, `FFHackster` 3, wiki and FAQ URLs | `docs/ff1-facts/ff1_facts.md`, `docs/ff1-facts/steps_report.md`, `assets/data/ff1-manifest.yaml:7` |
| 20 | The folder name `ff-game` | 1,126 / 580; of these `~/temp/ff-game` (the retired scratch folder) 1,101 / 567, `personal/ff-game` 8 / 7 | 479 files of `assets-src/gen/approved/` and 21 of `assets-src/gen/user_art/` (`"pack": "~/temp/ff-game/class_pack"`), documents 267 / 51, `tests` 1 / 1 (`tests/data/wipDir.test.ts`, which builds the name so as not to contain it). **The 17 lines that are neither path** (re-measured 2026-12-24, review round 2): the two machine-wide lock files, 10 / 7 (`/tmp/ff-game-quest-mutate.lock`: `src/progression/questMutateLock.ts:11` and its header comment, `docs/TEST_SPEED_PLAN.md` 2, `docs/agents/progression.md` 1; `/tmp/ff-game-world-compile.lock`: `assets-src/tools/terrain/region.py:43`, `docs/QUEST_PLAN.md` 2, `docs/WORLD_PLAN.md` 2); old sibling-worktree examples, 4 / 2 (`git worktree add ../ff-game-<t>` in `docs/QUEST_PLAN.md:532` and `docs/WORLD_PLAN.md:1221`); the bare folder, 2 / 2 (`README.md:304`, `docs/CLASSIC_SITES_PLAN.md:583`); the name built from parts in `wipDir.test.ts`, 1. The joined form `ffgame`: the launchd labels 5 / 3 (row 21) and the parked folder `$TF_WIP_DIR/archive/ffgame-assets/` 3 / 3 (`docs/TODO.md:94`, comments in `src/types/enemyRoster.ts:3` and `tests/data/rosterData.test.ts:3`, which also carry the words in the file name they cite) |
| 21 | `ffgame` | 16 / 12 | `~/temp/ffgame-assets/` (historical), `dev.ffgame.verify` (`docs/TEST_SPEED_PLAN_2.md:319`), `dev.ffgame.factory` (`docs/agents/factory.md:40`) |
| 22 | `TF_GAME_REPO` | 3 / 3 | `AGENTS.md:77`, `docs/TODO.md:62`, `docs/REMIX_GEAR_PLAN.md:542` (already the new name; its default value in the tools repo embeds `ff-game`) |
| 23 | Already "Terminal Fantasy" | 55 mentions | `terminal-fantasy-tools` 37, `terminal-fantasy-wip` 18. The game itself is never called Terminal Fantasy in this repo today |

Not references, and left alone: `FF` runs in map grids (`assets-src/maps/*.yaml`, where `F` is a tile letter), hex colours (`0xffffff`, `ffdcdc`), and hash file names in `assets-src/gen/cache/`.

### 2.2 Classic proper names in content (see question 2)

These are not "Final Fantasy" or `FF` tokens, and the standing rule says they are not defects in this personal game. Files that contain each: Cornelia 189, Pravoka 142, Onrac 141, Melmond 134, Elfheim 132, Garland 127, Chaos 136, Gaia 114, Lufenia 99, Matoya 89, Bahamut 41, Lich 38, "Warriors of Light" 27 (it is the title screen's subtitle), Tiamat 10, Kraken 8, Kary 6, Marilith 4. Class, spell and item names are throughout the data.

### 2.3 Outside this repo

| Place | What was seen | Note |
|-------|---------------|------|
| The tools repo `~/personal/terminal-fantasy-tools` (read only; 617 files outside its own worktrees) | "Final Fantasy" 16 / 16 (image prompt styles in `deprecated/*/tools/gen_*.py`: "like Final Fantasy VI"; one in `specs/class_pack/`); `ff1` 72 / 26 (`research/steps/ff1_sm.py`, `ff1_ow.py`, `ff1_measure.py`); `ff-game` 577 / 146, of which `temp/ff-game` 406 lines and `personal/ff-game` 152 lines (107 of the files are under `deprecated/`, 40 are live); `ffgame` 15 / 6; `FF_REPO` or `FFG_*` 19 / 13; `TF_GAME_REPO` 89 / 38 | Two live files name game files this plan renames: `research/steps/stepsenv.py` and `msr/int.sh`. The default of `TF_GAME_REPO` is `$HOME/personal/ff-game` (`config.sh:12`, `tfconfig.py`, `hw/wlayout.py:14`, `README.md:49`), and `config.sh` still reads the old `FF_REPO` first. No file there uses the game's storage keys |
| launchd | `~/Library/LaunchAgents/dev.ffgame.factory.plist`, `dev.ffgame.factory-site.plist`, `dev.ffgame.verify.plist` | Labels are set in the tools repo: `factory/install.sh:16`, `factory/site/install.sh:11`, `nightly/nightly-install.sh:19` |
| The repo folder | `~/personal/ff-game`; every worktree is under `ff-game/.claude/worktrees/` | The siblings are already `terminal-fantasy-tools` and `terminal-fantasy-wip` |
| The Claude project memory folder | `~/.claude/projects/-Users-wlmmoor-personal-ff-game/memory/` | Its name is derived from the checkout's path; a renamed checkout starts with an empty one unless it is moved. Several memory notes also name `~/temp/ff-game` |
| The git remote | `origin` = `github.com:willmoorefyi/nes-style-rpg-game` | Holds neither the words nor the token |
| Git history | Commit messages and old trees use every name above | Section 4, question 4 |

Not checked: the list of worktrees (`git worktree list` was refused in the sandbox), the contents of the launchd plists, the beads database, browser profiles holding old storage keys, and anything on the remote besides its URL.

## 3. Replacements

"Mechanical" means a scripted substitution reviewed as a diff. "Judgement" means each occurrence is read.

| # | Kind | Old | New | How |
|---|------|-----|-----|-----|
| 1 | Title screen | `FINAL FANTASY` | `TERMINAL FANTASY`, and the subtitle `Warriors of Light` becomes `Beyond the Shell` (the user's ruling, 2026-12-24; only the title screen's subtitle: the phrase stays in dialog and data, question 2) | Mechanical (2 lines, plus `tests/scenes/TitleScene.test.ts` if it reads the text) |
| 2 | HTML title, `aria-label` | `FF1-Style RPG`, `FF1-Style RPG Game` | `Terminal Fantasy`, `Terminal Fantasy game` | Mechanical |
| 3 | Package name | `ff1-rpg` | `terminal-fantasy` | Mechanical (`npm install` rewrites the lock file's two lines) |
| 4 | Storage keys | `ff1_save_`, `ff.settings`, `ff1_controlsSeen`, `ff1_trace`, `ff.debug.sandbox` | `tf.save.`, `tf.settings`, `tf.controlsSeen`, `tf.trace`, `tf.debug.sandbox` | Mechanical in source; the 23 tests that write the literal import the exported constant instead |
| 5 | Environment variables, and the two machine-wide lock files | `FFG_WORLD_LOCK_*`, `FFG_DET_SELFTEST_SEEDED`, `FF_YAML_CACHE`, `FF_YAML_CACHE_DIR`, `FF_REPO`; `/tmp/ff-game-quest-mutate.lock` (`POOL_LOCK`, `src/progression/questMutateLock.ts`), `/tmp/ff-game-world-compile.lock` (`LOCK_PATH`, `assets-src/tools/terrain/region.py`) | `TF_WORLD_LOCK_*`, `TF_DET_SELFTEST_SEEDED`, `TF_YAML_CACHE`, `TF_YAML_CACHE_DIR`, (dropped: `TF_GAME_REPO` exists); `/tmp/tf-quest-mutate.lock`, `/tmp/tf-world-compile.lock` | Mechanical; no fallback to the old names. Each lock path is one constant plus the documents that quote it (10 lines in 7 files). Both locks are shared by every worktree of the machine: see step 3's "what could break" |
| 6 | The game's name in prose | "FF1-Style NES RPG", "a faithful homage to Final Fantasy I (1987)" | "Terminal Fantasy", "a homage to the 8-bit console role-playing games of 1987" | Judgement (about 10 sentences: README, AGENTS.md, DESIGN_DOCUMENT, PROJECT_STATUS) |
| 7 | The 1987 game as the design reference, in prose | "FF1", "FF1's steps", "NES FF1", "Final Fantasy I (NES, 1987)" | "the original", "the original's steps", "the NES original" (question 1, option A). One sentence in `docs/DESIGN_DOCUMENT.md` defines the term: "the original: the 1987 NES game this one pays homage to" | Mechanical for the token (`FF1's` to `the original's`, `FF1` to `the original`), then a read of the diff for grammar (sentence starts, "an FF1 ...") |
| 8 | Compound adjectives | `FF1-style`, `FF1-faithful`, `FF1-size`, `FF1-length`, `FF1-like`, `non-FF1` | `classic-style`, `faithful to the original`, `original-size`, `original-length`, `like the original`, `not in the original` | Mechanical table, six rows |
| 9 | Later games of the series | `FF6`, `FFT`, "the later Final Fantasy games", "16-bit Final Fantasy games", `FF-style` | "the 16-bit sequels", "the later games of the series", "console-RPG style" | Judgement (about 40 lines) |
| 10 | The token in code and data | field `ff1`, `ff1Detour`, `ff1Side`, `ff1_steps`, `ff1_detour`, `ff1_legs`, `FF1_WALKS`, `NON_FF1_ENEMIES` | `orig`, `origDetour`, `origSide`, `orig_steps`, `orig_detour`, `orig_legs`, `ORIG_WALKS`, `ADDED_ENEMIES` (question 6 picks the token) | Mechanical per identifier; the TypeScript compiler and `npm run travel` prove it |
| 11 | File names | `assets/data/ff1-travel.yaml`, `assets/data/ff1-manifest.yaml`, `docs/ff1-facts/`, `ff1_facts.md`, `ff1_dungeons.json`, `ff1_equipment_reference.yaml`, `ff1_equipment_stats_report.md`, `ff1_shop_report.md`, `ff1_shops_reference.yaml`, `docs/STEPS_FF1_PLAN.md`, `docs/EQUIP_FF1_PLAN.md`, `docs/steps_ff1_base.json`, `docs/steps_ff1_feasibility.md`, `gates_ff1.py`, `tests/**/ff1X.test.ts` | `orig-travel.yaml`, `orig-manifest.yaml`, `docs/orig-facts/`, `facts.md`, `dungeons.json`, `equipment_reference.yaml`, `equipment_stats_report.md`, `shop_report.md`, `shops_reference.yaml`, `docs/STEPS_ORIG_PLAN.md`, `docs/EQUIP_ORIG_PLAN.md`, `docs/steps_orig_base.json`, `docs/steps_orig_feasibility.md`, `gates_orig.py`, `tests/**/origX.test.ts` | Mechanical: `git mv`, then the 107 referring files by substitution. `tests/tiers.ts`, `scripts/play.sh` (`QUEST_PATHS`) and `scripts/verify.sh` name some of them |
| 12 | Names of outside sources | `FF1Disassembly`, `FF1Lib`, `FF1Randomizer`, `FFR`, `FFHackster`, wiki and FAQ titles and URLs | Unchanged, and only in the bibliography: `docs/orig-facts/` and the header of `orig-manifest.yaml` (question 1) | None; elsewhere a citation becomes "the disassembly (`docs/orig-facts/facts.md`, source DIS)" (judgement, about 30 lines) |
| 13 | The retired scratch path | `~/temp/ff-game/...`, `~/temp/ffgame-assets/...` | Unchanged (question 5): recorded provenance of a folder that no longer exists | None |
| 14 | The repo folder | `~/personal/ff-game` | `~/personal/terminal-fantasy` (question 3) | The user, by hand, once (section 5, step 9) |
| 15 | launchd agents | `dev.ffgame.factory`, `dev.ffgame.factory-site`, `dev.ffgame.verify` | `dev.terminalfantasy.factory`, `dev.terminalfantasy.factory-site`, `dev.terminalfantasy.verify` | Tools repo: three labels, then uninstall and install |
| 17 | Other uses of the folder name in documents and comments | `git worktree add ../ff-game-<t>` (two old plans' sibling-worktree examples); the bare `ff-game/` (`README.md`'s tree, `docs/CLASSIC_SITES_PLAN.md`); `$TF_WIP_DIR/archive/ffgame-assets/Final_Fantasy_I_Complete_Bestiary.md` (cited by `docs/TODO.md` and two comments) | `../terminal-fantasy-<t>`; `terminal-fantasy/`; "the bestiary specification parked in the work folder's archive" (the parked folder and file are outside the repo and are not renamed) | Mechanical for the first two (step 9, with the folder); judgement for the three citations (the comments in step 6, `docs/TODO.md` in step 7) |
| 16 | The tools repo | defaults `personal/ff-game`, `FF_REPO`, `research/steps/ff1_*.py`, the prompt style "like Final Fantasy VI" | `personal/terminal-fantasy`, removed, `orig_*.py`, "like 16-bit console RPGs" | Its own task in the tools repo; `deprecated/` (107 files) is parked material and is left or deleted, not edited |

## 4. Scope questions (answered 2026-12-24)

### Rulings

The user approved the plan as written on 2026-12-24 and took option A of every question below:

| Question | Ruling |
|----------|--------|
| 1. Citing the original | A: "the original" everywhere; the real title, URLs and outside tools' names only in the bibliography (`docs/orig-facts/`, the header of `orig-manifest.yaml`) |
| 2. Classic proper names | A: out of scope, they stay. **One change, the user's note:** the title screen's subtitle "Warriors of Light" becomes "Beyond the Shell"; the rest is kept (the phrase elsewhere in dialog, data and documents is not touched) |
| 3. Folder and remote | A: the folder becomes `~/personal/terminal-fantasy` as the last step, by the user with the factory stopped; the remote is left |
| 4. Git history | A: not rewritten |
| 5. `~/temp/ff-game` | A: left everywhere; the guard exempts this one pattern |
| 6. The token for `ff1` | A: `orig` |

The questions as they were asked:

1. **May the original game still be cited as a design reference?** A: yes, in a neutral form ("the original") everywhere, and its real title, URLs and the names of outside tools survive only in the bibliography (`docs/orig-facts/`, 8 files, and the header of `orig-manifest.yaml`), which is the guard's one permanent exemption. B: scrub the bibliography too (the facts lose their sources and URLs). C: scrub only what a player or a tool sees (title, HTML title, package, keys, file names) and leave `FF1` in documents and comments. **Recommend A**: the design work stays traceable to its sources and the words are gone from everything else.
2. **Classic proper names in content** (towns, bosses, spells, classes, "Warriors of Light"). A: out of scope, as the standing rule says (classic names and lines are not defects). B: in scope, as a separate later pass with its own plan (hundreds of files: maps, quest data, dialog, tests, art ids). **Recommend A**.
3. **The repo folder and the remote.** A: rename the folder to `~/personal/terminal-fantasy` (it then matches `-tools` and `-wip`) as the last step, done by the user with the factory stopped; leave the remote `nes-style-rpg-game`, which holds neither the words nor the token. B: rename neither. C: rename both. **Recommend A**.
4. **Git history.** A: not rewritten; old commits keep the old names. B: rewritten (every hash changes, every worktree and the remote must be rebuilt). **Recommend A**.
5. **The retired scratch path `~/temp/ff-game`** (1,101 lines in 567 files, 500 of them recorded provenance of approved art). A: left everywhere, as a pattern the guard exempts (it names a folder that no longer exists, and `tests/data/wipDir.test.ts` already keeps it out of code). B: rewritten in the 51 documents, left in the recipes. C: rewritten everywhere (re-records 500 approved recipes). **Recommend A**.
6. **The token that replaces `ff1` in identifiers and file names.** A: `orig` (`orig-travel.yaml`, `leg.orig`, `docs/orig-facts/`). B: `nes` (`nes-travel.yaml`; but some facts are from the remakes). C: `classic` (clashes with the game's own Classic mode against Remix). **Recommend A**.

## 5. Steps

Each step is one branch that passes `npm run play` by itself, lowers the guard's allowlist, and can merge alone. Sizes are files touched (estimates from the counts above).

| Step | What | Size | Mechanical? | What could break |
|------|------|------|-------------|------------------|
| 0 | The user answers section 4. This document is updated with the rulings (**done 2026-12-24**) | 1 | n/a | Nothing |
| 1 | **The guard** (section 6): `tests/data/renameGuard.test.ts` and its allowlist, recorded from the tree as it is. Nothing is renamed | 2 new | Yes | Nothing: the allowlist starts at today's counts (**done 2026-12-24**, "Step 1 result" in section 6). Every branch open at that time that adds a new occurrence fails the gate after it merges mainline in; that is the point |
| 2 | **What a player or a browser sees**: the title and its new subtitle "Beyond the Shell", the HTML title, the `aria-label`, the package name, `README.md`'s first screen, the five storage keys (tests import the constants) | about 35 (5 source, 23 tests, `index.html`, `package.json`, the lock file, README, 2 guides) | Yes | Existing saves, the settings, the "controls seen" flag and the debug sandbox's last configuration are lost once (saves are not preserved yet, so no migration is written). Browser scripts in documents that seed `ff1_save_0` are updated in step 7 |
| 3 | **Environment variables and the two lock files** (row 5): `FFG_*`, `FF_YAML_CACHE*`, `FF_REPO`; `/tmp/ff-game-quest-mutate.lock` and `/tmp/ff-game-world-compile.lock` become `/tmp/tf-quest-mutate.lock` and `/tmp/tf-world-compile.lock`, in the two constants and the 5 documents that quote them | about 16 (the 14 of the variables, plus `src/progression/questMutateLock.ts` and `docs/agents/progression.md`) | Yes | A shell or a tools-repo script that still exports the old name is silently ignored. The tools repo is searched for each name first (it uses neither lock path, checked 2026-12-24); its change lands in the same window (step 8). **The locks stop excluding across the rename:** both are machine-wide and shared by every worktree, so a checkout on the new name and one still on the old name do not see each other's lock. Until every open branch, the factory's slots and the nightly's worktree have merged mainline, two mutate pools (4 workers each) or two world compiles (about 7 GB a region, 21 to 25 GB a full world) can run at once: memory pressure and slow or killed runs, not wrong results. So this step merges between batches, with no quest `--mutate` or world compile running, and the open branches merge mainline before their next such run; the nightly's worktree follows by itself (it resets to `mainline` each night). A stale file left under the old name in `/tmp` is harmless. The step touches `src/progression/**`, so the gate runs `quest --strict`; also run the world lock's selftest (`assets-src/tools/terrain/region_selftest.py`, which imports `LOCK_PATH`) and `npx vitest run tests/progression/questMutatePool.test.ts tests/progression/questInputs.test.ts` (they import `POOL_LOCK`) |
| 4 | **File and folder names** (the 24 paths of row 11) and every reference to them | about 24 renamed, about 107 edited | Yes | `tests/tiers.ts` lists four of the tests (a missed name moves a verify test into the `play` project: the file-budget guard shows it); `scripts/play.sh` `QUEST_PATHS` (a miss stops the quest step running on a travel-data change); `scripts/verify.sh` and the nightly (`steps_ff1_base.json`); the tools repo's `research/steps/stepsenv.py` and `msr/int.sh`. Run `npm run travel` and `npm run grind-fit -- --check` on this step as well as the gate. Open branches that touch these files conflict: merge this step between batches |
| 5 | **Identifiers and data keys** (row 10): the travel leg and dungeon field, its YAML keys, the worldgen Python, `tests/data/origTables.ts` | about 40 | Yes | The YAML keys and the TypeScript field must change together (schema validation and `npm run travel` fail loudly if not). Touches `src/progression/**`, so the gate runs `quest --strict` |
| 6 | **Comments and test names** in `src`, `tests`, `assets-src` and the comments of `assets/data` | about 300 (78 + 145 + 91 less those done, plus 16 data files) | Mechanical substitution, then the diff is read | A data file's comment change still counts as a world-data change for the gate (the quest step runs). No behaviour changes: the diff must contain comment and string-title lines only, which the reviewer checks with `git diff -G` on non-comment lines. Split in two branches (source and tests; tools and data) to keep each reviewable |
| 7 | **Documents**: `AGENTS.md`, `docs/agents/*` (13), the other documents (62), `README.md`, `ASSET_RESEARCH.md`, `src/progression/CLAUDE.md`; rows 6 to 9 and 12 | about 80 | Token: mechanical. The 31 "Final Fantasy" lines, the later-games lines and the outside-source citations: judgement | Section names quoted from code comments (`AGENTS.md "Classic FF1 rules"`) change in the guide and in the comments in one commit. `AGENTS.md` stays under 30 KB |
| 8 | **The tools repo** (its own task there, row 16): defaults, `FF_REPO`, the launchd labels, the three research files, the live prompt styles | about 45 live files there | Mostly | The three launchd agents are uninstalled under the old label and installed under the new one, or the old ones keep running beside the new |
| 9 | **The folder** (if question 3 is A), by the user with the factory and the nightly stopped: move `~/personal/ff-game` to `~/personal/terminal-fantasy`; `git worktree repair` (or remove and re-add the worktrees); move `~/.claude/projects/-Users-wlmmoor-personal-ff-game` to the new derived name so the memory follows; reinstall the launchd agents; the 8 lines that name `personal/ff-game` here | 7 files here, the rest outside | By hand | Every absolute path held by a running agent, a launchd plist, a worktree's `.git` file, the factory's slots and the sandbox's allowed paths. Done last, in one sitting, with nothing running |
| 10 | **Close-out**: the guard's allowlist is at its permanent form; this plan records what was done and the rulings | 2 | Yes | Nothing |

Order: 1 first (so nothing new arrives during the pass), then 2 to 7 in any order (2 first is the visible win; 4 before 5 and 6 keeps their diffs smaller), 8 and 9 together at the end. Steps 2 to 7 are factory tasks; 8 is a tools-repo task; 9 is the user's.

Total in this repo: about 600 files touched, 24 renamed, 2 new, no behaviour change beyond the storage keys and the displayed name.

## 6. The guard test

`tests/data/renameGuard.test.ts`, in the `play` project (so the per-merge gate runs it), modelled on `tests/data/wipDir.test.ts` and the allowlists of `tests/data/architecture.test.ts`.

- **What it scans.** Every text file of the checkout, walked from the root with a skip list (`node_modules`, `.git`, `dist`, `.claude/worktrees`, `__pycache__`, `assets-src/gen/cache`, `assets-src/gen/out`, `package-lock.json`, binary extensions), and every path name. The walk is bounded by the tree; the target is under 3 s (about 5,800 files), measured in step 1 and recorded in the test's header.
- **What it looks for** (each built in the test from parts, so that the test file does not contain them):
  1. the words, in any case and with a space, a hyphen, an underscore or nothing between them;
  2. the token followed by a number or a roman numeral (`FF1`, `ff1`, `FF6`, `FFIV`), not preceded or followed by a hexadecimal digit, `#` or `0x`, so that colours and hashes do not match; it does match inside identifiers (`ff1Travel`, `steps_ff1_base`, `NON_FF1`);
  3. the token with a known suffix or prefix: `FF-style`, `FFT`, `FFR`, `FFG_`, `FF_`, the storage prefix `ff.`;
  4. the bare token `FF` as a word, in prose files only (`.md`, and comment lines of `.ts`, `.py`, `.sh`), never in map grids;
  5. the folder name and its joined form (`ff-game`, `ffgame`), except the retired scratch path (question 5, ruled A). This also matches the two lock paths (cleaned in step 3), the sibling-worktree examples and the bare folder (step 9) and the parked archive folder's citations (steps 6 and 7): replacement rows 5 and 17, so none of them needs a permanent exemption.
- **The allowlist** `tests/data/renameAllow.ts`: a map from path to the number of matching lines, recorded by `npx vite-node scripts/rename-guard.ts --record` in step 1. The test fails when a file has **more** matches than its entry (a new occurrence), when a file **not** listed has any, and when an entry is **higher** than the file's count or names a file that is gone (so a step must lower the list as it cleans, and the list only shrinks). The failure message names the file, the lines and the replacement table of this plan.
- **Its end state.** After step 7 the map is replaced by a short list of permanent exemptions, each with its reason: the bibliography (`docs/orig-facts/**`, the header of `assets/data/orig-manifest.yaml`), this plan, the retired-path pattern (question 5), and until steps 8 and 9 the lines that name the launchd labels and the folder.
- **What it does not cover.** The tools repo (it gets a copy of the test's patterns as a script in step 8), git history, and classic proper names (question 2).

### Step 1 result (2026-12-24)

Built as planned: `tests/data/renameGuard.test.ts` (play project), the scanner `tests/helpers/renameScan.ts`, the recorder `scripts/rename-guard.ts` and the list `tests/data/renameAllow.ts`. Recorded: **2,659 occurrences in 446 paths** (23 of them path names: 22 files and one folder). The scan takes 0.55 s; the test file about 0.8 s. Nothing was renamed.

- **A count** is a path's matching lines, plus one when its own name matches. A folder is keyed with a trailing slash and counts one. A binary file is read by name only.
- **The recorder**: no argument is the check the test runs; `--list` prints every hit by path and line; `--record` rewrites the list and refuses to raise a count or add a path. `--record --initial` wrote the first list and is not for later steps.
- **Decisions of the step.** (1) Rule 2 reads "a colour or a hash" as: after `#` or `0x`, or inside a run of six or more hexadecimal digits of one case. The plan's "not followed by a hexadecimal digit" would have missed identifiers whose next word starts with A to F (the travel data's dungeon field, for one). The token at the end of a longer word (`diff1`, `BUFF2`) does not count. (2) Rule 3's `T` suffix is also the short name of the fast Fourier transform, so it does not count under `assets-src/audio/` and in `docs/MUSIC_PLAN.md` (5 lines today), which would otherwise need a permanent exemption. (3) Rule 4's comment lines include YAML comments (the data comments of step 6); a YAML grid row (one run of tile characters) is never read. (4) The retired-path exemption covers both forms of replacement row 13 (the scratch folder and its `-assets` sibling under `~/temp/`). A line that names the retired path and the bare folder still counts. (5) The skip list also holds the folders `.gitignore` keeps local to a machine (`assets-src/gen/refs`, `assets-src/preview`, `coverage`, `.vite`, editor and browser-automation folders), so that a local leftover cannot fail the gate, and the list file itself (its keys are the matching paths).
- **For the later steps.** A step that cleans runs `--record` and commits the lowered list with its change. A branch that adds an occurrence fails the gate with the file and the line; the answer is the new wording of section 3, never a raised entry.

### Step 3 result, the variables (2026-12-24)

The environment variables of replacement row 5 were renamed in 14 files, with no fallback to the old names: the world lock's two (`TF_WORLD_LOCK_HELD`, `TF_WORLD_LOCK_TIMEOUT`), the determinism selftest's seed switch (`TF_DET_SELFTEST_SEEDED`) and the yaml parse cache's two (`TF_YAML_CACHE`, `TF_YAML_CACHE_DIR`); `assets-src/gen/hwd/build_jobs.py` now sets `TF_GAME_REPO` where it set the older repo variable. The allowlist went from 2,458 occurrences in 430 paths to 2,426 in 422.

- **Left as they are.** This plan (the inventory and the "old" column name the old variables). The two lock paths under `/tmp` are not renamed by this part: they are machine-wide and need a merge between batches (step 3's "what could break"), so they are their own task.
- **The tools repo** (read only, for step 8). It uses none of the world-lock or yaml-cache names. The older repo variable is read, and wins over `TF_GAME_REPO` when set, in `tfconfig.py` (`game_repo`, and its header), `config.sh`, `factory/fconfig.py`, `hw/webui/classes/figs.py` and `hw/webui/classes/rodcheck2.py`; it is named in the comments or documents of `README.md` (two lines), `hw/handoff/explorer-drive-pipeline.md`, `msr/msr_batch.sh`, `msr/msr_kneel_fit.py`, `msr/msr_smooth.py`, `msr/msr_variants.py`, `packs/build_hero_jobs.py` and `packs/build_monster_jobs.py`. Until that step, a shell that still exports the older variable overrides what `build_jobs.py` sets.

### Step 3 result, the lock files (2026-12-24)

The two machine-wide lock paths of replacement row 5 were renamed: `POOL_LOCK` (`src/progression/questMutateLock.ts`) is `/tmp/tf-quest-mutate.lock` and `LOCK_PATH` (`assets-src/tools/terrain/region.py`) is `/tmp/tf-world-compile.lock`, with the 8 document lines that quote them (`docs/QUEST_PLAN.md`, `docs/WORLD_PLAN.md`, `docs/TEST_SPEED_PLAN.md`, `docs/agents/progression.md`): 10 lines in 6 files (the inventory's "7 files" counted one twice). The guard's allowlist was re-recorded.

- **Left as they are.** This plan (the inventory and the "old" column name the old paths).
- **At the merge.** It lands between batches with no quest `--mutate` or world compile running; an open branch merges mainline before its next such run (step 3's "what could break"). A stale file under the old name in `/tmp` is harmless.

### Step 4 result (2026-12-24)

The 24 paths of replacement row 11 were renamed with `git mv` (the tests as `origX`, the facts folder's six prefixed files without the prefix), and 111 referring files were changed by substitution of the path names only (among them `tests/tiers.ts`, `scripts/play.sh` `QUEST_PATHS`, `scripts/verify.sh`, `AGENTS.md`, the guides and the allowlist's own keys). The allowlist went from 2,659 occurrences in 446 paths to 2,458 in 430.

- **Left as they are.** This plan (sections 2 and 3 name the old paths as the inventory and the "old" column), and the one citation of the retired scratch copy of the facts file in `docs/CLASSIC_GAPS_PLAN.md` (a historical path under the retired folder, not a path of this repo).
- **Test names in prose.** A test cited by its stem in a document (the chest, shop, manifest and item tables' tests) was renamed with its file.
- **The tools repo** (read only, for step 8): `research/steps/stepsenv.py` (cites the steps plan), `research/steps/aggregate.py` and the measuring script beside it (their own work file, which carries the old prefix of the facts folder's dungeon file), and `msr/int.sh` (the grind-fit check's base file: it fails until it names `docs/steps_orig_base.json`).

### Step 5 result (2026-12-24)

Row 10 as written, in code, data and the documents that quote the names: the leg and dungeon field and its two companions, the three worldgen names (the bundle's two fields and the `orig_legs` check, whose report key follows), `ORIG_WALKS`, `ADDED_ENEMIES`. Also, not named in row 10: the manifest's row key and the same column of `tests/data/origTables.ts` (`orig`), the items list beside `ADDED_ENEMIES` (now `ADDED_GEAR`), the selftest's `orig_case`, and local variables and parameters of that name. The step was built on step 4's branch (it was not yet on mainline), so it merges after it. The storage keys and the package name are step 2's and are untouched. The tools repo's `research/steps/` scripts use keys of their own files with the old token (not the game's data): step 8.

### Step 3b result (2026-12-24)

The two machine-wide lock files of replacement row 5 are renamed, with no fallback to the old paths: `POOL_LOCK` of `src/progression/questMutateLock.ts` is `/tmp/tf-quest-mutate.lock` and `LOCK_PATH` of `assets-src/tools/terrain/region.py` is `/tmp/tf-world-compile.lock`. The documents that quote them follow (`docs/QUEST_PLAN.md`, `docs/TEST_SPEED_PLAN.md`, `docs/WORLD_PLAN.md`, `docs/agents/progression.md`); this plan keeps the old names as its inventory. The environment variables of the same row are the other half of step 3 (its own branch).

- **The hazard, as planned.** Both locks are shared by every worktree of the machine: a checkout on the new name and one on the old do not exclude each other. The step merges between batches with no quest `--mutate` and no world compile running, and an open branch merges mainline before its next such run. Neither lock file existed in `/tmp` when the step was built.
- **The tools repo** uses neither path (checked 2026-12-24).

### Step 6 result (2026-12-24)

Rows 7 to 9, 12 and 17's citations, in `src/`, `tests/`, `assets-src/` and the comments of `assets/data/`: 292 files in two commits (source and tests; tools and data), by a scripted substitution on the guard's hit lines, then a read of every changed line. The allowlist went from 2,458 occurrences in 430 paths to 1,262 in 139.

- **Grammar.** An adjectival use takes the possessive ("the original's hit multiplier"), a noun after a determiner is turned round ("every weapon of the original", "a counterpart in the original"), a sentence start is capitalised, and a title in single quotes escapes the apostrophe. A long line was not re-wrapped.
- **Not only comments and titles.** The token also stood in prose strings, which the guard counts, so they changed with it: the detail text of `travelTargets.ts`'s check, a group's reason in `tests/tiers.ts`, the failure messages of worldgen's `gates_orig.py` and `gates_route.py`, an `Approach` note of `world_specs/earth.py`, the Temple of Fiends' header note (`a1/temple.py` and its generated source), five debug-scenario names, two `reason` texts of `quest.yaml`, one `via` text of `world-anchors.yaml` and the `source` text of `orig-travel.yaml` (now a pointer to the bibliography). No test reads any of them. Checked by comparing the token streams of every changed TypeScript and Python file and the parsed data of every changed YAML file.
- **Left in these folders** (55 lines, counted after the merge of step 3 on 2026-12-24; 79 before it): step 2 was not on mainline when this step was built, so the storage keys and the tests that write them (48 lines), the title and the `aria-label` (2 lines) are its; the folder name in one prompt pack is step 9's; `tests/data/wipDir.test.ts` spells the retired scratch folder's name (the exempt pattern); the three bibliography lines of `orig-manifest.yaml`'s header stay for good. The allowlist after that merge: 1,220 occurrences in 128 paths.

## 7. What changes for a player and for the tools

- The title screen, the browser tab and the canvas label read "Terminal Fantasy"; the title screen's subtitle reads "Beyond the Shell".
- Saves, settings and the "controls seen" flag made before step 2 are not read afterwards (new keys, no migration: saves are not preserved yet).
- `TF_GAME_REPO`, `TF_WIP_DIR` and the npm script names do not change. `npm run grind-fit -- --check` takes the renamed base file.
- Nothing in the game's rules, data values, maps or art changes.
