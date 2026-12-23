/**
 * Pass RE1 (docs/REMIX_ENGINE_PLAN.md 3, D-RX46): the Remix battle multipliers. Enemy records are scaled as copies
 * (a damage scale read where an enemy's attack or spell hurts a hero), never in the shared cache, so a retry is not
 * scaled twice; XP and gold are one product with the Boosts, rounded once by the battle. Steps B2 and B3b
 * (docs/REMIX_BATTLE_PLAN.md 3): the copy's HP by its stage and its battle type's armour, ward, HP, evade and hits.
 */
import type { EnemyData } from '../../types/index.js';
import type { ByStage, EnemyType, EnemyTypeRule, RemixRules } from '../../types/remix.js';
import { RemixWorld } from './RemixWorld.js';

/** A type number at `stage`: itself, or linear from its stage-1 value to its stage-8 value, rounded. */
export function atStage(v: ByStage | undefined, stage: number): number {
  if (v === undefined) return 0;
  return typeof v === 'number' ? v : Math.round(v[0] + ((v[1] - v[0]) * (Math.min(8, Math.max(1, stage)) - 1)) / 7);
}

export function remixEnemy(e: EnemyData, rules: RemixRules | null): EnemyData {
  if (!rules) return e;
  const atb = RemixWorld.enemyAtb(e.id);
  const b = rules.battle;
  const base = { ...e, damageScale: rules.enemyDamage, poisonCap: rules.enemyPoisonCap, ...(atb ? { atb } : {}),
    ...(atb?.row ? { row: atb.row } : {}), ...(atb?.ranged ? { attack: 'ranged' as const } : {}) };
  if (!b || !atb) return { ...base, stats: { ...e.stats, hp: Math.ceil(e.stats.hp * rules.enemyHp) } };
  return typedEnemy(base, atb.type ?? 'plain', atb.stage, !!atb.boss, rules);
}

/** `e` as an enemy of `type` at `stage` (step B3b): a boss keeps its own HP table; a random enemy's stage factor is
 *  multiplied by its type's. */
export function typedEnemy(e: EnemyData, type: EnemyType, stage: number, boss: boolean, rules: RemixRules): EnemyData {
  const b = rules.battle;
  if (!b) return e;
  const t: EnemyTypeRule = b.types[type];
  const own = e.atb;   // step B6: an enemy's own factors (the Chaos forms)
  const hp = (boss ? b.bossHp[stage] ?? rules.enemyHp : (b.enemyHp[stage] ?? rules.enemyHp) * t.hp) * (own?.hp ?? 1);
  const more = t.hitsFrom !== undefined && stage >= t.hitsFrom ? 1 : 0;
  const h = b.heroes;   // step B5: the stage's factors on what the enemy deals (the ATB path; `damageScale` stays for the turn-based one)
  const scales = h ? { attackScale: ((boss ? h.bossAttack?.[stage] : undefined) ?? h.enemyAttack[stage] ?? 1) * (own?.attack ?? 1),
    spellScale: ((boss ? h.bossSpell?.[stage] : undefined) ?? h.enemySpell[stage] ?? 1) * (own?.spell ?? 1) } : {};
  return {
    ...e,
    stats: { ...e.stats, hp: Math.ceil(e.stats.hp * hp), evade: (e.stats.evade ?? 0) + atStage(t.evade, stage), hits: (e.stats.hits ?? 1) + more },
    armour: atStage(t.armour, stage), ward: atStage(t.ward, stage), remixType: type, baseHp: e.stats.hp, ...scales,
    remixStage: stage, remixBoss: boss, ...(b.stageLevel?.[stage] !== undefined ? { level: b.stageLevel[stage] } : {}),
    ...(t.physical !== undefined ? { physical: t.physical } : {}), ...(t.word ? { typeWord: t.word } : {}), ...(t.hint ? { typeHint: t.hint } : {}),
  };
}

/** The flag that records a type's hint as said. */
export const typeMetFlag = (type: string): string => `remix_type_met_${type}`;

/**
 * Step B3b (the player's view): the hints of the types in `enemies` that this save has not met, in formation order;
 * each is marked as met. Empty in Classic.
 */
export function newTypeHints(enemies: readonly EnemyData[], rules: RemixRules | null, flags: { has(flag: string): boolean; set(flag: string): void }): string[] {
  const types = rules?.battle?.types;
  if (!types) return [];
  const out: string[] = [];
  for (const e of enemies) {
    const hint = e.remixType ? types[e.remixType].hint : undefined;
    if (!e.remixType || !hint || flags.has(typeMetFlag(e.remixType))) continue;
    flags.set(typeMetFlag(e.remixType));
    out.push(hint);
  }
  return out;
}

export function remixRewards<B extends { xp: number; gold: number }>(boosts: B, rules: RemixRules | null): B {
  return rules ? { ...boosts, xp: boosts.xp * rules.xp, gold: boosts.gold * rules.gold } : boosts;
}
