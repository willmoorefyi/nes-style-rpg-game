/**
 * Playtest fix 4 (cs-r4-mech, CS-L182; docs/CLASSIC_SITES_PLAN.md site 18): the Hermit's Hut has a point. A trapdoor in
 * Oddo's floor (a lever, `CS18_HATCH`) opens on his cellar, where his trial (M3, five carved stones walked in his
 * journal's order) opens the hatch that holds the site's one chest (shown only once `CS18_TRIAL` is set).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { sequenceStep } from '../../src/systems/fieldRulesSites.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

describe('site cs18', () => {
  const base = siteInput('cs18');
  const hut = base.maps.get('ord-hermit-hut')!;
  const cellar = base.maps.get('ord-hermit-cellar')!;
  const trial = cellar.sequences![0];

  it('the solver finds the chest and the anchor, and a way out from every state', () => {
    expect(solveSite(base).failures).toEqual([]);
  });

  it('the cellar is reached only through the opened hatch, and the chest only through the trial', () => {
    const down = hut.transitions.filter((t) => t.targetMap === 'ord-hermit-cellar');
    expect(down.map((t) => t.requiredFlag)).toEqual(['CS18_HATCH']);
    const noTrial = { ...base, maps: new Map([...base.maps, ['ord-hermit-cellar', { ...cellar, sequences: [] }]]) };
    expect(stillReached(noTrial, ['chest:CHEST_CS18_HERMIT'])).toEqual([]);
    expect(cellar.npcs.find((n) => n.chestFlag === 'CHEST_CS18_HERMIT')?.showIf).toBe('CS18_TRIAL');
  });

  it('five stones, each lit as it is walked in order, a wrong one puts them out; the last sets the trial', () => {
    expect(trial.cells).toHaveLength(5);
    expect(trial.stepFlags).toHaveLength(5);
    let progress = new Map<string, number>();
    const step = (k: number) => {
      const [x, y] = trial.cells[k];
      const r = sequenceStep(cellar, progress, { x, y }, new Set());
      progress = r.progress;
      return r;
    };
    expect(step(0).showFlags).toEqual([trial.stepFlags![0]]);
    expect(step(2).lines).toEqual(trial.resetText);
    for (let k = 0; k < 4; k++) step(k);
    expect(step(4).setFlags).toEqual(['CS18_TRIAL']);
  });

  it('the journal tells the road in the stones\' order', () => {
    const journal = (cellar.inspect ?? []).find((c) => JSON.stringify(c.text).includes('journal'))!;
    const text = JSON.stringify(journal.text);
    const at = ['moon', 'dragons', 'feather', 'storm', 'fish'].map((w) => text.indexOf(w));
    expect(at.every((i) => i >= 0)).toBe(true);
    expect([...at].sort((a, b) => a - b)).toEqual(at);
  });
});
