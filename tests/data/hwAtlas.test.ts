/**
 * Pass HW P1 (docs/HERO_WEAPON_PLAN.md 2.5, 2.8): the committed `<class>@hw` atlas entries and weapons-ai.json read
 * through the runtime's slicing and placement: every frame and fist inside its page, every grip on a frame, the
 * profiles the sheet draws (P2: each class's own, `classProfiles`), and a weapon frame for every weapon the class
 * equips at every gripping frame.
 * Pass HW-S: the over textures (`overs`, the over band of a sheet with a `bladeHold` table) inside the page too, and
 * a table's rows on the sheet's frames; a sheet without the table has no over texture.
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
import { overFrames } from '../../src/scenes/battle/weapon/bladeHold.js';
import { profileFrame } from '../../src/scenes/battle/weapon/profileChoreography.js';
import type { CharacterClassData, ItemData } from '../../src/types/index.js';
import { blankPage } from '../helpers/hwFixtures.js';
import { classicClasses, equipClass, hwClasses } from '../helpers/hwClasses.js';

const meta = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const classes = parse(readFileSync('assets/data/classes.yaml', 'utf8')) as CharacterClassData[];
const drawn = classProfiles(items, classes, validateWeaponMotion(parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8'))));
// D-HW48: the list is the `@hw` sheets of the built atlas, so a new class's sheet is tested the day it lands
const HW = hwClasses().map((c) => `${c}@hw`);

describe('pass HW: the committed @hw sheets', () => {
  it('the redrawn sheets: every classic class (P1 + P2), and only classes of classes.yaml whose original is classic', () => {
    const classic = classicClasses();
    for (const c of classic) expect(HW, c).toContain(`${c}@hw`);
    for (const id of HW) {
      const c = classes.find((x) => x.id === id.replace('@hw', ''));
      expect(c, id).toBeDefined();
      // D-HW48: one hop is enough for the `copyOf` fall-back: a copy's original is never a copy itself
      expect(classic, id).toContain(equipClass(c!.id));
    }
    for (const c of classes) if (c.copyOf !== undefined) expect(classic, `${c.id} copyOf`).toContain(c.copyOf);
    // THE one count of the HW tests (D-HW48): the classic 12 today. It grows with each new class's `@hw` sheet
    // (docs/HERO_NEW_CLASS_ART_PLAN.md: the pilot pairs first); every other HW test takes its classes from `hwClasses`.
    // Pass RA: 14 with the legionnaire and the centurion, the first pair imported in the new-class form (move keys,
    // no profile keys); 16 with the hunter and the ranger (RA2); 17 with the barbarian (RA3); 18 with the berserker; 19 with the beastmaster; 21 with the gravity pair; 22 with the summoner; 24 with the arquebusier pair; 26 with the ronin pair; 28 with the fencer pair; 30 with the aeronaut pair (RA5); 32 with the witch hunter pair; 34 with the dancer pair.
    expect(classic).toHaveLength(12);
    // 35 with the diver, the first class on the shared rod (ruling 2026-12-21: one rod, no group copies)
    // 38 with the abyssal knight and the lance pair (landsknecht, dragoon: their oversize sheets of pass CL stay as the weapons=0 sheets)
    // 42 with the shield pair (shieldmaiden, valkyrie) and the tinker pair (tinker, machinist: a kept long-gun copy)
    // 46 with the cleric pair (cleric, paladin) and the clockmaker pair (clockmaker, chronomancer): kept pole copies
    // 48 with the apothecary pair (apothecary; plague_doctor with a kept pole copy)
    // 52 with the shaman pair and the bard pair (no kept copies)
    // 56 with the rune knight pair (no copies) and the warlock pair (the necromancer's kept pole copies)
    // 60 with the scholar pair (kept pole copies) and the automaton pair (the mount group, no hand holds the weapon)
    // 61 with the dark fighter (no copies; the death knight waits for its sheet C)
    expect(HW).toHaveLength(61);
  });
  it.each(HW)('%s: frames and fists inside the page, every grip on a frame, the class profiles drawn', (id) => {
    const s = meta.sheets[id] as HwSheetEntry;
    const page = meta.pages![s.page!];
    const tex = blankPage(page.w * meta.scale, page.h * meta.scale);
    tex.source.resolution = (s.texScale ?? 1) / meta.scale;
    const hero = sliceHeroSheet(meta, tex, id)!;
    for (const t of [...hero.textures, ...hero.fists, ...hero.overs]) {
      if (!t) continue;
      expect(t.frame.x + t.frame.width).toBeLessThanOrEqual(page.w * meta.scale);
      expect(t.frame.y + t.frame.height).toBeLessThanOrEqual(page.h * meta.scale);
    }
    for (const f of Object.keys(hero.grips)) expect(hero.poses).toContain(f);
    if (s.moves) {
      // pass RA: a new class's sheet carries its moves' keys and bridges and no profile keys; the core attack frames
      // are aliases of its first move's
      expect(s.moves.length, 'moves, unless the import is partial').toBeGreaterThan(s.partial ? -1 : 0);
      expect([...sheetProfiles(hero.poses)]).toEqual([]);
      for (const mv of s.moves) for (const k of ['k1', 'k2', 'k3', 'b1', 'b2', 'b3']) expect(hero.poses).toContain(`mv_${mv}_${k}`);
      if (s.moves.length) for (const p of ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow']) expect(hero.poses).toContain(p);
      return;
    }
    const have = sheetProfiles(hero.poses);
    for (const p of drawn[id.replace('@hw', '')].drawn) expect(have, p).toContain(p);
    for (const p of ['atk_wind1', 'atk_wind2', 'atk_mid', 'attack', 'atk_follow']) {
      expect(hero.poses).toContain(profileFrame(p, 'slash'));
    }
  });
  it.each(HW)('%s: the blade hold table (HW-S), when the sheet has one: rows on its frames, an over cell per `over` row', (id) => {
    const s = meta.sheets[id] as HwSheetEntry;
    const page = meta.pages![s.page!];
    const hero = sliceHeroSheet(meta, blankPage(page.w * meta.scale, page.h * meta.scale), id)!;
    expect(hero.overs).toHaveLength(hero.poses.length);
    const hold = s.bladeHold;
    if (!hold) {
      expect(hero.bladeHold).toBeUndefined();
      expect(hero.overs.every((t) => t === null)).toBe(true);
      return;
    }
    // D-HW42: a sheet imported from rod copies has no sword table of its own: every family is a group's
    if (hold.families.length === 0) {
      expect(Object.keys(hold.frames)).toEqual([]);
      // D-HW42b: a class with flail keys has the nunchaku's own group
      // pass RA (RA2): a new class's own further groups (the hunter pair's bow and long gun) come before `fist`
      // (the bard pair's `object`: the first classes whose base rod is the object group's; the warlock pair's: a tome or an orb on the knife rod's grips)
      // (RA3: the gravity pair's `float` and the automaton pair's `mount`, the groups of a rod no hand holds: no families of their own, no over cell)
      expect(hold.groups!.map((g) => g.name).filter((n) => !['nunchaku', 'bow', 'longgun', 'float', 'mount', 'object'].includes(n)))
        .toEqual(['sword', 'knife', 'fencing', 'heavy', 'pole', 'fist']);
      const own = hold.groups!.map((g) => g.name).filter((n) => ['bow', 'longgun', 'float', 'mount', 'object'].includes(n));
      expect(own, id).toEqual(['hunter@hw', 'ranger@hw'].includes(id) ? ['bow', 'longgun'] : ['arquebusier@hw', 'rifleman@hw', 'aeronaut@hw', 'sky_captain@hw', 'witch_hunter@hw', 'inquisitor@hw', 'tinker@hw', 'machinist@hw'].includes(id) ? ['longgun'] : id === 'samurai@hw' ? ['bow'] : ['gravity_adept@hw', 'void_walker@hw'].includes(id) ? ['float'] : ['bard@hw', 'virtuoso@hw', 'warlock@hw', 'necromancer@hw', 'scholar_hero@hw', 'sage_hero@hw'].includes(id) ? ['object'] : ['automaton@hw', 'android@hw'].includes(id) ? ['mount'] : []);
      if (own.includes('float') || own.includes('mount')) {
        const fl = hold.groups!.find((g) => g.name === own[0])!;
        expect([fl.families, Object.values(fl.frames).some((r) => (r as { over?: unknown }).over)], id).toEqual([[], false]);
      }
    }
    const bands = Math.ceil(hero.poses.length / (s.cols ?? hero.poses.length));
    // HW-F F4 (the staff group is on): one table a hold group beside the sword table (`groups`); a group row may be
    // keyed `<frame>@<animation>` and may say `plant` (its table then has `minHead`). A frame has ONE over cell, cut
    // when any table's row of the frame says `over` (bladeHold.ts overFrames).
    const over = overFrames(hold);
    for (const t of [hold, ...(hold.groups ?? [])]) {
      for (const [k, row] of Object.entries(t.frames)) {
        const f = k.split('@')[0];
        expect(hero.poses, k).toContain(f);
        expect(Number.isInteger(row.a) && row.a >= 0 && row.a < 32, k).toBe(true);
        expect(['front', 'back'], k).toContain(row.z);
        if (row.over) expect(row.z, k).toBe('front');              // a back hold draws no over cell
        if (row.over) expect(over.has(f), k).toBe(true);
        if (row.plant) expect((t as { minHead?: number }).minHead, k).toBeGreaterThan(0);
        expect(!!hero.overs[hero.poses.indexOf(f)], k).toBe(over.has(f));
      }
    }
    // the over band sits below the body and fist bands of its own sheet
    if (hold.overRow !== undefined) expect(hold.overRow).toBeGreaterThanOrEqual(s.fistRow! + bands);
  });
  it.each(HW)('%s: every weapon its class equips has 32 angles and places at every gripping frame', (id) => {
    const cls = id.replace('@hw', '');
    const s = meta.sheets[id] as HwSheetEntry;
    const own = items.filter((i) => i.type === 'weapon' && i.usableBy.includes(equipClass(cls)));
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
