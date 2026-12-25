/** The combat records of enemies and spells (split out of types/index.ts by pass TD, docs/TECH_DEBT_PLAN.md W4; index.ts re-exports it). */
import type { ElementalProfile } from '../battle/Elements.js';
import type { ClassicSpellFields } from './classic.js';
import type { StatBlock } from './content.js';
import type { EnemyRosterFields } from './enemyRoster.js';

/** Boss phase: HP-threshold behavior change */
export interface BossPhase {
  hpThreshold: number; // percentage, e.g. 0.5 = below 50% HP
  patternId: string;   // identifies which BossPattern to switch to
  message?: string;    // e.g. "Lich's form shifts!"
  /** Overrides applied once the phase is crossed (B1): hits per attack, and the attack number. */
  hits?: number;
  attack?: number;
  /** `heavy` from this phase on (ROSTER_PLAN 7.2; validated, played by the boss rigs that need it). */
  attackAnim?: 'heavy';
  /** A form phase (CHAOS_FORMS_PLAN 2.2): reaching the threshold re-points the instance to this enemy id. */
  form?: string;
  /** The transformation interlude id (battle-interludes.yaml) a form phase plays. */
  interlude?: string;
  /** A form phase only: the new form acts at once after a change reached by an action (CHAOS_FIX_PLAN 2.4 M6). */
  arrivalTurn?: true;
}

/** Enemy combat numbers (the original). The optional ones default to accuracy 0, evade 0, hits 1, crit 1 (out of 200). */
export interface EnemyCombatStats {
  attack: number;
  /** Absorb: subtracted from each hit. */
  defense: number;
  magicDefense: number;
  /** Hit% added to the 168 base of the hit roll. */
  accuracy?: number;
  evade?: number;
  /** Hits per attack. */
  hits?: number;
  /** Critical chance out of 200. */
  crit?: number;
}

export interface EnemyData extends EnemyRosterFields {
  id: string;
  name: string;
  stats: StatBlock & EnemyCombatStats;
  xpReward: number;
  goldReward: number;
  sprite: string;
  weakness?: string;
  resist?: string;
  elementalProfile?: ElementalProfile;
  bossPhases?: BossPhase[];
  /** Enemy family/race for spell targeting (e.g., 'undead' for HARM) */
  family?: string;
  /** Size category for grid layout: small (1x1), large (2x2), boss (fills screen) */
  size?: 'small' | 'large' | 'huge' | 'boss' | 'titan';
  /** How its Fight reaches the party: `melee` travels to the target (missing means melee), `ranged` attacks in place. */
  attack?: 'melee' | 'ranged';
  /** A ranged attack's effect id (`attacks` in assets/data/spell-effects.yaml). */
  attackEffect?: string;
  /** `heavy`: the raised overhead blow (Garland, the lich). */
  attackAnim?: 'heavy';
  /** A heavy attacker's tint pulse in the raised hold, "#rrggbb" (default #ffb0b0; lighter on pale art, the lich). */
  pulseTint?: string;
  /** The battle track of a fight this enemy is in (an id of audio-manifest.json; battleMusic.ts). Missing: `boss` or `battle`. */
  music?: string;
  /** A boss form record (CHAOS_FORMS_PLAN 2.2, 3.6): the id of the battle's first form. Such records have no `num`. */
  formOf?: string;
  /** A colossus form (ColossusView): its art id in assets/sprites/colossus.json. */
  colossus?: string;
  /** Colossus layer frames that differ from the art's rest (F4: `{core: open}`). */
  colossusVariant?: Record<string, string>;
  /** F3's slam (R9): one physical attack on `targets` (2) different living heroes; only on colossus records. */
  slam?: { targets: number };
}


/** The spell schools and targetings, in the order the validator's messages list them. */
export const SPELL_TYPES = ['white', 'black'] as const;
export type SpellType = (typeof SPELL_TYPES)[number];
export const SPELL_TARGETINGS = ['single', 'all', 'self', 'single_ally', 'all_allies'] as const;
export type SpellTargeting = (typeof SPELL_TARGETINGS)[number];

export interface SpellData extends ClassicSpellFields {
  id: string;
  name: string;
  level: number;
  type: SpellType;
  effect: string;
  targeting: SpellTargeting;
  description: string;
  power?: number;
  element?: string;
  /** If set, spell only affects enemies with this family (e.g., 'undead' for HARM) */
  targetFamily?: string;
  /** Added to the 148 base of the connect / status roll; missing means 24 (the original). */
  accuracy?: number;
  /** Shop price; when missing, the per-level price table applies. */
  price?: number;
}
