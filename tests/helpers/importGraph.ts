/**
 * The runtime import graph of `src/` (pass TD, docs/TECH_DEBT_PLAN.md W0), for tests/data/architecture.test.ts.
 *
 * A runtime edge is an `import` or `export ... from` statement (one line or several), or a side-effect import, that
 * the compiler keeps: not `import type` / `export type`, and not a brace list whose every name is a `type` specifier
 * (`import X, { type Y }` is a runtime edge, for X). `import()` expressions are not edges: the lazy scenes of
 * main.ts and the inline type queries.
 */
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, normalize } from 'node:path';

export interface ImportEdge { from: string; to: string }

const FROM = /(?:^|\n)[ \t]*(?:import|export)\s+(type\s+)?([\w*\s{},$]*?)\s*from\s*['"]([^'"]+)['"]/g;
const SIDE_EFFECT = /(?:^|\n)[ \t]*import\s*['"]([^'"]+)['"]/g;

/** The module specifiers a source text imports at run time, in order of appearance (the statement kinds first). */
export function runtimeSpecifiers(source: string): string[] {
  const text = source.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^[ \t]*\/\/.*$/gm, '');
  const found: string[] = [];
  for (const m of text.matchAll(FROM)) {
    if (m[1]) continue;
    const names = m[2].trim();
    if (names.startsWith('{') && names.endsWith('}')) {
      const parts = names.slice(1, -1).split(',').map((p) => p.trim()).filter(Boolean);
      if (parts.length > 0 && parts.every((p) => /^type\s/.test(p))) continue;
    }
    found.push(m[3]);
  }
  for (const m of text.matchAll(SIDE_EFFECT)) found.push(m[1]);
  return found;
}

/** Every `.ts` file under `dir` (paths with `/`, sorted), without tests. */
export function sourceFiles(dir: string): string[] {
  return readdirSync(dir).sort().flatMap((name) => {
    const path = `${dir}/${name}`;
    if (statSync(path).isDirectory()) return name === '__tests__' ? [] : sourceFiles(path);
    return name.endsWith('.ts') && !name.endsWith('.test.ts') && !name.endsWith('.d.ts') ? [path] : [];
  });
}

/** A relative specifier's file (`./x.js` is `x.ts`, a directory is its `index.ts`); null when there is none. */
function resolveSpecifier(from: string, spec: string): string | null {
  const base = normalize(join(dirname(from), spec)).split('\\').join('/');
  const candidates = [base.replace(/\.js$/, '.ts'), `${base}.ts`, `${base}/index.ts`];
  return candidates.find((c) => existsSync(c) && statSync(c).isFile()) ?? null;
}

/**
 * The runtime edges of the files under `root`: `to` is a file path for a relative import and the bare specifier
 * (`pixi.js`, `node:fs`) for a package. A relative import that resolves to no file throws.
 */
export function runtimeEdges(root: string): ImportEdge[] {
  const edges: ImportEdge[] = [];
  for (const from of sourceFiles(root)) {
    for (const spec of runtimeSpecifiers(readFileSync(from, 'utf-8'))) {
      if (!spec.startsWith('.')) { edges.push({ from, to: spec }); continue; }
      const to = resolveSpecifier(from, spec);
      if (!to) throw new Error(`${from}: import '${spec}' resolves to no file`);
      edges.push({ from, to });
    }
  }
  return edges;
}

/** The strongly connected components of two or more files (Tarjan), each sorted, the list sorted by first member. */
export function importCycles(edges: ImportEdge[]): string[][] {
  const next = new Map<string, string[]>();
  for (const { from, to } of edges) {
    if (!next.has(from)) next.set(from, []);
    next.get(from)?.push(to);
  }
  const index = new Map<string, number>();
  const low = new Map<string, number>();
  const onStack = new Set<string>();
  const stack: string[] = [];
  const out: string[][] = [];
  let counter = 0;
  const visit = (node: string): void => {
    index.set(node, counter); low.set(node, counter); counter++;
    stack.push(node); onStack.add(node);
    for (const to of next.get(node) ?? []) {
      if (!index.has(to)) { visit(to); low.set(node, Math.min(low.get(node) ?? 0, low.get(to) ?? 0)); }
      else if (onStack.has(to)) low.set(node, Math.min(low.get(node) ?? 0, index.get(to) ?? 0));
    }
    if (low.get(node) !== index.get(node)) return;
    const component: string[] = [];
    for (;;) {
      const top = stack.pop();
      if (top === undefined) break;
      onStack.delete(top); component.push(top);
      if (top === node) break;
    }
    if (component.length > 1) out.push(component.sort());
  };
  for (const node of [...next.keys()].sort()) if (!index.has(node)) visit(node);
  return out.sort((a, b) => a[0].localeCompare(b[0]));
}
