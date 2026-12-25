/**
 * The Chaos four-form fight on the Remix ATB machine (docs/REMIX_BATTLE_SYSTEM_PLAN.md 14, step B6): party S of the
 * Remix kits at stage 8 and level 40 (knight, berserker, master, white wizard, black wizard: the mode plan's five),
 * the typical and aggressive policies of the classic harness decided one action at a time, and one seeded run with its
 * counters. Call `installRemix()` first.
 */
import type { BattleCommand } from '../../src/battle/BattleCommands.js';
import { formChain } from '../../src/battle/bossForms.js';
import type { RemixBattleMachine } from '../../src/battle/remix/RemixBattleMachine.js';
import type { Character } from '../../src/entities/Character.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import type { EnemyData } from '../../src/types/index.js';
import { ENEMIES, SPELLS, enemyCopy } from './balanceData.js';
import { mulberry32 } from './battlePolicies.js';
import { chaosSeed, CHAOS_FORMS, type ChaosPolicy } from './chaosBattle.js';
import { runAtbBattle, chooseAbility } from './remixAtb.js';
import { ITEM_PLAN, STAGE_STOCK, chooseItem, type Stock } from './remixItems.js';
import { remixParty } from './remixKits.js';

const CRACK_LINE = 'The horizon groans';
const LEVEL = new Map(SPELLS.map((s) => [s.id, s.level]));
const DAMAGE = SPELLS.filter((s) => s.effect === 'damage' || s.effect === 'damage_holy').sort((a, b) => (b.power ?? 0) - (a.power ?? 0)).map((s) => s.id);
const can = (c: Character, id: string): boolean => c.getLearnedSpells().some((s) => s.spellId === id) && c.hasCharges(LEVEL.get(id) ?? 9);
const first = (c: Character, ids: string[]): string | undefined => ids.find((id) => can(c, id));

/** One hero's command: LIFE on the fallen, a party heal (typical) when two or more are under 55 %, a cure on the most
 *  hurt under 55 % (typical) or 30 % (aggressive), else the strongest damage spell with a charge, else Fight. */
export function chooseChaosAtb(m: RemixBattleMachine, id: string, policy: ChaosPolicy): BattleCommand {
  const party = m.allParty, actor = party[Number(id.split('_')[1])], target = m.livingEnemies[0];
  const pid = (c: Character): string => m.getPartyId(party.indexOf(c));
  const coming = m.waitingActions.map((q) => q.command);
  const tended = (c: Character): boolean => coming.some((q) => q?.type === 'magic' && (q.targetId === pid(c) || (!q.targetId && q.spellId?.startsWith('he'))));
  const dead = party.find((c) => c.currentHp <= 0 && !tended(c));
  const living = party.filter((c) => c.currentHp > 0);
  const hurt = [...living].sort((a, b) => a.currentHp / a.maxHp - b.currentHp / b.maxHp)[0];
  const cut = policy === 'typical' ? 0.55 : 0.3;
  const life = first(actor, ['life', 'lif2']), all = first(actor, ['hel3', 'hel2', 'heal']), one = first(actor, ['cure4', 'cure3', 'cure2', 'cure']);
  if (dead && life) return { type: 'magic', actorId: id, targetId: pid(dead), spellId: life };
  if (policy === 'typical' && all && living.filter((c) => c.currentHp < c.maxHp * 0.55).length >= 2 && !coming.some((q) => q?.spellId === all)) {
    return { type: 'magic', actorId: id, spellId: all };
  }
  if (one && hurt && hurt.currentHp < hurt.maxHp * cut && !tended(hurt)) return { type: 'magic', actorId: id, targetId: pid(hurt), spellId: one };
  // the bag (remixItems.ts; the balance pass of 2026-12-24): the aggressive player opens it later
  const item = chooseItem(m, id, living.some((c) => !!first(c, ['cure4', 'cure3', 'cure2', 'cure'])), policy === 'typical' ? ITEM_PLAN : { ...ITEM_PLAN, alone: 0.3, healer: 0.15 });
  if (item) return item;
  const nuke = first(actor, DAMAGE);
  if (nuke) return { type: 'magic', actorId: id, targetId: target.id, spellId: nuke };
  return { type: 'fight', actorId: id, targetId: target.id };
}

export interface ChaosAtbRun {
  win: boolean;
  seconds: number;
  /** Hero actions taken (lost turns left out). */
  partyTurns: number;
  /** Chaos's actions per form (the form before the action), lost turns left out. */
  acts: Map<string, number>;
  reachedF4: boolean;
  crackBeforeF4: boolean;
  formOrder: string[];
  /** Arrival turns: the action after a change was the new form's. */
  arrivals: number;
  /** Items used with success, by item id. */
  items: Map<string, number>;
}

/** `stock`: the bag (absent: stage 8's). */
export interface ChaosAtbOptions { level?: number; party?: Character[]; adjust?: (e: EnemyData) => EnemyData; maxSeconds?: number; stock?: Stock }

export function runChaosAtb(s: number, policy: ChaosPolicy, o: ChaosAtbOptions = {}): ChaosAtbRun {
  const rng = mulberry32(chaosSeed(s));
  const typed = (e: EnemyData): EnemyData => (o.adjust ?? ((x) => x))(remixEnemy(e, RemixWorld.rules));
  const root = typed(enemyCopy('chaos'));
  const forms = formChain([root], ENEMIES).map((e) => typed(structuredClone(e)));
  const run: ChaosAtbRun = { win: false, seconds: 0, partyTurns: 0, acts: new Map(), reachedF4: false, crackBeforeF4: false, formOrder: [root.id], arrivals: 0, items: new Map() };
  let crack = false, form = root.id, changed = false;
  const r = runAtbBattle(o.party ?? remixParty('S', 8, o.level ?? 40), [root], SPELLS, 'sensible', rng, {
    forms, maxSeconds: o.maxSeconds ?? 1800, stock: o.stock ?? STAGE_STOCK[8], choose: (m, id) => chooseAbility(m, id) ?? chooseChaosAtb(m, id, policy),   // abilities step A4: the knight's Break, the berserker's Shout
    onAction: (a, m) => {
      if (changed) { changed = false; if (a.isEnemy) run.arrivals++; }
      if (a.command && !a.isEnemy) run.partyTurns++;
      if (a.command && a.isEnemy) run.acts.set(form, (run.acts.get(form) ?? 0) + 1);
      if (a.messages.some((x) => x.text.startsWith(CRACK_LINE))) crack = true;
      const now = m.allEnemies[0].data.id;
      if (now === form) return;
      form = now; changed = true;
      run.formOrder.push(now);
      if (now === CHAOS_FORMS[3]) { run.reachedF4 = true; run.crackBeforeF4 = crack; }
    },
  });
  run.win = r.outcome === 'victory';
  run.seconds = r.seconds;
  run.items = r.items;
  return run;
}
