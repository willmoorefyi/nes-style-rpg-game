/**
 * The rebuild cache (CS-L374, AGENTS.md "Test tiers"): a Python `--check` rebuild (a cutter re-cutting a committed
 * sheet from its tracked renders and comparing byte for byte) is skipped when nothing it reads has changed since it
 * last passed. Modelled on the mutation cache (src/progression/questMutateCache.ts): entries live in the git common
 * dir (`<common>/ff-cache/rebuild/<cmd>.json`, shared by every worktree, untracked).
 *
 * - A miss runs the check through `tests/helpers/rebuild_trace.py`, which records every file the check opened for
 *   reading and every directory it listed (an audit hook: the script, every repo-local module it imported, the
 *   recipe, the renders, the pack json and layout, the committed png and json it compares against), and the runtime
 *   (Python, Pillow, numpy, PyYAML). Only when the check exits 0 and its output passes `ok` is the entry stored:
 *   the key is a sha256 over the command, every recorded file's contents, every recorded directory's listing, the
 *   runtime, the tracer's own source and REBUILD_CACHE_VERSION.
 * - A lookup recomputes that key from the entry's recorded files as they are now; equal is a hit (no Python run but
 *   the one memoised version probe), anything else a miss. So an edited render, recipe, cutter, shared module or
 *   committed sheet, a new file in a listed directory or a new Pillow always runs the check live.
 * - REBUILD_CACHE=off always runs live and stores nothing; `refresh` runs live and overwrites. `test:full` sets off,
 *   so the integrator's run never takes a hit. REBUILD_CACHE_STORE overrides the store (vitest only).
 */
import { execFile, execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { isAbsolute, join, relative, resolve } from 'node:path';
import { promisify } from 'node:util';

/** Bump to drop every stored entry. */
export const REBUILD_CACHE_VERSION = 'rebuild-1';
export const TRACER = 'tests/helpers/rebuild_trace.py';
export type RebuildMode = 'use' | 'off' | 'refresh';

export interface RebuildOptions {
  /** The check's success test on its stdout (default: it contains `OK`); an entry is stored only when it passes. */
  ok?: (stdout: string) => boolean;
  /** Roots the tracer records files under (default the cwd and the home directory). */
  roots?: string[];
  /** The store (default `<git common dir>/ff-cache/rebuild`; REBUILD_CACHE_STORE under vitest). */
  store?: string;
  /** Default REBUILD_CACHE, else `use`. */
  mode?: RebuildMode;
  log?: (line: string) => void;
}

export interface RebuildResult {
  stdout: string;
  hit: boolean;
  /** The entry's key (sha256 hex); its first 12 chars are logged. */
  key: string;
}

interface Manifest {
  files: string[];
  dirs: string[];
  runtime: Record<string, string | null>;
}

interface Entry extends Manifest {
  version: string;
  cmd: string[];
  key: string;
  stdout: string;
  at: string;
}

export function rebuildMode(): RebuildMode {
  const v = process.env.REBUILD_CACHE ?? 'use';
  if (v === 'use' || v === 'off' || v === 'refresh') return v;
  throw new Error(`REBUILD_CACHE=${v}: use, off or refresh`);
}

export function rebuildStore(): string {
  const over = process.env.REBUILD_CACHE_STORE;
  if (over) {
    if (!process.env.VITEST) throw new Error('REBUILD_CACHE_STORE is test-only');
    return resolve(over);
  }
  const common = execFileSync('git', ['rev-parse', '--git-common-dir'], { encoding: 'utf-8' }).trim();
  return resolve(common, 'ff-cache', 'rebuild');
}

let runtimeMemo: Record<string, string | null> | null = null;
/** The Python runtime the key holds (one probe per process). */
export function pythonRuntime(): Record<string, string | null> {
  if (!runtimeMemo) {
    const code = 'import json, sys\nout = {"python": sys.version.split()[0]}\n'
      + 'for n, m in (("pillow", "PIL"), ("numpy", "numpy"), ("pyyaml", "yaml")):\n'
      + '    try:\n        out[n] = getattr(__import__(m), "__version__", None)\n'
      + '    except ImportError:\n        out[n] = None\nprint(json.dumps(out))';
    runtimeMemo = JSON.parse(execFileSync('python3', ['-I', '-c', code], { encoding: 'utf-8' })) as Record<string, string | null>;
  }
  return runtimeMemo;
}

/** A recorded path as stored: repo-relative under the cwd (so worktrees share entries), else absolute. */
function storedPath(abs: string): string {
  const rel = relative(process.cwd(), abs);
  return rel && !rel.startsWith('..') && !isAbsolute(rel) ? rel : abs;
}

/** Names a listing leaves out: Python's bytecode cache and Finder's metadata come and go per checkout. */
const LISTING_NOISE = new Set(['__pycache__', '.DS_Store']);

const sha = (b: string | Buffer): string => createHash('sha256').update(b).digest('hex');

/** The key over the command, the recorded files and directories as they are now, the runtime and the salt. */
export function rebuildKey(cmd: string[], m: Manifest): string {
  const h = createHash('sha256');
  h.update(JSON.stringify({ version: REBUILD_CACHE_VERSION, cmd, runtime: m.runtime }));
  const tracer = resolve(TRACER);
  h.update(`\0tracer\0${existsSync(tracer) ? sha(readFileSync(tracer)) : 'missing'}`);
  for (const f of [...m.files].sort()) {
    const p = resolve(f);
    h.update(`\0f\0${f}\0${existsSync(p) ? sha(readFileSync(p)) : 'missing'}`);
  }
  for (const d of [...m.dirs].sort()) {
    const p = resolve(d);
    let names = 'missing';
    try {
      names = readdirSync(p).filter((n) => !LISTING_NOISE.has(n)).sort().join('\n');
    } catch (err) {
      if (existsSync(p)) throw err;
    }
    h.update(`\0d\0${d}\0${names}`);
  }
  return h.digest('hex');
}

function entryPath(store: string, cmd: string[]): string {
  return join(store, `${sha(JSON.stringify(cmd)).slice(0, 24)}.json`);
}

function lookup(path: string, cmd: string[], log: (l: string) => void): Entry | null {
  if (!existsSync(path)) return null;
  try {
    const e = JSON.parse(readFileSync(path, 'utf-8')) as Entry;
    if (e.version !== REBUILD_CACHE_VERSION || JSON.stringify(e.cmd) !== JSON.stringify(cmd)) return null;
    const now = rebuildKey(cmd, { files: e.files, dirs: e.dirs, runtime: pythonRuntime() });
    return now === e.key ? e : null;
  } catch (err) {
    log(`rebuild cache: entry ${path} unreadable (${String(err)}), a miss`);
    return null;
  }
}

function store(path: string, cmd: string[], m: Manifest, stdout: string): string {
  const files = m.files.map(storedPath);
  const dirs = m.dirs.map(storedPath);
  const key = rebuildKey(cmd, { files, dirs, runtime: m.runtime });
  const e: Entry = { version: REBUILD_CACHE_VERSION, cmd, key, files, dirs, runtime: m.runtime, stdout, at: new Date().toISOString() };
  mkdirSync(join(path, '..'), { recursive: true });
  const tmp = `${path}.${process.pid}.tmp`;
  writeFileSync(tmp, JSON.stringify(e));
  renameSync(tmp, path);
  return key;
}

interface Plan {
  cmd: string[];
  mode: RebuildMode;
  path: string;
  ok: (s: string) => boolean;
  log: (l: string) => void;
  env: NodeJS.ProcessEnv;
  manifest: string;
  dir: string;
  label: string;
}

function plan(script: string, args: string[], o: RebuildOptions): Plan {
  const cmd = [script, ...args];
  const dir = mkdtempSync(join(tmpdir(), 'rebuild-'));
  const env = { ...process.env };
  if (o.roots) env.REBUILD_TRACE_ROOTS = o.roots.map((r) => resolve(r)).join(process.platform === 'win32' ? ';' : ':');
  return { cmd, mode: o.mode ?? rebuildMode(), path: entryPath(o.store ?? rebuildStore(), cmd),
    ok: o.ok ?? ((s) => s.includes('OK')), log: o.log ?? ((l) => console.log(l)), env,
    manifest: join(dir, 'manifest.json'), dir, label: cmd.join(' ') };
}

function hitOf(p: Plan): RebuildResult | null {
  if (p.mode !== 'use') return null;
  const e = lookup(p.path, p.cmd, p.log);
  if (!e) return null;
  p.log(`rebuild cache hit ${e.key.slice(0, 12)} (${p.label})`);
  return { stdout: e.stdout, hit: true, key: e.key };
}

function finish(p: Plan, stdout: string): RebuildResult {
  try {
    const m = JSON.parse(readFileSync(p.manifest, 'utf-8')) as Manifest;
    if (p.mode === 'off' || !p.ok(stdout)) {
      p.log(`rebuild cache ${p.mode === 'off' ? 'off' : 'not stored (check not OK)'} (${p.label})`);
      return { stdout, hit: false, key: '' };
    }
    const key = store(p.path, p.cmd, m, stdout);
    p.log(`rebuild cache MISS ${key.slice(0, 12)}, stored (${p.label})`);
    return { stdout, hit: false, key };
  } finally {
    rmSync(p.dir, { recursive: true, force: true });
  }
}

const tracerArgs = (p: Plan): string[] => ['-I', resolve(TRACER), p.manifest, ...p.cmd];

/** Runs `python3 -I <script> <args>` unless a stored pass covers it; throws as execFileSync does on a failure. */
export function rebuildCheck(script: string, args: string[], o: RebuildOptions = {}): RebuildResult {
  const p = plan(script, args, o);
  const hit = hitOf(p);
  if (hit) {
    rmSync(p.dir, { recursive: true, force: true });
    return hit;
  }
  let stdout: string;
  try {
    stdout = execFileSync('python3', tracerArgs(p), { encoding: 'utf-8', env: p.env, maxBuffer: 1 << 26 });
  } catch (err) {
    rmSync(p.dir, { recursive: true, force: true });
    throw err;
  }
  return finish(p, stdout);
}

const execFileAsync = promisify(execFile);

/** The async twin (checks run in parallel, e.g. siteTexturesClassic's twelve packs). */
export async function rebuildCheckAsync(script: string, args: string[], o: RebuildOptions = {}): Promise<RebuildResult> {
  const p = plan(script, args, o);
  const hit = hitOf(p);
  if (hit) {
    rmSync(p.dir, { recursive: true, force: true });
    return hit;
  }
  let stdout: string;
  try {
    ({ stdout } = await execFileAsync('python3', tracerArgs(p), { encoding: 'utf-8', env: p.env, maxBuffer: 1 << 26 }));
  } catch (err) {
    rmSync(p.dir, { recursive: true, force: true });
    throw err;
  }
  return finish(p, stdout);
}
