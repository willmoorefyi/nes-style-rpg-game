/**
 * PT3-B3 (docs/PLAYTEST_PT3_PLAN.md R6, Rev 2.1): the NPC option `sprite: none`, a talk-only target with no sprite
 * drawn (the sleeping Elf prince, whose art is the bed's). It creates no visible sprite, blocks its cell like any
 * static NPC, is talked to from a 4-neighbour by facing it, and the map validator accepts it but refuses it on a
 * wanderer or with a tint (nothing to move or colour). Unknown sprite names are not a runtime check: asset coverage
 * (`tests/data/assetCoverage.test.ts`) demands a sheet for every name but `none` (`npcDrawsSprite`).
 */
import { describe, it, expect, vi } from 'vitest';
import { Texture } from 'pixi.js';
import { NPC, NO_SPRITE, npcDrawsSprite } from '../../src/entities/NPC.js';
import { MapLoader } from '../../src/systems/MapLoader.js';
import { NPCInteractionSystem } from '../../src/systems/NPCInteraction.js';
import { PlayerController } from '../../src/entities/PlayerController.js';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { InputManager } from '../../src/core/InputManager.js';
import { EventBus } from '../../src/core/EventBus.js';
import { canEnter } from '../../src/systems/fieldRules.js';
import { validateMapData, ValidationError } from '../../src/core/schemaValidation.js';
import type { DataLoader } from '../../src/core/DataLoader.js';
import type { PlaceholderTextures } from '../../src/rendering/PlaceholderTextures.js';
import type { MapData, MapNPC } from '../../src/types/index.js';
import { createMapData } from '../helpers/testUtils.js';

const ghost: MapNPC = { id: 'sleeper', x: 3, y: 2, sprite: 'none', dialog: ['Zzz...'] };
const state = { flags: new Set<string>(), items: new Set<string>(), mode: 'walking' as const, vehicles: [] };
const mapWith = (npcs: unknown[]): MapData => ({ ...createMapData(), npcs } as MapData);

describe('PT3-B3: sprite: none (a talk-only NPC)', () => {
  it('is the reserved name "none" and draws nothing', () => {
    expect(NO_SPRITE).toBe('none');
    expect(npcDrawsSprite('none')).toBe(false);
    expect(npcDrawsSprite('elf_prince')).toBe(true);
    const npc = new NPC(ghost, Texture.WHITE);
    expect(npc.talkOnly).toBe(true);
    expect(npc.sprite.visible).toBe(false);
    expect(new NPC({ ...ghost, sprite: 'villager' }, Texture.WHITE).sprite.visible).toBe(true);
  });

  it('MapLoader asks the atlas for no texture or frames for it, and the NPC stays invisible after a talk', async () => {
    const data = { loadMap: vi.fn().mockResolvedValue({ id: 't', width: 8, height: 8, layers: [[0]], tilesets: [],
      collision: new Array(64).fill(0), npcs: [ghost], transitions: [] }) } as unknown as DataLoader;
    const pl = { getNPCTexture: vi.fn().mockReturnValue(Texture.WHITE), getNPCFrames: vi.fn().mockReturnValue(null),
      getPlayerTexture: vi.fn().mockReturnValue(Texture.WHITE) };
    const { npcs } = await new MapLoader(data, pl as unknown as PlaceholderTextures).loadMap('t');
    expect(npcs).toHaveLength(1);
    expect(npcs[0].sprite.visible).toBe(false);
    expect(pl.getNPCTexture).not.toHaveBeenCalledWith('none');
    expect(pl.getNPCFrames).not.toHaveBeenCalledWith('none');
    npcs[0].faceToward(3, 3);
    npcs[0].endTalk();
    expect(npcs[0].sprite.visible).toBe(false);
  });

  it('blocks its cell (the field rules and the hero)', () => {
    const map = mapWith([ghost]);
    expect(canEnter(map, { x: 3, y: 2 }, 'walking', state)).toBe(false);
    expect(canEnter(map, { x: 3, y: 3 }, 'walking', state)).toBe(true);
  });

  it('is talked to from an adjacent cell, facing it', () => {
    const input = new InputManager();
    const player = new PlayerController({ startX: 3, startY: 3, texture: Texture.WHITE,
      collisionMap: new CollisionMap(mapWith([])), input, events: new EventBus() });
    const npc = new NPC(ghost, Texture.EMPTY);
    player.setNPCPositions([{ x: npc.tileX, y: npc.tileY }]);
    player.face('up');
    const sys = new NPCInteractionSystem();
    sys.setPlayer(player);
    sys.setInput(input);
    sys.setNPCs([npc]);
    vi.spyOn(input, 'isJustPressed').mockImplementation((a) => a === 'confirm');
    expect(sys.checkInteraction()).toBe(npc);
    player.face('left');
    expect(sys.checkInteraction()).toBeNull();
  });

  it('the map validator accepts it, but not on a wanderer or with a tint', () => {
    expect(() => validateMapData(mapWith([ghost]))).not.toThrow();
    expect(() => validateMapData(mapWith([{ ...ghost, wander: true }]))).toThrow(ValidationError);
    expect(() => validateMapData(mapWith([{ ...ghost, tint: '#ff0000' }]))).toThrow(ValidationError);
    // a drawn NPC still needs a sprite name (a string; its sheet is asset coverage's check)
    expect(() => validateMapData(mapWith([{ ...ghost, sprite: 5 }]))).toThrow(ValidationError);
  });
});
