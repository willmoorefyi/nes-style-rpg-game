/**
 * Pass CFP (docs/CLASS_FIELD_PACKS_PLAN.md): the hero classes' user-rendered field walk sheets. Each class with a recipe
 * in gen/field_user.yaml has an approved backend-user sheet whose source is the tracked render, its TEMPORARY stand-in
 * alias in gen/field_alias.yaml is gone, and the field atlas gives it its own block (not an alias); every class still in
 * field_alias.yaml has no approved field sheet (so an alias is never left behind an import).
 */
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';

type Recipe = { file: string; sha256: string; band: string; approved?: string };
const recipes = parse(readFileSync('assets-src/gen/field_user.yaml', 'utf-8')) as Record<string, Recipe>;
const classIds = new Set((parse(readFileSync('assets/data/classes.yaml', 'utf-8')) as { id: string }[]).map((c) => c.id));
const aliasFile = (parse(readFileSync('assets-src/gen/field_alias.yaml', 'utf-8')) ?? {}) as Record<string, string>;   // comments only once every class has its sheet
const atlas = JSON.parse(readFileSync('assets/sprites/characters-ai.json', 'utf-8')) as {
  sheets: Record<string, unknown>; aliases?: Record<string, string> };
const CLASS_SHEETS = Object.keys(recipes).filter((id) => classIds.has(id));

describe('pass CFP: the hero classes\' field walk sheets', () => {
  it('the first imports are there (diver, abyssal_knight)', () => {
    expect(CLASS_SHEETS).toEqual(expect.arrayContaining(['diver', 'abyssal_knight']));
  });

  it.each(CLASS_SHEETS)('%s: approved from its tracked render, an adult, its own atlas block, no stand-in alias', (id) => {
    const r = recipes[id];
    expect(createHash('sha256').update(readFileSync(`assets-src/gen/${r.file}`)).digest('hex')).toBe(r.sha256);
    expect(r.band).toBe('adult');
    const m = JSON.parse(readFileSync(`assets-src/gen/approved/${id}/field.json`, 'utf-8')) as {
      backend: string; source: { file: string; sha256: string }; approved: string | null };
    expect([m.backend, m.source]).toEqual(['user', { file: r.file, sha256: r.sha256 }]);
    expect(m.approved).toBeTruthy();
    expect(aliasFile[id], `${id} still aliased in field_alias.yaml`).toBeUndefined();
    expect(atlas.aliases?.[id]).toBeUndefined();
    expect(atlas.sheets[id]).toBeDefined();
  });

  it('no class left in field_alias.yaml has an approved field sheet', () => {
    const stale = Object.keys(aliasFile).filter((id) => existsSync(`assets-src/gen/approved/${id}/field.png`));
    expect(stale).toEqual([]);
  });
});
