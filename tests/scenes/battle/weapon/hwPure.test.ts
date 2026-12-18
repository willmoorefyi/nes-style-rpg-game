/** Pass HW P1 (docs/HERO_WEAPON_PLAN.md 2.2, 2.4, 2.8, 2.9): the pure weapon modules. */
import { describe, expect, it } from 'vitest';
import { frameIndex, frameOf } from '../../../../src/scenes/battle/weapon/heroFrames.js';
import { contactFrame, profileFrame, profileSequence, sequenceAt, sequenceLength } from '../../../../src/scenes/battle/weapon/profileChoreography.js';
import { angleIndex, placeWeapon, unionBox, placeholderBar } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { effectFor, effectTint } from '../../../../src/scenes/battle/weapon/profileEffects.js';
import { classOfSheet, heroKeys, heroWeapon } from '../../../../src/scenes/battle/weapon/weaponProfiles.js';
import { playAt, playlist } from '../../../../src/scenes/battle/weapon/heroMotionPreview.js';
import { HW_POSES, WEAPON_META, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const item = (id: string): ItemData => items.find((i) => i.id === id)!;

describe('heroFrames: frameOf walks the frame, its keyframe fallback, then ready', () => {
  it('finds a frame by name, falls back for an in-between, and ends on ready', () => {
    expect(frameOf(HW_POSES, 'slash_strike')).toBe('slash_strike');
    expect(frameOf(HW_POSES, 'atk_mid')).toBe('attack');          // POSE_FALLBACK
    expect(frameOf(HW_POSES, 'flail_whirl')).toBe('ready');
    expect(frameIndex(['cast', 'ready'], 'nothing')).toBe(1);
  });
});

describe('profileChoreography', () => {
  it('maps the attack poses onto a profile and leaves the rest', () => {
    expect(['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow'].map((p) => profileFrame(p, 'thrust')))
      .toEqual(['thrust_b1', 'thrust_draw', 'thrust_draw', 'thrust_lunge', 'thrust_recover']);
    expect(profileFrame('cast', 'slash')).toBe('cast');
    expect(profileFrame('attack', 'attack')).toBe('attack');
    expect(contactFrame('heavy')).toBe('heavy_strike');
  });
  it('the sequence runs ready, b1, the three keys with the yaml timing, the bridges; contact on k2', () => {
    const m = motion();
    const seq = profileSequence('heavy', m.profiles.heavy);
    expect(seq.map((s) => s.frame)).toEqual(['ready', 'heavy_b1', 'heavy_raise', 'heavy_strike', 'heavy_b2', 'heavy_follow', 'heavy_b3']);
    expect(seq.filter((s) => s.contact).map((s) => s.frame)).toEqual(['heavy_strike']);
    expect(seq.slice(2, 4).map((s) => s.frames)).toEqual(m.profiles.heavy.frames.slice(0, 2));
    expect(sequenceAt(seq, sequenceLength(seq) + 0).frame).toBe('ready');
  });
});

describe('gripPlacement', () => {
  it('snaps an angle to the 32-step grid unless the grip records its index', () => {
    expect(angleIndex({ angle: 0 })).toBe(0);
    expect(angleIndex({ angle: 359 })).toBe(0);
    expect(angleIndex({ angle: 95 })).toBe(8);
    expect(angleIndex({ angle: 95, a: 9 })).toBe(9);
  });
  it('puts the weapon frame grip point on the hand, in body px, with its box', () => {
    const p = placeWeapon({ x: 20, y: 44, angle: 0, a: 0, z: 'front' }, WEAPON_META.weapons.long_sword.frames, 2)!;
    expect(p).toMatchObject({ index: 0, x: (20 - 26) * 2, y: (44 - 3) * 2, z: 'front' });
    expect(p.box).toEqual({ x: -12, y: 82, width: 60, height: 12 });
    expect(unionBox({ x: 0, y: 0, width: 160, height: 160 }, p.box)).toEqual({ x: -12, y: 0, width: 172, height: 160 });
    expect(placeholderBar({ x: 10, y: 10, angle: 0, z: 'front' }, 5)).toEqual([10, 10, 5, 10]);
  });
});

describe('weaponProfiles and profileEffects', () => {
  it('the held weapon: override, then &weapon=, then its own weapon (armour is not a weapon)', () => {
    expect(heroWeapon(item('long_sword'))?.id).toBe('long_sword');
    expect(heroWeapon(item('long_sword'), { forced: item('staff') })?.id).toBe('staff');
    expect(heroWeapon(item('long_sword'), { override: null, forced: item('staff') })).toBeNull();
    expect(heroWeapon(item('iron_armor'))).toBeNull();
  });
  it('resolves the keys from the family and the sheet (D-HW43: staff -> heavy keys, without them bludgeon -> slash keys; unarmed -> punch)', () => {
    const m = motion();
    expect(heroKeys(m, 'warrior', item('staff'), HW_POSES)).toEqual({ keys: 'heavy', profile: 'heavy', fellBack: false });
    expect(heroKeys(m, 'warrior', item('staff'), HW_POSES.filter((p) => !p.startsWith('heavy_'))))
      .toEqual({ keys: 'slash', profile: 'bludgeon', fellBack: false });
    expect(heroKeys(m, 'warrior', item('small_knife'), HW_POSES).keys).toBe('thrust');
    expect(heroKeys(m, 'warrior', null, HW_POSES).keys).toBe('punch');
    expect(heroKeys(m, 'warrior', item('wooden_nunchaku'), HW_POSES)).toMatchObject({ keys: 'punch', fellBack: true });
    expect(heroKeys(null, 'warrior', item('staff'), HW_POSES).keys).toBe('attack');
    expect(classOfSheet('knight@hw')).toBe('knight');
  });
  it('the hit effect follows the profile; the element tints it', () => {
    const m = motion();
    expect(effectFor(m, 'warrior', item('giant_sword'))).toBe('impact');
    expect(effectFor(m, 'warrior', item('rapier'))).toBe('stab');
    expect(effectFor(m, 'warrior', null)).toBe('punch');
    // D-HW43: a staff's hit follows the step its sheet plays (heavy keys: impact); with no sheet, the guaranteed one
    expect(effectFor(m, 'warrior', item('staff'), HW_POSES)).toBe('impact');
    expect(effectFor(m, 'warrior', item('staff'), ['slash_wind', 'slash_strike', 'slash_follow'])).toBe('blunt');
    expect(effectFor(m, 'warrior', item('staff'))).toBe('blunt');
    expect(effectFor(null, 'warrior', null)).toBe('slash');
    expect(effectTint({ element: 'fire' })).not.toBe(0xffffff);
    expect(effectTint(null)).toBe(0xffffff);
  });
});

describe('heroMotionPreview playlists', () => {
  const weapons = items.filter((i) => i.type === 'weapon');
  it('profiles: one weapon per motion the warrior reaches, bare hands last', () => {
    const list = playlist('profiles', { id: 'warrior' }, weapons, motion(), HW_POSES);
    expect(list.map((p) => p.profile).sort()).toEqual(['heavy', 'punch', 'slash', 'thrust']);   // D-HW43: the staff plays heavy
    const noHeavy = playlist('profiles', { id: 'warrior' }, weapons, motion(), HW_POSES.filter((p) => !p.startsWith('heavy_')));
    expect(noHeavy.map((p) => p.profile).sort()).toEqual(['bludgeon', 'punch', 'slash', 'thrust']);
    expect(noHeavy.find((p) => p.profile === 'bludgeon')?.weapon?.family).toBe('staff');
    expect(list[list.length - 1].weapon).toBeNull();
  });
  it('weapons: every weapon the class equips that its sheet can draw, then bare hands', () => {
    const list = playlist('weapons', { id: 'warrior' }, weapons, motion(), HW_POSES);
    const usable = weapons.filter((w) => w.usableBy.includes('warrior') && w.family !== 'nunchaku' && w.family !== 'claw');
    expect(list.length).toBeGreaterThanOrEqual(usable.length);
    expect(playAt(list, 0)?.step.frame).toBe('ready');
  });
});
