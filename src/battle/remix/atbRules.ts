/**
 * The Remix ATB clock's numbers (docs/REMIX_ATB_CORE_PLAN.md 1; assets/data/remix/atb.yaml): the checked read of the
 * file, a combatant's pace, and an action's time on stage. Pure.
 */
import type { EnemyData } from '../../types/index.js';
import type { AtbRules, StageKind } from '../../types/remix.js';

export const STAGE_KINDS: readonly StageKind[] = ['heroFight', 'enemyFight', 'single', 'revive', 'all', 'special', 'lost', 'run'];
export const FRAMES_PER_SECOND = 60;

const positive = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v) && v > 0;

/** The file as rules; throws on a missing or non-positive number (Remix then runs its battles on the classic machine). */
export function readAtbRules(raw: unknown): AtbRules {
  const r = raw as Partial<AtbRules> | null;
  const bad = (what: string): never => { throw new Error(`remix/atb.yaml: ${what}`); };
  if (!r || typeof r !== 'object') return bad('not a record');
  for (const k of ['busy', 'meanStage', 'paceExp', 'openingMax'] as const) if (!positive(r[k])) bad(`${k} must be a positive number`);
  for (const k of ['fill', 'personal'] as const) {
    const c = r[k];
    if (!c || !positive(c.min) || !positive(c.max) || c.min > c.max) bad(`${k} needs min <= max`);
  }
  for (const k of ['haste', 'slow'] as const) if (!r[k] || !positive(r[k]?.rate) || !positive(r[k]?.seconds)) bad(`${k} needs rate and seconds`);
  for (let s = 1; s <= 8; s++) if (!positive(r.ref?.[s])) bad(`ref has no stage ${s}`);
  for (const k of STAGE_KINDS) if (!positive(r.stage?.[k]?.frames)) bad(`stage.${k} needs frames`);
  return r as AtbRules;
}

/** A hero's pace: agility compressed, so twice the agility is about 1.37 times the turns. */
export function heroPace(agility: number, rules: AtbRules): number {
  return Math.max(1, agility) ** rules.paceExp;
}

/**
 * An enemy's pace (1.1): it keeps pace with the heroes of its own stage (`ref`), a little faster or slower by its own
 * agility against its stage's median; a boss by its `tempo` alone. An enemy with no ATB facts paces as a hero would.
 */
export function enemyPace(data: Pick<EnemyData, 'atb' | 'stats'>, rules: AtbRules): number {
  const atb = data.atb;
  if (!atb) return heroPace(data.stats.agility, rules);
  const ref = rules.ref[atb.stage] ** rules.paceExp;
  if (atb.boss) return ref * (atb.tempo ?? 1);
  const own = Math.min(rules.personal.max, Math.max(rules.personal.min, data.stats.agility / Math.max(1, atb.median)));
  return ref * own ** rules.paceExp;
}

/** An action's time on stage in seconds: the kind's frames, plus `perHit` for each hit after the first up to `max`. */
export function stageSeconds(rules: AtbRules, kind: StageKind, hits = 1): number {
  const row = rules.stage[kind];
  const frames = row.frames + (row.perHit ?? 0) * Math.max(0, hits - 1);
  return Math.min(frames, row.max ?? Infinity) / FRAMES_PER_SECOND;
}
