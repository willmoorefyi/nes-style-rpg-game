/**
 * Pass CS-4 (docs/CLASSIC_SITES_PLAN.md 7.1 site 13; design sheet site_13.md): the Mistwood (M8 lost woods). Each
 * glade has one exit that leads on (marked by the rhyme's landmark: stump, stone, willow, bones) and every other exit
 * returns the party to the wood's first clearing (`lost`); the last glade's way on leads to the Shadow Glen. Pinned:
 * every exit of a glade is the way on or `lost`, and taking away any glade's way on loses the glen (one right path).
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached, withTransitions } from '../helpers/siteStructure.js';
import type { MapTransition } from '../../src/types/index.js';

const WOOD = 'fir-mistwood', GLEN = 'fir-shadow-glen';
const DEEP = ['boss:CS13_BOSS', 'chest:CHEST_CS13_DOJO', 'chest:CHEST_CS13_STOREHOUSE', 'anchor:cs13_anchor_ninja_guild'];

describe('site cs13', () => {
  const base = siteInput('cs13');
  const wood = base.maps.get(WOOD)!;

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    expect(solveSite(base).failures).toEqual([]);
  });

  it('every wood exit leads on along g1 -> g2 -> g3 -> g4 -> the glen, or back to the first clearing', () => {
    const targets = new Set(wood.transitions.map((t) => (t.targetMap === WOOD ? t.targetEntrance : t.targetMap)));
    expect([...targets].sort()).toEqual(['fir-shadow-glen', 'g1', 'g2', 'g3', 'g4', 'lost', 'overworld'].sort());
    expect(wood.transitions.filter((t) => t.targetEntrance === 'lost').length).toBeGreaterThanOrEqual(8);
    // two by the rhyme (G4's north way) and, since the playtest fix of 2026-12-09 (CS-L115), two by the ninjas'
    // trail out of the first clearing, held shut by a gate until Mistfang falls
    const glen = wood.transitions.filter((t) => t.targetMap === GLEN);
    expect(glen).toHaveLength(4);
    const gated = new Set((wood.keyItemGates ?? []).filter((g) => g.requiredFlag === 'CS13_BOSS').map((g) => g.y));
    expect(glen.filter((t) => t.x === 40).map((t) => t.y).sort()).toEqual([...gated].sort());
  });

  for (const into of ['g2', 'g3', 'g4', GLEN]) {
    it(`taking away the way on into ${into} loses the glen (no other way)`, () => {
      const cut = withTransitions(base, (m) => m.transitions.filter((t) => m.id !== WOOD
        || (t.targetMap === WOOD ? t.targetEntrance !== into : t.targetMap !== into)));
      expect(stillReached(cut, DEEP)).toEqual([]);
    });
  }

  it('RED: a wrong exit of the first glade sent on to the last skips the rhyme', () => {
    const g1 = wood.entrances!.g1;
    const near = wood.transitions.filter((t) => t.targetEntrance === 'lost')
      .sort((a, b) => Math.abs(a.x - g1[0]) + Math.abs(a.y - g1[1]) - Math.abs(b.x - g1[0]) - Math.abs(b.y - g1[1]))[0];
    const to = (t: MapTransition, targetEntrance: string): MapTransition => ({ x: t.x, y: t.y, targetMap: t.targetMap, targetEntrance });
    const skip = withTransitions(base, (m) => m.transitions.map((t) => (m.id === WOOD && t !== near && t.targetEntrance === 'g4' ? to(t, 'lost') : t))
      .map((t) => (m.id === WOOD && t.x === near.x && t.y === near.y ? to(t, 'g4') : t)));
    expect(stillReached(skip, DEEP).length).toBeGreaterThan(0);
  });
});
