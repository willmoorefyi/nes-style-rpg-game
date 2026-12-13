/**
 * TS2-1 (docs/TEST_SPEED_PLAN_2.md): the tests' yaml parse cache gives exactly the real parse: every data file and
 * map source and compiled map, a fresh object per call, the real warnings and errors, and a corrupt entry re-parsed.
 */
import { createRequire } from 'node:module';
import { mkdtempSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { describe, expect, it, vi } from 'vitest';
import { parse } from 'yaml';
import { cachedParse, forgetMemo, yamlCacheStats } from '../helpers/yamlParseCache.js';

const real = createRequire(import.meta.url)('yaml') as typeof import('yaml');
const files = ['assets/data', 'assets/maps/ai', 'assets-src/maps']
  .flatMap((d) => readdirSync(d).filter((f) => f.endsWith('.yaml')).map((f) => join(d, f)));

describe('TS2-1: the yaml parse cache', () => {
  it('the bare `yaml` import of a test is the cached parse (vite.config.ts test.alias)', () => {
    const before = yamlCacheStats.hits + yamlCacheStats.misses;
    parse('a: 1');
    expect(yamlCacheStats.hits + yamlCacheStats.misses).toBe(before + 1);
  });

  it(`every one of the ${files.length} repository yaml files parses equal to the real parse, twice (miss, then hit)`, () => {
    const dir = mkdtempSync(join(tmpdir(), 'yamlcache-'));
    for (const f of files) {
      const text = readFileSync(f, 'utf-8');
      const want = real.parse(text);
      expect(cachedParse(text, dir), f).toStrictEqual(want);
      expect(cachedParse(text, dir), `${f} (hit)`).toStrictEqual(want);
    }
  });

  it('each call returns a fresh object, and shared anchors stay shared', () => {
    const dir = mkdtempSync(join(tmpdir(), 'yamlcache-'));
    const text = 'a: &x {k: [1, 2]}\nb: *x\n';
    const one = cachedParse(text, dir) as { a: object; b: object };
    const two = cachedParse(text, dir) as { a: object; b: object };
    expect(one).not.toBe(two);
    expect(one.a).toBe(one.b);
    expect(two.a).toBe(two.b);
    expect(two).toStrictEqual(real.parse(text));
  });

  it('a text with an error throws the real error; one with a warning warns as the real parse does', () => {
    const dir = mkdtempSync(join(tmpdir(), 'yamlcache-'));
    expect(() => cachedParse('a: 1\na: 2\n', dir)).toThrow(/Map keys must be unique/);
    expect(() => cachedParse('a: [1\n', dir)).toThrow();
    const warn = vi.spyOn(process, 'emitWarning').mockImplementation(() => undefined);
    const text = '%FOO bar\n---\na: 1\n';
    expect(cachedParse(text, dir)).toStrictEqual({ a: 1 });
    expect(warn).toHaveBeenCalled();
    warn.mockRestore();
    expect(readdirSync(dir).length, 'nothing stored for the error and warning texts').toBe(0);
  });

  it('a corrupt entry is re-parsed (with a console error) and replaced', () => {
    const dir = mkdtempSync(join(tmpdir(), 'yamlcache-'));
    const text = 'x: [1, 2, 3]\n';
    cachedParse(text, dir);
    const sub = readdirSync(dir)[0];
    const entry = join(dir, sub, readdirSync(join(dir, sub))[0]);
    writeFileSync(entry, 'not a v8 value');
    forgetMemo();
    const err = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    expect(cachedParse(text, dir)).toStrictEqual({ x: [1, 2, 3] });
    expect(err).toHaveBeenCalled();
    err.mockRestore();
    expect(cachedParse(text, dir)).toStrictEqual({ x: [1, 2, 3] });
  });
});
