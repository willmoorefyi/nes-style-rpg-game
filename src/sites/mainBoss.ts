/**
 * Classic pass T0 (CS-L210): the main-quest bosses' S7 equivalent (the user's rule 37, "a boss can never be walked
 * past", for Garland, Astos, the Vampire, Lich, Kary, Kraken, Tiamat, the Evil Eye, the Temple of the Past's bosses
 * and Chaos). Each boss of `MAIN_BOSSES` stands on its map (a `scriptedEncounters` NPC fight, or trigger cells) until
 * its flag is set. On the boss's own map, from its near-side entrances (`starts`), walking with every other gate
 * open (all the map's other flags and items held), the check fails when:
 *
 * - **bypassed**: with the boss standing (its NPC's and trigger cells shut), no cell, transition, chest, NPC or inspect
 *   cell the party reaches once it is beaten is lost: everything beyond is reached around it, or nothing lies beyond
 *   it (a boss guards its altar, crystal, way on or treasure). The search before the fight keeps the boss's own
 *   gates shut (a stair locked on its flag is not a way round) but sees the NPCs present once it is beaten, so a
 *   crystal that appears with the flag counts as behind it only if it stands behind it;
 * - **open sides** (`wide`, reported for a tranche to fix, a failure once the map is converted): the boss's cells have
 *   more than one near-side walkable neighbour, so the party meets it across a room, not in a single-file hall.
 *
 * Pure (no PixiJS), on the field rules the game runs (fieldRules.ts). Outside the verifier's closure.
 */
import { canEnter, transitionOpen, type FieldState } from '../systems/fieldRules.js';
import { npcPresent, type MapData } from '../types/index.js';

export interface MainBoss {
  /** The boss's map and the flag its defeat sets. */
  map: string;
  flag: string;
  /** The map's entrances the party arrives by before the fight (the near side). */
  starts: string[];
  /** The boss's name in reports. */
  name: string;
}

/** The main-quest bosses on the classic dungeon maps (the converted maps fail on any finding; the others report). */
export const MAIN_BOSSES: readonly MainBoss[] = [
  { name: 'Garland', map: 'temple-of-fiends', flag: 'GARLAND_DEFEATED', starts: ['entry'] },
  { name: 'Astos', map: 'western-keep-2f', flag: 'ASTOS_DEFEATED', starts: ['arrival', 'arrival_east', 'arrival_centre'] },
  { name: 'the Marsh bier guard', map: 'marsh-cave-b3', flag: 'MARSH_GUARD_DEFEATED', starts: ['arrival', 'pit'] },
  { name: 'the Vampire', map: 'cavern-earth-b3', flag: 'VAMPIRE_DEFEATED', starts: ['arrival'] },
  { name: 'Lich', map: 'cavern-earth-b5', flag: 'EARTH_CAVE_COMPLETE', starts: ['arrival'] },
  { name: 'Kary (the Ashen Queen)', map: 'gurgu-b5', flag: 'FIRE_CRYSTAL_LIT', starts: ['arrival'] },
  { name: 'the Evil Eye', map: 'ice-cavern-b3', flag: 'EVIL_EYE_DEFEATED', starts: ['arrival', 'pocket_w', 'pocket_e'] },
  { name: 'the trial guardian', map: 'citadel-3f', flag: 'ORDEALS_GUARD_DEFEATED', starts: ['arrival'] },
  { name: 'Kraken (the Drowned Sovereign)', map: 'sea-shrine-b5', flag: 'WATER_CRYSTAL_LIT', starts: ['arrival', 'arrival_west'] },
  { name: 'Tiamat (the Hollow Seraph)', map: 'sky-castle-5f', flag: 'WIND_CRYSTAL_LIT', starts: ['arrival'] },
  { name: 'Lich (past)', map: 'past-temple-1', flag: 'PAST_LICH_DEFEATED', starts: ['arrival'] },
  { name: 'Kary (past)', map: 'past-temple-2', flag: 'PAST_ASHEN_DEFEATED', starts: ['arrival', 'east'] },
  { name: 'Kraken (past)', map: 'past-temple-3', flag: 'PAST_DROWNED_DEFEATED', starts: ['arrival'] },
  { name: 'Tiamat (past)', map: 'past-temple-4', flag: 'PAST_SERAPH_DEFEATED', starts: ['arrival'] },
  { name: 'the Death Eye', map: 'past-temple-5', flag: 'DEATH_EYE_DEFEATED', starts: ['arrival'] },
  { name: 'Chaos', map: 'past-chaos', flag: 'CHAOS_DEFEATED', starts: ['arrival'] },
];

type Cell = { x: number; y: number };
const DIRS: readonly [number, number][] = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const k = (x: number, y: number): string => `${x},${y}`;

/** Every flag and item the map's gates, transitions and NPCs read (all held but the boss's flag). */
function heldState(map: MapData, flag: string, beaten: boolean): FieldState {
  const flags = new Set<string>();
  const items = new Set<string>();
  const add = (v: unknown): void => { if (typeof v === 'string') flags.add(v); else if (Array.isArray(v)) v.forEach(add); };
  for (const g of map.keyItemGates ?? []) { add(g.requiredFlag); add(g.requiredFlags); add(g.flag); if (g.requiredItem) items.add(g.requiredItem); }
  for (const t of map.transitions) { add(t.requiredFlag); add(t.requiredFlags); }
  flags.delete(flag);
  if (beaten) flags.add(flag);
  return { flags, items, mode: 'walking', vehicles: [] };
}

/** The boss's own cells: its NPC's (while present) and every trigger cell of its flag. */
export function bossCells(map: MapData, flag: string): Cell[] {
  const enc = (map.scriptedEncounters ?? []).filter((e) => e.flag === flag);
  const npcIds = new Set(enc.map((e) => e.npc).filter((n): n is string => typeof n === 'string'));
  const out = new Map<string, Cell>();
  for (const e of enc) out.set(k(e.x, e.y), { x: e.x, y: e.y });
  for (const n of map.npcs) if (npcIds.has(n.id)) out.set(k(n.x, n.y), { x: n.x, y: n.y });
  return [...out.values()];
}

interface Reach { cells: Set<string>; targets: Set<string> }

/** The cells and targets reached walking under `state`'s gates; the NPCs (targets) as present under `seen`. */
function reach(map: MapData, starts: Cell[], state: FieldState, shut: Set<string>, seen: FieldState = state): Reach {
  const cells = new Set<string>();
  const targets = new Set<string>();
  const todo = starts.filter((c) => canEnter(map, c, 'walking', state) && !shut.has(k(c.x, c.y)));
  for (const c of todo) cells.add(k(c.x, c.y));
  const chests = new Map<string, string>([
    ...(map.inspect ?? []).map((c): [string, string] => [k(c.x, c.y), `inspect:${c.x},${c.y}`]),
    ...map.npcs.filter((n) => !shut.has(k(n.x, n.y)) && npcPresent(n, (f) => seen.flags.has(f)))
      .map((n): [string, string] => [k(n.x, n.y), n.chestFlag ? `chest:${n.chestFlag}` : `npc:${n.id}`])]);
  while (todo.length) {
    const c = todo.pop() as Cell;
    for (const t of map.transitions) if (t.x === c.x && t.y === c.y && transitionOpen(t, state)) targets.add(`to:${t.targetMap}:${t.targetEntrance ?? `${t.targetX},${t.targetY}`}`);
    for (const [dx, dy] of DIRS) {
      const n = { x: c.x + dx, y: c.y + dy }, nk = k(n.x, n.y);
      const chest = chests.get(nk);
      if (chest) targets.add(chest);
      if (cells.has(nk) || shut.has(nk) || !canEnter(map, n, 'walking', state)) continue;
      cells.add(nk);
      todo.push(n);
    }
  }
  return { cells, targets };
}

/** The findings for one boss on its map (empty when it cannot be walked past and is met single file). */
export function mainBossApproach(map: MapData, boss: MainBoss): string[] {
  const block = bossCells(map, boss.flag);
  const at = `${boss.name} (${boss.map})`;
  if (!block.length) return [`${at}: no boss cell for ${boss.flag}`];
  const starts = boss.starts.map((s) => map.entrances?.[s]).filter((e): e is [number, number] => Array.isArray(e))
    .map(([x, y]) => ({ x, y }));
  if (starts.length !== boss.starts.length) return [`${at}: a start entrance is missing (${boss.starts.join(', ')})`];
  const shut = new Set(block.map((c) => k(c.x, c.y)));
  const beaten = heldState(map, boss.flag, true);
  const before = reach(map, starts, heldState(map, boss.flag, false), shut, beaten);
  const after = reach(map, starts, beaten, new Set());
  const lostCells = [...after.cells].filter((c) => !before.cells.has(c) && !shut.has(c));
  const lostTargets = [...after.targets].filter((t) => !before.targets.has(t));
  const out: string[] = [];
  if (!lostCells.length && !lostTargets.length) out.push(`${at}: bypassed (everything beyond is reached without the fight)`);
  const near = new Set<string>();
  for (const c of block) for (const [dx, dy] of DIRS) {
    const nk = k(c.x + dx, c.y + dy);
    if (before.cells.has(nk)) near.add(nk);
  }
  if (near.size > 1) out.push(`${at}: wide (met from ${near.size} near-side cells: ${[...near].sort().join(' ')}), not single file`);
  return out;
}
