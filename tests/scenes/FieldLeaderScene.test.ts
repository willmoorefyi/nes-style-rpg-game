import { describe, it, expect, beforeAll, vi } from 'vitest';
import { FieldLeaderScene, leaderRowLabel } from '../../src/scenes/FieldLeaderScene.js';
import type { Game } from '../../src/core/Game.js';
import { Character } from '../../src/entities/Character.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { loadRealRegistries, tapInput, visibleLabels } from '../helpers/realData.js';

beforeAll(loadRealRegistries);

function open(party = four()) {
  const input = tapInput();
  const pop = vi.fn();
  const scene = new FieldLeaderScene({ party, input, scenes: { pop } } as unknown as Game);
  scene.enter();
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => scene.update(1));
  return { scene, tap, party, pop };
}

function four(): PartyManager {
  const party = new PartyManager();
  for (const [name, cls] of [['A', 'warrior'], ['B', 'thief'], ['C', 'white_mage'], ['D', 'black_mage']]) {
    party.add(new Character({ name, classData: ClassRegistry.getClass(cls)! }));
  }
  return party;
}

describe('QOL leader: the Leader screen', () => {
  it('lists the party in order with the current field leader marked, the cursor on them', () => {
    const { scene } = open();
    const labels = visibleLabels(scene.container);
    expect(labels).toContain(leaderRowLabel(four().get(0)!, true));
    expect(labels.filter((l) => l.includes('LEADER'))).toHaveLength(1);
    expect(scene.cursorIndex).toBe(0);
  });

  it('confirm makes the member the field leader without changing the order, then closes', () => {
    const { tap, party, pop } = open();
    tap('down');
    tap('down');
    tap('confirm');
    expect(party.fieldLeader?.name).toBe('C');
    expect(party.all.map((c) => c.name)).toEqual(['A', 'B', 'C', 'D']);
    expect(pop).toHaveBeenCalledTimes(1);
  });

  it('opens on the chosen leader; cancel closes without a change', () => {
    const party = four();
    party.setFieldLeader(3);
    const { scene, tap, pop } = open(party);
    expect(scene.cursorIndex).toBe(3);
    tap('up');
    tap('cancel');
    expect(party.fieldLeader?.name).toBe('D');
    expect(pop).toHaveBeenCalledTimes(1);
  });

  it('a fallen chosen leader: the marker is on the member who leads now', () => {
    const party = four();
    party.setFieldLeader(1);
    party.get(1)!.currentHp = 0;
    const { scene } = open(party);
    expect(visibleLabels(scene.container)).toContain(leaderRowLabel(party.get(0)!, true));
    expect(scene.cursorIndex).toBe(0);
  });
});
