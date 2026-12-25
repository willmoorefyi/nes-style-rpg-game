/**
 * The turn boundary's view of a Remix battle (remixTurn.ts `TurnHost`): the spell executor with the Remix damage and
 * heal hooks, the target context and the action resolver's deps, built once from the machine's parts.
 */
import type { Character } from '../../entities/Character.js';
import type { AtbRules, RemixBattleRules } from '../../types/remix.js';
import { partyId } from '../battleIds.js';
import { SpellExecutor } from '../SpellExecutor.js';
import type { EnemyInstance } from '../types.js';
import type { AtbClock } from './AtbClock.js';
import type { AbilityState } from './remixAbilityState.js';
import type { ItemCooldowns } from './remixCooldowns.js';
import { remixHealOf, remixSpellOn, remixSpellOnHero } from './remixFight.js';
import type { BattleMarks } from './remixMarks.js';
import { spellPotency } from './remixPotency.js';
import type { BattleRows, RemixBattleConfig } from './remixRows.js';
import type { TurnHost, TurnLog } from './remixTurn.js';

export interface HostParts {
  config: RemixBattleConfig;
  rules: AtbRules;
  battle: RemixBattleRules | undefined;
  rng: () => number;
  party: Character[];
  enemies: EnemyInstance[];
  partyById: Map<string, Character>;
  clock: AtbClock;
  rows: BattleRows;
  marks: BattleMarks;
  cooldowns: ItemCooldowns;
  abilities: AbilityState;
  log: TurnLog;
  /** A first strike's window is open (Run cannot fail). */
  firstStrikeOpen(): boolean;
  stagger(id: string): boolean;
  escape(): void;
  /** An outcome is already set (an escape, a victory waiting for the stage to end). */
  pending(): boolean;
  subject: TurnHost['subject'];
}

export function makeTurnHost(p: HostParts): TurnHost {
  const { config, rules, battle, rng, party, enemies, partyById, log } = p;
  const spells = config.spells ?? [];
  const livingParty = (): Character[] => party.filter((c) => c.currentHp > 0);
  const livingEnemies = (): EnemyInstance[] => enemies.filter((e) => e.currentHp > 0);
  const say = (text: string): void => { log.messages.push({ text }); };
  const damage: TurnHost['actions']['damage'] = (e) => { log.damageEvents.push(e); };
  const partyIds = party.map((_, i) => partyId(i));
  const isAlive = (id: string): boolean => (partyById.get(id)?.currentHp ?? enemies.find((e) => e.id === id)?.currentHp ?? 0) > 0;
  const executor = new SpellExecutor({ party, enemies, rng, addMessage: say, livingParty, livingEnemies, partyById, addDamageEvent: damage,
    enemySpellDamage: (cmd, spell, enemy) => (battle ? remixSpellOn(battle, cmd, spell, partyById.get(cmd.actorId), enemy, rng, say) : undefined),
    heroSpellDamage: (cmd, spell, hero, resisted) => (battle ? remixSpellOnHero(battle, spell, enemies.find((e) => e.id === cmd.actorId), hero, resisted, rng) : undefined),
    healAmount: (cmd, spell) => (battle ? remixHealOf(battle, spell, cmd.viaItem ? battle.itemInt : partyById.get(cmd.actorId)?.stats.intelligence, rng, spellPotency(partyById.get(cmd.actorId), cmd.viaItem)) : undefined),
    heroTaken: (hero) => p.marks.taken(partyId(party.indexOf(hero))) }, spells);
  return {
    rules, rng, party, enemies, bossPatterns: config.bossPatterns ?? new Map(), log, turns: new Map(),
    targets: { partyIds, livingEnemyIds: () => livingEnemies().map((e) => e.id), isAlive, spells, rng },
    actions: {
      party, enemies, partyById, spells, inventory: config.inventory, rng, clock: p.clock, rules, battle, executor, rows: p.rows, marks: p.marks, cooldowns: p.cooldowns, abilities: p.abilities,
      stagger: p.stagger,
      dual: config.dualFight ? (id) => config.dualFight?.(partyIds.indexOf(id)) ?? true : undefined,
      hit: { rng, enemies, partyMember: (id) => partyById.get(id), partyIds, say, damage, missed: () => { log.missed = true; } },
      canRun: config.canRun ?? true, runCertain: () => !!config.boosts?.alwaysEscape || p.firstStrikeOpen() || config.formation === 'flank',
      escape: p.escape, say, damage, missed: () => log.missed, lines: () => log.messages.map((m) => m.text),
    },
    subject: p.subject,
    decided: () => p.pending() || livingEnemies().length === 0 || livingParty().length === 0,
  };
}
