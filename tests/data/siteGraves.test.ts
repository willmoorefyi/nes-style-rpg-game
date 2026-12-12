/**
 * CS-1 fix (docs/CLASSIC_SITES_PLAN.md, implementation log CS-L24): every grave prop on a site map (the CS-1 pack's
 * sarcophagus, the AR stone coffin and sealed coffin) answers when inspected. A grave without its own inspect cell gets its kind's one shared
 * line (`layouts/sites/site_props.json`, CS-1L: every interactive prop kind, siteProps.test.ts) on its foot cell; a special grave keeps its own text.
 */
import { describe, expect, it } from 'vitest';
import { compiled, BUILT_MAP_IDS, sourceRaw } from '../helpers/sitesRepo.js';

const KINDS: Record<string, string> = { cs1_sarcophagus: 'A stone sarcophagus, its lid carved with a sword',
  ar_stone_coffin: 'A stone coffin, its lid carved with a sleeping figure.',
  ar_sealed_coffin: 'A coffin bound shut with bands of iron.' };
type Obj = { x: number; y: number; parts?: (string | null)[][] };

describe('site graves answer when inspected', () => {
  for (const id of [...BUILT_MAP_IDS].sort()) {
    it(id, () => {
      const objs = (sourceRaw(id).objects as Obj[]).filter((o) => Object.keys(KINDS).some((k) => String(o.parts?.[0]?.[0] ?? '').startsWith(`${k}_`)));
      const insp = compiled(id).inspect ?? [];
      for (const o of objs) {
        const kind = Object.keys(KINDS).find((k) => String(o.parts![0][0]).startsWith(`${k}_`))!;
        const cells = o.parts!.flatMap((r, j) => r.map((_, i) => `${o.x + i},${o.y + j}`));
        const mine = insp.filter((c) => cells.includes(`${c.x},${c.y}`));
        expect(mine.length, `${kind} at (${o.x}, ${o.y})`).toBeGreaterThan(0);
        const shared = mine.filter((c) => JSON.stringify(c.text).includes(KINDS[kind]));
        if (shared.length) expect(shared[0].y).toBe(o.y + o.parts!.length - 1);       // the default stands on the foot
      }
    });
  }

  it('Erdrick\'s Crypt: 12 graves (8 on B1, 4 on B2), one with its own text', () => {
    const all = ['a1-erdrick-crypt-b1', 'a1-erdrick-crypt-b2'].flatMap((id) => compiled(id).inspect ?? []);
    const plain = all.filter((c) => Object.values(KINDS).some((t) => JSON.stringify(c.text).includes(t)));
    expect(plain).toHaveLength(22);             // CS-2 fix (L16): each two-cell grave answers on both its cells
    expect(all.some((c) => JSON.stringify(c.text).includes('the bard who sang of Erdrick'))).toBe(true);
  });
});
