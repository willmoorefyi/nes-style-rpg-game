/**
 * Pass HW P2, repair batch E (docs/HERO_WEAPON_PLAN.md D-HW33): the offline pipeline's own checks, run through the
 * fast tier as the other Python selftests are (siteCraft's site_paint.py, bedLong's bed_long.py).
 * - E1, the bridge row: `assets-src/gen/hero_bridge_rows.py` (collect's refusals of unknown, alias, malformed and
 *   ineffective rows; apply on hero_drawn.frames' normal and key-A fallback paths, the no-grip log line).
 * - E2, the summary crop: `assets-src/gen/hero_hw_summary.py` (a synthetic selftest, then every committed @hw sheet,
 *   keys only and with --bridges: each tile's content inside the crop, the label bar's rows kept above it wherever
 *   the canvas has them, px-identical frames sharing one tile). About 2 s together.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';

const run = (script: string): string => execFileSync('python3', ['-I', script], { encoding: 'utf-8' });

describe('pass HW P2 batch E: bridge rows and the summary crop', () => {
  it('E1: the bridge-row selftest passes (refusals, overrides on both paths, no-grip log)', () => {
    expect(run('assets-src/gen/hero_bridge_rows.py')).toContain('hero_bridge_rows selftest: OK');
  });
  it('E2: every committed @hw sheet\'s summary crop holds its tiles and the label bar, both modes', () => {
    const meta = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
    const n = Object.keys(meta.sheets).filter((id) => id.endsWith('@hw')).length;
    expect(n).toBe(62);                                  // pass RA: the legionnaire pair, the hunter pair, the barbarian pair, the beastmaster pair, the gravity pair, the summoner, the arquebusier pair, the ronin pair, the fencer pair, the aeronaut pair, the witch hunter pair, the dancer pair
    expect(run('assets-src/gen/hero_hw_summary.py')).toContain(`hero_hw_summary check: OK (${n} sheets)`);
  });
});
