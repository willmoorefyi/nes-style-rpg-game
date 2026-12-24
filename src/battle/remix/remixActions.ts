/**
 * Resolving one Remix action (docs/REMIX_ATB_CORE_PLAN.md 2): Fight, Magic, Item and Run through the classic
 * functions, and the two things Remix does its own way: FAST and SLOW act on the clock (Haste and Slow) instead of the
 * hit multiplier, and Run is certain inside a first strike's window. Returns the kind of action the stage plays.
 */
import type { Character } from '../../entities/Character.js';
import type { Inventory } from '../../entities/Inventory.js';
import type { SpellData } from '../../types/index.js';
import { ItemEffects } from '../../systems/ItemEffects.js';
import { calculateRunChance, type BattleCommand } from '../BattleCommands.js';
import { enemyHits, partyHits, partyMagicDefense } from '../CombatStats.js';
import { castConfusedFire } from '../confusion.js';
import { DEFAULT_SPELL_ACCURACY, statusHits } from '../DamageFormula.js';
import { castLine, chargeStops, silenceStops } from '../itemCast.js';
import { guardFor } from './abilities/guard.js';
import { GUNS } from './abilities/strike.js';
import { resolveAbility } from './remixAbilities.js';
import { one, type Played } from './remixPlayed.js';
export type { Played } from './remixPlayed.js';
import type { AbilityState } from './remixAbilityState.js';
import { NOT_READY, type ItemCooldowns } from './remixCooldowns.js';
import { executeFight, type PhysicalHitDeps } from '../physicalHit.js';
import type { SpellExecutor } from '../SpellExecutor.js';
import { isProtected } from '../SpellStatus.js';
import type { DamageEvent, EnemyInstance } from '../types.js';
import type { AtbClock, Speed } from './AtbClock.js';
import type { AtbRules, RemixBattleRules } from '../../types/remix.js';
import { STAGGERED, WEAK, executeRemixAttack, executeRemixEnemyAttack, fillAfterFight, remixHits, resolveRemixEnemyAttack } from './remixFight.js';
import { executeSlam } from '../slamAttack.js';
import { offhandFactor, offhandStriker, strikeBoth } from './offhandStrike.js';
import type { BattleRows } from './remixRows.js';
import type { BattleMarks } from './remixMarks.js';

export interface ActionDeps {
  party: readonly Character[];
  enemies: readonly EnemyInstance[];
  partyById: ReadonlyMap<string, Character>;
  spells: readonly SpellData[];
  inventory: Inventory | undefined;
  rng: () => number;
  clock: AtbClock;
  rules: AtbRules;
  /** Step B2: the Remix formulas' numbers (absent: the classic formulas, a normal fill after every action). */
  battle: RemixBattleRules | undefined;
  /** Step B4: the rows, and a stagger on an enemy (true when its gauge was moved). */
  rows: BattleRows;
  /** Abilities step A1: the heroes' marks (Defend). */
  marks: BattleMarks;
  /** Abilities step A3: the items' cooldowns. */
  cooldowns: ItemCooldowns;
  /** Abilities step A4: cooldowns, Break's stacks, Shout's aim. */
  abilities: AbilityState;
  stagger: (enemyId: string) => boolean;
  /** Plan E13: whether the hero's Fight plays a `place: dual` move (absent: any second weapon strikes). */
  dual?: (heroId: string) => boolean;
  hit: PhysicalHitDeps;
  executor: SpellExecutor;
  canRun: boolean;
  /** The Escape boost, or a first strike's window: Run cannot fail. */
  runCertain: () => boolean;
  escape: () => void;
  say: (text: string) => void;
  damage: (e: DamageEvent) => void;
  /** A physical attack of this action missed. */
  missed: () => boolean;
  /** The lines this action has said so far. */
  lines: () => readonly string[];
}

/** What the stage plays for an action, and its hits (the stage's time grows with them). */

export function resolveCommand(d: ActionDeps, cmd: BattleCommand, isEnemy: boolean): Played {
  if (cmd.type === 'run') return run(d, cmd);
  if (cmd.type === 'row') return row(d, cmd);
  if (cmd.type === 'defend') return defend(d, cmd);
  if (cmd.type === 'ability') return resolveAbility(d, cmd);
  if (cmd.confused) {
    castConfusedFire({ enemies: d.enemies, spell: d.spells.find((s) => s.id === 'fire'), rng: d.rng, say: d.say, damage: d.damage }, cmd);
    return one('single');
  }
  if (cmd.type === 'magic') return magic(d, cmd, isEnemy);
  if (cmd.type === 'item') return item(d, cmd);
  const enemy = isEnemy ? d.enemies.find((e) => e.id === cmd.actorId) : undefined;
  const hero = isEnemy ? undefined : d.partyById.get(cmd.actorId);
  const target = hero && cmd.type === 'fight' ? d.enemies.find((e) => e.id === cmd.targetId) : undefined;
  const heroRules = d.battle?.heroes;
  const remix = !!d.battle && target?.data.armour !== undefined;   // step B2: a hero on a Remix enemy copy
  const hits = enemy ? enemyHits(enemy) : hero ? (remix && target ? remixHits(hero, target) : partyHits(hero)) : 1;
  if (remix && target && hero) {
    const ranged = hero.getEquipped('weapon')?.reach === 'ranged';
    // abilities step A4b: Rage's factor and a banked Focus (spent here) ride on the Fight
    // abilities step A5: a steadied gun's shot ignores the armour and deals more (the mark is spent by a shot that lands)
    const steadied = GUNS.includes(hero.getEquipped('weapon')?.family ?? '') && d.marks.isSteady(cmd.actorId) ? d.marks.takeSteady(cmd.actorId) : 0;
    const gun = GUNS.includes(hero.getEquipped('weapon')?.family ?? '');
    const mods = { ...d.abilities.strike(cmd.actorId, target.id), ...(gun && d.abilities.roundOf(cmd.actorId) ? { element: d.abilities.roundOf(cmd.actorId) } : {}) };   // step A5b: Rounds
    const marks = d.marks.strike(cmd.actorId);
    // plan E13: on a `place: dual` move a second weapon strikes too, a Fight of its own under the off hand's factor
    // (its own reach for the rows and its own Rounds; a steadied shot is the main hand's)
    const second = d.dual?.(cmd.actorId) === false ? null : offhandStriker(hero);
    const keys = strikeBoth(d.hit, cmd.actorId, second, (hit, off) => {
      if (!off) {
        return executeRemixAttack(hit, cmd.actorId, target.id, d.rows.heroStrike(cmd.actorId, target, ranged) * marks * (steadied || 1), d.battle?.stagger?.pierce,
          steadied ? { ...mods, armour: 0 } : mods);
      }
      const piece = second?.getEquipped('weapon');
      const round = GUNS.includes(piece?.family ?? '') ? d.abilities.roundOf(cmd.actorId) : undefined;
      return executeRemixAttack(hit, cmd.actorId, target.id, d.rows.heroStrike(cmd.actorId, target, piece?.reach === 'ranged') * marks * offhandFactor(hero),
        d.battle?.stagger?.pierce, { ...d.abilities.strike(cmd.actorId, target.id), ...(round ? { element: round } : {}) });
    });
    if (steadied && d.missed()) d.marks.steady(cmd.actorId, steadied);   // a miss keeps the mark for the next shot
    if (keys.includes(true) && target.currentHp > 0 && d.stagger(target.id)) d.say(STAGGERED);
  } else if (enemy && cmd.type === 'fight' && cmd.targetId && (d.rows.on || d.battle?.heroes)) {
    const struck = guardFor(d, cmd.targetId);   // abilities step A4b: a Sentinel or a Cover takes the strike
    executeRemixEnemyAttack(d.hit, enemy.id, struck, d.rows.enemyStrike(enemy, struck) * d.marks.taken(struck), d.battle?.heroes);
  } else if (enemy && cmd.type === 'slam' && cmd.targetId && heroRules && enemy.data.attackScale !== undefined) {
    // step B6: the slam's two strikes take the Remix roll and the rows' factor, as any enemy strike does (B5)
    executeSlam(d.hit, enemy.id, cmd.targetId, (e, hero, rng, heroId) => {
      const r = resolveRemixEnemyAttack(e, hero, heroRules, rng);
      return r.hit ? { ...r, damage: Math.max(1, Math.floor(r.damage * d.rows.enemyStrike(e, heroId) * d.marks.taken(heroId))) } : r;
    });
  } else executeFight(d.hit, cmd, isEnemy);
  if (cmd.type === 'slam') return one('special');
  // the weapon's recovery or reload follows the swing, landed or not
  const next = hero ? fillAfterFight(hero.getEquipped('weapon'), hero.stats.agility, d.rules, d.battle) : undefined;
  return d.missed() ? { ...one('lost'), next } : { kind: isEnemy ? 'enemyFight' : 'heroFight', hits, next };
}

/** Step B4: the Row command. The hero steps to the other row; it costs the turn. */
function row(d: ActionDeps, cmd: BattleCommand): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (hero) d.say(`${hero.name} moves to the ${d.rows.move(cmd.actorId)}.`);
  return one('lost');
}

/** Abilities step A1: Defend. Damage taken is cut until the hero's gauge next fills, and that fill starts part-way. */
function defend(d: ActionDeps, cmd: BattleCommand): Played {
  const hero = d.partyById.get(cmd.actorId);
  if (!hero || !d.marks.canDefend) { d.say('Cannot defend.'); return one('lost'); }
  d.marks.defend(cmd.actorId);
  d.say(`${hero.name} defends.`);
  return { ...one('lost'), next: { start: d.marks.defendStart } };
}

function run(d: ActionDeps, cmd: BattleCommand): Played {
  const runner = d.partyById.get(cmd.actorId);
  const chance = !d.canRun || !runner ? 0 : d.runCertain() ? 1
    : calculateRunChance(runner.stats.luck, runner.level, d.enemies.filter((e) => e.currentHp > 0).length)
      * (d.rows.formation === 'surrounded' ? 0.5 : 1);   // surrounded: half the chance
  if (chance > 0 && (chance >= 1 || d.rng() < chance)) {
    d.say('Escaped!');
    d.escape();
  } else d.say('Cannot escape!');
  return one('run');
}

function magic(d: ActionDeps, cmd: BattleCommand, isEnemy: boolean): Played {
  const spell = d.spells.find((s) => s.id === cmd.spellId);
  const caster = isEnemy ? d.enemies.find((e) => e.id === cmd.actorId) : d.partyById.get(cmd.actorId);
  const speed: Speed | null = spell?.effect === 'buff_speed' ? 'haste' : spell?.effect === 'debuff_speed' ? 'slow' : null;
  if (!isEnemy && d.cooldowns.blocks(cmd)) { d.say(NOT_READY); return one('lost'); }   // a worn item still cooling
  if (spell && caster && speed) speedSpell(d, cmd, spell, caster, isEnemy, speed);
  else d.executor.execute(cmd, isEnemy);
  // a cast that never went off (silence, no charge, a fallen ally) has no cast line: it plays as a lost turn
  const name = !caster ? '' : 'data' in caster ? caster.displayName : caster.name;
  if (!spell || !caster || !d.lines().includes(castLine(name, spell, cmd))) return one('lost');
  if (!isEnemy) d.cooldowns.used(cmd);
  // step B4: a single-target spell that met a weakness staggers its target
  const struck = !isEnemy && spell.effect === 'damage' && spell.targeting !== 'all' ? d.enemies.find((e) => e.id === cmd.targetId) : undefined;
  if (struck && struck.currentHp > 0 && d.lines().includes(WEAK) && d.stagger(struck.id)) d.say(STAGGERED);
  if (spell.effect === 'revive') return one('revive');
  return one(spell.targeting === 'all' || spell.targeting === 'all_allies' ? 'all' : 'single');
}

/**
 * FAST and SLOW in Remix: the classic gates (silence, a fallen ally, the charge) and the cast line, then Haste on the
 * caster's side or Slow on the other, each target of Slow rolling as a status spell does.
 */
function speedSpell(d: ActionDeps, cmd: BattleCommand, spell: SpellData, caster: Character | EnemyInstance, isEnemy: boolean,
  speed: Speed): void {
  const say = d.say;
  const name = 'data' in caster ? caster.displayName : caster.name;
  if (silenceStops(caster, name, cmd, isEnemy, say)) return;
  const own = speed === 'haste';
  const side = (enemySide: boolean): Array<{ id: string; t: Character | EnemyInstance }> => enemySide
    ? d.enemies.map((t) => ({ id: t.id, t })) : [...d.partyById].map(([id, t]) => ({ id, t }));
  const pool = side(own ? isEnemy : !isEnemy);
  const wanted = spell.targeting === 'self' ? cmd.actorId : cmd.targetId;
  const chosen = wanted ? pool.filter((x) => x.id === wanted) : pool;
  const fallen = chosen.length === 1 && wanted && chosen[0].t.currentHp <= 0 ? chosen[0].t : null;
  if (fallen && own) return say(`${'data' in fallen ? fallen.displayName : fallen.name} has fallen. No effect!`);
  if (chargeStops(caster, spell, cmd, isEnemy, say)) return;
  say(castLine(name, spell, cmd));
  for (const { id, t } of chosen) {
    if (t.currentHp <= 0) continue;
    const who = 'data' in t ? t.displayName : t.name;
    if (!own) {
      const md = 'data' in t ? t.data.stats.magicDefense : partyMagicDefense(t);
      const hit = statusHits(spell.accuracy ?? DEFAULT_SPELL_ACCURACY, md, d.rng);
      if (!hit || isProtected(t, spell)) { say(`${who} is unaffected.`); continue; }
    }
    const done = d.clock.setSpeed(id, speed);
    say(done === 'cancelled' ? `${who}'s speed returns to normal.` : `${who} is ${own ? 'hasted' : 'slowed'}!`);
  }
}

/** The Item command: the classic silence rule (MUTE blocks Item), then the item's effect on the target. */
function item(d: ActionDeps, cmd: BattleCommand): Played {
  const user = d.partyById.get(cmd.actorId);
  const target = cmd.targetId ? d.partyById.get(cmd.targetId) : undefined;
  if (!cmd.itemId || !target || !d.inventory) { d.say('Cannot use item.'); return one('lost'); }
  if (user?.statusTracker.has('silence')) { d.say(`${user.name} is silenced!`); return one('lost'); }
  if (d.cooldowns.blocks(cmd)) { d.say(NOT_READY); return one('lost'); }   // queued before the first use resolved
  const wasDown = target.currentHp <= 0;
  const result = ItemEffects.applyItemEffect(cmd.itemId, target, d.inventory);
  d.say(/[.!?]$/.test(result.message) ? result.message : `${result.message}!`);
  if (!result.success) return one('lost');
  d.cooldowns.used(cmd);
  return one(wasDown && target.currentHp > 0 ? 'revive' : 'single');
}
