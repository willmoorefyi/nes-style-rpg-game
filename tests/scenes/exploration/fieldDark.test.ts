/**
 * Pass CS M7 (docs/CLASSIC_SITES_PLAN.md 3.1, CS-2): dark halls with a carried light. The view is radius 1 without
 * the lamp and 4 with it (the plan's acceptance), round, inside the dark rects only; the overlay redraws when the hero
 * moves or the light flag changes; the dark never changes walking; the validator refuses a malformed `dark`.
 */
import { describe, expect, it } from 'vitest';
import { Container } from 'pixi.js';
import { GameFlags } from '../../../src/core/GameFlags.js';
import { CollisionMap } from '../../../src/rendering/CollisionMap.js';
import { FieldSites } from '../../../src/scenes/exploration/FieldSites.js';
import { darkView, inDark, lightRadius } from '../../../src/systems/fieldRulesSites.js';
import { validateMapSiteFields } from '../../../src/core/schemaValidationSites.js';
import { createMapData } from '../../helpers/testUtils.js';
import type { MapDark } from '../../../src/types/index.js';

const W = 20, H = 12;
const dark: MapDark = { rects: [[0, 0, 13, 11]], lightFlag: 'CS05_LAMP', radius: 4, radiusUnlit: 1 };
const map = createMapData({ width: W, height: H, collision: new Array(W * H).fill(8), dark });
const lit = (v: ReturnType<typeof darkView>, x: number, y: number): boolean =>
  !v.hidden.has(y * W + x) && !v.dim.has(y * W + x);

describe('the dark (M7)', () => {
  it('radius 1 without the lamp: only the 3x3 round the hero is lit, then a dim rim, then black', () => {
    const v = darkView(map, { x: 6, y: 6 }, new Set());
    expect(v.radius).toBe(1);
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) expect(lit(v, 6 + dx, 6 + dy)).toBe(true);
    expect(v.dim.has(6 * W + 8)).toBe(true);
    expect(v.hidden.has(6 * W + 9)).toBe(true);
    expect(v.hidden.has(0)).toBe(true);
  });

  it('radius 4 with the lamp: a round light (4 cells straight, 3 diagonal), the rest dark', () => {
    const v = darkView(map, { x: 6, y: 6 }, new Set(['CS05_LAMP']));
    expect(v.radius).toBe(4);
    expect(lit(v, 10, 6)).toBe(true);
    expect(lit(v, 9, 9)).toBe(true);
    expect(lit(v, 10, 10)).toBe(false);
    expect(lit(v, 11, 6)).toBe(false);
    expect(lightRadius(dark, new Set(['CS05_LAMP']))).toBe(4);
  });

  it('cells outside the dark rects are always shown (a lit chapel)', () => {
    const v = darkView(map, { x: 1, y: 1 }, new Set());
    for (let y = 0; y < H; y++) for (let x = 14; x < W; x++) expect(lit(v, x, y)).toBe(true);
    expect(inDark(dark, 13, 11)).toBe(true);
    expect(inDark(dark, 14, 0)).toBe(false);
    expect(inDark({ ...dark, rects: undefined, all: true }, 19, 11)).toBe(true);
  });

  it('the field overlay: drawn in the world over the characters, redrawn on a step and on the lamp', () => {
    const flags = new GameFlags();
    const sites = new FieldSites(() => flags);
    const world = new Container();
    sites.setMap(map, world);
    expect(world.children.length).toBe(1);
    sites.update(6, 6);
    expect(sites.dark.view?.radius).toBe(1);
    const before = sites.dark.view;
    sites.update(6, 6);
    expect(sites.dark.view).toBe(before);                 // same cell, same light: no redraw
    flags.set('CS05_LAMP');
    sites.update(6, 6);
    expect(sites.dark.view?.radius).toBe(4);
    sites.update(7, 6);
    expect(lit(sites.dark.view!, 11, 6)).toBe(true);
    sites.setMap(createMapData({ width: 4, height: 4 }), world);
    expect(sites.dark.visible).toBe(false);
    expect(world.children.length).toBe(0);
  });

  it('the dark never changes walking', () => {
    const col = new CollisionMap(map, () => false);
    for (let x = 0; x < W; x++) expect(col.isWalkable(x, 3)).toBe(true);
  });

  it('the validator refuses a dark without a flag, with both rects and all, off the map, or lit below unlit', () => {
    const ok = (d: unknown) => () => validateMapSiteFields({ dark: d }, W, H);
    expect(ok(dark)).not.toThrow();
    expect(ok({ ...dark, lightFlag: undefined })).toThrow(/lightFlag/);
    expect(ok({ ...dark, all: true })).toThrow(/exactly one/);
    expect(ok({ ...dark, rects: [[0, 0, 40, 3]] })).toThrow(/off the map/);
    expect(ok({ ...dark, radius: 0 })).toThrow(/below radiusUnlit/);
    expect(ok({ ...dark, rects: [[5, 5, 4, 4]] })).toThrow(/empty/);
  });
});
