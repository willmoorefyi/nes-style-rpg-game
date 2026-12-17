/**
 * Pass HW-S WP4 / HW-F: what the hold gate tests share (hwBladeGates.test.ts: the selftest and the sword tables;
 * hwBladeGates<Group>.test.ts: one hold group each). `hero_hw_gates.py` run as the other Python selftests are, its
 * `check --json` cases, and G10's runtime side (HeroWeaponView places every case where the twin does).
 */
import { expect } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView } from '../../src/scenes/battle/weapon/HeroWeaponView.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { ItemData } from '../../src/types/index.js';
import { blankPage, motion } from './hwFixtures.js';

const TOOL = 'assets-src/gen/hero_hw_gates.py';
export const TABLES = 'assets-src/gen/hero_hw_hold';

/** The tool's stdout; a failed run throws with its command, exit code, stdout and stderr. */
export const run = (...args: string[]): string => {
  try {
    return execFileSync('python3', ['-I', '-B', TOOL, ...args], { encoding: 'utf-8', maxBuffer: 1 << 26 });
  } catch (e) {
    const x = e as { status?: number | null; stdout?: string; stderr?: string; message?: string };
    throw new Error(`python3 -I -B ${TOOL} ${args.join(' ')} failed (exit ${String(x.status)})\n--- stdout ---\n`
      + `${x.stdout ?? ''}\n--- stderr ---\n${x.stderr ?? x.message ?? ''}`);
  }
};

export interface Case { cls: string; weapon: string; frame: string; anim: string | null; index: number; x: number; y: number;
  z: 'front' | 'back'; over: boolean }

export const tablesIn = (dir: string): number => (existsSync(dir)
  ? readdirSync(dir).filter((f) => f.endsWith('.json') && f !== 'report.json').length : 0);
/** HW-F: the hold groups with committed tables (a directory of tables under the hold directory). */
export const GROUPS = existsSync(TABLES)
  ? readdirSync(TABLES, { withFileTypes: true }).filter((d) => d.isDirectory() && tablesIn(join(TABLES, d.name)) > 0).map((d) => d.name).sort() : [];
export const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;

/** `check [args] --json`: the tool's stdout and its G10 cases. */
export function checked(...args: string[]): { out: string; cases: Case[] } {
  const dir = mkdtempSync(join(tmpdir(), 'hw-gates-'));
  try {
    const out = run('check', ...args, '--json', join(dir, 'gates.json'));
    return { out, cases: (JSON.parse(readFileSync(join(dir, 'gates.json'), 'utf8')) as { cases: Case[] }).cases };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

/** G10, the runtime's side: HeroWeaponView places every case where the twin does. */
export function parity(cases: Case[]): void {
  const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
  const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
  const m = motion();
  const sheets = new Map<string, HeroSheetFrames>();
  const sheet = (cls: string): HeroSheetFrames => {
    const id = `${cls}@hw`;
    if (!sheets.has(id)) {
      const s = atlas.sheets[id] as HwSheetEntry;
      const page = atlas.pages![s.page!];
      const tex = blankPage(page.w * atlas.scale, page.h * atlas.scale);
      tex.source.resolution = (s.texScale ?? 1) / atlas.scale;
      sheets.set(id, sliceHeroSheet(atlas, tex, id)!);
    }
    return sheets.get(id)!;
  };
  expect(cases.length).toBeGreaterThan(0);
  for (const c of cases) {
    const at = `${c.cls} ${c.weapon} ${c.anim ?? '-'}/${c.frame}`;
    const hero = sheet(c.cls);
    const wa = new WeaponArt();
    wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
    const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
    v.setWeapon(items.find((i) => i.id === c.weapon)!);
    v.show(c.frame, false, c.anim ?? undefined);
    const fr = weapons.weapons[c.weapon].frames[c.index];
    expect([v.box?.x, v.box?.y, v.box?.width, v.box?.height, v.z], at)
      .toEqual([c.x * 2, c.y * 2, fr[2] * 2, fr[3] * 2, c.z]);
    expect(v.fist.visible, at).toBe(c.over);
    if (c.over) expect(v.fist.texture, at).toBe(hero.overs[hero.poses.indexOf(c.frame.split('@')[0])]);
  }
}

/**
 * HW-F: one hold group's gates, the body of its own test file (`tests/data/hwBladeGates<Group>.test.ts`; a file a
 * group, so each stays inside the play tier's per-file budget: a `check --group` run takes about as long as the
 * sword check). G1-G15 on the group's committed tables and G10 against the runtime.
 */
export function groupGates(group: string): void {
  const n = tablesIn(join(TABLES, group));
  expect(n).toBeGreaterThan(0);
  const { out, cases } = checked('--group', group);
  expect(out).toContain(`hero_hw_gates check: OK (${n} tables in `);
  expect(out).toContain(`hold group ${group}`);
  // a group's table and the built sheet go together: the atlas build copies it into `bladeHold.groups`
  const built = Object.keys(atlas.sheets).filter((id) => (atlas.sheets[id] as HwSheetEntry).bladeHold?.groups?.some((g) => g.name === group));
  expect(built.length).toBe(n);
  // every art shape of the group's families a class equips x every row (a hammer on idle and walk: the row, no carry)
  expect(new Set(cases.map((c) => c.cls)).size).toBe(n);
  parity(cases);
}
