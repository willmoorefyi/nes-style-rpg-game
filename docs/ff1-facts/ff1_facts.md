# NES Final Fantasy I (NA, 1990): mechanics facts, cited

Researched 2026-11-29. Scope: the NES game. Where a remake differs, it is said so, and the claim is marked.

## Sources and how far to trust them

| Key | Source | Type | Trust |
|---|---|---|---|
| **DIS** | Entroper/FF1Disassembly (Disch's commented disassembly), https://github.com/Entroper/FF1Disassembly, files `Final Fantasy Disassembly/bank_0B.asm`, `bank_0C.asm`, `bank_0E.asm`, `bank_0F.asm`, `bank_00.dat` (raw ROM bank 0) | disassembly | authoritative (the code itself) |
| **MECH** | "Final Fantasy Game Mechanics" FAQ v0.85 (2012; credits anomie, Paulygon, Alex Jackson, Disch's FFHackster), GameFAQs NES FF1 FAQ 57009: https://gamefaqs.gamespot.com/nes/522595-final-fantasy/faqs/57009 (read through the Wayback copy https://web.archive.org/web/2020/https://gamefaqs.gamespot.com/nes/522595-final-fantasy/faqs/57009 because GameFAQs serves a Cloudflare wall) | mechanics guide, data pulled from the ROM with FFHackster | authoritative for data tables |
| **FFR** | FF1 Randomizer source, vanilla chest table `FF1Lib/ItemLocations.cs`, floors `FF1Lib/Teleporters.cs`, enums `FF1Lib/Enums.cs`, `FF1Lib/Music.cs`: https://github.com/FiendsOfTheElements/FF1Randomizer (branch `dev`) | ROM-derived data (the vanilla chest contents by ROM address 0x3100+) | authoritative for chest contents |
| **RPGC** | RPGClassics FF1 shrine: http://shrines.rpgclassics.com/nes/ff1/ (whitemagic, blackmagic, weapons, armor, shields, helmets, gauntlets, maps/treasure .shtml) | fan site | secondary; has errors (noted where found) |
| **SW** | StrategyWiki, Final Fantasy/Black magic and /White magic (Wayback copies: https://web.archive.org/web/20260311165204/https://strategywiki.org/wiki/Final_Fantasy/Black_magic, https://web.archive.org/web/20261021215750/https://strategywiki.org/wiki/Final_Fantasy/White_magic) | wiki | secondary |
| **FAN** | Final Fantasy Wiki (fandom), Wayback copies: Bestiary (Final Fantasy) https://web.archive.org/web/20260529194309/https://finalfantasy.fandom.com/wiki/Bestiary_(Final_Fantasy); Evil Eye; Piranha https://web.archive.org/web/20260609063514/https://finalfantasy.fandom.com/wiki/Piranha_(Final_Fantasy); Ribbon https://web.archive.org/web/20260311002430/https://finalfantasy.fandom.com/wiki/Ribbon_(Final_Fantasy); themes Chaos Shrine / Matoya's Cave / Mt. Gulg (`.../wiki/Chaos_Shrine_(theme)` etc.) | wiki | secondary |
| **WP** | Wikipedia, "Music of Final Fantasy I and II", All Sounds of Final Fantasy I•II track list: https://en.wikipedia.org/wiki/Music_of_Final_Fantasy_I_and_II | encyclopedia | secondary |

Note: finalfantasy.fandom.com, strategywiki.org, gamefaqs and vgmdb answered live requests with Cloudflare walls or HTTP 402/403, so their content was read from Wayback snapshots (dates in the URLs).

Labels: **VERIFIED** = the disassembly or ROM data shows it, or two independent sources agree. **SINGLE-SOURCE** = one source only. **UNVERIFIABLE** = not found.

---

## 1. Status after battle; buffs at battle end

**Fact (VERIFIED, DIS + MECH).** Out of battle a character holds **one** ailment only: none, dead, stone or poisoned. At battle end the in-battle bitflags are converted back and **only Dead, Stone and Poison persist**. **Blind (DARK), paralysis ("stun"), sleep, silence (MUTE) and confusion are all dropped at battle end.**
- DIS `bank_0B.asm`, `ConvertIBAilmentToOB` [$9AAD]: `AND #(AIL_DEAD | AIL_STONE | AIL_POISON) ; Death/Stone/Poison are the only ailments ; that persist out of battle`. The OB format comment: `00 = normal, 01 = dead, 02 = stone, 03 = poisoned`.
- Priority when several are set (DIS `lut_AilmentIbToOb: .BYTE 0, 1, 2, 1, 3, 1, 2, 1`): dead beats stone beats poison. So a character who is stone and poisoned leaves battle as stone only (the poison is lost); dead and anything leaves as dead.
- MECH STATUSES: Blind "Cure: LAMP, Automatically at the end of battle"; Paralysis "Cure: PCs - 25% Chance each turn, Automatically at the end of battle"; Sleep "Automatically at the end of battle"; Silence "Cure: AMUT, Automatically at the end of battle". Poison and Petrify list no end-of-battle cure (Poison: "takes 1HP of damage for each step in the world map. Poison will not reduce a character's HP below 1 outside of battle, but can kill a character in-battle"; Petrify: "this status cannot be cured in-battle", cure SOFT).
- After battle the party is re-sorted with dead/stone/poisoned members to the back (DIS `ReSortPartyByAilment`, weights dead $40 > stone $20 > poison $10; MECH "Party Reordering": the sort is bugged in 106 of 256 status combinations).

In-battle recovery (VERIFIED, DIS + MECH):
- Hero paralysis: on the hero's turn, 25 % chance to recover (DIS `Battle_PlayerTryUnstun`: `AND #$03 ... unstun if 0 (25% chance)`).
- Hero sleep: on the hero's turn, wakes unless `MaxHP - random[0,80]` is 0, so effectively always wakes if Max HP > 80 (DIS `Battle_PlayerTryWakeup`; MECH: "Wake if R = 0...80 is less than Max HP").
- Enemy paralysis: 25/256 (about 9.8 %) per turn. Enemy sleep is bugged: enemies always wake on their first turn (DIS: "the end result is that an enemy will ALWAYS immediately wake up when asleep"; MECH bug list "Enemies always wake from sleep").

**Buffs/debuffs (VERIFIED, DIS).** Hit-multiplier (FAST/SLOW), absorb/defense (FOG/FOG2), evade (RUSE/INVS/INV2), elemental resist (AFIR/AICE/ALIT/ARUB/WALL) live only in the per-battle "IB" stat block `btl_chstats` ($6800, $12 bytes per hero). It is rebuilt from the permanent stats at every battle start (DIS `LoadOneCharacterIBStats`: copies hit rate, magic def, evade, absorb, damage, resist from OB stats and sets `btlch_numhitsmult` to 1) and is never written back. So **every buff and debuff ends at battle end**. TMPR and SABR never work on heroes on the NES (DIS: "This routine does not load/save btlmag_defender_strength, which means TMPR/SABR will not work when cast on players!"; MECH "From a Player standpoint, LOCK, TMPR, SABR, and XFER do not work, and LOK2 actually helps the enemy").

Remakes: MECH FAQ says Origins (PS1) "fixes the vast majority" of the NES bugs (TMPR/SABR work there). How the PR or GBA handle statuses after battle: **UNVERIFIABLE** (no source found).

---

## 2. Ambush / first strike

**Formula (VERIFIED, DIS `bank_0C.asm` lines ~380-436 + MECH "Ambush/Preemptive", credited to Paulygon):**
- If the formation's "no run" bit is set, there is no check: the battle is always normal (DIS: `see if "no run" bit is set. If it is, there is no strike first/surprised check`; MECH "Non-Runnable Battles can only be Normal").
- `S = (leader's Agility + leader's Luck) / 8` (party slot 1 only, integer division).
- `V = random[S, 100] + S - surprise_rate`, clamped at 0. (`RandAX` is inclusive.)
- `V < 11` (i.e. V <= 10): **the party is surprised** ("ambush"). `V >= 90`: **the party strikes first** ("preemptive"). Otherwise normal.
- The surprise rate is a per-formation byte (`btlform_surprise`). MECH table: most formations 4; 27 (Tigers, Scorpions, Trolls, Hydras, Medusas, Catmen, Saurias, Bulls); 30 (formation 65, Caribes/Gators/Ochu); 33 (WrWolves, Ochos, NaOcho, Hydra+Ochu, and the Wizards); 55 (Spiders/Scum, Arachnids, Cerebus, Cerebus+WzOgre); 75 (GrImp+WrWolf+Giants, Mages, WarMech/Fighters); 90 (Shadows).

Worked probabilities (my arithmetic from the formula, uniform RNG assumed; the NES RNG is table-based so real odds drift):

| S = (Agi+Luck)/8 | rate 4 | rate 27 | rate 55 | rate 75 | rate 90 |
|---|---|---|---|---|---|
| 1 | ambush 13.0 %, first strike 8.0 % | 36.0 %, 0 % | 64.0 %, 0 % | 84.0 %, 0 % | 99.0 %, 0 % |
| 3 | 9.2 %, 10.2 % | 32.7 %, 0 % | 61.2 %, 0 % | 81.6 %, 0 % | 96.9 %, 0 % |
| 5 | 5.2 %, 12.5 % | 29.2 %, 0 % | 58.3 %, 0 % | 79.2 %, 0 % | 94.8 %, 0 % |
| 8 | 0 %, 16.1 % | 23.7 %, 0 % | 53.8 %, 0 % | 75.3 %, 0 % | 91.4 %, 0 % |
| 12 | 0 %, 21.3 % | 15.7 %, 0 % | 47.2 %, 0 % | 69.7 %, 0 % | 86.5 %, 0 % |

**What each does (VERIFIED, DIS):**
- **Surprised:** message `BTLMSG_SURPRISED`, then the game jumps to `BattleLogicLoop_DoCombat`, skipping the party's command input for round 1. The enemies act normally. The heroes still get a turn slot, but it is only used for the wake-up/unparalyse roll (DIS comment: "party members can't attack or do other commands, they *DO* still get a turn ... used if the character becomes stunned or falls asleep").
- **Strike first:** message `BTLMSG_STRIKEFIRST`, flag `btl_strikingfirst` set. In round 1 every enemy turn is skipped (`LDA btl_strikingfirst / BNE @NextTurn ; skip their turn`); the flag clears at the end of the round.
- **Running in a first-strike round always succeeds** (DIS `Battle_PlayerTryRun`: `LDA btl_strikingfirst / BNE @Success ; If yes, run success is guaranteed`; MECH: "Running is always successful in a preemptive attack, and never possible in unrunnable battles").
- **Unrunnable formations** (never ambush or first strike), MECH list: Wizards (1C), Earth (21), Cerebus+WzOgres (22), Fires (27), FrGiant+FrWolves (2E), ZomBulls (32), Phantom (46), Waters (49), Zombie Ds (4B), Blue D (4E), Worms (57), Gas D (59), Eye (69), every Fiend fight (73-7A), Chaos (7B), Vampire (7C), Astos (7D), Pirates / WzSahag+R.Sahags (7E), Garland / IronGols (7F).
- Normal running (for comparison): `Luck > random[0, level + 15]`, but the NES reads the wrong byte for "level" (DIS: "BUGGED - Reading wrong value -- should be OB, not IB"; MECH lists what it reads per slot).

Remakes: **UNVERIFIABLE** (not researched in a source).

---

## 3. CONF and confusion

| Item | Fact | Status |
|---|---|---|
| Spell | CONF, **black magic level 4**, shop price 4000 G, effectivity "Confuse", accuracy 64, element **Status**, target all enemies, effect routine 03 (status ailment) | VERIFIED (MECH spell table; RPGC black magic L4 "Conf: Confuses enemies. May begin to attack each other. All enemies") |
| Learners | BM, BW, RM, RW, Ninja | VERIFIED (MECH "BM RM NI"; RPGC "N RM RW BM BW"; SW "Ninjas: Uses level 1 - 4 spells", "Red mages: Uses level 1 - 4 spells ...") |
| Hit chance | Base 148 (0 if the target resists Status, +40 if weak) + 64 - target magic defence, rolled against 0..200 | VERIFIED (MECH "Chance to Hit" formula; DIS) |
| What a confused enemy does | On its turn: 25 % chance (`random < $40`) it recovers ("Cured!"); otherwise it **casts FIRE on a random enemy** (its own side, possibly itself), drawn so it looks like a physical attack. Same FIRE for every enemy. | VERIFIED (DIS `bank_0C.asm` ~6739-6764: `cast FIRE on a random enemy`; MECH "Enemies do not actually 'attack' each other however, but rather, are programmed to cast the 'FIRE' spell") |
| Bug | If the last enemy kills itself through confusion the battle does not end until a hero targets an enemy or the round ends (possible hang) | VERIFIED (DIS comment "NOTE: This is BUGGED!!!!"; MECH bug list) |
| Enemy CONF while asleep/paralysed | The sleep/paralysis check runs first, so a sleeping/paralysed confused enemy does not roll the confusion cure | VERIFIED (DIS order of checks) |
| Can heroes be confused? | **No, in practice.** Only the CONF spell inflicts it, and no enemy casts CONF or has a confusion status attack (see 12). The hero turn code never reads the confusion bit (the only `AIL_CONF` reference in the code is the enemy routine). MECH: "PCs cannot be confused." | VERIFIED (DIS grep: one `AIL_CONF` use, enemy side; MECH) |
| End of battle | Confusion is dropped (not one of dead/stone/poison) | VERIFIED (section 1) |
| Recovery on being hit | None: the NES has no "hit cures confusion" code; the only cure is the 25 % roll on the enemy's turn | VERIFIED (DIS: no other `AIL_CONF` clear) |
| Wizard Staff | Casts **CONF** when used in battle (Item command), BW only, NES list price 50000 | VERIFIED (MECH weapon chart "Wizard[R] ... CONF ... BW"; RPGC "Wizard Staff ... BW ... Casts Conf in battle ... Waterfall") |

Remakes: the PR exposes a Confuse status for heroes (the fandom Ribbon page lists Confuse among the statuses the PR Ribbon blocks), but the details are **UNVERIFIABLE** here.

---

## 4. Spell learn lists (NES)

Notation, from MECH's spell table, expanded: "WM" in MECH means White Mage **and** White Wizard; "RW"/"WW"/"BW"/"KN"/"NI" means only that upgraded class. Fighter, Thief, Black Belt and Master learn nothing. Prices are per spell (NES), the same for every spell of a level.

Cross-check: MECH (ROM data via FFHackster) and SW's class summaries agree on every row. RPGC agrees on all but two rows (marked †), where SW backs MECH, so those are VERIFIED to MECH's reading.

| Lv | Price | Spell | School | WM | WW | RM | RW | KN | BM | BW | NI |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 100 | CURE | W | x | x | x | x | x | | | |
| 1 | 100 | HARM | W | x | x | | | | | | |
| 1 | 100 | FOG | W | x | x | x | x | x | | | |
| 1 | 100 | RUSE | W | x | x | | x | x | | | |
| 1 | 100 | FIRE | B | | | x | x | | x | x | x |
| 1 | 100 | SLEP | B | | | x | x | | x | x | x |
| 1 | 100 | LOCK | B | | | x | x | | x | x | x |
| 1 | 100 | LIT | B | | | x | x | | x | x | x |
| 2 | 400 | LAMP | W | x | x | x | x | x | | | |
| 2 | 400 | MUTE | W | x | x | x | x | x | | | |
| 2 | 400 | ALIT | W | x | x | x | x | x | | | |
| 2 | 400 | INVS | W | x | x | x | x | x | | | |
| 2 | 400 | ICE | B | | | x | x | | x | x | x |
| 2 | 400 | DARK | B | | | x | x | | x | x | x |
| 2 | 400 | TMPR | B | | | x | x | | x | x | x |
| 2 | 400 | SLOW | B | | | x | x | | x | x | x |
| 3 | 1500 | CUR2 | W | x | x | x | x | x | | | |
| 3 | 1500 | HRM2 | W | x | x | | | | | | |
| 3 | 1500 | AFIR | W | x | x | x | x | x | | | |
| 3 | 1500 | HEAL | W | x | x | | | | | | |
| 3 | 1500 | FIR2 | B | | | x | x | | x | x | x |
| 3 | 1500 | HOLD | B | | | x | x | | x | x | x |
| 3 | 1500 | LIT2 | B | | | x | x | | x | x | x |
| 3 | 1500 | LOK2 | B | | | x | x | | x | x | x |
| 4 | 4000 | PURE | W | x | x | x | x | | | | |
| 4 | 4000 | FEAR | W | x | x | | | | | | |
| 4 | 4000 | AICE | W | x | x | x | x | | | | |
| 4 | 4000 | AMUT | W | x | x | | x | | | | |
| 4 | 4000 | SLP2 | B | | | x | x | | x | x | x |
| 4 | 4000 | FAST | B | | | x | x | | x | x | x |
| 4 | 4000 | CONF | B | | | x | x | | x | x | x |
| 4 | 4000 | ICE2 | B | | | x | x | | x | x | x |
| 5 | 8000 | CUR3 | W | x | x | x | x | | | | |
| 5 | 8000 | LIFE | W | x | x | | x | | | | |
| 5 | 8000 | HRM3 | W | x | x | | | | | | |
| 5 | 8000 | HEL2 | W | x | x | | | | | | |
| 5 | 8000 | FIR3 | B | | | x | x | | x | x | |
| 5 | 8000 | BANE | B | | | | x | | x | x | |
| 5 | 8000 | WARP † | B | | | | x | | | x | |
| 5 | 8000 | SLO2 † | B | | | x | x | | x | x | |
| 6 | 20000 | SOFT | W | x | x | | | | | | |
| 6 | 20000 | EXIT | W | | x | | x | | | | |
| 6 | 20000 | FOG2 | W | x | x | | x | | | | |
| 6 | 20000 | INV2 | W | x | x | | x | | | | |
| 6 | 20000 | LIT3 | B | | | | x | | x | x | |
| 6 | 20000 | RUB | B | | | | | | x | x | |
| 6 | 20000 | QAKE | B | | | | | | x | x | |
| 6 | 20000 | STUN | B | | | | | | x | x | |
| 7 | 45000 | CUR4 | W | | x | | | | | | |
| 7 | 45000 | HRM4 | W | | x | | | | | | |
| 7 | 45000 | ARUB | W | x | x | | x | | | | |
| 7 | 45000 | HEL3 | W | x | x | | | | | | |
| 7 | 45000 | ICE3 | B | | | | x | | x | x | |
| 7 | 45000 | BRAK | B | | | | | | | x | |
| 7 | 45000 | SABR | B | | | | | | | x | |
| 7 | 45000 | BLND | B | | | | | | x | x | |
| 8 | 60000 | LIF2 | W | | x | | | | | | |
| 8 | 60000 | FADE | W | | x | | | | | | |
| 8 | 60000 | WALL | W | | x | | | | | | |
| 8 | 60000 | XFER | W | | x | | | | | | |
| 8 | 60000 | NUKE | B | | | | | | | x | |
| 8 | 60000 | STOP | B | | | | | | | x | |
| 8 | 60000 | ZAP! | B | | | | | | | x | |
| 8 | 60000 | XXXX | B | | | | | | | x | |

† RPGC disagrees: it lists WARP as "RW BM BW" and SLO2 as "RW BM BW". MECH has WARP "BW RW" and SLO2 "BM RM", and SW backs MECH ("Black mages: Uses any level 1 - 6 spell (except Teleport)"; "Red mages: Uses level 1 - 4 spells, Firaga and Slowara"). So: **no BM WARP; RM does learn SLO2.**

SW summaries quoted: White: "White mages: Uses any level 1 - 6 spell (except Exit), NulDeath and Healaga", "White wizards: Uses any spell", "Red mages: Uses select level 1 - 4 spells, and Curaga", "Red wizards: Uses most level 1 - 6 spells and NulDeath, but not Heal or Dia spells, Curaja, and a few others", "Knights: Uses level 1 - 3 spells that are not in the Heal or Dia families." Black: "Black mages: Uses any level 1 - 6 spell (except Teleport), Blizzaga and Blind", "Black wizards: Uses any spell", "Red mages: Uses level 1 - 4 spells, Firaga and Slowara", "Red wizards: Uses level 1 - 5 spells, Thundaga and Blizzaga", "Ninjas: Uses level 1 - 4 spells".

Prices: MECH spell table and RPGC (L1 100, L2 400, L3 1500, L4 4000, L5 8000, L6 20000, L7 45000, L8 60000) agree: VERIFIED. RPGC shop towns (SINGLE-SOURCE): L1 Corneria, L2 Pravoka, L3 and L4 Elfland, L5 Melmond, L6 Crescent Lake, L7 Gaia and Onrac, L8 Onrac and Lefein (the fandom-era rename is Lufenia).

Version note: SW: "Spell MP cost refers to the amount of MP required to cast a spell in the Dawn of Souls and Anniversary editions. All versions prior to that simply require one allocation of spell casting for their respective levels." So GBA/PSP use MP, NES/PS1 use charges. Remake prices and learn lists: not compared here.

Known NES spell bugs (MECH bug list + DIS): LOCK always misses; LOK2 uses Evasion Up (helps the enemy); TMPR/SABR do nothing on heroes; HEL2 effectivity 48 instead of 24; AFIR/XFER-style resist changes fail on enemies; FOG does not work on enemies (absorb loaded from ROM).

---

## 5. Spell charges by class

**VERIFIED (DIS + MECH):**
- DIS `bank_0B.asm` level-up, lines ~933-941: `CMP #CLS_KN / BEQ / CMP #CLS_NJ / BEQ ; Knights/Ninjas cap at 4 MP / LDA #9+1 ; all other classes cap at 9 MP`. So **cap 9 for every caster, 4 for Knight and Ninja**, per spell level.
- MECH "Spell Charges by Level": Knight "Starting at L15, gain a charge for L1, L2, and L3 every odd numbered level. Cap charges at all levels at 4. NOTE: A Fighter must class change before level 43 in order to gain all 4 charges." Ninja: the same with "L1, L2, L3, and L4".
- Levels: Knight uses **white L1-L3**, Ninja **black L1-L4** (MECH tables; SW quotes above).
- MECH gives the full per-level tables for RM/RW and WM/WW/BM/BW (they share one table). It notes a likely bug: the RM gains a tenth L1 charge at level 35 (an extra gain at 22), which the cap of 9 makes harmless.
- Fighter, Thief, Black Belt and Master have no charges.

---

## 6. Item spells (battle "Item"/use command)

| Item | Spell | Status |
|---|---|---|
| Heal Staff | HEAL | VERIFIED (MECH; RPGC "Restores HP to party") |
| Mage Staff | FIR2 | VERIFIED (MECH; RPGC "Casts Fire 2 in battle") |
| Light Axe | HRM2 | VERIFIED (MECH; RPGC "Casts HARM 2 in battle") |
| Bane Sword | BANE | VERIFIED (MECH; RPGC "Casts BANE in battle") |
| Heal Helmet | HEAL | VERIFIED (MECH; RPGC "Restores HP of party members") |
| Thor's Hammer | LIT2 | VERIFIED (MECH; RPGC "Casts LIT 2 in battle") |
| Defense (sword) | RUSE | VERIFIED (MECH; RPGC "Casts RUSE in battle") |
| Wizard Staff | CONF | VERIFIED (MECH; RPGC) |
| Zeus Gauntlet | LIT2 | VERIFIED (MECH; RPGC "+cast LIT 2"; RPGC's "protect against LIT" is wrong, MECH lists no resist) |
| Power Gauntlet | SABR | VERIFIED as SABR in MECH; RPGC's text "Protects against use of SABR" is garbled. NB SABR does nothing for heroes on the NES (section 1) |
| White Shirt (MECH "White [R]", robe) | INV2 | VERIFIED (MECH; RPGC "Casts INV2 in battle") |
| Black Shirt ("Black [R]") | ICE2 | VERIFIED (MECH; RPGC "Casts ICE 2 in battle") |
| ProCape | **none** on NES: no spell, no resistance; Defense 8, Weight 2 (MECH armor chart: `ProCape 8 2 --- ---- 20000`; RPGC "None") | VERIFIED for NES. Remake specials: **UNVERIFIABLE** |

Silence blocks the Item command too on NES (MECH: "MUTE status prevents Item and Drink as well").
Equip lists from MECH that differ from RPGC (not asked, noted): MECH Heal Helmet "KN NI" vs RPGC "K".

---

## 7. Ribbon and armour resistances

On the NES "resist" is an **element bitmask**. Status-type spells carry an element, and resisting it sets the base hit chance to 0 (spell accuracy minus magic defence still applies, and a roll of 0 always hits), so it **lowers** the odds and does not make the wearer immune.
- MECH: "If the target is Resistant to the spell's element, set BC to 0 ... A 0 is always a successful hit."
- FAN (Ribbon): "In pre-pixel remaster releases, status effects cannot be directly resisted, only the element of the status-inflicting attack. Additionally, resisting the element only reduces the accuracy of the status-inflicting attack rather than nullifying it ... In the pixel remaster release, status resistances are separated from elemental resistances and provide complete immunity."

| Armour | Resists (element bits) | Status |
|---|---|---|
| **Ribbon** | **All 8**: Status, Poison/Stone, Time, Death, Fire, Ice, Lightning, Earth. Defense 1, Weight 1 | VERIFIED (MECH armor chart "Ribbon ... ALL" and each element's "Defenses" list; FAN NES-era list: Fire, Ice, Lightning, Earth, Spirit, Poison, Time, Instant Death) |
| Flame Armor / Flame Shield | **Ice** | VERIFIED (MECH; RPGC "Effective against ICE attacks") |
| Ice Armor / Ice Shield | **Fire** | VERIFIED (MECH; RPGC "Effective against FIRE attacks") |
| Opal Armor, Opal Shield | Lightning | SINGLE-SOURCE (MECH; RPGC lists none) |
| Opal Bracelet, Opal Helm, Opal Gauntlet | none | SINGLE-SOURCE (MECH) |
| Dragon Armor | Fire, Ice, Lightning | SINGLE-SOURCE (MECH; RPGC only says "Effective against DRAGON attacks") |
| Aegis Shield | Poison/Stone (covers BANE, BRAK, GLANCE, the POISON breaths, STINGER, poison touches) | VERIFIED (MECH; RPGC "Protects against GLANCE and other spells") |
| ProRing | Death (RUB, XXXX, SQUINT, TOXIC) | VERIFIED (MECH; RPGC "Blocks efect of RUB") |
| White Shirt | Fire, Death | SINGLE-SOURCE (MECH) |
| Black Shirt | Ice, Time | SINGLE-SOURCE (MECH) |

Does hero armour resistance work on the NES? **Yes** (VERIFIED, DIS). `LoadOneCharacterIBStats` copies `ch_resist` into `btlch_elemresist`, and the magic code loads `btlmag_defender_elemresist` from it. No source names a Ribbon resistance bug. The only Ribbon bug listed is cosmetic: "The Ribbon's name has an extra space" (MECH bug list). The resistance bugs that do exist are on the enemy side: "Enemy elemental resistance is not stored in the in-RAM data, so spells like AFIR and XFER don't work" (MECH). Also, in some attacks the enemy's weakness byte is used as its attack element (DIS line ~4137, MECH "Status Attack Element is not used. Instead, the enemy's weakness is used in its place").
Caveats: Mindflayer's (SORCERER) instant-death touch has no element, so no armour reduces it (MECH note on SORCERER; FAN: "The non-elemental KO-inflicting attacks of the Mindflayer can thus bypass the protections of the Ribbon in all releases").

---

## 8. Bestiary numbering (PR, and the same in Dawn of Souls for the first 128)

Source: FAN Bestiary (Final Fantasy), "Pixel Remaster" list (128 entries) and "Dawn of Souls" list (its first 128 are identical in order). Spot checks: the FAN Evil Eye page's bestiary navigator shows #075, the Piranha page shows **#051** (NES name CARIBE). **VERIFIED** for #51 and #75; the rest is SINGLE-SOURCE (the list). Origins (PS1) is said to be "ordered roughly in the order they are encountered"; its numbering was not checked. The NES itself has no bestiary; its ROM index order (MECH "Enemy Data", 001 IMP .. 128 CHAOS) is different (e.g. ROM 051 = EYE, ROM 088 = CARIBE).

**#51 = Piranha (NES "CARIBE").** #50 Ankheg (NES PEDE), #52 Red Piranha (R.CARIBE).

Numbered list (generated mechanically from the FAN page; 128 entries, the 4 rematch Fiends at 124-127):
```
  1 Goblin            33 Astos             65 Fire Gigas        97 Sea Scorpion
  2 Goblin Guard      34 Mummy             66 Red Dragon        98 Sea Troll
  3 Wolf              35 Wraith            67 Marilith          99 Ghost
  4 Crazy Horse       36 Anaconda          68 White Dragon     100 Water Elemental
  5 Skeleton          37 Hyenadon          69 Winter Wolf      101 Water Naga
  6 Black Widow       38 Lesser Tiger      70 Mindflayer       102 Kraken
  7 Gigas Worm        39 Minotaur          71 Ice Gigas        103 Tyrannosaur
  8 Warg Wolf         40 Hill Gigas        72 Specter          104 Black Knight
  9 Werewolf          41 Earth Elemental   73 Remorazz         105 Chimera
 10 Zombie            42 Troll             74 Dark Wizard      106 Guardian
 11 Ghoul             43 Wight             75 Evil Eye         107 Blue Dragon
 12 Garland           44 Ochre Jelly       76 Desert Baretta   108 Green Dragon
 13 Cobra             45 Cockatrice        77 Sabertooth       109 Stone Golem
 14 Ogre              46 Vampire           78 Wyvern           110 Air Elemental
 15 Ogre Chief        47 Ogre Mage         79 Wyrm             111 Spirit Naga
 16 Lizard            48 Sphinx            80 Manticore        112 Death Knight
 17 Pirate            49 Lich              81 Baretta          113 Earth Medusa
 18 Sahagin           50 Ankheg            82 Basilisk         114 Black Flan
 19 Sahagin Chief     51 Piranha           83 Allosaurus       115 Soldier
 20 Buccaneer         52 Red Piranha       84 Weretiger        116 Vampire Lord
 21 Shark             53 Crocodile         85 Sand Worm        117 Dark Fighter
 22 Bigeyes           54 White Croc        86 Minotaur Zombie  118 Warmech
 23 Tarantula         55 Ochu              87 King Mummy       119 Tiamat
 24 Ghast             56 Neochu            88 Medusa           120 Rhyos
 25 Scorpion          57 Hydra             89 Rakshasa         121 Death Eye
 26 Shadow            58 Horned Devil      90 Clay Golem       122 Purple Worm
 27 Green Slime       59 Pyrolisk          91 Nightmare        123 Iron Golem
 28 Crawler           60 Fire Elemental    92 Dragon Zombie    124 Lich (2nd)
 29 Gray Ooze         61 Fire Hydra        93 Sahagin Prince   125 Marilith (2nd)
 30 Gargoyle          62 Lava Worm         94 White Shark      126 Kraken (2nd)
 31 Bloodbones        63 Hellhound         95 Deepeyes         127 Tiamat (2nd)
 32 Piscodemon        64 Fire Lizard       96 Sea Snake        128 Chaos
```

---

## 9. Music (NES)

**How the NES picks a track (VERIFIED, DIS + ROM):** world map by vehicle (`@lut_VehicleMusic`: on foot and canoe $44, ship $45, airship $46, `bank_0F.asm`); standard maps by **tileset**, not by map (`@lut_TilesetMusicTrack: .BYTE $47, $48, $49, $4A, $4B, $4C, $4D, $4E`). So every map on one tileset shares one track. The map-to-tileset table (ROM bank 0, $2CC0, 64 bytes, read from `bank_00.dat`; map ids from FFR `Enums.cs MapIndex`):

| Tileset | Track | Maps | Song (official title, All Sounds of FF I•II, WP) |
|---|---|---|---|
| 0 | $47 | the 8 towns (Coneria, Pravoka, Elfland, Melmond, Crescent Lake, Gaia, Onrac, Lefein) | "Town" (track 8) |
| 1 | $48 | Coneria Castle 1F and 2F, Elfland Castle, Northwest Castle (Astos), Castle of Ordeals 1F-3F | "Cornelia Castle" (4) |
| 2 | $49 | Earth Cave B1-B5, Gurgu Volcano B1-B5, Titan's Tunnel | "Gurgu Volcano" (15). FAN: "'Mt. Gulg' is the background theme for its eponymous location, as well as the Giant's Cave and the Cavern of Earth." VERIFIED |
| 3 | $4A | Ice Cave B1-B3, Cardia, Bahamut's cave B1-B2, Waterfall, Dwarf Cave, Matoya's Cave, Sarda's Cave | "Matoya's Cave" (7). FAN: "used as the background theme for its eponymous location and various caverns of the game, including Mount Duergar, the Sage's Cave, the Cavern of Ice, the Dragon Caves, and the Waterfall Cavern." VERIFIED |
| 4 | $4B | Marsh Cave B1-B3, Mirage Tower 1F-3F | "Dungeon" (12). By elimination (the only remaining dungeon track); FFR names the slot "MarshCave". SINGLE-SOURCE / inferred |
| 5 | $4C | Temple of Fiends (present), Sea Shrine B1-B5 | "Temple of Chaos" / PR "Chaos Shrine" (6). FAN: "'Chaos Shrine' is the background theme for the first dungeon, the Chaos Shrine, and the Sunken Shrine." VERIFIED |
| 6 | $4D | Sky Castle (Floating Castle) 1F-5F | "Floating Castle" (16). SINGLE-SOURCE (FFR slot "SkyPalace") |
| 7 | $4E | Temple of Fiends revisited (all 8 maps incl. Chaos) | the OST's "Undersea Shrine"/"Sunken Shrine" (11). FAN: "'Sunken Shrine' ... is the background theme of the final dungeon, the Chaos Shrine of the Past, and unlike what its name might imply, it has no relation whatsoever to the aforementioned Sunken Shrine area." VERIFIED |

So **the Sea Shrine shares the present-day Temple of Fiends track; the track named "Undersea/Sunken Shrine" is the Temple of Fiends Revisited track.** Earth Cave = Gurgu = Titan's Tunnel. Marsh Cave = Mirage Tower. Ice Cave, Waterfall, Dwarf Cave, Sarda, Cardia, Bahamut = Matoya's Cave.

Other tracks (track id = $41 + FFR `SongTracks` index; each cross-checked against a DIS comment where one exists):

| Id | Use | Title (WP) | Status |
|---|---|---|---|
| $41 | title screen / intro text ("crystal theme", DIS bank_09/0E) | "Prelude" (2) | VERIFIED |
| $42 | bridge scene / opening credits (DIS bank_0D "bridge scene music") | "Opening Theme" (3) | VERIFIED |
| $43 | ending (DIS "epilogue music") | "Ending Theme" (19) | VERIFIED |
| $44 | world map on foot and by canoe | "Main Theme" (5) | VERIFIED |
| $45 | ship | "Ship" (10) | VERIFIED |
| $46 | airship | "Airship" (14) | VERIFIED |
| $4F | every shop screen (DIS: "set the music track to $4F (shop music)"), the inn and clinic included, since they are shop types | "Shop" (9) | VERIFIED that inns are shop screens with this music |
| $50 | every battle, bosses and Chaos included (DIS `PrepBattleVarsAndEnterBattle: LDA #$50`): the NES has no separate boss track | "Battle Scene" (17) | VERIFIED |
| $51 | field menu (DIS "set music track $51 (menu music)") | "Menu Screen" (13) | VERIFIED |
| $52 | game over (DIS "Play the sad 'game over' music") | "Dead Music" (20) | VERIFIED |
| $53 | victory fanfare (DIS `PlayFanfareAndCheer`) | "Victory" (18) | VERIFIED |
| $54 | key item fanfare (DIS "special item fanfare") | (jingle) | VERIFIED |
| $55 | crystal theme again, at the party-creation screen (DIS bank_0E) | "Prelude" | VERIFIED |
| $56 | "you saved your game" jingle (DIS bank_0E after the SRAM write; inn, Tent/Cabin/House saves) | "Save Music" (21) | VERIFIED |
| $57 | small HP-recovery jingle in the menu (DIS) | (jingle) | VERIFIED |

---

## 10. Chest locations (NES)

Primary: FFR `ItemLocations.cs` (vanilla chest contents by ROM address) with floors from FFR `Teleporters.cs` (each logical location mapped to a MapIndex floor). Secondary: RPGC maps/treasure.shtml. VERIFIED = both agree (RPGC's own floor labels are odd, e.g. Sea Shrine "level 2-A / B1-B", so the floor comes from FFR).

| Item | Location (floor) | Status |
|---|---|---|
| **Ribbon** (3 on NES) | (a) Waterfall Cave (single floor, with the Wizard Staff and the Defense); (b) Sea Shrine **B4**, the lower area on the way to Kraken, the chest group with the Power Gauntlet and a Light Axe; (c) Sky Castle **2F** (with the White Shirt, Black Shirt, Opal Shield, Opal Gauntlet and Adamant) | VERIFIED (FFR Waterfall2, SeaShrine1 @ SeaShrine8 = MapIndex SeaShrineB4, SkyPalace13 @ SkyPalace2 = 2F; RPGC lists Ribbons in Sea Shrine, Waterfall, Sky Castle). FAN says the Sea Shrine one is "on the second floor" (counting from the entrance, not by B-number) |
| Flame Armor | Gurgu Volcano **B5** (Kary's floor) | VERIFIED (FFR VolcanoMajor @ GurguVolcanoKary = B5; RPGC "B5, room to the left of your stairs") |
| Flame Shield | Gurgu Volcano **B4**, the second B4 area (the big chest room before B5) | SINGLE-SOURCE (FFR Volcano31 @ GurguVolcano6 = B4). RPGC omits it and puts a Flame Sword in that room instead; FFR (ROM) has an Ice Sword there and no Flame Sword in Gurgu |
| Ice Armor | Ice Cave **B3**, the room guarded by Frost Dragons | VERIFIED (FFR IceCave16 @ IceCave5 = IceCaveB3 in-room; RPGC "B3-B, guarded by Frost Dragons") |
| Ice Shield | Ice Cave **B1**, the back area reached from below | VERIFIED (FFR IceCave5 @ IceCaveBackExit = B1; RPGC "B1 ... accessed by a stair from B3-B") |
| ProCape (2) | Sky Castle **3F**; Temple of Fiends Revisited, the **Fire (Kary) floor** | VERIFIED (FFR SkyPalace25 @ 3F, ToFRevisited5 @ TempleOfFiendsFire; RPGC "level 3, right" and "Kary's level") |
| Heal Helmet (2) | Mirage Tower **1F**; Sky Castle **1F** | VERIFIED (FFR MirageTower6, SkyPalace8; RPGC "Floor 1", "level 1, go right") |
| Were Sword | Temple of Fiends (present), a locked room on the entry floor (Mystic Key) | VERIFIED (FFR ToFTopRight1 @ TempleOfFiends1Room2; RPGC "Locked room on entry level") |
| Rune Sword | Temple of Fiends (present), a locked room on the entry floor | VERIFIED (FFR ToFBottomRight @ Room4; RPGC) |
| Dragon Sword | Dwarf Cave, the big locked room | VERIFIED (FFR DwarfCave6 @ DwarfCaveRoom3; RPGC) |
| Giant Sword | Gurgu Volcano **B2** | VERIFIED (FFR Volcano15 @ GurguVolcano2 = B2; RPGC "B2") |
| Bane Sword | Sky Castle **1F** | VERIFIED (FFR SkyPalace10; RPGC "level 1, go down") |
| Katana (2) | Sky Castle **3F**; Temple of Fiends Revisited **Fire floor** | VERIFIED (FFR SkyPalace24, ToFRevisited3; RPGC) |
| Light Axe (2) | Sea Shrine **B2** (with the Opal Armor, the Mage Staff and 12350 G); Sea Shrine **B4** (with the Ribbon) | VERIFIED (FFR SeaShrine15 @ SeaShrine2 = SeaShrineB2, SeaShrine10 @ SeaShrine8 = B4; RPGC lists two) |
| Heal Staff | Castle of Ordeals **3F** (top) | VERIFIED (FFR Ordeals8 @ CastleOrdealsTop; RPGC "level 3") |
| Mage Staff | Sea Shrine **B2** | VERIFIED (FFR SeaShrine18 @ SeaShrine2 = B2; RPGC "level 2-A") |

---

## 11. Caribe (NES "CARIBE", PR "Piranha", PR bestiary #51)

| Stat | Value |
|---|---|
| HP | 92 |
| Attack | 22 |
| Accuracy | 23, hits 1 |
| Critical | 1 |
| Defense | 0 |
| Evasion | 72 |
| Magic defense | 68 |
| Morale | 138 |
| EXP / Gold | 240 / 20 |
| Family (type) | **none** (the Aquatic list omits it: SAHAG, R.SAHAG, WzSAHAG, GrSHARK, BigEYE, SeaSNAKE, LOBSTER, SeaTROLL, NAGA, WIZARD, KRAKEN x2) |
| Weak | Lightning |
| Resists | Fire, Earth |
| Status attack | none; no magic, no skills |

VERIFIED: MECH "088 CARIBE (Piranha)" and FAN Piranha "Common stats" (HP 92, Defense 0, Evasion 72, Magic Defense 68, Attack 22, Accuracy 23, Hit# 1, Crit 1, EXP 240, Gil 20; Fire resist, Lightning weak, Earth resist). FAN's Agility 36 / Intellect 10 / Luck 2 are remake-only stats. For comparison, R.CARIBE (#52): HP 172, ATK 37, ACC 43, DEF 20, EVA 72, MD 83, EXP 546, Gold 46, no weakness or resistance (MECH).

Where (MECH formation and domain tables; FAN "found in the rivers around the world, once the player's party obtain the canoe"): **river (canoe) encounters only**.
- Formation 25b "1 Ocho, 0-2 Caribes": the Southern Rivers overlay. (25a "1-3 Ochos" has no Caribe; it is the land table of world domains [2,1] and [3,2].)
- Formation 65a "0-2 Caribes, 0-2 Gators, 1 Ochu": the Northern Rivers overlay. 65b "2-4 Caribes, 0-2 Gators": the Southern Rivers overlay.
- River encounters are two overlays (north half / south half of the map), not per-domain (MECH: "Oceans and Rivers (North and South) each form an overlay. The data for these overlays is stored in Coneria (Northern Rivers), Pravoka (Southern Rivers), and Elfland (Oceans)").
- Surprise rates: formation 65 = 30, formation 25 = 33 (MECH).
- FAN notes most Piranha formations were dummied in later releases ("rivers on the southern continents no longer having a unique encounter set").

---

## 12. Who confuses the party on the NES?

**Nobody (VERIFIED, MECH + DIS).**
- MECH Confuse: "Inflicted By - Spells: CONF; Skills: None; Status Attack: None ... PCs cannot be confused."
- MECH "Enemy Spell Chart" (every enemy spell and its casters): no enemy has CONF.
- MECH "Enemy Skill Chart": no skill inflicts confusion. Mindflayer's (SORCERER) TRANCE is **paralysis** (MECH skill data `52 TRANCE Paralyze`); its touch is instant Death (SATK: Death).
- DIS: the only code that reads the confusion bit is the enemy-turn routine, so even a forced confusion bit on a hero would do nothing.
- Status-element (01) enemy attacks are blind, sleep, paralysis and silence only.

---

## 13. Weapon "strong vs" families (NES data)

From MECH's weapon chart (Type column), cross-checked with RPGC where it states one:

| Weapon | Family bonus vs | Element | Battle spell | Status |
|---|---|---|---|---|
| Were Sword | Were | none | none | VERIFIED (MECH "Were"; RPGC "Effective against WERE monsters") |
| Rune Sword | Magical **and** Mage (MECH "X/M") | none | none | VERIFIED as a family weapon (RPGC "Effective against MAGIC users"); the exact X/M pair is SINGLE-SOURCE (MECH) |
| Dragon Sword | Dragon | none | none | VERIFIED (MECH; RPGC) |
| Giant Sword | Giant | none | none | VERIFIED (MECH; RPGC) |
| Light Axe | Undead | none | HRM2 | SINGLE-SOURCE for the Undead bonus (MECH; RPGC lists only the HRM2 cast) |
| Bane Sword | none | none | BANE | VERIFIED (MECH; RPGC lists no bonus) |
| Katana | none (crit 30) | none | none | VERIFIED (MECH; RPGC) |
| Heal Staff | none | none | HEAL | VERIFIED (MECH; RPGC) |
| Mage Staff | none | none | FIR2 | VERIFIED (MECH; RPGC) |
| For reference | Flame Sword: Fire element plus Undead and Regenerative families ("F/U/R"); Ice Sword: Ice element; Sun Sword: Undead; Coral Sword: Aquatic; Xcalber: all elements and families | | | SINGLE-SOURCE (MECH) |

**Important (VERIFIED, DIS + MECH):** on the NES **none of these family or element bonuses take effect**. DIS `bank_0C.asm` ~3998: `LDY #btlch_category ; BUGGED - this is pulling a player's category (always 0). It should be pulling the category of the weapon they're using.` MECH bug list: "Weapon category/element attack values are never loaded." MECH Enemy Types: "Weapon Damage/Accuracy Bonuses (bugged and does not work)". The intended bonus (MECH ELEMENTS): "attacking a ZOMBIE with the Flame Sword (should) give you +4 Attack and increase Chance to Hit by 40."
Remakes: MECH FAQ says Origins fixes this ("Weapon Elemental/Type attributes are fixed, and the Runeblade is effective against more enemies than any other weapon except Excalibur - including Lich, Marilith, and Tiamat"). PR/GBA per-weapon family data: **UNVERIFIABLE** here.

---

## Open items (not found)

- PR/GBA behaviour for statuses after battle, ambush odds, and the ProCape's remake special: UNVERIFIABLE (fandom item pages were not archived; live fandom is blocked).
- The "Dungeon" (Marsh Cave / Mirage Tower) and "Floating Castle" title-to-tileset pairings are inferred from the ROM grouping, the FFR slot names and the remaining OST titles; no page states them directly.

---

## 14. Enemy physical status attacks ("touches")

All VERIFIED: DIS `bank_0C.asm`, `DoPhysicalAttack` hit loop (lines ~4527-4587), `PrintPlayerAilmentMessageFromAttack` (~4692-4755) and the enemy-attacker setup (~4125-4160), plus MECH "Status Attacks [SFRM]".

- **Who:** only enemies attacking heroes. DIS: `LDA $6887 / BEQ @NextHitIteration ; we're done if player is attacking`. The ailment byte is the enemy's status attack (`btl_attacker_attackailment`, ROM SATK, line ~4159).
- **When: per hit, inside the hit loop.** It runs after each swing's damage roll, on hits and (bug) on later misses. DIS: `LDA battle_hitsconnected / BEQ @NextHitIteration ; we're done if no hits connected yet ; This is BUGGED! ... once an enemy connects with one of their hits, each swing afterwards will have a chance to inflict an ailment, even if they miss!` MECH: "This is calculated separately for each hit. NOTE: This is bugged on the NES so that (most) misses following a successful hit get a chance to inflict the status as well. Misses because of rolling a 200 do not" (anomie's pattern `M M H* M* M* X M* H* X`, should be `M M H* M M X M H* X`). Misses before the first connecting hit never roll.
- **Chance:**
  ```
  chance = 100
  if (hero.elemResist AND attacker_element) != 0: chance = 0
  chance = max(0, chance - hero.magicDefense)
  if chance == 0: chance = 1          ; DIS "minimum ailment chance of 1"
  r = random[0, 200]
  if r == 200: no ailment
  elif r <= chance: apply
  ```
  DIS: `LDA #100 / STA math_ailmentchance ; base chance of connecting ailment = 100`, `if defender resists attacker's element ... chance ... is zero (later will be changed to 1)`, `subtract defender's magdef`, `INC math_ailmentchance ; minimum ailment chance of 1`, `random value between [0,200]`, `CMP #200 / BEQ ... (no ailment)`. MECH: "Base Chance = 100 -- If the Target is resistant to an enemy's Weakness*, Base Chance = 0 ... Chance to Inflict = BC - MD. Select a random number from 0...200. If the number is equal to or less than the Chance to Inflict, the status is applied." So a resisted touch (or high magic defence) still lands on r = 0 or 1: about 2/201.
- **Element used: the enemy's weakness byte (bug).** DIS ~4137: `LDY #ENROMSTAT_ELEMWEAK ; uses enemy's elemental WEAKNESS (from ROM) as their attack element. BUGGED ? ... leads to things like FrWolves attacking with fire.` MECH: "*This is a bug. It should use the Enemy's Attack Element instead of its weakness. I believe this is fixed in Origins." and in Enemy Data notes "Status Attack Element is not used. Instead, the enemy's weakness is used in its place." Consequence: an enemy with no weakness has element 0, so even the Ribbon cannot lower its touch (only magic defence does). The same byte is also the physical attack's element for the damage/hit bonus check (DIS ~4338).
- **Effect timing (immediate):** the bits are ORed into the hero's ailments at once (`ORA btl_attacker_attackailment / STA btl_defender_ailments`).
  - Sleep, paralysis (stun) and stone also **cancel the hero's queued command this round** (`@RemoveDefenderAction`: command set to "do nothing").
  - **Death touch:** HP set to 0, "Slain", the command cancelled, the damage display skipped and the attack ends there (the routine double-returns: "Drop the return address ... This will prevent attack damage from being drawn").
  - **Stone:** "Stopped" message (BTLMSG_STOPPED). The hero is out from that moment; MECH: petrified heroes "cannot do anything, receive damage or healing".
  - Poison, dark and mute: message only (poison then ticks 2 HP at each round end, MECH "receives 2HP of damage at the end of every round").
  - Only ailments the hero does not have yet produce messages (`EOR #$FF / AND attackailment`).
- **Multi-status message bug:** MECH bug list, "Spells causing multiple status ailments will claim 'Ineffective' if the target has any of the ailments (all will still be applied though)" (spells; touches print per ailment as above).

## 15. Poison outside battle

VERIFIED (DIS `bank_0F.asm` `MapPoisonDamage` [$C7FB] and its two callers; MECH STATUSES):
- **-1 HP per completed step** to each poisoned member. DIS: "damage is only dealt once the move is completed (so only once per step)". Plays the "you're poisoned" sound.
- **Never below 1 HP.** DIS: `CMP #2 ; see if >= 2 (don't take away their last HP) / BCC @DmgSkip`. MECH: "Poison will not reduce a character's HP below 1 outside of battle".
- **Where:** on **every standard map** (towns, castles, dungeons) via `StandardMapMovement: ... JSR MapPoisonDamage ; do poison damage`, and on the **world map only on foot**: `OverworldMovement: LDA vehicle / CMP #$01 ; are they on foot? / BNE : ; if not, just exit / JMP MapPoisonDamage`. So no poison damage while in the canoe, ship or airship. MECH's wording ("each step in the world map") is incomplete; the code is authoritative.
- Separate from poison: lava and frost damage tiles also take 1 HP per step, never below 1, and they hit petrified members too (MECH "Damage Tiles"; DIS `TP_SPEC_DAMAGE` right after the poison call).

## 16. NES list prices

Buy prices from the MECH weapon/armor charts. RPGC's parenthesised values are sell prices, exactly half of every one below, so all rows are VERIFIED. None of these are sold in a shop on the NES; the price is the ROM value that sets the sell price (half).

| Item | Price (G) | Item | Price (G) |
|---|---|---|---|
| Were Sword | 6000 | Flame Armor | 30000 |
| Rune Sword | 5000 | Ice Armor | 30000 |
| Dragon Sword | 8000 | Flame Shield | 10000 |
| Giant Sword | 8000 | Ice Shield | 10000 |
| Bane Sword | 60000 | ProCape | 20000 |
| Katana | 60000 | Heal Helmet | 20000 |
| Light Axe | 10000 | Ribbon | 2 |
| Heal Staff | 25000 | | |
| Mage Staff | 25000 | | |
