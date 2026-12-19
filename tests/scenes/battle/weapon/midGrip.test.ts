/**
 * Pass HW D-HW37 (the staff handling rules): the midpoint grip. The maths on the real staff and rod art (the grip
 * point moves to the pole's midpoint at every angle, the fist stays put, the head art stays beyond the hand), the data
 * lookup, the end-for-end flip and the two-hand anchor, the view on the real atlas (every non-planted staff frame of
 * every staff class held at its midpoint; other weapons untouched), the rule S5 continuity of every animation, and the
 * validator.
 * Rules S9-S11 (hw-weapons-v2): the hand stays at one place on the staff (one fraction per class on every frame of every
 * animation, 0.4-0.6), the head stays the head (no flip; the implement head's end tracked as a directed end, no jump
 * over 90 degrees between consecutive frames, bridges included, for every staff item), and a frame's staff angle
 * (`midGrip.classes.<cls>.angles`) turns the pole about the same fist; the validator refuses the retired forms.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { handGrip } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { midFrames, midFramesCached, midGrip, midGripFor } from '../../../../src/scenes/battle/weapon/midGrip.js';
import { ANGLE_STEP, placeWeapon, type Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { restOnGround } from '../../../../src/scenes/battle/weapon/groundRule.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { footRowOf, type PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import type { ItemData } from '../../../../src/types/index.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import { rodClasses } from '../../../helpers/hwRodClasses.js';
import { equipClass, hwClasses } from '../../../helpers/hwClasses.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const item = (id: string): ItemData => items.find((i) => i.id === id)!;
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const m = motion();
const mid = m.midGrip!;
const sheet = (cls: string): HwSheetEntry => atlas.sheets[`${cls}@hw`] as HwSheetEntry;
const ROD = rodClasses();
// D-HW48: every `@hw` sheet of the built atlas whose class can equip a staff (all of the classic 12 but the thief)
const STAFF_CLASSES = hwClasses().filter((c) => items.some((i) => i.type === 'weapon' && i.family === 'staff'
  && i.usableBy.includes(equipClass(c))));
const PLANTED = m.idleHold!.holds[0].frames;

const view = (cls: string, id: string): HeroWeaponView => {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
  const hero = { ...hwSheet(), id: `${cls}@hw`, grips: (sheet(cls).grips ?? {}) as Record<string, Grip>,
    footRow: footRowOf(atlas, `${cls}@hw`) };
  const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
  v.setWeapon(item(id));
  return v;
};

describe('D-HW37 midpoint grip: the maths on the real art', () => {
  for (const id of ['staff', 'wizard_staff']) {
    it(`${id}: the grip point sits at the pole's midpoint at every angle (within rounding)`, () => {
      const frames = weapons.weapons[id].frames;
      const out = midFrames(frames, 0.5);
      const length = frames[0][2];
      out.forEach((f, i) => {
        const a = (i * ANGLE_STEP * Math.PI) / 180;
        // The head end of the axis (the frame's own grip point plus the recorded head distance along the head
        // direction) is half the pole away from the new grip point.
        const headX = frames[i][4] - frames[0][4] * Math.cos(a);
        const headY = frames[i][5] - frames[0][4] * Math.sin(a);
        expect(Math.hypot(headX - f[4], headY - f[5])).toBeCloseTo(length / 2, -0.2);
        expect(f.slice(0, 4)).toEqual(frames[i].slice(0, 4));        // the rect is unchanged
        expect(Number.isInteger(f[4]) && Number.isInteger(f[5])).toBe(true);
      });
      expect(out[8][5]).toBe(Math.round(frames[8][3] / 2));          // upright: half the height
    });
  }
  it('a fraction moves the fist along the pole: 0.3 nearer the foot than 0.5, 0.7 nearer the head', () => {
    const frames = weapons.weapons.staff.frames;
    const y = (fr: number) => midFrames(frames, fr)[8][5];              // upright: y down from the head end
    expect(y(0.3)).toBeGreaterThan(y(0.5));
    expect(y(0.7)).toBeLessThan(y(0.5));
    expect(y(0.7)).toBeGreaterThan(6);                                  // the head art stays beyond the hand
  });
  it('memoised per frame list and fraction', () => {
    const frames = weapons.weapons.staff.frames;
    expect(midFramesCached(frames, 0.5)).toBe(midFramesCached(frames, 0.5));
    expect(midFramesCached(frames, 0.5)).not.toBe(midFramesCached(frames, 0.3));
  });
});

describe('D-HW37 midpoint grip: the data and the grip', () => {
  it('holds the staff family at 0.5 by default; other families have none', () => {
    expect(mid.families).toEqual(['staff']);
    expect(mid.fraction).toBe(0.5);
    expect(midGripFor(mid, 'knight', 'kneel', 'staff')).toEqual({ fraction: 0.5 });
    expect(midGripFor(mid, 'knight', 'slash_strike', 'sword')).toBeNull();
    expect(midGripFor(mid, 'knight', 'slash_strike', undefined)).toBeNull();
    expect(midGripFor(undefined, 'knight', 'slash_strike', 'staff')).toBeNull();
  });
  it('S9 / S11 lookup: the class fraction on every frame, the frame its own staff angle', () => {
    const d = { ...mid, classes: { monk: { fraction: 0.45, angles: { cast: 45 } } } };
    expect(midGripFor(d, 'monk', 'cast', 'staff')).toEqual({ fraction: 0.45, angle: 45 });
    expect(midGripFor(d, 'monk', 'hurt', 'staff')).toEqual({ fraction: 0.45 });
    expect(midGripFor(d, 'knight', 'hurt', 'staff')).toEqual({ fraction: 0.5 });
  });
  it('S10 / S11: a staff angle turns the grip about the same fist; without one the recorded angle stands', () => {
    const g: Grip = { x: 30, y: 40, angle: 337.5, a: 30, z: 'front' };
    expect(midGrip(g, { fraction: 0.5, angle: 135 })).toEqual({ ...g, a: 12, angle: 135 });
    expect(midGrip(g, { fraction: 0.5 })).toEqual({ ...g, a: 30, angle: 337.5 });
  });
  it('a two-hand grip is anchored at the fist nearer the head (rule S4)', () => {
    // Upright (head up): the second fist above the first is the lead hand; below it, the first stays the anchor.
    const up: Grip = { x: 40, y: 30, angle: 90, a: 8, z: 'front', twoHand: true, second: [40, 20] };
    expect(midGrip(up, { fraction: 0.5 })).toMatchObject({ x: 40, y: 20 });
    expect(midGrip({ ...up, second: [40, 40] }, { fraction: 0.5 })).toMatchObject({ x: 40, y: 30 });
    // Turned head down by a staff angle, the lower fist leads.
    expect(midGrip({ ...up, second: [40, 40] }, { fraction: 0.5, angle: 270 })).toMatchObject({ x: 40, y: 40 });
  });
  it('the validator refuses bad midGrip data, and the retired per-frame fraction and flip (S9, S10)', () => {
    const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, Record<string, unknown>>;
    const bad = (patch: Record<string, unknown>) => () => validateWeaponMotion({ ...raw, midGrip: { ...raw.midGrip, ...patch } });
    expect(bad({ families: ['wand'] })).toThrow(/midGrip.families/);
    expect(bad({ fraction: 0.95 })).toThrow(/midGrip.fraction/);
    expect(bad({ fraction: 0.3 })).toThrow(/midGrip.fraction.*S9/);
    expect(bad({ fraction: 'half' })).toThrow(/midGrip.fraction/);
    expect(bad({ grip: 1 })).toThrow(/midGrip.grip: unknown key/);
    expect(bad({ classes: [] })).toThrow(/midGrip.classes/);
    expect(bad({ classes: { monk: { dx: 1 } } })).toThrow(/midGrip.classes.monk.dx: unknown key/);
    expect(bad({ classes: { monk: { fraction: 0 } } })).toThrow(/midGrip.classes.monk.fraction/);
    expect(bad({ classes: { monk: { fraction: 0.7 } } })).toThrow(/midGrip.classes.monk.fraction.*S9/);
    expect(bad({ classes: { monk: { fraction: 0.35 } } })).toThrow(/midGrip.classes.monk.fraction/);
    // S9 / S10: no per-frame entries at all (a fraction or a flip there is the retired slide / end swap)
    expect(bad({ classes: { monk: { frames: { cast: { flip: true } } } } })).toThrow(/monk.frames: .*S9, S10/);
    expect(bad({ classes: { monk: { frames: { cast: { fraction: 0.5 } } } } })).toThrow(/monk.frames: .*S9, S10/);
    expect(bad({ classes: { monk: { flip: true } } })).toThrow(/midGrip.classes.monk.flip: unknown key/);
    // S11: grid angles only, never on a planted hold frame
    expect(bad({ classes: { monk: { angles: [] } } })).toThrow(/monk.angles: expected an object/);
    expect(bad({ classes: { monk: { angles: { cast: 40 } } } })).toThrow(/monk.angles.cast: expected degrees/);
    expect(bad({ classes: { monk: { angles: { cast: 360 } } } })).toThrow(/monk.angles.cast: expected degrees/);
    expect(bad({ classes: { monk: { angles: { cast: 'up' } } } })).toThrow(/monk.angles.cast: expected degrees/);
    expect(bad({ classes: { monk: { angles: { kneel: 90 } } } })).toThrow(/monk.angles.kneel: a planted hold frame/);
    expect(bad({ classes: { monk: { fraction: 0.4, angles: { cast: 45, hurt: 0 } } } })).not.toThrow();
    expect(bad({ classes: { monk: { fraction: 0.6 } } })).not.toThrow();
  });
  it('S9: the real data holds no per-frame entry and every class fraction is the midpoint', () => {
    for (const [cls, c] of Object.entries(mid.classes ?? {})) {
      expect(Object.keys(c).every((k) => k === 'fraction' || k === 'angles'), cls).toBe(true);
      expect(c.fraction ?? mid.fraction, cls).toBe(0.5);
    }
  });
});

describe('D-HW37 midpoint grip in the view, every staff class on the real atlas', () => {
  for (const cls of STAFF_CLASSES) {
    it(`${cls}: every non-planted, non-drop staff frame is held at its midpoint; a sword is untouched`, () => {
      const grips = (sheet(cls).grips ?? {}) as Record<string, Grip>;
      const foot = footRowOf(atlas, `${cls}@hw`);
      const v = view(cls, 'staff');
      const sword = view(cls, 'long_sword');
      let n = 0;
      for (const [f, g0] of Object.entries(grips)) {
        // D-HW38: the frame's grip in its own animation (weapon-motion.yaml weaponHands), as the view resolves it
        const g = handGrip(m.weaponHands, cls, f, undefined, g0).grip!;
        if (PLANTED.includes(f) || g.drop) continue;
        const pose = midGripFor(mid, cls, f, 'staff')!;
        const frames = midFrames(weapons.weapons.staff.frames, pose.fraction);
        const want = restOnGround(placeWeapon(midGrip(g, pose), frames, 2)!, frames, 2, foot, m.groundRule);
        expect(v.boxAt(f), `${cls} ${f}`).toEqual(want.box);
        const raw = weapons.weapons.long_sword.frames;
        expect(sword.boxAt(f)).toEqual(restOnGround(placeWeapon(g, raw, 2)!, raw, 2, foot, m.groundRule).box);
        n++;
      }
      expect(n).toBeGreaterThan(20);
    });
  }
});

/** The animations in playback order (attack keys and bridges, the cast with its bridges, the walk cycle, the run,
 *  victory). */
const ROWS = [['ready', 'slash_b1', 'slash_wind', 'slash_strike', 'slash_b2', 'slash_follow', 'slash_b3', 'ready'],
  ['ready', 'cast_gather', 'cast_rise', 'cast', 'cast_release', 'ready'], ['walk_a', 'ready', 'walk_b', 'ready', 'walk_a'],
  ['run_a', 'run_b'], ['victory', 'victory_b'], ['ready', 'kneel_in1', 'kneel_in2', 'kneel', 'kneel_b', 'kneel_in2', 'kneel_in1']];
/** Rule S5's accepted exception (rubric R3): the one-frame change next to a planted rest hold. */
/** Every staff-family item (the plain poles and the implement-headed ones: the head is a directed end). */
const STAVES = items.filter((i) => i.family === 'staff').map((i) => i.id);

/** The drawn head direction (degrees; the art's frame index: index 0 has the head at its left edge) of staff `id` on
 *  frame `f`, after the midpoint grip and the ground rule, as the view places it; 90 on a planted hold; null without a
 *  grip or on a drop grip. */
function headAngle(cls: string, id: string, f: string): number | null {
  const g = (sheet(cls).grips ?? {})[f] as Grip | undefined;
  if (!g || g.drop) return null;
  if (PLANTED.includes(f)) return 90;
  const pose = midGripFor(mid, cls, f, 'staff')!;
  const frames = midFrames(weapons.weapons[id].frames, pose.fraction);
  const p = restOnGround(placeWeapon(midGrip(g, pose), frames, 2)!, frames, 2, footRowOf(atlas, `${cls}@hw`), m.groundRule);
  return p.index * ANGLE_STEP;
}

describe('D-HW37 rule S9: the hand stays at one place on the staff', () => {
  for (const cls of STAFF_CLASSES) {
    it(`${cls}: one grip fraction (0.4-0.6) on every frame of every animation, every staff item`, () => {
      const grips = (sheet(cls).grips ?? {}) as Record<string, Grip>;
      for (const id of STAVES) {
        for (const row of ROWS) {
          const fr = new Set(row.filter((f) => grips[f] && !grips[f].drop && !PLANTED.includes(f))
            .map((f) => midGripFor(mid, cls, f, item(id).family)!.fraction));
          expect(fr.size, `${cls} ${id} ${row.join(',')}`).toBeLessThanOrEqual(1);
          for (const v of fr) expect(v >= 0.4 && v <= 0.6, `${cls} ${id} ${v}`).toBe(true);
        }
      }
    });
  }
});

describe('D-HW37 rules S5 / S10: the staff head travels a continuous arc', () => {
  it('no head jump over 90 degrees between consecutive frames (bridges included), but next to a planted rest', () => {
    let n = 0;
    // D-HW42: the knight is imported from rod copies: his staff follows the drawn rods (a slash swings the rod 160
    // degrees between slash_wind and slash_strike, as drawn), so the arc rule of the solved holds does not bind him
    for (const cls of STAFF_CLASSES.filter((c) => !ROD.includes(c))) {     // D-HW42b: every rod-copy class
      for (const id of STAVES) {
        for (const row of ROWS) {
          const seq = row.map((f) => [f, headAngle(cls, id, f)] as const).filter(([, a]) => a !== null) as [string, number][];
          for (let k = 1; k < seq.length; k++) {
            const [f1, a1] = seq[k - 1];
            const [f2, a2] = seq[k];
            if (PLANTED.includes(f1) || PLANTED.includes(f2)) continue;
            // the head is a directed end: 0 and 180 are opposite, never the same line
            const d = Math.abs(((a2 - a1 + 540) % 360) - 180);
            expect(d, `${cls} ${id} ${f1} ${a1} -> ${f2} ${a2}`).toBeLessThanOrEqual(90);
            n++;
          }
        }
      }
    }
    // about 60 checks a class; the rod-copy classes left this rule (D-HW42, D-HW42b)
    expect(n).toBeGreaterThan(54 * STAFF_CLASSES.filter((c) => !ROD.includes(c)).length - 1);
  });
  it('S11: every frame with a staff angle draws the staff at that angle (no ground turn undoes it) for most frames', () => {
    let set = 0;
    let kept = 0;
    for (const [cls, c] of Object.entries(mid.classes ?? {})) {
      for (const [f, a] of Object.entries(c.angles ?? {})) {
        const h = headAngle(cls, 'staff', f);
        if (h === null) continue;
        set++;
        if (h === a) kept++;
      }
    }
    // D-HW42b: with every class on rod copies no class has staff angles left; then there is nothing to measure
    if (Object.keys(mid.classes ?? {}).length === 0) { expect(set).toBe(0); return; }
    expect(set).toBeGreaterThan(18 * Object.keys(mid.classes ?? {}).length);     // about 24 angles a class left on the rule
    expect(kept / set).toBeGreaterThan(0.9);
  });
});
