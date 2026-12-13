/**
 * Pass HW D-HW36: the review sheets place weapons as the game does. HeroWeaponView (idle hold, hafted kneel hold,
 * ground rule) against its Python twin (hero_hw_poses.HoldAtlas.placement through hero_hw_ground.py --cases) on the
 * real atlas, every class with seven weapons on ten frames; at least 40 of the cases are moved by the ground rule.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView } from '../../src/scenes/battle/weapon/HeroWeaponView.js';
import { placeWeapon, type Grip } from '../../src/scenes/battle/weapon/gripPlacement.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import { footRowOf, type PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { ItemData } from '../../src/types/index.js';
import { blankPage, hwSheet, motion } from '../helpers/hwFixtures.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const m = motion();
const CLASSES = ['warrior', 'knight', 'thief', 'ninja', 'monk', 'master', 'white_mage', 'white_wizard', 'black_mage',
  'black_wizard', 'red_mage', 'red_wizard'];
const WEAPONS = ['long_sword', 'great_axe', 'hand_axe', 'staff', 'hammer', 'masamune', 'giant_sword'];
const FRAMES = ['ready', 'kneel_in1', 'kneel', 'kneel_b', 'cast', 'hurt', 'walk_a', 'chant_b', 'slash_follow', 'victory_b'];

interface Py { index: number; x: number; y: number; z: 'front' | 'back' }

describe('D-HW36 ground rule and holds: the runtime and the review twin agree on the real atlas', () => {
  const cases: [string, string, string][] = [];
  for (const cls of CLASSES) {
    const grips = (atlas.sheets[`${cls}@hw`] as HwSheetEntry).grips ?? {};
    for (const w of WEAPONS) for (const f of FRAMES) if (grips[f] && !grips[f].drop && weapons.weapons[w]) cases.push([cls, w, f]);
  }
  const py = JSON.parse(execFileSync('python3', ['-I', 'assets-src/gen/hero_hw_ground.py', '--cases', JSON.stringify(cases)],
    { encoding: 'utf-8', maxBuffer: 1 << 24 })) as (Py | null)[];

  it(`${cases.length} cases, every placement equal (frame, top-left)`, () => {
    expect(py.length).toBe(cases.length);
    let moved = 0;
    cases.forEach(([cls, w, f], k) => {
      const wa = new WeaponArt();
      wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
      const grips = ((atlas.sheets[`${cls}@hw`] as HwSheetEntry).grips ?? {}) as Record<string, Grip>;
      const hero = { ...hwSheet(), id: `${cls}@hw`, grips, footRow: footRowOf(atlas, `${cls}@hw`) };
      const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
      v.setWeapon(items.find((i) => i.id === w)!);
      v.show(f, false);
      const b = v.box!;
      const p = py[k]!;
      const fr = weapons.weapons[w].frames[p.index];
      const at = `${cls} ${w} ${f}`;
      expect([b.x, b.y, b.width, b.height], at).toEqual([p.x * 2, p.y * 2, fr[2] * 2, fr[3] * 2]);
      const raw = placeWeapon(grips[f], weapons.weapons[w].frames, 2)!;
      if (raw.index !== p.index && raw.index === (grips[f].a ?? raw.index) && !(f.startsWith('kneel') || f === 'ready')) moved++;
    });
    expect(moved).toBeGreaterThanOrEqual(40);
  });
});
