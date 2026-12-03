import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import {
  NAME_WIDTH, PAGE, SANDBOX_ID, debugRows, fitName, helpLines, pageIndex, rowLabel,
} from '../../../src/scenes/debugMenu/debugMenuModel.js';

const scenarios = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as
  { id: string; name: string; mode?: string }[];

describe('debug menu model (QOL debug)', () => {
  it('the first row is the battle sandbox, then every scenario in file order', () => {
    const rows = debugRows(scenarios);
    expect(rows[0]).toMatchObject({ kind: 'sandbox', id: SANDBOX_ID });
    expect(rowLabel(rows[0])).toBe('Battle sandbox');
    expect(rows.slice(1).map((r) => r.id)).toEqual(scenarios.map((s) => s.id));
    expect(rows.length).toBe(scenarios.length + 1);
  });

  it('tags field scenarios FIELD and the rest BATTLE', () => {
    const rows = debugRows([{ id: 'a', name: 'A fight' }, { id: 'b', name: 'B town', mode: 'field' },
      { id: 'c', name: 'C fight', mode: 'battle' }]);
    expect(rows.slice(1).map((r) => r.tag)).toEqual(['BATTLE', 'FIELD', 'BATTLE']);
    expect(rowLabel(rows[1])).toBe('BATTLE A fight');
    expect(rowLabel(rows[2])).toBe('FIELD  B town');
  });

  it('fits a long name to the width with an ellipsis; a short one is kept', () => {
    expect(fitName('Short', 10)).toBe('Short');
    expect(fitName('0123456789', 10)).toBe('0123456789');
    expect(fitName('0123456789A', 10)).toBe('012345678…');
    for (const row of debugRows(scenarios)) expect(rowLabel(row).length).toBeLessThanOrEqual(NAME_WIDTH + 7);
    const long = debugRows(scenarios).find((r) => r.name.length > NAME_WIDTH);
    expect(long, 'the yaml has a name longer than the row').toBeDefined();
    expect(rowLabel(long!).endsWith('…')).toBe(true);
  });

  it('pages by 10, stopping at the ends, and a page past an end wraps to the other end', () => {
    expect(PAGE).toBe(10);
    expect(pageIndex(0, 1, 307)).toBe(10);
    expect(pageIndex(25, -1, 307)).toBe(15);
    expect(pageIndex(4, -1, 307)).toBe(0);       // stops at the top
    expect(pageIndex(300, 1, 307)).toBe(306);    // stops at the bottom
    expect(pageIndex(0, -1, 307)).toBe(306);     // already at the top: wraps
    expect(pageIndex(306, 1, 307)).toBe(0);      // already at the bottom: wraps
    expect(pageIndex(0, 1, 0)).toBe(0);
  });

  it('the help lines give the id and the full name', () => {
    const rows = debugRows([{ id: 'r_menus', name: 'R - every field menu', mode: 'field' }]);
    expect(helpLines(rows[1])).toEqual(['r_menus (field)', 'R - every field menu']);
    expect(helpLines(rows[0])[0]).toContain('sandbox');
  });
});
