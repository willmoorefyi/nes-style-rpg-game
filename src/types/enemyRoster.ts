/**
 * Roster pass R (docs/ROSTER_PLAN.md 7.2, FW-D): the enemy fields that come from the bestiary spec
 * (the bestiary specification parked in the work folder's archive). `EnemyData` (types/index.ts) carries them.
 */

/**
 * The spec's protection flags. D5: `status`, `poison_stone` and `death` are enforced by the status roll
 * (`battle/statusProtect.ts`); `earth` and `time` are shown only (no spell uses them yet).
 */
export const PROTECT_CATEGORIES = ['status', 'poison_stone', 'death', 'earth', 'time'] as const;
export type ProtectCategory = (typeof PROTECT_CATEGORIES)[number];

/** The on-hit statuses the spec lists ("Can inflict ..."); rolled per connecting hit since pass CG-3 (attackStatus.ts). */
export const ATTACK_STATUSES = ['poison', 'stun', 'sleep', 'blind', 'stone', 'death'] as const;
export type AttackStatus = (typeof ATTACK_STATUSES)[number];

/** One data-driven enemy action: a spell from spells.yaml and its share of the casting turns. */
export interface EnemyAiMagicAction {
  type: 'magic';
  spellId: string;
  weight: number;
}

/** CHAOS_FORMS_PLAN 2.2 item 9: the slam's share (0, 1] of the non-spell turns (`1 - rate`); the rest are Fight. */
export interface EnemyAiSlamAction {
  type: 'slam';
  weight: number;
}

export type EnemyAiAction = EnemyAiMagicAction | EnemyAiSlamAction;

/**
 * `ai`: the spec's spell-use rate (0..1, the chance a turn is a spell) and the spells it picks from, by weight. The
 * rest of the turns are Fight. Only spells that exist in spells.yaml are listed (cross-file validation).
 */
export interface EnemyAi {
  rate: number;
  actions: EnemyAiAction[];
}

/** A special ability from the spec (`gaze`, `dazzle`, `blaze`, ...) and its use rate; display only until E-F1. */
export interface EnemySpecial {
  id: string;
  rate: number;
}

/** The roster fields of an enemy entry (all optional; the act-1 data predates them). */
export interface EnemyRosterFields {
  /** Pass RE1 (Remix only, set on a battle's copies): multiplies the damage its attacks and spells deal to a hero. */
  damageScale?: number;
  /** Step B5 (Remix copies, the ATB path): the stage's factor on the enemy's attack, and on its spells' power. */
  attackScale?: number;
  spellScale?: number;
  /** Remix only (set on a battle's copies): the most a poison tick takes from it (the lesser of 5 % and this). */
  poisonCap?: number;
  /** Remix only (set on a battle's copies; remix/enemies.yaml): what the ATB clock needs to pace it. */
  atb?: import('./remix.js').EnemyAtb;
  /** Step B2: a Remix enemy copy's percentage armour and ward (absent in Classic: the classic formulas run). */
  armour?: number;
  ward?: number;
  /** Step B3b (Remix copies): the battle type, the share of an unenchanted strike it takes (spectral), and its HP
   *  before the Remix factors (a weapon's `slay` reads it). */
  remixType?: import('./remix.js').EnemyType;
  physical?: number;
  baseHp?: number;
  /** The type's word on the target line ("Black Knight: armoured"); absent for a plain enemy. */
  typeWord?: string;
  typeHint?: string;
  /** Abilities step A5 (Remix copies): its stage, the level of a hero of that stage, and whether it is a boss. */
  remixStage?: number;
  level?: number;
  remixBoss?: boolean;
  /** Step B4 (Remix copies): called to the rear line (covered while an enemy of the front stands). */
  row?: 'rear';
  /** Pass CG-4: the NES formation surprise rate of the groups it leads (default 4; openingRound.ts, D-CG8). */
  surprise?: number;
  /** The bestiary number and order: the original's spec number 1-128, or 129 on for a site boss (`baseEnemy`). */
  num?: number;
  /** The 14 pre-roster entries keep their tuned numbers (D4) and are exempt from the derived-stat rules. */
  tuned?: boolean;
  /** A fiend rematch (D1): the first battle's enemy id. Its name ends in " II" and it shares that sprite. */
  rematchOf?: string;
  /** Pass CS (docs/CLASSIC_SITES_PLAN.md D-CS8, user ruling 2026-12-06): a site boss, a named stat-scaled variant of
   *  this ordinary enemy of the original. It wears the base's sprite and size for now (the field stays when it gets its own art)
   *  and is its own top-level bestiary entry with a `num` after Chaos (129, 130, ... in site order). */
  baseEnemy?: string;
  /** One or two in-world lines for the bestiary's Info page (ASCII). */
  description?: string;
  protect?: ProtectCategory[];
  /** The spec's status weaknesses ("Poison/Stone"); shown in the Weak row. */
  statusWeak?: ProtectCategory[];
  attackStatus?: AttackStatus[];
  /** The spec's spell codes, lowercase; codes missing from spells.yaml are shown by the bestiary's `spellNames`. */
  spells?: string[];
  ai?: EnemyAi;
  specials?: EnemySpecial[];
}
