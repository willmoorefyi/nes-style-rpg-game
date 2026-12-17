/**
 * Pass HW-F (the weapon families): several hold tables a sheet, one a hold group (bladeHold.ts `groups`), on
 * fixtures of the atlas contract. Group scoping: a weapon takes the table whose families name its family (the sword
 * table stays the sheet's own); a `<frame>@<animation>` row wins inside that animation; a frame with a row is placed
 * by the row alone (`placeHold`: a `plant` row stands on the ground, a `mid` table is gripped at the middle), so the
 * idle hold, the midpoint grip and the carry grip are bypassed; a group or frame without a row draws exactly as on a
 * sheet without the group.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { bladeGrip, bladeHoldFor, holdGrip, holdOf, holdTableFor, overFrames, placeHold,
  type BladeHold } from '../../../../src/scenes/battle/weapon/bladeHold.js';
import { placeWeapon, type WeaponFrame } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { placeHeld } from '../../../../src/scenes/battle/weapon/idleHold.js';
import { midFrames } from '../../../../src/scenes/battle/weapon/midGrip.js';
import { carryGripFor } from '../../../../src/scenes/battle/weapon/carryGrip.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { HW_POSES, WEAPON_META, blankPage, hwMeta, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const m = motion();
const BY_FAMILY = new Map<string, ItemData>();
for (const i of items) if (i.type === 'weapon' && i.family && !BY_FAMILY.has(i.family)) BY_FAMILY.set(i.family, i);
/** Every family's item drawn with the fixture's long sword frames (the staff keeps its own, 50 px long). */
const META: WeaponAtlasMeta = { ...WEAPON_META, weapons: { ...WEAPON_META.weapons } };
for (const i of BY_FAMILY.values()) META.weapons[i.id] ??= WEAPON_META.weapons.long_sword;

const BANDS = Math.ceil(HW_POSES.length / 24);
const SWORD: BladeHold = { families: ['sword', 'katana'], overRow: 2 * BANDS, frames: { ready: { x: 34, y: 40, a: 4, z: 'front', over: true } } };
/** staff: `ready` planted (idle), carried in the walk under its own key, `defend` carried in front with the fist
 *  over the pole; haft: `ready` on the lower haft (one row for idle and walk), `hurt` on a frame with no recorded grip. */
const HOLD: BladeHold = {
  ...SWORD,
  groups: [
    { name: 'haft', families: ['hammer', 'axe'],
      frames: { ready: { x: 30, y: 44, a: 2, z: 'back' }, hurt: { x: 30, y: 44, a: 2, z: 'back' } } },
    { name: 'staff', families: ['staff'], mid: 0.5, minHead: 6,
      frames: { ready: { x: 30, y: 40, a: 8, z: 'back', plant: true }, 'ready@walk': { x: 30, y: 40, a: 6, z: 'back' },
        defend: { x: 46, y: 42, a: 5, z: 'front', over: true } } },
  ],
};
const GROUPED = ['hammer', 'axe', 'staff'];
const FREE = [...BY_FAMILY.keys()].filter((f) => !GROUPED.includes(f) && !SWORD.families.includes(f));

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

describe('HW-F hold groups: the table lookup (pure)', () => {
  const [haft, staff] = HOLD.groups!;
  it('a weapon takes the table of its family: the sheet\'s own (sword, katana) or a group\'s', () => {
    expect(holdTableFor(HOLD, 'sword')).toBe(HOLD);
    expect(holdTableFor(HOLD, 'hammer')).toBe(haft);
    expect(holdTableFor(HOLD, 'axe')).toBe(haft);
    expect(holdTableFor(HOLD, 'staff')).toBe(staff);
    for (const f of FREE) expect(holdTableFor(HOLD, f), f).toBeNull();
    expect(holdTableFor(SWORD, 'staff')).toBeNull();                       // a sheet with the sword table alone
    expect(holdTableFor(undefined, 'staff')).toBeNull();
    expect(holdTableFor(HOLD, undefined)).toBeNull();
  });
  it('a row of the weapon\'s own group only; `<frame>@<animation>` wins inside that animation', () => {
    expect(bladeHoldFor(HOLD, 'sword', 'ready')).toBe(HOLD.frames.ready);
    expect(bladeHoldFor(HOLD, 'hammer', 'ready')).toBe(haft.frames.ready);
    expect(bladeHoldFor(HOLD, 'hammer', 'ready', 'walk')).toBe(haft.frames.ready);   // no key of its own: the frame's
    expect(bladeHoldFor(HOLD, 'staff', 'ready')).toBe(staff.frames.ready);
    expect(bladeHoldFor(HOLD, 'staff', 'ready', 'idle')).toBe(staff.frames.ready);
    expect(bladeHoldFor(HOLD, 'staff', 'ready', 'walk')).toBe(staff.frames['ready@walk']);
    expect(bladeHoldFor(HOLD, 'staff', 'ready@walk')).toBe(staff.frames['ready@walk']);   // (the key itself: an own key)
    expect(bladeHoldFor(HOLD, 'staff', 'hurt')).toBeNull();                // the haft's row is not the staff's
    expect(bladeHoldFor(HOLD, 'sword', 'defend')).toBeNull();              // nor the staff's the sword's
    for (const f of ['constructor', 'toString', '__proto__']) expect(bladeHoldFor(HOLD, 'staff', f, 'walk'), f).toBeNull();
  });
  it('the over band: a frame has a cell when any table\'s row of it says `over`', () => {
    expect([...overFrames(HOLD)].sort()).toEqual(['defend', 'ready']);
    expect([...overFrames(SWORD)]).toEqual(['ready']);
    expect(overFrames(undefined).size).toBe(0);
    const keyed: BladeHold = { families: [], frames: {}, groups: [{ name: 'staff', families: ['staff'],
      frames: { 'ready@walk': { x: 1, y: 2, a: 3, z: 'front', over: true } } }] };
    expect([...overFrames(keyed)]).toEqual(['ready']);                     // a keyed row's cell is its frame's
  });
  it('the hold grip carries how the row is placed; the sword table\'s grip is exactly the sword pass\'s', () => {
    const s = { poses: ['ready', 'defend'], bladeHold: HOLD, overs: ['R', 'D'] };
    const hands = m.weaponHands;
    const sword = bladeGrip(s, 'sword', 'ready', hands, undefined)!;
    expect(sword).toEqual({ grip: holdGrip(HOLD.frames.ready), patch: false, over: 'R', anim: 'idle', overridden: true });
    expect(holdOf(sword)).toEqual({});
    const planted = bladeGrip(s, 'staff', 'ready', hands, undefined)!;
    expect(planted.hold).toEqual({ plant: true, mid: 0.5, minHead: 6 });
    expect(planted.over).toBeNull();                                       // a back hold: the sword's over cell is not its
    expect(bladeGrip(s, 'staff', 'ready', hands, 'walk')!.hold).toEqual({ mid: 0.5, minHead: 6 });
    expect(bladeGrip(s, 'staff', 'defend', hands, undefined)!.over).toBe('D');
    expect(holdOf(bladeGrip(s, 'hammer', 'ready', hands, 'walk')!)).toEqual({});
    expect(bladeGrip(s, 'knife', 'ready', hands, undefined)).toBeNull();
    expect(holdOf({ grip: null, patch: true, overridden: false })).toBeUndefined();   // no hold: the family modules
  });
});

describe('HW-F hold groups: the placement of a row (pure)', () => {
  const pole = META.weapons.staff.frames;
  const mot = m.groundRule;
  /** The fixture's frames are one box at every angle; index 8 (90 degrees) drawn upright: 4 x 50, the grip 4 px up. */
  const upright = pole.map((f, i): WeaponFrame => (i === 8 ? [f[0], f[1], 4, 50, 2, 46] : f));
  it('a `plant` row stands upright through the point, its foot on the ground line', () => {
    const g = holdGrip({ x: 30, y: 40, a: 8, z: 'back' });
    const p = placeHold(g, { plant: true, mid: 0.5, minHead: 6 }, upright, 2, 76, mot)!;
    expect(p).toEqual(placeHeld(g, { angle: 90, dx: 0, minHead: 6 }, upright, 2, 76));
    expect([p.box.x, p.box.y + p.box.height]).toEqual([(30 - 2) * 2, 77 * 2]);
    // too short to stand with 60 px above the fist: at its own grip, as the idle hold falls back
    const low = placeHold(g, { plant: true, minHead: 60 }, upright, 2, 76, mot)!;
    expect(low.box.y + low.box.height).toBe((40 - 46 + 50) * 2);
    // without the sheet's soles row nothing is planted: the row's point takes the frame's grip
    expect(placeHold(g, { plant: true, minHead: 6 }, upright, 2, undefined, mot)).toEqual(placeWeapon(g, upright, 2));
  });
  it('a `mid` table grips the weapon at that fraction; no `mid`, the art\'s own grip point', () => {
    const g = holdGrip({ x: 30, y: 30, a: 6, z: 'back' });
    expect(placeHold(g, { mid: 0.5, minHead: 6 }, pole, 2, 76, mot)).toEqual(placeWeapon(g, midFrames(pole, 0.5), 2));
    expect(placeHold(g, {}, pole, 2, 76, mot)).toEqual(placeWeapon(g, pole, 2));
    expect(placeHold(g, {}, pole, 2, undefined, mot)).toEqual(placeWeapon(g, pole, 2));
  });
});

describe('HW-F hold groups: the weapon view', () => {
  const hero = sheet(HOLD);
  const plain = sheet(SWORD);
  const staff = BY_FAMILY.get('staff')!;
  const hammer = BY_FAMILY.get('hammer')!;
  const pole = META.weapons[staff.id].frames;

  it('a staff: planted by its row in idle, carried at the middle by `ready@walk` in the walk; no idle hold, no midGrip angle', () => {
    const v = view(hero, staff);
    const rows = HOLD.groups![1].frames;
    for (const anim of [undefined, 'idle']) {
      v.show('ready', false, anim);
      expect(v.box, anim).toEqual(placeHeld(holdGrip(rows.ready), { angle: 90, dx: 0, minHead: 6 }, pole, 2, 76)!.box);
      expect(v.boxAt('ready', anim), anim).toEqual(v.box);
    }
    v.show('ready', false, 'walk');
    expect(v.box).toEqual(placeWeapon(holdGrip(rows['ready@walk']), midFrames(pole, 0.5), 2)!.box);
    expect(v.z).toBe('back');
    // weapon-motion.yaml carries the staff at another angle in the walk (midGrip `ready@walk`): the row replaced it
    const old = view(plain, staff);
    old.show('ready', false, 'walk');
    expect(old.box).not.toEqual(v.box);
    v.show('defend', false);                                               // a front row: the over cell over the pole
    expect(v.fist.visible).toBe(true);
    expect(v.fist.texture).toBe(hero.overs[HW_POSES.indexOf('defend')]);
  });

  it('a hammer: the lower haft on idle and walk (the carry grip is bypassed); a frame with no recorded grip takes the row', () => {
    const v = view(hero, hammer);
    const frames = META.weapons[hammer.id].frames;
    const row = HOLD.groups![0].frames.ready;
    // the carry's data (D-HW39; its `families` is empty since HW-F F3 retired it) would carry this frame: the row wins
    expect(carryGripFor({ ...m.carryGrip!, families: ['hammer'] }, 'warrior', 'ready', 'hammer', 'idle')).not.toBeNull();
    for (const anim of [undefined, 'idle', 'walk']) {
      v.show('ready', false, anim);
      expect(v.box, anim).toEqual(placeWeapon(holdGrip(row), frames, 2)!.box);
      expect(v.z, anim).toBe('back');
      expect(v.fist.visible, anim).toBe(false);
    }
    expect(view(plain, hammer).boxAt('hurt')).toBeNull();
    expect(v.boxAt('hurt')).not.toBeNull();
    // a walk frame without a row keeps the data's fallback (weapon-motion.yaml is not edited by this package)
    expect(shown(v, 'walk_a', 'walk')).toEqual(shown(view(plain, hammer), 'walk_a', 'walk'));
  });

  it.each(GROUPED)('a %s on a frame without a row of its group is placed exactly as on a sheet without the group', (family) => {
    const item = BY_FAMILY.get(family)!;
    const table = holdTableFor(HOLD, family)!;
    const a = view(hero, item);
    const b = view(plain, item);
    const free = HW_POSES.filter((p) => !(p in table.frames));
    expect(free.length).toBeGreaterThan(30);
    for (const frame of free) for (const anim of [undefined, 'walk', 'cast']) expect(shown(a, frame, anim), `${frame} ${anim}`).toEqual(shown(b, frame, anim));
  });

  it.each([...FREE, ...SWORD.families])('a %s is untouched by the groups: every frame as on the sheet with the sword table alone', (family) => {
    const item = BY_FAMILY.get(family)!;
    const a = view(hero, item);
    const b = view(plain, item);
    for (const frame of HW_POSES) for (const anim of [undefined, 'walk', 'cast']) expect(shown(a, frame, anim), `${frame} ${anim}`).toEqual(shown(b, frame, anim));
  });

  it('the sliced sheet: one over texture a frame with an `over` row in any table', () => {
    expect(hero.overs.filter((t) => t).length).toBe(2);
    expect(plain.overs.filter((t) => t).length).toBe(1);
    expect(hero.overs[HW_POSES.indexOf('ready')]?.frame.x).toBe(plain.overs[HW_POSES.indexOf('ready')]?.frame.x);
  });
});
