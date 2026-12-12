/**
 * Classic pass tranche A (CS-L220..239): the prop packs of the Western Keep (`keep_props`), the Marsh Cave
 * (`marsh_props`) and Matoya's cave (`dwell_props`, the cave_dwelling set's props), the user's ChatGPT renders cut by
 * `assets-src/gen/cla_art_cut.py`. Every sheet rebuilds byte for byte from its tracked renders, its pixels are 15-bit
 * with binary alpha, and every piece the tranche's maps place exists on its sheet.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { describe, expect, it } from 'vitest';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import { sourceRaw } from '../helpers/sitesRepo.js';

const PACKS = ['keep', 'marsh', 'dwell'] as const;
const MAPS_MARSH = (): string[] => ['marsh-cave-b1', 'marsh-cave-b2', 'marsh-cave-b3'];
const compiled = (id: string): unknown => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8'));
const MAPS: Record<(typeof PACKS)[number], string[]> = {
  keep: ['western-keep-1f', 'western-keep-2f'],
  marsh: ['marsh-cave-b1', 'marsh-cave-b2', 'marsh-cave-b3'],
  dwell: ['matoya-cave'],
};

/** The marsh's floor lights (CS-L237, the fix round): a prop flame's 26 px floor glow read on the dark peat as a
 *  dithered box round the lantern (rule 23), which siteEdges cannot see (it reads the prop sheets; the glow is drawn at
 *  run time by FieldAmbient). The lantern, the glowing mushrooms and the cauldron light only a small halo, and B3's
 *  tall braziers a little more (a glow-only light, no prop flame); only the wall torches keep their prop flames. */
const FLOOR_LIGHTS = ['bog_lantern', 'mushrooms_glow', 'cauldron_brew', 'brazier_tall'];
const SOFT_GLOW = 12;
const FIRE_GLOW = 16;

describe('classic pass A: the keep, marsh and dwelling prop packs', () => {
  for (const id of MAPS_MARSH()) {
    it(`${id}: no floor light draws a wide glow round its prop`, () => {
      const m = JSON.parse(JSON.stringify(compiled(id))) as { ambient?: Array<{ kind: string; x: number; y: number; style: string; glow: number; mask?: unknown }> };
      const lights = (m.ambient ?? []).filter((a) => a.kind === 'flame' && (a.style === 'lamp' || a.style === 'green'));
      expect(lights.length, id).toBeGreaterThan(0);
      for (const a of lights) expect(a.glow, `${id} (${a.x}, ${a.y})`).toBeLessThanOrEqual(SOFT_GLOW);
      for (const a of (m.ambient ?? []).filter((e) => e.kind === 'flame' && !e.mask)) {
        expect(a.glow, `${id} glow-only (${a.x}, ${a.y})`).toBeLessThanOrEqual(FIRE_GLOW);
      }
      const src = sourceRaw(id) as unknown as { ambient?: Array<{ prop?: string }> };
      expect((src.ambient ?? []).filter((a) => a.prop && FLOOR_LIGHTS.includes(a.prop))).toEqual([]);
    });
  }

  it('every sheet rebuilds from the tracked renders (cla_art_cut.py --check)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/gen/cla_art_cut.py', '--check'], { encoding: 'utf-8' })).toContain('OK');
  });

  for (const pack of PACKS) {
    it(`${pack}_props: 15-bit colours, binary alpha, every placed piece on the sheet`, () => {
      const img = readRgbaPng(`assets-src/gen/approved/town/${pack}_props.png`);
      const bad: number[] = [];
      for (let i = 0; i < img.width * img.height; i++) {
        const a = img.data[i * 4 + 3];
        if (a !== 0 && a !== 255) bad.push(i);
        if (a === 0) continue;
        for (let c = 0; c < 3; c++) {
          const v = img.data[i * 4 + c];
          if ((((v >> 3) << 3) | (v >> 5)) !== v) bad.push(i);
        }
      }
      expect(bad.slice(0, 5)).toEqual([]);
      const pieces = new Set(Object.keys(JSON.parse(readFileSync(`assets-src/gen/approved/town/${pack}_props.json`, 'utf-8')).pieces));
      const re = new RegExp(`^${pack}_(.+)_\\d+_\\d+$`);
      const placed = new Set<string>();
      for (const id of MAPS[pack]) {
        const s = sourceRaw(id) as unknown as { objects?: Array<{ parts?: string[][] }>; patches?: Array<{ objects?: Array<{ parts?: string[][] }> }> };
        const objs = [...(s.objects ?? []), ...(s.patches ?? []).flatMap((p) => p.objects ?? [])];
        for (const o of objs) for (const row of o.parts ?? []) for (const c of row) {
          const m = re.exec(c ?? '');
          if (m) placed.add(m[1]);
        }
      }
      expect(placed.size, `${pack}: no piece placed`).toBeGreaterThan(0);
      expect([...placed].filter((p) => !pieces.has(p))).toEqual([]);
    });
  }
});
