/**
 * CS-1L, lesson L4 (docs/CLASSIC_SITES_PLAN.md 18): every flag-driven prop has drawn off and on art. Read from the map
 * sources (`assets-src/maps/<id>.yaml`, where the placed objects live), the flag-driven props are:
 *
 * - a lever (an inspect cell that sets, clears or toggles a flag): the prop drawn on or beside its cell;
 * - a plate (a sequence cell): the prop drawn on it;
 * - a patch prop: a placed object with a drawn cell under a patch (a slab, a false wall, a lamp);
 * - a lamp: the prop at a flame ambient that burns only while its `requiredFlag` is set;
 * - a crack (CS-5, M9): the cracked floor drawn on each crack cell, its on art the split floor a patch on the cell's
 *   display flag draws.
 *
 * Its pair is its off art (the placed object) and its on art (an object a patch on the same flag draws on or next to
 * the prop's cells). A mechanic with no drawn prop, or a prop with no on art, is a missing pair. `pairs` lists them
 * all, for the test and for each wave's art pack brief (`npm run sites:pairs`).
 */

type Cells = Array<readonly [number, number]>;

export interface SourceObject {
  x: number;
  y: number;
  parts?: (string | null)[][];
  name?: string;
}

export interface SourceMap {
  id: string;
  objects?: SourceObject[];
  inspect?: Array<{ x: number; y: number; setFlag?: string; clearFlag?: string; toggleFlag?: string }>;
  sequences?: Array<{ id: string; cells: [number, number][]; flag: string }>;
  patches?: Array<{ id: string; flag: string; cells: [number, number][]; ground?: string; objects?: SourceObject[] }>;
  ambient?: Array<{ kind: string; x: number; y: number; requiredFlag?: string }>;
  cracks?: Array<{ id: string; cells: [number, number][]; flags?: string[]; once?: boolean }>;
  /** CS-6 (M11): a lever setting a timer's start flag is drawn on by the timer's lit flag. */
  timers?: Array<{ startFlag: string; litFlag: string }>;
}

export interface StatePair {
  map: string;
  /** What drives it: lever, plate, patch or lamp. */
  role: 'lever' | 'plate' | 'patch' | 'lamp' | 'crack';
  flag: string;
  at: [number, number];
  /** The off art (the placed object's kind), or null when the mechanic has no drawn prop. */
  off: string | null;
  /** The on art (the patch object's kind), or null when it is missing. */
  on: string | null;
}

/** An object's kind: its first part without the `_<row>_<col>` suffix. */
export function partKind(o: SourceObject): string {
  const first = (o.parts ?? []).flat().find((p): p is string => !!p);
  return first ? first.replace(/(_\d+)+$/, '') : (o.name ?? '?');
}

function drawn(o: SourceObject): Cells {
  return (o.parts ?? []).flatMap((r, j) => r.flatMap((p, i) => (p ? [[o.x + i, o.y + j] as const] : [])));
}

const near = (a: Cells, b: Cells, d: number): boolean =>
  a.some(([x, y]) => b.some(([u, v]) => Math.max(Math.abs(x - u), Math.abs(y - v)) <= d));

/**
 * The on art for a prop at `cells` on `flag`: a patch object on that flag on or beside the cells, or (CS-2 fix2, L22)
 * the passage itself, when a patch on that flag turns the prop's cells to floor (an opened secret door is a carved
 * passage with nothing left in it).
 */
function onArt(src: SourceMap, flag: string, cells: Cells): string | null {
  for (const p of src.patches ?? []) {
    if (p.flag !== flag) continue;
    for (const o of p.objects ?? []) if (near(drawn(o), cells, 1)) return partKind(o);
  }
  for (const p of src.patches ?? []) {
    if (p.flag === flag && '-_+%='.includes(p.ground ?? '') && near(p.cells, cells, 0)) return 'passage';
  }
  return null;
}

/** Every flag-driven prop of one map source, with its pair (missing art as null). */
export function pairs(src: SourceMap): StatePair[] {
  const objs = src.objects ?? [];
  const out: StatePair[] = [];
  const seen = new Set<string>();
  const add = (role: StatePair['role'], flag: string, at: readonly [number, number], o: SourceObject | undefined): void => {
    const key = `${flag}|${o ? `${o.x},${o.y}` : `${at[0]},${at[1]}`}`;
    if (seen.has(key)) return;
    seen.add(key);
    out.push({ map: src.id, role, flag, at: [at[0], at[1]], off: o ? partKind(o) : null, on: o ? onArt(src, flag, drawn(o)) : null });
  };
  for (const c of src.inspect ?? []) {
    const set = c.setFlag ?? c.clearFlag ?? c.toggleFlag;
    if (!set) continue;
    const flag = (src.timers ?? []).find((m) => m.startFlag === set)?.litFlag ?? set;
    const ring: Cells = [[c.x, c.y], [c.x + 1, c.y], [c.x - 1, c.y], [c.x, c.y + 1], [c.x, c.y - 1]];
    add('lever', flag, [c.x, c.y], objs.find((o) => near(drawn(o), [[c.x, c.y]], 0)) ?? objs.find((o) => near(drawn(o), ring, 0)));
  }
  for (const s of src.sequences ?? []) {
    for (const cell of s.cells) add('plate', s.flag, cell, objs.find((o) => near(drawn(o), [cell], 0)));
  }
  for (const p of src.patches ?? []) {
    for (const o of objs) if (near(drawn(o), p.cells, 0)) add('patch', p.flag, [o.x, o.y], o);
  }
  for (const k of src.cracks ?? []) {                       // CS-5: every crack cell shows its mark
    if (k.once) continue;                                   // CS-L181: a floor that gives way has no mark; its hole is a patch
    k.cells.forEach((cell, i) => add('crack', k.flags?.[i] ?? `${k.id}?`, cell, k.flags?.[i] ? objs.find((o) => near(drawn(o), [cell], 0)) : undefined));
  }
  for (const a of src.ambient ?? []) {
    if (!a.requiredFlag) continue;
    add('lamp', a.requiredFlag, [a.x, a.y], objs.find((o) => near(drawn(o), [[a.x, a.y]], 0)));
  }
  return out;
}

/** The pairs with art missing. */
export function missing(ps: readonly StatePair[]): StatePair[] {
  return ps.filter((p) => p.off === null || p.on === null);
}

/** The brief's table (markdown): one row per pair. */
export function pairTable(rows: ReadonlyArray<StatePair & { site: string }>): string {
  const head = '| Site | Map | Role | Flag | Cell | Off art | On art |\n|------|-----|------|------|------|---------|--------|';
  const line = (p: StatePair & { site: string }): string =>
    `| ${p.site} | ${p.map} | ${p.role} | ${p.flag} | (${p.at[0]}, ${p.at[1]}) | ${p.off ?? '**MISSING**'} | ${p.on ?? '**MISSING**'} |`;
  return [head, ...rows.map(line)].join('\n');
}
