/**
 * Pass RA-F (docs/REMIX_ATTACK_PLAN.md "RA-F", A1): what a live class's Fight shows, frame by frame, through the real
 * controller, timeline, stage and party view on the class's real `@hw` sheet entry (blank page textures) and the live
 * weapon-motion.yaml. Pinned in tests/fixtures/ra/liveFights.json before moves could have more than three keys or
 * present on a later step, so the classes that were live then are proved unchanged (raLiveFights.test.ts).
 * One row a frame, run-length joined: `phase|frame|dx,dy|main weapon layer|off weapon layer|hit effects|numbers`.
 */
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { vi } from 'vitest';
import { Container, Sprite } from 'pixi.js';
import { BATTLE_POSES, characterAtlas, type BattleFrames, type BattlePose } from '../../src/rendering/CharacterAtlas.js';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import { setWeaponOverlay } from '../../src/core/weaponOverlay.js';
import { validatePreviewWeapons } from '../../src/core/schemaValidationPreviewWeapons.js';
import { PartySpriteView } from '../../src/scenes/battle/partySpriteView.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { Character } from '../../src/entities/Character.js';
import type { ItemData } from '../../src/types/index.js';
import type { WeaponMotionData } from '../../src/types/weapons.js';
import { blankPage } from './hwFixtures.js';
import { fightHarness } from './fightHarness.js';
import { ITEMS, MOTION } from './raIsolation.js';

const ATLAS = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf-8')) as PagedBattleMeta;
const WEAPONS = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const PREVIEW = validatePreviewWeapons(parse(readFileSync('assets/data/preview-weapons.yaml', 'utf-8')));

/** The classes that were live when the table was pinned, then each class as it went live (the berserker and the beastmaster: their rows
 *  were added with their sheets; the earlier classes' rows did not change). */
export const LIVE_CLASSES = ['legionnaire', 'centurion', 'hunter', 'ranger', 'barbarian', 'berserker', 'beastmaster', 'summoner', 'gravity_adept', 'void_walker', 'arquebusier', 'rifleman', 'ronin', 'samurai', 'fencer', 'duelist', 'aeronaut', 'sky_captain', 'witch_hunter', 'inquisitor', 'dancer_hero', 'blade_dancer', 'diver', 'abyssal_knight', 'landsknecht', 'dragoon', 'shieldmaiden', 'valkyrie', 'tinker', 'machinist', 'cleric', 'paladin', 'clockmaker', 'chronomancer', 'apothecary', 'plague_doctor', 'shaman', 'druid', 'bard', 'virtuoso', 'rune_knight', 'mystic_warrior', 'warlock', 'necromancer', 'scholar_hero', 'sage_hero', 'automaton', 'android'] as const;
/** The classes with a `dual` move: their Fights are pinned with an off-hand axe too. */
export const DUAL_CLASSES: readonly string[] = ['barbarian', 'berserker'];
/** One weapon a family (the first of items.yaml, else the preview item), then bare hands. */
export const FIGHT_FAMILIES = ['sword', 'spear', 'knife', 'axe', 'bow', 'staff'] as const;
export const weaponOfFamily = (f: string): ItemData => {
  const w = ITEMS.find((i) => i.type === 'weapon' && i.family === f) ?? PREVIEW.find((i) => i.family === f);
  if (!w) throw new Error(`no weapon of family ${f}`);
  return w;
};

/** The real sheet entry of `id` sliced on a blank page. */
export function realSheet(id: string, meta: PagedBattleMeta = ATLAS): HeroSheetFrames {
  const hero = sliceHeroSheet(meta, blankPage(4096, 4096), id);
  if (!hero) throw new Error(`no ${id} sheet in the battle atlas`);
  return hero;
}

export interface LiveFight { cls: string; weapon: ItemData | null; off?: ItemData | null; outcome: 'hit' | 'miss'; motion?: WeaponMotionData; hero?: HeroSheetFrames }

/** Play one Fight to the end of its action; `each` runs after every frame. Call `vi.restoreAllMocks()` afterwards. */
export function liveFight(f: LiveFight, each: (s: FightState) => void): void {
  const hero = f.hero ?? realSheet(`${f.cls}@hw`);
  const art: BattleFrames = { frames: BATTLE_POSES.map((p) => hero.textures[Math.max(0, hero.poses.indexOf(p))]), scale: 2, cell: [80, 80], footRow: 76, hero };
  vi.spyOn(characterAtlas, 'getBattleFrames').mockReturnValue(art);
  setWeaponOverlay(true);
  const wa = new WeaponArt();
  wa.setData(WEAPONS, blankPage(4096, 4096), f.motion ?? MOTION);
  const view = new PartySpriteView([new Character({ name: 'HERO', classData: ClassRegistry.getClass(f.cls)! })], wa);
  const layer = new Container();
  view.create(layer);
  view.weaponOverride.set(0, f.weapon);
  if (f.off !== undefined) view.offhandOverride.set(0, f.off);
  const h = fightHarness(() => 0.5, view, f.outcome === 'hit' ? true : 'miss');
  (h.display as unknown as { setActorPose: (s: unknown, pose: BattlePose | null) => void }).setActorPose = (_s, pose) => view.show(0, pose ?? 'ready', false);
  view.show(0, 'ready', false);
  const body = view.sprites[0] as Sprite;
  const state = (): FightState => ({
    phase: h.ctrl.animPhase, frame: hero.poses[hero.textures.indexOf(body.texture)] ?? '?', dx: h.hero.x - 1380, dy: h.hero.y - 300,
    main: view.weaponView(0)?.z ?? null, off: view.offView(0)?.z ?? null, offView: view.offView(0), layer, body,
    flash: h.layers.fx.flash, lines: [...h.lines], sounds: h.emit.mock.calls.length,
    presented: (h.display.updateEnemySprites as unknown as { mock: { calls: unknown[] } }).mock.calls.length,
    hits: h.layers.fx.flash.children.map((c) => c.label), numbers: h.ctrl.effects.floatingTexts.map((t) => (t.text as unknown as { text: string }).text),
  });
  for (let i = 0; i < 900 && h.ctrl.animPhase !== 'round_end'; i++) { h.tick(); each(state()); }
  if (h.ctrl.animPhase !== 'round_end') throw new Error('the Fight did not end');
}

export interface FightState {
  phase: string; frame: string; dx: number; dy: number; main: string | null; off: string | null;
  offView: ReturnType<PartySpriteView['offView']>; layer: Container; body: Sprite; hits: string[]; numbers: string[];
  /** The hit effects' layer; the message lines so far; the sound events raised; how often the enemies were redrawn
   *  from the presented state (their reaction to the action). */
  flash: Container; lines: string[]; sounds: number; presented: number;
}

/** Frames of the fixture sheet whose off grip is put on the front layer (the first two swings and their bridges). */
export const FRONT_OFF = ['mv_cross_k1', 'mv_cross_k2', 'mv_cross_b2', 'mv_cross_k3', 'mv_cross_b3', 'mv_cross_k4'];

/** The barbarian's six-key sheet entry as a fixture for the off hand's fist patch (pass RA-F): the live sheet (six
 *  keys since its sheet C6 landed) with the off grip of `FRONT_OFF` on the front layer, whatever the render has
 *  there, and an off over band (at band row 6) whose cells are the frames with a `front` off grip. */
export function sixKeyBarbarian(): HeroSheetFrames {
  const live = ATLAS.sheets['barbarian@hw'] as HwSheetEntry;
  const grips = { ...live.grips };
  for (const name of FRONT_OFF) if (grips[name]?.off) grips[name] = { ...grips[name], off: { ...grips[name].off!, z: 'front' } };
  for (const [name, g] of Object.entries(grips)) {
    if (!g.off) continue;
    const { over: _over, ...off } = g.off;
    grips[name] = { ...g, off: off.z === 'front' ? { ...off, over: true } : off };
  }
  const entry: HwSheetEntry = { ...live, grips, offOverRow: 6 };
  return realSheet('barbarian@hw', { ...ATLAS, sheets: { ...ATLAS.sheets, 'barbarian@hw': entry } });
}

/** The live barbarian without its off over band (the atlas before the importer's half of RA-F): no `offOverRow`,
 *  no `off.over` on any grip. */
export function bandlessBarbarian(): HeroSheetFrames {
  const { offOverRow: _row, ...live } = ATLAS.sheets['barbarian@hw'] as HwSheetEntry;
  const grips = Object.fromEntries(Object.entries(live.grips ?? {}).map(([name, g]) => {
    if (!g.off) return [name, g];
    const { over: _over, ...off } = g.off;
    return [name, { ...g, off }];
  }));
  const entry: HwSheetEntry = { ...live, grips };
  return realSheet('barbarian@hw', { ...ATLAS, sheets: { ...ATLAS.sheets, 'barbarian@hw': entry } });
}

const rowOf = (s: FightState): string => [s.phase, s.frame, `${Math.round(s.dx)},${Math.round(s.dy)}`, s.main ?? '-', s.off ?? '-', s.hits.join('+'), s.numbers.join('+')].join('|');

/** A Fight's rows, equal neighbours joined as `<n>x <row>`. */
export function fightRows(f: LiveFight): string[] {
  const out: [number, string][] = [];
  liveFight(f, (s) => {
    const row = rowOf(s);
    const last = out[out.length - 1];
    if (last && last[1] === row) last[0]++; else out.push([1, row]);
  });
  vi.restoreAllMocks();
  return out.map(([n, row]) => `${n}x ${row}`);
}

/** The table: {class: {<weapon id | unarmed>[+<off id>]/<hit | miss>: rows}}. A dual class also with an off-hand axe. */
export function liveFightTable(): Record<string, Record<string, string[]>> {
  const axe = weaponOfFamily('axe');
  return Object.fromEntries(LIVE_CLASSES.map((cls) => {
    const rows: [string, string[]][] = [];
    for (const w of [...FIGHT_FAMILIES.map(weaponOfFamily), null]) {
      for (const off of DUAL_CLASSES.includes(cls) ? [undefined, axe] : [undefined]) {
        for (const outcome of ['hit', 'miss'] as const) {
          rows.push([`${w?.id ?? 'unarmed'}${off ? `+${off.id}` : ''}/${outcome}`, fightRows({ cls, weapon: w, off, outcome })]);
        }
      }
    }
    return [cls, Object.fromEntries(rows)];
  }));
}
