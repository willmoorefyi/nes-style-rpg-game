# Pass CG: close the classic-experience gaps

Status: implemented (2026-11-29; plan rev 2, Momus round 1 REJECT with 7 blocking, round 2 OKAY 4/5). Result at the end. Branch `plan-classic-gaps` from `mainline` 6f79db9c. Implementation runs on the same
branch, one tranche at a time.

## 0. Inputs and scope

- The audit: `~/temp/ff-game/audit-classic-2026-11-28.md`. It was written on a192fe00, before pass S1.
- Its assessment on 6f79db9c: `~/temp/ff-game/classic-gaps/assessment.md`, with a verdict and evidence per claim.
- The NES facts: `docs/orig-facts/facts.md` (written in the retired scratch folder's `classic-gaps/`). Every fact there carries its URL and a VERIFIED /
  SINGLE-SOURCE / UNVERIFIABLE mark. The sources:
  - **DIS**: the commented disassembly (`docs/orig-facts/facts.md`, source DIS).
  - **MECH**: the NES mechanics FAQ (`docs/orig-facts/facts.md`, source MECH).
  - **RND**: the randomizer's table of original chest contents, `ItemLocations.cs` (`docs/orig-facts/facts.md`, where its source key is the randomizer's initials).
  - **FAN**: fandom pages, read through Wayback copies.
  This plan cites them as "facts §n".
- **Scope** (coordinator, 2026-11-29): every gap the assessment marked AGREE or PARTLY, plus its findings N1-N4.
  - Balance shifts follow the standing rule (AGENTS.md "Balance guardrails"). A guardrail never blocks a tranche: it
    is re-baselined minimally, logged in section 13 and reported at the end. Real defects are fixed.
  - Out of scope:
    - the copy-class promotions (the remix);
    - the cosmetic leftovers (title logo art, credits roll, playtest art nits);
    - removing the closed shop rooms (EQ follow-up 12.1).
- **Adopted starting material.** An earlier, inactive run left uncommitted work in `.claude/worktrees/classic-gear`
  and `classic-piranha`, both on 6f79db9c. It was reviewed (section 12) and exported as `/tmp/classic-gaps/gear.patch`
  and `piranha.patch`. The sound parts are applied in CG-2 and CG-10, and section 12 lists what changed.
- **Remix:** `docs/REMIX_MODE_PLAN.md` (an untracked proposal in the main checkout) assumes Classic has no surprise
  rounds. Remix should reuse CG-4's opening-round module (`src/battle/openingRound.ts`) rather than build its own.

## 1. Rules for every tranche

- **Failing first.** Each tranche is two commits, the house pattern of S1-4g:
  - `CG-n (failing first): <what>`: the new tests and their data pins. These tests fail on the parent; every other
    test passes.
  - `CG-n: <what>`: the change. Every test passes, and the gates below pass.
- **Gates per tranche (agent):**
  - `npm run build`;
  - `npm run test:fast -- --maxWorkers=2 --minWorkers=1`;
  - `npx vitest run <touched tests>`;
  - `npm run quest -- --strict` after a change to maps, quest data, `src/progression/**`, field rules or
    enemies / items that the curve reads;
  - for every changed map: its layout script re-run byte-equal (`git diff --exit-code assets-src/maps` after a second
    run) and `build_map.py --check-determinism <id>`;
  - `npm run quest -- --strict --mutate --jobs 6` when a gate row, a keyItemGate or `nonLoadBearing` changes;
  - the gen or audio selftests when their pipeline changes (`python3 -I assets-src/gen/selftest.py`, the audio build's
    verify table).
- **Balance:** every balance file whose inputs the tranche touches is re-run. A bound that trips is re-baselined by the
  3-point rule (rounds: 2) with old -> new in the test name. Each one is logged in section 13.
- **File ceilings:**
  - `BattleStateMachine.ts` 573 / 592, `BattleScene.ts` 542 / 594, `ExplorationScene.ts` 580 / 590,
    `types/index.ts` 440 / 442, `SpellExecutor.ts` 302 / 314 and `Character.ts` 279 are near their ceilings. New logic
    goes into new modules of 250 lines or less, with net additions of 10 lines or fewer in those files.
  - `fileCeilings.test.ts` and `questCeilings.test.ts` stay green.
  - `types/index.ts` grows by at most 2 lines in the whole pass. The mechanism: the new optional fields live in
    `src/types/classic.ts` as `ClassicNpcFields` (`guard`), `ClassicSpellFields` (`learnBy`) and
    `ClassicClassFields` (`maxCharges`). The existing interface lines change to `... extends ClassicNpcFields` and the
    like, which costs 0 lines; the one `import type` line is the only addition. CG-4's `surprise` goes on
    `EnemyRosterFields` in `src/types/enemyRoster.ts`, not on `index.ts`.
  - The line counts above are mainline's plus CG-1's in-progress changes (HEAD: `BattleStateMachine.ts` 571,
    `Character.ts` 278). `Character.ts` has no pinned ceiling.
- **Scratch** stays outside the repo (`/tmp/classic-gaps/`). Browser checks use `?mute=1` on a dev server bound to
  127.0.0.1, stopped after. Screenshots go to `~/temp/ff-game/classic-gaps/`.

## 2. Tranches (ordered by player impact after the foundation)

| # | Tranche | Size | Balance touched |
|---|---|---|---|
| CG-0 | The original's manifest + absence test (the structural fix) | S | none |
| CG-1 | Post-battle statuses per NES; N1 MUTE blocks Item; N4 the paralysis roll | S | multi-battle balance runs |
| CG-2 | The 16 missing gear items of the original and their chests; the Mystic Key room; monster-in-a-box | L | late-game kits and boss tests |
| CG-3 | N2 enemy touch statuses | M | every balance file |
| CG-4 | Surprise / first-strike rounds | M | none (field-only roll; report-only measure) |
| CG-5 | Audio: the missing NES-equivalent tracks, wired by place, vehicle, menu, ending | L | none |
| CG-6 | N3 field poison (every map; the world map on foot only) | S | none (curve has no field HP) |
| CG-7 | The original's per-spell learn lists | M | kits |
| CG-8 | NES charge caps (Knight / Ninja 4) | S | S19+ kits with Kn / Ni casts |
| CG-9 | Confusion: CONF confuses enemies (NES behaviour) | S | Wizard Staff / CONF users |
| CG-10 | Bestiary slot 51: the Piranha (enemy, recolour sprite, river tables, user pack) | M | river zones, curve |
| CG-11 | Close-out: manifest has no pending rows, doc drift, integrator gates | S | none |

Sizes: S is under a day of agent work, M one to two days, L more. The numbering is the implementation order, and the
tranches are independent except that every one shrinks CG-0's pending list.

## 3. CG-0: the original's manifest (structural fix)

**`assets/data/orig-manifest.yaml`.** It has a header `source:` naming MECH, RND and FAN with their URLs (facts
§sources), and these lists:

- `gear`: the original's 80 equippables, 40 weapons and 40 armours, from facts §4 / §13 and the EQ reference yaml.
  - Each row is `{orig: <key>, nes: <NES name>, slot, game: <items.yaml id | [ids]>}`.
  - A row may instead carry `pending: CG-n`.
- `consumables`: Heal (`potion`), Pure (`antidote`), Soft, Tent, Cabin, House.
- `keyItems`: the original's 17 key items, each mapped to the game's renamed id. The renames are noted, e.g. Floater ->
  `levistone`, Tail -> `ordeal_seal`.
- `spells`: the 64 rows `{orig, level, school, game, learnBy: [12 classic ids]}`, from facts §4. `learnBy` is filled
  now, but only CG-7 enforces it.
- `enemies`: the 128 rows `{num, name (PR bestiary), nes, game: <enemies.yaml id> | pending}`, from facts §8. The
  game's re-themes are mapped, e.g. 49 Lich -> `lich` (Rime Sovereign) and 67 Marilith -> `ashen_queen`.
- `music`: the NES tracks (facts §9), each `{nes, title, uses, game: <manifest track id> | shared: <id> | pending}`.
  - `shared` is allowed only for the jingles (key item fanfare, save, HP jingle), with a reason. They are folded into
    existing sfx or none (decision D-CG16).

**`tests/data/origManifest.test.ts`:**

1. The counts: 40 / 40 gear, 64 spells, 128 enemies with nums 1..128 unique, and every NES track of facts §9.
2. Every `game` id exists in its file: `items.yaml`, `spells.yaml`, `enemies.yaml` or `audio-manifest.json` `music`.
   An enemy's `num` equals its manifest row. Every gear `game` id's `GEAR` row in `origTables.ts` names this `orig`
   key.
3. **Absence fails.**
   - A row with neither `game` nor `pending` fails.
   - A `pending` value must be in the test's `PENDING_ALLOWED` set (CG-0: CG-2, CG-5, CG-10). Each tranche removes its
     id from that set, and CG-11 asserts the set is empty.
4. The other direction: every items.yaml gear item maps to a manifest row or sits in `ADDED_GEAR`, the list of the game's
   extra gear (`iron_sword`, `robe`, `rune_knife`, `dragon_claw`, the duplicates). So new gear needs a decision.

The adopted `classic-gear` branch's test of hard-coded classic lists is folded into this data-driven test and
not added as a file. Its chest table moves to CG-2's test.

**Gates:** build and test:fast.

**Failing first:**

- The first commit lands the manifest with the absent rows bare (no `game`, no `pending`). The test is red exactly on
  those rows: the 16 gear rows, enemy 51 and the missing tracks. That is the gap list, shown by the test.
- The second commit marks each of those rows `pending: <its tranche>` and adds the tranche ids to `PENDING_ALLOWED`.

## 4. CG-1: statuses at battle end; MUTE and Item; the paralysis roll

**NES (facts §1, VERIFIED, DIS `ConvertIBAilmentToOB`):**

- Only dead, stone and poison leave a battle. The priority is dead > stone > poison, so a member who is both stone and
  poison keeps stone only.
- Sleep, paralysis (stun), mute, dark and confusion clear. Buffs clear too; they already do (`clearBattleState`).

**Change:**

- `StatusTracker.leaveBattle(knockedOut)` (StatusEffects.ts) keeps `death` > `stone` > `poison` by that priority, as
  one status, and drops the rest, `fear` included.
  - **Dead** means the `death` status **or 0 HP**: a member knocked out by damage carries no `death` status, so
    `knockedOut = currentHp <= 0` makes it keep no other ailment (NES: dead wins).
  - It is called in `BattleStateMachine.finish()` for each party member, next to `clearBattleState()` (+1 line), for
    victory, escape and defeat.
  - It is **not** called from `Character.clearBattleState()`: `dispel` (`spellEffectsLate.ts:184`) calls that in the
    middle of a battle, and must not cure ailments.
- `SaveManager.load` applies the same rule to each loaded member (+1 line), so a pre-CG save does not load a party
  asleep.
- **N1** (MECH: "MUTE status prevents Item and Drink as well"): `itemCast.silenceStops` stops a worn-item cast for a
  silenced hero, and the Item command's consumables follow the same rule. In `BattleListMenus.canOpenItems` the Item
  command is disabled for a silenced actor. A consumable command whose user is silenced at execution says "<name> is
  silenced!" and uses nothing (`executeItemCommand`, +2 lines). This supersedes EQ 7.3's "items work
  under MUTE" (decision D-CG1).
- **N4** (DIS `Battle_PlayerTryUnstun` / `TryWakeup`): a paralysed hero recovers with a flat 25 % per turn
  (`rng() < 0.25`).
  - A sleeping hero **changes** from the current-HP roll to the NES's Max-HP roll: it wakes if rand(0..80) < Max HP
    (`rollWake(maxHp)`).
  - Enemies keep today's current-HP roll for both sleep and paralysis. On the NES, enemy paralysis is 25 / 256 and
    enemy sleep always wakes at once, which is a bug (D-CG2).
  - `TickSubject` gains `isParty`, which `BattleStateMachine.tickSubject` sets for members (0 net lines). The roll is
    `StatusTick.recovers`.

**Tests (failing first):**

- `tests/battle/classicStatus.test.ts`:
  - `leaveBattle` on {sleep, stun, silence, blind, fear} -> none; {poison, sleep, blind} -> poison; {stone, poison} ->
    stone; {death, …} -> death; a 0-HP member with poison and stone -> none;
  - a victory and an escape clear sleep, mute and dark from the party, and poison stays;
  - a mid-battle `clearBattleState` (dispel) leaves sleep and blind alone;
  - MUTE: a silenced hero cannot open Item, and a Potion command for a silenced user says "is silenced!" and uses
    nothing;
  - the rolls: a paralysed hero recovers at rng 0.24 and not at 0.25; a sleeping hero at rand 80 wakes with Max HP 81
    and not with 80, whatever its current HP; an enemy keeps the current-HP roll.
- `tests/systems/saveStatusRule.test.ts`: a save with sleep / silence / blind loads clean, and poison and stone stay.
- `tests/battle/itemCast.test.ts`: the worn-item case under silence flips to "is silenced!".
- **Changed:** the EQ test that pins "an item cast ignores silence" (`grep -rn "silence" tests/battle | grep -i item`)
  flips to the NES rule. Any test pinning a persisted sleep after a battle is updated.

**Balance:** re-run `w_pst` (four refights in a row), `garland` (after N temple battles), `fieldPacing`, `economy` and
`questCurve`. Those runs carry one party through several battles.

## 5. CG-2: the original's missing gear

**The 16 items** (facts §6, §7, §13; the reference yaml):

- `items.yaml` and `origTables.ts` take the adopted rows from classic-gear. Their stats and jobs match the reference.
- Prices are the NES list prices of facts §16 (VERIFIED). They replace the adopted guesses: Were 6000, Rune 5000,
  Dragon 8000, Giant 8000, Bane 60000, Katana 60000, Light Axe 10000, Heal / Mage Staff 25000, Flame / Ice Armor
  30000, Flame / Ice Shield 10000, ProCape 20000, Heal Helmet 20000, Ribbon 2.
- The descriptions stay under 60 characters (`descriptions.test.ts`).

| id | slot | NES stats | jobs | effect |
|---|---|---|---|---|
| were_sword | weapon | 18/15/26 | Fi Kn Ni RM RW | vs `were` |
| rune_sword | weapon | 18/15/27 | Fi Kn Th Ni RM RW | vs `magical` |
| dragon_sword | weapon | 19/15/22 | Fi Kn Th Ni RM RW | vs `dragon` |
| giant_sword | weapon | 21/20/23 | Fi Kn Ni RM RW | vs `giant` |
| bane_sword | weapon | 22/20/37 | Kn Ni RW | battleSpell `bane` |
| katana | weapon | 33/35/38 | Ni | none |
| light_axe | weapon | 28/15/29 | Fi Kn Ni | battleSpell `hrm2`; vs `undead` (MECH, single-source) |
| heal_staff | weapon | 6/0/30 | Ni WM WW | battleSpell `heal` |
| mage_staff | weapon | 12/10/31 | Ni BM BW | battleSpell `fir2` |
| flame_armor | armor | 34/10 | Fi Kn Ni | resist `ice` |
| ice_armor | armor | 34/10 | Fi Kn Ni | resist `fire` |
| flame_shield | shield | 12/0 | Fi Kn Ni | resist `ice` |
| ice_shield | shield | 12/0 | Fi Kn Ni | resist `fire` |
| procape | shield | 8/2 | all but BB / Ma (reference) | none (NES) |
| heal_helmet | helmet | 6/3 | Kn Ni (MECH) | battleSpell `heal` |
| ribbon | helmet | 1/1 | all 12 | resist all 8 categories of the original + the game's holy / dark / water / wind (D-CG4) |

ProCape's jobs: the adopted row lists all 12 classes. The reference says Fi Kn Th Ni RM RW WM WW BM BW, without the
monks. The reference is used.

**Resist semantics (D-CG3).** On the NES a resisted status element only lowers the hit chance (facts §7). The game
keeps EQ 7.2's rule, under which a resisted status misses (the Pixel Remaster's immunity). That rule already governs
ProRing and Aegis. Logged.

**Chests (D-CG5).** The NES floors are RND's (facts §10). Each placement is a new chest in a carved dead-end nook,
adopted from classic-gear where the floor matches, or else a swap of an existing consumable chest on that floor. A
swap takes a new chest id, so a new `CHEST_*` flag, as in EQ D-EQ10.

The `key` column is the literal chest key passed to the script's `chest(...)` helper, or the literal `id` of an
appended NPC dict. Each script prefixes its keys the way it does today (e.g. `ice_common.chest("fir_d2_b1_...")`), and
the flag is the id upper-cased. A swap **replaces** the old key with the new one, so the old id and its flag are gone
(D-EQ10). `tests/data/origChests.test.ts` pins the compiled id, cell, item and flag of each row.

| # | item | NES floor | map (script) | cell | key | how |
|---|---|---|---|---|---|---|
| C1 | were_sword | ToF, Mystic Key room | temple-of-fiends (`a1/temple.py`) | (13, 11) | `chest_were_sword` | adopted: new key room |
| C2 | rune_sword | ToF, Mystic Key room | temple-of-fiends (`a1/temple.py`) | (16, 11) | `chest_rune_sword` | adopted |
| C3 | dragon_sword | Dwarf Cave, locked room | dwarf-hall (`earth/dwarf.py`) | (40, 14) | `chest_ert_o_hall_dragon_sword` | adopted (no key door; the hall is S10, after the key) |
| C4 | giant_sword | Gurgu B2 | gurgu-b2 (`fire/gurgu_upper.py`) | (52, 2) | `gallery_giant_sword` | adopted |
| C5 | flame_shield | Gurgu B4 | gurgu-b4 (`fire/gurgu_lower.py`) | (31, 2) | `maze_flame_shield` | the adopted nook; the item swapped; no guard |
| C6 | flame_armor | Gurgu B5 | gurgu-b5 (`fire/gurgu_lower.py`) | (1, 13) | `court_flame_armor` | the adopted nook; the item swapped |
| C7 | ice_shield | Ice Cave B1 | ice-cavern-b1 (`fire/ice_b1.py`) | (46, 8) | `fir_d2_b1_pocket_east` -> `fir_d2_b1_pocket_east_shield` | swap of a hi_potion |
| C8 | ice_armor | Ice Cave B3, "guarded by Frost Dragons" | ice-cavern-b3 (`fire/ice_b3.py`) | (10, 41) | `fir_d2_b3_landing` -> `fir_d2_b3_landing_armor` | swap of a hi_potion; `guard: [white_dragon]` (D-CG6) |
| C9 | heal_staff | Ordeals 3F | citadel-3f (`ordeal/citadel.py`) | (22, 19) | `niche_east` -> `niche_east_staff` | swap of an ether |
| C10 | ribbon | Waterfall | waterfall-cave (`water/waterfall.py`) | (41, 21) | `drip_ribbon` | adopted |
| C11 | ribbon | Sea Shrine B4 | sea-shrine-b4 (`water/shrine_b4.py`) | (14, 28) | `b4_nook_ribbon` | the adopted nook; the item swapped |
| C12 | light_axe | Sea Shrine B4 | sea-shrine-b4 (`water/shrine_b4.py`) | (20, 46) | `b4_carrel_axe` | the adopted nook; the item swapped; no guard |
| C13 | light_axe | Sea Shrine B2 | sea-shrine-b2 (`water/shrine_b2.py`) | (42, 10) | `b2_infirmary` -> `b2_infirmary_axe` | swap of a hi_potion |
| C14 | mage_staff | Sea Shrine B2 | sea-shrine-b2 (`water/shrine_b2.py`) | (12, 38) | `b2_ossuary` -> `b2_ossuary_staff` | swap of a phoenix_down |
| C15 | heal_helmet | Mirage 1F | mirage-1f (`wind/mirage_floors.py`) | (40, 12) | `store_north` -> `store_north_helmet` | swap of a hi_potion |
| C16 | heal_helmet | Sky 1F | sky-castle-1f (`wind/sky_lower.py`) | (16, 37) | `chandlery_a` -> `chandlery_helmet` | swap of a hi_potion |
| C17 | bane_sword | Sky 1F | sky-castle-1f (`wind/sky_lower.py`) | (23, 37) | `loft_a` -> `loft_sword` | swap of an ether |
| C18 | ribbon | Sky 2F | sky-castle-2f (`wind/sky_lower.py`) | (10, 18) | `bridge_ribbon` | adopted (was a cabin) |
| C19 | katana | Sky 3F | sky-castle-3f (`wind/sky_upper.py`) | (12, 24) | `copy_room` -> `copy_room_katana` | swap of a hi_potion |
| C20 | procape | Sky 3F | sky-castle-3f (`wind/sky_upper.py`) | (25, 24) | `instrument_a` -> `instrument_cape` | swap of an ether |
| C21 | katana | ToF revisited, fire floor | past-temple-2 (`past/past_upper.py`) | (41, 26) | `cross_east_vestibule` -> `cross_east_katana` | swap of an ether |
| C22 | procape | ToF revisited, fire floor | past-temple-2 (`past/past_upper.py`) | (3, 28) | `cross_west_cape` | adopted (was a Soft); no guard |

**Maps changed by CG-2 (16):** temple-of-fiends, dwarf-hall, gurgu-b2, gurgu-b4, gurgu-b5, ice-cavern-b1,
ice-cavern-b3, citadel-3f, waterfall-cave, sea-shrine-b2, sea-shrine-b4, mirage-1f, sky-castle-1f, sky-castle-2f,
sky-castle-3f, past-temple-2.

**Their scripts (14):** `a1/temple.py`, `earth/dwarf.py`, `fire/gurgu_upper.py`, `fire/gurgu_lower.py`,
`fire/ice_b1.py`, `fire/ice_b3.py`, `ordeal/citadel.py`, `water/waterfall.py`, `water/shrine_b2.py`,
`water/shrine_b4.py`, `wind/mirage_floors.py`, `wind/sky_lower.py`, `wind/sky_upper.py`, `past/past_upper.py`.

**New chests: 9** (C1-C6, C10-C12, in carved dead-end nooks). The other 13 are swaps.

**Changes from classic-gear's placements:**

- Its `ice_b2.py`, `shrine_b1.py`, `citadel-1f`, `mirage-2f` and `sky-castle-4f` edits are dropped: those are not the
  RND floors.
- Four of its five guards are dropped: they were unverified.

**The Mystic Key room (C1 / C2)** is adopted: `a1/temple.py`'s treasury and its `keyItemGate` (`mystic_key`,
`permanent: false`).

- The gate guards optional loot only. The mutation suite's generic element for it would be uncaught, so it gets a
  `nonLoadBearing` entry on S0, the stage whose `maps` hold the temple (quest.yaml:31). It uses the non-overworld
  form, as S0's existing temple entries do: `{map: temple-of-fiends, kind: gate, at: [14, 12], reason: "the Mystic
  Key room holds optional loot (Were and Rune Sword)"}`. The tranche then runs `--mutate`. If the full run reports
  the element caught, the entry is dropped (an unused entry is itself a failure in `--mutate`, logged).
- Whether `temple-of-fiends` is generated: `a1/temple.py` writes it on 6f79db9c; AGENTS.md's "still hand-written" line
  is stale and is fixed in CG-11.

**Monster-in-a-box (D-CG6).** The adopted `guard` field is kept for C8 only:

- the schema check (`schemaValidation.ts`), the type (`ClassicNpcFields.guard` in `src/types/classic.ts`);
- `fieldRulesNpc.guardFlagOf`, `FieldNpcActions.startGuardFight` / `openChest`, the cross-file check;
- `tests/systems/guardedChest.test.ts`.

The verifier ignores guards (battles are assumed winnable, as for every other fight), so no proof changes. The guard
reads as the original's fixed encounter by the Ice Armor.

**Kits (D-CG7).** `kitSources.test.ts`'s D-EQ11 rule decides. Each new item becomes a `found` entry in a kit where the
rule admits it: it sits in a chest on the stage's maps or an ancestor's, and it ranks strictly before that slot's
`gear`. Examples: Katana for the Ninja from S28, Flame / Ice Armor for the Warrior from S15 / S16. The Ribbon's
DEF 1 never ranks, so it enters no kit, and its effect is measured report-only in `chaos.test.ts` (a "ribbons"
variant, not pinned).

**Tests (failing first):**

- `tests/data/origChests.test.ts` gains C1-C22: the item at the map and cell, the chest id and flag, and the guard.
- `origItems.test.ts` gets the rows through `GEAR`, and its resist list gains dark / water / wind (adopted).
- `guardedChest.test.ts` and the schema and cross-file cases are adopted.
- CG-0's manifest drops `pending: CG-2`.
- `tests/scenes/ribbonResist.test.ts`: a Ribbon wearer is missed by SLEP, BANE, BRAK and RUB, and halves FIR2.
- `itemCast` tests for HEAL (Heal Staff and Heal Helmet), FIR2, HRM2 and BANE.

**Gates:**

- `quest --strict` and `--mutate` (the keyItemGate);
- the 16 changed maps re-generated byte-equal (a second run of the 14 scripts) and determinism-checked;
- `orig-travel.yaml`'s chest counts: the 9 new nook chests are inside its `chestsSlack`; if one trips, it is
  re-baselined and logged.
- Balance: re-run `w_fir_d1`, `w_fir_d2`, `w_ord_o`, `w_wat_d`, `w_wnd_d2`, `w_pst`, `chaos` and `questCurve` (the
  kits change).

## 6. CG-3: enemy touch statuses (N2)

Today 39 enemies carry `attackStatus`, one status each, (from the bestiary spec), but it is display-only (`enemyRoster.ts:13`).

**NES rule** (facts §14, VERIFIED, DIS bank_0C `DoPhysicalAttack`):

- Only enemy attacks on heroes inflict a status.
- The chance is `c = max(1, (resisted ? 0 : 100) − hero magic defence)`. The status applies when
  `rand[0, 200] ≤ c`; a roll of 200 never applies. Here a protected hero is missed outright (below), so the formula
  used is `c = max(1, 100 − hero magic defence)` for an unprotected hero.
- It applies at once. Sleep, paralysis and stone also cancel the hero's queued command for the round. A death touch
  sets HP to 0.
- **The NES bugs are not copied (D-CG17).** The NES rolls on every swing after the first connecting one, misses
  included, and it takes the enemy's weakness byte as the attack element.
- **Here:**
  - one roll per connecting hit;
  - the protection category is the status's own: `status` for sleep / stun / blind, `poison_stone` for poison /
    stone, `death` for death;
  - a protected hero is missed (D-CG3), so the Ribbon, the Aegis and the ProRing work as their descriptions say.
    This deliberately changes one NES case: the Mindflayer's death touch has no element on the NES, so no armour
    lowers it (facts §7). Here the ProRing and the Ribbon block it (D-CG17).

**Change:** a new module `src/battle/attackStatus.ts` (250 lines or less):

- `rollAttackStatus(target, status, rng)` is called once per connecting hit from the enemy physical-attack path (+3
  lines in the attack resolution).
- Protection: the hero's `hasTempResist` of the status's category (`status` for sleep / stun / blind, `poison_stone`
  for poison / stone, `death` for death), as with spells.
- Messages: "<Hero> is poisoned!" and the like.
- `ATTACK_STATUSES` comment: "enforced since CG-3".

**Tests (failing first):** `tests/battle/attackStatus.test.ts`:

- the formula at its edges (MDEF 0 / 99 / 120, with the floor at 1);
- one roll per connecting hit;
- a sleep / stun / stone touch cancels the hero's queued command;
- no roll on a miss;
- Ribbon / Aegis / ProRing block their category;
- stone and death take the hero out of the fight.

`bestiaryInfo` still shows the list.

**Balance:** every balance file is re-run. This is the largest shift of the pass: the cockatrice stone touch, the
ghoul and wight paralysis, the sorcerer's death touch. Each trip is re-baselined and logged (standing rule).
`questCurve` wipes are re-measured too.

## 7. CG-4: surprise and first strike

**NES** (facts §2, VERIFIED, DIS bank_0C plus MECH):

- No-run battles are never checked.
- Otherwise `S = (leader AGI + LUCK) / 8` (party slot 1) and `V = rand[S, 100] + S − rate`, floored at 0.
  - V ≤ 10: the party is surprised. It enters no commands in round 1, and the enemies act.
  - V ≥ 90: the party strikes first. The enemies skip round 1, and Run always succeeds in that round.

**Data:** `enemies.yaml` gains `surprise:` on the enemies of MECH's non-default formations (facts §2):

| Rate | MECH formation (NES names) | Game ids | Mapping |
|---|---|---|---|
| 27 | Tigers | lesser_tiger (TIGER), sabertooth (SaberT) | PR bestiary names (facts §8) |
| 27 | Scorpions | scorpion (SCORPION) | as above |
| 27 | Trolls | troll (TROLL), sea_troll (SeaTROLL) | "Trolls" read as both; an extrapolation |
| 27 | Hydras | hydra (HYDRA), fire_hydra (R.HYDRA) | as above |
| 27 | Medusas | medusa (MEDUSA), earth_medusa (GrMEDUSA) | as above |
| 27 | Catmen | weretiger (CATMAN) | PR "Weretiger" is the NES CATMAN |
| 27 | Saurias | basilisk (SAURIA) | PR #82 |
| 27 | Bulls | minotaur (BULL) | PR #39 |
| 30 | formation 65: Caribes, Gators, Ochu | piranha (CARIBE, added in CG-10), crocodile (GATOR) | facts §11 |
| 33 | WrWolves | werewolf (WrWOLF) | |
| 33 | Ochos, NaOcho | ochu (OCHO), neochu (NAOCHO) | |
| 33 | the Wizards | piscodemon (WIZARD, the aquatic one in facts §11's list) | not the Mindflayer (NES SORCERER) |
| 55 | Spiders | tarantula (SPIDER) | "Scum" in that formation is not mapped (unsure of the PR name) |
| 55 | Arachnids | black_widow (ARACHNID) | |
| 55 | Cerebus, WzOgre | hellhound (CEREBUS), ogre_mage (WzOGRE) | |
| 75 | Mages, Fighters, WarMech | dark_wizard (MAGE), dark_fighter (FIGHTER), warmech (WarMECH) | the mixed GrImp + WrWolf + Giants formation is not per enemy, so not mapped |
| 90 | Shadows | shadow (SHADOW) | |

A formation's rate is the highest rate among its enemies, with a default of 4 (D-CG8). The rows above are the
mapping log (D-CG18). The Piranha's `surprise: 30` is added with the Piranha in CG-10; CG-4's test pins the other
rows.

**Code:** a new `src/battle/openingRound.ts`:

- `rollOpening(leader, rate, rng): 'normal' | 'surprised' | 'first'`.
- `formationRate(enemies)`.
- The round-1 rules: `skipsPartyCommands`, `skipsEnemyTurns`, `runAlwaysSucceeds`.

`BattleTrigger` rolls for a random battle with `canRun !== false`, never for a scripted, boss or guard fight. It
passes `BattleConfig.opening` (+1 line in that interface). Then:

- `BattleStateMachine.prepareRound` reads it for round 1 only (+6 lines).
- `BattleScene` shows "Monsters strike first!" or "Chance to strike first!" before round 1, through the existing
  message path (+3 lines).
- The Boosts' Escape On stays as it is (certain run).
- The balance sims build `BattleStateMachine` directly with no `opening`, so they are unchanged. A report-only line in
  `fieldPacing.test.ts` prints the measured ambush and first-strike rates of the act-1 party.

**Tests (failing first):** `tests/battle/openingRound.test.ts`:

- the formula at S = 1 / 5 / 12 and rates 4 / 27 / 90 against facts §2's table (seeded rng sweep);
- no roll in no-run battles;
- a surprised round has no party commands;
- in a first-strike round no enemy acts and Run succeeds;
- round 2 is normal.

`tests/scenes/openingMessage.test.ts` checks the scene message.

## 8. CG-5: audio

**NES** (facts §9): the world map picks its track by vehicle, and every other map by tileset.

**New tracks:** original compositions in the house style, made with the existing generators (`assets-src/audio/`
`music.py` and `instruments.py`; no external assets, no copies of the NES melodies). They go in new files of 250
lines or less: `songs_travel.py` (ship, airship), `songs_caves.py` (cave, volcano), `songs_halls.py` (castle,
temple), `songs_heights.py` (sky, past) and `songs_story.py` (opening, ending, menu). A song is 40-55 lines today, so
two or three fit one file.

| id | NES role | where (game) |
|---|---|---|
| `ship` | Ship | overworld, ship mode |
| `airship` | Airship | overworld, airship mode (top-down and Mode 7) |
| `castle` | Cornelia Castle | `cornelia-castle*`, `elfheim-castle*`, `western-keep-*`, `citadel-*` |
| `cave` | Matoya's Cave | `matoya-cave`, `ice-cavern-*`, `waterfall-cave`, `dwarf-hall`, `sage-cave`, `cardia-deep` |
| `volcano` | Gurgu Volcano | `cavern-earth-*`, `gurgu-*`, `giant-tunnel` |
| `dungeon` (kept) | Dungeon | `marsh-cave-*`, `mirage-*` |
| `temple` | Temple of Chaos | `temple-of-fiends`, `sea-shrine-*` |
| `sky` | Floating Castle | `sky-castle-*` |
| `past` | ToF revisited | `past-temple-*`, `past-chaos` |
| `opening` | Opening Theme | the bridge cutscene `a1_bridge_finished` |
| `ending` | Ending Theme | the end card / epilogue |
| `menu` | Menu Screen | the field menu |

**Kept:** `town` (every town), `shop` (shops, inns and clinics, as on the NES), `title` (Prelude), `battle`, `boss`
(a remake-style addition; the NES has no boss track; kept, D-CG9), `victory`, `gameover`. The jingles (key item
fanfare, save, HP) map to existing sfx or none (D-CG16, manifest `shared`).

**Wiring:**

- **The table.** `assets/data/music-map.yaml` holds globs from map id to track, in NES order. A pure module
  `src/scenes/exploration/fieldMusic.ts` resolves `trackFor(mapId, mode, mapMusic)`: on the overworld by mode (walking
  and canoe `overworld`, ship `ship`, airship `airship`), else the table's first match, else the map's own `music`.
- **One place decides.** `ExplorationScene.update` resolves `trackFor(currentMapId, game.fieldMode, map.music)` each
  field frame and calls `playMusic` only when the resolved id differs from the last one played. It is cheap, the same
  pattern as `refreshNpcPresence`. This catches every mode write, including airship take-off and landing
  (`FieldVehicles.confirm`), `restore()` and `sync()`, and a load in a vehicle (`enter` before the restore).
  `playMapMusic` uses the same resolver, and `onResume` resets the remembered id so the field track comes back after a
  battle, a menu or a cutscene. Net about +4 lines in ExplorationScene (580 -> 584, ceiling 590).
  - The table, not the 100-odd map sources, picks the track, so no map recompiles (D-CG10).
  - A test checks that every compiled map resolves to a manifest track and that the NES groupings hold.
- **Cutscenes.** A new step `music` (`{type: music, id}`) is added to `CutsceneManager` and `CutsceneRegistry`
  (validated, unknown id logged). The bridge cutscene and the ending cutscene use it, and the end card's host plays
  `ending`. When a cutscene ends, the field's per-frame resolver plays the map track again: the remembered id is reset
  at the cutscene's end. The resolver is held while the end card shows (`endCard.visible`), so `ending` keeps playing until the card returns
  to the title; a test pins `ending` still playing with the end card up.
- **The field menu.** `FieldMenuScene.enter` plays `menu`. The return to the field already re-plays the map track
  (`onResume` -> `playMapMusic`).
- **Assets.** `audio-manifest.json`, `audio.MUSIC_NAMES` and `assetCoverage.test.ts`. The builds are checked by
  `build_audio.py`'s verify table: loop seam, peak / RMS, the theory check. A second build must be byte-equal, or else
  its determinism is logged as the encoder's.

**Tests (failing first):**

- `tests/scenes/fieldMusic.test.ts`:
  - the table, the vehicles and the fallback;
  - a field scene case each for airship take-off, landing, a save loaded in airship mode and one loaded in ship mode
    (the right track at the first frame);
  - no `playMusic` call on frames where the id is unchanged.
- `tests/data/musicMap.test.ts`: every map resolves, and the groupings hold.
- `tests/systems/cutsceneMusic.test.ts`.
- The `FieldMenuScene` music case.
- CG-0's music rows drop `pending: CG-5`.

**Browser check:** the ship, airship, castle and ending tracks change audibly. With `?mute=1` the check reads
`AudioManager`'s current track id through `window.__trace` / a dev probe.

## 9. CG-6: field poison (N3)

**NES** (facts §15, VERIFIED, DIS bank_0F `MapPoisonDamage`):

- A poisoned living member loses 1 HP per completed step and never drops below 1.
- It applies on every standard map: towns, castles, dungeons.
- On the world map it applies only on foot, never in the canoe, the ship or the airship.

**Change:**

- A pure `src/systems/fieldPoison.ts` `stepPoison(party, onWorldMap, mode)`, called on `playerMove` (+2 lines in
  `ExplorationScene` or its move host).
- A Boost does not change it.
- No message (the NES has none). The HP bar shows the change.

**Tests (failing first):** `tests/systems/fieldPoison.test.ts` (1 HP per step, floor 1, the fallen untouched, only
poisoned members) and a field scene case.

## 10. CG-7: per-spell learn lists; CG-8: charge caps; CG-9: confusion

### CG-7

- `spells.yaml` gains `learnBy: [classic ids]`, the 64 rows of facts §4 (MECH plus SW, the two RPGC conflicts settled
  for MECH).
- `canLearn(c, spell)`: `spellLevels` still applies, and `learnBy` must include `c.classData.copyOf ?? c.classData.id`
  (copy classes derive, D-EQ4).
- The magic shop's "Learn:" line follows.
- Spells already learned in a save are kept (D-CG11).
- Kits whose spells a class may no longer learn lose them. The learnability check is `gearBands.test.ts:88-99`, which
  covers the town kits through `spellLevels`. It switches to `canLearn`, and a new case in
  `tests/data/spellLearnLists.test.ts` covers every kit row of `kits.yaml` (town and stage kits): every kit spell is
  learnable by its row's class.
- Tests: `tests/data/spellLearnLists.test.ts` (the 64 rows equal the manifest's `learnBy`; RW cannot learn CUR4; BM
  cannot learn WARP; RM learns SLO2) and the class-copy tests (learn lists equal their source's).
- Balance: the kits that changed are re-run.

### CG-8

- NES (DIS bank_0B): Knights and Ninjas cap at 4 charges per level; every other class caps at 9.
- `classes.yaml`: the Knight's and Ninja's `spellCharges` rows are clamped to 4, as are their copies, through
  `copyOf`.
- `SpellCharges.maxChargesFor` reads a class `maxCharges` (default 9) through `copyOf` (net +3).
- A loaded save clamps the current charges to the max (the existing min).
- The NES gain schedule (+1 per odd level from L15, only after the class change) is not modelled: the game's rows
  clamped to 4 stand (D-CG12).
- Tests: `tests/entities/chargeCaps.test.ts`:
  - a Knight at L50 has 4/4/4 charges, and a Ninja 4/4/4/4;
  - a White Wizard at L50 keeps 9 per level;
  - a copy class follows its base through `copyOf`;
  - a save with Knight charges 9/8/7 loads as 4/4/4.
- Balance: the S19+ kits (`chaos_forms` has KNGT and NINJ) and `chaos.test.ts` are re-run.

### CG-9

NES (facts §3):

- CONF is black L4, accuracy 64 (game 48), element Status, all enemies.
- A confused enemy has a 25 % chance per turn to recover; otherwise it casts FIRE on a random monster, itself
  included.
- It clears at battle end. Heroes cannot be confused.

**Change:**

- `StatusEffect` gains `confuse`.
- CONF's `effect` becomes `status_confuse`, with accuracy 64 (spells.yaml).
- `PROTECT_OF_STATUS.confuse = 'status'`.
- A new `src/battle/confusion.ts` holds `confusedEnemyTurn(enemy, enemies, rng)`. It returns a `BattleCommand`: either
  a FIRE cast on a random member of the enemy's own side, or a "came to its senses" message and the status removed.
  It is called where the enemy AI picks its command (+3 lines).
- A hero with `confuse` (debug only) acts normally (NES).
- The reserved fx overlay `confuse` is wired in `status-visuals.yaml`.
- The Wizard Staff's CONF follows.
- **The NES bug is not copied:** the last enemy killing itself ends the battle at once (D-CG13).

**Tests:** `tests/battle/confusion.test.ts`:

- recovery at rng 0.24 (recovers) and 0.25 (stays confused);
- the FIRE target is drawn from the enemy's own side, which can be the enemy itself;
- a sleeping or paralysed confused enemy takes the sleep / stun check first and does not roll confusion (facts §3);
- the last enemy killing itself ends the battle at once;
- CONF's accuracy is 64 and its effect `status_confuse`;
- confusion clears at battle end (CG-1's `leaveBattle`).

**Balance:** none of the balance policies cast CONF, so re-run `chaos` and `w_pst` for safety only.

## 11. CG-10: the Piranha (bestiary slot 51); CG-11: close-out

### CG-10

The adopted classic-piranha work:

- the `red_piranha` palette-swap variant `{id: piranha, hue: 150, sat: 0.22, val: 1.1}` in `monsters.yaml`, 0 images;
- the river and tarn table rows in `fire_tables.py`, `world_water_zones.py` and `wind/world_sites.py` (the canoe
  zones: NES Caribes are river-only, facts §11);
- bestiary `river`;
- the bestiary / roster / asset-coverage test updates (128 / 128);
- the ROSTER_PLAN row.

**Changed from it:**

- **NES stats** (facts §11): HP 92, ATK 22, ACC 23, 1 hit, DEF 0, EVA 72, MDEF 68, 240 XP, 20 G. Weak to lightning,
  resists fire and earth, no family (the adopted row had HP 48 and `aquatic`; D-CG14).
- **The user's ruling of 2026-11-15** ("cut for now") is superseded by the coordinator's 2026-11-29 instruction to fill
  slot 51 (logged).

**Atlas:**

- `build_assets.py monsters_ai` is re-run. The pages repack: monsters-ai-*.png and the json, per the
  NEW_MONSTER_GUIDE checks (frame rects byte-equal by rect for unchanged sprites).
- The EF smoothing rule applies to new or regenerated approved sheets, not to a variant. `efSmoothRule.test.ts` is
  checked, and if it asks, the variant follows red_piranha's entry.

**The user pack** goes in `$TF_WIP_DIR/packs/piranha_pack/` (its README and prompt: `terminal-fantasy-tools/specs/piranha_pack/`), as `user_packs2/<id>/`:

- `current_x2.png` (the variant's idle at x2);
- `poses_reference.png` (red_piranha's four poses recoloured by the variant's swap, enlarged);
- `prompt.txt` (the ROSTER_PLAN design: a small silver-green piranha, needle-tooth underbite; the house wording);
- `README.md` (how `monster_user.py cut / approve` imports it).

No art is generated.

**Result (2026-12-02, branch `ef-piranha`):** the user's render (`~/temp/chatgpt enemies/piranha_battle_sprite_sheet.png`,
576x88, idle / attack / hurt / kneel) is the approved Piranha: imported by `monster_user.py` (s = 1.0, small frame
100x80, floating, the hurt lifted 3 px to the bottom margin; 40 -> 16 colours, mean error 16.6), its own
`monsters.yaml` entry (`size: small`, `floating: true`, `body: swimmer`), a translation-only rig on red_piranha's
recipe, locked; the variant is dropped. The red piranha is shown at 2.5 so it stays the bigger kin (see AGENTS.md).

**The world:**

- `world.py` is re-run for the overworld zone tables, then the world is **always compiled**: `build_map.py overworld`,
  under the world-compile lock, alone on the machine. The runtime reads the compiled `assets/maps/ai/overworld.yaml`,
  which holds the zone tables. The chunk-digest mode should repaint about 0 chunks.
- A second run of `world.py` and the compile leaves `git diff --exit-code assets assets-src/maps` clean.
- A test reads the compiled overworld's canoe zones (`wat_streams`, `fir_rivers`, `wnd_tarns`) and finds `piranha`.
- **Group size:** the adopted tables use 3-6 Piranhas. NES formations hold 0-4 (facts §11), so the groups become 2-4,
  logged as D-CG19.
- The Piranha gets `surprise: 30` (CG-4's table).
- `build_map.py --check-determinism --changed overworld`, `mode7_atlas.py --check-determinism overworld`.
- `quest --strict`.
- The curve reads the river zones, so `questCurve` and `grind-fit --check` are re-run, and any trip is re-baselined and
  logged.

**Tests:** the adopted ones, `rosterData` (nums 1..128 contiguous, adopted), and CG-0's manifest without `pending:
CG-10`.

### CG-11

- `PENDING_ALLOWED` is empty.
- Doc drift:
  - AGENTS.md: the BasicAI / KeyItemGateSystem directory-map fix (in the plan commit); the temple "hand-written" line;
    the music, opening-round, confusion, touch-status, field-poison, learn-list and charge-cap notes;
  - `PROGRESS.md`'s stale metrics;
  - `EQUIP_ORIG_PLAN.md` 12.2 marked done.
- The result section of this plan is filled in.
- **Integrator gates on the branch:**
  - `npm run quest -- --strict --mutate --jobs 6`;
  - `npm run quest -- --strict --only c --from-reset`;
  - `npm run test:full`;
  - re-running every changed layout script and `world.py`, then `git diff --exit-code assets assets-src/maps`.

## 12. Review of the adopted work

| From | Kept | Changed or dropped | Why |
|---|---|---|---|
| classic-gear `items.yaml` / `origTables.ts` 16 rows | stats, jobs, effects, descriptions | prices -> facts §16; ProCape jobs -> reference | the prices were guesses; MECH and the reference disagree with the 12-class ProCape |
| classic-gear guard mechanism + tests | all | used on C8 only | four of the five guards are unverified; the Ice Armor is "guarded by Frost Dragons" |
| classic-gear chest edits | temple key room, dwarf hall, gurgu-b2, gurgu-b4/b5 nooks, waterfall, shrine-b4 nooks, sky-2f, past-2 | ice_b2, shrine_b1, citadel-1f, mirage-2f, sky-1f katana, sky-4f bane dropped; the gurgu-b4/b5 and shrine-b4 items re-assigned | RND floors (facts §10) |
| classic-gear's classic lists test | its lists | folded into the CG-0 manifest test | data-driven, covers enemies and music |
| classic-gear AGENTS.md | none | dropped | it reverted the BasicAI / KeyItemGateSystem fix |
| classic-piranha variant, zones, tests, ROSTER_PLAN | all | stats -> NES; family none | facts §11 |
| classic-piranha atlas pages | none (rebuilt) | rebuilt here | the pages depend on the build order; never hand-merge |
| classic-piranha AGENTS.md | none | dropped | the same revert |
| classic-piranha `assets-src/preview/` | none | dropped | scratch |

## 13. Decisions log

| # | Decision | Why |
|---|---|---|
| D-CG1 | MUTE blocks the Item command and worn-item casts (supersedes EQ 7.3) | MECH (facts §6) |
| D-CG2 | Hero paralysis 25 %/turn; enemy sleep and paralysis rolls kept | NES enemy sleep is a bug |
| D-CG3 | A resisted status misses (EQ 7.2, Pixel Remaster-style), not the NES's lowered odds | consistency with ProRing / Aegis |
| D-CG4 | Ribbon also resists the game's extra elements (holy, dark, water, wind) | "all elements" |
| D-CG5 | Chest placements C1-C22 on RND's floors; new nooks or consumable swaps | facts §10 |
| D-CG6 | Monster-in-a-box kept for the Ice Armor only (`white_dragon`) | the only verified guard |
| D-CG7 | New gear enters kits only by the D-EQ11 rule; the Ribbon's effect is report-only | the kit rule is the honest party |
| D-CG8 | Formation surprise rate = the highest `surprise` of its enemies, default 4 | the game's tables are not NES formations |
| D-CG9 | The `boss` track is kept | remake-style; the NES has none |
| D-CG10 | Field music by a glob table, not per-map `music` | no map recompiles |
| D-CG11 | Learned spells in old saves are kept | no loss on load |
| D-CG12 | Kn / Ni charge rows clamped to 4; the NES gain-after-promotion schedule is not modelled | cap is the claim; the table model stays |
| D-CG13 | Confusion's last-enemy hang bug is not copied | a bug |
| D-CG14 | The Piranha has NES stats and no family | facts §11 |
| D-CG15 | The 2026-11-15 cut of slot 51 is superseded by the coordinator's 2026-11-29 instruction | scope |
| D-CG17 | Touch statuses: one roll per connecting hit, with the status's own protection category; the NES swing-after-hit and weakness-as-element bugs are not copied | bugs |
| D-CG18 | The surprise-rate mapping, NES formation -> game ids, is section 7's table; the extrapolations are marked there | the game's tables are not NES formations |
| D-CG19 | Piranha groups of 2-4 (NES 0-4), not the adopted 3-6 | facts §11 |
| D-CG20 | Item stats follow the EQ reference yaml (e.g. Katana crit 38), as every EQ row does; MECH lists 30 | one source for all gear (`origTables.ts`) |
| D-CG21 | The Rune Sword is strong vs `magical` only (MECH: Magical and Mage) | the game has no `mage` family |
| D-CG16 | The NES jingles (key item, save, HP) are not new tracks | minor; `shared` in the manifest |

| D-CG22 | The original's learn lists bind the 12 classic classes and their copies; the other homage classes (bard, tinker, ...) keep the level rule | The original has no list for them |
| D-CG23 | The balance replays' inn clears every status and a stoned member sends the party to it, as the game's inn does (`questCurve`, `fieldCampaign`) | without it CG-3 counted 5.7 wipes per S11 run, a model gap, not the game's |
| D-CG24 | A party all fallen or stone is defeated | NES rule; CG-3's stone touches made it reachable (a real defect fixed) |
| D-CG25 | The audio `.ogg` bytes differ between builds (Ogg stream serial); the decoded PCM is identical | the existing tracks behave the same |
| D-CG26 | No `wnd_tarns` zone exists on the S1 world, so the Piranha rolls in `wat_streams` and `fir_rivers` | world data |
| D-CG27 | The CG-4 rates are reported, not pinned (a warrior leader at rate 4: ambushed 13 % at L1, 9.2 % at L10, 3.2 % at L20, 0 % from L30 on; first strike 8 / 10.2 / 13.7 / 16.1 %; a thief leader at L20: 0 / 33.3 %) | the balance sims build battles directly and never roll |

Balance re-baselines (standing rule; each at least 3 points from its measured value):

| Tranche | Test | Was | Measured | Bound now | Why |
|---|---|---|---|---|---|
| CG-1 | none | | | | every balance file passed unchanged |
| CG-2 | w_ert_d Vampire sensible Lv12 | <= 60 | 63.75 | <= 67 | the Thief's Dragon Sword (kit `found`) |
| CG-2 | w_ert_d Rime Sovereign Lv15 | <= 45 | 50.75 | <= 54 | the same |
| CG-2 | w_fir_d1 Ashen Queen Lv21 | <= 52 | 58.5 | <= 62 | the Flame Shield and the Dragon Sword |
| CG-2 | w_fir_d2 Evil Eye Lv20 | <= 64 | 70 | <= 73 | the Ice Shield and the Dragon Sword |
| CG-2 | w_ord_o trial guardian Lv25 | 75-95 | 97 | 75-100 | the Ice Shield and the Dragon Sword |
| CG-2 | w_ord_o trial guardian Lv23 | <= 80 | 89.5 | <= 93 | the same |
| CG-2 | w_wat_d Drowned Sovereign Lv26 | <= 45 | 47.25 | <= 51 | the Light Axe, Mage Staff, Ice Shield |
| CG-2 | w_wnd_d2 Hollow Seraph Lv30 | <= 50 | 55.5 | <= 59 | the Katana, ProCape, Heal Helmet |
| CG-3 | w_ert_d Rime Sovereign Lv19 | >= 85 | 83.75 | >= 80 | its paralysing touch (`attackStatus: [stun]`) |
| CG-3 | questCurve wipes | < 0.2 | under 0.2 after D-CG23 | unchanged | the replay's inn (D-CG23) |
| CG-4..CG-10 | none | | | | every balance file passed unchanged; Chaos L40 still inside [85, 99.5] |

## CG result (2026-11-29, branch `plan-classic-gaps`)

Commits: the plan (be309d89), then two per tranche (failing first, then the change): CG-0 06dd289a / ddbdd026, CG-1
856bd246 / 81038738, CG-2 a6a14cb8 / cba07419, CG-3 dff8bbd8 / 7486af42, CG-4 d2bdde18 / f6259ca1, CG-5 0940cc78 /
0298e7a0, CG-6 41b25dbe / 0a9d6718, CG-7 35485092 / b7af49e0, CG-8 5bdef521 / 18d676cb, CG-9 2d363668 / c4ba6e19,
CG-10 f4d2d270 / e94ebcae, CG-11 (this commit: docs, file ceilings, this result).

- Every tranche: `npm run build` OK, `npm run test:fast` green (the last: 526 files), the failing-first commit red on
  its new tests only.
- CG-2: `quest --strict` OK (c: 937,893 states); `--mutate` OK (68 gate rows, 115 elements: the Mystic Key gate's
  element is S0's `nonLoadBearing`); 16 maps re-generated byte-equal and `--check-determinism` deterministic.
- CG-10: `world.py` OK; `build_map.py overworld` (349 s; 0 chunks painted); `--check-determinism --changed overworld`
  deterministic (0 chunks); `mode7_atlas.py --check-determinism overworld` deterministic; `monsters_ai` rebuilt (33
  pages, 93.0 MB preload + largest formation); `quest --strict` OK; `grind-fit --check` OK.
- CG-5: 11 songs, 0 theory violations each (verify table in the build log); decoded PCM deterministic (D-CG25).
- Browser (`?mute=1`, 127.0.0.1, stopped after): `?bestiary=piranha` shows "051 Piranha 51/128" with the NES stats and
  its river habitat (`~/temp/ff-game/classic-gaps/cg_bestiary_piranha.png`).
- Integrator gates on the branch (e94ebcae + CG-11): `quest --strict --mutate --jobs 6` OK (68 gate rows, 115 elements;
  118 jobs, wall 1,783 s, cache stored daceb53721b0); `quest --strict --only c --from-reset` OK (195 reset states,
  4,922,035 states); `test:full` 528 files, 12,729 passed / 2 skipped, 208 s (questMutateWorld cache hit daceb53721b0,
  audit 207 s); the 14 changed layout scripts and `world.py` re-run leave `git diff --exit-code assets assets-src/maps` clean.
- Left for the user: the Piranha's own art (the pack in `~/temp/ff-game/classic-gaps/piranha_pack/`); the cosmetic list of
  the audit (title logo art, credits roll, playtest art nits) stays out of scope.


## 14. Risks

- **CG-3 moves every balance bound.** The rule re-baselines them, but a `questCurve` wipe rate or a boss band leaving
  its window is reported prominently. Bands are proof (d) inputs: if (d) fails, that is a real defect and stops the
  tranche until fixed.
- **CG-2's keyItemGate** needs `--mutate` (about 20 min); the mutation cache is refreshed.
- **CG-10's overworld zone change** may trigger a full world compile (about 6 min, 15 GB) if the chunk digests move;
  run it under the world-compile lock, alone.
- **Audio byte-determinism** depends on the encoder (ffmpeg / vorbis). It is checked and logged.
