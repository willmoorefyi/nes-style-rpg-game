/**
 * Pass CG-4 (docs/CLASSIC_GAPS_PLAN.md 7; the NES original, DIS bank_0C plus the MECH "Ambush/Preemptive" rule): a random
 * battle may open with the party surprised (it enters no commands in round 1; the enemies act) or striking first (the
 * enemies skip round 1, and Run always succeeds in it).
 *   S = (leader agility + luck) / 8, V = rand[S, 100] + S - rate (floored at 0); V <= 10 surprised, V >= 90 first.
 * The rate is the formation's (here the highest `surprise` of its enemies, default 4: D-CG8). No-run battles (bosses,
 * scripted and guard fights) are never checked; Remix reuses this module (docs/REMIX_MODE_PLAN.md).
 */
import type { EnemyData } from '../types/index.js';

export type Opening = 'normal' | 'surprised' | 'first';

/** MECH: most formations' surprise rate. */
export const DEFAULT_SURPRISE = 4;

/** The formation's surprise rate: the highest of its enemies' (D-CG8). */
export function formationRate(enemies: readonly Pick<EnemyData, 'surprise'>[]): number {
  return enemies.reduce((m, e) => Math.max(m, e.surprise ?? DEFAULT_SURPRISE), DEFAULT_SURPRISE);
}

/** The NES roll for the leader (party slot 1). */
export function rollOpening(leader: { agility: number; luck: number }, rate: number, rng: () => number): Opening {
  const s = Math.floor((leader.agility + leader.luck) / 8);
  const lo = Math.min(s, 100);
  const v = Math.max(0, lo + Math.floor(rng() * (101 - lo)) + s - rate);
  if (v <= 10) return 'surprised';
  return v >= 90 ? 'first' : 'normal';
}

/** The line the battle opens with, after "X appeared!". */
export function openingLine(o: Opening): string | null {
  return o === 'surprised' ? 'Monsters strike first!' : o === 'first' ? 'Chance to strike first!' : null;
}

/** Round 1 of a first strike: no enemy acts. */
export const skipsEnemyTurns = (o: Opening, round: number): boolean => o === 'first' && round === 1;

/** Round 1 of a first strike: Run always succeeds (DIS `Battle_PlayerTryRun`). */
export const runAlwaysSucceeds = (o: Opening, round: number): boolean => o === 'first' && round === 1;

/** The opening of a battle: only a random encounter that can be run from rolls (no boss, scripted or guard fight). */
export function openingFor(random: boolean, canRun: boolean, leader: { agility: number; luck: number } | undefined,
  enemies: readonly Pick<EnemyData, 'surprise'>[], rng: () => number): Opening {
  if (!random || !canRun || !leader) return 'normal';
  return rollOpening(leader, formationRate(enemies), rng);
}
