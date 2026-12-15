/**
 * Pass HW-S (the sword hold): the blade hold table of a `<class>@hw` sheet (bladeHold.ts), on fixtures of the atlas
 * contract. Family scoping: a sword and a katana take the hold, every other family and every frame without a row take
 * the old path (recorded grip, weapon hand rules, fist band patch) unchanged. A front hold draws the over texture, a
 * back hold draws nothing over the weapon, and the old fist patch is never drawn with a hold. `boxAt` follows the hold.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { bladeGrip, bladeHoldFor, holdGrip, type BladeHold } from '../../../../src/scenes/battle/weapon/bladeHold.js';
import { placeWeapon } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { stoneTextures } from '../../../../src/scenes/battle/fx/stoneTextures.js';
import { HW_POSES, WEAPON_META, blankPage, hwMeta, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const m = motion();
/** The first item of every weapon family (items.yaml order): sword and katana take the hold, the other eight do not. */
const BY_FAMILY = new Map<string, ItemData>();
for (const i of items) if (i.type === 'weapon' && i.family && !BY_FAMILY.has(i.family)) BY_FAMILY.set(i.family, i);
const OPTED = ['sword', 'katana'];
const OTHERS = [...BY_FAMILY.keys()].filter((f) => !OPTED.includes(f));

/** Every family's item drawn with the fixture's long sword frames (the staff keeps its own). */
const META: WeaponAtlasMeta = { ...WEAPON_META, weapons: { ...WEAPON_META.weapons } };
for (const i of BY_FAMILY.values()) META.weapons[i.id] ??= WEAPON_META.weapons.long_sword;

const BANDS = Math.ceil(HW_POSES.length / 24);
/** ready: a front hold with the fist over the hilt; defend: a back hold; slash_strike: a front hold with no over cell
 *  (a hidden hand); hurt: a hold on a frame with no recorded grip. Points high enough that the ground rule rests. */
const HOLD: BladeHold = {
  families: OPTED,
  overRow: 2 * BANDS,
  frames: {
    ready: { x: 34, y: 40, a: 4, z: 'front', over: true },
    defend: { x: 46, y: 42, a: 30, z: 'back' },
    slash_strike: { x: 22, y: 38, a: 30, z: 'front' },
    hurt: { x: 30, y: 44, a: 2, z: 'back' },
  },
};

function sheet(hold?: BladeHold): HeroSheetFrames {
  const meta = hwMeta();
  if (hold) (meta.sheets['warrior@hw'] as HwSheetEntry).bladeHold = hold;
  return sliceHeroSheet(meta, blankPage(24 * 80 * 2, 3 * BANDS * 80 * 2), 'warrior@hw')!;
}

function view(hero: HeroSheetFrames, item: ItemData): HeroWeaponView {
  const wa = new WeaponArt();
  wa.setData(META, blankPage(1280, 64), m);
  const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
  v.setWeapon(item);
  return v;
}

/** What a view shows on a frame: the weapon's box and layer, and the fist sprite's texture rect when it is drawn. */
function shown(v: HeroWeaponView, frame: string, anim?: string): unknown[] {
  v.show(frame, false, anim);
  const f = v.fist.visible ? v.fist.texture.frame : null;
  return [v.box, v.z, v.weapon.visible, f && [f.x, f.y, f.width, f.height], v.boxAt(frame, anim)];
}

describe('HW-S bladeHold: the table lookup (pure)', () => {
  it('a row only for an opted-in family on a frame that has one', () => {
    expect(bladeHoldFor(HOLD, 'sword', 'ready')).toBe(HOLD.frames.ready);
    expect(bladeHoldFor(HOLD, 'katana', 'defend')).toBe(HOLD.frames.defend);
    for (const f of OTHERS) expect(bladeHoldFor(HOLD, f, 'ready'), f).toBeNull();
    expect(bladeHoldFor(HOLD, 'sword', 'cast')).toBeNull();                // no row: the old path
    expect(bladeHoldFor(HOLD, undefined, 'ready')).toBeNull();             // bare hands
    expect(bladeHoldFor(undefined, 'sword', 'ready')).toBeNull();          // a sheet without the table
    for (const f of ['constructor', 'toString', '__proto__']) expect(bladeHoldFor(HOLD, 'sword', f), f).toBeNull();
  });
  it('a row as a grip: the angle is the index on the 32-angle grid', () => {
    expect(holdGrip(HOLD.frames.ready)).toEqual({ x: 34, y: 40, a: 4, angle: 45, z: 'front' });
    expect(holdGrip({ x: 1, y: 2, a: 30, z: 'back' })).toEqual({ x: 1, y: 2, a: 30, angle: 337.5, z: 'back' });
    expect(holdGrip({ x: 1, y: 2, a: 34, z: 'back' }).a).toBe(2);
    expect(holdGrip({ x: 1, y: 2, a: -1, z: 'back' }).angle).toBe(348.75);
  });
  it('the hold grip: no fist band patch, the over texture on a front hold with `over` only', () => {
    const s = { poses: ['ready', 'defend', 'slash_strike'], bladeHold: HOLD, overs: ['R', 'D', 'S'] };
    const hands = m.weaponHands;
    expect(bladeGrip(s, 'sword', 'ready', hands, undefined)).toEqual(
      { grip: holdGrip(HOLD.frames.ready), patch: false, over: 'R', anim: 'idle', overridden: true });
    expect(bladeGrip(s, 'sword', 'ready', hands, 'walk')?.anim).toBe('walk');       // the animation is only named
    expect(bladeGrip(s, 'katana', 'slash_strike', hands, undefined)?.over).toBeNull();   // front, no over cell
    // a back hold never draws one, even if a row said `over` (the body already covers the hilt)
    const back = { ...s, bladeHold: { ...HOLD, frames: { defend: { ...HOLD.frames.defend, over: true } } } };
    expect(bladeGrip(back, 'sword', 'defend', hands, undefined)?.over).toBeNull();
    expect(bladeGrip(s, 'staff', 'ready', hands, undefined)).toBeNull();
    expect(bladeGrip(s, 'sword', 'cast', hands, undefined)).toBeNull();
    expect(bladeGrip({ poses: s.poses }, 'sword', 'ready', hands, undefined)).toBeNull();
  });
});

describe('HW-S bladeHold: the sliced sheet', () => {
  it('an over texture for each `over` row, at the frame\'s column of the over band; none without the table', () => {
    const s = sheet(HOLD);
    const i = HW_POSES.indexOf('ready');
    expect(s.bladeHold).toBe(HOLD);
    expect(s.overs).toHaveLength(HW_POSES.length);
    expect([s.overs[i]?.frame.x, s.overs[i]?.frame.y]).toEqual([(i % 24) * 160, (2 * BANDS + Math.floor(i / 24)) * 160]);
    expect(s.overs.filter((t) => t).length).toBe(1);                       // defend, slash_strike, hurt: no over cell
    const plain = sheet();
    expect(plain.bladeHold).toBeUndefined();
    expect(plain.overs.every((t) => t === null)).toBe(true);
    // a table whose rows draw no over cell has no over band
    const none = sheet({ families: OPTED, frames: { ready: { ...HOLD.frames.ready } } });
    expect(none.overs.every((t) => t === null)).toBe(true);
  });
});

describe('HW-S bladeHold: the weapon view', () => {
  const hero = sheet(HOLD);
  const plain = sheet();

  it.each(OPTED)('a %s takes the hold: its point, angle and layer; the over texture on the front hold', (family) => {
    const item = BY_FAMILY.get(family)!;
    const v = view(hero, item);
    const frames = META.weapons[item.id].frames;
    for (const [frame, row] of Object.entries(HOLD.frames)) {
      v.show(frame, false);
      expect(v.box, frame).toEqual(placeWeapon(holdGrip(row), frames, 2)!.box);
      expect(v.z, frame).toBe(row.z);
      expect(v.boxAt(frame), frame).toEqual(v.box);                        // the lunge's reach follows the hold
    }
    v.show('ready', false);
    expect(v.fist.visible).toBe(true);
    expect(v.fist.texture).toBe(hero.overs[HW_POSES.indexOf('ready')]);
    v.show('ready', true);                                                 // stone: the grey copy of the over cell
    expect(v.fist.texture).toBe(stoneTextures.of(hero.overs[HW_POSES.indexOf('ready')]!));
    v.show('defend', false);                                               // a back hold: nothing over the weapon
    expect(v.fist.visible).toBe(false);
    // a front hold with no over cell: the fist band patch of the recorded front grip is not drawn in its place
    expect(plain.fists[HW_POSES.indexOf('slash_strike')]).not.toBeNull();
    v.show('slash_strike', false);
    expect(v.z).toBe('front');
    expect(v.fist.visible).toBe(false);
    // a frame with no recorded grip is given one by its row
    expect(view(plain, item).boxAt('hurt')).toBeNull();
    expect(v.boxAt('hurt')).not.toBeNull();
  });

  it.each(OPTED)('a %s on a frame without a row is placed exactly as on a sheet without the table', (family) => {
    const item = BY_FAMILY.get(family)!;
    const a = view(hero, item);
    const b = view(plain, item);
    const free = HW_POSES.filter((p) => !(p in HOLD.frames));
    expect(free.length).toBeGreaterThan(30);
    for (const frame of free) for (const anim of [undefined, 'walk', 'cast']) expect(shown(a, frame, anim), frame).toEqual(shown(b, frame, anim));
  });

  it.each(OTHERS)('a %s never takes the hold: every frame as on a sheet without the table', (family) => {
    const item = BY_FAMILY.get(family)!;
    const a = view(hero, item);
    const b = view(plain, item);
    for (const frame of HW_POSES) for (const anim of [undefined, 'walk', 'cast']) expect(shown(a, frame, anim), `${frame} ${anim}`).toEqual(shown(b, frame, anim));
    a.show('ready', false, 'cast');
    expect(a.fist.visible ? a.fist.texture : null).not.toBe(hero.overs[HW_POSES.indexOf('ready')]);
  });

  it('the families under test cover all ten, two of them opted in', () => {
    expect(BY_FAMILY.size).toBe(10);
    expect(OTHERS).toHaveLength(8);
  });
});
