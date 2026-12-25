/**
 * Pass CG-6 (docs/CLASSIC_GAPS_PLAN.md 9; the NES original, DIS bank_0F `MapPoisonDamage`): a poisoned member loses 1 HP per
 * completed step and never drops below 1. It applies on every standard map (towns, castles, dungeons) and, on the world
 * map, only on foot: never in the canoe, the ship or the airship. No message, as on the NES; the HP bar shows it.
 */
import type { Character } from '../entities/Character.js';
import type { FieldMode } from '../types/index.js';

/** One completed step: returns the members it hurt. */
export function stepPoison(party: readonly Character[], onWorldMap: boolean, mode: FieldMode): Character[] {
  if (onWorldMap && mode !== 'walking') return [];
  const hurt: Character[] = [];
  for (const c of party) {
    if (c.currentHp <= 1 || c.statusTracker.has('death') || c.statusTracker.has('stone')) continue;
    if (!c.statusTracker.has('poison')) continue;
    c.currentHp -= 1;
    hurt.push(c);
  }
  return hurt;
}
