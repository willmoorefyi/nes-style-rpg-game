import type { Container } from 'pixi.js';
import type { GameEvents } from '../../core/EventBus.js';
import type { ActionResult, NextActionInfo } from '../../battle/BattleStateMachine.js';
import { attackReach, attackRise, MIN_ATTACK_REACH, type AttackReach } from './attackChoreography.js';
import { colossusAt } from './colossus/colossusProxy.js';
import { heroLead } from './heroBody.js';
import { boundsFor } from './fieldMirror.js';
import { meleeEdgeOf } from './meleeEdge.js';

/** Pure helpers of BattleAnimationController (split out to keep it under its line ceiling). */

export type ActionSound = 'battleHit' | 'battleMiss' | 'spellCast';

/** BA-9 / B11: reach to the target sprite's right edge (pass MSR: its home art's, meleeEdge.ts; else its cell's); the minimum when
 *  there is no target. U3: and from the attacker's feet row (its box's bottom) to the target's. */
export function measureReach(actor: Container, target: Container | null): AttackReach {
  if (!target) return { dx: MIN_ATTACK_REACH, dy: 0 };
  const b = boundsFor(actor, target);                // pass CL: a hero target's body, not its oversize cell (R5: in the actor's space)
  const a = boundsFor(actor, actor);
  const m = colossusAt(target)?.anchors().melee;      // a colossus: run to its melee point (CHAOS_FORMS_PLAN 4.4)
  const lead = heroLead(actor);                      // D-CL12: a lance hero leads with its spear point
  if (m) return { dx: attackReach(lead, m.x), dy: attackRise(a.y + a.height, m.y) };
  const edge = meleeEdgeOf(target);                  // pass MSR: a monster's home art edge, else its cell's
  return { dx: attackReach(lead, b.x + (edge ?? 1) * b.width), dy: attackRise(a.y + a.height, b.y + b.height) };
}

/** I3: a damaging Fight sounds a hit, a miss a miss, and a spell that really went off its cast (not when picked). */
export function emitActionSounds(info: NextActionInfo, result: ActionResult,
  emit: (event: ActionSound, data: GameEvents['battleHit']) => void): void {
  if (result.missed) emit('battleMiss', {});
  else if (info.actionType === 'fight' && result.damageEvents.some(e => !e.isHeal && e.damage > 0)) emit('battleHit', {});
  if (info.actionType === 'magic' && result.messages.some(m => m.text.startsWith(`${info.actorName} casts `) || m.text.startsWith(`${info.actorName} uses the `))) emit('spellCast', {});
}
