/**
 * Pass HW-F (the weapon families): several hold tables a sheet, one a hold group. The runtime (HeroWeaponView over
 * bladeHold.ts `groups`, `placeHold`) and the review twin (hero_hw_poses.HoldAtlas over hero_hw_blade.py and
 * hero_hw_blade_place.py) agree on a fixture: frame index, x, y, layer and over on / off.
 * The fixture (tests/fixtures/hwHoldGroups: a `staff` table with a planted row, a `ready@walk` row and a front row,
 * and a `haft` table, for the white mage; test data only, standing in the place of the committed staff table) is built into a scratch
 * atlas sheet beside the class's committed sword table by tests/helpers/hw_group_fixture.py with the real atlas
 * build, never into the repo. The same run proves:
 *  - with the committed tables alone the sheet builds exactly as committed (F4: the staff group's table is one);
 *  - the group tables become `bladeHold.groups` (by group name, `mid` and `minHead` copied, rows keyed as written);
 *  - a `plant` row in a table without `minHead` is refused;
 *  - the group scoping: a hammer or an axe takes the haft rows, a staff the staff rows (planted in idle, its own
 *    `ready@walk` row in the walk), and every other weapon and frame is placed and patched as on the committed sheet.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView } from '../../src/scenes/battle/weapon/HeroWeaponView.js';
import { bladeHoldFor, type BladeHold, type BladeHoldRow } from '../../src/scenes/battle/weapon/bladeHold.js';
import { handAnimationOf } from '../../src/scenes/battle/weapon/weaponHands.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { ItemData } from '../../src/types/index.js';
import { blankPage, motion } from '../helpers/hwFixtures.js';

const CLS = 'white_mage';
const ID = `${CLS}@hw`;
const FIX = 'tests/fixtures/hwHoldGroups/hold';
interface Table { families: string[]; mid?: number; minHead?: number; frames: Record<string, BladeHoldRow & { keep?: boolean; body?: string }> }
const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const tables: Record<string, Table> = {
  haft: JSON.parse(readFileSync(`${FIX}/haft/${CLS}.json`, 'utf8')) as Table,
  staff: JSON.parse(readFileSync(`${FIX}/staff/${CLS}.json`, 'utf8')) as Table,
};
const m = motion();
const hands = m.weaponHands!;

/** Every weapon the class equips; the fixtures' frames and nine others; no animation and every one showing the frame. */
const OWN = items.filter((i) => i.type === 'weapon' && i.usableBy.includes(CLS));
const KEYS = Object.values(tables).flatMap((t) => Object.keys(t.frames));
const FRAMES = [...new Set([...KEYS.map((k) => k.split('@')[0]), 'idle_b', 'walk_b', 'run_a', 'slash_wind', 'cast_rise', 'hurt',
  'kneel_in1', 'victory', 'attack'])];
const cases: [string, string, string | null][] = [];
for (const w of OWN) {
  for (const f of FRAMES) {
    cases.push([w.id, f, null]);
    for (const [a, fr] of Object.entries(hands.animations)) if (fr.includes(f)) cases.push([w.id, f, a]);
  }
}

interface Py { index: number; x: number; y: number; z: 'front' | 'back'; hold: boolean; over: boolean }
interface Result {
  plain: { entry_equal: boolean; bands_equal: boolean };
  entry: HwSheetEntry & { bladeHold: BladeHold };
  page: { file: string; w: number; h: number };
  no_min: string | null;
  cases: (Py | null)[];
}

const dir = mkdtempSync(join(tmpdir(), 'hw-groups-'));
let res: Result;
try {
  res = JSON.parse(execFileSync('python3', ['-I', '-B', 'tests/helpers/hw_group_fixture.py', dir, '--cases', JSON.stringify(cases)],
    { encoding: 'utf-8', maxBuffer: 1 << 26 })) as Result;
} finally {
  rmSync(dir, { recursive: true, force: true });
}

function sliced(meta: PagedBattleMeta): HeroSheetFrames {
  const s = meta.sheets[ID] as HwSheetEntry;
  const page = meta.pages![s.page!];
  const tex = blankPage(page.w * meta.scale, page.h * meta.scale);
  tex.source.resolution = (s.texScale ?? 1) / meta.scale;
  return sliceHeroSheet(meta, tex, ID)!;
}
/** The committed atlas with the class's sheet replaced by the fixture build on its own page. */
const hero = sliced({ ...atlas, pages: [...atlas.pages!, res.page], sheets: { ...atlas.sheets, [ID]: { ...res.entry, page: atlas.pages!.length } } });
/** The committed sheet as it is drawn with no group table (F4: its committed groups taken off in memory): what a
 *  weapon and frame outside the fixture's group rows must still look like on the fixture sheet. */
const own = atlas.sheets[ID] as HwSheetEntry;
const bare: HwSheetEntry = { ...own, bladeHold: own.bladeHold && { ...own.bladeHold, groups: undefined } };
const committed = sliced({ ...atlas, sheets: { ...atlas.sheets, [ID]: bare } });

function view(h: HeroSheetFrames, w: ItemData): HeroWeaponView {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
  const v = new HeroWeaponView(new Sprite(Texture.EMPTY), h, wa);
  v.setWeapon(w);
  return v;
}

describe('HW-F hold groups: the atlas build on the fixture', () => {
  it('the committed tables alone build the sheet as committed; a sheet\'s groups are the committed group tables', () => {
    expect(res.plain).toEqual({ entry_equal: true, bands_equal: true });
    // F4: the staff group is on. Every group of a committed sheet is a table under assets-src/gen/hero_hw_hold/<group>/
    for (const [id, s] of Object.entries(atlas.sheets)) {
      const hold = (s as HwSheetEntry).bladeHold;
      const cls = id.replace('@hw', '');
      if (hold && hold.families.length === 0) {
        // D-HW42: a sheet imported from rod copies: its groups are its grips', and it has no table and no grip record
        expect(existsSync(`assets-src/gen/hero_hw_hold/${cls}.json`), id).toBe(false);
        expect(existsSync(`assets-src/gen/hero_hw_grip/${cls}.json`), id).toBe(false);
        for (const g of hold.groups ?? []) expect(existsSync(`assets-src/gen/hero_hw_hold/${g.name}/${cls}.json`), `${id} ${g.name}`).toBe(false);
        continue;
      }
      for (const g of hold?.groups ?? []) {
        expect(existsSync(`assets-src/gen/hero_hw_hold/${g.name}/${cls}.json`), `${id} ${g.name}`).toBe(true);
      }
    }
  });
  it('the group tables become `bladeHold.groups`: by name, `mid` and `minHead` copied, rows x, y, a, z, over, plant', () => {
    const want = Object.entries(tables).map(([name, t]) => {
      const frames: Record<string, BladeHoldRow> = {};
      for (const [k, r] of Object.entries(t.frames)) {
        frames[k] = { x: r.x, y: r.y, a: r.a, z: r.z, ...(r.over ? { over: true } : {}), ...(r.plant ? { plant: true } : {}) };
      }
      return { name, families: t.families, ...(t.mid !== undefined ? { mid: t.mid } : {}),
        ...(t.minHead !== undefined ? { minHead: t.minHead } : {}), frames };
    });
    expect(res.entry.bladeHold.groups).toEqual(want);
    // the sword rows are the committed ones; the over band now also holds the groups' front frames
    const sword = (atlas.sheets[ID] as HwSheetEntry).bladeHold!;
    expect([res.entry.bladeHold.families, res.entry.bladeHold.frames]).toEqual([sword.families, sword.frames]);
    for (const t of Object.values(tables)) {
      for (const [k, r] of Object.entries(t.frames)) if (r.over) expect(hero.overs[hero.poses.indexOf(k.split('@')[0])], k).not.toBeNull();
    }
  });
  it('a `plant` row in a table without `minHead` is refused', () => {
    expect(res.no_min).toMatch(/`plant` in a table without `minHead`/);
  });
});

describe('HW-F hold groups: the runtime and the review twin agree on the fixture', () => {
  it(`${cases.length} cases: frame index, x, y, layer and over on / off; the hold only on its own group's rows`, () => {
    expect(res.cases.length).toBe(cases.length);
    const held: Record<string, number> = { haft: 0, staff: 0 };
    let planted = 0;
    let keyed = 0;
    cases.forEach(([wid, f, a], k) => {
      const w = OWN.find((i) => i.id === wid)!;
      const at = `${wid} ${a ?? '-'}/${f}`;
      const v = view(hero, w);
      v.show(f, false, a ?? undefined);
      const old = view(committed, w);
      old.show(f, false, a ?? undefined);
      const p = res.cases[k];
      const group = Object.keys(tables).find((g) => tables[g].families.includes(w.family ?? ''));
      // the row the runtime's own lookup gives on the fixture entry (the animation resolved as the view resolves it)
      const row = group ? bladeHoldFor(res.entry.bladeHold, w.family, f, handAnimationOf(hands, f, a ?? undefined)) : null;
      if (!p) {
        expect(row, at).toBeNull();
        expect([v.box, v.z], at).toEqual([old.box, old.z]);
        return;
      }
      const fr = weapons.weapons[wid].frames[p.index];
      expect([v.box?.x, v.box?.y, v.box?.width, v.box?.height, v.z], at).toEqual([p.x * 2, p.y * 2, fr[2] * 2, fr[3] * 2, p.z]);
      if (group && row) {
        held[group]++;
        expect(p.hold, at).toBe(true);
        expect([p.index, p.z], at).toEqual([row.a, row.z]);
        expect(v.fist.visible, at).toBe(p.over);
        expect(p.over, at).toBe(!!row.over && row.z === 'front');
        if (p.over) expect(v.fist.texture, at).toBe(hero.overs[hero.poses.indexOf(f)]);
        if (row.plant) {
          planted++;
          expect(p.y + fr[3], at).toBe(77);                       // the foot on the ground line (the soles' row + 1)
        }
        if (f === 'ready' && group === 'staff') {
          const walk = a === 'walk';
          keyed += walk ? 1 : 0;
          expect(row, at).toEqual(res.entry.bladeHold.groups![1].frames[walk ? 'ready@walk' : 'ready']);
        }
        if (group === 'haft') expect([p.x, p.y], at).toEqual([row.x - fr[4], row.y - fr[5]]);   // the art's own grip: no carry
      } else if (!group || !(f in tables[group].frames)) {
        // every other weapon and frame: placed and patched exactly as on the committed sheet
        const fa = v.fist.visible ? v.fist.texture.frame : null;
        const fb = old.fist.visible ? old.fist.texture.frame : null;
        expect([v.box, v.z, fa && [fa.x, fa.y - hero.textures[0].frame.y]], at)
          .toEqual([old.box, old.z, fb && [fb.x, fb.y - committed.textures[0].frame.y]]);
      }
    });
    const count = (g: string): number => OWN.filter((i) => tables[g].families.includes(i.family ?? '')).length;
    expect(count('haft')).toBeGreaterThanOrEqual(2);
    expect(count('staff')).toBeGreaterThanOrEqual(3);
    expect(held.haft).toBeGreaterThanOrEqual(count('haft') * 2 * Object.keys(tables.haft.frames).length);
    expect(held.staff).toBeGreaterThanOrEqual(count('staff') * 2 * 4);
    expect(planted).toBeGreaterThanOrEqual(count('staff') * 3);                // ready (none, idle) and kneel
    expect(keyed).toBe(count('staff'));                                         // ready inside the walk
  });
});
