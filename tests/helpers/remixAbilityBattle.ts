/**
 * A scripted Remix ATB battle for the ability tests (abilities step A4b): party S (or R) of a stage against enemies that
 * cannot be beaten and barely scratch, driven one staged action at a time.
 */
import type { BattleCommand } from '../../src/battle/BattleCommands.js';
import { RemixBattleMachine } from '../../src/battle/remix/RemixBattleMachine.js';
import type { StagedAction } from '../../src/battle/remix/remixTurn.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../src/data/remix/remixBattle.js';
import type { Inventory } from '../../src/entities/Inventory.js';
import type { EnemyData } from '../../src/types/index.js';
import { SPELLS, enemyCopy } from './balanceData.js';
import { mulberry32 } from './battlePolicies.js';
import { atbRules } from './remixAtb.js';
import { remixParty, type PartyKey, type Stage } from './remixKits.js';

/** A Remix enemy with HP that never runs out and strikes of about 1. */
export function tame(id: string, more: Partial<EnemyData> = {}): EnemyData {
  const e = remixEnemy(enemyCopy(id), RemixWorld.rules);
  return { ...e, stats: { ...e.stats, hp: 99999 }, attackScale: 0.01, spellScale: 0.01, ...more };
}

export function abilityBattle(stage: Stage, foes: EnemyData[], seed = 5, which: PartyKey = 'S', inventory?: Inventory): RemixBattleMachine {
  const m = new RemixBattleMachine({ party: remixParty(which, stage), inventory, enemies: foes, spells: SPELLS, canRun: false }, atbRules(), mulberry32(seed), RemixWorld.rules!.battle);
  m.startBattle(); m.begin();
  return m;
}

/** Every ready hero takes `choose`'s command (absent: Defend); returns the next staged action. */
export function step(m: RemixBattleMachine, choose: (id: string) => BattleCommand | null = () => null): StagedAction {
  for (;;) {
    for (const id of [...m.ready]) m.submit(choose(id) ?? { type: 'defend', actorId: id });
    const a = m.update(m.untilNext());
    if (a) return a;
    if (m.isOver || m.clock.time > 5000) throw new Error('the battle ran out');
  }
}

/** Steps until an action of `who` plays. */
export function turnOf(m: RemixBattleMachine, who: string, choose?: (id: string) => BattleCommand | null): StagedAction {
  for (;;) { const a = step(m, choose); if (a.actorId === who) return a; }
}
