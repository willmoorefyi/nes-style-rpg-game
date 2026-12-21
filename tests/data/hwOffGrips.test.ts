/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md RA3; docs/agents/heroes.md, "The importer on a dual class"): the off-hand
 * grips of the built hero atlas. A sheet imported from two rods a figure (the recipe's `second_rod` rows,
 * assets-src/gen/hero_hw_dual.py) carries `off: {x, y, angle, a, z}` in the grip of every key its recipe lists and
 * of the bridges between two such keys, and on no other frame; a class with a `dual` move has such a sheet.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import type { Grip } from '../../src/scenes/battle/weapon/gripPlacement.js';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';

/** The fields of a built `@hw` sheet this test reads (`grips` is optional on a sheet entry: `HwSheetEntry`). */
interface Sheet { poses: string[]; grips?: Record<string, Grip> }
interface Rod2 { shaft: string; tip: string; keys: string[] }
/** A render row; a one-figure fix render (`fixes`, hero_hw_newfix.py) redraws its `keys` with its own second rod or none. */
interface Row { second_rod?: Rod2; layout: { keys: string[] }; fixes?: { keys: string[]; second_rod?: Rod2 }[] }
/** A row's second-rod keys: its own, but a key a fix redrew is the last such fix's (h1: the dual classes' OFFHAND, CHANT_B). */
function offKeys(r: Row): string[] {
  const last = new Map<string, boolean>();
  for (const f of r.fixes ?? []) for (const k of f.keys) last.set(k, !!f.second_rod?.keys.includes(k));
  return r.layout.keys.filter((k) => last.get(k) ?? !!r.second_rod?.keys.includes(k));
}
const meta = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const recipes = parse(readFileSync('assets-src/gen/hero_hw.yaml', 'utf8')) as Record<string, { renders?: Row[] }>;
const motion = validateWeaponMotion(parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')));
const CELL = 80;

/** Per class with a second rod: the keys (lower case) that hold it, and every drawn key of those sheets. */
const dual = Object.fromEntries(Object.entries(recipes)
  .map(([cls, r]) => [cls, (r.renders ?? []).filter((row) => offKeys(row).length > 0)] as const)
  .filter(([, rows]) => rows.length > 0)
  .map(([cls, rows]) => [cls, { off: rows.flatMap((r) => offKeys(r).map((k) => k.toLowerCase())),
    keys: rows.flatMap((r) => r.layout.keys.map((k) => k.toLowerCase())) }]));
const sheet = (cls: string): Sheet => meta.sheets[`${cls}@hw`] as unknown as Sheet;
/** A sheet's grips by frame (none: an empty table), so a frame without a grip reads as undefined. */
const gripsOf = (s: Sheet): Record<string, Grip | undefined> => s.grips ?? {};

describe('pass RA3: the off-hand grips of a two-rod sheet', () => {
  it('the barbarian is imported from two rods; every class with a dual move has a two-rod sheet', () => {
    expect(Object.keys(dual)).toContain('barbarian');
    const dualMoves = Object.entries(motion.attackMoves ?? {}).filter(([, r]) => Object.values(r.moves).some((m) => m.place === 'dual')).map(([c]) => c);
    expect(dualMoves).toContain('barbarian');
    for (const c of dualMoves) expect(Object.keys(dual), c).toContain(c);
  });

  it.each(Object.keys(dual))('%s: an off grip on each second-rod key, inside the cell, and on no key without a second rod', (cls) => {
    const grips = gripsOf(sheet(cls));
    for (const k of dual[cls].keys) {
      const off = grips[k]?.off;
      if (!dual[cls].off.includes(k)) { expect(off, k).toBeUndefined(); continue; }
      expect(off, k).toBeDefined();
      expect(off!.x >= 0 && off!.x < CELL && off!.y >= 0 && off!.y <= CELL + 4, `${k} point`).toBe(true);
      expect(off!.angle >= 0 && off!.angle < 360 && Number.isInteger(off!.a) && off!.a! >= 0 && off!.a! < 32, `${k} angle`).toBe(true);
      expect(['front', 'back'], k).toContain(off!.z);
      // the two hands are apart: the off grip is not the main grip
      const g = grips[k];
      expect(g, `${k} main grip`).toBeDefined();
      expect(Math.hypot(off!.x - g!.x, off!.y - g!.y), `${k} apart`).toBeGreaterThan(4);
    }
  });

  it.each(Object.keys(dual))('%s: the bridges of its idle and of its two-rod moves carry the off grip between their keys', (cls) => {
    const e = sheet(cls);
    const grips = gripsOf(e);
    // RA5: a move drawn with one rod (the sky captain's swoop and its two-handed flourish) has no off grip on its
    // keys, and none on its bridges either: the off weapon is put away for it
    const all = e.poses.filter((p) => /^mv_.+_k1$/.test(p)).map((p) => p.slice(0, -3));
    const moves = all.filter((m) => grips[`${m}_k1`]?.off);
    expect(moves.length).toBeGreaterThan(0);
    for (const m of all.filter((x) => !moves.includes(x))) for (const b of ['b1', 'b2', 'b3']) expect(grips[`${m}_${b}`]?.off, `${m}_${b}`).toBeUndefined();
    for (const f of ['idle_b', ...moves.flatMap((m) => [`${m}_b1`, `${m}_b2`, `${m}_b3`])]) expect(grips[f]?.off, f).toBeDefined();
  });

  it('a one-rod sheet has no off grip', () => {
    for (const [id, s] of Object.entries(meta.sheets)) {
      if (!id.endsWith('@hw') || dual[id.replace('@hw', '')]) continue;
      for (const [f, g] of Object.entries(gripsOf(s as unknown as Sheet))) expect(g?.off, `${id} ${f}`).toBeUndefined();
    }
  });
});
