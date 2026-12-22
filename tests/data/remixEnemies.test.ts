/**
 * The Remix enemy file (docs/REMIX_ATB_CORE_PLAN.md 4.6): every enemy has a gear stage, written by the tool.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

const enemies = parse(readFileSync('assets/data/enemies.yaml', 'utf-8')) as Array<{ id: string; formOf?: string }>;
const rows = (parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as { enemies: Record<string, { stage: number }> }).enemies;

describe('remix/enemies.yaml', () => {
  it('is the tool\'s output (remix_enemy_types.py --check)', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/tools/remix_enemy_types.py', '--check'], { encoding: 'utf-8' });
    expect(out).toContain('remix_enemy_types: OK');
  });

  it('every enemy has a stage from 1 to 8, and no row names an unknown enemy (invariant)', () => {
    expect(Object.keys(rows).sort()).toEqual(enemies.map((e) => e.id).sort());
    for (const [id, row] of Object.entries(rows)) {
      expect(Number.isInteger(row.stage) && row.stage >= 1 && row.stage <= 8, id).toBe(true);
    }
  });

  it('the anchors: Garland 1, Astos 3, Lich 4, the Ashen Queen 5, the Drowned Sovereign 7, Chaos and its forms 8', () => {
    const stage = (id: string): number => rows[id].stage;
    expect(['garland', 'astos', 'lich', 'ashen_queen', 'drowned_sovereign', 'chaos'].map(stage)).toEqual([1, 3, 4, 5, 7, 8]);
    for (const e of enemies) if (e.formOf) expect(stage(e.id), e.id).toBe(stage(e.formOf));
  });
});
