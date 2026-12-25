/**
 * The Remix ATB balance harness (docs/REMIX_ATB_CORE_PLAN.md 2): one battle on the real `RemixBattleMachine`, headless,
 * stepping from event to event. A ready hero is given a command at once (menu time is zero: Wait behaviour), by a
 * policy that decides one action at a time (the classic policies decide a whole round).
 */
import type { BattleCommand } from '../../src/battle/BattleCommands.js';
import { readAtbRules } from '../../src/battle/remix/atbRules.js';
import { RemixBattleMachine } from '../../src/battle/remix/RemixBattleMachine.js';
import type { StagedAction } from '../../src/battle/remix/remixTurn.js';
import type { Opening } from '../../src/battle/openingRound.js';
import type { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import type { EnemyData, SpellData } from '../../src/types/index.js';
import { swing } from './remixKits.js';
import { chooseSkilled } from './remixSkilled.js';
import { chooseItem, type ItemPlan, type Stock } from './remixItems.js';
import type { AbilityEffect, AtbRules } from '../../src/types/remix.js';

/** `skilled` (abilities step A3): a boss fight played with the mages' strongest spells (`remixSkilled.ts`). `guarded`
 *  (step A1): `skilled`, and a hero under 40 % HP that would Fight defends while a living ally can still heal it. */
export type AtbPolicy = 'careless' | 'sensible' | 'guarded' | 'skilled';
const RUSE_MIN_ENEMY_HP = 40;
const knows = (c: Character, id: string): boolean => c.getLearnedSpells().some((s) => s.spellId === id);

/** The rules in force (the Remix world must be installed and applied). */
export function atbRules(): AtbRules { return readAtbRules(RemixWorld.atb); }

/** One hero's command now: the classic `sensible` policy, decided for this hero alone from the field as it stands. */
/** Abilities step A4 (plan 6.5): Break on the largest foe while it has armour 20 or more, room for a stack and three of
 *  the hero's swings of life left; Shout when two or more enemies live with more than ten of the
 *  hero's swings of life between them and the party's aim is not raised. */
/** Rage is worth its turn when the enemies have this many of the hero's swings left. */
const RAGE_SWINGS = 10;

export function chooseAbility(m: RemixBattleMachine, id: string, only?: readonly AbilityEffect[]): BattleCommand | null {
  const actor = m.allParty[Number(id.split('_')[1])];
  for (const a of m.abilities.of(actor.classData.id)) {
    if (m.abilities.turnsLeft(id, a.id) > 0 || (only && !only.includes(a.effect))) continue;
    const big = [...m.livingEnemies].sort((x, y) => y.currentHp - x.currentHp)[0];
    if (a.effect === 'break' && big && (big.data.armour ?? 0) >= 20 && m.abilities.breakStacks(big.id) < (a.stacks ?? 1) && big.currentHp > 3 * swing(actor, big.data.armour)) {
      return { type: 'ability', actorId: id, abilityId: a.id, targetId: big.id };
    }
    const life = m.livingEnemies.reduce((sum, e) => sum + e.currentHp, 0);
    const small = Math.min(...m.livingEnemies.map((e) => e.currentHp));   // the Fight goes to the weakest: a banked strike must not be wasted on it
    if (a.effect === 'shout' && m.livingEnemies.length >= 2 && m.abilities.aimOf(id) === 0 && life > 10 * swing(actor)) return { type: 'ability', actorId: id, abilityId: a.id };
    // step A4b: Rage in a long fight, once; Focus while healthy and the weakest enemy would outlive the banked strike, up to the bank; Burst on a full bank; Sentinel when
    // two allies are low
    const use: BattleCommand = { type: 'ability', actorId: id, abilityId: a.id };
    if (a.passive || m.abilityBlock(id, a.id) !== null) continue;
    if (a.effect === 'rage' && life > RAGE_SWINGS * swing(actor)) return use;
    if (a.effect === 'focus' && m.marks.focusStacks(id) < (a.stacks ?? 1) && actor.currentHp >= actor.maxHp * 0.7 && small > (1 + (a.power ?? 0)) * swing(actor)) return use;
    if (a.effect === 'burst' && big && m.marks.focusStacks(id) >= 3) return { ...use, targetId: big.id };
    // step A5: Steal once from each enemy that has something while none is nearly down; Assassinate the strongest
    // non-boss it can kill, else the boss; Aim at an evasive or rear target; Barrage at three or more; Steady before
    // a shot at armour
    const foes = m.livingEnemies;
    if (a.effect === 'steal') {
      const mark = foes.find((e) => !m.abilities.wasRobbed(e.id) && !e.data.remixBoss);
      if (mark && !!RemixWorld.rules?.battle?.steal && foes.every((e) => e.currentHp >= e.data.stats.hp * 0.3)) return { ...use, targetId: mark.id };
    }
    if (a.effect === 'assassinate' && big) {
      const prey = [...foes].filter((e) => !e.data.remixBoss && !e.data.protect?.includes('death') && (e.data.level ?? 0) <= actor.level).sort((x, y) => y.currentHp - x.currentHp)[0];
      if (prey && prey.currentHp > 2 * swing(actor)) return { ...use, targetId: prey.id };
      if (big.data.remixBoss) return { ...use, targetId: big.id };
    }
    if (a.effect === 'aim') {
      const hard = foes.find((e) => (e.data.stats.evade ?? 0) >= 40 || m.rows.enemy(e) === 'rear');
      if (hard) return { ...use, targetId: hard.id };
    }
    if (a.effect === 'barrage' && foes.length >= 3) return use;
    // step A5b: Rounds once: the element that does most to the enemies by their HP (weak x1.5, resisted x0.5), when it
    // is worth a tenth more than a plain shot
    if (a.effect === 'rounds' && !m.abilities.roundOf(id) && life > 6 * swing(actor)) {
      const mult = (e: (typeof foes)[number], c: string): number => {
        const p = e.data.elementalProfile;
        if (e.data.weakness === c || p?.weaknesses?.some((x) => x === c)) return 1.5;
        return e.data.resist === c || p?.resistances?.some((x) => x === c) || p?.immunities?.some((x) => x === c) ? 0.5 : 1;
      };
      const score = (c: string): number => foes.reduce((sum, e) => sum + e.currentHp * mult(e, c), 0) / life;
      const pick = [...(a.choices ?? [])].sort((x, y) => score(y) - score(x))[0];
      if (pick && score(pick) >= 1.1) return { ...use, abilityChoice: pick };
    }
    // (the shot goes to the weakest enemy, which must outlive a plain shot or the steadied one is wasted)
    const weakest = foes.length > 0 ? foes.reduce((x, y) => (x.currentHp <= y.currentHp ? x : y)) : undefined;
    if (a.effect === 'steady' && weakest && (weakest.data.armour ?? 0) >= 30 && weakest.currentHp > 2 * swing(actor, weakest.data.armour)) return use;
    if (a.effect === 'sentinel' && m.allParty.filter((c) => c !== actor && c.currentHp > 0 && c.currentHp < c.maxHp * 0.4).length >= 2) return use;
  }
  return null;
}

export function chooseCommand(m: RemixBattleMachine, id: string, policy: AtbPolicy, rng: () => number, abilities: boolean | readonly AbilityEffect[] = true, plan?: ItemPlan): BattleCommand {
  const party = m.allParty, living = m.livingEnemies;
  const actor = party[Number(id.split('_')[1])];
  const waiting = m.waitingActions.map((q) => q.command);
  if (policy !== 'careless' && abilities) {
    const use = chooseAbility(m, id, abilities === true ? undefined : abilities);
    if (use) return use;
  }
  if (policy === 'skilled' || policy === 'guarded') {
    const c = chooseSkilled(m, id, true, plan), me = m.allParty[Number(id.split('_')[1])];
    const healer = m.allParty.some((x) => x !== me && x.currentHp > 0 && !!x.classData.mp && x.getLearnedSpells().some((l) => l.spellId.startsWith('cur')) && x.hasCharges(1));
    return policy === 'guarded' && c.type === 'fight' && m.marks.canDefend && me.currentHp < me.maxHp * 0.25 && healer ? { type: 'defend', actorId: id } : c;
  }
  if (policy === 'careless') return { type: 'fight', actorId: id, targetId: living[Math.floor(rng() * living.length)].id };
  const focus = [...living].sort((a, b) => a.currentHp - b.currentHp)[0];
  const biggest = [...living].sort((a, b) => b.currentHp - a.currentHp)[0];
  const hurt = party.filter((c) => c.currentHp > 0).sort((a, b) => a.currentHp / a.maxHp - b.currentHp / b.maxHp)[0];
  const hurtId = m.getPartyId(party.indexOf(hurt));
  // a heal already on its way to the hurt hero counts (the round-shaped policy saw every hero's choice at once)
  const tended = waiting.some((c) => c && c.targetId === hurtId && (c.spellId === 'cure' || c.itemId === 'potion'));
  if (knows(actor, 'cure') && actor.hasCharges(1) && hurt.currentHp < hurt.maxHp * 0.5 && !tended) {
    return { type: 'magic', actorId: id, targetId: hurtId, spellId: 'cure' };
  }
  if (knows(actor, 'ruse') && actor.hasCharges(1) && actor.getBuffAmount('evade') === 0 && biggest.currentHp > RUSE_MIN_ENEMY_HP) {
    return { type: 'magic', actorId: id, spellId: 'ruse' };
  }
  if ((knows(actor, 'lit') || knows(actor, 'fire')) && actor.hasCharges(1) && biggest.currentHp > 12) {
    return { type: 'magic', actorId: id, targetId: biggest.id, spellId: knows(actor, 'lit') ? 'lit' : 'fire' };
  }
  // the bag (remixItems.ts): a potion on a hero in danger, sooner when no CURE is left
  const item = chooseItem(m, id, party.some((c) => c.currentHp > 0 && knows(c, 'cure') && c.hasCharges(1)), plan);
  if (item) return item;
  return { type: 'fight', actorId: id, targetId: focus.id };
}

export interface AtbRun {
  outcome: string;
  /** Battle seconds. */
  seconds: number;
  machine: RemixBattleMachine;
  /** Actions taken (lost turns left out) by battle id. */
  actions: Map<string, number>;
  /** Battle seconds each combatant was in play (alive, not stone), by battle id. */
  inPlay: Map<string, number>;
  /** The share of battle time an action was on stage. */
  busy: number;
  /** Mean seconds between a gauge filling and its action taking the stage. */
  wait: number;
  log: string[];
  /** Items used with success, by item id (a refused or failed use is not one). */
  items: Map<string, number>;
}

export interface AtbOptions {
  potions?: number;
  /** The bag (`STAGE_STOCK` of remixItems.ts); `potions` adds to it. `plan`: the item step's thresholds. */
  stock?: Stock; plan?: ItemPlan;
  opening?: Opening; maxSeconds?: number; canRun?: boolean; rules?: AtbRules;
  /** Step B6: the form records the battle can reach; a policy of the caller's; each action as it takes the stage. */
  forms?: EnemyData[];
  choose?: (m: RemixBattleMachine, id: string) => BattleCommand;
  /** Abilities step A4: false turns the policy's abilities off, a list keeps only those effects (the bands compare). Default on. */
  abilities?: boolean | readonly AbilityEffect[];
  onAction?: (a: StagedAction, m: RemixBattleMachine) => void;
}

export function runAtbBattle(party: Character[], enemies: EnemyData[], spells: SpellData[], policy: AtbPolicy, rng: () => number,
  opts: AtbOptions = {}): AtbRun {
  const inventory = new Inventory();
  if (opts.potions) inventory.add('potion', opts.potions);
  for (const [item, n] of Object.entries(opts.stock ?? {})) if (n) inventory.add(item, n);
  const m = new RemixBattleMachine({ party, enemies, spells, inventory, canRun: opts.canRun ?? false, opening: opts.opening, forms: opts.forms },
    opts.rules ?? atbRules(), rng);
  m.startBattle();
  m.begin();
  const actions = new Map<string, number>(), inPlay = new Map<string, number>(), fullAt = new Map<string, number>(), log: string[] = [], items = new Map<string, number>();
  const ids = [...party.map((_, i) => m.getPartyId(i)), ...m.allEnemies.map((e) => e.id)];
  let staged = 0, waited = 0, started = 0;
  const max = opts.maxSeconds ?? 900;
  while (!m.isOver && m.clock.time < max) {
    if (m.livingEnemies.length > 0) for (const id of [...m.ready]) m.submit(opts.choose ? opts.choose(m, id) : chooseCommand(m, id, policy, rng, opts.abilities ?? true, opts.plan));
    for (const id of ids) if (m.clock.isFull(id) && !fullAt.has(id) && m.stage?.action.actorId !== id) fullAt.set(id, m.clock.time);
    const dt = m.untilNext();
    if (!Number.isFinite(dt)) break;
    const before = m.clock.time;
    for (const id of ids) if (Number.isFinite(m.clock.fillSeconds(id))) inPlay.set(id, (inPlay.get(id) ?? 0) + dt);
    const a = m.update(dt);
    if (m.clock.time === before) break;   // nothing moves (every gauge held): a defect, reported as a timeout
    if (!a) continue;
    opts.onAction?.(a, m);
    staged += a.seconds;
    waited += m.clock.time - (fullAt.get(a.actorId) ?? m.clock.time);
    started++;
    fullAt.delete(a.actorId);
    const used = a.command?.type === 'item' && a.kind !== 'lost' ? a.command.itemId : undefined;
    if (used) items.set(used, (items.get(used) ?? 0) + 1);
    if (a.command) actions.set(a.actorId, (actions.get(a.actorId) ?? 0) + 1);
    log.push(...a.messages.map((x) => x.text));
  }
  const seconds = m.clock.time;
  return { outcome: m.outcome ?? 'timeout', seconds, machine: m, actions, inPlay, busy: seconds > 0 ? staged / seconds : 0,
    wait: started > 0 ? waited / started : 0, log, items };
}
