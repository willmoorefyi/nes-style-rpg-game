/**
 * Pass HW, D-HW48 (docs/HERO_WEAPON_PLAN.md): the `copyOf` fall-back of the per-class rows of weapon-motion.yaml.
 * The resolver (src/data/classRows.ts), every reader through it (weapon hands, the nunchaku tuck, the idle hold, the
 * midpoint and carry grips, the party-creation preview), the one-hop rule on classes.yaml, and the Python twin.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { classField, classRow, copyOfClass } from '../../src/data/classRows.js';
import { profileChain } from '../../src/data/heroProfiles.js';
import { handGrip } from '../../src/scenes/battle/weapon/weaponHands.js';
import { twoStickLayout } from '../../src/scenes/battle/weapon/twoStick.js';
import { idleHoldFor } from '../../src/scenes/battle/weapon/idleHold.js';
import { midGripFor } from '../../src/scenes/battle/weapon/midGrip.js';
import { carryGripFor } from '../../src/scenes/battle/weapon/carryGrip.js';
import type { Grip } from '../../src/scenes/battle/weapon/gripPlacement.js';
import type { WeaponHandsData } from '../../src/types/weaponHands.js';
import { CLASS_DATA, classicClasses } from '../helpers/hwClasses.js';   // registers classes.yaml's copies
import { motion } from '../helpers/hwFixtures.js';

const m = motion();
const copyOf = (id: string): string | undefined => CLASS_DATA.find((c) => c.id === id)?.copyOf;
/** A new class copying `of` (classes.yaml), one with no weapon hands row of its own when there is one (pass RA: a
 *  class with its own sheet has a row; since the dark fighter's import every warrior copy has one, so the weapon
 *  hands test below reads the table without the copy's row). */
const aCopyOf = (of: string): string =>
  (CLASS_DATA.find((c) => c.copyOf === of && !m.weaponHands?.classes[c.id]) ?? CLASS_DATA.find((c) => c.copyOf === of))!.id;
const WARRIOR_COPY = aCopyOf('warrior');
const MONK_COPY = aCopyOf('monk');
const G: Grip = { x: 30, y: 40, angle: 0, a: 0, z: 'front' };

describe('D-HW48: classes.yaml', () => {
  it('every new class copies a classic class, so one hop reaches a classic row', () => {
    const classic = classicClasses();
    const copies = CLASS_DATA.filter((c) => c.copyOf !== undefined);
    expect(copies.length).toBe(CLASS_DATA.length - classic.length);
    expect(copies.length).toBeGreaterThan(0);
    for (const c of copies) {
      expect(classic, `${c.id} copyOf ${c.copyOf}`).toContain(c.copyOf);
      expect(copyOfClass(c.id)).toBe(c.copyOf);
    }
    for (const c of classic) expect(copyOfClass(c)).toBeUndefined();
  });
});

describe('D-HW48: the resolver', () => {
  const rows = { warrior: { v: 1 }, monk: { v: 2 } };
  it('a class\'s own row wins; a class without one reads its copyOf class\'s; else undefined', () => {
    expect(classRow(rows, 'monk')).toBe(rows.monk);
    expect(classRow(rows, WARRIOR_COPY)).toBe(rows.warrior);
    const own = { ...rows, [WARRIOR_COPY]: { v: 3 } };
    expect(classRow(own, WARRIOR_COPY)).toEqual({ v: 3 });
    expect(classRow(rows, 'thief')).toBeUndefined();
    expect(classRow(rows, 'nobody')).toBeUndefined();
    expect(classRow(undefined, WARRIOR_COPY)).toBeUndefined();
    expect(classRow(rows, 'constructor')).toBeUndefined();          // never a prototype member
  });
  it('a field is resolved field by field: a row that leaves it out still inherits it', () => {
    const t: Record<string, { preview?: string; other?: number }> = { warrior: { preview: 'long_sword' }, [WARRIOR_COPY]: { other: 1 } };
    expect(classField(t, WARRIOR_COPY, (r) => r.preview)).toBe('long_sword');
    t[WARRIOR_COPY].preview = 'hand_axe';
    expect(classField(t, WARRIOR_COPY, (r) => r.preview)).toBe('hand_axe');
    expect(classField(t, 'thief', (r) => r.preview)).toBeUndefined();
  });
});

describe('D-HW48: every reader of a per-class row', () => {
  it('weapon hands: a copy without a row takes its original\'s hand and layer; its own row wins', () => {
    const { [WARRIOR_COPY]: _own, ...rest } = m.weaponHands!.classes;   // the copy's own row (its sheet's), set aside
    const hands: WeaponHandsData = { ...m.weaponHands!, classes: rest };
    expect(_own === undefined || Object.keys(_own).length > 0).toBe(true);
    const orig = handGrip(hands, 'warrior', 'ready', 'idle', G);
    expect(handGrip(hands, WARRIOR_COPY, 'ready', 'idle', G)).toEqual(orig);
    expect(orig.grip?.z).toBe('back');                              // the warrior's lead hand: behind the body
    expect(handGrip(hands, 'nobody', 'ready', 'idle', G).grip?.z).toBe('front');   // no row: the recorded grip
    const own: WeaponHandsData = { ...hands, classes: { ...hands.classes, [WARRIOR_COPY]: { idle: { weaponHand: 'rear' } } } };
    expect(handGrip(own, WARRIOR_COPY, 'ready', 'idle', G).grip?.z).toBe('front');
  });
  it('the nunchaku tuck: a monk copy without a row tucks at the monk\'s points; its own row wins; no row, no tuck', () => {
    const cfg = m.twoStick!;
    const stick = { reach: 6, length: 12 };
    expect(cfg.tuck!.classes[MONK_COPY]).toBeUndefined();
    const lay = twoStickLayout(cfg, MONK_COPY, 'ready', G, stick, 77);
    expect(lay.tuck).toBe(true);
    expect(lay).toEqual(twoStickLayout(cfg, 'monk', 'ready', G, stick, 77));
    const mine = { hold: 8, pit: [20, 30] as [number, number], stick: [41, 42] as [number, number], a: 29 };
    const own = { ...cfg, tuck: { ...cfg.tuck!, classes: { ...cfg.tuck!.classes, [MONK_COPY]: mine } } };
    expect(twoStickLayout(own, MONK_COPY, 'ready', G, stick, 77).second).toEqual({ a: 29, end: [41, 42], z: 'back' });
    expect(twoStickLayout(cfg, WARRIOR_COPY, 'ready', G, stick, 77).tuck).toBe(false);   // the warrior has no row
  });
  it('the idle hold, the midpoint grip and the carry grip read a copy\'s row through its original', () => {
    const hold = { ...m.idleHold!, classes: { warrior: { dx: 2 } } };
    expect(idleHoldFor(hold, WARRIOR_COPY, 'ready', 'staff')).toEqual(idleHoldFor(hold, 'warrior', 'ready', 'staff'));
    expect(idleHoldFor(hold, WARRIOR_COPY, 'ready', 'staff')?.dx).toBe(2);
    expect(idleHoldFor({ ...hold, classes: { warrior: { dx: 2 }, [WARRIOR_COPY]: { dx: -1 } } }, WARRIOR_COPY, 'ready', 'staff')?.dx).toBe(-1);
    expect(idleHoldFor(hold, MONK_COPY, 'ready', 'staff')?.dx).toBe(0);

    const mid = { ...m.midGrip!, classes: { warrior: { fraction: 0.4, angles: { cast: 45 } } } };
    expect(midGripFor(mid, WARRIOR_COPY, 'cast', 'staff')).toEqual({ fraction: 0.4, angle: 45 });
    expect(midGripFor({ ...mid, classes: { ...mid.classes, [WARRIOR_COPY]: {} } }, WARRIOR_COPY, 'cast', 'staff'))
      .toEqual({ fraction: m.midGrip!.fraction });
    expect(midGripFor(mid, MONK_COPY, 'cast', 'staff')).toEqual({ fraction: m.midGrip!.fraction });

    const carry = { ...m.carryGrip!, families: ['hammer' as const], classes: { warrior: { angles: { 'ready@walk': 90 } } } };
    expect(carryGripFor(carry, WARRIOR_COPY, 'ready', 'hammer', 'walk')).toEqual({ fraction: carry.fraction, angle: 90 });
    expect(carryGripFor({ ...carry, classes: { ...carry.classes, [WARRIOR_COPY]: { angles: { ready: 45 } } } }, WARRIOR_COPY,
      'ready', 'hammer', 'walk')).toEqual({ fraction: carry.fraction, angle: 45 });
    expect(carryGripFor(carry, MONK_COPY, 'ready', 'hammer', 'walk')).toEqual({ fraction: carry.fraction });
  });
  it('the party-creation preview: a copy shows its original\'s weapon unless it names its own; an override is not inherited', () => {
    const preview = (id: string): string | undefined => classField(m.classes, id, (c) => c.preview);
    for (const c of classicClasses()) expect(preview(c), c).toBe(m.classes[c].preview);
    for (const c of CLASS_DATA.filter((x) => x.copyOf !== undefined)) {
      expect(preview(c.id), c.id).toBe(m.classes[c.id]?.preview ?? m.classes[c.copyOf!].preview);
    }
    // a copy with no row of its own inherits the preview (the fencer: its `override` row went when its attack
    // moves landed, RA4, as the legionnaire pair's did)
    expect(m.classes.fencer).toBeUndefined();
    expect(preview('fencer')).toBe(m.classes[copyOf('fencer')!].preview);
    expect(m.classes.legionnaire).toBeUndefined();
    expect(preview('legionnaire')).toBe(m.classes[copyOf('legionnaire')!].preview);
    // `override` (a per-class art decision, U3) is read by the class's own id only
    const withOverride = { ...m, classes: { ...m.classes, warrior: { ...m.classes.warrior, override: { sword: 'thrust' as const } } } };
    expect(profileChain(withOverride, 'warrior', 'sword')).toEqual(['thrust']);
    expect(profileChain(withOverride, WARRIOR_COPY, 'sword')).toEqual(['slash']);
  });
});

describe('D-HW48: the Python twin', () => {
  it('gen/hero_hw_rows.py selftest passes (class_row, the one hop, classes.yaml)', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/gen/hero_hw_rows.py'], { encoding: 'utf-8' });
    expect(out).toContain('hero_hw_rows selftest: OK');
  });
});
