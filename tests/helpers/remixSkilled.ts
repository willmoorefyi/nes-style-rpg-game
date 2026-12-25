/**
 * The `skilled` ATB policy (docs/REMIX_ABILITIES_PLAN.md 15): a boss fight played with everything the party has. The
 * mages cast the strongest spell their MP pays for (LIFE on the fallen, a party heal when two are hurt, a cure on the
 * most hurt, else damage on the largest foe); the bag is used as `remixItems.ts` says (a Phoenix Down, a potion on a
 * hero in danger, an Ether for a dry mage); the rest Fight the weakest foe. `sensible` (level-1 spells only) stays the policy of a random fight, where MP is saved.
 */
import type { BattleCommand } from '../../src/battle/BattleCommands.js';
import type { RemixBattleMachine } from '../../src/battle/remix/RemixBattleMachine.js';
import type { Character } from '../../src/entities/Character.js';
import { SPELLS } from './balanceData.js';
import { chooseItem, type ItemPlan } from './remixItems.js';

const BY_LEVEL = [...SPELLS].sort((a, b) => b.level - a.level);
const DAMAGE = BY_LEVEL.filter((s) => s.effect === 'damage' || s.effect === 'damage_holy');
const HEAL_ONE = BY_LEVEL.filter((s) => s.effect === 'heal' && s.targeting === 'single_ally');
const HEAL_ALL = BY_LEVEL.filter((s) => s.effect === 'heal' && s.targeting === 'all_allies');
const LIFE = BY_LEVEL.filter((s) => s.effect === 'revive');
const best = (c: Character, list: typeof SPELLS): string | undefined =>
  list.find((s) => c.getLearnedSpells().some((l) => l.spellId === s.id) && c.hasCharges(s.level))?.id;

/** `heals` false: nobody casts a heal or LIFE (the party lives on its items; the sustain invariant of step A3). */
export function chooseSkilled(m: RemixBattleMachine, id: string, heals = true, plan?: ItemPlan): BattleCommand {
  const party = m.allParty, actor = party[Number(id.split('_')[1])];
  const pid = (c: Character): string => m.getPartyId(party.indexOf(c));
  const coming = m.waitingActions.map((q) => q.command).filter((c): c is BattleCommand => !!c);
  const tended = (c: Character): boolean => coming.some((q) => (q.type === 'magic' || q.type === 'item') && (q.targetId === pid(c) || (q.type === 'magic' && !q.targetId && HEAL_ALL.some((s) => s.id === q.spellId))));
  const living = party.filter((c) => c.currentHp > 0);
  const hurt = [...living].sort((a, b) => a.currentHp / a.maxHp - b.currentHp / b.maxHp)[0];
  const share = hurt.currentHp / hurt.maxHp;
  const fallen = party.find((c) => c.currentHp <= 0 && !tended(c));
  const life = heals ? best(actor, LIFE) : undefined, all = heals ? best(actor, HEAL_ALL) : undefined, one = heals ? best(actor, HEAL_ONE) : undefined;
  if (fallen && life) return { type: 'magic', actorId: id, targetId: pid(fallen), spellId: life };
  if (all && living.filter((c) => c.currentHp < c.maxHp * 0.55).length >= 2 && !coming.some((q) => q.spellId === all)) return { type: 'magic', actorId: id, spellId: all };
  if (one && share < 0.5 && !tended(hurt)) return { type: 'magic', actorId: id, targetId: pid(hurt), spellId: one };
  const healer = heals && living.some((c) => !!best(c, HEAL_ONE) || !!best(c, HEAL_ALL));
  const item = chooseItem(m, id, healer, plan);
  if (item) return item;
  const foes = m.livingEnemies;
  const nuke = best(actor, DAMAGE);
  if (nuke) return { type: 'magic', actorId: id, targetId: [...foes].sort((a, b) => b.currentHp - a.currentHp)[0].id, spellId: nuke };
  return { type: 'fight', actorId: id, targetId: [...foes].sort((a, b) => a.currentHp - b.currentHp)[0].id };
}
