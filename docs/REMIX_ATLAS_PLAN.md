# Remix content atlas, round 1: sites, sources and the three ways to learn (pass AT)

Status: draft for user review, 2026-12-05. A plan only. No game code, data or maps change with this document. Part of the content track RC4 and RC5 of `docs/REMIX_MODE_PLAN.md` section 29. Sections marked "proposal, for user review" hold material the user has not yet settled. Everything else records the round 1 conversation and the user rulings of 2026-12-05 (D-AT17 to D-AT23).

## 0. Summary

Classic, like the original, asks the player to grind, and the 256x256 world is large and sparse. The atlas adds 27 agreed optional places, and one more place (site 28, approved by D-AT24), to the one shared world map. In Classic they are optional dungeons with random, level-appropriate treasure drawn only from the original's existing items and gold. In Remix they are also the targets of side quests and the sources of about 45 learnable abilities (plan 29.1 item 5).

Every Remix entry has one source. Entries come from three routes. Circuits send the player on small errands for teachers in several towns. Guild halls give a class line a 3 to 4 step questline that keeps sending the player to sites in later bands. Signature lairs end in a named Remix-only foe whose defeat unlocks one kind for one class.

Round 1 settles the rules (section 2), the three routes (section 3) and the 27 sites (section 4). The proposals in sections 5 to 7 check that the list satisfies the rules. The check found one rule break (R7 at four dens, fixed in section 5), one timing conflict (the ninja guild, settled by D-AT18), a thin S10 band (settled by proposed site 28) and two coverage shortfalls that remain (section 6.3). Sections 8 to 10 state what Classic needs, what the field engine needs and how the sites enter the world compile. Section 11 lists rounds 2 to 5 and open questions.

## 1. Purpose and measured pressure

The quest curve (`assets/data/quest.yaml`, per-stage `grind`) states how many times the walk's own fights a stage must repeat to reach its boss at the original's level. A high value marks a band with too little to do. The bands that matter:

| Stage | Title | Band (level) | Grind | Why it is high |
|-------|-------|--------------|-------|----------------|
| S6 | The Western Keep | 10-13 | 13.5 | The keep has encounter chance 0 (D-S2) |
| S14 | Crescent Lake and the canoe | 17-20 | 11.5 | Long sea and canoe walks |
| S10 | The dwarves' canal | 11-14 | 11.0 | The dwarf hall has chance 0 |
| S23 | Gaia's fairy | 26-29 | 9.5 | Long northern walk |
| S20 | Onrac | 25-28 | 7.0 | Long walk and no dungeon |
| S5 | The Marsh Cave B1-B3 | 8-11 | 5.0 | One tour dungeon |
| S24 | The Sea Shrine B1-B5 | 27-30 | 4.5 | Reported, not targeted |
| S11 | Melmond, Cavern of Earth B1-B3 | 13-16 | 4.0 | Reported, not targeted |

All other stages sit between 1.0 and 3.0. S31 (13.0) is the optional Excalibur stage and stays out of scope. New sites go first into the six targeted bands (section 7).

## 2. Decisions

| Id | Decision | Source |
|----|----------|--------|
| D-AT1 | The atlas adds optional places. Classic treats them as optional dungeons, Remix as side-quest targets and learning sources. | user, round 1 |
| D-AT2 (R1) | Every Remix entry has exactly one source type: shop, chest, chapel, town errand, guild step, enemy (defeat, absorb or study), or site. | user |
| D-AT3 (R2) | Every source sits in a stage band from `quest.yaml` and is reachable with that stage's vehicle. | user |
| D-AT4 (R3) | Nothing is missable. Every guild step and site stays open to the end. | user |
| D-AT5 (R4) | Remix content is mode-gated on the one shared world map (one world compile). In Classic the same places are scenery or optional dungeons. | user |
| D-AT6 (R5) | Build new places freely: dungeons, caves, tombs, shrines. This replaces "reuse first" in plan 29.2. Classic gets random level-appropriate treasure of the original. Remix also gets side-quest targets. | user |
| D-AT7 (R6) | Complexity grows with the stage. Tier 1 (S0-S9): 1 to 2 floors and one simple mechanic. Tier 2 (S10-S19): 2 to 4 floors, one or two mechanics, sometimes a key from another site. Tier 3 (S20 and later): 4 to 6 floors, several mechanics, linked sites, vehicle-dependent approaches and a strong signature foe. No site is trivially simple (a plain cellar was cut). | user |
| D-AT8 (R7) | One lair may serve several classes, but the actions must be distinct. At most one class per lair learns by beating the signature foe. Every other class it serves has its own task in the middle of the site. | user |
| D-AT9 | Classic treasure draws only from the original's existing items and gold, so the original's shop pins, the content manifest and the obtainability test keep passing. | user |
| D-AT10 | Entries come by three routes: circuits, guild halls and signature lairs (section 3). | user |
| D-AT11 | Guild timing: a base class's guild gives its first new entry by about S6. A promoted class's steps come after S19, the optional promotion stage. The one exception is the flag-then-grant pattern of D-AT18. | user |
| D-AT12 | Signature lairs (dens, tombs, spirit shrines) end in a Remix-only named foe. A defeat before promotion still counts and pays off later through a flag. In Classic the lair keeps a plain boss and treasure. | user |
| D-AT13 | The list of 27 sites in section 4 is agreed and its numbering is kept. Site 28 was added by D-AT20 and approved by D-AT24. Two to three Remix-only superboss sites for S29 and later are designed in round 5. | user |
| D-AT14 | New sites go first into the high-grind bands. As sites land, `npm run grind-fit` can lower those multipliers, but only once the quest curve credits a site's first visit as optional XP (D-AT17, a later curve-model change). Updated 2026-12-05. | user, round 1, updated by user ruling |
| D-AT15 | The world is built in waves by region, A1 first. The user plays each wave before the next starts. | user |
| D-AT16 | Work runs in five rounds: 1 sites (this document), 2 weapons and armour, 3 spells and books, 4 detailed repertoire assignments, 5 superbosses and economy. | user |
| D-AT17 | The quest curve credits only a site's first visit as optional XP. This is a later curve-model change, listed under later work (11.1). Closes Q1. | user ruling, 2026-12-05 |
| D-AT18 | Ninja timing: the guild stays open from S14. A trial done early records a flag, and its Ninjutsu entry is granted after promotion (S19). The exception to D-AT11 is this flag-then-grant pattern. Closes Q2. | user ruling, 2026-12-05 |
| D-AT19 | The Drowned Galleon (site 19) moves to S23-S26, because the submarine needs the Oxyale, granted at S23. Closes Q9. | user ruling, 2026-12-05 |
| D-AT20 | S10 gets a second EARTH site, site 28. Closes Q8. | user ruling, 2026-12-05 |
| D-AT24 | Site 28, Nerrick's Millrace (EARTH, S10-S13, the Gravemaw foe and the Burrower family), is approved as proposed. Closes Q11. | user ruling, 2026-12-05 |
| D-AT21 | Servant sources are accepted: the Bat Swarm from Gloam Caverns (site 8) and the Reaper from Cairnmoor (site 22). Closes Q7. | user ruling, 2026-12-05 |
| D-AT22 | The beastmaster starts with a dog, a weak companion scaled to an early party that Call Beast brings from S0. It is the "Hound" family entry. Dens add further families as before. Closes Q6. | user ruling, 2026-12-05 |
| D-AT23 | The larger counts stay: 5 remedies, 2 plagues and 4 new shapes. The plan's "about 3" estimates are superseded. | user ruling, 2026-12-05 |

This plan amends three lines of the Remix plan. Plan 29.2 "reuse existing maps first" is replaced by D-AT6. Plan 7.5 takes the servants' sources from the sites (section 6.2, D-AT21). Plan 5.6's "side quests" column becomes the sources named in section 6.

## 3. The three ways to learn

### 3.1 Circuits

A teacher in several towns gives a small errand that sends the player to one of the new sites ("place flowers on a grave", "take an offering to a shrine"). Dancers and bards use circuits. Each has about four learnable entries across four towns, and the two lines alternate so that no town hosts both. This gives the world interaction and level-appropriate progression, because each town opens at its own stage.

### 3.2 Guild halls

One guild per repertoire line, each with a 3 to 4 step questline. Later steps send the player back out to sites in later bands, so skills keep gating into the late game. D-AT11 sets the timing.

| Guild | Teaches | Hall | First step | Later steps |
|-------|---------|------|------------|-------------|
| Coven | Hex (warlock, base) | Pravoka: hidden cellar under a ruined house on "Rotting Row" (S2) | S2 | Erdrick's Crypt, Melmond Undercroft, Cairnmoor finale |
| Apothecaries | Remedies (apothecary, base) | Matoya's cave (S3). Matoya is a herb witch | S3 | Crescent, Webwood, the Drowned Galleon |
| Grove circle | Totem (shaman, base) | Elfheim (S4) | S4 | Moonwell, Ember Shrine, Tusk Barrens |
| Tinkers | Deploy devices and Tools (tinker, machinist) | Dwarf hall, by Smyth's forge (open by ship from S2) | S4 to S10 | Duergar Deepmine |
| Aeronauts | Airship Command (sky captain, promoted) | Gaia (S23) | Prologue at the Buried Hull (S14) | Stormspire, the Windworks |
| Ninja | Ninjutsu (ninja, promoted) | Shadow Glen, a hidden village (S14 and later) | S14 | Trials at Gloam Caverns, Deepmine, Lost Oasis and others, plus chests |

### 3.3 Signature lairs

Dens, tombs and spirit shrines end in a named Remix-only foe. Beating it sets a flag that unlocks that kind. Under D-AT8 the flag unlocks it for one class only, and the other classes the lair serves earn their entries by mid-site tasks (section 5).

| Lair kind | Unlocks (the one class that beats the foe) |
|-----------|--------------------------------------------|
| Den | Beastmaster: tame and call that beast family. Or druid: that shape |
| Tomb | Necromancer: that undead servant |
| Spirit shrine | Summoner: that spirit as a companion |

## 4. The sites: 28 agreed

Regions follow `world_api.REGIONS`. Site 28 was added after the first 27 and keeps their numbering. "Foe" means the signature foe, and its plain Classic boss stands in the same place.

| # | Site (stages) | Region | Built as | Mechanics | Signature foe and the classes served |
|---|---------------|--------|----------|-----------|---------------------------------------|
| 1 | Erdrick's Crypt (S1-S3) | A1 | 2 floors under Erdrick's tomb (the existing inspect cell east of Cornelia) | Levers open crypt doors | Grave Warden (zombie): Zombie servant. Bard errand: flowers on a grave. Coven step 1 |
| 2 | Rotting Row, Pravoka (S2) | A1 | Hidden cellar in a ruined house | False wall | Coven hall |
| 3 | Lighthouse and Smugglers' Cove (S2-S5) | A1 | 3-floor lighthouse (the existing landmark across the fjord from Pravoka) and a 2-floor sea cave | Lighting the beacon opens a reef passage on the world map (a world patch). The cove is reached by ship | Bikke's deserters. Dancer errand (a captive dancer). A ninja scroll |
| 4 | Howling Hollow (S2-S4) | A1 | Forest den, 2 floors | One-way drops | Dire Wolf alpha: wolf family |
| 5 | Elfheim Royal Barrow (S4-S7) | ELF | 3 floors under Elfheim's graveyard (existing) | Dark halls lit by carried elven lamps | Barrow King (mummy): Mummy servant |
| 6 | Moonwell Circle (S5-S8) | ELF | Forest stone ring and a well cave | Step on standing stones in order | Grove circle: a totem |
| 7 | Webwood (S6-S9) | ELF | Thicket and hollow trees | Webs block passages until burned | Broodmother: insect family. Apothecary: venom remedy |
| 8 | Gloam Caverns (S6-S9) | ELF | 3 levels in the cliff behind the Western Keep | Shafts and one-way drops | Bat King: Bat Swarm servant. Ninja trial 1 |
| 9 | Duergar Deepmine (S10-S13) | EARTH | 4 floors in Mount Duergar's lobe | Mine-cart rails. Blast caved-in tunnels with tinker charges | Earth spirit: summon. Tinkers' questline |
| 10 | Melmond Undercroft (S11-S13) | EARTH | Cellars under Melmond's two ruined houses (existing) joined to a plague crypt | Rot mist cleared at purifying fonts | Renegade witch: coven step 2 |
| 11 | Basilisk Mire (S12-S14) | EARTH | Fen and sunken temple | Gaze corridors crossed behind cover | Basilisk: reptile family, druid Serpent shape |
| 12 | The Buried Hull (S14-S17) | FIRE | 3 sand-filled decks inside the existing buried airship hull landmark | Sand-flow rooms changed by a valve | Antlion: aeronaut prologue |
| 13 | Mistwood and Shadow Glen (S14 and later) | FIRE | Lost-woods maze, then the hidden ninja village | A wrong turn sends you back to the start | Ninja guild |
| 14 | Ember Shrine (S15-S17) | FIRE | Volcano side vents | Lava channels switched by sluice gates | Fire spirit: summon. Grove: a totem |
| 15 | Frost Shrine (S16-S18) | FIRE | By the Rime Hollow on the Frost Shore tundra | Sliding ice floors | Ice spirit: summon |
| 16 | Stormspire (S17-S19) | ORDEAL | Sea stack, airship landing only | Outside ledges, gusts push you | Thunder spirit: summon. Aeronauts |
| 17 | Roc's Eyrie (S17-S20) | ORDEAL | Mountaintop nest, airship only | Collapsing nest floors | Roc: bird family, druid Roc shape |
| 18 | Hermit's islet (S17 and later) | ORDEAL | The existing hut on the Cardia hermit's islet (left without a cave on purpose) | A teacher | Circuit stop. A ninja or monk-line lesson |
| 19 | The Drowned Galleon (S23-S26) | WATER | 4 decks off Onrac, by submarine (needs the Oxyale, granted at S23) | Flood and drain compartments change the walkable rooms | Kraken spawn: sea family. Apothecary: last remedy |
| 20 | Lost Oasis (S21-S23) | WATER | Desert ruin by the caravan | Mirage doors that exist only while a flag is set | Sand Lion: great-cat family, druid Cat shape |
| 21 | Mermaid Lagoon (S22-S24) | WATER | Hidden lagoon and grottoes | The tide rises and falls with the step count | Circuit stop: a song and a dance |
| 22 | Cairnmoor (S23-S26) | WIND | Many small barrow mouths on Gaia's moors joined underground | Linked entrances: opening one changes another | The Reaper: Reaper servant. Coven finale |
| 23 | The Windworks (S23-S27) | WIND | Derelict sky-dock above Gaia | Wind turbines turn bridges | Aeronauts: cannons |
| 24 | Lufenian Star Vaults (S26-S28) | WIND | Under Lufenia's observatory | Inscriptions readable only after the LUFENIAN_LEARNED flag | Late spell books (round 3) |
| 25 | Castle Nocturne (S26-S29) | WIND (a northern isle) | 5 to 6 floor ruined castle | Mirrors that steer light beams | Vampire Lord: servant. Necromancer finale |
| 26 | Hrimfell Longhall (S20-S24) | WATER, the snowfield north of Onrac's spine, above the waterfall's taiga valley | Snowed-in northern hall, 3 floors plus a barrow | Whiteout approach found by a line of marker cairns. Ice-sealed doors open only while a brazier you carried flame to stays lit | Ice Jarl, a frost giant: summoner companion (distinct from the Ice spirit). Bard: recite the lost saga at the high seat (a song). Apothecary: gather frost-lichen in the barrow (a remedy) |
| 27 | The Tusk Barrens (S24-S27) | WIND, the east lobe's taiga near Lufenia | Dark taiga forest round a frozen lake with a cave under the ice | Thin ice cracks on the first step and gives way on the second, dropping you into the cave (its own route). Mammoth herd NPCs move each time you enter and block paths | Ursine Elder: beastmaster great-beast family (bears, mammoths). Druid: follow the herd's trail to the calving ground (Mammoth shape). Shaman: carve a frost totem at the spirit tree |
| 28 | Nerrick's Millrace (S10-S13) | EARTH | 3 floors of flooded mill-race and pump galleries beneath the dwarves' canal works, entered by a culvert on the canal's north bank. Tier 2 | Lock gates raise and lower the water between chambers (a lever sets the level). One-way drops into the lower gallery | Gravemaw, a giant burrowing badger: beastmaster Burrower family. Dancer: the Dwarf teacher's errand (Lantern Dance) |
| Late | 2 to 3 superboss sites, Remix only (S29 and later) | To be designed in round 5 | | | |

## 5. Tasks per class per site (proposal, for user review)

D-AT8 allows one class per lair to learn by beating the foe. The wording of section 4 broke this at four dens, where the beast family and the shape (and at the wolf den the summoner's call) all hung on one fight. The table fixes that and names a short, thematic task for every other class. Sites with one class need no split.

| # | Site | Learns by beating the foe | Other classes and their mid-site task | R7 note |
|---|------|---------------------------|---------------------------------------|---------|
| 1 | Erdrick's Crypt | Necromancer: Zombie servant (Grave Warden) | Bard: place flowers on a grave (Melmond's song). Warlock: take the grimoire page from the sealed urn (Coven step 1) | Three classes, one fight |
| 2 | Rotting Row | none | Warlock: pass the false wall and join the Coven | One class |
| 3 | Lighthouse and Cove | none (deserters are a plain boss, no unlock) | Dancer: free the captive dancer. Ninja: a scroll in a chest (a chest, not a task) | The beacon is a mechanic, not a class task |
| 4 | Howling Hollow | Beastmaster: wolf family (Dire Wolf alpha), beyond the starter Hound | Druid: none, because Wolf is already a starter shape. Summoner: none (see Q3) | Fixed: the broken case was three classes on one foe |
| 5 | Elfheim Royal Barrow | Necromancer: Mummy servant (Barrow King) | Bard: play the dirge at the king's bier (Elfheim's song) | |
| 6 | Moonwell Circle | none | Shaman: step the stones in order and drink at the well (Moon totem) | One class |
| 7 | Webwood | Beastmaster: insect family (Broodmother) | Apothecary: gather bitter webwort from the burned hollow (Antivenom) | |
| 8 | Gloam Caverns | Necromancer: Bat Swarm servant (Bat King) | Ninja: ninja trial 1, cross the shafts unseen (Keen Edge, recorded as a flag and granted after S19, D-AT18) | |
| 9 | Duergar Deepmine | Summoner: Earth spirit | Tinker: blast the caved tunnels and recover the schematics (device and tool parts). Ninja: trial 2, reach the cart yard without raising the alarm (Mirror Image) | |
| 10 | Melmond Undercroft | Warlock: Plague Curse hex from the renegade witch (Coven step 2) | none (the Dwarf teacher's dance errand moved to site 28) | One class |
| 11 | Basilisk Mire | Druid: Serpent shape (Basilisk) | Beastmaster: carry an unbroken egg from the sunken temple's brood pool to the fen's warm shallows (reptile family) | Fixed: the druid and beastmaster both hung on the foe |
| 12 | The Buried Hull | none (Antlion is a plain boss, no unlock) | Aeronaut: recover the hull's boiler coil (Fire Cannon part, claimed at Gaia) | One class |
| 13 | Mistwood and Shadow Glen | none | Ninja: reach the village by the right turns. Dancer: follow the lights to the glade (Crescent's Glade Dance) | |
| 14 | Ember Shrine | Summoner: Fire spirit | Shaman: carry a coal across the sluices to the hearth altar (Hearth totem) | |
| 15 | Frost Shrine | Summoner: Ice spirit | none (a Release scroll in a chest) | One class |
| 16 | Stormspire | Summoner: Thunder spirit | Aeronaut: take a lightning coil from the outer ledge (Lightning Cannon part) | |
| 17 | Roc's Eyrie | Beastmaster: bird family (Roc) | Druid: recover a moulted pinion from a ledge below the nest (Roc shape) | Fixed: swapped with site 11 so the beastmaster and druid alternate |
| 18 | Hermit's islet | none | Ninja: sit the hermit's lesson (Shadow Bind). A monk-line lesson is dropped (see Q4) | One class |
| 19 | The Drowned Galleon (S23-S26) | Beastmaster: sea family (Kraken spawn) | Apothecary: find the ship surgeon's chest in the flooded stern (Panacea) | |
| 20 | Lost Oasis | Druid: Cat shape (Sand Lion) | Beastmaster: return a stolen cub to the lioness's den behind a mirage door (great-cat family). Ninja: trial 3, cross the mirage doors unseen (Mist Veil) | Fixed: swapped with site 17. Three classes, one fight |
| 21 | Mermaid Lagoon | none | Dancer: dance with the tide pools (Gaia's Tide Dance). Bard: sing back the lagoon's call (Lufenia's Siren Song) | Two classes, no foe |
| 22 | Cairnmoor | Necromancer: Reaper servant | Warlock: carry the Coven's last page to the barrow that opens after another (Coven finale, Hex of Ruin) | |
| 23 | The Windworks | none | Aeronaut: turn the turbines to reach the gun deck (Mega Shot), then the frozen coil vault (Ice Cannon) | One class, two tasks |
| 24 | Lufenian Star Vaults | none | Round 3: late spell books (chests) | |
| 25 | Castle Nocturne | Necromancer: Vampire Lord servant | none | One class |
| 26 | Hrimfell Longhall | Summoner: Ice Jarl companion | Bard: recite the lost saga at the high seat (Saga of Hrimfell). Apothecary: gather frost-lichen in the barrow (Frost Balm) | Three classes, one fight |
| 27 | The Tusk Barrens | Beastmaster: great-beast family (Ursine Elder) | Druid: follow the herd's trail to the calving ground (Mammoth shape). Shaman: carve a frost totem at the spirit tree (Frost totem) | Three classes, one fight |
| 28 | Nerrick's Millrace | Beastmaster: Burrower family (Gravemaw) | Dancer: lower the water to the miners' stranded gallery and dance the Lantern Dance to guide them out by lantern light (Dwarf teacher's errand) | Two classes, one fight |

R7 fixes in summary. Sites 4, 11, 17 and 20 broke the rule (a den serving beastmaster, druid and summoner, or beastmaster and druid, from one fight). Site 4 now serves the beastmaster alone. Sites 11 and 20 give the foe to the druid and a task to the beastmaster. Site 17 gives the foe to the beastmaster and a task to the druid. Site 27 already followed the rule as the user wrote it. Site 28 follows it. The summoner's den calls are deferred (Q3).

## 6. Coverage against the repertoires (proposal, for user review)

Names are proposals. Effects, costs and cooldowns come in round 4. "Band" is the band of the source.

### 6.1 Learnable entries

| Line (plan) | Starters | Learnable entry: source and band | Verdict |
|-------------|----------|-----------------------------------|---------|
| Dance (5.6) | 2 dances, names to set in round 4 | Moon Dance: site 3, Pravoka teacher (S2-S5). Lantern Dance: site 28, Dwarf teacher (S10-S13). Glade Dance: site 13, Crescent teacher (S14 and later). Tide Dance: site 21, Gaia teacher (S22-S24) | 4 entries, meets "about 4" |
| Song | Regen, Tempo, Ward | Barrow Dirge: site 5, Elfheim teacher (S4-S7). Lay of Flowers: site 1, Melmond teacher (the site opens S1, the errand starts S11). Saga of Hrimfell: site 26, Onrac teacher (S20-S24). Siren Song: site 21, Lufenia teacher (S22-S24, errand from S26) | 4 entries, meets "about 4" |
| Totem | Regen totem, Ember totem | Moon totem: site 6 (S5-S8). Hearth totem: site 14 (S15-S17). Frost totem: site 27 (S24-S27) | 3 entries, meets "about 3" |
| Shapeshift | Bear, Wolf, Hawk | Serpent: site 11 (S12-S14). Roc: site 17 (S17-S20). Cat: site 20 (S21-S23). Mammoth: site 27 (S24-S27) | 4 entries, kept (D-AT23 supersedes "about 3") |
| Hex | Weakness, Doom | Withering Touch: site 2, Coven hall (S2). Grave Chill: site 1 (S1-S3). Plague Curse: site 10 (S11-S13). Hex of Ruin: site 22 (S23-S26) | 4 entries, meets "about 4" |
| Remedies and plagues | Salve, Tonic. Plague doctor adds Miasma and Inoculate | Herb Balm: Matoya (S3). Antivenom: site 7 (S6-S9). Fever Cordial: Crescent guild step (S14). Panacea: site 19 (S23-S26). Frost Balm: site 26 (S20-S24). Plagues: Venom Mist (site 7), Ink Cloud (site 19) | 5 remedies and 2 plagues, kept (D-AT23 supersedes "about 3") |
| Airship Command | Broadside | Fire Cannon: site 12 part, claimed at Gaia (S14, claimed after S23). Lightning Cannon: site 16 part (S17-S19). Mega Shot and Ice Cannon: site 23 (S23-S27) | 4 entries, meets "4" |
| Ninjutsu (7.6) | Shuriken, Smoke Bomb, Shadow Step | Keen Edge: site 8 trial (S6-S9). Mirror Image: site 9 trial (S10-S13). Mist Veil: site 20 trial (S21-S23). Shadow Bind: site 18 lesson (S17 and later). Every entry is granted after S19 (D-AT18). Fire Release: chest at site 3. Ice Release: chest at site 15. Thunder Release: chest at site 16 | 7 entries, meets "7" |
| Tinker devices and Tools (7) | Turret, Mender drone (devices) | Shock Coil: dwarf hall step 1 (S4). Decoy Dummy: dwarf hall step 2 (S10). Drill, Bioblaster, Autocrossbow: parts at site 9 floors 2 to 4 (S10-S13), claimed at the forge after S19 | 2 devices and 3 tools. Needs two new LEARN lines (Q5) |
| Undead servants (7.5) | none | Zombie: site 1. Bat Swarm: site 8. Mummy: site 5. Reaper: site 22. Vampire Lord: site 25 | 5 of 5, plan 7.5's sources replaced (6.2) |
| Summon companions | none | Earth spirit: site 9. Fire spirit: site 14. Ice spirit: site 15. Thunder spirit: site 16. Ice Jarl: site 26 | 5 named. No beast companions yet (Q3). No water, wind or holy spirit (round 5) |
| Beast families (7, Command) | Hound, a weak dog for Call Beast from S0 (D-AT22). The source is the class's own start | Wolf: site 4. Insect: site 7. Reptile: site 11 (task). Bird: site 17. Sea: site 19 (S23-S26). Great-cat: site 20 (task). Great-beast: site 27. Burrower: site 28 | Starter plus 8 families |
| Prayers (7.7) | Pray, Mend | Eight chapels, not sites | No change. Source type: chapel |
| Runic, Lore | none | Absorb in battle, Study on an enemy | No change. Source type: enemy |

### 6.2 Servants: amendment to plan 7.5

Plan 7.5 names each servant's source as an enemy kind (a Zombie, the Vampire, a Mummy, a Wraith or Specter, the Vampire Lord). The atlas replaces those with signature foes. The Zombie matches (early, site 1). The Mummy matches (mid game, site 5). The Bat Swarm moves from the Vampire (S11 boss) to the Bat King at site 8 (S6-S9), five stages earlier. The Reaper moves from a Wraith or Specter to site 22. The Vampire Lord stays late (site 25). The plan's Vampire at S11 then teaches nothing and the necromancer no longer needs to defeat it. The user accepted this on 2026-12-05 (D-AT21).

### 6.3 Shortfalls found and their state

| # | Shortfall | Proposed handling |
|---|-----------|-------------------|
| 1 | The ninja guild opens at S14, but its trial 1 (Gloam Caverns, S6-S9) sits in an earlier band, and D-AT11 puts promoted-class steps after S19. | Resolved by D-AT18. The guild stays open from S14, an early trial records a flag, and the entry is granted after S19. |
| 2 | S10 (grind 11.0) had one site. | Resolved by D-AT20. Site 28 is the second S10 site (approved, D-AT24). |
| 3 | The aeronaut promoted-class parts come from sites 12 and 16 before the Gaia hall opens (S23). | The parts are items held from the site. The hall grants the entries from S23. |
| 4 | Plan 5.6 has no LEARN line for tinker devices, tools or beast families. | Add `device`, `tool` and `family` lines to the flag list (Q5). The Hound is the first `family` entry. Plagues use the `remedy` line. |

## 7. Placement by band (proposal, for user review)

Counts are sites open in the band, from the stages in section 4.

| Band | Grind | Sites open | Count | Tier | Note |
|------|-------|-----------|-------|------|------|
| S5 (L8-11) | 5.0 | 3 lighthouse and cove, 5 barrow, 6 Moonwell | 3 | 1 | Matches the Marsh Cave's one tour |
| S6 (L10-13) | 13.5 | 5 barrow, 6 Moonwell, 7 Webwood, 8 Gloam | 4 | 1 | The keep has chance 0, so these add the fights the band lacks |
| S10 (L11-14) | 11.0 | 9 Deepmine, 28 Millrace | 2 | 2 | Site 28 closes the one-site shortfall |
| S14 (L17-20) | 11.5 | 11 Basilisk Mire, 12 Buried Hull, 13 Mistwood | 3 | 2 | Sites 12 and 13 start in S14 |
| S20 (L25-28) | 7.0 | 17 Roc's Eyrie, 18 hermit, 26 Hrimfell | 3 | 3 | Hrimfell is the first full tier 3 site. The Galleon moved to S23 (D-AT19) |
| S23 (L26-29) | 9.5 | 19 Galleon, 20 Lost Oasis, 21 Lagoon, 22 Cairnmoor, 23 Windworks, 26 Hrimfell | 6 | 3 | The most crowded band. The Galleon's move to S23-S26 adds a fourth full tier 3 site here and keeps it open into S24-S26 |

Sites outside these bands: 1, 2 and 4 (S1-S4), 10 (S11-S13), 14, 15 and 16 (S15-S19), 24, 25 and 27 (S24-S29), and the later stages of 19 (S24-S26). Each also adds fights to an adjacent stage with a grind of 1.0 to 4.5.

Vehicles (D-AT3): sites 1, 2, 4 and 5 to 8 are on foot or by the ship granted at S2. Sites 12 to 15 need the canoe and ship of S14 and the Frost Shore dock. Sites 16, 17, 18, 23 and 25 need the airship (S17). Site 19 needs the Onrac submarine, which needs the Oxyale granted at S23 (D-AT19). Site 28 is reached by the ship at the dwarf dock (S10) and the culvert on foot.

## 8. Classic behaviour (proposal, for user review)

Every site exists in Classic. Only the Remix layer is mode-gated.

1. **Treasure.** Chests hold random, level-appropriate gear of the original and gold. The roll uses the injectable RNG at first open and records the result with the chest's opened flag, so a reload does not reroll. Items come only from the original's existing list, so `tests/data/origShops.test.ts`, `tests/data/origManifest.test.ts` and `tests/data/obtainability.test.ts` stay green.
2. **Bosses.** Each lair keeps a plain boss and treasure. The named signature foes, the Remix NPCs and tasks, the guild halls and the teachers' errands are gated on the Remix mode flag. In Classic the Rotting Row house and the hall stay a ruin and the teachers are absent.
3. **Encounters.** Every new map gets an `encounterChance`. A dungeon floor takes its region's `CHANCE` constant (8 in the current tables), and quiet maps such as halls and shrines with no fights take 0. `tests/progression/origTravel.test.ts` requires one for every map.
4. **Travel table.** Each new dungeon needs a row in `assets/data/orig-travel.yaml` with classic-style targets, or an `exempt:` entry with a reason, as Cardia Deep has. These sites have no counterpart in the original, so exemption with a reason is the expected route. The `chances.maps` list must include every new map.
5. **Progression verifier.** New optional content is non-load-bearing for `npm run quest`. Like the optional stages S19 and S31, the sites carry `nonLoadBearing` rows. Mutation suite rows that gate a site must not fail uncaught.
6. **Balance.** Optional sites add experience that the curve model does not walk today. D-AT17 credits only a site's first visit in a later curve-model change. The balance guardrails never block a build (AGENTS.md standing rule), so any bound that trips is re-baselined and logged.
7. **Carried objects.** Elven lamps, tinker charges and the carried flame exist in Classic puzzles too. Model them as flags set at pickup (for example `CARRYING_LAMP`) so the original's item lists stay unchanged. This keeps the obtainability test and the manifest valid.

## 9. Field mechanics this needs (proposal, for user review)

This list feeds the Classic groundwork plan. What exists today comes from AGENTS.md: flag-driven patches work on interior maps (the Elfheim prince's bed patch), `keyItemGates`, locked rooms with doors (`rooms`), `showIf` and `hideIf` NPCs, inspect cells (text only), monster-in-a-box chests (`MapNPC.guard`), scripted encounters, named entrances and several world doors into one map (Cardia Deep has five), and conditional text on a flag (Lufenia's written words). Sites in the third column are the agreed sites that need the mechanic.

| Mechanic | Sites | Exists today | Engine work |
|----------|-------|--------------|-------------|
| Switches and levers that set a flag, with a patch change on the map | 1, 2 (false wall), 9, 10 (fonts), 12 (valve), 14 (sluices), 23 (turbines) | Patches follow flags. Inspect cells show text only | New: an inspect cell that sets a flag. Small |
| Step plates and ordered standing stones | 6 | No | New: a trigger on tile entry with a sequence |
| One-way drops | 4, 8 | Transitions exist | New: a one-way transition with no return door. Small |
| Mine-cart rails (forced movement along a track) | 9 | No | New: a rail movement mode. Medium |
| Water-level swaps (flood and drain change walkable rooms) | 19 | Patches follow flags | New: mutually exclusive patch groups driven by a lever. Small |
| Dark rooms with a carried light | 5, 8 | Room masks black out cells outside a room | New: a light radius mask tied to a carried-lamp flag. Medium |
| Sliding and pushing movement (ice, gusts) | 15, 16 | No | New: forced slide until blocked, and wind push zones. Medium |
| Conditional transitions (a wrong turn returns you, mirage doors) | 13, 20, 26 (whiteout) | `wayOutSearch` reads open transitions, so a flag-conditioned transition probably exists. Verify | New: a transition chosen by the path taken, and an area redirect on the world map for the whiteout. Medium |
| Cracking floors (a tile that fails on the second step) | 17, 27 | No | New: a timed tile state change and a fall to another map. Medium |
| NPCs that move on each map entry | 27 | `showIf` and `hideIf` toggle presence | New: a seeded placement choice per entry |
| Carried-flame timers | 26 | No | New: a step countdown on a carried flame, stored in flags. Needs a decision on save storage |
| Step-count tides | 21 | No | New: a step counter, read by a tide patch group, stored in flags |
| Sites with several linked world entrances | 22 | Several doors into one map exist (Cardia Deep) | Flag-linked doors. Small |
| A world patch opened from inside a map (the beacon) | 3 | Patches follow flags, and the lever sets the flag | Uses the lever work. The patch must keep every world check green with the patch off and on |
| Mirrors that steer light beams | 25 | No | New: a beam tracer and rotatable mirror objects. Large |
| Gaze corridors crossed behind cover | 11 | No | New: a line-of-sight hazard. Medium. Classic uses a non-lethal effect |
| Webs burned, tunnels blasted | 7, 9 | `keyItemGates` and flag-driven objects | A flag-set interaction tied to a carried flag. Small |
| Inscriptions read after a flag | 24 | Lufenia's written words | Reuse |
| Locked doors and rooms | many | `rooms` with door art, `keyItemGates` | Reuse |

New engine work, in the order the first wave needs it: levers, one-way drops, dark rooms, then (later waves) step plates, rails, sliding, cracking floors, tides, flame timers, light beams. Each lands with a test of its own and a debug scenario.

## 10. World placement (proposal, for user review)

Each new world site is a pin and a spot in its region's spec (`assets-src/tools/layouts/world_specs/<region>.py`) plus a layout script for each of its maps. A1 sites live in `a1/world_a1_pins.py`, which is Cornelia-relative and not scaled. Later regions add a door in `world_specs/later_doors.py` and a spot such as `<prefix>_s_<name>`.

Constraints:

1. **Land.** The world holds 33,005 land cells against a floor of 33,000 (the `land` check of `world.py`). A site must not remove land. Cave mouths, ruins and stone rings sit on existing land. Sites that need new ground, such as the northern isle of site 25 and the sea stack of site 16, must add land in the same wave.
2. **Checks.** Every wave must pass `python3 -I assets-src/tools/layouts/world.py` (the whole check list, including `coverage`, `straits`, `berths`, `fords`, `ranges`, `act1` and `walks`). The beacon's reef passage is a patch, so it must pass with the patch off and on, and it must not shorten Pravoka's channel or the ship walks of the travel table.
3. **Act 1.** Site 1 reuses the tomb that `tests/data/overworldLayout.test.ts` checks (text and the single east-footbridge approach). The crypt entrance must keep both promises. Site 3's lighthouse is the existing landmark.
4. **Verifier.** New sites are optional and non-load-bearing, so they appear in `nonLoadBearing` rows and out of the witness path. The geography proof (g) reads only `world-anchors.yaml`, so sites need no anchor.
5. **Layout scripts.** Every region layout `.py` stays under 250 lines (`tests/data/questCeilings.test.ts`), so a large site splits its script like `a1/town_pravoka_rooms.py` does.
6. **Compile and determinism.** A world edit recompiles the world (about 4 minutes and 15 GB), runs `build_map.py --check-determinism --changed overworld` and `mode7_atlas.py --check-determinism overworld`, and leaves `git diff --exit-code assets assets-src/maps` clean. The integrator runs the full check once per merge batch.
7. **Saves.** A new map or door adds no save field. A save inside a new map loads where it was saved, and `wayOutSearch` needs a way out from every new map.
8. **Waves.** One wave per region, A1 first (sites 1, 2, 3, 4), then ELF (5 to 8), EARTH (9, 10, 11 and 28), FIRE (12 to 15), ORDEAL (16 to 18), WATER (19, 20, 21, 26), and WIND (22 to 25, 27). The user plays each wave before the next starts (D-AT15). Each wave updates the grind fit once the curve credits first visits (D-AT17).

## 11. Open items and questions

### 11.1 Later rounds

| Round | Content | Depends on |
|-------|---------|-----------|
| 2 | Weapons and armour (plan 29.1 item 1). Treasure tables for Classic need the original's gear list per band | This atlas, for chest tiers |
| 3 | Spells and late-game books, including the Star Vaults' books (site 24) | Round 1 |
| 4 | Detailed repertoire assignments: entry effects, costs, cooldowns, final names, starter dances and families | Sections 5 and 6 |
| Later (curve model) | The quest curve credits a site's first visit as optional XP (D-AT17), then `npm run grind-fit` re-fits the targeted bands | Any wave landed, the curve model |
| 5 | Superbosses (2 to 3 Remix-only sites, S29 and later), the top summon tier (water, wind, holy and beast companions), and the economy (gold x1.25 against books, Ether, gear and tithes) | Rounds 2 to 4 |

### 11.2 Open questions for the user

| # | Question | Default if you do not answer |
|---|----------|------------------------------|
| Q3 | Under D-AT8 the summoner gets no beast companion at any den. Should some dens add a summoner task, or do beast companions wait for round 5? | Wait for round 5 |
| Q4 | Site 18 was listed as "a ninja or monk-line lesson". The monk line has no repertoire. Is a ninja lesson (Shadow Bind) right? | Ninja |
| Q5 | Add `device`, `tool` and `family` to the `LEARN:<line>:<entry>` lines? | Yes |
| Q10 | Should the Classic random treasure roll be stored per chest as a save flag (section 8) or per map visit? | Per chest |

### 11.3 Closed questions

| # | Question | Closed by |
|---|----------|-----------|
| Q1 | Should the curve credit optional sites? | D-AT17: first visit only, a later curve-model change |
| Q2 | Is flag-then-grant right for the ninja guild? | D-AT18 |
| Q6 | What does Command tame before a family flag is set? | D-AT22: the beastmaster starts with the Hound |
| Q7 | Replace plan 7.5's servant sources with signature foes? | D-AT21: accepted |
| Q8 | Accept one site at S10 or add a second? | D-AT20: add site 28 |
| Q11 | Approve site 28 (Nerrick's Millrace)? | D-AT24: approved |
| Q9 | Is the submarine granted before S20? | D-AT19: site 19 moves to S23-S26, after the Oxyale |
