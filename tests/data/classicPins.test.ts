/**
 * CS-L196: a classic dungeon converted to the site construction path (`layouts/classic/classic_floor.py`) keeps its
 * pinned cells. Each converted map has a fixture `tests/fixtures/classicPins/<map>.json` holding its mainline pins
 * from before the conversion (`classic_pins.py`): size, entrances, NPCs and chests, patches, key-item gates, scripted
 * encounters, rooms and the places its transitions lead to. Every pin must be unchanged unless the fixture's `moved`
 * lists it with its new value and reason (a new pin is listed there too). Then every outside reference into a
 * converted map is checked against the map itself: quest.yaml's `nonLoadBearing at:` cells point at an element of
 * their kind, every debug scenario starts on a walkable cell, and every cutscene warp names a real entrance or a
 * walkable cell; and every classic dungeon map is converted or on the shrinking pending list. RED: a moved chest or a stale `at:` is caught.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import { CLASSIC_MAPS, CLASSIC_PENDING, compiled, sourceRaw } from '../helpers/sitesRepo.js';

type Cell = [number, number];
type Src = { ground: string; entrances?: Record<string, number[]>; npcs?: { id: string; x: number; y: number }[];
  patches?: { id: string; cells: Cell[] }[]; keyItemGates?: { x: number; y: number; item?: string; flag?: string }[];
  scriptedEncounters?: { x: number; y: number; npc?: string; flag?: string }[]; rooms?: { id: string; rects: number[][] }[];
  transitions?: { targetMap: string; targetEntrance?: string }[] };
type Fixture = { map: string; base: string; pins: Record<string, unknown>; moved: Record<string, { to: unknown; reason: string }> };

/** The pin table of a map source (the Python twin is `classic_pins.pins`). */
export function pinsOf(src: Src): Record<string, unknown> {
  const rows = src.ground.replace(/\n$/, '').split('\n');
  const out: Record<string, unknown> = { size: [[...rows[0]].length, rows.length] };
  for (const [k, v] of Object.entries(src.entrances ?? {})) out[`entrance:${k}`] = v.slice(0, 2);
  for (const n of src.npcs ?? []) out[`npc:${n.id}`] = [n.x, n.y];
  for (const p of src.patches ?? []) out[`patch:${p.id}`] = [...p.cells[0]];
  for (const g of src.keyItemGates ?? []) out[`gate:${g.x},${g.y}`] = g.item ?? g.flag ?? true;
  for (const e of src.scriptedEncounters ?? []) out[`encounter:${e.npc ?? e.flag}`] = [e.x, e.y];
  for (const r of src.rooms ?? []) out[`room:${r.id}`] = r.rects;
  for (const t of src.transitions ?? []) out[`exit:${t.targetMap}/${t.targetEntrance ?? ''}`] = true;
  return out;
}

/** The pins that differ from the fixture without a `moved` entry saying so. */
export function pinErrors(fx: Fixture, cur: Record<string, unknown>): string[] {
  const out: string[] = [];
  for (const k of new Set([...Object.keys(fx.pins), ...Object.keys(cur)])) {
    const want = k in fx.moved ? fx.moved[k].to : fx.pins[k];
    const got = cur[k] ?? null;
    if (JSON.stringify(want ?? null) !== JSON.stringify(got)) {
      out.push(`${k}: ${JSON.stringify(got)} (${k in fx.moved ? 'moved to' : 'pinned at'} ${JSON.stringify(want ?? null)})`);
    }
  }
  for (const [k, m] of Object.entries(fx.moved)) if (!m.reason) out.push(`${k}: moved without a reason`);
  return out;
}

const fixture = (id: string): Fixture => JSON.parse(readFileSync(`tests/fixtures/classicPins/${id}.json`, 'utf-8')) as Fixture;
const IDS = new Set(CLASSIC_MAPS.map((m) => m.id));
const walk = new WalkingMode();
const walkable = (id: string, x: number, y: number): boolean => new CollisionMap(compiled(id), () => false).isWalkable(x, y, walk);

type Nlb = { map: string; kind: string; at?: Cell; ref?: string };
const QUEST = parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as { stages: { id: string; nonLoadBearing?: Nlb[] }[] };
const SCENARIOS = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as { id: string; map?: string; spawn?: Cell }[];
const CUTSCENES = parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as
  { id: string; steps: { type: string; map?: string; entrance?: string; x?: number; y?: number }[] }[];

describe('CS-L196: a converted classic map keeps its pinned cells', () => {
  for (const { id } of CLASSIC_MAPS) {
    it(`${id}: every pin as at mainline, or listed as moved with its reason`, () => {
      expect(pinErrors(fixture(id), pinsOf(sourceRaw(id) as unknown as Src))).toEqual([]);
    });
  }
  // T0 (CS-L209): every pending dungeon already has its fixture, taken at mainline before any tranche, so its pins
  // hold from now on: a tranche converts with the fixture as its baseline and lists every deliberate move there.
  for (const id of [...CLASSIC_PENDING].sort()) {
    it(`${id} (pending): its fixture exists and every pin still matches it`, () => {
      expect(pinErrors(fixture(id), pinsOf(sourceRaw(id) as unknown as Src))).toEqual([]);
    });
  }

  it("quest.yaml's nonLoadBearing cells on a converted map point at an element of their kind", () => {
    const bad: string[] = [];
    for (const s of QUEST.stages) for (const n of s.nonLoadBearing ?? []) {
      if (!IDS.has(n.map) || !n.at) continue;
      const src = sourceRaw(n.map) as unknown as Src & { inspect?: unknown };
      const [x, y] = n.at;
      const hit = n.kind === 'npc' ? (src.npcs ?? []).some((q) => q.x === x && q.y === y)
        : n.kind === 'patch' ? (src.patches ?? []).some((p) => p.cells.some(([a, b]) => a === x && b === y))
          : n.kind === 'gate' ? (src.keyItemGates ?? []).some((g) => g.x === x && g.y === y) : true;
      if (!hit) bad.push(`${s.id} ${n.map} ${n.kind} at (${x}, ${y})`);
    }
    expect(bad).toEqual([]);
  });

  it('every debug scenario on a converted map starts on a walkable cell', () => {
    const bad = SCENARIOS.filter((s) => s.map && IDS.has(s.map) && s.spawn && !walkable(s.map, s.spawn[0], s.spawn[1]))
      .map((s) => `${s.id} (${s.spawn![0]}, ${s.spawn![1]})`);
    expect(bad).toEqual([]);
  });

  it('every cutscene warp into a converted map names a real entrance or a walkable cell', () => {
    const bad: string[] = [];
    for (const c of CUTSCENES) for (const st of c.steps) {
      if (st.type !== 'warp' || !st.map || !IDS.has(st.map)) continue;
      const ents = (sourceRaw(st.map) as unknown as Src).entrances ?? {};
      if (st.entrance ? !(st.entrance in ents) : !walkable(st.map, st.x!, st.y!)) bad.push(`${c.id} -> ${st.map}`);
    }
    expect(bad).toEqual([]);
  });

  it('every classic dungeon map is converted or still pending, never both', () => {
    const travel = parse(readFileSync('assets/data/ff1-travel.yaml', 'utf-8')) as { dungeons: { maps: string[] }[] };
    const all = new Set([...travel.dungeons.flatMap((d) => d.maps), 'cardia-deep']);
    expect([...all].filter((m) => !IDS.has(m) && !CLASSIC_PENDING.has(m)).sort()).toEqual([]);
    expect([...IDS].filter((m) => CLASSIC_PENDING.has(m) || !all.has(m))).toEqual([]);
    expect([...CLASSIC_PENDING].filter((m) => !all.has(m))).toEqual([]);
  });

  it('RED: a moved chest and a stale pin are caught; a listed move passes', () => {
    const fx: Fixture = { map: 'm', base: 'x', pins: { 'npc:c': [1, 1], size: [4, 4] }, moved: {} };
    expect(pinErrors(fx, { 'npc:c': [1, 2], size: [4, 4] })).toEqual(['npc:c: [1,2] (pinned at [1,1])']);
    expect(pinErrors({ ...fx, moved: { 'npc:c': { to: [1, 2], reason: 'r' } } }, { 'npc:c': [1, 2], size: [4, 4] })).toEqual([]);
    expect(pinErrors(fx, { 'npc:c': [1, 1], size: [4, 4], 'npc:d': [0, 0] })).toEqual(['npc:d: [0,0] (pinned at null)']);
    expect(pinsOf({ ground: '--\n--\n', npcs: [{ id: 'a', x: 1, y: 0 }] })).toEqual({ size: [2, 2], 'npc:a': [1, 0] });
  });
});
