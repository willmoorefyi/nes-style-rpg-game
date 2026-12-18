/**
 * Pass HW-F (the weapon families), package F4: the mechanical gates on the committed tables of a hold group, as
 * tests/data/hwBladeGates.test.ts runs them on the sword tables (one file a kind of run, so each stays inside the
 * play tier's file budget).
 * - `hero_hw_gates.py check --group G`: every committed table under `assets-src/gen/hero_hw_hold/<G>/` passes the
 *   gates of its handling model (the staff: hero_hw_gates_pole.py) with its own intent table: G1 to G10 and G15. G11
 *   needs a pre-change snapshot and is skipped; G12 and G13 are the same for every group and G14 (the tables rebuild
 *   byte for byte) is hwHoldGroups.test.ts's, so they are left to those runs (`--only`).
 * - G10, the runtime's side: for every case the tool lists (class x art shape x hold row, `ready@walk` inside the walk
 *   alone) HeroWeaponView places the weapon where the twin does (tests/helpers/hwGateCases.ts): a planted pole
 *   standing on the ground, a pole gripped at its middle, the layer, the over cell.
 * A group with no committed table has nothing to judge here (hwHoldGroups.test.ts holds its empty run).
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../src/rendering/heroSheet.js';
import { expectRuntimeCases, type GateCase } from '../helpers/hwGateCases.js';

const TOOL = 'assets-src/gen/hero_hw_gates.py';
const TABLES = 'assets-src/gen/hero_hw_hold';
const ONLY = 'G1,G2,G3,G4,G5,G6,G7,G8,G9,G10,G15';

/** The classes with a committed table of hold group `g`. */
const classesOf = (g: string): string[] => (existsSync(`${TABLES}/${g}`)
  ? readdirSync(`${TABLES}/${g}`).filter((f) => f.endsWith('.json') && f !== 'report.json').map((f) => f.replace('.json', '')) : []);
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
/** The groups turned on: staff (F4). A group is added here when its tables are committed. */
const GROUPS = ['staff'];
/** D-HW42b: a rod class has no hold table, so a group whose last table left (staff: the black mage) has nothing to gate. */
const LIVE = GROUPS.filter((g) => classesOf(g).length > 0);

describe('pass HW-F: the gates of the committed hold groups', () => {
  it('the groups with a committed table are gated (none while every class is on rod copies, D-HW42b)', () => {
    expect(LIVE.every((g) => GROUPS.includes(g))).toBe(true);
  });
  it.each(LIVE)('%s: its tables are committed and built into the sheets', (g) => {
    const classes = classesOf(g);
    expect(classes.length).toBeGreaterThan(0);
    for (const cls of classes) {
      const built = (atlas.sheets[`${cls}@hw`] as HwSheetEntry).bladeHold?.groups?.find((t) => t.name === g);
      const table = JSON.parse(readFileSync(`${TABLES}/${g}/${cls}.json`, 'utf8')) as { frames: Record<string, unknown> };
      expect(Object.keys(built?.frames ?? {}).sort(), cls).toEqual(Object.keys(table.frames).sort());
    }
  });

  it.each(LIVE)('%s: G1 to G10 and G15 on every committed table, and G10 against the runtime', (g) => {
    const dir = mkdtempSync(join(tmpdir(), 'hw-group-gates-'));
    let out: string;
    let cases: GateCase[];
    try {
      const args = ['-I', '-B', TOOL, 'check', '--group', g, '--only', ONLY, '--json', join(dir, 'gates.json')];
      try {
        out = execFileSync('python3', args, { encoding: 'utf-8', maxBuffer: 1 << 26 });
      } catch (e) {
        const x = e as { status?: number | null; stdout?: string; stderr?: string; message?: string };
        throw new Error(`python3 ${args.join(' ')} failed (exit ${String(x.status)})\n--- stdout ---\n`
          + `${x.stdout ?? ''}\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
      }
      cases = (JSON.parse(readFileSync(join(dir, 'gates.json'), 'utf8')) as { cases: GateCase[] }).cases;
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
    expect(out).toContain(`hero_hw_gates check: OK (${classesOf(g).length} tables in `);
    expect(out).toContain(`hold group ${g}`);
    // every class x art shape x row is a case, with no animation and inside each animation showing the frame
    expect(cases.length).toBeGreaterThan(classesOf(g).length * 30);
    expect(cases.some((c) => c.frame === 'ready' && c.anim === 'walk')).toBe(true);
    expectRuntimeCases(cases);
  }, 300_000);
});
