/**
 * PT3-B2 (docs/PLAYTEST_PT3_PLAN.md R6, Rev 2.1): every bed is the full-length 2-cell bed of PT3-B1
 * (`bed_long_top` over `bed_long_bottom`, placed by the layout scripts' `Room.long_bed`). The checks read the map
 * sources (assets-src/maps) for the placed objects and the compiled maps (assets/maps/ai) for collision.
 */
import { describe, it, expect } from 'vitest';
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';
import { CollisionMap } from '../../src/rendering/CollisionMap.js';
import { WalkingMode } from '../../src/entities/WalkingMode.js';
import type { MapData } from '../../src/types/index.js';

interface Deco { type: string; parts?: Array<Array<string | null>>; x: number; y: number; offset?: number[];
  above_rows?: number; walkable_rows?: number[] }
interface Source { id: string; objects?: Deco[]; npcs?: Array<{ id: string; x: number; y: number }> }

const SRC = 'assets-src/maps';
const OUT = 'assets/maps/ai';
/** the bed placements before PT3-B2 (85 `bed_top` decos on 42 maps) */
const OLD_COUNT = 85;
const OLD_PARTS = new Set(['bed_top', 'bed_bottom']);
const walk = new WalkingMode();

// every source but the world (its 256x256 source has no beds and is slow to parse)
const sources: Source[] = readdirSync(SRC)
  .filter((f) => f.endsWith('.yaml') && f !== 'overworld.yaml')
  .map((f) => readFileSync(join(SRC, f), 'utf-8'))
  .filter((t) => t.includes('bed'))
  .map((t) => parse(t) as Source);
const partsOf = (o: Deco) => (o.parts ?? []).flat().filter((p): p is string => !!p);
const beds = sources.flatMap((s) => (s.objects ?? [])
  .filter((o) => o.type === 'deco' && partsOf(o).includes('bed_long_top'))
  .map((o) => ({ map: s.id, o })));

describe('PT3-B2: full-length beds', () => {
  it('no map places the old 1-cell bed parts', () => {
    const old = sources.flatMap((s) => (s.objects ?? [])
      .filter((o) => partsOf(o).some((p) => OLD_PARTS.has(p))).map((o) => `${s.id} (${o.x}, ${o.y})`));
    expect(old).toEqual([]);
  });

  it(`every old bed became a long bed (>= ${OLD_COUNT} placements)`, () => {
    expect(beds.length).toBeGreaterThanOrEqual(OLD_COUNT);
  });

  it('each long bed is bed_long_top over bed_long_bottom, below-layer only, unlifted', () => {
    for (const { map, o } of beds) {
      const at = `${map} (${o.x}, ${o.y})`;
      expect(o.parts, at).toEqual([['bed_long_top'], ['bed_long_bottom']]);
      expect(o.offset ?? [0, 0], at).toEqual([0, 0]);
      expect(o.above_rows ?? 0, at).toBe(0);
      expect(o.walkable_rows ?? [], at).toEqual([]);
    }
  });

  it('each long bed blocks both its cells on the compiled map, and no drawn NPC stands on it', () => {
    const blocked: string[] = [];
    for (const { map, o } of beds) {
      const path = join(OUT, `${map}.yaml`);
      expect(existsSync(path), path).toBe(true);
      const m = parse(readFileSync(path, 'utf-8')) as MapData;
      const col = new CollisionMap(m);
      for (const y of [o.y, o.y + 1]) {
        if (col.isWalkable(o.x, y, walk)) blocked.push(`${map} (${o.x}, ${y}) walkable`);
        // a talk-only target (`sprite: none`, R6's sleeping prince) may sit on a bed
        const npc = (m.npcs ?? []).find((n) => n.x === o.x && n.y === y && n.sprite !== 'none');
        if (npc) blocked.push(`${map} (${o.x}, ${y}) NPC ${npc.id}`);
      }
    }
    expect(blocked).toEqual([]);
  });
});

/**
 * PT3-B3 (R6, Rev 2.1 "R6 bed patch"): the Elf prince sleeps in the chamber's `bed_long_prince`; the PRINCE_AWAKE
 * patch swaps its two cells' art to the empty bed (`bed_long`), with the bed cells' blocked terrain, so both cells
 * block with the flag unset and set. The talk target `elfheim_prince` (`sprite: none`) is on the head cell, talked to
 * from the walkable entrance `prince_side` beside it; the woken prince stands on another free cell beside it.
 */
describe('PT3-B3: the prince\'s bed', () => {
  const src = parse(readFileSync(join(SRC, 'elfheim-castle-chamber.yaml'), 'utf-8')) as Source & {
    patches: Array<{ id: string; flag: string; cells: number[][]; objects?: Deco[] }> };
  const m = parse(readFileSync(join(OUT, 'elfheim-castle-chamber.yaml'), 'utf-8')) as MapData;
  const bed = (src.objects ?? []).find((o) => partsOf(o).includes('bed_long_prince_top'))!;
  const patch = src.patches.find((p) => p.id === 'elf_prince_bed')!;
  const npc = (id: string) => m.npcs.find((n) => n.id === id)!;

  it('the sleeping bed is placed once, and the patch draws the empty bed on the same two cells', () => {
    expect(bed.parts).toEqual([['bed_long_prince_top'], ['bed_long_prince_bottom']]);
    expect(patch.flag).toBe('PRINCE_AWAKE');
    expect(patch.cells).toEqual([[bed.x, bed.y], [bed.x, bed.y + 1]]);
    expect(patch.objects).toEqual([{ type: 'deco', parts: [['bed_long_top'], ['bed_long_bottom']], x: bed.x, y: bed.y }]);
    expect(m.art?.patches?.elf_prince_bed).toBeDefined();
  });

  it('both bed cells block with PRINCE_AWAKE unset and set', () => {
    for (const awake of [false, true]) {
      const col = new CollisionMap(m, (f) => awake && f === 'PRINCE_AWAKE');
      for (const y of [bed.y, bed.y + 1]) expect(col.isWalkable(bed.x, y, walk), `(${bed.x}, ${y}) awake ${awake}`).toBe(false);
    }
  });

  it('the talk target is on the head cell, talked to from prince_side; the woken prince stands beside the bed', () => {
    const sleeper = npc('elfheim_prince');
    expect([sleeper.sprite, sleeper.x, sleeper.y, sleeper.hideIf]).toEqual(['none', bed.x, bed.y, 'PRINCE_AWAKE']);
    const [tx, ty] = m.entrances!.prince_side;
    expect(Math.abs(tx - bed.x) + Math.abs(ty - bed.y)).toBe(1);
    for (const awake of [false, true]) {
      expect(new CollisionMap(m, (f) => awake && f === 'PRINCE_AWAKE').isWalkable(tx, ty, walk)).toBe(true);
    }
    const up = npc('elfheim_prince_awake');
    expect([up.sprite, up.showIf]).toEqual(['elf_prince', 'PRINCE_AWAKE']);
    expect(Math.abs(up.x - bed.x) + Math.abs(up.y - bed.y)).toBe(1);
    expect([up.x, up.y]).not.toEqual([tx, ty]);
    expect(new CollisionMap(m).isWalkable(up.x, up.y, walk)).toBe(true);
  });
});
