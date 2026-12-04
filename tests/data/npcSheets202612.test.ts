/**
 * The user's NPC field sheets of 2026-12-04: Lufenia's scholar, apprentice and matron (packs luf_scholar / luf_youth /
 * luf_matron, sharing the town out so no sheet is on more than 3 of its people) and Queen Jane (pack queen). Each is
 * the tracked render, placed, untinted.
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';

const recipes = parse(readFileSync('assets-src/gen/field_user.yaml', 'utf-8')) as Record<string, { file: string; sha256: string }>;
const npcs = (map: string) => (parse(readFileSync(`assets-src/maps/${map}.yaml`, 'utf-8')) as {
  npcs: { id: string; sprite: string; tint?: string }[] }).npcs;
const PLACES: Record<string, string> = { luf_scholar: 'lufenia', luf_youth: 'lufenia', luf_matron: 'lufenia', queen: 'cornelia-castle-2f' };

describe('the 2026-12-04 NPC sheets', () => {
  it.each(Object.entries(PLACES))('%s: the tracked render, approved by the user, placed untinted in %s', (id, map) => {
    const r = recipes[id];
    expect(createHash('sha256').update(readFileSync(`assets-src/gen/${r.file}`)).digest('hex')).toBe(r.sha256);
    const m = JSON.parse(readFileSync(`assets-src/gen/approved/${id}/field.json`, 'utf-8')) as { backend: string; approved: string };
    expect([m.backend, m.approved]).toEqual(['user', '2026-12-04']);
    const placed = npcs(map).filter((n) => n.sprite === id);
    expect(placed.length).toBeGreaterThan(0);
    expect(placed.every((n) => n.tint === undefined)).toBe(true);
  });

  it('Queen Jane wears her own sheet beside the King', () => {
    expect(npcs('cornelia-castle-2f').find((n) => n.id === 'queen')?.sprite).toBe('queen');
  });
});
