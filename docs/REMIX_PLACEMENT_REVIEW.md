# Remix placement: adversarial review, ledger and fix plan (pass RP2)

Date: 2026-12-21. Reviewed: pass RP as built (`docs/REMIX_PLACEMENT_PLAN.md`, `docs/agents/remix-world.md`, `assets/data/remix/`, `src/data/remix/`), against the earlier specifications (`docs/REMIX_MODE_PLAN.md` pass RX, `docs/REMIX_GEAR_PLAN.md` pass RG, `docs/REMIX_ATLAS_PLAN.md`) and the user's request for pass RP. Three independent reviewers, one lens each: drift from the specification (17 findings), what confuses a player (19), gaps against the five-hero party and enemy progression (17). Their findings are merged below; every row was checked against data or code by its reviewer unless marked "suspected".

Scope of the fixes (unchanged from pass RP): no map interior changes, no combat-engine work, no new art. A fix is data, the overlay code, text or a test.

## 1. Ledger

Severity: H breaks a ruling or a play-visible promise, M, L. Status: **fix** (pass RP2, section 2), **call** (decided here, logged), **defer** (named in the placement plan's "not in this pass", with the reason), **ask** (the user's to decide; reported).

### 1.1 Drift from the specification

| # | Sev | Finding | Status |
|---|-----|---------|--------|
| A1 | H | RG 2 and 6.3 (locked) say who equips what; in Remix only the 133 new items follow it. The 43 existing weapons and 45 existing armour pieces still follow the copy rule: the paladin and blade dancer hold no classic sword, the tinker no classic hammer, the monk no classic claw, the jester (RG: unarmed) holds nunchaku, staves and the Masamune; the cleric line gets no mail, shield or helm. | fix F1 |
| A2 | H | RG 5.1 "every base class has a weapon at S1" fails at Remix Cornelia for the tinker and the automaton (a consequence of A1). | fix F1 (+ test) |
| A3 | H | RG's Remix notes on existing items are dropped: Robe stocked at Cornelia (6.3a); Cat Claw S3 attack 13; Giant Sword 27; Masamune for the ronin line and the ninja only. | fix F1, F8; the Cat Claw: defer D5 (section 4, 3) |
| A4 | H | "Cheapest first" removes the consumables no shop sells: 23 of 41 Hi-Potion chests, 21 of 42 Ether chests; all of them in the Sea Shrine (5+5) and the Mirage Tower (4+4); the Citadel's only Hi-Potion, Ether and Phoenix Down. RX 10 rests on those chests. | fix F4 |
| A5 | H | "Named treasures in the deep places": 22 of 30 uniques are not on their group's deepest map (Flintlock on floor 1 of 4, Ogrekiller at the surface camp, Palantir on B1); the chest is a seeded pick, not authored. The user asked for "where unique treasures are". | fix F4 |
| A6 | M | D-RP4 makes every scythe, pistol, orb and kusarigama a single chest, sold nowhere; D-RG7 has orbs in "late towns and late dungeons", and with five heroes a party may hold two users of one family. | fix F5 |
| A7 | M | Plan 5.3 (a gunsmith sells pistols, a relic seller orbs) contradicts D-RP4 (never sold). | fix F5 |
| A8 | M | The hit and crit table disagrees with the items it cites (sword 10/5 against Short Sword 10/6, katana 15/15 against Katana 35/38, claw 10/5 against Cat Claw 35/35) and with RG's family characters (crossbow crit above bow, rapier below sword, "High crit" pieces at the family's flat crit). | fix F3 |
| A9 | M | Armour never drops (D-RP7); the request spoke of the gear as a whole. Suspected as to the user's words. | fix F7 |
| A10 | M | "Remix-specific map layouts for treasure" is delivered as a contents swap of existing chests; no chest is added or moved. D-RP1 is labelled a user ruling; the reading (no new chest positions) is ours. | ask Q1; relabel as a call |
| A11 | M | RX 3.5's isolation promises (a static guard on which classic files name Remix modules; the list of classic files touched) are not carried. Eight `src` files now import Remix modules; five classic files outside RX 3.4's list were edited. | fix F9 |
| A12 | M | "Thinner, never gone" (D-RP3) and the guide's "at most half" are false for eight groups (Star Vaults 3 of 3, Tusk Barrens 2 of 2, Sea Shrine 10 of 19). | fix F4 (rule), F10 (text) |
| A13 | L | `gameMode` and `?gamemode=` replace RX's `mode` and `?mode=` (for a good reason: `mode` is taken); RX is not amended. | fix F10 |
| A14 | L | A Remix game is four heroes with free class picks; D-RX44/45 (five, one per line) are not named as deferred, and RP-era saves carry `gameMode: remix`. | fix F6 (text), F10; ask Q2 |
| A15 | L | G6 gear (Master's Gi, Shinobi Mask, Storm Ring, Mythril Shot) has no G6 seller; D-RP5 says "the town of its stage". | fix F10 (wording) |
| A16 | L | Witchbane and Moonring (G7) drop from Citadel (G6) monsters. | fix F7 |
| A17 | L | Stale text: `items.yaml` header says S1..S8; plan 3.1 lists `all: true` for armlets, caps and gloves; RG 4 still says placement "comes later"; RX 3.2 describes `remix/items.yaml` as cooldown rows; plan section 9 omits the carry cap (RX 10.4) and magical items (10.5). | fix F10 |

### 1.2 What confuses a player

| # | Sev | Finding | Status |
|---|-----|---------|--------|
| B1 | H | Five lines are `copyOf: monk` and inherit the unarmed rule (attack STR/2 + 2 x level, doubled hits; absorb = level with no body armour): from about level 8 every whip, chakram, crossbow and hammer is a downgrade for the class it was made for (beastmaster L14: 61 bare-handed, 55 with the Thorn Whip), and so are costume and garb pieces. The shop panel shows red numbers on all of them. | fix F2 |
| B2 | H | = A4, from the player's side: a mage party loses half its Ethers. | fix F4 |
| B3 | H | 17 off-hand goods (instruments, tomes, kits, ammunition, fans) have no stat and an unwired trait: DEF 0 for 50 to 10,000 G. The three rings' resistances are unwired too. | fix F6 |
| B4 | M | Three Cornelia villagers name the classic content of a chest Remix changed ("Take the potion in the chest": it holds a Pike). | fix F4 |
| B5 | M | No screen shows the mode of a save or of the running game; a Classic and a Remix save look alike in the slot list. | fix F6 |
| B6 | M | All 133 Remix items have an empty help bar (no `description`). | fix F6 |
| B7 | M | Trait-named weapons are strictly worse and dearer than a shelf neighbour (Main Gauche 12/10/5 at 840 G beside the Falchion 15/10/15 at 450 G), because Remix crit is flat while classic crit climbs. | fix F3 |
| B8 | M | Pickup and purchase lines: "You found a Barbed Arrows!", "You found a Ragnarok!", "Bought 2 Silver Boltses." | fix F6 |
| B9 | M | Chest gear is a large gold source (sale value of the gear in G7 dungeons 167,400 G against 83,870 G of classic gold chests), since a party can use about half of it. Impact suspected. | call C1 (smaller after F4 and F6; measure, log) |
| B10 | M | A unique can be sold in two presses and is gone for good. | fix F6 |
| B11 | M | The mode select does not say the choice is fixed for the save; "the twelve old trades of arms" is wrong (Classic offers all 32 base classes); nothing says Remix today is the placement only. | fix F6 |
| B12 | M-L | Shop lists are long (up to 17 rows in an 8-row window) and about half the rows are unusable by a given party, with no mark in the list. | defer D1 (a shop UI change; the help bar and the "n/a" panel stay the cue) |
| B13 | M-L | Remix body armour has no weight and undercuts classic armour (Gigas Hide DEF 20, 6,000 G, no evade loss, beside Mythril Mail DEF 18, weight 8, 7,500 G). | fix F8 |
| B14 | L | Abbreviations HNT (hunter) and HUN (witch hunter) side by side on cards. | fix F6 |
| B15 | L | The drop line reads like a chest pickup; a drop with a full stack is lost with no line. | fix F7 |
| B16 | L | The four opened keepers have no sign; the Dwarf Forge sells nothing a classic-class party can use. | call C2 (accept) |
| B17 | L | = A15. | fix F10 |
| B18 | L | Dev only: backing out of party creation leaves `nextGameMode` set for the next debug scenario. | fix F6 |
| B19 | L | Suspected: if the Remix files fail to load, a Remix save loads as Classic and silently loses its gear on the next save. | fix F6 |

### 1.3 Gaps: five heroes, enemy progression, structure

| # | Sev | Finding | Status |
|---|-----|---------|--------|
| C1 | H | = A8 and B7, measured: in 115 of 217 line-by-stage cells the best buyable Remix-family weapon deals under 90 % of the best alternative; Ragnarok 680 against Excalibur 1,037 at level 34. | fix F3 |
| C2 | H | = B1, measured, plus the absorb rule. | fix F2 |
| C3 | H | = A1, measured; plus primary-family stalls in the shops: sword (Mythril Sword 23 from G3 to G7), staff (nothing between Staff 6 and Rowan Staff 17 at G5 in shops), knife, claw, hammer (clockmaker), katana at G7. The red-mage copies hold the Mythril Sword, better than every weapon made for them. | fix F1 (access, the leak); defer D2 (the stalls need new items: an RG ruling and art) |
| C4 | H | = A4. | fix F4 |
| C5 | M | Remix as shipped is a four-hero game with classic XP, gold and enemies (no x1.25, x1.5, x1.15 of D-RX46 anywhere), plus gear chests and drops: easier than Classic, the opposite of RX's intent. Party creation, the sandbox and the battle layout assume four. | defer D3 (pass RX); fix F6 (say so on the mode select), F10 |
| C6 | M | = B13; and 15 lines (plate, mail, robe wearers) get no new body piece, so the armour gain is uneven. | fix F8 (price, weight); defer D2 (new pieces) |
| C7 | M | Twelve G8 uniques sit in sites with no gate beyond the airship (G5); D-RP11 says "open from the Sea Shrine on", which the data does not support; the worst (Ogrekiller, attack 36, on the outdoor first map) needs no dungeon at all. | fix F4 (deepest floor); F10 (D-RP11's wording) |
| C8 | M | Uniques are unevenly spread: a five-line party can use about 15 of 30; three serve the ninja only; no G8 sword; legionnaire, rune knight and jester have one each. | defer D4 (the unique list is RG's; a change needs a ruling and art); ask Q3 |
| C9 | M | The barbarian equips all 52 sold weapons with no penalty wired (D-RG10's penalties are the engine's). | call C3 (the ruling stands; the penalty is pass RX's; named in "not in this pass") |
| C10 | M | Own-line gear at Cornelia costs more than the start gold allows (five median sets 488 G against 400 G; Remix primaries 35 to 65 G against classic 5 to 10 G). | fix F8 |
| C11 | M | = B3; also the two-hand and ammunition rules (D-RG15) are unwired, so a bow user can carry a shield. | fix F6; defer D3 |
| C12 | L-M | Drops skew: five rows arrive after the item is obsolete (Ogre drops the G1 Cudgel at G3), five arrive one or two stages early, G8 dungeons have no dropper, four regions have none; about 23 drops a playthrough, 9.5 of them current and usable. | fix F7 |
| C13 | L | = A3 (Robe). | fix F8 |
| C14 | L | The Dwarf Forge opens with the ship (S2) and sells G4 pieces (Morning Star 21, Arbalest 19, War Hammer 16) at G2 time. | fix F8 |
| C15 | L | Twelve lines have no Remix weapon at Cornelia; G2 sells a flail and a claw only; G6 nothing. | defer D2 (with F1 every line has its classic primary at G1; the rest is new items) |
| C16 | L | Seven groups get no Remix chest (one candidate, half of one is zero); G2 has two chests, G6 one. | fix F4 |
| C17 | L | The Marsh Cave keeps neither antidote chest. | fix F4 |

Checked and found sound (no action): every item is obtainable; no unique is sold or dropped; no shop sells ahead of its stage; classic stock is first in every shop; no promoted-only family is sold before promotion; no id or name collides with a classic item; the mode does not leak between a load, a New Game and a retry; `?gamemode=` is dev only; hits-to-kill stay sane at x1.5 enemy HP; weapon prices sit beside their classic neighbours.

## 2. Fix plan (pass RP2)

Each step names its files, the rule, and how it is checked. Tests go into the two existing Remix test files unless said. Numbers given as "starting values" are balance guardrails: measured, logged in section 4, never a blocker.

### F1. The Remix equip table covers the classic gear (A1, A2, A3, C3)

- `assets/data/remix/access.yaml`: `families` gains `nunchaku` (monk line only); `armour` gains the existing lines of RG 6.2 and 6.3: `plate`, `mail`, `leather`, `robe`, `shield`, `helm`, `gauntlet` with their lines from RG 6.3, and `armlet`, `cap`, `gloves`, `anyone` as `all: true` (`cloak` and `ring` exist). A new map `classic:` gives each of the 45 existing armour pieces its line (RG 6.3a) and, where needed, `only: [class ids]` (White Robe, Black Robe: as in Classic; Buckler: RG's "shield (bucklers)" lines as well as the shield lines; Masamune: the ronin line and the ninja). The 43 existing weapons need no row: they have `family` in `items.yaml`.
- Rule for a classic piece that is promoted-only in Classic (RG 6.3a): if its classic `usableBy` holds no base class, only the promoted classes of its lines may use it. Computed, not authored.
- `RemixWorld`: for every classic weapon and armour piece it builds a Remix copy with `usableBy` from the table and `ownClass: true`, held in the item overlay. `ItemRegistry.getItem` becomes overlay first, then classic (ids never collide, so Classic is unchanged with the overlay null); `getAllByType` returns each id once.
- The monk line and unarmed: see F2. The jester line holds no weapon (RG 2), in Remix only.
- Retunes that RG names (A3): `access.yaml` `retune:` holds `cat_claw: {attack: 13, stage: 3, price: <formula>}` and `giant_sword: {attack: 27}`; the copy takes them. The Cat Claw is then sold at Elfheim in Remix (F8) and leaves the Gaia list.
- Checks (runtime test): in Remix each of the 32 base classes can equip at least one weapon of its primary family from `cornelia_weapon` (the automaton: the Hammer; the jester: none, asserted as such); the paladin equips the Mythril Sword and the cleric does not; the cleric equips Chain Mail and a shield; the tinker equips the Hammer; the jester equips no weapon; the Masamune is held by ronin, samurai, ninja, and (D-RG10) the barbarian line only; with the mode classic `ItemRegistry.getItem('mythril_sword')` is the classic object (identity).

### F2. The unarmed rule belongs to the monk and jester lines in Remix (B1, C2)

- `access.yaml`: `unarmed: [monk, jester]` (lines). `ClassRegistry` gains `setOverlay` like the other two registries; in Remix `RemixWorld` gives every class outside those lines a copy with `unarmedMartial: false`. A character takes its class record when it is built (party creation, a save load, a debug scenario), each of which runs after the mode is applied.
- Left open on purpose (RG 5.3, the engine plan): whether a claw adds to the monk's unarmed attack. Until then a claw is an upgrade for the automaton line only; named in "not in this pass".
- Checks (runtime test): in Remix a level-14 beastmaster's attack with the Thorn Whip is higher than bare-handed, and a monk's bare-handed attack is unchanged; in Classic the beastmaster's class record is the classic object.

### F3. Hit and crit per weapon, on the classic curve (A8, B7, C1)

- Every Remix weapon gets its own `hit` and `crit` in `remix/items.yaml`; `access.yaml` keeps no family value. Rule (starting values): the stage's base is the classic sword curve read from `items.yaml` (the median hit and crit of the classic swords sold or found at that gear stage), plus a family offset from RG 3's characters, plus 10 crit for a "High crit" piece:

  | Family | hit | crit | | Family | hit | crit |
  |---|---|---|---|---|---|---|
  | sword | 0 | 0 | | bow | +5 | 0 |
  | great sword | -5 | +3 | | crossbow | 0 | -3 |
  | rapier | +5 | +3 | | musket | -5 | +5 |
  | knife | +5 | -3 | | mace | 0 | -2 |
  | axe | -5 | +2 | | flail | -5 | 0 |
  | hammer | -5 | 0 | | whip | +5 | -2 |
  | staff | -5 | -4 | | chakram | +5 | 0 |
  | katana | +5 | +8 | | kusarigama | +5 | +3 |
  | claw | +5 | +5 | | scythe | 0 | +5 |
  | spear | +5 | 0 | | pistol | +5 | +3 |
  | polearm | 0 | +2 | | orb | 0 | -5 |

  The values are written into the records by a one-off script (kept out of the repo); the table above and the curve are recorded in the placement plan 3.3 so the numbers can be re-derived.
- Checks: data test, every Remix weapon has `hit` and `crit`; a "High crit" piece has more crit than the same family's piece one step below it. Measured and logged (not asserted): the count of sold Remix weapons strictly dominated (attack, hit, crit all lower or equal, price higher or equal) by a classic weapon of the same shop that all its users can equip, before and after.

### F4. Treasure: buyable consumables only, authored unique chests, honest lines (A4, A5, A12, B4, C7, C16, C17)

- `treasure-rules.yaml`: each `unique` row becomes `{group, chest}` with the chest flag named. The first proposal is computed (the deepest map of the group that has a candidate; on that map a chest whose classic item is sold in a shop first, else the cheapest) and then written into the file by hand-review; where a group's deepest map has no consumable chest the row carries a `note:` saying which floor it is and why. The generator fails if a named flag is not a candidate chest of the group.
- Non-unique replacements take only chests whose classic item is sold in a classic shop (Potion, Antidote, Soft, Tent, Cabin, House). A Hi-Potion, Ether or Phoenix Down chest changes only under a unique, and only when its floor has no buyable candidate (each such case listed in the report).
- Cap: half of the group's remaining buyable candidates, rounded down, but at least one when one remains (C16).
- Never changed: a chest whose classic item's name appears in a dialog line of an NPC on the same map (computed by the generator; the three Cornelia houses today), and the flags in `keep:` (one Marsh Cave antidote chest goes there).
- D-RP3's sentence becomes: "a group keeps every chest of an item no shop sells, except under a unique".
- Regenerate `treasure.yaml` (it also lists `unique: [ids]` for F6); the report gains, per group, the floor of each unique and the consumables lost by kind.
- Checks (data test): no changed non-unique chest held an unsold consumable; the count of unsold-consumable chests lost is the number the report lists (pinned); every unique's chest is the one named in the rules; every unique is on the deepest map of its group that has a candidate (or carries a note); no changed chest's classic item name is in its map's dialog; `--check` passes.

### F5. Special families: sold late, unique only at the top (A6, A7)

- The G6 and G7 pieces of the four special families (Kusarigama, Harvest Sickle, Flintlock, Crystal Orb; Shadow Chain, Reaper's Scythe, Duelling Pistol, Chrono Orb) keep their chests and are also sold: G6 at Onrac and Gaia, G7 at Gaia. They are no longer unique. The G8 pieces (Orochi, Soul Scythe, Gravity Pistol, Palantir) stay unique. Uniques: 22.
- D-RP4 is reworded; 5.3's gunsmith and relic seller then describe shops that would take over that stock.
- Checks: the data test's unique count and "no unique is sold" follow the rules file; the eight are in the named shops.

### F6. What the player is told (B3, B5, B6, B8, B10, B11, B14, B18, B19, A14, C5, C11)

- **Goods that do nothing.** The 17 off-hand pieces with no stat (instruments, tomes, kits, ammunition, fans) get `pending: trait` in `remix/items.yaml` and are placed nowhere (no shop, chest or drop) until their trait is wired; the generator and the tests skip them, and "every Remix item can be had" becomes "every item not pending". The three rings get the classic `resist` field (`fire`, `ice`, `lightning`), which the engine already reads.
- **Descriptions.** `remixItem` builds one in the classic style from the record: "A spear. ATK 9, hit +15." / "Longcoat. DEF 15, evade -4." (plus "Resists fire." for a `resist`). No unwired trait is named.
- **Pickup grammar.** `RemixItemFields` gains `article?: 'the' | ''`; `itemPhrase` honours it. `remixItem` sets `the` for a unique and, for a name ending in a plural "s" (Arrows, Bolts, Tools, Knuckles, Bracers), no article and `plural` = the name; other irregulars get `plural` in the record.
- **Uniques cannot be sold.** `RemixItemFields.unique`; `sellItems` leaves them out as it does key items.
- **Mode on screen.** `SlotSummary.gameMode`; the slot label ends in "Remix" for a Remix save. The mode select texts become: Classic, "The quest as it was: the old shops and chests. New classes use the gear of the class they copy."; Remix, "New arms and armour in the shops, chests and rare spoils, each class with its own. A preview: four heroes, classic battles."; and a line under the window, "The mode is fixed for the save."
- **Small fixes.** `ModeSelectScene.enter` clears `nextGameMode`; `SaveManager.load` refuses a Remix save when the Remix files are not loaded (the existing failure path, with its message logged); `witch_hunter`'s abbreviation becomes WTH (classes.yaml; the pins that name HUN are updated).
- Checks: runtime tests for each (a pending item is in no shop, chest or drop; a ring resists its element in Remix; the description is non-empty for all placed items; "You found the Ragnarok!", "You found Barbed Arrows!", "2 Silver Bolts"; a unique is absent from the sell list; the slot label; the refused load keeps the mode and the party); `ModeSelectScene.test.ts` for the cleared field.

### F7. Drops by the monster's stage, armour included (A9, A16, B15, C12)

- `drops.yaml` is rebuilt by rule, then hand-checked: a monster's stage is the lowest gear stage of a dungeon group (`treasure-rules.yaml`) whose maps list it in an encounter table, or of the overworld zone's town stage; it drops an item of its own stage, or of the stage below when its stage has none left. Every sold, non-pending weapon and armour piece gets at least one dropper; G8 monsters drop G7 pieces (a second source). Bosses and uniques never.
- The line becomes "The {monster} dropped {a thing}!"; with a full stack, "...but you can carry no more." (the classic full-bag wording of `pickupText`).
- Checks (data test): every row's monster stage is the item's stage or one above; no boss; every sold non-pending item drops; (runtime) the two lines.

### F8. Shops and prices (A3, B13, C6, C10, C13, C14)

- `cornelia_armor` gains the Robe; `elfheim_weapon` gains the retuned Cat Claw and `gaia_weapon` loses it (Remix records only).
- The Dwarf Forge keeps its G2 and G3 stock and loses the three G4 pieces, which stay at Melmond.
- G1 weapon and armour prices drop to the classic Cornelia scale (2 to 3 G per attack point; starting values) so that a line's own weapon and body piece cost no more than its classic copy's set plus 15 G.
- Remix body armour is re-priced at the classic gold per defence of its stage and gets `weight` (starting values): longcoat = defence / 4, hide = defence / 5, costume 1, garb 0, rounded.
- Checks: the shop assertions; measured and logged, the Cornelia cost of each line's own set against 400 G for four heroes, and each Remix body piece against its classic shelf neighbour.

### F9. The isolation guard (A11)

- `tests/data/remixIsolation.test.ts`: the only `src` files outside `src/data/remix/`, `src/types/remix.ts`, `src/systems/remixDrops.ts` and `src/scenes/ModeSelectScene.ts` that import a Remix module are the ones on a list in the test, each with its reason; a new importer fails the test. The placement plan's section 2 gains the list of classic files this pass touches, as the amendment to RX 3.4.

### F10. The documents (A7, A10, A12, A13, A14, A15, A17, C5, C7)

- `REMIX_PLACEMENT_PLAN.md`: D-RP1 relabelled (the user ruled "no interior changes"; "no chest added or moved" is our call); D-RP3, D-RP4, D-RP5, D-RP7, D-RP11 reworded as above (D-RP11: "the late sites need only the airship, G5; their uniques sit on the deepest floor that has a chest"); 3.1 and 3.3 follow F1 and F3; "not in this pass" gains D1 to D4, the party of five and one per line (D-RX44/45), the enemy multipliers (D-RX46), the carry cap, the magical items, the barbarian's penalties, the two-hand and ammunition rules, the monk's claw; a result section for pass RP2.
- `REMIX_MODE_PLAN.md`: one note at 3.1 and one at 3.2 ("superseded by pass RP: `gameMode`, `?gamemode=`, the overlay files of `assets/data/remix/`; see `REMIX_PLACEMENT_PLAN.md`"). `REMIX_GEAR_PLAN.md` 4: a pointer to pass RP. `items.yaml` header: G1..G8. `docs/agents/remix-world.md`: the new rules.

### Order and gates

F1, F2 (code and access) -> F3, F6, F8 (records) -> F5 -> F4 (generator, regenerate) -> F7 -> F9, F10 -> `npm run play`, the Remix tests, `fileCeilings` / `questCeilings`, a headless browser run in Remix (the Cornelia counter as a tinker and a beastmaster; a unique's chest line; the save slot label), captures under `$TF_WIP_DIR/review/remix-world/`.

File-size notes: `RemixWorld.ts` is 122 lines; the classic-gear copies and the class overlay go into a second file, `src/data/remix/remixAccess.ts`. `src/types/index.ts` stays at its ceiling (the new fields are in `remix.ts`).

## 3. Open for the user

- **Q1.** Is "contents swap only" the wanted reading of "remix-specific layouts for treasure", or should Remix also add chests at new positions in unchanged rooms (an overlay of extra chest NPCs; no tile changes)?
- **Q2.** May saves made in today's Remix (four heroes, classic battles) be left behind when the Remix engine (five heroes, one per line) lands, or must they stay loadable?
- **Q3.** The unique list favours some lines (three ninja-only pieces, no top sword). Widen it (new items and art), or leave it?

## 4. Review (Momus, 2026-12-21: approve with fixes)

Applied to the steps above; where a line here differs from section 2, this section rules.

1. **F2, where class records are taken.** `PartyCreationScene` reads the class list before `resetState`, and `ClassRegistry.getAllClasses()` (class upgrade) returns the raw map. So: the mode select applies the mode itself (`RemixWorld.apply`) before party creation opens; `getClass`, `getAll` and `getAllClasses` are all overlay-aware. Tests: a Remix game after a Classic one and a Classic game after a Remix one get the right records; a Remix beastmaster promoted by the upgrade keeps `unarmedMartial` false.
2. **F1, saves.** On loading a Remix save, a worn piece its wearer may no longer equip goes to the bag (logged). The rule lives in `src/data/remix/remixAccess.ts`. Test included.
3. **F1, Cat Claw.** The Cat Claw retune is withdrawn from this pass (defer D5): the item also lies in three late classic chests, where an attack-13 claw would be wrong, and fixing that means changing classic gear chests. The Giant Sword retune (27) stays. The Cat Claw follows the promoted-only rule like any other classic piece. Section F8's Cat Claw shop lines fall away.
4. **F1, armour rules.** A line that wears plate also wears mail (RG 6.3a), derived. The barbarian line's hands slot takes rings only (D-RG19): it is left out of `gloves` and `gauntlet`. The Masamune needs no row: the katana family already gives the ronin line, the ninja and the barbarian line.
5. **F1, the Cornelia check.** Exceptions as RG 5.1: monk (unarmed), automaton (Hammer), barbarian (Hammer), jester (none).
6. **F4, the deepest floor.** Most deepest floors hold no consumable chest. A unique may therefore take, on its group's deepest map, a consumable chest first, else a **gold chest** (`RemixWorld.npc` learns to turn a gold chest into an item chest); if the deepest map has neither, the next map up, with a `note:`. A classic gear chest is never taken. What still ends near the surface (expected: the Tusk Barrens) is logged as a call, not claimed as fixed.
7. **F5, the eight specials' chests.** `treasure-rules.yaml` gains `fixed:` rows (`{group, chest}`) for them, placed before the dealing.
8. **F7, stages and coverage.** A monster's stage: the lowest stage of a dungeon group that lists it; for a monster met only on the overworld, the stage of its zone's region, from a table in `drops.yaml`'s header (`a1` 1, `elf` 3, `earth` 4, `fire` 5, `ordeal` 6, `water` 7, `wind` 7). Coverage is "every sold, non-pending item drops where a monster of its stage or the stage above is left"; items left over are listed in the result. The full-stack line is `leftBehindText`.
9. **F6, the abbreviation.** WTH is a change to `classes.yaml`, so it shows in Classic too (the witch hunter is a class of both modes). Logged as a call; the pin in `tests/data/witchHunterClass.test.ts` is updated.
10. **F6, `nextGameMode`.** The leak is fixed where it happens: `DebugScenarioLoader` sets `nextGameMode = scenario.gameMode ?? null`.
11. **F6, grammar and "pending".** `article` and `plural` are explicit fields on the records that need them (no rule on a trailing "s": Arquebus, Gastraphetes). "Pending" is an explicit flag on the 17 off-hand pieces that have no stat (the War Fan has DEF 4 and stays). Tests use placed items (Iron Knuckles, Leather Bracers, a unique).
12. **Order.** F1, F2 -> F3, F8 -> F5 -> F4 (regenerate; `treasure.yaml` gains `unique: [ids]`, read by `RemixWorld.install`) -> F6 -> F7 -> F9, F10.
13. **Mode select.** Two lines per choice, as today: Classic, "The quest as it was: the old shops and chests." / "New classes use the gear of the class they copy."; Remix, "New arms and armour in shops, chests and spoils." / "A preview: four heroes, classic battles."; under the window, "The mode is fixed for the save." The capture must show no clipped line.
14. **Browser pass criteria.** A tinker at the Cornelia counter can buy the Hammer and the panel shows a gain; a beastmaster's panel shows a gain for the Leather Whip; a unique's chest reads "You found the ...!"; a Remix save's slot label ends in "Remix".
15. **Noted consequences of F1** (RG 2 as ruled; logged): in Remix the white wizard loses Thor's Hammer (hammer is not a white-mage family), and classic classes lose pieces outside their RG families. The dev previews that read `usableBy` through `copyOf` (`heroMotionPreview.ts`, `heroProfiles.ts`) stay on the classic records.
16. **File sizes.** `Character.ts` (280) and `PartyCreationScene.ts` (250) are not grown; `SaveManager.ts` (235) takes one call.

## 5. Decisions log and result (pass RP2, 2026-12-21)

Calls:

- **C1 (B9, gear as gold).** Left as it is, smaller than reviewed: 76 chests change instead of 108, the 22 uniques cannot be sold, and 7 of them replace a gold chest (46,895 G of gold chests gone). Not re-measured against the gold curve; a guardrail for the Remix balance pass.
- **C2 (B16).** The four opened keepers get no sign.
- **C3 (C9).** The barbarian keeps every family at full strength until pass RX gives D-RG10 its penalties.
- **WTH.** The witch hunter's abbreviation changes in `classes.yaml`, so in Classic too.
- **Cat Claw (D5).** Its retune is withdrawn from this pass.
- **Ethers and Hi-Potions are not sold.** RX 10.2 sells Ether in Remix shops with Remix's MP rules; under classic charges a 150 G Ether would be a free refill, so the fix is to stop removing the chests instead.
- **Uniques on rare-consumable chests.** The Sky Castle (5 uniques) and the past temple (5) have no gold chest and one or no sold consumable on their deep floors: 9 of their chests of Ether, Hi-Potion and Phoenix Down change, and one Ether in the Citadel (the Crystal Orb).
- **Still near the surface:** none. The Tusk Barrens' two uniques moved from the outdoor camp to gold chests on B2; the Flintlock (fixed, sold too) stays on Stormspire's first floor, the only floor with a consumable chest.
- **Drops.** 92 rows at 1 in 40 (was 52 at 1 in 32); Motley, the Oilskin Coat and the Training Gi have no dropper.
- **Noted consequences of the equip table** (RG 2 as ruled): the white wizard loses Thor's Hammer; classic classes lose pieces outside their RG families (a red mage holds the Buckler but no other shield).

Guardrail values measured: section 12 of `REMIX_PLACEMENT_PLAN.md`.

Ledger outcome: every row marked "fix" in section 1 is built and tested; the calls are B9, B16 and C9, with A10 waiting on Q1; the deferred rows (B12, C3's stalls, C5, C6's new pieces, C8, C11's two-hand rule, C15, the Cat Claw part of A3) are each named in the placement plan's section 9.
