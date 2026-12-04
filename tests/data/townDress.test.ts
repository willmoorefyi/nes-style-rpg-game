/**
 * Pass TD (docs/TOWN_DRESS_PLAN.md): the new static town props of Onrac and Gaia. The sheet
 * assets-src/gen/approved/town/props_td.{png,json} (re-cut by assets-src/gen/town_dress_cut.py) holds at least 10 new
 * props per town; each prop's render is recorded by its provenance (unledgered Bedrock calls, user ruling 2026-12-04)
 * and matches the cached render byte for byte; each town places its own props densely, never on a door, transition,
 * NPC or inspect cell; the tall props walk behind all but their base row (the tools/walk_behind.py default).
 */
import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';

interface Prop { tag: string; cache_key: string; cells: [number, number]; town: string; model: string; seed: number;
  prompt_sha256: string; render_sha256: string }
interface Sheet { kit: string; backend: string; cells: (string | null)[][]; props: Record<string, Prop> }
interface Obj { type: string; x: number; y: number; parts?: (string | null)[][]; collide?: string; alpha_min?: number }
interface Cell { x: number; y: number }
interface Compiled { entrances: Record<string, [number, number]>; transitions: Cell[]; npcs: Cell[]; inspect?: Cell[] }

const sheet = JSON.parse(readFileSync('assets-src/gen/approved/town/props_td.json', 'utf-8')) as Sheet;
const cells = new Set(sheet.cells.flat().filter((c): c is string => !!c));
const TOWNS: [string, string, string][] = [['onrac', 'td_onrac', 'onr_'], ['gaia', 'td_gaia', 'gai_']];
const tdDecos = (id: string) => (parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf-8')) as { objects: Obj[] })
  .objects.filter((o) => o.type === 'deco' && (o.parts ?? []).flat().some((p) => p?.startsWith('td_')));
const propOf = (o: Obj) => (o.parts?.[0]?.[0] ?? '').replace(/^td_/, '').replace(/_\d+_\d+$/, '');
const sha = (path: string) => createHash('sha256').update(readFileSync(path)).digest('hex');

describe('pass TD: the new town props', () => {
  it('is a town-kit Bedrock sheet with at least 10 props per town, each render matching its recorded provenance', () => {
    expect(sheet.kit).toBe('town');
    expect(sheet.backend).toBe('bedrock');
    for (const [, label] of TOWNS) {
      expect(Object.values(sheet.props).filter((p) => p.town === label).length, label).toBeGreaterThanOrEqual(10);
    }
    for (const [id, p] of Object.entries(sheet.props)) {
      expect(p.model, id).toBe('ultra');
      expect(p.prompt_sha256, id).toMatch(/^[0-9a-f]{64}$/);
      const png = `assets-src/gen/cache/${p.cache_key}.png`;
      expect(existsSync(png), `${id}: ${png}`).toBe(true);
      expect(sha(png), id).toBe(p.render_sha256);
      for (let r = 0; r < p.cells[1]; r++) for (let c = 0; c < p.cells[0]; c++) {
        expect(cells.has(`td_${id}_${r}_${c}`), `td_${id}_${r}_${c}`).toBe(true);
      }
    }
  });

  it.each(TOWNS)('%s: places at least 60 of its own new props, at least 10 kinds, each blocking where it stands',
    (id, label, prefix) => {
      const decos = tdDecos(id);
      expect(decos.length).toBeGreaterThanOrEqual(60);
      const kinds = new Set(decos.map(propOf));
      expect(kinds.size).toBeGreaterThanOrEqual(10);
      for (const o of decos) {
        const pid = propOf(o);
        expect(pid.startsWith(prefix) && sheet.props[pid]?.town === label, `${id}: ${pid}`).toBe(true);
        expect(o.collide).toBe('alpha');
        expect(o.alpha_min).toBe(0.05);
        for (const p of (o.parts ?? []).flat()) expect(cells.has(p ?? ''), `${id}: ${p}`).toBe(true);
      }
    });

  it.each(TOWNS)('%s: no new prop covers a door, entrance, transition, NPC or inspect cell', (id) => {
    const map = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as Compiled;
    const keep = new Set([...Object.values(map.entrances).map(([x, y]) => `${x},${y}`),
      ...[...map.transitions, ...map.npcs, ...(map.inspect ?? [])].map((c) => `${c.x},${c.y}`)]);
    for (const o of tdDecos(id)) {
      (o.parts ?? []).forEach((row, r) => row.forEach((_, c) => {
        expect(keep.has(`${o.x + c},${o.y + r}`), `${id}: ${propOf(o)} at ${o.x + c},${o.y + r}`).toBe(false);
      }));
    }
  });

  it('leaves every prop two or more cells tall to the walk-behind default (none excepted or cut short)', () => {
    // pass TDR: walk-behind is the default for every standing object of 2+ rows (tools/walk_behind.py); no TD
    // prop may be listed in its EXCEPT or ROWS tables
    const wb = readFileSync('assets-src/tools/walk_behind.py', 'utf-8');
    const tables = /^EXCEPT = \{[\s\S]*?^\}/m.exec(wb)![0] + /^ROWS = \{[\s\S]*?^\}/m.exec(wb)![0];
    for (const [id, p] of Object.entries(sheet.props)) {
      if (p.cells[1] >= 2) expect(tables.includes(`"td_${id}"`), id).toBe(false);
    }
  });
});
