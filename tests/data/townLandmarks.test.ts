/**
 * LANDMARKS (user ruling 2026-12-03, from a landmark survey of the original): Elfheim's graveyard (Link's grave, an Erdrick
 * nod), Matoya's backwards broom, Queen Jane beside the King, Melmond's fallen-in houses and Lufenia's written words
 * (unreadable until LUFENIAN_LEARNED). Read from the compiled maps the game plays (assets/maps/ai).
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import { resolveNPCDialog, type ConditionalDialog, type MapData } from '../../src/types/index.js';

const walk = new WalkingMode();
const mapOf = (id: string) => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;
type Inspect = { x: number; y: number; text: string[] | ConditionalDialog[] };
const inspects = (m: MapData) => ((m as unknown as { inspect?: Inspect[] }).inspect ?? []);
const read = (i: Inspect, flags: string[] = []) => resolveNPCDialog(i.text, (f) => flags.includes(f));

/** Cells reachable on foot from the map's first entrance, NPC cells blocked. */
function reachable(m: MapData): Set<string> {
  const col = new CollisionMap(m);
  const npcs = new Set(m.npcs.map((n) => `${n.x},${n.y}`));
  const start = Object.values(m.entrances ?? {})[0] as [number, number];
  const seen = new Set([`${start[0]},${start[1]}`]);
  const queue = [start];
  while (queue.length) {
    const [x, y] = queue.shift()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const k = `${x + dx},${y + dy}`;
      if (seen.has(k) || npcs.has(k) || !col.isWalkable(x + dx, y + dy, walk)) continue;
      seen.add(k);
      queue.push([x + dx, y + dy]);
    }
  }
  return seen;
}
const besideReachable = (seen: Set<string>, x: number, y: number) =>
  [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => seen.has(`${x + dx},${y + dy}`));

describe('LANDMARKS: the Elfheim graveyard', () => {
  const m = mapOf('elfheim');
  const col = new CollisionMap(m);
  const graves = inspects(m).filter((i) => i.y >= 7 && i.y <= 12);      // the rows north of the apron (CS-2: the barrow's above)
  it('six graves on the rise, each solid and read from a cell the gate reaches', () => {
    const seen = reachable(m);
    expect(graves).toHaveLength(6);
    for (const g of graves) {
      expect(col.isWalkable(g.x, g.y, walk), `(${g.x}, ${g.y})`).toBe(false);
      expect(besideReachable(seen, g.x, g.y), `(${g.x}, ${g.y})`).toBe(true);
    }
  });
  it("one reads the original's \"Here lies Link\", one points to Erdrick's tomb east of Cornelia", () => {
    const lines = graves.map((g) => read(g).join(' '));
    expect(lines).toContain('Here lies Link.');
    expect(lines.filter((l) => /Erdrick/.test(l) && /east of Cornelia/.test(l))).toHaveLength(1);
    expect(new Set(lines).size).toBe(lines.length);
  });
});

describe('LANDMARKS: the Royal Barrow mound (pass CS-2, site 5)', () => {
  const m = mapOf('elfheim');
  it('a mound at the head of the grave path, north of the lamp: its door leads into the barrow, its entrance and sign reached', () => {
    const seen = reachable(m);
    const [ex, ey] = m.entrances!.elfheim_barrow;
    expect(seen.has(`${ex},${ey}`)).toBe(true);
    const door = m.transitions.find((t) => t.targetMap === 'elf-royal-barrow-b1');
    expect(door).toMatchObject({ x: ex, y: ey - 1, targetEntrance: 'arrival' });
    const sign = inspects(m).find((i) => read(i).join(' ').includes("Bear the hedges' light"))!;
    expect(Math.max(Math.abs(sign.x - ex), Math.abs(sign.y - ey))).toBeLessThanOrEqual(3);
    expect(besideReachable(seen, sign.x, sign.y)).toBe(true);
    expect(m.transitions[0].targetMap).toBe('overworld');                    // the south gate stays the first way out
  });
});

describe("LANDMARKS: Matoya's backwards broom", () => {
  const brooms = mapOf('matoya-cave').npcs.filter((n) => n.id.startsWith('broom_'));
  const says = (id: string, flags: string[]) => resolveNPCDialog(brooms.find((b) => b.id === id)!.dialog, (f) => flags.includes(f));
  it('broom 2 speaks a true world-map hint backwards, before and after Matoya sees; the others speak forwards', () => {
    for (const flags of [[], ['A1_O_HERB_GIVEN']]) {
      const line = says('broom_2', flags)[0];
      const quoted = line.match(/"(.*)"/)![1];
      const forward = [...quoted].reverse().join('');
      expect(forward).toMatch(/^The /);
      expect(forward).toMatch(/\.$/);
    }
    expect([...says('broom_2', []).join('').match(/"(.*)"/)![1]].reverse().join('')).toMatch(/far side/);
    for (const id of ['broom_1', 'broom_3']) expect(says(id, [])[0]).toMatch(/^The broom /);
  });
});

describe('LANDMARKS: Queen Jane', () => {
  const queen = mapOf('cornelia-castle-2f').npcs.find((n) => n.id === 'queen')!;
  const says = (flags: string[]) => resolveNPCDialog(queen.dialog, (f) => flags.includes(f)).join(' ');
  it('stands beside the King with a line for every story state, each one hers', () => {
    expect([queen.x, queen.y]).toEqual([20, 8]);
    const states = [[], ['PRINCESS_RESCUED'], ['PRINCESS_RESCUED', 'INTRO_COMPLETE'], ['INTRO_COMPLETE', 'BRIDGE_BUILT'],
      ['BRIDGE_BUILT', 'BIKKE_DEFEATED'], ['BIKKE_DEFEATED', 'AIRSHIP_RAISED']];
    const lines = states.map(says);
    expect(new Set(lines).size).toBe(states.length);
    expect(lines[0]).toMatch(/Garland/);
    expect(lines[1]).toMatch(/home/);
  });
});

describe("LANDMARKS: Melmond's fallen-in houses", () => {
  const m = mapOf('melmond');
  const ruins = inspects(m).filter((i) => /wall/.test(read(i).join(' ')) && (i.x === 31 || i.x === 36));
  it('two roofless ruins, each with its own inspect line, no way into a house and one cellar hatch (CS-3, D-CS19)', () => {
    expect(ruins).toHaveLength(2);
    const seen = reachable(m);
    ruins.forEach((r, i) => {
      expect(besideReachable(seen, r.x, r.y)).toBe(true);
      // no transition in the ruin's 5x4 footprint but its cellar hatch into the Undercroft (site 10)
      const inside = m.transitions.filter((t) => t.x >= r.x && t.x < r.x + 5 && t.y >= r.y - 2 && t.y < r.y + 2);
      expect(inside.map((t) => [t.targetMap, t.targetEntrance])).toEqual([['ert-undercroft-b1', i === 0 ? 'arrival' : 'arrival_b']]);
    });
  });
});

describe("LANDMARKS: Lufenia's written words", () => {
  // every inspect cell of Lufenia but the plain stair to the Star Vaults (CS-7, (11, 4)) is in the old tongue
  const written = inspects(mapOf('lufenia')).filter((i) => !(i.x === 11 && i.y === 4));
  it('the gate sign, the orrery, a lectern, the forum plate and the sky-glass are Lufenian until LUFENIAN_LEARNED', () => {
    expect(written.map((w) => [w.x, w.y])).toEqual([[25, 39], [23, 15], [18, 13], [23, 28], [43, 5]]);
    for (const w of written) {
      const before = read(w), after = read(w, ['LUFENIAN_LEARNED']);
      expect(before[0]).toBe('The letters are Lufenian. You cannot read them.');
      expect(before.length).toBe(after.length + 1);
      after.forEach((line, i) => {
        expect(before[i + 1]).not.toBe(line);
        expect(before[i + 1].split(' ').length).toBe(line.split(' ').length);   // word for word
      });
    }
    expect(read(written[0], ['LUFENIAN_LEARNED'])[0]).toMatch(/^LUFENIA\./);
  });
});
