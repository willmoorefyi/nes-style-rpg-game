import type { StatusEffect, StatusTracker } from './StatusEffects.js';

/** Wake roll after a lost turn: wakes if rand(0..80) < current HP (classic-style, ≈). */
const WAKE_ROLL_RANGE = 81;

/** One combatant, party member or enemy, as the status tick sees it. */
export interface TickSubject {
  name: string;
  maxHp: number;
  tracker: StatusTracker;
  getHp(): number;
  setHp(hp: number): void;
  /** Message suffix when poison kills ("defeated!" for enemies, "fell!" for the party). */
  fallText: string;
  /** A party member: the NES hero recovery rolls (pass CG-1, N4). */
  isParty?: boolean;
  /** Remix (pass RE1 follow-up): the most a poison tick takes from an enemy. */
  poisonCap?: number;
}

/** Pass CG-1 (N4; DIS `Battle_PlayerTryUnstun`): a paralysed hero recovers with 25 % on each of its turns. */
export const HERO_UNSTUN_CHANCE = 0.25;

/**
 * Whether a helpless actor shakes it off after its lost turn. Heroes use the NES rolls (DIS `Battle_PlayerTryWakeup`,
 * `TryUnstun`): asleep, wakes if rand(0..80) < max HP; paralysed, 25 %. Enemies keep the current-HP roll (the NES
 * enemy sleep always wakes at once, a bug: D-CG2).
 */
function recovers(s: TickSubject, rng: () => number): boolean {
  if (!s.isParty) return rollWake(s.getHp(), rng);
  return s.tracker.has('sleep') ? rollWake(s.maxHp, rng) : rng() < HERO_UNSTUN_CHANCE;
}

/**
 * A change the view presents only once its line shows (re-test A, D): until `line` is on screen the actor `actorId`
 * still shows `hp` and `statuses` (a sleeper keeps SLP until "X wakes up!"; poison damage lands with its own line).
 */
export interface PresentHold {
  line: { text: string };
  actorId: string;
  hp: number;
  statuses: StatusEffect[];
}

/** What the start of a turn decided: whether the actor acts, and the poison damage owed at the end of the turn. */
export interface TurnStart {
  canAct: boolean;
  poison: number;
  /** Poison wore off with this turn's tick (it still hurts once: the tick computed the damage before the expiry). */
  poisonExpired: boolean;
}

/** True when a helpless (asleep / paralysed) actor shakes it off: rand(0..80) < current HP. */
export function rollWake(currentHp: number, rng: () => number): boolean {
  return Math.floor(rng() * WAKE_ROLL_RANGE) < currentHp;
}

/**
 * E1 lookahead, no RNG and no state change: true when the next `startTurn` is certain to end the turn: sleep / stun /
 * stone (skipTurn is decided before a status expires, so one turn left still skips). Fear is a roll at tick time and
 * is not a certain loss. Re-test A: poison hurts at the END of the turn, so even lethal poison never costs the turn
 * (the actor acts, then falls to the poison) and is not counted here.
 */
export function losesTurn(s: Pick<TickSubject, 'tracker' | 'getHp'>): boolean {
  if (s.getHp() <= 0) return false;
  const t = s.tracker;
  return t.has('sleep') || t.has('stun') || t.has('stone');
}

/**
 * Start-of-turn tick (durations count down here). A sleeping or paralysed actor loses the turn and then may wake
 * (damage never wakes, as in the original); fear skips half the time. Poison is owed, not applied: `endTurn` applies it.
 */
export function startTurn(s: TickSubject, rng: () => number, say: (text: string) => void): TurnStart {
  if (s.getHp() <= 0) return { canAct: false, poison: 0, poisonExpired: false };
  const result = s.tracker.tick(s.maxHp);
  const owed = { poison: Math.min(result.damage, s.poisonCap ?? Infinity), poisonExpired: result.expired.includes('poison') };
  if (result.skipTurn) {
    const helpless = s.tracker.isHelpless();
    say(`${s.name} is ${s.tracker.has('sleep') ? 'asleep' : 'stunned'}!`);
    if (helpless && recovers(s, rng)) {
      s.tracker.remove('sleep');
      s.tracker.remove('stun');
      say(`${s.name} wakes up!`);
    }
    return { canAct: false, ...owed };
  }
  if (s.tracker.has('fear') && rng() < 0.5) {
    say(`${s.name} is trembling with fear!`);
    return { canAct: false, ...owed };
  }
  return { canAct: true, ...owed };
}

/**
 * End-of-turn poison, after the action (or the lost turn), console-RPG style: the damage `startTurn` computed, unless the actor
 * fell or was cured meanwhile (an Antidote on themselves). Returns false when the actor is down.
 */
export function endTurn(s: TickSubject, start: TurnStart, say: (text: string) => void): boolean {
  if (s.getHp() <= 0) return false;
  if (start.poison <= 0 || !(s.tracker.has('poison') || start.poisonExpired)) return true;
  s.setHp(Math.max(0, s.getHp() - start.poison));
  say(`${s.name} takes ${start.poison} poison damage!`);
  if (s.getHp() > 0) return true;
  say(`${s.name} ${s.fallText}`);
  return false;
}

/** The statuses on a tracker now (a hold's snapshot). */
export const statusList = (t: StatusTracker): StatusEffect[] => t.getAll().map((e) => e.effect);
