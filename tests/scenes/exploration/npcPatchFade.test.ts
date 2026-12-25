import { describe, it, expect, vi, afterEach } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Texture } from 'pixi.js';
import { NPC } from '../../../src/entities/NPC.js';
import { FieldNpcPresence } from '../../../src/scenes/exploration/FieldNpcPresence.js';
import { PATCH_FADE_MS, fadeProgress, leverFlags, patchFadeAt } from '../../../src/rendering/patchCellFade.js';
import { FLOW_EDGE_MS, flowDelays } from '../../../src/rendering/patchFlow.js';
import { ExplorationScene } from '../../../src/scenes/ExplorationScene.js';
import { EventBus } from '../../../src/core/EventBus.js';
import { GameFlags } from '../../../src/core/GameFlags.js';
import type { Game } from '../../../src/core/Game.js';
import type { MapData, MapNPC } from '../../../src/types/index.js';
import { createMockGame, createMapData } from '../../helpers/testUtils.js';
import { CONTROLS_SEEN_KEY } from '../../../src/core/storageKeys.js';

// CS-L151 (playtest fix 3): "the water fill or drain animation plays as soon as you interact with the gauges, but the
// chest doesn't appear or disappear until after the text box has completed". A chest on a lever-driven patch of its
// own flag now changes when the lever acts, under its dialog, and fades in step with the patch at its cell.

const chest = (id: string, x: number, y: number, extra: Partial<MapNPC>): MapNPC =>
  ({ id, x, y, sprite: 'chest', dialog: ['...'], ...extra });

function lockMap(flow = false): MapData {
  return createMapData({
    id: 'lock', width: 10, height: 6,
    inspect: [{ x: 1, y: 1, text: ['The water drains.'], toggleFlag: 'LOCK' }],
    patches: [{ id: 'bed', flag: 'LOCK', terrain: 1, cells: [[3, 2], [4, 2], [5, 2], [6, 2]],
      ...(flow ? { flow: { from: [3, 2] as [number, number], ms: 900 } } : {}) }],
    npcs: [chest('barge', 6, 2, { showIf: 'LOCK' }), chest('dry', 8, 4, { showIf: 'LOCK' }), chest('stays', 8, 1, {})],
  });
}

function host(map: MapData, flags: Set<string>, clock: { t: number }) {
  const world = new Container();
  const make = (d: MapNPC): NPC => new NPC(d, Texture.WHITE);
  let npcs = map.npcs.filter((d) => !d.showIf || flags.has(d.showIf)).map(make);
  for (const n of npcs) world.addChild(n.sprite);
  const defs = [...map.npcs];
  const presence = new FieldNpcPresence({
    map: () => map, defs: () => defs, npcs: () => npcs, setNpcs: (n) => { npcs = n; },
    hasFlag: (f) => flags.has(f), heroCells: () => [], createNpc: make, world: () => world, clock: () => clock.t,
  });
  presence.refresh();
  return { presence, world, ids: () => npcs.map((n) => n.id).sort(), sprite: (id: string) => npcs.find((n) => n.id === id)?.sprite };
}

describe('patchCellFade (CS-L151)', () => {
  it('a lever patch of the flag holding the cell fades; any other cell or flag is instant', () => {
    const map = lockMap();
    expect([...leverFlags(map)]).toEqual(['LOCK']);
    const d = flowDelays(map.patches ?? []);
    expect(patchFadeAt(map, d, ['LOCK'], 6, 2, () => true)).toEqual({ flag: 'LOCK', delay: 0, ms: PATCH_FADE_MS });
    expect(patchFadeAt(map, d, ['LOCK'], 8, 4, () => true)).toBeNull();      // not on the patch
    expect(patchFadeAt(map, d, ['OTHER'], 6, 2, () => true)).toBeNull();     // not its flag
    const noLever = { ...map, inspect: [] };
    expect(patchFadeAt(noLever, d, ['LOCK'], 6, 2, () => true)).toBeNull(); // no lever drives it: switches at once
    expect(fadeProgress({ delay: 100, ms: 400 }, 300)).toBe(0.5);
  });

  it('a flow patch being drawn in starts at the cell\'s flow delay; its fade out starts at once', () => {
    const map = lockMap(true);
    const d = flowDelays(map.patches ?? []);
    expect(patchFadeAt(map, d, ['LOCK'], 6, 2, () => true)).toEqual({ flag: 'LOCK', delay: 900, ms: FLOW_EDGE_MS });
    expect(patchFadeAt(map, d, ['LOCK'], 6, 2, () => false)).toEqual({ flag: 'LOCK', delay: 0, ms: PATCH_FADE_MS });
  });
});

describe('FieldNpcPresence under a lever dialog (CS-L151)', () => {
  it('the patch-bound chest appears at once and fades in with the crossfade; the others wait for the dialog', () => {
    const flags = new Set<string>();
    const clock = { t: 1000 };
    const h = host(lockMap(), flags, clock);
    expect(h.ids()).toEqual(['stays']);
    flags.add('LOCK');
    h.presence.refresh(true);                         // the lever acted, its dialog is open
    expect(h.ids()).toEqual(['barge', 'stays']);      // talk and collision see it at once, like the patch's terrain
    expect(h.sprite('barge')?.alpha).toBe(0);
    clock.t += PATCH_FADE_MS / 2;
    h.presence.refresh(true);
    expect(h.sprite('barge')?.alpha).toBeCloseTo(0.5);
    clock.t += PATCH_FADE_MS / 2;
    h.presence.refresh(true);
    expect(h.sprite('barge')?.alpha).toBe(1);
    expect(h.presence.fading).toEqual([]);
    h.presence.refresh(false);                        // the dialog closed: the unbound one, instantly
    expect(h.ids()).toEqual(['barge', 'dry', 'stays']);
    expect(h.sprite('dry')?.alpha).toBe(1);
  });

  it('a refill fades the chest out where it stands and only then takes its sprite away', () => {
    const flags = new Set<string>(['LOCK']);
    const clock = { t: 0 };
    const h = host(lockMap(), flags, clock);
    const sprite = h.sprite('barge');
    flags.delete('LOCK');
    h.presence.refresh(true);
    expect(h.ids()).toEqual(['dry', 'stays']);        // gone from the rules at once ('dry' waits for the dialog)
    expect(sprite?.parent).toBe(h.world);
    clock.t += PATCH_FADE_MS * 0.75;
    h.presence.refresh(true);
    expect(sprite?.alpha).toBeCloseTo(0.25);
    clock.t += PATCH_FADE_MS;
    h.presence.refresh(true);
    expect(sprite?.parent).toBeNull();
  });

  it('on a flow patch the chest shows when the water front reaches its cell', () => {
    const flags = new Set<string>();
    const clock = { t: 0 };
    const h = host(lockMap(true), flags, clock);
    flags.add('LOCK');
    h.presence.refresh(true);
    clock.t = 900;
    h.presence.refresh(true);
    expect(h.sprite('barge')?.alpha).toBe(0);
    clock.t = 900 + FLOW_EDGE_MS;
    h.presence.refresh(true);
    expect(h.sprite('barge')?.alpha).toBe(1);
  });

  it('the Millrace B2 barge chest is bound to lock B\'s drained bed (the only one in the game today)', () => {
    const map = parse(readFileSync('assets/maps/ai/ert-millrace-b2.yaml', 'utf8')) as MapData;
    const barge = map.npcs.find((n) => n.id === 'cs28_chest_barge') as MapNPC;
    expect(patchFadeAt(map, flowDelays(map.patches ?? []), [barge.showIf], barge.x, barge.y, () => true))
      .toEqual({ flag: 'CS28_LOCK_B', delay: 0, ms: PATCH_FADE_MS });
  });
});

const store: Record<string, string> = { [CONTROLS_SEEN_KEY]: 'true' };
vi.stubGlobal('localStorage', {
  getItem: (k: string) => store[k] ?? null, setItem: (k: string, v: string) => { store[k] = v; },
  removeItem: (k: string) => { delete store[k]; }, clear: () => {},
});

describe('ExplorationScene: a lever dialog does not hold back its chest (CS-L151)', () => {
  afterEach(() => { vi.restoreAllMocks(); });

  it('the chest joins under the dialog; an unbound flagged NPC still waits for it to close', async () => {
    const map = lockMap();
    const base = createMockGame(map);
    const game = { ...base, events: new EventBus(), gameFlags: new GameFlags() };
    const scene = new ExplorationScene(game as unknown as Game);
    await scene.enter();
    expect(scene.npcIds.sort()).toEqual(['stays']);
    game.gameFlags.set('LOCK');
    game.events.emit('showDialog', { text: 'The water drains.', onComplete: () => {} });
    scene.update(16);
    scene.update(16);
    expect(scene.npcIds.sort()).toEqual(['barge', 'stays']);
  });
});
