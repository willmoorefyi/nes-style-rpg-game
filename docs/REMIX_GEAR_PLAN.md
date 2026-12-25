# Remix gear plan: weapon families, who equips them, and the weapon list (pass RG)

Status: sections 1 to 4 are the user's rulings of 2026-12-20 (locked). Section 5 (the weapon list) is a proposal the user has marked up once. Section 6 is armour: its rulings (6.1 to 6.3) are locked and its piece list (6.4) is a proposal. This pass changes no code, data or test. It replaces the family table of `docs/REMIX_MODE_PLAN.md` 8.2.

Scope: the classic quest only. No "extended quest" items.

## 1. Decisions (user, 2026-12-20)

| # | Decision |
|---|----------|
| D-RG1 | Each class line has one **primary** family (its look and attack motion, with an upgrade at every stage) and up to two **secondary** families. |
| D-RG2 | 23 weapon families. Dropped: tool, tome, instrument, fan, flask, harpoon. |
| D-RG3 | Spear and polearm are separate. Spear is the short one-hand stabbing weapon (pilum, javelin, trident) and goes with a shield. Polearm is the long two-hand weapon (pike, halberd, naginata). The diver's harpoon is not a family: its spear-family piece is the Trident (5.2). |
| D-RG4 | Depth. Deep (sword, staff, knife): 7 or 8 items, the 18 swords kept. Full: 5 items. Special: 2 or 3 items. |
| D-RG5 | Flail is a full family, though no line has it as a primary yet (more classes will use it later). |
| D-RG6 | Special families grant an ability beyond a regular weapon's. Nunchaku: early game, monk and master only. Kusarigama, scythe, pistol and orb: late game, promoted classes only. |
| D-RG7 | Orbs appear from the class-change stage onward (late towns and late dungeons). Their lines start on knives and staves. |
| D-RG8 | The bard line fights with a rapier. Instruments are accessories worn in the shield slot by the bard and virtuoso only; they strengthen songs. They need card pictures and no weapon sprite (they belong to the armour plan, section 6). |
| D-RG9 | The apothecary line's primary is the staff. Its item use is part of its ability, not a weapon family. |
| D-RG10 | The barbarian line holds any weapon in one hand, two-handed weapons included, so he can wield two two-handers (user, 2026-12-20). A weapon outside his axe and hammer sweet spot carries a performance penalty that differs by family; the second weapon carries a penalty of its own; the two stack, so an off-family weapon in the off hand is penalised twice. The numbers are balanced later, in the Remix engine plan. Every weapon sprite, the special families included, therefore needs a sensible butt-end hold. Ruled (user, 2026-12-20): in his hands a special weapon grants no ability and a bow, crossbow or musket fires no shot and takes no ammunition (he clubs with them). |
| D-RG11 | Classic pairs take new families: mace for the warrior line; chakram for the thief line, kusarigama and katana for the ninja; orb for the black wizard. |

## 2. Who equips what

| # | Line | Primary | Secondary | Promoted only |
|---|------|---------|-----------|---------------|
| 1 | Warrior / Knight | sword | great sword, mace, rapier | |
| 2 | Thief / Ninja | knife | chakram | kusarigama, katana |
| 3 | Monk / Master | claw (or unarmed) | nunchaku, staff | |
| 4 | White mage / White wizard | staff | mace | |
| 5 | Black mage / Black wizard | staff | knife | orb |
| 6 | Red mage / Red wizard | sword | rapier, staff | |
| 7 | Barbarian / Berserker | axe, hammer | any family, at a penalty (D-RG10) | |
| 8 | Landsknecht / Dragoon | polearm | spear, great sword | |
| 9 | Dark fighter / Death knight | great sword | sword | scythe |
| 10 | Legionnaire / Centurion | sword | spear | |
| 11 | Shieldmaiden / Valkyrie | spear | sword, axe | |
| 12 | Diver / Abyssal knight | spear | knife | |
| 13 | Hunter / Ranger | bow | crossbow, knife | |
| 14 | Ronin / Samurai | katana | bow, polearm | |
| 15 | Arquebusier / Rifleman | musket | knife | pistol |
| 16 | Fencer / Duelist | rapier | knife | pistol |
| 17 | Aeronaut / Sky captain | chakram | sword | pistol |
| 18 | Beastmaster / Summoner | whip | staff | |
| 19 | Tinker / Machinist | hammer | crossbow | |
| 20 | Witch hunter / Inquisitor | crossbow | flail, mace | |
| 21 | Dancer / Blade dancer | chakram | | sword |
| 22 | Cleric / Paladin | mace | flail, hammer, staff | sword |
| 23 | Clockmaker / Chronomancer | hammer | staff | orb |
| 24 | Shaman / Druid | staff | | scythe |
| 25 | Warlock / Necromancer | knife | staff | scythe, orb |
| 26 | Gravity adept / Void walker | staff | knife | pistol, orb |
| 27 | Rune knight / Mystic warrior | sword | great sword | |
| 28 | Scholar / Sage | staff | knife | orb |
| 29 | Bard / Virtuoso | rapier | knife | (instrument in the shield slot) |
| 30 | Apothecary / Plague doctor | staff | knife | |
| 31 | Automaton / Android | claw | hammer | |
| 32 | Jester / Harlequin | none (unarmed) | | |

## 3. Families

| Depth | Family | Primary of | Other users | Sprite today |
|-------|--------|-----------|-------------|--------------|
| Deep | sword | warrior, red mage, legionnaire, rune knight | dark fighter, shieldmaiden, aeronaut, blade dancer, paladin | yes |
| Deep | staff | white mage, black mage, shaman, gravity adept, scholar, apothecary | monk, red mage, beastmaster, clockmaker, warlock, cleric | yes |
| Deep | knife | thief, warlock | black mage, diver, hunter, arquebusier, fencer, gravity adept, scholar, bard, apothecary | yes |
| Full | great sword | dark fighter | warrior, landsknecht, rune knight | yes |
| Full | katana | ronin | ninja | yes |
| Full | rapier | fencer, bard | red mage, warrior | yes |
| Full | axe | barbarian | shieldmaiden | yes |
| Full | hammer | barbarian, tinker, clockmaker | cleric, automaton | yes |
| Full | claw | monk, automaton | | yes |
| Full | spear | shieldmaiden, diver | legionnaire, landsknecht | no |
| Full | polearm | landsknecht | ronin | no |
| Full | bow | hunter | ronin | no (needs a second, bent sprite) |
| Full | crossbow | witch hunter | hunter, tinker | no |
| Full | musket | arquebusier | | no |
| Full | whip | beastmaster | | no (five swing frames, handle and head) |
| Full | mace | cleric | warrior, white mage, witch hunter | no |
| Full | chakram | dancer, aeronaut | thief | no |
| Full | flail | none yet (D-RG5) | witch hunter, cleric | no (five swing frames, handle and head) |
| Special | nunchaku | | monk, master (early game) | yes |
| Special | kusarigama | | ninja | no (five swing frames, handle and head) |
| Special | scythe | | death knight, druid, necromancer | no |
| Special | pistol | | rifleman, duelist, sky captain, void walker | no |
| Special | orb | | black wizard, chronomancer, necromancer, void walker, sage | no |

Thirteen families still need a battle sprite.

Hands. Two hands: great sword, polearm, bow, crossbow, musket, kusarigama, scythe. One hand: every other family (staff, katana and whip included).

Ranged (the `ranged` tag of D-RX42, full damage from the rear row): bow, crossbow, musket, pistol, chakram, and whip (its "reach").

Off-hand rule. A hero may put an item in the shield slot when (a) its line may use that off-hand line (6.3) and (b) the weapon held is one-handed. So a hunter holding a knife may not use a quiver, and a ronin holding a katana has an empty off hand. Ammunition is the exception to (b), and each kind goes with one family only: a quiver with a bow, a bolt case with a crossbow, a powder horn with a musket (never a pistol). Off-hand weapons are drawn in battle for two lines only: the barbarian line's second weapon and the blade dancer's second sword. The blade dancer may still hold a chakram, with a fan or nothing in the off hand.

**Pass RP3 (2026-12-21)** changed the G7 and G8 weapon numbers into profiles, added the Labrys and nine armour pieces and retuned the armlets: `docs/REMIX_PLACEMENT_PLAN.md` section 13 holds the current numbers; the tables here show the first design.

## 4. Stages

A weapon's stage says when the party can first get it. Shop, chest and drop placement: pass RP, `docs/REMIX_PLACEMENT_PLAN.md` (where these stages are written G1 to G8).

| Stage | Where | Classic attack range (swords) |
|-------|-------|-------------------------------|
| S1 | Cornelia | 5 to 12 |
| S2 | Pravoka | 10 to 16 |
| S3 | Elfheim, the Marsh Cave | 13 to 20 |
| S4 | Melmond, the Earth Cave | 15 to 23 |
| S5 | Crescent Lake, the Volcano, the Ice Cavern | 23 to 29 |
| S6 | The Ordeal and the class change | 26 to 30 |
| S7 | Gaia, Onrac, the Sea Shrine, the Waterfall, Lufenia, the Mirage Tower | 28 to 33 |
| S8 | The Sky Castle, the Temple of Fiends | 33 to 56 |

A full family has one item at about S1 or S2, S3 or S4, S5, S6 or S7, and S8. Promoted-only families begin at S6.

## 5. Proposed weapons per family (proposal, not yet ruled)

Attack values are starting values for simulation. "exists" marks an item already in `items.yaml`; its classic stats stay and a Remix overlay may retune it. Totals: 123 weapons, 43 existing and 80 new.

### 5.1 Deep families

**Sword** (baseline: even attack, hit and crit). The 18 existing swords and one new item, the **Bronze Sword** (S1, attack 7; user, 2026-12-20): a plain slashing sword, stocked at Remix Cornelia (`assets/data/remix/shops.yaml`) and kept below the Rapier (attack 9), which stays the strongest sword-like weapon there. The warrior line can hold the Rapier too (he has the thrust keys). Shop swords by stage: Bronze Sword S1, Scimitar S2 (Pravoka, as in Classic), Short Sword S2, Sabre S3, Mythril Sword S3 (Elfheim, dear) and S5, Falchion and Long Sword S4. The 12 chest swords (Iron Sword, Were, Rune, Dragon, Coral, Flame Sword, Ice Brand, Sun Blade, Vorpal, Defender, Bane Sword, Excalibur) keep their classic chests.

Starting weapons. Every base class has a weapon at S1: its primary's S1 item, except the automaton (unarmed or a Hammer until the Iron Knuckles at S2) and the barbarian (a Hammer until the Hand Axe at S2). Remix Cornelia stocks every S1 item.

**Knife** (low attack, high hit, fast). 7 items, 3 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Small Knife (exists) | 5 | |
| S3 | Large Dagger (exists) | 7 | |
| S4 | Main Gauche | 12 | Evasion up |
| S5 | Mythril Knife (exists) | 10 | |
| S6 | Rune Knife (exists) | 18 | Bonus against magical enemies |
| S7 | Orichalcum | 24 | |
| S8 | Assassin's Dagger | 28 | High crit |

**Staff** (low attack; the caster's weapon, many cast a spell when used). 8 items, 2 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Staff (exists) | 6 | |
| S3 | Iron Staff (exists) | 14 | |
| S4 | Power Staff (exists) | 12 | High crit |
| S5 | Rowan Staff | 17 | |
| S6 | Wizard Staff (exists) | 15 | Casts Confuse |
| S7 | Heal Staff (exists) | 6 | Casts Heal |
| S7 | Mage Staff (exists) | 12 | Casts Fire 2 |
| S8 | Judgement Staff | 22 | Casts a high black spell |

### 5.2 Full families (5 items each)

**Great sword** (two hands, no shield; high attack, lower hit). 4 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Claymore | 13 | |
| S4 | Zweihander | 24 | |
| S5 | Giant Sword (exists) | 27 | Bonus against giants; a giant's own blade, retuned in Remix (classic: 21). Its chest is in the Volcano, where the gigas begin (proposal) |
| S7 | Flamberge | 33 | Fire |
| S8 | Ragnarok | 44 | |

**Katana** (high crit). 3 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Kodachi | 10 | |
| S3 | Uchigatana | 17 | |
| S5 | Ashura | 25 | |
| S7 | Katana (exists) | 33 | |
| S8 | Masamune (exists) | 56 | The final weapon of the ronin line and the ninja only in Remix (user, 2026-12-20; classic: everyone) |

**Rapier** (high hit and crit, lower attack). 4 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Rapier (exists) | 9 | |
| S3 | Epee | 14 | |
| S5 | Mythril Rapier | 20 | |
| S7 | Estoc | 26 | Ignores part of the target's defence |
| S8 | Joyeuse | 32 | Very high crit |

**Axe** (high attack, low hit). 1 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S2 | Hand Axe (exists) | 16 | |
| S4 | Great Axe (exists) | 22 | |
| S5 | Silver Axe (exists) | 25 | |
| S7 | Light Axe (exists) | 28 | Casts Harm 2 |
| S7 (was S8 until pass RP3) | Ogrekiller | 68 | Bonus against giants |
| S8 | Labrys (pass RP3) | 85 | A crushing blow |

**Hammer** (blunt, steady; the tinker's and clockmaker's are wrench- and mallet-styled). 2 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Hammer (exists) | 9 | |
| S4 | War Hammer | 16 | |
| S5 | Mythril Hammer (exists) | 12 | |
| S7 | Thor Hammer (exists) | 18 | Casts Lightning 2 |
| S8 | Titan's Maul | 30 | |

**Claw** (worn on the fist; adds an element or status to unarmed blows). 3 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S2 | Iron Knuckles | 8 | |
| S3 | Cat Claw (exists) | 13 | An early, weaker claw in Remix (classic: 22, Gaia) |
| S5 | Sabretooth Claw | 22 | High crit (name agreed, user 2026-12-20) |
| S7 | Dragon Claw (exists) | 30 | Bonus against dragons |
| S8 | Kaiser Knuckles | 36 | |

**Spear** (one hand, with a shield; good hit). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Javelin | 9 | |
| S3 | Pilum | 15 | |
| S5 | Mythril Spear | 23 | |
| S7 | Trident | 27 | Bonus against aquatic enemies |
| S8 | Gungnir | 38 | |

**Polearm** (two hands; high attack). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Pike | 12 | |
| S4 | Halberd | 22 | |
| S5 | Naginata | 27 | |
| S7 | Dragon Lance | 31 | Bonus against dragons |
| S8 | Holy Lance | 40 | Bonus against the undead |

**Bow** (ranged: full damage from the rear; two hands). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Short Bow | 8 | |
| S3 | Long Bow | 15 | |
| S5 | Mythril Bow | 22 | |
| S7 | Killer Bow | 26 | High crit |
| S8 | Artemis Bow | 36 | |

**Crossbow** (ranged; more attack and less crit than a bow). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Light Crossbow | 10 | |
| S4 | Arbalest | 19 | |
| S5 | Mythril Crossbow | 25 | |
| S7 | Witchbane | 27 | Bonus against magical enemies |
| S8 | Gastraphetes | 37 | |

**Musket** (ranged; highest attack, low hit). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Matchlock | 12 | |
| S3 | Arquebus | 19 | |
| S5 | Mythril Musket | 27 | |
| S7 | Blunderbuss | 30 | Low hit, high crit |
| S8 | Long Rifle | 42 | |

**Whip** (reach: full damage from the rear). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Leather Whip | 8 | |
| S3 | Chain Whip | 15 | |
| S5 | Thorn Whip | 22 | Poison touch |
| S7 | Fire Lash | 28 | Fire |
| S8 | Dragon Whisker | 35 | Bonus against dragons |

**Mace** (blunt; the holy lines' weapon). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Cudgel | 8 | |
| S3 | Iron Mace | 14 | |
| S5 | Mythril Mace | 21 | |
| S7 | Blessed Mace | 25 | Bonus against the undead |
| S8 | Seraph's Mace | 34 | Casts a white spell |

**Chakram** (thrown and returning: ranged, one hand). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S1 | Throwing Ring | 7 | |
| S3 | Steel Chakram | 14 | |
| S5 | Mythril Chakram | 21 | |
| S7 | Moonring | 26 | High crit |
| S8 | Rising Sun | 35 | Fire |

**Flail** (chain weapon; high attack and crit, low hit). 5 new.

| Stage | Item | Atk | Trait |
|-------|------|-----|-------|
| S2 | Threshing Flail | 14 | |
| S4 | Morning Star | 21 | |
| S5 | Mythril Flail | 26 | |
| S7 | Scorpion Tail | 29 | Poison touch |
| S8 | Skullbreaker | 39 | |

### 5.3 Special families

Open for the engine plan: whether a claw's attack adds to the unarmed formula or replaces it. Shadow Chain and the Gravity Pistol mention enemy rows, which `REMIX_MODE_PLAN.md` 4.10 defers; those two ideas hold only if enemy rows are built.

The abilities here are first ideas; their rules belong to the Remix engine plan. An ability may belong to a whole family, to a single item, or both: it is not one or the other (user, 2026-12-20). The user likes the per-item ideas for scythe and orb. The pistol's abilities, and the last pistol's name, are decided later.

**Nunchaku** (monk and master, S1 to S3). The 2 existing items (Wooden Nunchaku S1, Iron Nunchaku S3), no new item. Ability idea: a second, weaker hit on the same target.

| Family | Stage | Item | Atk | Ability idea |
|--------|-------|------|-----|--------------|
| Kusarigama (ninja) | S6 | Kusarigama | 26 | Bind: the hit pushes the target's gauge back |
| | S7 | Shadow Chain | 30 | Bind, and reaches the enemy's rear row |
| | S8 | Orochi | 38 | Bind, with a poison touch |
| Scythe (death knight, druid, necromancer) | S6 | Harvest Sickle | 24 | Reap: a kill restores some of the user's points |
| | S7 | Reaper's Scythe | 31 | Instant kill chance on a non-boss under 25 % HP |
| | S8 | Soul Scythe | 39 | Drains HP on each hit |
| Pistol (rifleman, duelist, sky captain, void walker) | S6 | Flintlock | 24 | Quick Shot: short recovery after the attack |
| | S7 | Duelling Pistol | 28 | First Shot: the user's gauge starts the battle full |
| | S8 | Gravity Pistol | 34 | Grounds fliers; damage ignores row |
| Orb (black wizard, chronomancer, necromancer, void walker, sage) | S6 | Crystal Orb | 8 | The user's ability or spell potency up |
| | S7 | Chrono Orb | 10 | The user's cast time down |
| | S8 | Palantir | 14 | The user's point or MP costs down |

### 5.4 Counts

| Depth | Families | Items | Existing | New |
|-------|----------|-------|----------|-----|
| Deep | 3 | 34 | 28 | 6 |
| Full | 15 | 75 | 13 | 62 |
| Special | 5 | 14 | 2 | 12 |
| Total | 23 | 123 | 43 | 80 |

Each new weapon needs a battle sprite and an item-card picture.

## 6. Armour and accessories

Rulings of 2026-12-20 (locked) in 6.1 to 6.3; the piece list in 6.4 is a proposal. Armour is not drawn on the heroes, so each piece needs an item-card picture only. The four slots stay: body, shield (off hand), helmet, hands.

### 6.1 Decisions (user, 2026-12-20)

| # | Decision |
|---|----------|
| D-RG12 | No armour line for a single class line (no diver's suit). A new line is shared by at least three class lines; off-hand accessories are the exception (D-RG14). |
| D-RG13 | Four new body lines: costume, longcoat, hide, garb. Vestments are robe pieces, not a line. |
| D-RG14 | The shield slot takes off-hand accessories: instrument (bard line), tome, kit, ammunition and fan (dancer line), beside shields and cloaks. |
| D-RG15 | Bows, crossbows and muskets are two-handed; the only thing their user's off-hand slot accepts is ammunition. |
| D-RG16 | The fan is an off-hand item that raises evasion. The blade dancer chooses two swords, or one sword and a fan. |
| D-RG17 | New helmet lines: hat, hood and mask, circlet. New hands lines: bracers and rings. |
| D-RG18 | Rings share the hands slot with gauntlets, gloves and bracers. There is no separate accessory slot. |
| D-RG19 | The barbarian line's second weapon takes the shield slot. Its hands slot accepts rings only. (This replaces "no hands slot" in `REMIX_MODE_PLAN.md` 8.2.) |
| D-RG20 | Depth: 4 or 5 pieces per new body line, about 3 per helmet, hands and off-hand line. |

Parked idea (user, 2026-12-20; not in any engine plan): a gauntlet-type weapon that accepts ring gemstones for extra buffs and crafting.

### 6.2 Lines

| Slot | Line | Character | Status |
|------|------|-----------|--------|
| Body | plate | highest defence, heavy | exists |
| Body | mail | medium defence | exists |
| Body | leather | light | exists |
| Body | robe | casters; top pieces cast or resist | exists |
| Body | armlet | defence with no weight, anyone | exists |
| Body | costume (silks, sashes, motley) | very light, high evasion; some pieces strengthen dances and songs | new |
| Body | longcoat (dusters, greatcoats) | medium defence, light | new |
| Body | hide (furs, pelts) | HP or vitality instead of high defence; a resist from the beast | new |
| Body | garb (gi, shinobi wear, hakama) | evasion and speed, no weight | new |
| Off hand | shield | defence | exists |
| Off hand | cloak | evasion, magic defence | exists (ProCape) |
| Off hand | instrument | stronger songs | new |
| Off hand | tome | stronger spells or abilities, or a resist | new |
| Off hand | kit (tool roll, satchel) | stronger devices and remedies | new |
| Off hand | ammunition (quiver, bolt case, powder horn) | adds a trait to shots | new |
| Off hand | fan | evasion | new |
| Helmet | helm | defence | exists |
| Helmet | cap | anyone | exists |
| Helmet | hat | magic defence | new |
| Helmet | hood and mask | status resists | new |
| Helmet | circlet | a small stat bonus | new |
| Hands | gauntlet | defence | exists |
| Hands | gloves | anyone | exists |
| Hands | bracers | hit or crit instead of defence | new |
| Hands | ring | one resist or small effect each, anyone | exists (ProRing) |

### 6.3 Who wears what

Armlets, caps, gloves and rings are open to every line and are not repeated. "Off hand" applies when the weapon leaves a hand free (great swords, polearms, scythes and kusarigama do not).

| # | Line | Body | Off hand | Helmet | Hands |
|---|------|------|----------|--------|-------|
| 1 | Warrior / Knight | plate, mail | shield | helm | gauntlet |
| 2 | Thief / Ninja | leather; ninja adds garb | cloak | hood | bracers |
| 3 | Monk / Master | garb | | circlet | bracers |
| 4 | White mage / White wizard | robe | cloak, tome | hat, circlet | |
| 5 | Black mage / Black wizard | robe | cloak, tome | hat, circlet | |
| 6 | Red mage / Red wizard | mail, leather | shield (bucklers), cloak, tome | hat | gauntlet |
| 7 | Barbarian / Berserker | hide | second weapon | helm | rings only |
| 8 | Landsknecht / Dragoon | plate, mail | shield (with a spear) | helm | gauntlet |
| 9 | Dark fighter / Death knight | plate | shield (with a sword) | helm | gauntlet |
| 10 | Legionnaire / Centurion | plate | shield | helm | gauntlet |
| 11 | Shieldmaiden / Valkyrie | plate, mail | shield | helm | gauntlet |
| 12 | Diver / Abyssal knight | plate, mail | shield | helm | gauntlet |
| 13 | Hunter / Ranger | hide, leather | ammunition | hood | bracers |
| 14 | Ronin / Samurai | garb, mail | ammunition (with a bow) | helm | bracers |
| 15 | Arquebusier / Rifleman | longcoat, leather | ammunition; cloak with a pistol | hat | bracers |
| 16 | Fencer / Duelist | longcoat, leather | cloak, shield (bucklers) | hat | bracers |
| 17 | Aeronaut / Sky captain | longcoat, leather | cloak | hat | bracers |
| 18 | Beastmaster / Summoner | hide, leather | cloak | hood | bracers |
| 19 | Tinker / Machinist | longcoat, leather | kit; ammunition (with a crossbow) | hat | gauntlet |
| 20 | Witch hunter / Inquisitor | longcoat, mail | ammunition; cloak with a flail or mace | hat, hood | gauntlet |
| 21 | Dancer / Blade dancer | costume | fan; blade dancer: fan or a second sword | circlet | bracers |
| 22 | Cleric / Paladin | mail, robe; paladin adds plate | shield | helm, hood | gauntlet |
| 23 | Clockmaker / Chronomancer | longcoat, robe | kit | hat | |
| 24 | Shaman / Druid | hide, robe | cloak | hood | bracers |
| 25 | Warlock / Necromancer | robe | cloak, tome | hood | |
| 26 | Gravity adept / Void walker | robe | cloak, tome | hat | |
| 27 | Rune knight / Mystic warrior | plate, mail | shield | helm | gauntlet |
| 28 | Scholar / Sage | robe | tome | hat | |
| 29 | Bard / Virtuoso | costume, leather | instrument | hat, circlet | |
| 30 | Apothecary / Plague doctor | longcoat, robe | kit | hat, hood | |
| 31 | Automaton / Android | plate | | helm | gauntlet |
| 32 | Jester / Harlequin | costume | | hat | |

### 6.3a The 45 existing pieces by line

Stages follow the classic shops; chest pieces keep their classic chests. A piece that is knight-, ninja- or wizard-only in Classic is promoted-only for its line's wearers in Remix.

| Slot | Line | Pieces |
|------|------|--------|
| Body | anyone | Cloth (S1) |
| Body | plate | Iron Armor (S2), Mythril Armor (S4), Flame Armor, Ice Armor, Opal Armor, Diamond Armor, Dragon Armor (chests) |
| Body | mail | Chain Mail (S1), Mythril Mail (S5) |
| Body | leather | Leather Armor (S1), Wooden Armor (chest) |
| Body | robe | Robe (chest; Remix stocks it at Cornelia), White Robe, Black Robe (chests; white and black wizard only, as in Classic) |
| Body | armlet | Copper Bracelet (S3), Silver Armlet (S4), Gold Armlet (S7), Opal Armlet, Diamond Armlet (chests) |
| Off hand | shield | Wooden (S2), Iron (S3), Mythril (S5), Buckler (S5), Flame, Ice, Aegis, Diamond (chests) |
| Off hand | cloak | ProCape (chest) |
| Helmet | cap | Cap (S3) |
| Helmet | helm | Iron Helm (S3), Great Helm (S4), Mythril Helm (S5), Heal Helmet, Opal Helm, Diamond Helm (chests) |
| Helmet | anyone | Ribbon (chest): open to every line, as in Classic. It is not a circlet piece |
| Hands | gloves | Gloves (S2) |
| Hands | gauntlet | Copper (S4), Iron (S4), Silver (S5), Zeus, Power, Opal (chests) |
| Hands | ring | ProRing (S7) |

Rules. A line that wears plate also wears mail, so every plate line has Chain Mail at S1. Every line can wear Cloth at S1, and the robe lines the Robe. "Shield (bucklers)" in 6.3 means the one item Buckler.

### 6.4 Proposed new pieces (proposal, not yet ruled)

Defence values are starting values. 53 new pieces beside the 45 existing. Plate, mail, leather, robe, armlet, shield, helm, cap, gauntlet and gloves get no new piece; cloak and ring, which have one existing piece each, do.

Agreed by the user, 2026-12-20: ammunition is two items per ranged family, and the powder horn items carry no element (the rifleman's ability chooses elemental rounds); the existing body lines get no new piece, so leather stops early as in Classic; the monk, automaton and jester have no off-hand item; the robed lines and the bard have gloves and rings only; the diver and the automaton wear plate. The piece names, stages and values below are still a draft.

| Slot | Line | Stage | Piece | Def | Trait |
|------|------|-------|-------|-----|-------|
| Body | costume | S1 | Motley | 3 | |
| | | S3 | Silk Raiment | 8 | Evasion up |
| | | S5 | Troubadour's Doublet | 14 | Songs and dances stronger |
| | | S7 | Mirage Veil | 22 | Evasion up |
| | | S8 | Prism Raiment | 30 | Resists fire, ice and lightning |
| Body | longcoat | S1 | Oilskin Coat | 4 | |
| | | S3 | Duster | 10 | |
| | | S4 | Buff Coat | 15 | |
| | | S5 | Mythril-thread Greatcoat | 21 | |
| | | S7 | Admiral's Coat | 30 | |
| Body | hide | S1 | Wolf Pelt | 4 | HP up |
| | | S3 | Bear Hide | 10 | HP up |
| | | S5 | Gigas Hide | 20 | HP up, resists ice |
| | | S7 | Dragonhide | 30 | HP up, resists fire |
| Body | garb | S1 | Training Gi | 3 | |
| | | S4 | Shinobi Garb | 12 | Evasion up |
| | | S6 | Master's Gi | 20 | Speed up |
| | | S8 | Tempest Hakama | 30 | Evasion and speed up |
| Off hand | instrument | S1 | Mandolin | | Songs stronger (not a Lute: that is the classic key item) |
| | | S5 | Silver Harp | | Songs stronger, magic defence up |
| | | S7 | Siren's Lyre | | Songs stronger and last longer |
| Off hand | tome | S2 | Primer | | Potency up |
| | | S5 | Grimoire | | Potency up |
| | | S7 | Lufenian Codex | | Potency up, resists status |
| Off hand | kit | S2 | Tool Roll | | Devices and remedies stronger |
| | | S5 | Mythril Tools | | Devices and remedies stronger |
| | | S7 | Master's Kit | | Stronger, and shorter cooldowns |
| Off hand | ammunition | S3 | Barbed Arrows (quiver) | | Crit up |
| | | S5 | Flame Arrows (quiver) | | Fire |
| | | S4 | Silver Bolts (bolt case) | | Bonus against the undead |
| | | S7 | Witchfire Bolts (bolt case) | | Bonus against magical enemies |
| | | S3 | Fine Powder (powder horn) | | Hit up |
| | | S6 | Mythril Shot (powder horn) | | Attack up |
| Off hand | fan | S1 | Paper Fan | | Evasion up |
| | | S4 | Silk Fan | | Evasion up |
| | | S7 | War Fan | 4 | Evasion up |
| Off hand | cloak | S2 | Traveller's Cloak | 2 | |
| | | S3 | Elven Cloak | 4 | Evasion up |
| Helmet | hat | S1 | Pointed Hat | 1 | Magic defence up |
| | | S4 | Tricorne | 3 | Magic defence up |
| | | S7 | Sage's Hat | 6 | Magic defence up |
| Helmet | hood and mask | S2 | Leather Cowl | 2 | |
| | | S5 | Plague Mask | 4 | Resists poison |
| | | S6 | Shinobi Mask | 5 | Resists status |
| Helmet | circlet | S1 | Headband | 1 | |
| | | S5 | Silver Tiara | 4 | Intelligence up |
| | | S7 | Diadem | 6 | A stat up |
| Hands | bracers | S1 | Leather Bracers | 1 | |
| | | S4 | Archer's Bracers | 2 | Hit up |
| | | S5 | Mythril Bracers | 4 | Crit up |
| Hands | ring | S5 | Ember Ring | 4 | Resists fire |
| | | S5 | Rime Ring | 4 | Resists ice |
| | | S6 | Storm Ring | 4 | Resists lightning |

## 7. Changes this plan makes to `REMIX_MODE_PLAN.md` (to apply when that plan is next revised)

| Where | Change |
|-------|--------|
| 8.2 | Replaced by this plan (noted there). |
| D-RX36 (decision table) | "No shield or hands slot" becomes: the second weapon takes the shield slot and the hands slot accepts rings only (D-RG19). |
| 8.2, 10.5 | The cleric line keeps the Heal Staff and Mage Staff through staff as a secondary (user, 2026-12-20). |
| 14 (art asks) | The 22 sprites for instruments, books and tools are dropped: those are card pictures only now. The weapon sprite ask is the 13 families of section 3. |
| 17, question 1 | "About 19 weapons" becomes the 80 new weapons and 53 new armour pieces of this plan. |
| D-RX42 | The `ranged` families are listed in section 3. |
| 7, rows 12, 19, 29, 30 | The diver's Harpoon, the tinker's Tools and autocrossbow, the bard's songs and the apothecary's Mix stay abilities; none needs a weapon family. The kit, instrument and Trident are their gear. |

## 8. Open

1. Parked (user, 2026-12-20). Staff as a secondary for almost every line: which of the 19 lines without it gain it, and whether the casting staves (Wizard, Heal, Mage, Judgement) stay with the caster lines.
2. Closed: the barbarian's clubbing rule is ruled (D-RG10).
3. Closed: Remix Cornelia stocks the new Bronze Sword (5.1); the Scimitar stays at Pravoka.
4. The pistol's abilities and the last pistol's name.

## 9. Review

Momus, 2026-12-20: approve with fixes. Tables and counts verified against `items.yaml` (122 / 43 / 79 weapons, 53 new and 45 existing armour pieces, 13 families without a sprite; the Bronze Sword came after the review). The fixes are applied above: starting weapons and sword stages, the existing armour by line (6.3a), hands and the off-hand rule, the ammunition pairing, the barbarian's limits, the reworded "no new piece" rule, the Ribbon, the stage gaps in spear, mace and whip, and section 7.

## 10. Battle weapon sprites: the spear pilot (plan, 2026-12-20; Momus: approve with fixes, applied)

The 13 new families have card pictures only. The spear is the pilot because the engine already knows its motion: `weapon-motion.yaml` has `spear: thrust` (run in, `thrust_draw`, `thrust_lunge`, `thrust_recover`, the `stab` hit).

Who stabs with a spear: shieldmaiden / valkyrie and diver / abyssal knight (primary), landsknecht / dragoon and legionnaire / centurion (secondary), barbarian / berserker (any weapon). None of the ten shows a weapon today: `copyOf` hands a class only the per-class rows of `weapon-motion.yaml`, while the weapon overlay needs the class's own `<id>@hw` sheet (`CharacterAtlas.getBattleFrames`), and their user-drawn sheets have none. Only the twelve classic heroes carry `@hw` sheets, so the pilot is shown on the warrior and the knight (who have the thrust keys); each spear line needs its own weapon-ready sheet with the three thrust keys before it can show a spear (the hero-sprite work).

| Step | Work | Check |
|------|------|-------|
| P1 | Five battle shapes on a new sheet `w9`: Javelin, Pilum, Mythril Spear, Trident, Gungnir. `weapon_cut.py` `NAMES` gains the five labels first (`record` fails on an unknown label). Guide: `TF_GAME_REPO=<worktree> python3 -I hw/wlayout.py w9 staff "JAVELIN,PILUM,MYTHRIL SPEAR,TRIDENT,GUNGNIR" $TF_WIP_DIR/packs/hw-weapons/w9` (tools repo): the staff is the size reference, and its grip dot stays where it is, so a spear takes the staff's holds unchanged. Each shape follows its card picture (`rw1`). | `weapon_cut.py record w9 ...`, then `weapon_cut.py review $TF_WIP_DIR/review/hw-spear/shapes`, by eye at 4x on magenta |
| P2 | `gen/weapons.yaml`: the five rows, no `envelope` (there is no spear family shape; the Trident's wider head is free). No `stand_in.spear` row: the stand-in reads families from `items.yaml` only. `build_assets.py weapons_ai`; re-record the `weapons.files` sha1 pins of `hero_hw_frames.json` with a `why` line. | `weapon_cut.py check`; `tests/data/hwBatchD.test.ts` and `hwAtlas.test.ts` by hand (verify tier: `npm run play` does not run them) |
| P3 | Hold data, no render: `idleHold.holds` gains `- families: [spear]` with the staff's frames and `animations: [idle, kneel]` (upright, butt on the ground). The thrust needs no data: every sheet's `thrust_lunge` row is already level, in the lead hand. On every other frame the spear takes the sheet's recorded sword grip, as any family outside a rod group does. | the P5 page |
| P4 | Review tooling: `hero_hw_hold.load` and `items_family` also read `assets/data/remix/items.yaml` (a spear's family is otherwise unknown and it gets no hold); a review script on the model of `hero_hw_nunchaku_review.py` builds the GIFs through `HoldAtlas`. | its GIFs match the game's hold rules |
| P5 | Review page: idle, walk, thrust and kneel GIFs of the warrior and the knight with each of the five spears, on magenta, under `$TF_WIP_DIR/review/hw-spear/`. The user signs off before anything merges. | the user's eye |
| P6 | After P5, on the user's call: spear rod copies (D-HW42: one rod render per class per weapon type, never shared; P3 shares the sword grip, which that ruling forbids as a final state). Cost: `hero_hw_types.py` `TYPES` and `GROUPS` gain `spear` (`tests/data/hwAtlas.test.ts` pins the group names), four renders for the knight (`user_art/knight/hwc/rods/{s1,s2,walk,run}-rod-spear.png`, `rods.spear` rows in `hero_hw.yaml`), the warrior's first per-type copies, then `hero_hw_frames.py reimport <cls> --id --doc`. This is what gives a spear its own walk carry (point up); data alone cannot. | sprite lint, the sprite-reviewer agent |
| P7 | In-game view: needs the Remix items in the registry (`&weapon=` goes through `ItemRegistry`), so it waits for the Remix item loader. The spears stay out of `items.yaml` during the pilot (`lanceClass.test.ts` and `darkFighterClass.test.ts` assert no spear item exists). | |

Calls made here, to confirm at P5: the spear is thrust underhand at chest height (the existing thrust keys), not overhand; the barbarian's butt-end hold (D-RG10) is not part of the pilot; `spear` joins no existing rod group (that would change every rod sheet's hold hash).

After the pilot the same steps run per family. Families that reuse a drawn motion go first (polearm on heavy or thrust, mace on bludgeon, pistol and musket on gun, crossbow on bow); whip, flail, kusarigama, chakram, scythe and orb need new keys and come last.

Pilot result (2026-12-20). P1 to P5 are done and the user accepted the hold as it is ("good enough to be visually reasonable"): the spear keeps the sword grip and P6 (spear rod copies) is dropped unless a later review asks for it. Shapes: Gemini, first render. Page: `$TF_WIP_DIR/review/hw-spear/index.html` (`gen/hero_hw_family_review.py`).

## 11. The chakram pilot (2026-12-20)

The second pilot, a family with no drawn reference at all and a thief-line weapon (thief: secondary; dancer and aeronaut: primary). Shown on the thief and the ninja, the two classic sheets of that line.

| Step | Work | State |
|------|------|-------|
| C1 | Five shapes on sheet `w10` (Throwing Ring, Steel Chakram, Mythril Chakram, Moonring, Rising Sun). The guide has no reference shape to copy, so the tools repo's `hw/wlayout.py` takes `disc:14`: a plain ring 14 art px across with the grip dot on its right rim. A ring is held at the rim, and since it looks the same at every angle the sheet's recorded sword grip serves on every frame. | done (Gemini, first render) |
| C2 | `gen/weapons.yaml` rows, the atlas rebuilt and re-pinned as for the spear. | done |
| C3 | Family and motion: `chakram` joins `WEAPON_FAMILIES`; a new profile `throw` (`advance: false`, the slash timing) draws no keys of its own and plays the slash keys (`KEYS_FROM`, as `bludgeon` does), since the slash is a throwing arm. `families.chakram: throw`. Test: `tests/data/heroProfiles.test.ts`. | done |
| C4 | Review page `$TF_WIP_DIR/review/hw-chakram/index.html`: idle, walk, run, kneel and throw GIFs. The throw GIF mocks the flight: from the strike key the hand is empty and the ring spins out to the left and back. | done, for the user's eye |
| C5 | The flight in the game. A profile with `advance: false` plays the new `ranged` attack (`src/scenes/battle/rangedChoreography.ts`): the hero winds up and steps into the release at its place; a profile whose `projectile` is `weapon` (the throw) then flies the weapon itself, spinning, to the target (`weapon/ThrownWeapon.ts`; the hand shows no weapon meanwhile), the hit lands when it arrives, and it flies back to the hand on the return. The bow and the gun take the same style; their shot is section 12's streak. | done |
| C6 | Seeing it: `RemixGear` (`src/data/RemixGear.ts`) loads the draft records for previews only, so `?mute=1&scenario=ai_party_base&weapon=rising_sun` (or `javelin`) shows a Remix weapon on every weapon-ready hero. The drafts are not in `ItemRegistry`: no shop, chest or save can hold one. Records of a family the engine does not know yet are left out. Captures: `$TF_WIP_DIR/review/hw-chakram/game_throw.gif`, `review/hw-spear/game_thrust.gif`. | done |

## 12. The remaining families (2026-12-20)

The other eleven Remix families, 47 weapons, each on a motion the weapon-ready sheets already carry (no new hero keys). All shapes are Gemini renders, recorded as sheets `w11` to `w21`; the atlas holds 100 weapons.

| Family | Sheet | Motion (`weapon-motion.yaml`) | Stands |
|--------|-------|-------------------------------|--------|
| polearm (5) | `w11` | `heavy`, else `thrust` | like the staff and the spear, butt on the ground |
| bow (5) | `w12c` | `bow`, else `shoot` | |
| crossbow (5) | `w13` | `gun`, else `shoot` | |
| musket (5) | `w14b` (the slim redraw, 2026-12-24; `w14` retired) | `gun`, else `shoot` | |
| whip (5) | `w15` | `lash` (new: advances, plays the slash keys, effect `whip`) | |
| mace (5) | `w16` | `bludgeon` | |
| flail (5) | `w17` | `heavy`, else `bludgeon` | |
| kusarigama (3) | `w18` | `slash` | |
| scythe (3) | `w19` | `heavy`, else `bludgeon` | like the staff |
| pistol (3) | `w20` | `gun`, else `shoot` | |
| orb (3) | `w21` | `shoot` | |

Calls made (mine, for the user's eye):

- **`shoot`** (new profile, `advance: false`, plays the thrust keys: the arm goes out level) is the fallback of every family that fires something, for a class whose sheet has no `bow` or `gun` keys. `bow`, `gun` and `shoot` carry `projectile: shot`: a short white streak flies from the weapon to the target, one way, and the hit lands when it arrives (`weapon/ThrownWeapon.ts`, `SHOT_SIZE`). It is a placeholder until arrows, balls and bolts have art.
- **`lash`** is the slash with the whip effect; a whip that reaches from the line (no advance) is a later choice.
- **Sizes.** A sheet is drawn at one size per row; a shape row's `scale` brings the cut to its target length in hero px (mace 28, flail 31, whip and kusarigama 30, crossbow 36, pistol 18 to 22, the muskets and the Harvest Sickle by eye). The orbs and the bows are cut as drawn.
- **Bows.** The first two renders (`w12`, `w12b`) lost their strings in the cut (a 1 px string, and no grip dot on the redo); neither was committed. `w12c` draws a 2 px string and the dots, and is the recorded sheet.
- **The cutter** takes its sheet labels from the Remix records' names, so a new Remix weapon needs no `NAMES` row (`weapon_cut.py`).

Checked: `weapon_cut.py check` (the atlas rebuilds byte for byte), the pins of `hero_hw_frames.json` (`weapons.files`, with its reason), `tests/data/heroProfiles.test.ts` (every Remix family resolves to a profile on every weapon-ready class), and in the game with `&weapon=<id>`: one weapon of each family, captures in `$TF_WIP_DIR/review/hw-remix-families/`.

Not done here:

- The new Remix classes show no weapon until they have weapon-ready sheets (the hero sprite pass).
- Projectile art (arrow, ball, bolt) and a hit effect per projectile.
- The whip and the flail are the weakest of the set (the user, 2026-12-20): both need more work later (shape and motion).

## 13. The new weapons of the existing families (2026-12-20)

The 23 Remix weapons whose family already had shapes, on four Gemini sheets drawn over their family's reference shape; every Remix weapon now has a battle shape (123 in the atlas, no stand-ins).

| Sheet | Weapons | Reference |
|-------|---------|-----------|
| `w22` | Bronze Sword; Claymore, Zweihander, Flamberge, Ragnarok | short sword; great sword |
| `w23` | Kodachi, Uchigatana, Ashura; Epee, Mythril Rapier, Estoc, Joyeuse | katana (the Kodachi at 0.8); rapier |
| `w24` | Main Gauche, Orichalcum, Assassin's Dagger; Iron Knuckles, Sabretooth Claw, Kaiser Knuckles | dagger; claw |
| `w25` | Ogrekiller; Titan's Maul, War Hammer; Rowan Staff, Judgement Staff | great axe; hammer (1.5x, as the Mythril Hammer); staff |
| `w26` | Labrys (pass RP3) | great axe (the Ogrekiller's length, grip and scale) |

They take their family's motion, hold and grip, so nothing else changes. Gemini drew most of them larger than the reference: a shape row's `scale` brings each to its family's length, and each row of `gen/weapons.yaml` names its family envelope (`weapon_cut.py check`), except five whose guard or head is taller than the envelope allows by design (Flamberge, Zweihander, Ragnarok, Ogrekiller, Judgement Staff; length and grip still match) and the Kodachi (shorter on purpose). The Orichalcum is cut dagger-long, not knife-long: at the knife's 16 px its leaf blade does not read.

## 14. Pass RW: every weapon family drawn for the attack moves (plan, 2026-12-23)

The user's ruling (2026-12-23): fix the bow renders and the attack moves in Remix battles; every weapon has a render. Branch `rw-weapons`, cut from `ra` (pass RA's hero sheets and moves); the numbers per family are the RA session's brief (`$TF_WIP_DIR/review/ra/WEAPON_ART_BRIEF.md`, read from `weapon-motion.yaml` and the recorded rods). Rows of `docs/REMIX_ATTACK_OPEN_ISSUES.md` it closes: RA-I-117, 211, 204, 206, 207, 216, 217, 219, 209, 114.

### 14.1 Steps

| Step | What | Art | Code and data | Done when |
|------|------|-----|---------------|-----------|
| W0 | A hero's move plays in a Remix battle (RA-I-117) | none | `remix/remixMovePlayer.ts`, `remixStage.ts` | built: the move's keys, overlay states and projectile show inside the action's stage time; tests; `npm run play` |
| W1 | Bows (RA-I-211): the five bows redrawn stave-horizontal at the hold's length, each with a drawn-string frame | sheet `w27`: 10 shapes (short 36 px, long 44, mythril 42, killer 42, artemis 44; depth 6 to 9; the drawn frame: string back 12 to 14 px behind the grip, an arrow nocked; same length within 2 px, same grip) | `weapons.yaml` `drawn: <shape>`; `weapon_cut.py` writes `drawn` / `drawnStone`; the `w12c` shapes are retired (rows renamed `*_w12c`, the sheet stays tracked) | the hunter, the ranger and the samurai show a bow of the rod's length upright at READY and the bent bow on key 2, in a Remix battle and on the pose pages; `weapon_cut.py check` |
| W2 | The off-hand pieces the moves treat as weapons: instrument, tome, fan, tool (RA-I-217, 219, 207, 206) | sheets `w28`, `w29`: the 12 existing Remix pieces (Mandolin, Silver Harp, Siren's Lyre; Primer, Grimoire, Lufenian Codex; Paper Fan, Silk Fan, War Fan; Tool Roll as a spanner, Mythril Tools as a wrench, Master's Kit as a mallet), sizes of the brief (instrument 26 to 30, tome 14 to 16, fan 18 to 22 open, tool 18 to 24) | `weapons.yaml` rows; a `family` for a non-weapon row (`items_family`): `kit` reads `tool`; the party view shows the off-hand piece when the hero holds no weapon and its class has a move for the piece's family (to agree with the RA session: its file) | each piece shows in its class's move in a battle; no item, price or rule changes |
| W3 | Harpoon and flask (RA-I-204, 216): no Remix item exists | sheet `w30`: 6 shapes (harpoon 44 to 50, barbed head left; flask 12 to 14, body left, neck right) | six new weapons (14.2), their access rows, family rules (harpoon as the spear; flask: `stat: finesse`, `reach: ranged`), shop rows by the placement rules (RP), item-card pictures by the IA route | the diver's `harpoon_throw` and the apothecary's `lob` fly the item's own sprite; the placement and cross-file tests pass with re-pinned counts |
| W4 | Whip named frames (RA-I-209) | sheets `w31`, `w32`: 5 whips x `rest` (10 x 16), `wind` (20 to 30 x 25 to 32), `snap` (40 to 48 x 6 to 8) | `weapon_cut.py`: named frames for any shape row with `named:`; `whirl_a` / `whirl_b` repeat `wind`; `preview_whip` deleted | a lash shows coiled, wound and snapped frames on the beastmaster; `preview-weapons.yaml` has no whip row |
| W5 | Flail and kusarigama as handle, chain and head (RA-I-114) | sheets `w33`, `w34`: 8 handles (12 to 18 px) and 8 heads (flail 6 to 9, sickle 12 to 16) | `weapon_cut.py`: `twoStick` with `head` from a `head: <shape>` row | the cleric's `lash` swings a hanging head; the rigid sprites are retired |

Order: W0, W1, W3, W2, W4, W5 (the user's words first: moves, bows, families with nothing; then the weakest existing art). Each step is one commit with its own checks; a step whose renders are out of quota waits and the next code step goes on.

### 14.2 The six new weapons (my call, for the user's eye; starting values, as every Remix record)

| Family | Who | Item | Stage | Attack | Hit | Crit | Price | Note |
|--------|-----|------|-------|--------|-----|------|-------|------|
| harpoon | diver | Fishing Harpoon | 2 | 12 | 15 | 8 | 180 | the spear's rule and numbers between Javelin and Pilum |
| | | Whaler's Harpoon | 5 | 23 | 20 | 17 | 4600 | as the Mythril Spear |
| | | Leviathan Spine | 8 | 30 | 60 | 25 | 38000 | as Gungnir; bonus against aquatic enemies |
| flask | apothecary | Acid Flask | 2 | 9 | 15 | 5 | 150 | thrown: ranged, finesse |
| | | Fire Flask | 5 | 20 | 20 | 15 | 4200 | element fire |
| | | Philosopher's Flask | 8 | 30 | 45 | 25 | 34000 | |

### 14.3 Renders

Gemini in the shared Chrome (the RA session is told when the tab is taken and freed, and the quota left), ChatGPT by the Drive route after its reset (2026-12-27) for anything Gemini refuses twice. The route of sections 12 and 13: `wlayout.py` guide and layout (tools repo `hw/`), a prompt per sheet with the style reference, `weapon_cut.py record`, a shape row's `scale` to the target length. One bow is cut and looked at upright on the hunter's READY (which side the string lands) before the other nine are judged.

### 14.4 Checks (every art step)

`weapon_cut.py check` and its selftest; `hero_weapon_lint.py`, `hero_weapon_visible.py`; the pins of `hero_hw_frames.json`; `tests/data/heroProfiles.test.ts` and the RA move tests; each new shape at 3 to 4x on magenta (`weapon_cut.py review`) for a broken outline, a lost string, a grip dot off the grip; a capture of one class per family in a Remix battle (`$TF_WIP_DIR/review/rw-weapons/`); `npm run play` under `timeout`.

### 14.5 Not in this pass

The musket lengths (the brief suggests 46 to 52 px on the arquebusier line; lengthened on 2026-12-23, RA-I-228: 47 to 60 px, the remix-world guide's note; the slim redraw `w14b` at those lengths is imported, 2026-12-24), projectile art (arrow, shot), a muzzle flash, the `gun` to `musket` rename in `weapon-motion.yaml` (the RA session's), abilities or traits for the new weapons, any balance of them.

Since 2026-12-24 (factory bead tf-dzs) the projectile art and the muzzle flash are drawn: `docs/agents/heroes.md`, "Projectile sprites".

### 14.6 Result (2026-12-23)

Built as planned, with these differences and calls (mine, for the user's eye):

- **Attack moves (W0).** `src/scenes/battle/remix/remixMovePlayer.ts` lays a class's move over the Remix stage's frames: the hit step takes the time to spare, a longer move plays faster, never cut; the move draws its own effects and projectile. A class without moves is unchanged.
- **Sheets** (Gemini web, recorded under `gen/user_art/weapons/`): w27 bows at rest (belly down, string on top), w27b bows drawn, w28 instruments and tomes, w29 tools (its fans were refused: half closed), w29b fans, w30 harpoons and flasks, w31 whips coiled, w32 whips wound back. The old bow rows are `*_w12c` in `weapon_shapes.yaml` (retired, not deleted). Item cards of the six new weapons: sheet rw21.
- **Flails (W5)** needed no render: `weapons.yaml` `chain: {handle, head}` splits the drawn flail into a handle (the turned frames), a 3 px link and a head; the engine hangs the head, and on a strike frame (`strikeFrame`) shows the whole flail (the `drawn` set), since it does not swing a hanging head. The kusarigama stayed one rigid sprite in pass RW. **The kusarigama (factory bead tf-cmc, 2026-12-24)** is split the same way without a render: its drawn chain loops back under the handle to the weight, so the split is a box, not columns: `weapons.yaml` `chain.under: {from: [col, row], top, end}` (`weapon_cut.py` `chain_parts`, with a selftest case) takes the px at col >= `col` and row >= `row` out of the handle (the sickle and its shaft stay), cuts the head (the weight and its first links, 8 x 6 px) from the head's columns below row `top`, and puts the chain at the handle's column `end`: the butt cap, behind the fist, so the atlas `twoStick.reach` is negative (-7.2). The engine (`twoStick.ts`, twin `hero_hw_nunchaku.layout`): a chain with a negative reach always hangs clear of the fist, forward of it (`hang.clear`), since the butt lies by the body; on a move's keys the weight trails the butt, the other way from a flail's head (`chainSwing.ts`, twin `hero_hw_chain.swing_layout`); and a weapon with a head never tucks (`chainLayout`: the ninja has a nunchaku tuck row and still hangs the weight). The whole sprite stays, px-identical, as the `drawn` set (a strike frame, a move's hit key). Tests: `tests/scenes/battle/weapon/kusarigamaChain.test.ts`; scenario `remix_kusarigama`. Known weak spots: the drawn weight is small and dark (3 to 4 lit px inside its outline), so on a dark backdrop the chain and weight read faintly; the hanging chain is two links long (the shared `hang`), where the drawn one is some 20 px; on the walk frames (the blade forward and down) the weight hangs across the handle. Since RA-I-222 (2026-12-23) a class's move shows the whole flail on its hit key only: on the move's other keys and bridges the head swings on its link, trailing the handle's turn (`chainSwing.ts`, weapon-motion.yaml `twoStick.swing`).
- **Whips.** `named: {rest, wind}` rows; `whirl_a` / `whirl_b` are the wind frame and `snap` is the whip's own image. A whip shows its named frames at rest and on a move's named steps and its turned sprite on a weapon profile's attack (`usesNamed` in `HeroWeaponView.ts`). `preview_whip` is left for the RA session to remove.
- **Instrument, tome, fan, tool** stay shield-slot pieces (Remix's off-hand lines; kit is family `tool`); `shownPiece` (`src/data/attackMoves.ts`) puts the piece in the hand when the class has a move for its family and none for the weapon's (or holds no weapon); the blade dancer's piece is also its off hand.
- **The six new weapons** (14.2) are sold at Pravoka (stage 2) and the stage-5 weapon shop; the two stage-8 uniques lie in the Sky Castle's third floor (Leviathan Spine in `CHEST_WND_D2_INSTRUMENT_B`, Philosopher's Flask in `CHEST_WND_D2_NICHE_NORTH_WEST`: the Windworks' deep chests were all taken). Since bead tf-n45 the Spine lies in the Tusk Barrens (14.7). Numbers are starting values; no trait or ability for them yet.
- **Re-baselined pins** (logged, not defects): 149 Remix records, 130 weapons, 30 uniques, 263 item pictures, 12 rare-consumable chests taken (6 Ether, 2 Hi-Potion, 4 Phoenix Down), the four sold harpoons and flasks have no dropper yet, the preview list gains harpoon and flask, `tests/fixtures/ra/liveFights.json` (hunter and samurai with the short bow: the release key holds one frame longer), the weapon atlas in `hero_hw_frames.json`.
- **Known weak spots:** the harps' strings were lost at the atlas's size (fixed 2026-12-24, RA-I-223: the silver harp and the siren's lyre are cut from sheet `w28c`, two bold white strings each at the atlas's size where the render draws four; the old rows are `silver_harp_w28` and `sirens_lyre_w28` in `weapon_shapes.yaml`, retired, not deleted; the mandolin stays on `w28`); the fishing harpoon's shaft is one pixel wide; the tools are cut small (scale 0.33 to 0.35). (The tools were redrawn on 2026-12-24, RA-I-225: sheet `w29c`, scale 0.42, 27 px long and 5 to 12 px thick; the w29 rows are `*_w29` in `weapon_shapes.yaml`.)
- **Tomes redrawn (RA-I-226, 2026-12-24, factory bead tf-7ul).** The Primer, Grimoire and Lufenian Codex are cut from sheet `w28b` (Gemini web; `w28` stays tracked for the instruments, its tome boxes unused): a flat side view with a cream page edge along the top, the cover (red-brown, purple, sky blue), a darker spine band and a clasp, star or seal. The render was the page's JPEG resized to the guide size, so its cyan grip dot has a soft teal fringe: a shape row's `dot_grow: <render px>` (`weapon_cut.py` `cut_shape`) widens the in-painted area by that much, the grip point staying the dot's centre (3 for the Primer, 5 for the other two). It is the muskets' `dot_halo` (RA-I-228) without the foreground mask; the two were written in parallel and the tomes keep theirs so that the signed-off frames stay px-identical (re-cut with `dot_halo: 5` the Codex's page edge loses its cream). The tomes are 15 x 11 to 17 x 13 px (were 16 x 12 to 18 x 14), the grip within 1 px; every other weapon's frames are px-identical; `hero_hw_frames.json` `weapons.files` re-pinned. Known weak spot: the Grimoire's star is three to four px and reads as a glint, and the spine band is one to two px.
- Scenarios: `remix_weapons_rw_a`, `remix_weapons_rw_b`. Captures: `$TF_WIP_DIR/review/rw-weapons/moves/`.

### 14.7 The harpoons and flasks finished (factory bead tf-n45, 2026-12-24)

The agent's calls, built, and the user's rulings on them (2026-12-25, at the end of this section).

- **Droppers.** Each of the four sold pieces has one, and the dropper test's exception is back to the four G1 pieces, the Ogrekiller and the Witchfire Bolts (and, since the tome wiring of the same day, the three tomes). Stages 1 to 4 had no monster without a drop, so two chains each move a piece one stage on, to a stage-5 monster that dropped nothing:

| Monster (stage) | Dropped | Drops now |
|-----------------|---------|-----------|
| Shark (2) | Headband | Fishing Harpoon |
| Sahagin Chief (2) | Threshing Flail | Headband |
| Ogre (3) | Bear Hide | Threshing Flail |
| Anaconda (4) | Tricorne | Bear Hide |
| Weretiger (5) | nothing | Tricorne |
| Green Slime (3) | Duster | Acid Flask |
| Ochre Jelly (4) | Shinobi Garb | Duster |
| Wyvern (5) | nothing | Shinobi Garb |
| Hellhound (5) | nothing | Fire Flask |
| White Shark (6) | nothing | Whaler's Harpoon |

- **Traits (built with fields the engine already reads; the user took them, ruling 1).** Every harpoon is strong against aquatic foes (`bonusVsFamily: aquatic`; the Leviathan Spine had it). The flasks: Acid Flask `pierce: 5` (it passes 5 points of armour; the stage 2 and 3 monsters' median armour is 4 to 10), Fire Flask `element: fire` (as it was), Philosopher's Flask `pierce: 25` (stage 8's median armour is 28; the Estoc has 20 at stage 7). A true "lowers the target's armour" status is not in the engine; `pierce` is its wired neighbour. Attack, hit, crit and price are unchanged from 14.2.
- **The Leviathan Spine's place (the user's ruling, 2026-12-25).** The first proposal was the flooded nave of the Temple of the Past (`CHEST_PST_NAVE_CHAPEL_EAST`); the user asked for a side-quest dungeon of the Sky Castle's level instead, or else the Sky Castle's third floor again. The five stage-8 side dungeons (Cairnmoor, the Windworks, the Star Vaults, Castle Nocturne, the Tusk Barrens) have no free chest on their deeper halves, but each has free shallow ones. The Spine lies on the frozen lake's island of the Tusk Barrens (`CHEST_CS27_ISLAND`, 6,990 G in Classic), among the open leads of black water by the trappers' camp: the one of them with water and hunters round it. It is the site's first map of four, so `tests/data/remixWorld.test.ts` names the Spine beside the Drakescale Jerkin as an exception to "a unique lies deep". The nave's chapel holds its Ether and the Sky Castle's `CHEST_WND_D2_INSTRUMENT_B` its Phoenix Down again. Re-baselined pin: the rare-consumable chests taken are 11 (6 Ether, 2 Hi-Potion, 3 Phoenix Down; they were 12 at pass RW: 6, 2, 4).
- **The fishing harpoon's shaft.** Raising its `scale` does not help: the shaft gains a second pixel only at scale 1.0, where the harpoon is 60 px long (the family's length is 44 to 50 px in the RA session's weapon brief). It is cut from the redo sheet `w30b` instead (Gemini web; pack `$TF_WIP_DIR/packs/hw-weapons/w30b`): scale 0.75, 43 px long, the shaft 4 px thick (an outline px, two of wood, an outline px; the w30 cut had one px of wood), a leather wrap, a one-barb iron head and a butt ring. The w30 row is `fishing_harpoon_w30` in `weapon_shapes.yaml` (retired, not deleted). The render's cyan grip dot is as tall as the shaft's wood, so the cutter's in-paint (the median of the dot's surround) took the outline's black: a shape row's `dot_rows: true` (`weapon_cut.py` `_row_fill`, in its selftest) fills each dot px from its own row, left and right of the dot. Every other weapon's frames are px-identical; `hero_hw_frames.json` `weapons.files` re-pinned. Known weak spot: the harpoon is 3 px shorter than the w30 cut (43 against 46), and its barbs are one px each. The user took it (ruling 4).

**The user's rulings (2026-12-25).** 1, the traits: as built (the aquatic bonus on all three harpoons, pierce 5 on the Acid Flask and 25 on the Philosopher's Flask, fire on the Fire Flask). 2, the numbers: kept as they are (14.2). 3, the Leviathan Spine's place: neither option; a side-quest dungeon of the Sky Castle's level if possible, else the Sky Castle's third floor: it is the Tusk Barrens' lake island (above). 4, the fishing harpoon's art: the `w30b` cut is taken.

## 15. The off-hand traits (factory bead tf-wre, 2026-12-24)

Nine off-hand records carried `pending: trait` (the card shows the trait's words and nothing reads them). Three are wired; **six are left**.

**Wired: the tomes.** A new item field `potency` (percent): the wearer's own damage spells on a Remix enemy and heal spells (in battle and on the field) are that much stronger (`src/battle/remix/remixPotency.ts`, read by `remixSpellOn` and `remixHealOf`). The roll is the same; the factor comes after it; a cast from a worn item (`viaItem`) gains nothing, and a spell on an immune target stays at 0. The Codex's "resists status" is the existing `resist: [status]` (the protection category of sleep, paralysis, blind, silence, fear, confuse and Slow, for spells and for an enemy's touch), nothing new. The help line says `Spells +N%` and `Resists status`. Numbers are starting values (decided by the worker of tf-wre; measured below and kept. The kit harness's mages keep their cloaks: a tome raises neither the swing nor the absorb its off-hand pick scores).

| Piece | Stage | Wired as | Sold at |
|---|---|---|---|
| Primer | 2 | `potency: 10` | Pravoka armour |
| Grimoire | 5 | `potency: 15` | Crescent Lake armour |
| Lufenian Codex | 7 | `potency: 20`, `resist: [status]` | Onrac and Gaia armour |

Tests: `tests/battle/remix/remixTomes.test.ts`.

**Droppers (factory bead tf-73vc, 2026-12-24).** By the stage rule of `drops.yaml` (a monster carries a piece of its own stage or the one below), with one piece a monster:

| Piece | Dropper | Why |
|---|---|---|
| Primer (G2) | none | It needs a G2 or G3 monster and none is free: the two G2 monsters (sahagin chief, shark) and all thirteen G3 monsters carry a piece. Shop-only (Pravoka). |
| Grimoire (G5) | white dragon (G5) | Ten G5 and G6 monsters were free; the Ice Cave's dragon was picked by eye. |
| Lufenian Codex (G7) | none | It needs a G7 or G8 monster and none is free (the reason the Ogrekiller and the Witchfire Bolts have none). Shop-only (Onrac, Gaia). |

The no-dropper pin of `tests/data/remixWorld.test.ts` lists the Primer and the Codex. Free monsters left, should a pass want to move a piece: G5 dragon, hellhound, hydra, red piranha, weretiger, white crocodile, wyvern; G6 sea snake, white shark.

**Measured (tf-73vc, 2026-12-24): the numbers stay at 10, 15 and 20.** Party S (the kit harness, `skilled` policy, 200 seeds), both mages in the kit's cloak (Traveller's Cloak at G2, Elven Cloak from G3: DEF 4, evade +8), then both with the stage's tome, on the same seeds. The band is AB1 of `docs/REMIX_ABILITIES_PLAN.md` (1.05 to 1.35 times the wearer's own damage per battle second). The field is four random enemies of the stage with no potions; a boss is the reference fight with 5 potions.

| Tome | Fight | Black mage's damage per second | Win %, cloaks to tomes | Mages' damage taken |
|---|---|---|---|---|
| Primer | stage 2 field | x1.08 | 92.5 to 94.5 | x1.04 |
| Primer | Astos (stage 3) | x1.11 | 84.5 to 83.5 | x1.02 |
| Grimoire | stage 5 field | x1.16 | 100 to 100 | x1.17 |
| Grimoire | the Ashen Queen | x1.16 | 84 to 86 | x1.08 |
| Lufenian Codex | stage 8 field | x1.22 | 100 to 100 | x1.05 |
| Lufenian Codex | the Tusk King | x1.22 | 90 to 85.5 | x1.07 |

Also run once and not pinned: the Primer at the stage 3 and 4 fields (x1.10 each) and at Lich (x1.09, 75 to 76 %), the Grimoire at the stage 6 field (x1.14), the Codex at the stage 7 field (x1.21) and at Lord Nocturne (x1.22, 81 to 78 %). Fights end 1 to 7 % sooner with tomes.

- Every tome is inside the band, in its lower half to its middle, and the factor is close to the record's number (the black mage's damage is nearly all spells; the Primer's x1.08 at stage 2 is its staff blows once MP runs low).
- No tome is always or never the pick: the win rate moves by -4.5 to +2 points (the noise of 200 seeds is about 3), the mages take 2 to 17 % more damage without the cloak, and fights are a little shorter. A tome is the choice of a party that is not in danger; the cloak stays right against a boss that hits the rear line hard (the Tusk King). So nothing was changed.
- **The white mage** is measured by rule, not by the harness: a heal is the roll times the potency (pinned exactly by `remixTomes.test.ts`), but the healed amount per cast in a fight is capped by the missing HP and came out between x0.96 and x1.16 with no pattern, so it is not pinned.
- Not measured: the Codex's status resistance (it is on top of the potency; the reference fights of stage 8 put few statuses on the mages), and a tome against a buckler for the red mage (not a harness class).

Guardrail: `tests/balance/remixTomes.test.ts` (the six rows above, each pinned at its measured value; `ATB_REPORT=1` prints them).

**Left pending (6), and why.** A pending piece stays in no shop, chest or drop.

| Piece | Trait | Why it waits |
|---|---|---|
| Mandolin | Songs stronger | The bard line has no song ability: `abilities.yaml` covers the twelve classes of the first abilities pass (`docs/REMIX_ABILITIES_PLAN.md`), and the bard is not one of them. |
| Silver Harp | Songs stronger, magic defence up | The same. Its magic defence half could be a `bonus: {magicDefense}` today, but the piece would then be sold with a card that promises stronger songs; it is wired whole with the songs. |
| Siren's Lyre | Songs stronger and last longer | The same; "last longer" needs a song's duration. |
| Tool Roll | Devices and remedies stronger | The tinker's devices, the clockmaker's and the apothecary's remedies (Mix) are abilities that do not exist yet (section 7: "the tinker's Tools ... and the apothecary's Mix stay abilities"). "Remedies" is not read as the party's potions: that would be a new rule, not this trait. |
| Mythril Tools | Devices and remedies stronger | The same. |
| Master's Kit | Stronger, and shorter cooldowns | The same; the cooldowns are those devices' (the items' cooldowns are party-wide by item id, `remixCooldowns.ts`, and belong to no wearer). |

When a song, device or remedy ability lands, its pass gives the instrument or kit a field in the tomes' way (a number on the record, read by the ability), removes the mark, sells the piece and lowers the pin of `tests/data/remixWorld.test.ts` (6).
