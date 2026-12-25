/**
 * The closeout of the old scratch folder (AGENTS.md "Where things live"): every output path goes through one
 * variable, TF_WIP_DIR (scripts/verify.sh; assets-src/gen/wip.py for the Python tools), and no code names the old
 * folder any more. The tools repo's nightly refuses a scripts/verify.sh that does not read TF_WIP_DIR.
 *
 * What may still name the old folder: recorded provenance data (the json and yaml of assets-src/gen, not read here)
 * and the provenance literals of the finished passes' cutters, which `--add` writes into a recipe that is already
 * tracked (changing them would change that recipe on a re-add).
 */
import { describe, it, expect } from 'vitest';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

/** The old scratch folder's name, built so that this file does not name it. */
const OLD = ['temp', `${'f'.repeat(2)}-game`].join('/');
const CODE = /\.(py|sh|ts|mjs)$/;
/** Skipped at any depth: byte code and packages. */
const SKIP = new Set(['__pycache__', 'node_modules']);
/** Skipped by path only: the render cache and the generators' scratch output (no code of the project). */
const SKIP_PATHS = new Set(['assets-src/gen/cache', 'assets-src/gen/out']);

function walk(dir: string): string[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).sort().flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return SKIP.has(name) || SKIP_PATHS.has(path) ? [] : walk(path);
    return CODE.test(name) ? [path] : [];
  });
}

/** A cutter's provenance literal: the `tool` / `pack` of the recipe it writes, or the recipe's header comment. */
const PROVENANCE = /"tool": "ChatGPT \(the user's renders, via |"pack": "~|^\s+"# pipeline \(~/;
const CUTTER = /^assets-src\/gen\/\w+_(art_cut|depth_art)\.py$/;

describe('the work folder (TF_WIP_DIR)', () => {
  const verify = readFileSync('scripts/verify.sh', 'utf-8');

  it('scripts/verify.sh writes under $TF_WIP_DIR/verify, default $HOME/personal/terminal-fantasy-wip', () => {
    expect(verify).toContain('export TF_WIP_DIR="${TF_WIP_DIR:-$HOME/personal/terminal-fantasy-wip}"');
    expect(verify).toContain('root="$TF_WIP_DIR/verify"');
    expect(verify).toContain('"$root/latest.txt"');
    expect(verify).toContain('"$root/last-green"');
    // a root that is not absolute (a relative path, a literal ~) is refused before anything is created
    const guard = verify.indexOf('verify: TF_WIP_DIR must be an absolute path');
    expect(guard).toBeGreaterThan(verify.indexOf('export TF_WIP_DIR='));
    expect(guard).toBeLessThan(verify.indexOf('mkdir -p'));
  });

  it('the nightly scheduler is the tools repo\'s: no nightly script here', () => {
    expect(readdirSync('scripts').filter((n) => n.startsWith('nightly'))).toEqual([]);
  });

  it('the Python tools resolve it in one helper', () => {
    const wip = readFileSync('assets-src/gen/wip.py', 'utf-8');
    expect(wip).toContain('os.environ.get(ENV)');
    expect(wip).toContain('ENV = "TF_WIP_DIR"');
    const direct = walk('assets-src').filter((f) => f !== 'assets-src/gen/wip.py'
      && /Path\.home\(\)\s*\/\s*["']temp/.test(readFileSync(f, 'utf-8')));
    expect(direct).toEqual([]);
  });

  it('no code names the old scratch folder (the cutters\' provenance literals apart)', () => {
    const hits: string[] = [];
    for (const f of ['assets-src', 'scripts', 'src', 'tests'].flatMap(walk)) {
      readFileSync(f, 'utf-8').split('\n').forEach((line, i) => {
        if (line.includes(OLD) && !(CUTTER.test(f) && PROVENANCE.test(line))) hits.push(`${f}:${i + 1}`);
      });
    }
    expect(hits).toEqual([]);
  });
});
