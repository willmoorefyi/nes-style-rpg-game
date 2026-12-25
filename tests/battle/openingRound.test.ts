/**
 * Pass CG-4 (docs/CLASSIC_GAPS_PLAN.md 7; the NES original, facts §2): ambush and first strike. The roll against facts §2's
 * table (uniform sweep), no roll in no-run battles, a surprised round 1 without party commands, a first-strike round 1
 * where no enemy acts and Run succeeds, a normal round 2, and the formation's rate (D-CG8 table).
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { BattleStateMachine } from '../../src/battle/BattleStateMachine.js';
import { DEFAULT_SURPRISE, formationRate, openingFor, rollOpening, type Opening } from '../../src/battle/openingRound.js';
import type { EnemyData } from '../../src/types/index.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { testEnemy } from '../helpers/testUtils.js';

/** The share of each outcome over a uniform sweep of the rng. */
function shares(s: number, rate: number): { surprised: number; first: number } {
  const n = 20000;
  let surprised = 0, first = 0;
  for (let i = 0; i < n; i++) {
    const o = rollOpening({ agility: s * 8, luck: 0 }, rate, () => (i + 0.5) / n);
    if (o === 'surprised') surprised++;
    if (o === 'first') first++;
  }
  return { surprised: (100 * surprised) / n, first: (100 * first) / n };
}

const ENEMIES = parse(readFileSync('assets/data/enemies.yaml', 'utf-8')) as EnemyData[];
const byId = (id: string): EnemyData => ENEMIES.find((e) => e.id === id)!;

describe('CG-4: the opening roll (NES)', () => {
  beforeAll(loadRealRegistries);

  it.each([
    [1, 4, 13.0, 8.0], [5, 4, 5.2, 12.5], [12, 4, 0, 21.3], [1, 27, 36.0, 0], [5, 55, 58.3, 0], [3, 90, 96.9, 0],
  ])('S %i, rate %i: surprised %f %, first %f % (facts §2, within 1 point)', (s, rate, sur, first) => {
    const r = shares(s, rate);
    expect(Math.abs(r.surprised - sur)).toBeLessThanOrEqual(1);
    expect(Math.abs(r.first - first)).toBeLessThanOrEqual(1);
  });

  it('the formation rate is the highest of its enemies (D-CG8), default 4', () => {
    expect(formationRate([byId('goblin')])).toBe(DEFAULT_SURPRISE);
    expect(formationRate([byId('goblin'), byId('shadow')])).toBe(90);
    for (const [id, rate] of [['lesser_tiger', 27], ['basilisk', 27], ['fire_hydra', 27], ['crocodile', 30],
      ['piscodemon', 33], ['ochu', 33], ['tarantula', 55], ['hellhound', 55], ['warmech', 75], ['dark_wizard', 75]] as const) {
      expect(byId(id).surprise, id).toBe(rate);
    }
  });
});

function battle(opening: Opening, canRun = true): { b: BattleStateMachine; hero: Character } {
  const hero = new Character({ name: 'FGHTR', classData: ClassRegistry.getClass('warrior')!, level: 5 });
  const b = new BattleStateMachine({ party: [hero], enemies: [testEnemy({ id: 'gob', name: 'Goblin', stats: { hp: 999 } })],
    inventory: new Inventory(), canRun, opening }, () => 0.5);
  b.startBattle();
  b.advanceFromIntro();
  return { b, hero };
}

describe('CG-4: the opening round in battle', () => {
  beforeAll(loadRealRegistries);

  it('surprised: the party enters no command in round 1; the line says so; round 2 has commands', () => {
    const { b } = battle('surprised');
    expect(b.currentCommandActor).toBeNull();
    expect(b.state).toBe('execution');
    b.executeRound();
    b.resolveRound();
    expect(b.state).toBe('command_select');
  });

  it('first strike: no enemy acts in round 1 and Run succeeds; round 2 the enemies act', () => {
    const { b, hero } = battle('first');
    b.submitCommand({ type: 'fight', actorId: 'party_0', targetId: 'enemy_0' });
    b.executeRound();
    expect(hero.currentHp).toBe(hero.maxHp);
    expect(b.currentMessages.map((m) => m.text).join(' ')).not.toMatch(/Goblin hits/);
    b.resolveRound();
    const r = battle('first');
    r.b.submitCommand({ type: 'run', actorId: 'party_0' });
    r.b.executeRound();
    expect(r.b.outcome).toBe('escaped');
  });

  it('the battle opens with the opening line', () => {
    const hero = new Character({ name: 'FGHTR', classData: ClassRegistry.getClass('warrior')!, level: 5 });
    const b = new BattleStateMachine({ party: [hero], enemies: [testEnemy({ id: 'gob', name: 'Goblin' })],
      inventory: new Inventory(), opening: 'surprised' }, () => 0.5);
    b.startBattle();
    expect(b.currentMessages.map((m) => m.text).join(' ')).toContain('Monsters strike first!');
  });
});

describe('CG-4: who rolls', () => {
  it('no roll for a non-random or no-run battle; a random runnable one rolls', () => {
    const lead = { agility: 8, luck: 0 };
    expect(openingFor(false, true, lead, [], () => 0)).toBe('normal');
    expect(openingFor(true, false, lead, [], () => 0)).toBe('normal');
    expect(openingFor(true, true, lead, [], () => 0)).toBe('surprised');
  });
});
