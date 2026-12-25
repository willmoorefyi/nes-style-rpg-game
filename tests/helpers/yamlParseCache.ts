/**
 * TS2-1 (docs/TEST_SPEED_PLAN_2.md): the tests' `yaml`. vite.config.ts `test.alias` maps the bare `yaml` import here
 * for the test files and the game code they load (the quest CLI, the mutation pool's workers, the dev server and the
 * build use the real package). `parse(text)` is the real `parse`, memoised on disk by the text itself: the key is the
 * sha256 of KEY_SALT (this format, the installed yaml, V8's serializer) and the text; the value is the parsed result
 * through `v8.serialize` (which keeps undefined, NaN, shared anchors and key order). A text with any parse warning or
 * error, and a call with a reviver or options, always goes to the real `parse`, so warnings and throws are the real
 * ones. Every call returns a fresh object (no sharing between callers, as with the real parse).
 * Store: `TF_YAML_CACHE_DIR` (set by vite.config.ts to `<git common dir>/ff-cache/yaml-parse`, shared by every
 * worktree; an entry is a pure function of its key, so any worktree may write it); `TF_YAML_CACHE=off` turns it off.
 */
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deserialize, serialize } from 'node:v8';

type Yaml = typeof import('yaml');
const req = createRequire(import.meta.url);
const real = req('yaml') as Yaml;

/** Bump when the stored format or the meaning of an entry changes. */
export const CACHE_VERSION = 'ts2-1';
const KEY_SALT = `${CACHE_VERSION}|yaml ${(req('yaml/package.json') as { version: string }).version}|v8 ${process.versions.v8}`;

/** This test file's counters (tests/helpers/yamlParseCache.test.ts reads them). */
export const yamlCacheStats = { hits: 0, misses: 0, uncached: 0 };

/** This process's entries (key -> serialized value; the same text parsed again in one test file skips the disk). */
const memo = new Map<string, Buffer>();
let memoBytes = 0;
const MEMO_MAX_BYTES = 256 * 1024 * 1024;

function remember(key: string, buf: Buffer): void {
  if (memoBytes + buf.length > MEMO_MAX_BYTES) return;
  memo.set(key, buf);
  memoBytes += buf.length;
}

/** Drop this process's entries (the corrupt-entry test). */
export function forgetMemo(): void {
  memo.clear();
  memoBytes = 0;
}

const DEFAULT_DIR = process.env.TF_YAML_CACHE === 'off' ? '' : (process.env.TF_YAML_CACHE_DIR ?? '');

/** The real parse with the store `dir` in front of it ('' : no store). */
export function cachedParse(src: string, dir: string): unknown {
  if (!dir || typeof src !== 'string') {
    yamlCacheStats.uncached++;
    return real.parse(src);
  }
  const key = createHash('sha256').update(KEY_SALT).update('\0').update(src).digest('hex');
  const sub = join(dir, key.slice(0, 2));
  const path = join(sub, `${key}.v8`);
  let buf: Buffer | null = memo.get(key) ?? null;
  if (!buf) {
    try {
      buf = readFileSync(path);
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code !== 'ENOENT') console.error(`yamlParseCache: cannot read ${path}:`, err);
    }
  }
  if (buf) {
    try {
      const value: unknown = deserialize(buf);
      yamlCacheStats.hits++;
      if (!memo.has(key)) remember(key, buf);
      return value;
    } catch (err) {
      memo.delete(key);
      console.error(`yamlParseCache: corrupt entry ${path}, parsing again:`, err);
    }
  }
  yamlCacheStats.misses++;
  const doc = real.parseDocument(src);
  if (doc.errors.length || doc.warnings.length) return real.parse(src);   // the real path: its warnings, its throw
  const value: unknown = doc.toJS();
  try {
    const out = serialize(value);
    remember(key, out);
    mkdirSync(sub, { recursive: true });
    const tmp = `${path}.${process.pid}.${Math.random().toString(36).slice(2)}.tmp`;
    writeFileSync(tmp, out);
    renameSync(tmp, path);                                                 // atomic: a reader sees all or nothing
  } catch (err) {
    console.error(`yamlParseCache: cannot store ${path}:`, err);
  }
  return value;
}

/** The cached `parse` (the real one for a reviver or options). */
export function parse(src: string, ...rest: unknown[]): unknown {
  if (rest.length) {
    yamlCacheStats.uncached++;
    return (real.parse as (...a: unknown[]) => unknown)(src, ...rest);
  }
  return cachedParse(src, DEFAULT_DIR);
}

export const {
  Alias, CST, Composer, Document, Lexer, LineCounter, Pair, Parser, Scalar, Schema, YAMLError, YAMLMap,
  YAMLParseError, YAMLSeq, YAMLWarning, isAlias, isCollection, isDocument, isMap, isNode, isPair, isScalar, isSeq,
  parseAllDocuments, parseDocument, stringify, visit, visitAsync,
} = real;

export default { ...real, parse };
