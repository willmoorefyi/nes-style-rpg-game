/**
 * Pass CG-8 (docs/CLASSIC_GAPS_PLAN.md 10; the NES original, DIS bank_0B level-up: "Knights/Ninjas cap at 4 MP"): the Knight
 * and the Ninja hold at most 4 charges per spell level, every other caster 9; copy classes follow their source; a save
 * with more loads clamped.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { Character } from '../../src/entities/Character.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { loadRealRegistries } from '../helpers/realData.js';

const at = (cls: string, level: number): Character => new Character({ name: 'X', classData: ClassRegistry.getClass(cls)!, level });
const maxes = (c: Character, n: number): number[] => Array.from({ length: n }, (_, i) => c.getMaxCharges(i + 1));

describe('CG-8: NES charge caps', () => {
  beforeAll(loadRealRegistries);

  it('a Knight at L50 has 4/4/4, a Ninja 4/4/4/4', () => {
    expect(maxes(at('knight', 50), 3)).toEqual([4, 4, 4]);
    expect(maxes(at('ninja', 50), 4)).toEqual([4, 4, 4, 4]);
  });

  it('a White Wizard at L50 keeps 9 per level', () => {
    expect(maxes(at('white_wizard', 50), 8)).toEqual([9, 9, 9, 9, 9, 9, 9, 9]);
  });

  it('every copy class follows its source', () => {
    for (const c of ClassRegistry.getAll().filter((x) => x.copyOf)) {
      expect(maxes(at(c.id, 50), 8), c.id).toEqual(maxes(at(c.copyOf!, 50), 8));
    }
  });

  it('a save with Knight charges 9/8/7 loads as 4/4/4', () => {
    const k = at('knight', 50);
    const data = { ...k.toJSON(), spellCharges: [9, 8, 7, 0, 0, 0, 0, 0] };
    const back = Character.fromJSON(data)!;
    expect([1, 2, 3].map((l) => back.getSpellCharges(l))).toEqual([4, 4, 4]);
  });
});
