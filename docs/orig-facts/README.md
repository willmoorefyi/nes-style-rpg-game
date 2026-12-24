# FF1 fact references

The research files behind the tracked FF1 tables. They were written as read-only research in the scratch directory
`~/temp/ff-game` and copied here unchanged at the closeout (2026-12-13), so the tables' sources are in the repo.
Text only: the screenshots, the scripts and this game's own extractions that sat beside them were not copied, and
where a file names one of those (`game_equipment.yaml`, `game_shops.yaml`, `scripts/`, the other `*.json` of the
steps measurement) it is not here.

The reference is the NES release (North America, 1990). Each file records its own sources; the list below repeats them.

| File | What it is | Sources recorded in the file | Tracked files made from it |
|---|---|---|---|
| `equipment_reference.yaml` | FF1's 80 equippable items (40 weapons, 40 armours): NES and remake names, stats, jobs, specials, shops, finds | Final Fantasy Wiki (fandom) weapons / armor pages; StrategyWiki Final Fantasy Weapons / Armor; RPGClassics FF1 shrine (weapons, armor, shields, helmets, gauntlets) | `tests/data/origTables.ts` (the gear table the pass EQ tests pin, generated once from `docs/EQUIP_ORIG_PLAN.md`'s spec, which takes this file's values); the `gear` rows of `assets/data/orig-manifest.yaml` (its source `REF`) |
| `shops_reference.yaml` | FF1's shop inventories and prices, town by town, with the conflicts between the sources and the value taken | fandom town and item pages; RPGClassics FF1 shrine; StrategyWiki walkthrough shop tables | the shop tables of `tests/data/origTables.ts` (pinned by `tests/data/origShops.test.ts`), through `docs/EQUIP_ORIG_PLAN.md` |
| `equipment_stats_report.md` | The comparison of 2026-11-27: this game's equipment against the reference (stats, equip classes, acquisition, power curve) | the reference above and the game's data at that date | the input of `docs/EQUIP_ORIG_PLAN.md` (pass EQ); no file is generated from it |
| `shop_report.md` | The comparison of 2026-11-27: this game's shops against the reference (missing, extra, renamed, price differences) | the reference above and the game's data at that date | the input of `docs/EQUIP_ORIG_PLAN.md`; no file is generated from it |
| `facts.md` | NES FF1 mechanics facts, each cited and labelled VERIFIED / SINGLE-SOURCE / UNVERIFIABLE (researched 2026-11-29): spells, learn lists, charges, item effects, chests, the bestiary numbering, the music tracks | `DIS` Entroper/FF1Disassembly (Disch's disassembly); `MECH` the GameFAQs "Final Fantasy Game Mechanics" FAQ 57009; `FFR` the FF1 Randomizer's vanilla tables; `RPGC` RPGClassics; `SW` StrategyWiki; `FAN` Final Fantasy Wiki (fandom); `WP` Wikipedia (the web pages read from the Wayback copies the file lists) | `assets/data/orig-manifest.yaml` (pass CG, `docs/CLASSIC_GAPS_PLAN.md` 3) |
| `steps_report.md` | Phase 1 of pass S1 (measure only, 2026-11-28): this game's walking distances, dungeon sizes and encounter rates against NES FF1's | Entroper/FF1Disassembly; FiendsOfTheElements/FF1Randomizer `dev` (`FF1Lib/maps/default.json`, `Enums.cs`, `Teleporters.cs`, `ItemLocations.cs`) | `assets/data/orig-travel.yaml` (its legs and dungeons; `docs/STEPS_ORIG_PLAN.md` 3.1) |
| `dungeons.json` | The report's raw FF1 side: per dungeon and floor the cells, battle cells, chests, encounter rate, story steps and clear steps | derived from the same two repositories | the `dungeons` of `assets/data/orig-travel.yaml` |

`docs/steps_orig_base.json` (pass S1's balance base, `docs/STEPS_ORIG_PLAN.md` 4.4) belongs to the same pass but is not
made from these files: `npm run grind-fit -- --base docs/steps_orig_base.json` wrote it from the game's own curve model.

The plans of those passes (`docs/EQUIP_ORIG_PLAN.md`, `docs/CLASSIC_GAPS_PLAN.md`, `docs/STEPS_ORIG_PLAN.md`) still
name the old `~/temp/ff-game/shops`, `classic-gaps` and `steps` paths; the files are these.
