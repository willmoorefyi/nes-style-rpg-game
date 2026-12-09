/**
 * Pass CS-2 (docs/CLASSIC_SITES_PLAN.md 4.3; site 8's design sheet, ruling Q-8.1): site cs08's solver checks, and the
 * structural test of its one-way drops (S6 checks only flags, and the Gloam has none): with the Gullet's drop removed,
 * or the Last Drop, the boss, the boss chest, B3's open-cell chest and the necromancer anchor are lost; B2's four
 * pockets are four separate walking areas; no gallery cell is a way down and the gallery is not reached from B1's
 * floor. RED: a two-way rope (a gallery cell back down into the Gullet's pocket) makes the Gullet bypassable.
 */
import { describe, expect, it } from 'vitest';
import { loadSiteRepo, solverInput } from '../../src/sites/siteLoad.js';
import { solveSite } from '../../src/sites/siteSolver.js';
import { doorStarts, SiteGraph, type SiteSolverInput } from '../../src/sites/siteGraph.js';
import type { MapData, MapTransition } from '../../src/types/index.js';

const B1 = 'elf-gloam-b1', B2 = 'elf-gloam-b2', B3 = 'elf-gloam-b3';
const DEEP = ['boss:CS08_BOSS', 'chest:CHEST_CS08_GAOLER', 'chest:CHEST_CS08_OPEN_CELL', 'anchor:cs08_anchor_necromancer'];
const GALLERY_ROWS = 4;                                   // B1's gallery: rows 3-4 (CS-2 fix2: a wall row added on top, L23)

function input(): SiteSolverInput {
  const repo = loadSiteRepo();
  const i = solverInput(repo, repo.sites.sites.find((s) => s.id === 'cs08')!);
  if (typeof i === 'string') throw new Error(i);
  return i;
}

/** The input with each map's transitions passed through `edit`. */
function edited(base: SiteSolverInput, edit: (map: MapData) => MapTransition[]): SiteSolverInput {
  return { ...base, maps: new Map([...base.maps].map(([id, m]) => [id, { ...m, transitions: edit(m) }])) };
}

function reachedFromDoor(i: SiteSolverInput): SiteGraph {
  const g = new SiteGraph(i);
  g.explore(doorStarts(i).flatMap((d) => (d.state ? [d.state] : [])));
  return g;
}

/** The structural faults of the drops (empty when the Gloam's one-way design holds). */
function dropFaults(base: SiteSolverInput): string[] {
  const out: string[] = [];
  const full = reachedFromDoor(base);
  for (const t of DEEP) if (!full.reached.has(t)) out.push(`${t} unreachable even with every drop`);
  const noGullet = edited(base, (m) => m.transitions.filter((t) => !(m.id === B1 && t.targetEntrance === 'gullet' && t.y > GALLERY_ROWS)));
  const noLast = edited(base, (m) => m.transitions.filter((t) => !(m.id === B2 && t.targetMap === B3)));
  for (const [name, i] of [['the Gullet', noGullet], ['the Last Drop', noLast]] as const) {
    const g = reachedFromDoor(i);
    for (const t of DEEP) if (g.reached.has(t)) out.push(`${t} reached without ${name}`);
  }
  const b1 = base.maps.get(B1)!;
  for (const t of b1.transitions) {
    if (t.y <= GALLERY_ROWS && t.targetMap !== B1) out.push(`gallery cell (${t.x}, ${t.y}) leads down to ${t.targetMap}`);
  }
  const floorOnly = edited(base, (m) => (m.id === B1 ? m.transitions.filter((t) => !base.maps.has(t.targetMap) || t.targetMap === B1) : []));
  const onB1 = reachedFromDoor(floorOnly);
  for (const s of onB1.nodes.values()) {
    if (s.map === B1 && s.y <= GALLERY_ROWS) { out.push(`the gallery (${s.x}, ${s.y}) is reached from B1's floor`); break; }
  }
  const b2 = base.maps.get(B2)!;
  const alone = edited(base, (m) => (m.id === B2 ? m.transitions.filter((t) => t.targetMap === B2) : []));
  const pockets = Object.entries(b2.entrances ?? {}).map(([name, [x, y]]) => {
    const g = new SiteGraph(alone);
    g.explore([{ map: B2, x, y, flags: [], progress: [] }]);
    return { name, cells: new Set([...g.nodes.values()].filter((s) => s.map === B2).map((s) => `${s.x},${s.y}`)) };
  });
  for (const a of pockets) {
    for (const b of pockets) {
      const [bx, by] = b2.entrances![b.name];
      if (a !== b && a.cells.has(`${bx},${by}`)) out.push(`B2's pockets ${a.name} and ${b.name} touch`);
    }
  }
  if (pockets.length !== 4) out.push(`B2 has ${pockets.length} landings, not 4`);
  return out;
}

/** The input with B1's rail lines passed through `edit`. */
function lines(base: SiteSolverInput, edit: (m: MapData) => MapData['conveyors']): SiteSolverInput {
  return { ...base, maps: new Map([...base.maps].map(([id, m]) => [id, id === B1 ? { ...m, conveyors: edit(m) } : m])) };
}

describe('site cs08: the gaolers\' chute (int-beacon, user playtest 2026-12-09)', () => {
  const base = input();
  const b1 = base.maps.get(B1)!;
  const chute = b1.conveyors!.find((c) => c.id === 'gaolers_chute')!;
  const landing = b1.entrances!.from_gallery;
  const graph = (i: SiteSolverInput, x: number, y: number): SiteGraph => {
    const g = new SiteGraph(i);
    g.explore([{ map: B1, x, y, flags: [], progress: [] }]);
    return g;
  };

  it('a slide, not a walk: no same-map transition, only its head and lip are walkable, it ends below the lip', () => {
    expect(b1.transitions.filter((t) => t.targetMap === B1)).toEqual([]);
    expect(chute.ride).toBe('slide');
    const walkable = chute.path.filter(([x, y]) => b1.collision[y * b1.width + x] !== 1).map(([x, y]) => `${x},${y}`);
    const [hx, hy] = chute.path[0], [lx, ly] = chute.path[chute.path.length - 2];
    expect(walkable).toEqual([`${hx},${hy}`, `${lx},${ly}`, `${landing[0]},${landing[1]}`]);
    expect(chute.path[chute.path.length - 1]).toEqual(landing);
  });

  // B1 alone (no drop down, no way out): the gallery and the floor are joined only by the chute
  const alone = edited(base, (m) => (m.id === B1 ? m.transitions.filter((t) => t.targetMap === B1) : []));

  it('a one-way edge: from the gallery\'s end the chute reaches the passage; from the passage, never the gallery', () => {
    const top = graph(alone, chute.path[0][0] - 1, chute.path[0][1]);
    expect([...top.nodes.values()].some((s) => s.map === B1 && s.x === landing[0] && s.y === landing[1])).toBe(true);
    const below = graph(alone, landing[0], landing[1]);
    expect([...below.nodes.values()].some((s) => s.map === B1 && s.y <= GALLERY_ROWS)).toBe(false);
  });

  it('RED: with the lip\'s push gone the chute is climbed back to the gallery (walkable ride cells)', () => {
    const open = lines(alone, (m) => m.conveyors!.filter((c) => c.id !== 'chute_lip_push'));
    const climbable = { ...open, maps: new Map([...open.maps].map(([id, m]) => [id, id === B1
      ? { ...m, collision: m.collision.map((v, i) => (chute.path.some(([x, y]) => y * m.width + x === i) ? 8 : v)) } : m])) };
    const below = graph(climbable, landing[0], landing[1]);
    expect([...below.nodes.values()].some((s) => s.map === B1 && s.y <= GALLERY_ROWS)).toBe(true);
  });

  it('RED: with the chute gone the gallery has no way out (S2), and the line counts as needed', () => {
    const r = solveSite(lines(base, (m) => m.conveyors!.filter((c) => c.id !== 'gaolers_chute')));
    expect(r.checks.S2.length).toBeGreaterThan(0);
    expect(solveSite(base).checks.S6).toEqual([]);
  });
});

describe('site cs08', () => {
  it('the solver finds every chest, the boss and the anchors from each door, and a way out from every state', () => {
    const r = solveSite(input());
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(100);
  });

  it('the drops are one way: only the Gullet and the Last Drop reach the Gaoler; the pockets and the gallery are sealed', () => {
    expect(dropFaults(input())).toEqual([]);
  });

  it('RED: a two-way rope (the gallery back down into the Gullet\'s pocket) makes the Gullet bypassable', () => {
    const base = input();
    const two = edited(base, (m) => (m.id === B1
      ? [...m.transitions, { x: 19, y: 4, targetMap: B2, targetEntrance: 'gullet' } as MapTransition] : m.transitions));
    const faults = dropFaults(two);
    expect(faults).toContain('boss:CS08_BOSS reached without the Gullet');
    expect(faults.some((f) => f.startsWith('gallery cell (19, 4) leads down'))).toBe(true);
  });
});
