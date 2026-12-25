/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md): the game mode and the Remix world overlays (assets/data/remix/). The fields
 * the shared records gain live here, so `src/types/index.ts` (at its ceiling) only names these interfaces.
 */
export type GameMode = 'classic' | 'remix';
export const GAME_MODES: readonly GameMode[] = ['classic', 'remix'];

export function isGameMode(v: unknown): v is GameMode {
  return v === 'classic' || v === 'remix';
}

/** The save's game mode (absent: classic). Named `gameMode`: `SaveData.mode` is the party's field mode. */
export interface SaveDataRemixFields {
  gameMode?: GameMode;
}

/** The fields of a Remix item record (remix/items.yaml). */
export interface RemixItemFields {
  /** D-RP12: `usableBy` names the classes themselves (their own ids), not the original's twelve through the copy rule. */
  ownClass?: true;
  /** Gear stage G1..G8 (docs/REMIX_GEAR_PLAN.md 4). */
  stage?: number;
  /** The armour line (docs/REMIX_GEAR_PLAN.md 6.2). */
  line?: string;
  /** Plain words until the Remix engine gives the trait fields (D-RP9: not wired). */
  trait?: string;
  /** Pass RP2: one of a kind (one chest, never sold or dropped); it cannot be sold. */
  unique?: boolean;
  /** Pass RP2: the pickup line's article when not "a" / "an": `the`, or none (`''`: "You found Iron Knuckles!"). */
  article?: 'the' | '';
  /** Pass RP2: not placed anywhere until its trait is wired (an off-hand piece with no stat). */
  pending?: string;
  /** Pass RE1: what a worn piece adds (a wired trait): max HP, agility, evade, magic defence; hit%, crit and attack
   *  (an armour piece's, added to the weapon's). */
  bonus?: RemixBonus;
  /** The tomes' trait: the wearer's own damage and heal spells are this many percent stronger (remixPotency.ts). */
  potency?: number;
  /** Pass RE1, ammunition: the weapon families it works with (its bonus, element and bonusVsFamily count only then). */
  ammoFor?: string[];
  /** Pass RE1, weapons: a status the hit may leave (chance out of 100), the share of damage healed, absorb ignored,
   *  and a kill roll (out of 100) on a foe at or under `maxHp`. */
  onHit?: { status: string; chance: number };
  drain?: number;
  pierce?: number;
  slay?: { chance: number; maxHp: number };
  /** Step B2 (docs/REMIX_BATTLE_PLAN.md 2.2), written by the overlay from the weapon's family (a piece may give its
   *  own): which stat the attack adds (absent: strength), the share of armour the strike passes, the gun rule's K, the
   *  factor on the next fill after a Fight, and a gun's or crossbow's reload factor. */
  attackStat?: 'finesse' | 'fixed';
  piercePct?: number;
  accuracyK?: number;
  /** A finesse weapon counts this share of the wielder's agility against the strength. */
  finesseAgility?: number;
  recovery?: number;
  reload?: number;
  /** Step B3b: the strike is enchanted (it bites a spectral foe); the type the piece is strong against. */
  enchanted?: boolean;
  /** Step B5 (a Remix copy of a potion): it restores at least this share of the target's max HP. */
  hpShare?: number;
  /** Abilities step A2 (a Remix copy of the Ether): it restores this share of the target's pool. */
  mpShare?: number;
  bonusVsType?: EnemyType;
  /** Step B4: a ranged piece strikes from and on the rear at full strength. */
  reach?: 'ranged';
}
export interface RemixBonus { hp?: number; agility?: number; evade?: number; magicDefense?: number; hit?: number; crit?: number; attack?: number }

/** A Remix shop record's extra field: what the keeper says (the shops Classic leaves closed open in Remix). */
export interface RemixShopFields {
  greeting?: string[];
}

/** remix/access.yaml: who may equip the Remix gear. */
export interface RemixAccessRow {
  lines?: string[];
  promoted?: string[];
  all?: boolean;
  /** With `all`: the lines left out (D-RG19: the barbarian's hands take rings only). */
  except?: string[];
}
/** A row of `offhand`: both classes of its `lines`, the promoted class of its `promoted`; `all`: every family. */
export interface RemixOffhandRow { lines?: string[]; promoted?: string[]; families: string[] | 'all' }
export interface RemixAccess {
  /** line -> [base class id, promoted class id] */
  lines: Record<string, [string, string]>;
  families: Record<string, RemixAccessRow>;
  armour: Record<string, RemixAccessRow>;
  /** Pass RP2: a classic armour piece's line (RG 6.3a); `only`: exactly these classes; `also`: extra lines. */
  classic: Record<string, { line: string; only?: string[]; also?: string[] }>;
  /** Task T2 (D-RG19, D-RA3): who may hold a second weapon in the shield slot, and of which families. */
  offhand?: RemixOffhandRow[];
  /** The lines that keep the monk's unarmed rule in Remix. */
  unarmed: string[];
  /** RG's Remix retunes of classic pieces. */
  retune?: Record<string, RemixRetune>;
  /** Pass RE1 (docs/REMIX_ENGINE_PLAN.md): the mode's numbers and the per-line weapon rules. */
  rules?: RemixRules;
}
export interface RemixRules {
  partySize: number;
  xp: number;
  gold: number;
  enemyHp: number;
  enemyDamage: number;
  /** The most HP a poison tick takes from an enemy (the lesser of 5 % of its HP and this). */
  enemyPoisonCap?: number;
  /** Plan E13 (D-RX36): the factor on the damage of the off-hand weapon's strike (absent: the off hand never strikes). */
  offhand?: { strike: number };
  /** Story wording Remix replaces: [classic words, Remix words]. */
  text?: Array<[string, string]>;
  /** Each row gives its `lines` (both classes) a rule for its `families`. */
  weapons: Array<{ lines: string[]; families: string[] } & import('./classic.js').WeaponRule>;
  /** Step B2: the hero-against-enemy formulas' numbers. */
  battle?: RemixBattleRules;
  /** Abilities step A2: Magic Points. `base`: the pool's base by mage class id (a copy class takes its source's); a
   *  class with no row casts nothing in Remix. `ether`: the share of a pool an Ether restores. */
  mp?: { perLevel: number; intDiv: number; costs: number[]; base: Record<string, number>; ether: number;
    /** Abilities step A5b: a non-mage class's own pool (the rifleman's Powder): it pays for abilities, not spells. */
    pools?: Record<string, { name: string; base: number; perLevel: number }> };
}
/** Step B3b: an enemy's battle type (docs/REMIX_BATTLE_PLAN.md 3); absent on a row: plain. */
export type EnemyType = 'plain' | 'armoured' | 'beast' | 'warded' | 'bulwark' | 'swift' | 'spectral';
/** A number, or its value at stage 1 and at stage 8 (linear between, rounded). */
export type ByStage = number | [number, number];
/** One type's numbers: armour and ward (percentage), the HP factor on a random enemy, the evade it adds, the stage
 *  from which it strikes once more, the share of an unenchanted strike it takes, and its words for the player. */
export interface EnemyTypeRule {
  armour: ByStage; ward: ByStage; hp: number; evade?: ByStage; hitsFrom?: number; physical?: number;
  /** The word on the target line, and the hint said the first time the type is met. */
  word: string; hint?: string;
}
export interface RemixFamilyRule { stat?: 'finesse' | 'fixed'; pierce?: number; recovery?: number; reload?: number; reach?: 'ranged' }
/** Step B4: where a combatant stands. */
export type Row = 'front' | 'rear';
/** Step B4 (rows, docs/REMIX_MODE_PLAN.md 4.10): the targeting weights, the factor on a melee strike from or on the
 *  rear and its floor, the Flank's factor on what the enemies take, and the classes that start in the rear. */
/** `rear`: the factor on a melee strike from the rear or on an enemy of the rear; `rearTaken`: on an enemy's melee
 *  strike on a hero of the rear (the user's ruling, 2026-12-22: 0.7; absent: `rear`). */
export interface RemixRowRules { frontWeight: number; rearWeight: number; rear: number; rearTaken?: number; floor: number; flank: number; rearClasses: string[] }
/** Stagger (docs/REMIX_BATTLE_SYSTEM_PLAN.md 5; abilities step A1b, docs/REMIX_ABILITIES_PLAN.md 3.3): the battle seconds
 *  a key strike puts off its target's next action (a boss's are fewer), and the share of armour a strike must pass to be
 *  the key of an armoured foe. */
export interface RemixStaggerRules { seconds: number; bossSeconds: number; pierce: number }
/** Step B5 (docs/REMIX_HEROES_SIDE_PLAN.md 2): the heroes' side. A hero's armour is its absorb times `armourScale`, its
 *  ward its magic defence times `wardScale` (both percentages, as an enemy's); an enemy never lands under `landFloor`;
 *  the stage tables scale an enemy's attack and spell power (a boss: `bossAttack` where given). */
export interface RemixHeroRules {
  armourScale: number;
  wardScale: number;
  landFloor: number;
  enemyAttack: Record<number, number>;
  enemySpell: Record<number, number>;
  bossAttack?: Record<number, number>;
  bossSpell?: Record<number, number>;
  /** A heal spell's Remix power (absent: the spell's own). */
  healPower?: Record<string, number>;
  /** Consumable id -> the share of max HP it restores at least. */
  potions?: Record<string, number>;
}
/** Abilities step A4: what an ability does (one function each in `src/battle/remix/abilities/`). */
export type AbilityEffect = 'break' | 'shout' | 'cover' | 'sentinel' | 'rage' | 'focus' | 'burst' | 'steal' | 'assassinate' | 'aim' | 'barrage' | 'steady' | 'rounds';
export type AbilityTarget = 'enemy' | 'enemies' | 'self' | 'ally' | 'allies';

/** One record of `assets/data/remix/abilities.yaml` (docs/REMIX_ABILITIES_PLAN.md 6.1). */
export interface RemixAbility {
  id: string;
  /** The menu row (at most 8 characters). */
  name: string;
  /** The class ids that have it (a promoted class keeps its line's verb). */
  classes: string[];
  effect: AbilityEffect;
  target: AbilityTarget;
  /** Own turns before it can be used again (0: none). */
  cooldown: number;
  /** Factor on the fill after it (absent: the weapon's own for a strike, else 1). */
  recovery?: number;
  /** A strike's damage factor. */
  power?: number;
  /** break: the share of the target's armour one stack takes, and the most stacks. */
  armour?: number;
  stacks?: number;
  /** The weapon families the ability needs in hand (absent: any); its row is grey otherwise. */
  families?: string[];
  /** rounds: the points of the class's pool a use costs, and the list the player picks from (elements). */
  cost?: number;
  choices?: string[];
  /** steal: points added to the chance. assassinate: `chance` is the kill's base %, `most` its cap. barrage: `strikes`. */
  bonus?: number;
  most?: number;
  strikes?: number;
  /** No menu row: the ability works by itself (Cover). */
  passive?: boolean;
  /** The factor on damage the hero takes while the mark is up (sentinel, rage, focus). */
  taken?: number;
  /** cover: the ally's HP share under which the knight steps in, and how often. */
  threshold?: number;
  chance?: number;
  /** rage: the factor on the hero's strikes. */
  attack?: number;
  /** focus: the share of a fill the next gauge starts at. */
  start?: number;
  /** shout: hit % added to every living ally, for this many of its own turns; the share of enemies that roll FEAR at all. */
  hit?: number;
  turns?: number;
  fear?: number;
}

/** Steal (abilities step A5): the chance is `base + level - enemy level` %, clamped; a success gives the rare item
 *  `rare` of the time (by the enemy's family, else by its stage), else the common one of its stage. */
export interface StealRules {
  base: number; min: number; max: number; rare: number;
  /** [from stage, item id], ascending: the last row at or under the enemy's stage. */
  common: Array<[number, string]>;
  rareFamily?: Record<string, string>;
  rareStage?: Array<[number, string]>;
  /** Boss ids that can be stolen from (absent: none). */
  bosses?: string[];
}

export interface RemixBattleRules {
  /** Abilities step A4: the ability records (`abilities.yaml`, put here by `RemixWorld.install`), and the menu row of a
   *  class with two or more (by class id; absent: "Skill"). */
  abilityVerbs?: Record<string, string>;
  abilities?: RemixAbility[];
  /** Abilities step A3: battle seconds before an item id may be used again, party-wide (`worn`: an item that casts a spell). */
  items?: { cooldown: Record<string, number>; worn?: number };
  /** A gun's shot grows by `strength / (strength + accuracyK)` (S7: Accuracy). */
  accuracyK: number;
  /** A spell's damage grows by `1 + INT / intScale`; a spell cast from an item uses `itemInt`. */
  intScale: number;
  itemInt: number;
  /** Agility's share in a reload (S7). */
  reloadAgility: number;
  /** A finesse weapon adds half the better of strength and this share of agility. */
  finesseAgility: number;
  /** Step B3b: the enemy types' numbers (`plain` among them). */
  types: Record<EnemyType, EnemyTypeRule>;
  /** Item ids whose strike is enchanted (beside any piece with an element, a battle spell or a family bonus). */
  enchanted: string[];
  /** Weapon family -> the type its pieces are strong against (the original's strong bonus). */
  bonusVsType?: Record<string, EnemyType>;
  /** Step B4: rows and stagger (absent: neither). */
  rows?: RemixRowRules;
  stagger?: RemixStaggerRules;
  /** Step B5: the heroes' side (absent: the classic rules when an enemy strikes a hero). */
  heroes?: RemixHeroRules;
  /** Abilities step A5: a hero's level at each stage (an enemy copy's `level`), and the steal table. */
  stageLevel?: Record<number, number>;
  steal?: StealRules;
  /** Abilities step A1: Defend. `taken`: the factor on damage until the hero's gauge next fills; `gauge`: the share its next fill starts at. */
  defend?: { taken: number; gauge: number };
  /** Enemy HP factor by stage: random enemies, and bosses. */
  enemyHp: Record<number, number>;
  bossHp: Record<number, number>;
  /** A damage spell's Remix power (absent: the spell's own). */
  spellPower?: Record<string, number>;
  families: Record<string, RemixFamilyRule>;
}

/** A classic piece's Remix numbers; `description` replaces the help line where numbers alone do not do. */
export interface RemixRetune { attack?: number; defense?: number; hit?: number; crit?: number; description?: string }

/** remix/drops.yaml: a won battle rolls 1 in `chance` for each listed monster kind of the formation. */
export interface RemixDrops {
  chance: number;
  drops: Record<string, string>;
}

/** remix/treasure.yaml: chest flag -> what the chest holds in Remix. */
export type RemixTreasure = Record<string, { item: string }>;
/** remix/treasure.yaml as a file: the chests, and the ids of the one-of-a-kind items. */
export interface RemixTreasureFile {
  chests: RemixTreasure;
  unique?: string[];
}

/** An enemy's ATB facts (remix/enemies.yaml; docs/REMIX_ATB_CORE_PLAN.md 1.1): its gear stage, whether it is a boss
 *  (met by name), a boss's `tempo` (default 1), and the median agility of its stage's other enemies. */
/** `hp`, `attack`, `spell` (step B6): this enemy's own factors on its stage's HP, attack and spell factors (the Chaos forms). */
export interface EnemyAtb { stage: number; boss?: boolean; tempo?: number; median: number; type?: EnemyType; row?: 'rear'; ranged?: boolean; hp?: number; attack?: number; spell?: number }
/** remix/enemies.yaml as a file. */
export interface RemixEnemyFile {
  stages: Record<number, { agility: number }>;
  enemies: Record<string, Omit<EnemyAtb, 'median'>>;
}

/** The kinds of action the stage plays (remix/atb.yaml `stage`). */
export type StageKind = 'heroFight' | 'enemyFight' | 'single' | 'revive' | 'all' | 'special' | 'lost' | 'run';
/** remix/atb.yaml: the ATB clock's numbers (docs/REMIX_ATB_CORE_PLAN.md 1). */
export interface AtbRules {
  /** B: the share of time the stage would be busy if nobody waited (the one fitted constant). */
  busy: number;
  /** The mean stage time of an action, in seconds. */
  meanStage: number;
  /** A pace is agility to this power. */
  paceExp: number;
  /** The clamps of a gauge's fill time, in seconds. */
  fill: { min: number; max: number };
  /** The clamps of an enemy's own agility over its stage's median. */
  personal: { min: number; max: number };
  /** Stage -> the reference party's mean agility at the stage's level. */
  ref: Record<number, number>;
  haste: { rate: number; seconds: number };
  slow: { rate: number; seconds: number };
  /** The share of a fill a gauge may start with in a normal opening. */
  openingMax: number;
  /** Frames at 60 a second; `perHit` for each hit after the first, up to `max`. */
  stage: Record<StageKind, { frames: number; perHit?: number; max?: number }>;
}

/** A brewer (assets/data/remix/brew.yaml; the user's ruling of 2026-12-24): an NPC that makes one item from another
 *  and gold, a few bottles a batch, the next batch after a count of battles won. */
export interface RemixBrew {
  /** The NPC, by map and id, and the name its lines open with. */
  map: string;
  npc: string;
  keeper: string;
  /** The story flag the brew waits for (absent: from the first talk). */
  requires?: string;
  /** The item a bottle is, and what one takes. */
  gives: string;
  takes: { item: string; count: number; gold: number };
  /** Bottles in a batch, and the battles won between the first bottle sold of a batch and the next batch. */
  batch: number;
  battles: number;
}
