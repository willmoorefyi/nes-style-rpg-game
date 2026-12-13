/**
 * CS-L374: the rebuild cache (tests/helpers/rebuildCache.ts). A passing check is stored under a key over everything
 * it read; the same inputs are a hit that runs no Python; a change to an input file, a module it imports or a
 * directory it lists is a miss; a failing check is never stored; `off` and `refresh` always run.
 */
import { appendFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { rebuildCheck, rebuildCheckAsync, type RebuildOptions } from './rebuildCache.js';

let dir: string;
let lines: string[];
const opts = (o: Partial<RebuildOptions> = {}): RebuildOptions =>
  ({ roots: [dir], store: join(dir, 'store'), mode: 'use', log: (l) => lines.push(l), ...o });
/** The check: imports a local module, reads an input, lists a directory, counts its runs in a file outside the roots. */
function writeCheck(): string {
  mkdirSync(join(dir, 'pkg', 'renders'), { recursive: true });
  writeFileSync(join(dir, 'pkg', 'shared.py'), 'WORD = "OK"\n');
  writeFileSync(join(dir, 'pkg', 'input.txt'), 'pixels\n');
  writeFileSync(join(dir, 'pkg', 'renders', 'a.png'), 'a');
  const script = join(dir, 'pkg', 'check.py');
  writeFileSync(script, [
    'import os, sys',
    'HERE = os.path.dirname(os.path.abspath(__file__))',
    'sys.path.insert(0, HERE)',
    'import shared',
    'with open(os.path.join(HERE, "input.txt")) as f: data = f.read()',
    'names = sorted(os.listdir(os.path.join(HERE, "renders")))',
    `with open(${JSON.stringify(join(runsDir, 'runs'))}, "a") as f: f.write("x")`,
    'ok = "fail" not in data',
    'print(f"check {len(names)}: {shared.WORD if ok else \'BAD\'}")',
    'sys.exit(0 if ok else 1)',
  ].join('\n'));
  return script;
}
let runsDir: string;
const runs = (): number => (existsSync(join(runsDir, 'runs')) ? readFileSync(join(runsDir, 'runs'), 'utf-8').length : 0);

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), 'rebuild-cache-'));
  runsDir = mkdtempSync(join(tmpdir(), 'rebuild-runs-'));
  lines = [];
});
afterEach(() => {
  rmSync(dir, { recursive: true, force: true });
  rmSync(runsDir, { recursive: true, force: true });
});

describe('rebuildCache', () => {
  it('a miss runs and stores; the same inputs are a hit that skips the command', () => {
    const script = writeCheck();
    const a = rebuildCheck(script, ['--check'], opts());
    expect(a).toMatchObject({ hit: false, stdout: 'check 1: OK\n' });
    expect(runs()).toBe(1);
    const b = rebuildCheck(script, ['--check'], opts());
    expect(b).toMatchObject({ hit: true, stdout: 'check 1: OK\n', key: a.key });
    expect(runs()).toBe(1);
    expect(lines[lines.length - 1]).toBe(`rebuild cache hit ${a.key.slice(0, 12)} (${script} --check)`);
    // other arguments are another entry
    expect(rebuildCheck(script, ['--check', '--x'], opts()).hit).toBe(false);
    expect(runs()).toBe(2);
  });

  it('a changed input file, imported module or listed directory flips the key', () => {
    const script = writeCheck();
    const keys = [rebuildCheck(script, [], opts()).key];
    appendFileSync(join(dir, 'pkg', 'input.txt'), 'more\n');
    keys.push(rebuildCheck(script, [], opts()).key);
    writeFileSync(join(dir, 'pkg', 'shared.py'), 'WORD = "OK"  # edited\n');
    keys.push(rebuildCheck(script, [], opts()).key);
    writeFileSync(join(dir, 'pkg', 'renders', 'b.png'), 'b');
    const last = rebuildCheck(script, [], opts());
    keys.push(last.key);
    expect(last.stdout).toBe('check 2: OK\n');
    expect(new Set(keys).size).toBe(4);
    expect(runs()).toBe(4);
    expect(rebuildCheck(script, [], opts()).hit).toBe(true);
    expect(runs()).toBe(4);
  });

  it('a failing check throws and is never stored; a not-OK output is not stored', () => {
    const script = writeCheck();
    writeFileSync(join(dir, 'pkg', 'input.txt'), 'fail\n');
    expect(() => rebuildCheck(script, [], opts())).toThrow();
    expect(() => rebuildCheck(script, [], opts())).toThrow();
    expect(runs()).toBe(2);
    writeFileSync(join(dir, 'pkg', 'input.txt'), 'pixels\n');
    expect(rebuildCheck(script, [], opts({ ok: (s) => s.includes('NEVER') })).hit).toBe(false);
    expect(rebuildCheck(script, [], opts({ ok: (s) => s.includes('NEVER') })).hit).toBe(false);
    expect(runs()).toBe(4);
  });

  it('off always runs and stores nothing; refresh always runs and overwrites', async () => {
    const script = writeCheck();
    expect(rebuildCheck(script, [], opts({ mode: 'off' })).hit).toBe(false);
    expect(rebuildCheck(script, [], opts()).hit).toBe(false);
    expect(runs()).toBe(2);
    expect(rebuildCheck(script, [], opts({ mode: 'refresh' })).hit).toBe(false);
    expect(rebuildCheck(script, [], opts({ mode: 'off' })).hit).toBe(false);
    expect(runs()).toBe(4);
    expect((await rebuildCheckAsync(script, [], opts())).hit).toBe(true);
    expect(runs()).toBe(4);
  });
});
