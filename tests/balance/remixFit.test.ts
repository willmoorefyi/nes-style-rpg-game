/**
 * Step B2: the fitting tool (a report, not a check; `ATB_FIT=1`). For every Remix weapon of a fitted family it puts the
 * piece in its home line's hands at the piece's stage, measures that hero's actions a second beside the stage's warrior
 * in on-level ATB fights, and prints the attack number that would put the piece on its per-second target
 * (docs/REMIX_BATTLE_SYSTEM_PLAN.md 3). Re-run it after a change to the clock, recovery, reload or the class stats.
 */
import { afterAll, beforeAll, describe, it } from 'vitest';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { installRemix, type Stage } from '../helpers/remixKits.js';
import { HOMES, rateRatio } from '../helpers/remixSpar.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

describe('the fit (report)', () => {
  it('prints, for each Remix weapon of a fitted family, the attack that meets its per-second target', () => {
    if (!process.env.ATB_FIT) return;
    const only = process.env.ATB_FIT === '1' ? null : process.env.ATB_FIT.split(',');
    const lines: string[] = [];
    for (const item of ItemRegistry.getAllByType('weapon')) {
      const home = HOMES[item.family ?? ''];
      if (!home || !item.stage || item.pending || (only && !only.includes(item.family ?? ''))) continue;
      const stage = item.stage as Stage;
      const r = rateRatio(home[0], item.id, stage, Number(process.env.ATB_SEEDS ?? 8));
      const now = r.perAction * r.ratio;
      // a piece with a trait of its own gives up a tenth for it
      const trait = item.element || item.onHit || item.drain || item.slay || item.bonusVsFamily || item.battleSpell;
      const target = home[1] * (trait ? 0.9 : 1);
      const wantAttack = r.attack * (target / now);
      const own = item.stats.attack ?? 0;
      // strength and finesse: the stat part stays; fixed: the whole number scales
      const suggest = item.attackStat === 'fixed' ? own * (target / now) : own + (wantAttack - r.attack);
      lines.push(`${(item.family ?? '').padEnd(11)} G${stage} ${item.id.padEnd(20)} atk ${String(own).padEnd(4)} rate x${r.ratio.toFixed(2)} act ${r.perAction.toFixed(2)} /s ${now.toFixed(2)} -> ${target.toFixed(2)}: atk ${Math.round(suggest)}`);
    }
    console.log(lines.sort().join('\n'));
  });
});
