/**
 * The site registries, loaded together (classic pass T0, CS-L203; the Python twin is
 * `assets-src/tools/layouts/sites/site_registry.py`): `site_places.json` and `site_props.json` merged with every
 * fragment of `site_places.d/*.json` / `site_props.d/*.json` (the base file first, then the fragments by name), so the
 * tranches of a pass add their place types and prop kinds in files of their own. A name given twice with a different
 * value throws.
 */
import { readdirSync, readFileSync } from 'node:fs';

const DIR = 'assets-src/tools/layouts/sites';

type Doc = Record<string, unknown>;

function files(base: string): string[] {
  let frag: string[] = [];
  try {
    frag = readdirSync(`${DIR}/${base}.d`).filter((f) => f.endsWith('.json')).sort().map((f) => `${DIR}/${base}.d/${f}`);
  } catch {
    frag = [];   // no fragment directory: the base file alone
  }
  return [`${DIR}/${base}.json`, ...frag];
}

/** The merged registry: the base file's other keys as they are, each of `keys` merged over every file. */
export function mergeRegistry(base: string, keys: string[], read: (f: string) => string = (f) => readFileSync(f, 'utf-8'),
  list: (b: string) => string[] = files): Doc {
  const out: Doc = Object.fromEntries(keys.map((k) => [k, {}]));
  for (const f of list(base)) {
    const doc = JSON.parse(read(f)) as Doc;
    for (const k of keys) {
      const into = out[k] as Record<string, unknown>;
      for (const [name, rec] of Object.entries((doc[k] ?? {}) as Record<string, unknown>)) {
        if (name in into && JSON.stringify(into[name]) !== JSON.stringify(rec)) {
          throw new Error(`siteRegistry: ${base} ${k} '${name}' given twice (${f} and an earlier file)`);
        }
        into[name] = rec;
      }
    }
    if (f === `${DIR}/${base}.json`) for (const [k, v] of Object.entries(doc)) if (!keys.includes(k)) out[k] = v;
  }
  return out;
}

/** site_places.json and its fragments: `{ note, common, types }`. */
export function sitePlaces<T = unknown>(): T {
  return mergeRegistry('site_places', ['types']) as T;
}

/** site_props.json and its fragments: `{ note, kinds, poses }`. */
export function siteProps<T = unknown>(): T {
  return mergeRegistry('site_props', ['kinds', 'poses']) as T;
}
