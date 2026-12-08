/**
 * Pass CS-2 (docs/CLASSIC_SITES_PLAN.md 4.3, 7.1 site 6): site cs06's solver checks hold, and the Moon Ring's five
 * moon steps (M3) set CS06_WELL only in the order of the moon's phases, with a line on each step and on a reset.
 */
import { describe, expect, it } from 'vitest';
import { loadSiteRepo, solverInput } from '../../src/sites/siteLoad.js';
import { solveSite } from '../../src/sites/siteSolver.js';
import { sequenceStep } from '../../src/systems/fieldRulesSites.js';

const repo = loadSiteRepo();
const grove = repo.map('elf-moonwell')!;
const walk = grove.sequences!.find((s) => s.id === 'cs06_moon_walk')!;

/** The flags set by stepping on `order` (indices into the walk's cells) from a fresh map load. */
function stepAll(order: number[]): { flags: string[]; lines: string[] } {
  let progress = new Map<string, number>();
  const flags: string[] = [];
  const lines: string[] = [];
  for (const i of order) {
    const [x, y] = walk.cells[i];
    const r = sequenceStep(grove, progress, { x, y }, new Set(flags));
    progress = r.progress;
    flags.push(...r.setFlags);
    lines.push(...r.lines);
  }
  return { flags, lines };
}

describe('site cs06', () => {
  it('the solver finds every chest, the boss and the anchors from each door, and a way out from every state', () => {
    const input = solverInput(repo, repo.sites.sites.find((s) => s.id === 'cs06')!);
    if (typeof input === 'string') throw new Error(input);
    const r = solveSite(input);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(100);
  });

  it('the moon steps in phase order (new to full) set CS06_WELL; any other order never does', () => {
    expect(walk.flag).toBe('CS06_WELL');
    expect(walk.cells).toHaveLength(5);
    const ok = stepAll([0, 1, 2, 3, 4]);
    expect(ok.flags).toEqual(['CS06_WELL']);
    expect(ok.lines.filter((l) => l === walk.stepText![0])).toHaveLength(4);
    const perms = (a: number[]): number[][] => (a.length <= 1 ? [a] : a.flatMap((x, i) =>
      perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p])));
    for (const p of perms([0, 1, 2, 3, 4])) {
      if (p.join() === '0,1,2,3,4') continue;
      expect(stepAll(p).flags, p.join()).toEqual([]);
    }
    const reset = stepAll([0, 1, 3]);
    expect(reset.lines[reset.lines.length - 1]).toBe(walk.resetText![0]);
  });

  it('the well down needs CS06_WELL (its gate and its transitions)', () => {
    const down = grove.transitions.filter((t) => t.targetMap === 'elf-moonwell-b1');
    expect(down.length).toBeGreaterThan(0);
    for (const t of down) expect(t.requiredFlag).toBe('CS06_WELL');
    for (const t of down) expect(grove.keyItemGates?.some((g) => g.x === t.x && g.y === t.y && g.requiredFlag === 'CS06_WELL')).toBe(true);
  });
});
