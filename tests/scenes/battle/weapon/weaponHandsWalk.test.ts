/**
 * Pass HW D-HW38 (hw-weapons-v3 narrow fix): the walk's weapon hand and the ground rule over the weapon-hands table.
 * hw-weapons-v4 (user ruling 2026-12-13, H8): the v3 rear-hand pin of the warrior's and knight's walk was wrong: the
 * sword is held in the lead (screen-left, sword) hand on every walk frame, behind the body; the thief's walk knife is
 * in the rear (screen-right) fist, in front of the body; the warrior's and knight's cast continues READY's blade
 * direction (no 180-degree swing), at most 45 degrees a frame from the opening READY to cast_release.
 * The user's ruling: the weapon hand on a walk frame is behind the body for every class; the warrior and the knight
 * carry it in the REAR hand on every walk frame (`walk_a`, READY inside the walk, `walk_b`), never in the
 * forward-swung lead fist of `walk_a`. Consecutive walk frames (walk_a, ready, walk_b, ready, round) turn the weapon at
 * most 45 degrees (no flip). And the ground rule (D-HW36) runs after the weapon-hands placement: a table override that
 * would sink the weapon is rested within the tolerance like a recorded grip.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { handGrip } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { bladeHoldFor, holdTableFor } from '../../../../src/scenes/battle/weapon/bladeHold.js';
import { placeWeapon, ANGLE_STEP, type Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { sinkOf } from '../../../../src/scenes/battle/weapon/groundRule.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { footRowOf, type PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import type { ItemData } from '../../../../src/types/index.js';
import type { WeaponMotionData } from '../../../../src/types/weapons.js';
import { blankPage, motion } from '../../../helpers/hwFixtures.js';
import type { WeaponHandsData } from '../../../../src/types/weaponHands.js';
import { isRodClass } from '../../../helpers/hwRodClasses.js';
import { equipClass, hwClasses } from '../../../helpers/hwClasses.js';
import { classRow } from '../../../../src/data/classRows.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const m = motion();
const hands = m.weaponHands!;
// D-HW48: the classes are the `@hw` sheets of the built atlas; a class's weaponHands row is its own, else its
// `copyOf` class's (src/data/classRows.ts)
const CLASSES = hwClasses();
const rowOf = (cls: string): WeaponHandsData['classes'][string] => classRow(hands.classes, cls) ?? {};
const page = blankPage(8192, 8192);
const WALK = ['walk_a', 'ready', 'walk_b', 'ready'];
/** D-HW42: a sheet with four walk keys plays them (no READY); every other sheet the two keys round READY. */
const walkOf = (cls: string): string[] => ((atlas.sheets[`${cls}@hw`] as HwSheetEntry).poses!.includes('walk_c')
  ? ['walk_a', 'walk_b', 'walk_c', 'walk_d'] : WALK);
const SCALE = 2;

const art = (data: WeaponMotionData = m): WeaponArt => {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), data);
  return wa;
};
const view = (cls: string, wa: WeaponArt): HeroWeaponView =>
  new HeroWeaponView(new Sprite(Texture.EMPTY), sliceHeroSheet(atlas, page, `${cls}@hw`)!, wa);
const sheet = (cls: string): HwSheetEntry => atlas.sheets[`${cls}@hw`] as HwSheetEntry;
/** Every weapon of the class's families that the atlas draws (items.yaml order), named-frame weapons left out. */
const kit = (cls: string): ItemData[] => items.filter((i) => i.type === 'weapon' && i.family && i.usableBy.includes(equipClass(cls))
  && weapons.weapons[i.id] && !weapons.weapons[i.id].named);
const item = (id: string): ItemData => items.find((i) => i.id === id)!;
/** HW-F F4: the family is held by a hold GROUP's table of the sheet (`bladeHold.groups`: the staff) with a row on
 *  every walk frame, so the walk is drawn by those rows (ruling R24), not by the weapon-hands layer. */
const groupWalk = (cls: string, family: string | undefined): boolean => {
  const hold = sheet(cls).bladeHold;
  return holdTableFor(hold, family) !== hold && WALK.every((f) => !!bladeHoldFor(hold, family, f, 'walk'));
};
/** The drawn angle (degrees) of the shown weapon: the index of its texture among the weapon's 32 angles. */
const angleOf = (v: HeroWeaponView, wa: WeaponArt, w: ItemData): number | null => {
  const i = wa.frames(w)!.textures.indexOf(v.weapon.texture);
  return v.box && i >= 0 ? i * ANGLE_STEP : null;
};
/** Native px the shown box sinks below the ground line, its top row rounded as drawn (groundRule.ts sinkOf). */
const sinkBox = (b: { y: number; height: number }, foot: number): number =>
  Math.round(b.y / SCALE) + b.height / SCALE - (foot + 1);
const turn = (a: number, b: number): number => {
  const d = Math.abs(a - b) % 360;
  return Math.min(d, 360 - d);
};

describe('D-HW38 / H8: the warrior and the knight walk with the sword in the lead hand, behind the body', () => {
  it.each(['warrior', 'knight'])('%s', (cls) => {
    // hw-weapons-v4: replaces the v3 test of the rear (shield-side) hand, which the user ruled wrong (2026-12-13)
    expect(rowOf(cls).walk.weaponHand).toBe('lead');
    const wa = art();
    const v = view(cls, wa);
    const off: string[] = [];
    for (const f of ['walk_a', 'ready', 'walk_b']) {
      // the lead (sword) fist is on the screen-left side of the body (x < 40 of the 80 px cell), never the shield hand
      const g = handGrip(hands, cls, f, 'walk', sheet(cls).grips?.[f] as Grip | undefined).grip!;
      if (g.x >= 40) off.push(`${f} grip at x ${g.x}`);
      // the lead fist is drawn on all three frames (viewed at 8x), so none is inferred; were one hidden, it would be
      const o = rowOf(cls).walk.frames?.[f];
      if (o?.inferred && o.z !== undefined) off.push(`${f} inferred with a layer`);
      for (const w of kit(cls)) {
        v.setWeapon(w);
        v.show(f, false, 'walk');
        // HW-F F4 (ruling R24): a staff is drawn by its hold table's walk rows, in front where the pole could not
        // show on both sides of the fist behind the body; the test below holds its walk to one layer
        if (v.z !== 'back' && !groupWalk(cls, w.family)) off.push(`${f} ${w.id} ${v.z}`);
      }
    }
    expect(off).toEqual([]);
  });
});

describe('HW-F F4 (ruling R24): a weapon of a hold group walks on ONE layer (no flicker inside the walk)', () => {
  it.each(CLASSES)('%s', (cls) => {
    const v = view(cls, art());
    const off: string[] = [];
    for (const w of kit(cls).filter((i) => groupWalk(cls, i.family))) {
      v.setWeapon(w);
      const zs = new Set(WALK.map((f) => { v.show(f, false, 'walk'); return v.box ? v.z : 'hidden'; }));
      if (zs.size !== 1 || zs.has('hidden')) off.push(`${w.id}: ${[...zs].join(', ')}`);
    }
    expect(off).toEqual([]);
  });
});

describe('H8: the thief walks with the knife in the rear fist, in front of the body', () => {
  it('thief', () => {
    // D-HW42b: on rod copies the thief's weapon hand is the drawn rod's (recorded as `lead`); the ruling that stays is
    // the knife in front of the torso on every walk frame
    expect(hands.classes.thief.walk.weaponHand).toBe(isRodClass('thief') ? 'lead' : 'rear');
    const v = view('thief', art());
    const off: string[] = [];
    for (const w of kit('thief')) {
      v.setWeapon(w);
      for (const f of ['walk_a', 'ready', 'walk_b']) {
        v.show(f, false, 'walk');
        if (v.box && v.z !== 'front') off.push(`${f} ${w.id} ${v.z}`);
      }
    }
    expect(off).toEqual([]);
  });
});

describe('hw-weapons-v4: the warrior\'s and knight\'s cast continues READY\'s blade, at most 45 degrees a frame', () => {
  const CAST = ['ready', 'cast_gather', 'cast_rise', 'cast', 'cast_release'];
  it.each(['warrior', 'knight'])('%s: every weapon family, from the opening READY to cast_release', (cls) => {
    const wa = art();
    const v = view(cls, wa);
    const off: string[] = [];
    for (const w of kit(cls)) {
      v.setWeapon(w);
      // the opening READY plays as the idle frame (no animation given), the rest inside the cast
      const a = CAST.map((f, i) => { v.show(f, false, i === 0 ? undefined : 'cast'); return angleOf(v, wa, w); });
      for (let i = 0; i + 1 < a.length; i++) {
        const x = a[i];
        const y = a[i + 1];
        if (x !== null && y !== null && turn(x, y) > 45) off.push(`${w.id} ${CAST[i]} ${x} -> ${CAST[i + 1]} ${y}`);
      }
    }
    expect(off).toEqual([]);
  });
});

// black_mage and black_wizard are left out while their walk is reviewed separately (hw-weapons-v3: the knife and the
// katana turn 90 degrees between walk_a and READY there); every other class is held to the rule.
// hw-weapons-v4: the user accepted it (2026-12-13: "the black mage / wizard walk rotation issue is fine"), so they stay
// out of this test for good (the knife, the katana and the claw on their walk).
const UNDER_REVIEW = new Set(['black_mage', 'black_wizard']);

describe('D-HW38: consecutive walk frames turn the weapon at most 45 degrees (no flip)', () => {
  it.each(CLASSES.filter((c) => !UNDER_REVIEW.has(c)))('%s', (cls) => {
    const wa = art();
    const v = view(cls, wa);
    const off: string[] = [];
    for (const w of kit(cls)) {
      v.setWeapon(w);
      const loop = walkOf(cls);
      const a = loop.map((f) => { v.show(f, false, 'walk'); return angleOf(v, wa, w); });
      for (let i = 0; i < a.length; i++) {
        const x = a[i];
        const y = a[(i + 1) % a.length];
        if (x !== null && y !== null && turn(x, y) > 45) off.push(`${w.id} ${loop[i]} ${x} -> ${loop[(i + 1) % 4]} ${y}`);
      }
    }
    expect(off).toEqual([]);
  });
});

describe('D-HW36 after D-HW38: the ground rule rests a placement that comes from the weapon-hands table', () => {
  it('a table override that sinks the sword below the ground is rested within the tolerance', () => {
    const data = JSON.parse(JSON.stringify(m)) as WeaponMotionData;
    const spec = data.weaponHands!.classes.warrior.cast;
    spec.frames = { ...(spec.frames ?? {}), cast: { at: [40, 70], angle: 292.5 } };
    const foot = footRowOf(atlas, 'warrior@hw');
    const sword = item('long_sword');
    const fr = weapons.weapons.long_sword.frames;
    const g = handGrip(data.weaponHands, 'warrior', 'cast', 'cast', sheet('warrior').grips?.cast as Grip).grip!;
    const raw = placeWeapon(g, fr, SCALE)!;
    expect(sinkOf(raw.y / SCALE, fr[raw.index], foot)).toBeGreaterThan(m.groundRule!.tolerance);   // it sank
    const v = view('warrior', art(data));
    v.setWeapon(sword);
    v.show('cast', false, 'cast');
    const b = v.box!;
    expect(b).not.toEqual(raw.box);
    expect(sinkBox(b, foot)).toBeLessThanOrEqual(m.groundRule!.tolerance);
  });

  it.each(CLASSES)('%s: no frame but a drop sits more than the tolerance under the ground in its animation', (cls) => {
    const wa = art();
    const v = view(cls, wa);
    const foot = footRowOf(atlas, `${cls}@hw`);
    const off: string[] = [];
    for (const w of kit(cls)) {
      v.setWeapon(w);
      for (const [a, frames] of Object.entries(hands.animations)) {
        if (!rowOf(cls)[a]) continue;
        for (const f of frames) {
          if (sheet(cls).grips?.[f]?.drop) continue;
          v.show(f, false, a);
          const b = v.box;
          if (b && sinkBox(b, foot) > m.groundRule!.tolerance) off.push(`${a}/${f} ${w.id} ${sinkBox(b, foot)}`);
        }
      }
    }
    expect(off).toEqual([]);
  });
});

describe('hw-weapons-v4 fix round: the pass-1 blockers stay fixed', () => {
  it('the master walks with the weapon behind the body on every walk frame, READY included (the user: no flicker)', () => {
    expect(hands.classes.master.walk.frames?.ready?.z).toBeUndefined();
    const v = view('master', art());
    const off: string[] = [];
    for (const w of items.filter((i) => i.type === 'weapon' && i.family && i.usableBy.includes('master')
      && weapons.weapons[i.id])) {
      v.setWeapon(w);
      for (const f of WALK) {
        v.show(f, false, 'walk');
        if (!v.box) off.push(`${f} ${w.id} not shown`);
        // (HW-F F4, ruling R24: a staff walks by its hold table's rows, all three on one layer: the test above)
        else if (v.z !== 'back' && !groupWalk('master', w.family)) off.push(`${f} ${w.id} ${v.z}`);
      }
    }
    expect(off).toEqual([]);
  });

  it('the thief carries his weapon on defend (both crossed fists are visible: it never disappears)', () => {
    const v = view('thief', art());
    const off: string[] = [];
    for (const w of kit('thief')) {
      v.setWeapon(w);
      v.show('defend', false, 'defend');
      if (!v.box) off.push(w.id);
    }
    expect(off).toEqual([]);
  });

  // D-HW42b: the red wizard is a rod class now; its cast bridges take the angle between the drawn ready and cast rods
  // (through level, as the knight's and the red mage's do). The rule binds the solved sheet only; reported for review.
  it.skipIf(isRodClass('red_wizard'))('the red wizard\'s cast blade is not level through the belt (angle 0) and keeps one angle through the cast', () => {
    const wa = art();
    const v = view('red_wizard', wa);
    const off: string[] = [];
    const CAST = ['cast_gather', 'cast_rise', 'cast', 'cast_release'];
    for (const w of kit('red_wizard').filter((i) => i.family !== 'staff' && i.family !== 'claw')) {
      v.setWeapon(w);
      const a = CAST.map((f) => { v.show(f, false, 'cast'); return angleOf(v, wa, w); });
      for (let i = 0; i < a.length; i++) {
        if (a[i] === null) off.push(`${w.id} ${CAST[i]} not shown`);
        else if (turn(a[i]!, 0) < 22.5) off.push(`${w.id} ${CAST[i]} ${a[i]} (level, through the belt)`);
        // steady: one stated angle; the ground rule may lean a long blade by a step or so on one frame
        if (i > 0 && a[i] !== null && a[i - 1] !== null && turn(a[i]!, a[i - 1]!) > 22.5) {
          off.push(`${w.id} ${CAST[i - 1]} ${a[i - 1]} -> ${CAST[i]} ${a[i]}`);
        }
      }
    }
    const stated = CAST.map((f) => hands.classes.red_wizard.cast.frames?.[f]?.angle);
    expect(new Set(stated).size, `stated cast angles ${stated.join(', ')}`).toBe(1);
    expect(off).toEqual([]);
  });
});
