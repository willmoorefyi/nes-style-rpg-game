/**
 * Pass HW P1 (docs/HERO_WEAPON_PLAN.md 2.5, 2.8): the committed `<class>@hw` atlas entries and weapons-ai.json read
 * through the runtime's slicing and placement: every frame and fist inside its page, every grip on a frame, the
 * profiles the sheet draws (P2: each class's own, `classProfiles`), and a weapon frame for every weapon the class
 * equips at every gripping frame.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import { classProfiles, sheetProfiles } from '../../src/data/heroProfiles.js';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import { placeWeapon } from '../../src/scenes/battle/weapon/gripPlacement.js';
import { profileFrame } from '../../src/scenes/battle/weapon/profileChoreography.js';
import type { CharacterClassData, ItemData } from '../../src/types/index.js';
import { blankPage } from '../helpers/hwFixtures.js';

const meta = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const classes = parse(readFileSync('assets/data/classes.yaml', 'utf8')) as CharacterClassData[];
const drawn = classProfiles(items, classes, validateWeaponMotion(parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8'))));
const HW = Object.keys(meta.sheets).filter((id) => id.endsWith('@hw'));
const CLASSIC = ['warrior', 'knight', 'thief', 'ninja', 'monk', 'master', 'white_mage', 'white_wizard', 'black_mage',
  'black_wizard', 'red_mage', 'red_wizard'];

describe('pass HW: the committed @hw sheets', () => {
  it('the redrawn sheets are classic classes (P1 + P2), the P1 pilots among them', () => {
    for (const id of HW) expect(CLASSIC).toContain(id.replace('@hw', ''));
    expect(HW).toEqual(expect.arrayContaining(['knight@hw', 'warrior@hw']));
  });
  it.each(HW)('%s: frames and fists inside the page, every grip on a frame, the class profiles drawn', (id) => {
    const s = meta.sheets[id] as HwSheetEntry;
    const page = meta.pages![s.page!];
    const tex = blankPage(page.w * meta.scale, page.h * meta.scale);
    tex.source.resolution = (s.texScale ?? 1) / meta.scale;
    const hero = sliceHeroSheet(meta, tex, id)!;
    for (const t of [...hero.textures, ...hero.fists]) {
      if (!t) continue;
      expect(t.frame.x + t.frame.width).toBeLessThanOrEqual(page.w * meta.scale);
      expect(t.frame.y + t.frame.height).toBeLessThanOrEqual(page.h * meta.scale);
    }
    for (const f of Object.keys(hero.grips)) expect(hero.poses).toContain(f);
    const have = sheetProfiles(hero.poses);
    for (const p of drawn[id.replace('@hw', '')].drawn) expect(have, p).toContain(p);
    for (const p of ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow']) {
      expect(hero.poses).toContain(profileFrame(p, 'slash'));
    }
  });
  it.each(HW)('%s: every weapon its class equips has 32 angles and places at every gripping frame', (id) => {
    const cls = id.replace('@hw', '');
    const s = meta.sheets[id] as HwSheetEntry;
    const own = items.filter((i) => i.type === 'weapon' && i.usableBy.includes(cls));
    expect(own.length).toBeGreaterThan(0);
    for (const w of own) {
      const e = weapons.weapons[w.id];
      expect(e, w.id).toBeDefined();
      expect(e.frames).toHaveLength(32);
      expect(e.stone).toHaveLength(32);
      for (const g of Object.values(s.grips ?? {})) expect(placeWeapon(g, e.frames, 2)).not.toBeNull();
    }
  });
});
