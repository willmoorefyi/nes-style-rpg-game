/**
 * Music tranche 2 (docs/MUSIC_PLAN.md 4, 8): the battle's opening track is data, the `music` of an enemy record
 * (assets/data/enemies.yaml), read by `battleMusic` and handed to the scene by BattleTrigger. The four fiends and
 * their rematches play `fiend`, Chaos `chaos`, a fight that starts on its last body `chaos_final`; every other boss
 * still plays `boss`, and a fight that is no boss leaves the scene its default (`battle`).
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { BattleTrigger } from '../../src/systems/BattleTrigger.js';
import { BOSS_MUSIC, battleMusic } from '../../src/systems/battleMusic.js';
import { EventBus } from '../../src/core/EventBus.js';
import type { Game } from '../../src/core/Game.js';
import type { EnemyData } from '../../src/types/index.js';
import { createMockGame } from '../helpers/testUtils.js';

const made = vi.hoisted(() => [] as Array<{ music?: string }>);
vi.mock('../../src/scenes/BattleScene.js', () => ({
  BattleScene: class {
    constructor(_deps: unknown, config: { music?: string }) { made.push(config); }
  },
}));

const ENEMIES = parse(readFileSync('assets/data/enemies.yaml', 'utf-8')) as EnemyData[];
const MANIFEST = JSON.parse(readFileSync('assets/data/audio-manifest.json', 'utf-8')) as { music: Record<string, unknown> };
const BOSS = { canRun: false, isBoss: true };
const FIENDS = ['lich', 'ashen_queen', 'drowned_sovereign', 'hollow_seraph'];

async function musicOf(enemyIds: string[], boss?: typeof BOSS): Promise<string | undefined> {
  const base = createMockGame();
  const game = { ...base, currentMapId: 'overworld', events: new EventBus(),
    party: { ...base.party, all: [{ name: 'Hero', currentHp: 100, maxHp: 100 }], toJSON: () => [] } };
  game.data.loadEnemies.mockResolvedValue(ENEMIES);
  made.length = 0;
  await new BattleTrigger(game as unknown as Game, { ensure: async () => {} }).triggerBattle(enemyIds, boss);
  expect(made).toHaveLength(1);
  return made[0].music;
}

describe('the battle track is data (music tranche 2)', () => {
  beforeEach(() => { made.length = 0; });

  it.each([
    [['lich', 'earth_elemental', 'earth_elemental'], 'cavern-earth-b5'],
    [['ashen_queen', 'fire_lizard'], 'gurgu-b5'],
    [['drowned_sovereign'], 'sea-shrine-b5'],
    [['hollow_seraph', 'air_elemental'], 'sky-castle-5f'],
    [['lich_2', 'death_knight', 'death_knight'], 'past-temple-1'],
    [['ashen_queen_2', 'rhyos'], 'past-temple-2'],
    [['drowned_sovereign_2'], 'past-temple-3'],
    [['hollow_seraph_2'], 'past-temple-4'],
  ])('a fiend battle %j (%s) requests fiend', async (ids) => {
    expect(await musicOf(ids, BOSS)).toBe('fiend');
  });

  it('the Chaos fight requests chaos; a fight that starts on the last body (the chaos_final scenario) chaos_final', async () => {
    expect(await musicOf(['chaos'], BOSS)).toBe('chaos');
    expect(await musicOf(['chaos'])).toBe('chaos');                    // the debug scenarios pass no boss config
    expect(await musicOf(['chaos_horizon'])).toBe('chaos_final');
  });

  it.each([
    [['garland']], [['astos', 'gargoyle', 'gargoyle', 'gargoyle']], [['grave_warden', 'zombie', 'zombie']],
    [['vampire', 'mummy', 'mummy', 'mummy']], [['death_eye', 'iron_golem']], [['jarl_hrimgar', 'winter_wolf', 'winter_wolf']],
  ])('another boss %j still plays boss', async (ids) => {
    expect(await musicOf(ids, BOSS)).toBe(BOSS_MUSIC);
    expect(BOSS_MUSIC).toBe('boss');
  });

  it('a fight that is no boss names no track (the scene plays battle)', async () => {
    expect(await musicOf(['goblin', 'goblin'])).toBeUndefined();
    expect(await musicOf(['goblin'], { canRun: true, isBoss: false })).toBeUndefined();
  });

  it('battleMusic: the first enemy that names a track wins over boss; none and no boss is undefined', () => {
    expect(battleMusic([{}, { music: 'fiend' }, { music: 'chaos' }], true)).toBe('fiend');
    expect(battleMusic([{ music: 'fiend' }], false)).toBe('fiend');
    expect(battleMusic([{}, {}], true)).toBe('boss');
    expect(battleMusic([{}], false)).toBeUndefined();
    expect(battleMusic([], true)).toBe('boss');
  });

  it('the records: only the four fiends, their rematches and the four Chaos records name a track, each in the manifest', () => {
    const named = Object.fromEntries(ENEMIES.filter((e) => e.music !== undefined).map((e) => [e.id, e.music]));
    expect(named).toEqual({
      ...Object.fromEntries(FIENDS.flatMap((id) => [[id, 'fiend'], [`${id}_2`, 'fiend']])),
      chaos: 'chaos', chaos_orrery: 'chaos', chaos_horizon: 'chaos_final', chaos_horizon_core: 'chaos_final',
    });
    for (const id of new Set(Object.values(named))) expect(Object.keys(MANIFEST.music), id).toContain(id);
    for (const id of FIENDS) expect(ENEMIES.find((e) => e.id === `${id}_2`)?.rematchOf, id).toBe(id);
  });
});
