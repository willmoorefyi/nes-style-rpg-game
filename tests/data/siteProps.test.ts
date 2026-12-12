/**
 * CS-1L, lesson L1 (docs/CLASSIC_SITES_PLAN.md 18): every interactive thing answers when inspected. Every interactive
 * prop kind of the site kits (the CS-1 pack's pieces, the AR props, and every prop a site map places) has one shared
 * default line in `layouts/sites/site_props.json`, and no interactive prop on a site map is silent: it has an inspect
 * cell on one of its cells, or on a blocked cell beside it (a slab's arch, a false wall's end). RED fixtures: a barrel
 * with no line, a kind missing from the table.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { BUILT_MAP_IDS, compiled, sourceRaw } from '../helpers/sitesRepo.js';
import { siteProps } from '../helpers/siteRegistry.js';

/** What counts as interactive (the user's list: graves, coffins, levers, stones, plates, braziers, barrels, shelves,
 *  crates and doors; plus the stands, altars, cages and urns a player would try; CS-2: the ELF sites' biers, niches,
 *  sconces, moonstones, wells, webs, nests, ropes, roosts and the like). */
const INTERACTIVE = /coffin|sarcophag|lever|false_wall|plate|brazier|lamp|lantern|barrel|keg|shelf|crate|door|portcullis|bar_gate|lectern|desk|altar|cage|cauldron|urn|mine_cart|bier|niche|sconce|grave_goods|statue|seam|moonstone|sunstone|moonstep|moonwell_sealed|moonwell_open|tablet|watchstone|moon_pool|tent|chopping|campfire|cocoon|_board|web_whole|web_burned|great_web|brood_web|great_oak|webwort|nest|rack|shaft_landing|rope|roost|guano|marker|chute/;
const FLOORS = '-_%+=';

type Obj = { x: number; y: number; parts?: (string | null)[][]; above_rows?: number; block?: boolean };
type Cell = { x: number; y: number };
type Src = { ground: string; objects?: Obj[]; npcs?: Cell[]; inspect?: Cell[]; patches?: { objects?: Obj[] }[];
  conveyors?: { path: [number, number][] }[] };

const TABLE = siteProps<{ kinds:
  Record<string, { parts: string[]; text: string[] }> }>().kinds;
const KIND = new Map(Object.entries(TABLE).flatMap(([k, r]) => r.parts.map((p) => [p, k] as const)));

const kindOf = (o: Obj): string | null => {
  const first = (o.parts ?? []).flat().find((p): p is string => !!p);
  return first ? first.replace(/(_\d+)+$/, '') : null;
};

/** The interactive kinds in `names` that have no default line. */
function unlisted(names: Iterable<string>): string[] {
  return [...new Set(names)].filter((n) => INTERACTIVE.test(n) && !KIND.has(n)).sort();
}

/** The silent interactive props of a source map, given the inspect cells it ends up with. */
function silent(src: Src, inspect: Cell[]): string[] {
  const rows = src.ground.replace(/\n$/, '').split('\n');
  const own = new Set(inspect.map((c) => `${c.x},${c.y}`));
  const taken = new Set((src.npcs ?? []).map((n) => `${n.x},${n.y}`));
  for (const o of src.objects ?? []) {
    (o.parts ?? []).forEach((r, j) => r.forEach((p, i) => {
      if (p && j >= (o.above_rows ?? 0) && o.block !== false) taken.add(`${o.x + i},${o.y + j}`);
    }));
  }
  // a prop wholly on a line's ride-only cells (blocked, after its boarding cell: the Gloam's chute) is never beside the
  // hero, so it answers nothing
  const rails = new Set((src.conveyors ?? []).flatMap((c) => c.path.slice(1).map(([x, y]) => `${x},${y}`)));
  const blocked = (x: number, y: number): boolean => !FLOORS.includes(rows[y]?.[x] ?? 'W') || taken.has(`${x},${y}`);
  const out: string[] = [];
  for (const o of src.objects ?? []) {
    const kind = kindOf(o);
    if (!kind || !(INTERACTIVE.test(kind) || KIND.has(kind))) continue;
    const cells = (o.parts ?? []).flatMap((r, j) => r.flatMap((p, i) => (p ? [[o.x + i, o.y + j] as const] : [])));
    const mine = new Set(cells.map(([x, y]) => `${x},${y}`));
    const beside = cells.flatMap(([x, y]) => [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as const).filter(([x, y]) => !mine.has(`${x},${y}`));
    if (cells.every(([x, y]) => rails.has(`${x},${y}`) && taken.has(`${x},${y}`))) continue;   // M5's ride-only cells
    if (cells.some(([x, y]) => own.has(`${x},${y}`)) || beside.some(([x, y]) => own.has(`${x},${y}`) && blocked(x, y))) continue;
    out.push(`${kind} at (${o.x}, ${o.y})`);
  }
  return out;
}

const sheetKinds = (): string[] => {
  const cs1 = Object.keys(JSON.parse(readFileSync('assets-src/gen/approved/town/cs1_sites.json', 'utf-8')).pieces as object);
  const cs2 = Object.keys(JSON.parse(readFileSync('assets-src/gen/approved/town/cs2_sites.json', 'utf-8')).pieces as object);
  const ar = Object.keys(JSON.parse(readFileSync('assets-src/gen/approved/dungeon/props_ar.json', 'utf-8')).props as object);
  const ice = Object.keys(JSON.parse(readFileSync('assets-src/gen/approved/town/ice_props.json', 'utf-8')).pieces as object);
  const cla = ['keep', 'marsh', 'dwell'].flatMap((k) =>   // classic pass A (CS-L220..239)
    Object.keys(JSON.parse(readFileSync(`assets-src/gen/approved/town/${k}_props.json`, 'utf-8')).pieces as object).map((p) => `${k}_${p}`));
  return [...cs1.map((p) => `cs1_${p}`), ...cs2.map((p) => `cs2_${p}`), ...ar.map((p) => `ar_${p}`), ...ice.map((p) => `ice_${p}`), ...cla];
};

describe('L1: every interactive prop answers', () => {
  it('every interactive kind of the site kits and the site maps has a default line', () => {
    const placed = [...BUILT_MAP_IDS].flatMap((id) => {
      const s = sourceRaw(id) as unknown as Src;
      return [...(s.objects ?? []), ...(s.patches ?? []).flatMap((p) => p.objects ?? [])].map(kindOf).filter((k): k is string => !!k);
    });
    expect(unlisted([...sheetKinds(), ...placed])).toEqual([]);
    for (const [k, r] of Object.entries(TABLE)) expect(r.text.length, k).toBeGreaterThanOrEqual(1);
  });

  for (const id of [...BUILT_MAP_IDS].sort()) {     // the sites' and the converted classic dungeons' (CS-L196)
    it(`${id}: no interactive prop is silent`, () => {
      expect(silent(sourceRaw(id) as unknown as Src, compiled(id).inspect ?? [])).toEqual([]);
    });
  }

  it('RED: a barrel with no line is silent; a kind missing from the table is caught', () => {
    const src: Src = { ground: '-----\n-----\n', objects: [{ x: 1, y: 0, parts: [['ar_barrels_0_0']] }, { x: 3, y: 0, parts: [['ar_skull_0_0']] }] };
    expect(silent(src, [])).toEqual(['ar_barrels at (1, 0)']);
    expect(silent(src, [{ x: 1, y: 0 }])).toEqual([]);
    expect(silent(src, [{ x: 2, y: 0 }])).toEqual(['ar_barrels at (1, 0)']);        // a hint on the floor beside it is not its line
    expect(unlisted(['ar_barrels', 'ar_skull', 'cs9_ladder_lever', 'ar_wine_crate'])).toEqual(['ar_wine_crate', 'cs9_ladder_lever']);
  });
});
