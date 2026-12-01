/**
 * Pass CFP: a hero class's field art is either its own user-rendered walk sheet (approved/<class>/field.png, no alias
 * left in the atlas, its own block) or, until that sheet is imported, the TEMPORARY gen/field_alias.yaml stand-in (the
 * atlas aliases it to its target's block). The class art tests call this so an import never needs a test edit.
 */
import { existsSync } from 'node:fs';
import { expect } from 'vitest';

type FieldAtlas = { sheets: Record<string, unknown>; aliases?: Record<string, string> };

export function expectFieldArt(field: FieldAtlas, standIns: Record<string, string>): void {
  for (const [cid, target] of Object.entries(standIns)) {
    if (existsSync(`assets-src/gen/approved/${cid}/field.png`)) {
      expect(field.aliases?.[cid], `${cid}: own walk sheet, so no alias`).toBeUndefined();
      expect(field.sheets[cid], cid).toBeDefined();
      expect(field.sheets[cid], `${cid}: its own block, not ${target}'s`).not.toEqual(field.sheets[target]);
    } else {
      expect(field.aliases?.[cid], `${cid}: TEMPORARY alias`).toBe(target);
      expect(field.sheets[cid], cid).toEqual(field.sheets[target]);
    }
  }
}
