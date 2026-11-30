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
