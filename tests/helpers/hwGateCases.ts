/**
 * Pass HW-S WP4, gate G10, the runtime's side (shared by tests/data/hwBladeGates.test.ts, the sword tables, and
 * tests/data/hwHoldGroupGates.test.ts, a hold group's tables): for every case `hero_hw_gates.py check --json` lists
 * (class x art shape x hold row, with no animation and inside each animation showing the frame) HeroWeaponView places
 * the weapon where the review twin does: frame index, x, y, layer, and the over cell on / off.
 */
import { expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView } from '../../src/scenes/battle/weapon/HeroWeaponView.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { ItemData } from '../../src/types/index.js';
import { blankPage, motion } from './hwFixtures.js';

/** One case of the gates tool's `cases`: where the twin places `weapon` on `frame` (inside `anim`, or with none). */
export interface GateCase { cls: string; weapon: string; frame: string; anim: string | null; index: number; x: number;
  y: number; z: 'front' | 'back'; over: boolean }

/** Every case against the runtime on the committed atlas; a difference fails with the case named. */
export function expectRuntimeCases(cases: GateCase[]): void {
  const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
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
    if (c.over) expect(v.fist.texture, at).toBe(hero.overs[hero.poses.indexOf(c.frame)]);
  }
}
