/**
 * Pass HW D-HW36: the ground rule (groundRule.ts) on a geometric 32-angle weapon, and in HeroWeaponView on the real
 * atlas: it moves only a weapon below the line, turns it toward the nearer level by the fewest steps, never past level
 * nor past maxTurn, slides at most `slide` px, and leaves drop grips and the planted hold alone. Also the hafted kneel
 * hold (axe and hammer planted on the kneel for its classes) and the frame-fist dx rule.
 */
import { handGrip } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { restOnGround, sinkOf } from '../../../../src/scenes/battle/weapon/groundRule.js';
import { ANGLE_STEP, placeWeapon, type Grip, type Placement, type WeaponFrame } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { idleHoldFor, placeHeld } from '../../../../src/scenes/battle/weapon/idleHold.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { footRowOf, type PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import type { GroundRuleData } from '../../../../src/types/weapons.js';
import type { ItemData } from '../../../../src/types/index.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';

const FOOT = 76;               // ground line at 77
const RULE: GroundRuleData = { tolerance: 1, maxTurn: 67.5, slide: 2 };

/** A stick: `head` px from the grip toward the angle's direction, `foot` px the other way, 1 px thick. */
function stick(head: number, foot: number): WeaponFrame[] {
  return Array.from({ length: 32 }, (_, i) => {
    const a = (i * ANGLE_STEP * Math.PI) / 180;
    const ux = -Math.cos(a);
    const uy = -Math.sin(a);                         // screen y down: the head points (-cos a, -sin a)
    const xs = [ux * head, -ux * foot];
    const ys = [uy * head, -uy * foot];
    const x0 = Math.floor(Math.min(...xs));
    const y0 = Math.floor(Math.min(...ys));
    const w = Math.ceil(Math.max(...xs)) - x0 + 1;
    const h = Math.ceil(Math.max(...ys)) - y0 + 1;
    return [i * 70, 0, w, h, -x0, -y0] as WeaponFrame;
  });
}
const SWORD = stick(30, 4);
const at = (index: number, gx: number, gy: number, frames = SWORD): Placement =>
  placeWeapon({ x: gx, y: gy, angle: index * ANGLE_STEP, a: index, z: 'front' }, frames, 1)!;
const sink = (p: Placement, frames = SWORD) => sinkOf(p.y, frames[p.index], FOOT);

describe('D-HW36 ground rule: the maths', () => {
  it('leaves a weapon at or within the tolerance below the line untouched (the same object)', () => {
    for (const y of [20, 40, 46, 47]) {
      const p = at(24, 30, y);                         // straight down, 30 px of blade under the fist
      expect(sink(p)).toBeLessThanOrEqual(1);
      expect(restOnGround(p, SWORD, 1, FOOT, RULE)).toBe(p);
    }
  });
  it('moves a weapon more than 1 px below the line to within it', () => {
    const p = at(24, 30, 52);
    expect(sink(p)).toBeGreaterThan(1);
    const r = restOnGround(p, SWORD, 1, FOOT, RULE);
    expect(r).not.toBe(p);
    expect(sink(r)).toBeLessThanOrEqual(1);
  });
  it('turns toward the nearer level: down-left up to screen-left, down-right to screen-right, straight down to the front', () => {
    expect(restOnGround(at(27, 30, 55), SWORD, 1, FOOT, RULE).index).toBeGreaterThan(27);      // 303.75: toward 360
    expect(restOnGround(at(21, 30, 55), SWORD, 1, FOOT, RULE).index).toBeLessThan(21);         // 236.25: toward 180
    expect(restOnGround(at(24, 30, 55), SWORD, 1, FOOT, RULE).index).toBeGreaterThan(24);      // 270: screen-left
    // a weapon pointing up whose foot sinks: the foot turns toward its nearer level (head up-left: foot down-right)
    const pole = stick(20, 30);
    const r = restOnGround(at(7, 30, 60, pole), pole, 1, FOOT, RULE);
    expect(r.index).toBeLessThan(7);
    expect(sink(r, pole)).toBeLessThanOrEqual(1);
  });
  it('takes the fewest steps (one step fewer, even with the full slide, still sinks)', () => {
    const p = at(26, 30, 55);
    const r = restOnGround(p, SWORD, 1, FOOT, RULE);
    const k = r.index - 26;
    expect(k).toBeGreaterThan(0);
    const before = at(25 + k, 30, 55);
    const fist = { x: p.x + SWORD[26][4], y: p.y + SWORD[26][5] };
    const prev = SWORD[25 + k];
    expect(Math.round(fist.y - prev[5]) + prev[3] - (FOOT + 1) - 2).toBeGreaterThan(1);    // even lifted 2 px
    expect(before.index).toBe(25 + k);
  });
  it('never turns past level, nor more than maxTurn; a weapon that still sinks stays at the limit', () => {
    const deep = at(30, 30, 75);                         // 337.5, 2 steps above level, far under the line
    expect(restOnGround(deep, SWORD, 1, FOOT, { ...RULE, maxTurn: 90 }).index).toBe(0);
    const p = at(24, 30, 75);
    const capped = restOnGround(p, SWORD, 1, FOOT, { ...RULE, maxTurn: 22.5 });
    expect(capped.index).toBe(26);
    expect(sink(capped)).toBeGreaterThan(1);
    expect(restOnGround(at(0, 30, 80), SWORD, 1, FOOT, RULE).index).toBe(0);          // level: nothing to turn
  });
  it('slides at most `slide` px along the axis, from the fist', () => {
    for (let y = 44; y < 70; y++) {
      for (const i of [20, 22, 24, 26, 28, 4, 7, 10]) {
        const p = at(i, 30, y);
        const r = restOnGround(p, SWORD, 1, FOOT, RULE);
        if (r === p) continue;
        const fx = p.x + SWORD[i][4];
        const fy = p.y + SWORD[i][5];
        const d = Math.hypot(r.x + SWORD[r.index][4] - Math.round(fx), r.y + SWORD[r.index][5] - Math.round(fy));
        expect(d).toBeLessThanOrEqual(2.5);              // 2 px along the axis, the level part rounded
      }
    }
  });
  it('the scale only scales the result', () => {
    const r1 = restOnGround(at(24, 30, 55), SWORD, 1, FOOT, RULE);
    const p2 = placeWeapon({ x: 30, y: 55, angle: 270, a: 24, z: 'front' }, SWORD, 2)!;
    const r2 = restOnGround(p2, SWORD, 2, FOOT, RULE);
    expect([r2.index, r2.x, r2.y]).toEqual([r1.index, r1.x * 2, r1.y * 2]);
  });
  it('no rule: untouched', () => {
    const p = at(24, 30, 60);
    expect(restOnGround(p, SWORD, 1, FOOT, undefined)).toBe(p);
  });
  it('the validator refuses a bad groundRule', () => {
    const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, unknown>;
    const bad = (groundRule: unknown) => () => validateWeaponMotion({ ...raw, groundRule });
    expect(bad({ tolerance: -1, maxTurn: 45, slide: 2 })).toThrow(/groundRule.tolerance/);
    expect(bad({ tolerance: 1, maxTurn: 120, slide: 2 })).toThrow(/groundRule.maxTurn/);
    expect(bad({ tolerance: 1, maxTurn: 45, slide: 'x' })).toThrow(/groundRule.slide/);
    expect(bad({ tolerance: 1, maxTurn: 45, slide: 2, cap: 1 })).toThrow(/groundRule.cap: unknown key/);
    expect(bad({ tolerance: 1, maxTurn: 45, slide: 2 })).not.toThrow();
  });
  it('hw-weapons-v2: the shipped rule tolerates 4 px (the user: dips of 2-4 px are "totally fine"), 5 px is moved', () => {
    const shipped = motion().groundRule!;
    expect(shipped).toEqual({ tolerance: 4, maxTurn: 67.5, slide: 2 });
    const dip4 = at(24, 30, 50);                      // straight down: 30 px of blade under the fist, 4 px under the line
    expect(sink(dip4)).toBe(4);
    expect(restOnGround(dip4, SWORD, 1, FOOT, shipped)).toBe(dip4);
    const dip5 = at(24, 30, 51);
    expect(sink(restOnGround(dip5, SWORD, 1, FOOT, shipped))).toBeLessThanOrEqual(4);
    expect(restOnGround(dip5, SWORD, 1, FOOT, shipped)).not.toBe(dip5);
  });
});

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const item = (id: string): ItemData => items.find((i) => i.id === id)!;
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const m = motion();
const sheet = (cls: string): HwSheetEntry => atlas.sheets[`${cls}@hw`] as HwSheetEntry;
const view = (cls: string, id: string, grips?: Record<string, Grip>): HeroWeaponView => {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
  const hero = { ...hwSheet(), id: `${cls}@hw`, grips: grips ?? (sheet(cls).grips ?? {}) as Record<string, Grip>,
    footRow: footRowOf(atlas, `${cls}@hw`) };
  const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
  v.setWeapon(item(id));
  return v;
};

describe('D-HW36 ground rule in HeroWeaponView, the real atlas', () => {
  it('rests the sinking cast-frame great axe of the warrior, and nothing that does not sink', () => {
    const v = view('warrior', 'great_axe');
    const fr = weapons.weapons.great_axe.frames;
    const foot = footRowOf(atlas, 'warrior@hw');
    let moved = 0;
    for (const [n, g0] of Object.entries(sheet('warrior').grips ?? {})) {
      // D-HW38: the frame's grip in its own animation (weapon-motion.yaml weaponHands), as the view resolves it
      const g = handGrip(m.weaponHands, 'warrior', n, undefined, g0 as Grip).grip!;
      if (g.drop || idleHoldFor(m.idleHold, 'warrior', n, 'axe')) continue;
      // D-HW42b: an axe plays the heavy keys (weapon-motion.yaml profiles: axe -> heavy), so the keys of the other
      // attack profiles (and `attack`, the slash strike's alias) never show it; on a rod sheet their grips are the
      // sword rod's and are not drawn for an axe (the warrior's slash_strike would dip 0.37 px past the cap).
      if (/^(slash|thrust|flail|punch)_/.test(n) || n === 'attack') continue;
      const raw = placeWeapon(g, fr, 2)!;
      const b = v.boxAt(n)!;
      if (sinkOf(raw.y / 2, fr[raw.index], foot) <= 1) expect(b).toEqual(raw.box);
      else {
        moved++;
        expect(b.y + b.height).toBeLessThanOrEqual((foot + 1 + 4) * 2);   // at most a small dip at the turn cap
      }
    }
    expect(moved).toBeGreaterThan(0);
  });
  it('leaves a drop grip where it is, however low', () => {
    const grips = { down: { drop: true, x: 20, y: 74, angle: 270, a: 24, z: 'back' }, hurt: { x: 20, y: 74, angle: 270, a: 24, z: 'back' } } as Record<string, Grip>;
    const v = view('warrior', 'long_sword', grips);
    const fr = weapons.weapons.long_sword.frames;
    expect(v.boxAt('down')).toEqual(placeWeapon(grips.down, fr, 2)!.box);
    expect(v.boxAt('hurt')).not.toEqual(placeWeapon(grips.hurt, fr, 2)!.box);
  });
  it('leaves the planted staff hold alone', () => {
    const v = view('white_mage', 'staff');
    const g = sheet('white_mage').grips!.ready as Grip;
    const h = idleHoldFor(m.idleHold, 'white_mage', 'ready', 'staff')!;
    expect(v.boxAt('ready')).toEqual(placeHeld(g, h, weapons.weapons.staff.frames, 2, footRowOf(atlas, 'white_mage@hw'))!.box);
  });
});

describe('D-HW36 hafted kneel hold', () => {
  const hold = m.idleHold!;
  const KNEEL = ['kneel_in2', 'kneel', 'kneel_b'];
  // Review pass 2 (hw-weapons-all) reverted the white mage and white wizard (the planted hammer head covered the face):
  // the knight is the only class left; theirs follow the ground rule (pinned below).
  // D-HW42: the knight left too (imported from rod copies: his kneel's hold is the heavy rod copy's), so no class has
  // the hafted kneel hold and its entry is gone from the data.
  it('the data: no hafted kneel hold is left (the knight was the last, until D-HW42)', () => {
    expect(hold.holds.some((h) => h.families.includes('axe') || h.families.includes('hammer'))).toBe(false);
    expect(idleHoldFor(hold, 'knight', 'kneel', 'axe')).toBeNull();
    expect(idleHoldFor(hold, 'white_mage', 'kneel', 'hammer')).toBeNull();
    expect(idleHoldFor(hold, 'white_wizard', 'kneel', 'hammer')).toBeNull();
    expect(idleHoldFor(hold, 'knight', 'kneel_in1', 'axe')).toBeNull();
    expect(idleHoldFor(hold, 'warrior', 'kneel', 'axe')).toBeNull();
    expect(idleHoldFor(hold, 'ninja', 'kneel', 'hammer')).toBeNull();
    expect(idleHoldFor(hold, 'knight', 'kneel', 'sword')).toBeNull();
  });
  for (const [cls, ids] of [] as [string, string[]][]) {      // (the knight, until D-HW42)
    it(`${cls}: every axe and hammer planted upright through the fist on the kneel, head up, foot on the line`, () => {
      const foot = footRowOf(atlas, `${cls}@hw`);
      for (const id of ids) {
        for (const f of KNEEL) {
          const g = sheet(cls).grips![f] as Grip;
          const h = idleHoldFor(hold, cls, f, item(id).family)!;
          const frames = weapons.weapons[id].frames;
          const p = placeHeld(g, h, frames, 1, foot)!;
          expect(p.index).toBe(8);
          expect(p.planted).toBe(true);
          expect(p.y + frames[8][3]).toBe(foot + 1);
          expect(g.y - p.y).toBeGreaterThanOrEqual(hold.holds[1].minHead!);       // the fist under the head
          expect(view(cls, id).boxAt(f)).toEqual(placeHeld(g, h, frames, 2, foot)!.box);
        }
      }
    });
  }
  for (const [cls, ids] of [['white_mage', ['hammer']], ['white_wizard', ['hammer', 'thor_hammer']]] as const) {
    it(`${cls}: the kneeling hammer keeps its grip, not planted, rested by the ground rule (reverted after review pass 2)`, () => {
      const foot = footRowOf(atlas, `${cls}@hw`);
      for (const id of ids) {
        const frames = weapons.weapons[id].frames;
        for (const f of KNEEL) {
          // the recorded grip as the kneel animation shows it (hw-weapons-v4 fix round: the white wizard's kneel angle,
          // weapon-motion.yaml weaponHands, so the hammer is not hidden under the kneeling body)
          const g = handGrip(m.weaponHands, cls, f, undefined, sheet(cls).grips![f] as Grip).grip!;
          const want = restOnGround(placeWeapon(g, frames, 2)!, frames, 2, foot, m.groundRule);
          expect(view(cls, id).boxAt(f)).toEqual(want.box);
        }
      }
    });
  }
  it('the validator refuses a (family, frame) pair in two holds, a bad forClasses and an unknown hold key', () => {
    const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, Record<string, unknown>>;
    const withHolds = (holds: unknown) => () => validateWeaponMotion({ ...raw, idleHold: { ...raw.idleHold, holds } });
    expect(withHolds([{ families: ['staff'], frames: ['kneel'] }, { families: ['staff', 'axe'], frames: ['kneel'] }]))
      .toThrow(/staff on kneel is already held/);
    expect(withHolds([{ families: ['axe'], frames: ['kneel'], forClasses: [] }])).toThrow(/forClasses/);
    expect(withHolds([{ families: ['axe'], frames: ['kneel'], angle: 0 }])).toThrow(/holds\[0\].angle/);
    expect(withHolds([{ families: ['axe'], frames: ['kneel'], lean: 1 }])).toThrow(/holds\[0\].lean: unknown key/);
    expect(withHolds([])).toThrow(/idleHold.holds/);
  });
});

describe('D-HW36 hold lookup: a frame override with an absolute fist takes only its own dx', () => {
  const hold = m.idleHold!;
  it('the class dx shifts the recorded grip, not a frame fist', () => {
    const h = { ...hold, classes: { thief: { dx: 3, frames: { kneel: { fist: [19.5, 54.5] as [number, number] },
      kneel_b: { fist: [19.5, 55] as [number, number], dx: 1 } } } } };
    expect(idleHoldFor(h, 'thief', 'kneel', 'staff')!.dx).toBe(0);
    expect(idleHoldFor(h, 'thief', 'kneel_b', 'staff')!.dx).toBe(1);
    expect(idleHoldFor(h, 'thief', 'ready', 'staff')!.dx).toBe(3);
  });
});
