/**
 * The Western Keep's bats (playtest 2026-12-03: the original's Northwest Castle holds bats and Astos, nobody else): the user's
 * ChatGPT cave bat field sheet `bat`, imported with `hover: true` (each frame keeps its drawn height, so the bat flies
 * above the ground row instead of standing on it) and `walk: hop` (it flaps through its three frames, no leg cut-outs).
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { readRgbaPng } from '../helpers/pngAlpha.js';

const rec = (parse(readFileSync('assets-src/gen/field_user.yaml', 'utf-8')) as Record<string, {
  file: string; sha256: string; band: string; walk?: string; hover?: boolean }>).bat;
const meta = JSON.parse(readFileSync('assets-src/gen/approved/bat/field.json', 'utf-8')) as {
  backend: string; source: { file: string; sha256: string }; walk?: string };
const npcs = (map: string) => (parse(readFileSync(`assets-src/maps/${map}.yaml`, 'utf-8')) as {
  npcs: { id: string; sprite: string; wander?: boolean }[] }).npcs;

describe('the Western Keep\'s bats', () => {
  it('the approved sheet is the tracked render, a hovering flier', () => {
    expect(createHash('sha256').update(readFileSync(`assets-src/gen/${rec.file}`)).digest('hex')).toBe(rec.sha256);
    expect([rec.band, rec.walk, rec.hover]).toEqual(['bat', 'hop', true]);
    expect([meta.backend, meta.source.sha256, meta.walk]).toEqual(['user', rec.sha256, 'hop']);
  });

  it('every frame hovers: nothing reaches the ground rows (the last 20 of each 96-row cell)', () => {
    const img = readRgbaPng('assets-src/gen/approved/bat/field.png');
    for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
      let lowest = -1;
      for (let y = 0; y < 96; y++) for (let x = 0; x < 48; x++) {
        if (img.data[((r * 96 + y) * img.width + c * 48 + x) * 4 + 3] > 0) lowest = y;
      }
      expect(lowest, `cell ${r},${c} drawn`).toBeGreaterThan(0);
      expect(lowest, `cell ${r},${c} hovers`).toBeLessThan(76);
    }
  });

  it('two bats on each floor, wandering', () => {
    for (const m of ['western-keep-1f', 'western-keep-2f']) {
      const bats = npcs(m).filter((n) => n.sprite === 'bat');
      expect(bats.length, m).toBe(2);
      expect(bats.every((b) => b.wander)).toBe(true);
    }
  });
});
