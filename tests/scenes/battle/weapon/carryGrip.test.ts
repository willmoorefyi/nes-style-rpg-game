/**
 * Pass HW D-HW39 (hw-weapons-v4, the hammer carry, user ruling 2026-12-13: "a wielder holding a big hammer in one hand
 * would hold near the head, with most of the shaft disappearing behind the body. This would apply to all walk
 * frames"): every class that can carry a hammer (items.yaml) grips it near the head (fraction 0.75-0.85 from the foot
 * of the haft) on the idle frames and every walk frame, placed as the midpoint grip's slide at that fraction; the
 * attack, cast and other frames keep the normal haft grip; axes are not carried this way; the validator's refusals.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { carryGripFor } from '../../../../src/scenes/battle/weapon/carryGrip.js';
import { midFrames, midGrip } from '../../../../src/scenes/battle/weapon/midGrip.js';
import { handGrip } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { placeWeapon, type Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { restOnGround } from '../../../../src/scenes/battle/weapon/groundRule.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { footRowOf, type PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import type { ItemData } from '../../../../src/types/index.js';
import { blankPage, motion } from '../../../helpers/hwFixtures.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, unknown>;
const m = motion();
const carry = m.carryGrip!;
const hands = m.weaponHands!;
const page = blankPage(8192, 8192);
const HAMMER_CLASSES = [...new Set(items.filter((i) => i.type === 'weapon' && i.family === 'hammer')
  .flatMap((i) => i.usableBy))].filter((c) => hands.classes[c]).sort();
const hammers = items.filter((i) => i.type === 'weapon' && i.family === 'hammer' && weapons.weapons[i.id]);
const CARRIED: [string, string][] = [['ready', 'idle'], ['idle_b', 'idle'], ['walk_a', 'walk'], ['ready', 'walk'], ['walk_b', 'walk']];

const view = (cls: string): HeroWeaponView => {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
  return new HeroWeaponView(new Sprite(Texture.EMPTY), sliceHeroSheet(atlas, page, `${cls}@hw`)!, wa);
};
const sheet = (cls: string): HwSheetEntry => atlas.sheets[`${cls}@hw`] as HwSheetEntry;

describe('D-HW39: the hammer carry', () => {
  it('names the hammer family only, on the idle and walk animations', () => {
    expect(carry.families).toEqual(['hammer']);
    expect([...carry.animations].sort()).toEqual(['idle', 'walk']);
    expect(HAMMER_CLASSES).toEqual(['knight', 'ninja', 'warrior', 'white_mage', 'white_wizard']);
  });

  it.each(HAMMER_CLASSES)('%s: gripped near the head on every idle and walk frame, at that fraction', (cls) => {
    const v = view(cls);
    const foot = footRowOf(atlas, `${cls}@hw`);
    for (const [f, a] of CARRIED) {
      const pose = carryGripFor(carry, cls, f, 'hammer', a)!;
      expect(pose, `${f}@${a}`).not.toBeNull();
      expect(pose.fraction).toBeGreaterThanOrEqual(0.75);
      expect(pose.fraction).toBeLessThanOrEqual(0.85);
      expect(pose.angle, `${f}@${a}: a carried angle chosen by viewing`).toBeDefined();
      for (const w of hammers.filter((h) => h.usableBy.includes(cls))) {
        v.setWeapon(w);
        v.show(f, false, a);
        const fr = midFrames(weapons.weapons[w.id].frames, pose.fraction);
        const g = handGrip(hands, cls, f, a, sheet(cls).grips?.[f] as Grip).grip!;
        const want = restOnGround(placeWeapon(midGrip(g, pose), fr, 2)!, fr, 2, foot, m.groundRule).box;
        expect(v.box, `${cls} ${w.id} ${f}@${a}`).toEqual(want);
      }
    }
  });

  it.each(HAMMER_CLASSES)('%s: attack, cast and the other frames keep the normal haft grip; axes are not carried', (cls) => {
    for (const [f, a] of [['heavy_raise', 'attack_heavy'], ['cast', 'cast'], ['hurt', 'hurt'], ['run_a', 'run'],
      ['kneel', 'kneel'], ['ready', undefined]] as [string, string | undefined][]) {
      expect(carryGripFor(carry, cls, f, 'hammer', a), `${f}@${a}`).toBeNull();
    }
    for (const [f, a] of CARRIED) expect(carryGripFor(carry, cls, f, 'axe', a)).toBeNull();
  });

  const bad = (patch: (c: Record<string, unknown>) => void) => () => {
    const c = JSON.parse(JSON.stringify(raw.carryGrip)) as Record<string, unknown>;
    patch(c);
    return validateWeaponMotion({ ...raw, carryGrip: c });
  };
  it('the validator takes the shipped data and refuses a bad carry grip', () => {
    expect(() => validateWeaponMotion(raw)).not.toThrow();
    expect(bad((c) => { c.families = ['staff']; })).toThrow(/carryGrip.families/);      // the staff is held at its midpoint
    expect(bad((c) => { c.animations = ['dance']; })).toThrow(/carryGrip.animations/);
    expect(bad((c) => { c.fraction = 0.5; })).toThrow(/carryGrip.fraction/);
    expect(bad((c) => { c.grip = 1; })).toThrow(/unknown key/);
    expect(bad((c) => { (c.classes as Record<string, unknown>).warrior = { angles: { cast: 45 } }; })).toThrow(/carry animations/);
    expect(bad((c) => { (c.classes as Record<string, unknown>).warrior = { angles: { walk_a: 40 } }; })).toThrow(/32-angle grid/);
  });
});
