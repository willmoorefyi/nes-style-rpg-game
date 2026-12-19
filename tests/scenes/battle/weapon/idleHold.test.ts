/**
 * Pass HW D-HW34: the idle hold on the real data. Every staff-family weapon stands upright on every class's standing
 * hold (READY, idle_b), through the drawn fist, its foot on the soles' row; every other weapon and frame keeps its
 * recorded grip; the validator refuses a bad `idleHold`.
 * D-HW35: the heal, mage and wizard staves are full-length staffs, so every (class, staff item) pair plants, on the idle and the kneel frames;
 * the thief's kneel holds it in his front fist (a per-frame override); a level hold angle is refused and guarded.
 * D-HW36: the holds are a list (the staff hold first); every placement that is not planted is rested by the ground
 * rule (groundRule.test.ts), so the "recorded" placements below are the recorded grip after that rule.
 * D-HW37: off the planted holds a staff is held at its midpoint (midGrip.test.ts).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { idleHoldFor, placeHeld } from '../../../../src/scenes/battle/weapon/idleHold.js';
import { placeWeapon, type Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { restOnGround } from '../../../../src/scenes/battle/weapon/groundRule.js';
import { midFrames, midGrip, midGripFor } from '../../../../src/scenes/battle/weapon/midGrip.js';
import { handGrip } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { footRowOf, type PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import { hwClasses } from '../../../helpers/hwClasses.js';
import { classRow } from '../../../../src/data/classRows.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const item = (id: string): ItemData => items.find((i) => i.id === id)!;
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const m = motion();
const hold = m.idleHold!;
const staffHold = hold.holds[0];
const CLASSES = hwClasses();     // D-HW48: every `@hw` sheet of the built atlas
const STAVES = items.filter((i) => i.type === 'weapon' && i.family === 'staff' && weapons.weapons[i.id]);
const sheet = (cls: string): HwSheetEntry => atlas.sheets[`${cls}@hw`] as HwSheetEntry;

const KNEEL = ['kneel_in1', 'kneel_in2', 'kneel', 'kneel_b'];
/** D-HW35: the thief's front fist on the kneel frames (read off the 6x frames; weapon-motion.yaml). */
const THIEF_FIST: Record<string, [number, number]> = { kneel_in2: [21.5, 51.5], kneel: [19.5, 54.5], kneel_b: [19.5, 55] };

describe('D-HW34 idle hold: the data', () => {
  it('holds the staff family on READY, its breathing drop and the kneel (D-HW35), upright', () => {
    expect(staffHold.families).toEqual(['staff']);
    expect(staffHold.frames).toEqual(['ready', 'idle_b', ...KNEEL]);
    expect(staffHold.forClasses).toBeUndefined();
    expect(hold.angle).toBe(90);
    expect(STAVES.map((s) => s.id).sort()).toEqual(['heal_staff', 'iron_staff', 'mage_staff', 'power_staff', 'staff', 'wizard_staff']);
  });
  it('D-HW35: every staff-family weapon is as long as the plain staff (the three short staves lengthened, gen/weapons.yaml length)', () => {
    const up = (id: string) => weapons.weapons[id].frames[8];
    for (const s of STAVES) expect(up(s.id)[3]).toBe(up('staff')[3]);
    for (const id of ['heal_staff', 'mage_staff', 'wizard_staff']) {
      expect(Math.abs(up(id)[5] - up('staff')[5])).toBeLessThanOrEqual(1);   // the fist as far up the shaft (8 / 7 px)
    }
  });
  it('the validator refuses an unknown family, a bad angle and an unknown class key', () => {
    const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, Record<string, unknown>>;
    const bad = (patch: Record<string, unknown>) => () => validateWeaponMotion({ ...raw, idleHold: { ...raw.idleHold, ...patch } });
    expect(bad({ holds: [{ families: ['wand'], frames: ['ready'] }] })).toThrow(/idleHold.holds\[0\].families/);
    expect(bad({ angle: 400 })).toThrow(/idleHold.angle/);
    expect(bad({ classes: { thief: { dy: 2 } } })).toThrow(/idleHold.classes.thief.dy/);
    expect(bad({})).not.toThrow();
  });
  it('D-HW35: the validator refuses a level or inverted angle, a missing minHead, non-object classes, bad overrides', () => {
    const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, Record<string, unknown>>;
    const bad = (patch: Record<string, unknown>) => () => validateWeaponMotion({ ...raw, idleHold: { ...raw.idleHold, ...patch } });
    for (const angle of [0, 180, 270, -10]) expect(bad({ angle })).toThrow(/idleHold.angle/);
    expect(bad({ angle: 101.25 })).not.toThrow();
    const noHead = { ...raw.idleHold };
    delete noHead.minHead;
    expect(() => validateWeaponMotion({ ...raw, idleHold: noHead })).toThrow(/idleHold.minHead/);
    expect(bad({ classes: [] })).toThrow(/idleHold.classes/);
    expect(bad({ classes: 'thief' })).toThrow(/idleHold.classes/);
    expect(bad({ classes: { thief: { angle: 180 } } })).toThrow(/idleHold.classes.thief.angle/);
    expect(bad({ classes: { thief: { dx: 1.5 } } })).toThrow(/idleHold.classes.thief.dx/);
    expect(bad({ classes: { thief: { frames: [] } } })).toThrow(/idleHold.classes.thief.frames/);
    expect(bad({ classes: { thief: { frames: { attack: { dx: 1 } } } } })).toThrow(/frames.attack: not an idleHold frame/);
    expect(bad({ classes: { thief: { frames: { kneel: { fist: [1] } } } } })).toThrow(/frames.kneel.fist/);
    expect(bad({ classes: { thief: { frames: { kneel: { fist: [1, 'a'] } } } } })).toThrow(/frames.kneel.fist/);
    expect(bad({ classes: { thief: { frames: { kneel: { z: 'over' } } } } })).toThrow(/frames.kneel.z/);
    expect(bad({ classes: { thief: { frames: { kneel: { angle: 0 } } } } })).toThrow(/frames.kneel.angle/);
    expect(bad({ classes: { thief: { frames: { kneel: { frames: {} } } } } })).toThrow(/frames.kneel.frames: unknown key/);
    expect(bad({ classes: { thief: { fist: [20, 50], z: 'back', frames: { kneel: { dx: 1, angle: 95 } } } } })).not.toThrow();
  });
  it('D-HW35: the override lookup order is the frame, then the class, then the default', () => {
    const h = { ...hold, classes: { thief: { dx: 2, z: 'back' as const, frames: { kneel: { dx: -1, fist: [10, 50] as [number, number] } } } } };
    expect(idleHoldFor(h, 'thief', 'kneel', 'staff')).toEqual({ angle: 90, dx: -1, minHead: hold.minHead, fist: [10, 50], z: 'back' });
    expect(idleHoldFor(h, 'thief', 'ready', 'staff')).toEqual({ angle: 90, dx: 2, minHead: hold.minHead, z: 'back' });
    expect(idleHoldFor(h, 'warrior', 'kneel', 'staff')).toEqual({ angle: 90, dx: 0, minHead: hold.minHead });
  });
});

describe('D-HW34 / D-HW35 hold: every class, every staff item, idle and kneel, from the real atlas', () => {
  for (const cls of CLASSES) {
    for (const frame of staffHold.frames) {
      it(`${cls} ${frame}: every staff-family weapon planted upright through the fist, its foot on the ground line`, () => {
        const g = sheet(cls).grips![frame] as Grip;
        const foot = footRowOf(atlas, `${cls}@hw`);
        // D-HW42b: the thief's kneel fists left weapon-motion.yaml with its solver sheet; the override is read from the
        // data, so a class that still carries one is still held to it (THIEF_FIST stays as the retired values)
        const fist = (classRow(hold.classes, cls)?.frames?.[frame] as { fist?: [number, number] } | undefined)?.fist;
        if (cls === 'thief' && fist) expect(fist).toEqual(THIEF_FIST[frame]);
        const [hx, hy] = fist ?? [g.x, g.y];
        for (const s of STAVES) {
          const h = idleHoldFor(hold, cls, frame, s.family)!;
          expect(h).not.toBeNull();
          expect(h.fist).toEqual(fist);
          const frames = weapons.weapons[s.id].frames;
          const p = placeHeld(g, h, frames, 1, foot)!;
          const [, , , fh, gx] = frames[p.index];
          expect(p.index).toBe(8);                                                   // upright
          expect(Math.abs(p.x + gx - (hx + h.dx))).toBeLessThanOrEqual(0.5);         // the axis through the fist
          expect(p.z).toBe(fist ? 'front' : g.z);                                    // the z-order follows the hand
          expect(p.planted).toBe(true);                                              // no shipped pair falls back
          expect(p.y + fh).toBe(foot + 1);                                           // the foot on the ground line
          expect(hy - p.y).toBeGreaterThanOrEqual(hold.minHead);                     // the head above the hand
        }
      });
    }
  }
});

describe('D-HW35 hold: the runtime guards', () => {
  const g: Grip = { x: 20.5, y: 50, angle: 0, a: 0, z: 'back' };
  const frames = weapons.weapons.staff.frames;
  it('a level hold angle falls back to the recorded placement', () => {
    for (const angle of [0, 180]) {
      const p = placeHeld(g, { angle, dx: 0, minHead: 6 }, frames, 2, 76)!;
      expect(p).toEqual({ ...placeWeapon(g, frames, 2)!, planted: false });
    }
  });
  it('the too-short fallback is upright at its own grip, x rounded as in the planted branch', () => {
    const short = frames.map((f) => [f[0], f[1], f[2], 4, f[4], 1] as typeof f);
    const p = placeHeld(g, { angle: 90, dx: 0, minHead: 6 }, short, 1, 76)!;
    expect(p.planted).toBe(false);
    expect(Number.isInteger(p.x)).toBe(true);
    expect(p.y).toBe(g.y - 1);
  });
});

describe('D-HW34 idle hold: only staves on idle frames change', () => {
  const view = (id: string): HeroWeaponView => {
    const wa = new WeaponArt();
    wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
    const hero = { ...hwSheet(), id: 'white_mage@hw', grips: (sheet('white_mage').grips ?? {}) as Record<string, Grip>,
      footRow: footRowOf(atlas, 'white_mage@hw') };
    const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
    v.setWeapon(item(id));
    return v;
  };
  const recorded = (id: string, frame: string) => restOnGround(placeWeapon(sheet('white_mage').grips![frame] as Grip,
    weapons.weapons[id].frames, 2)!, weapons.weapons[id].frames, 2, footRowOf(atlas, 'white_mage@hw'), m.groundRule).box;

  it('a sword, a hammer and an axe keep their recorded idle placement (D-HW36: the hammer and the axe are planted on the kneel)', () => {
    for (const id of ['long_sword', 'hammer', 'hand_axe', 'small_knife']) {
      // hw-weapons-v4 (D-HW39): the hammer is gripped near its head on READY and idle_b (carryGrip.ts), so only its
      // kneel_in1 keeps the recorded placement here; the carry has its own test (carryGrip.test.ts)
      const frames = id === 'hammer' ? ['kneel_in1'] : id === 'hand_axe' ? ['ready', 'idle_b', 'kneel_in1'] : staffHold.frames;
      for (const f of frames) expect(view(id).boxAt(f)).toEqual(recorded(id, f));
      expect(idleHoldFor(hold, 'white_mage', 'ready', item(id).family)).toBeNull();
    }
  });
  // D-HW37: off the planted holds a staff is held at its midpoint (midGrip.ts), so its "recorded" placement is the
  // recorded fist and angle with the weapon frames' grip moved to the midpoint, then the ground rule.
  const midway = (f: string) => {
    const pose = midGripFor(m.midGrip, 'white_mage', f, 'staff')!;    // the frame's own fraction and flip (S9-S11: the class's fraction and the frame's staff angle)
    const frames = midFrames(weapons.weapons.staff.frames, pose.fraction);
    // hw-weapons-v4: the grip inside the frame's animation (weaponHands: slash_wind is pinned to the lead fist, rule F)
    const g = midGrip(handGrip(m.weaponHands, 'white_mage', f, undefined, sheet('white_mage').grips![f] as Grip).grip!, pose);
    return { frames, p: placeWeapon(g, frames, 2)! };
  };
  it('a staff is held at its midpoint on every non-idle frame (D-HW37), and planted on the idle ones', () => {
    const v = view('staff');
    for (const f of ['slash_wind', 'slash_strike', 'slash_follow', 'slash_b1', 'walk_a', 'cast', 'defend', 'ready_gauge', 'hurt']) {
      const { frames, p } = midway(f);
      expect(v.boxAt(f)).toEqual(restOnGround(p, frames, 2, footRowOf(atlas, 'white_mage@hw'), m.groundRule).box);
      expect(v.boxAt(f)).not.toEqual(recorded('staff', f));                  // no longer at the recorded grip
    }
    // D-HW36: most of those frames do not sink, so the ground rule leaves them at the midpoint placement itself
    expect(['slash_wind', 'defend', 'ready_gauge'].filter((f) => v.boxAt(f)!.y === midway(f).p.box.y).length).toBeGreaterThan(0);
    expect(v.boxAt('ready')).not.toEqual(recorded('staff', 'ready'));
    expect(v.boxAt('ready')!.y + v.boxAt('ready')!.height).toBe((footRowOf(atlas, 'white_mage@hw') + 1) * 2);
  });
});
