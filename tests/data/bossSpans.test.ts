/**
 * Playtest fix 4, fix round 1 (CS-L163, CS-L164): the nine boss crossings. Each span is one r4b piece of 7+ cells
 * (its north and south anchors on the floor, the middles over the pit), the boss's trigger sits partway along it (at
 * least two cells in from each anchor), and the pit is a ragged hollow, not a rectangle. A void pit is drawn over the
 * map's own depth layers (`<site>_far` / `<site>_mid`, on disk), every void cell inside a depth rect.
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';

interface Deco { type: string; parts: string[][]; x: number; y: number; on_void?: boolean; on_water?: boolean }

const SPANS: [string, string, string | null][] = [
  ['wat-galleon-4', 'gangway', 'galleon'],
  ['wat-hrimfell-barrow', 'ice_bridge', 'hrimfell'],
  ['wat-lagoon-shrine', 'hanging_bridge', null],
  ['wat-lost-oasis-vault', 'fallen_column', null],
  ['wnd-cairnmoor-b3', 'log_walk', null],
  ['wnd-star-vaults-b3', 'star_span', 'vaults'],
  ['wnd-tusk-calving', 'tusk_bridge', null],
  ['wnd-windworks-4', 'catwalk', 'windworks'],
  ['wnd-nocturne-6f', 'gallery_runner', 'nocturne'],
];

describe.each(SPANS)('%s: the %s crossing', (id, piece, site) => {
  const src = parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf8'));
  const map = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf8'));
  const rows: string[] = (src.ground as string).trimEnd().split('\n');
  const at = (x: number, y: number): string => rows[y]?.[x] ?? 'W';
  const span = (src.objects as Deco[]).find((o) => o.type === 'deco' && o.parts[0][0] === `r4b_${piece}_n_0_0`);
  const pitChar = site ? 'x' : '≈';

  it('is one piece of 7+ cells, anchored on the floor at both ends, its middles over the pit', () => {
    expect(span).toBeDefined();
    const { x, y, parts } = span as Deco;
    expect(parts.length).toBeGreaterThanOrEqual(7);
    expect(parts.length).toBeLessThanOrEqual(8);
    expect(parts.map((p) => p[0].replace(`r4b_${piece}_`, '').slice(0, 1)).join('')).toMatch(/^n(ab)+a?s$/);
    expect('-_%').toContain(at(x, y));
    expect('-_%').toContain(at(x, y + parts.length - 1));
    for (let k = 1; k < parts.length - 1; k++) expect(at(x, y + k), `${x},${y + k}`).toBe(pitChar);
    expect(site ? span?.on_void : span?.on_water).toBe(true);
  });

  it('puts the boss partway along it, two or more cells in from each anchor', () => {
    const { x, y, parts } = span as Deco;
    const boss = (map.scriptedEncounters as { x: number; y: number; isBoss?: boolean }[]).filter((e) => e.isBoss);
    expect(boss).toHaveLength(1);
    expect(boss[0].x).toBe(x);
    expect(boss[0].y - y).toBeGreaterThanOrEqual(2);
    expect(y + parts.length - 1 - boss[0].y).toBeGreaterThanOrEqual(2);
  });

  it('crosses a ragged pit, not a rectangle', () => {
    const cells: [number, number][] = [];
    rows.forEach((r, yy) => [...r].forEach((c, xx) => { if (c === pitChar) cells.push([xx, yy]); }));
    const near = cells.filter(([xx, yy]) => Math.abs(xx - span!.x) <= 12 && yy >= span!.y - 1 && yy <= span!.y + span!.parts.length);
    const xs = near.map(([xx]) => xx);
    const ys = near.map(([, yy]) => yy);
    const box = (Math.max(...xs) - Math.min(...xs) + 1) * (Math.max(...ys) - Math.min(...ys) + 1);
    expect(near.length / box).toBeLessThan(0.92);
    const widths = new Set<number>();
    for (let yy = Math.min(...ys); yy <= Math.max(...ys); yy++) widths.add(near.filter(([, b]) => b === yy).length);
    expect(widths.size).toBeGreaterThanOrEqual(3);
  });

  it.runIf(site !== null)('draws its void over the site\'s own depth layers', () => {
    const depth = map.art.depth as { rects: number[][]; layers: { image: string; factor: number }[] };
    expect(depth.layers.map((l) => l.image)).toEqual([`assets/sprites/depth/${site}_far.png`, `assets/sprites/depth/${site}_mid.png`]);
    for (const l of depth.layers) expect(existsSync(l.image)).toBe(true);
    rows.forEach((r, yy) => [...r].forEach((c, xx) => {
      if (c === 'x') expect(depth.rects.some(([a, b, cc, d]) => a <= xx && xx <= cc && b <= yy && yy <= d), `${xx},${yy}`).toBe(true);
    }));
  });
});
