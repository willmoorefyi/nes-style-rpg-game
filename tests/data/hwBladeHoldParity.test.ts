/**
 * Pass HW-S (the sword hold, gate G10): the runtime (HeroWeaponView over bladeHold.ts) and the review twin
 * (hero_hw_poses.HoldAtlas over hero_hw_blade.py) agree on a blade hold: frame index, x, y, layer and over on / off.
 * The fixture (tests/fixtures/hwBladeHold: a hold table of two frames and one alias frame, and its grip records, for
 * the red wizard; test data only) is built into a scratch atlas sheet by tests/helpers/hw_blade_fixture.py with the
 * real atlas build (gen/hero_hw_atlas.build), never into the repo. The same run proves the rest of the mechanism:
 *  - with no hold table the sheet builds exactly as committed (entry and bands);
 *  - a table whose `body` digest is stale is refused;
 *  - the over cell is the body's own px inside the fist box grown 1 px, in one piece (G8's mechanical part), and the
 *    twin crops the same cell;
 *  - only the fixture's sword and katana rows change: every other weapon, and every other frame, is placed and
 *    patched as on the committed sheet (G11's runtime side).
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView } from '../../src/scenes/battle/weapon/HeroWeaponView.js';
import type { BladeHold } from '../../src/scenes/battle/weapon/bladeHold.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { ItemData } from '../../src/types/index.js';
import { blankPage, motion } from '../helpers/hwFixtures.js';

const CLS = 'red_wizard';
const ID = `${CLS}@hw`;
const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const table = JSON.parse(readFileSync(`tests/fixtures/hwBladeHold/hold/${CLS}.json`, 'utf8')) as
  { families: string[]; frames: Record<string, { x: number; y: number; a: number; z: 'front' | 'back'; over?: boolean }> };
const m = motion();
const hands = m.weaponHands!;

/** Every weapon the class equips; the fixture's frames and ten others; no animation and every one showing the frame. */
const OWN = items.filter((i) => i.type === 'weapon' && i.usableBy.includes(CLS));
const FRAMES = [...Object.keys(table.frames), 'ready', 'slash_wind', 'slash_follow', 'slash_b2', 'cast', 'cast_rise', 'hurt',
  'kneel', 'defend', 'attack'];
const cases: [string, string, string | null][] = [];
for (const w of OWN) {
  for (const f of FRAMES) {
    cases.push([w.id, f, null]);
    for (const [a, fr] of Object.entries(hands.animations)) if (fr.includes(f)) cases.push([w.id, f, a]);
  }
}

interface Py { index: number; x: number; y: number; z: 'front' | 'back'; hold: boolean; over: boolean }
interface Over { px: number; body_px: boolean; in_box: boolean; hand_share: number; pieces: number; twin_equal: boolean }
interface Result {
  plain: { entry_equal: boolean; bands_equal: boolean; rows: number };
  entry: HwSheetEntry & { bladeHold: BladeHold };
  page: { file: string; w: number; h: number };
  stale: string | null;
  cases: (Py | null)[];
  over: Record<string, Over>;
}

const dir = mkdtempSync(join(tmpdir(), 'hw-blade-'));
let res: Result;
try {
  res = JSON.parse(execFileSync('python3', ['-I', '-B', 'tests/helpers/hw_blade_fixture.py', dir, '--cases', JSON.stringify(cases)],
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
/** The committed atlas with the red wizard's sheet replaced by the fixture build on its own page. */
const fixtureMeta: PagedBattleMeta = { ...atlas, pages: [...atlas.pages!, res.page],
  sheets: { ...atlas.sheets, [ID]: { ...res.entry, page: atlas.pages!.length } } };
const hero = sliced(fixtureMeta);
// HW-S WP5: the committed sheet now carries the class's real hold table (assets-src/gen/hero_hw_hold/red_wizard.json
// as `bladeHold`). `plain` is the sheet with no hold at all, what the fixture build is compared with: the path every
// weapon and frame outside a table takes.
const { bladeHold: committedHold, ...noHold } = atlas.sheets[ID] as HwSheetEntry;
const plain = sliced({ ...atlas, sheets: { ...atlas.sheets, [ID]: noHold } });

function view(h: HeroSheetFrames, w: ItemData): HeroWeaponView {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
  const v = new HeroWeaponView(new Sprite(Texture.EMPTY), h, wa);
  v.setWeapon(w);
  return v;
}

describe('HW-S blade hold: the atlas build on the fixture', () => {
  it('with no hold table the sheet builds exactly as committed (entry, body and fist bands)', () => {
    expect(res.plain).toEqual({ entry_equal: true, bands_equal: true, rows: 2 * Math.ceil(plain.poses.length / 24) });
    // (was: the committed atlas has no `bladeHold`.) Since WP5 it carries the committed hold table, never the fixture's
    const real = JSON.parse(readFileSync(`assets-src/gen/hero_hw_hold/${CLS}.json`, 'utf8')) as typeof table;
    const rows: BladeHold['frames'] = {};
    for (const [f, r] of Object.entries(real.frames)) rows[f] = { x: r.x, y: r.y, a: r.a, z: r.z, ...(r.over ? { over: true } : {}) };
    expect(committedHold?.frames).toEqual(rows);
    expect(committedHold?.frames).not.toEqual(res.entry.bladeHold.frames);
  });
  it('the fixture table becomes `bladeHold` and a third band; the rows carry x, y, a, z and `over` only', () => {
    const bands = Math.ceil(hero.poses.length / 24);
    const want: BladeHold['frames'] = {};
    for (const [f, r] of Object.entries(table.frames)) want[f] = { x: r.x, y: r.y, a: r.a, z: r.z, ...(r.over ? { over: true } : {}) };
    expect(res.entry.bladeHold).toEqual({ families: table.families, overRow: 2 * bands, frames: want });
    expect(res.page.h).toBe(3 * bands * 80);
    // poses, grips, cols, cell: as before (the scratch page holds this sheet alone, so its rows start at 0)
    const { bladeHold: _hold, row, fistRow, ...rest } = res.entry;
    const { page: _p, row: row0, fistRow: fistRow0, ...committed } = noHold;      // (WP5: without its own hold table)
    expect(rest).toEqual(committed);
    expect([row, fistRow]).toEqual([0, fistRow0! - row0]);
  });
  it('a stale table (a wrong body digest) is refused', () => {
    expect(res.stale).toMatch(/hold row is stale/);
  });
  it('the over cell: the body\'s own px, inside the fist box grown 1 px, one piece; the twin crops the same cell', () => {
    const overFrames = Object.keys(table.frames).filter((f) => table.frames[f].over);
    expect(Object.keys(res.over)).toEqual(overFrames);
    expect(overFrames).toContain('atk_follow');        // an alias frame: its cell is cut with its source's record
    for (const [f, o] of Object.entries(res.over)) {
      expect([o.body_px, o.in_box, o.pieces, o.twin_equal], f).toEqual([true, true, 1, true]);
      expect(o.px, f).toBeGreaterThanOrEqual(8);
      expect(o.px, f).toBeLessThanOrEqual(121);                               // an 9 x 9 box grown 1 px at most
    }
    for (const f of hero.poses) {
      const t = hero.overs[hero.poses.indexOf(f)];
      expect(!!t, f).toBe(overFrames.includes(f));
      if (t) expect(t.frame.y + t.frame.height).toBeLessThanOrEqual(res.page.h * atlas.scale);
    }
  });
});

describe('HW-S blade hold (G10): the runtime and the review twin agree on the fixture', () => {
  it(`${cases.length} cases: frame index, x, y, layer and over on / off; the hold only on sword and katana rows`, () => {
    expect(res.cases.length).toBe(cases.length);
    let held = 0;
    let over = 0;
    let moved = 0;
    cases.forEach(([wid, f, a], k) => {
      const w = OWN.find((i) => i.id === wid)!;
      const at = `${wid} ${a ?? '-'}/${f}`;
      const v = view(hero, w);
      v.show(f, false, a ?? undefined);
      const old = view(plain, w);
      old.show(f, false, a ?? undefined);
      const p = res.cases[k];
      const wantHold = table.families.includes(w.family ?? '') && f in table.frames;
      if (!p) {
        // the twin returns null for a drop grip (drawn as recorded), a named-frame weapon or no grip at all
        expect(wantHold, at).toBe(false);
        expect([v.box, v.z], at).toEqual([old.box, old.z]);
        return;
      }
      expect(p.hold, at).toBe(wantHold);
      const fr = weapons.weapons[wid].frames[p.index];
      expect([v.box?.x, v.box?.y, v.box?.width, v.box?.height, v.z], at).toEqual([p.x * 2, p.y * 2, fr[2] * 2, fr[3] * 2, p.z]);
      const overTex = hero.overs[hero.poses.indexOf(f)];
      if (p.hold) {
        held++;
        const row = table.frames[f];
        expect([p.index, p.z], at).toEqual([row.a, row.z]);
        expect(v.fist.visible, at).toBe(p.over);
        expect(p.over, at).toBe(!!row.over && row.z === 'front');
        if (p.over) {
          over++;
          expect(v.fist.texture, at).toBe(overTex);
        }
        if (old.box?.x !== v.box?.x || old.box?.y !== v.box?.y || old.z !== v.z) moved++;
      } else {
        // every other weapon and frame: placed and patched exactly as on the committed sheet
        const fa = v.fist.visible ? v.fist.texture.frame : null;
        const fb = old.fist.visible ? old.fist.texture.frame : null;
        expect([v.box, v.z, fa && [fa.x, fa.y - hero.textures[0].frame.y]], at)
          .toEqual([old.box, old.z, fb && [fb.x, fb.y - plain.textures[0].frame.y]]);
        if (overTex) expect(v.fist.visible ? v.fist.texture : null, at).not.toBe(overTex);
      }
    });
    const blades = OWN.filter((i) => table.families.includes(i.family ?? '')).length;
    expect(blades).toBeGreaterThanOrEqual(15);
    expect(OWN.length - blades).toBeGreaterThanOrEqual(5);
    expect(held).toBeGreaterThanOrEqual(blades * 2 * Object.keys(table.frames).length);    // no animation and its own
    expect(over).toBeGreaterThanOrEqual(blades * 2);
    expect(moved).toBeGreaterThanOrEqual(blades * 2);                         // the fixture's turned strike
  });
});
