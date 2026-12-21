/**
 * Pass TD (docs/TECH_DEBT_PLAN.md W0; docs/agents/architecture.md): the structure of `src/` that nothing else guards.
 * No new runtime import cycle, no new import against the direction rules, no Node or verifier code in the game.
 * The allowlists (architectureAllow.ts) are the state measured when the pass began; they only shrink: an entry that
 * no longer matches anything fails here, so a fixed leak cannot come back unnoticed.
 */
import { describe, it, expect } from 'vitest';
import { importCycles, runtimeEdges, runtimeSpecifiers, type ImportEdge } from '../helpers/importGraph.js';
import { brokenRule, KNOWN_CYCLES, KNOWN_LEAKS } from './architectureAllow.js';

describe('the import scanner', () => {
  it.each([
    ["import { a } from './a.js';", ['./a.js']],
    ["import type { A } from './a.js';", []],
    ["import { type A, type B } from './a.js';", []],
    ["import { type A, b } from './a.js';", ['./a.js']],
    ["import X, { type A } from './a.js';", ['./a.js']],
    ["import * as ns from './a.js';", ['./a.js']],
    ["import {\n  a,\n  type B,\n} from './a.js';", ['./a.js']],
    ["import {\n  type A,\n  type B,\n} from './a.js';", []],
    ["export { a } from './a.js';", ['./a.js']],
    ["export * from './a.js';", ['./a.js']],
    ["export type { A } from './a.js';", []],
    ["import './a.js';", ['./a.js']],
    ["const m = await import('./a.js');", []],
    ["let t: import('./a.js').A;", []],
    ["// import { a } from './a.js';", []],
    ["/* import { a } from './a.js'; */", []],
    ["import { a } from './a.js';\nimport type { B } from './b.js';\nimport { c } from 'pixi.js';", ['./a.js', 'pixi.js']],
  ] as [string, string[]][])('%j imports %j at run time', (source, expected) => {
    expect(runtimeSpecifiers(source)).toEqual(expected);
  });

  it('finds the components of a graph, not only the pairs', () => {
    const edge = (from: string, to: string): ImportEdge => ({ from, to });
    expect(importCycles([edge('a', 'b'), edge('b', 'c'), edge('c', 'a'), edge('c', 'd'), edge('e', 'f'), edge('f', 'e')]))
      .toEqual([['a', 'b', 'c'], ['e', 'f']]);
  });
});

describe('the structure of src/', () => {
  const edges = runtimeEdges('src');

  it('has no runtime import cycle but the known ones, and every known one is still there', () => {
    expect(importCycles(edges)).toEqual(KNOWN_CYCLES.map((c) => [...c].sort()).sort((a, b) => a[0].localeCompare(b[0])));
  });

  const leaks = edges.filter((e) => brokenRule(e) !== null);
  const allowed = (e: ImportEdge): boolean => KNOWN_LEAKS.has(`${e.from} -> ${e.to}`) || KNOWN_LEAKS.has(`${e.from} -> *`);

  it('has no import against the direction rules but the known leaks', () => {
    const fresh = leaks.filter((e) => !allowed(e)).map((e) => `${e.from} -> ${e.to}   (rule ${brokenRule(e)})`);
    expect(fresh).toEqual([]);
  });

  it('every known leak is still there (remove the entry when one is fixed)', () => {
    const live = new Set(leaks.flatMap((e) => [`${e.from} -> ${e.to}`, `${e.from} -> *`]));
    expect([...KNOWN_LEAKS.keys()].filter((key) => !live.has(key))).toEqual([]);
  });
});
