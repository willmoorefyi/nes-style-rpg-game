/**
 * The rename guard (pass RN, docs/RENAME_PLAN.md section 6): the game's old name does not come back, and what is
 * left of it only shrinks. The scan (tests/helpers/renameScan.ts) reads every text file and every path name of the
 * checkout; the allowlist (tests/data/renameAllow.ts) holds each path's count as recorded in step 1 of the pass.
 *
 * It fails when a path has more occurrences than its entry or has some and no entry (a new occurrence: use the new
 * wording of the plan's replacement table, section 3), and when an entry is above the path's count or names a path
 * that is gone or clean (a step that cleans lowers the list: `npx vite-node scripts/rename-guard.ts --record`).
 *
 * The patterns are built from parts here and in the scanner, so that these files hold none of them (the scan reads
 * them too, and they are not in the allowlist).
 *
 * Time (measured at step 1, 2026-12-24, 14 cores): the scan of the tree takes 0.6 s (git's list of tracked and
 * untracked-but-not-ignored files, about 5,900 of them text, 59 MB; ignored machine-local files are never read);
 * the file about 0.9 s in the play project. The plan's target is under 3 s.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { describe, it, expect } from 'vitest';
import { RENAME_ALLOW } from './renameAllow.js';
import { compareToAllowlist, lineMatches, nameMatches, scanText, scanTree, REPLACEMENTS } from '../helpers/renameScan.js';

const T = 'F'.repeat(2);
const t = T.toLowerCase();
const WORDS = ['Final', 'Fantasy'];
const FOLDER = `${t}-game`;
const RETIRED = `~/temp/${FOLDER}`;

describe('the rename guard: the tree', () => {
  const started = Date.now();
  const found = scanTree('.');
  const seconds = (Date.now() - started) / 1000;

  it('has no occurrence of the old name beyond the allowlist, and the allowlist is no looser than the tree', () => {
    const problems = compareToAllowlist(found, RENAME_ALLOW);
    expect(problems, `\n${problems.join('\n')}\n`).toEqual([]);
  });

  it('does not allow the guard\'s own files', () => {
    for (const path of ['tests/data/renameGuard.test.ts', 'tests/helpers/renameScan.ts', 'scripts/rename-guard.ts']) {
      expect(RENAME_ALLOW[path], path).toBeUndefined();
    }
  });

  it('scans the tree well inside the per-file budget (0.6 s measured; the bound is a hang guard, not a target)', () => {
    expect(seconds).toBeLessThan(20);
  });
});

describe('the rename guard: the rules', () => {
  const hit = (line: string, path = 'src/a.ts'): boolean => lineMatches(path, line);

  it('rule 1: the words, in any case, with a space, a hyphen, an underscore or nothing between them', () => {
    for (const sep of [' ', '-', '_', '']) {
      expect(hit(`a ${WORDS.join(sep)} homage`)).toBe(true);
      expect(hit(`const ${WORDS.join(sep).toLowerCase()} = 1;`)).toBe(true);
      expect(hit(`'${WORDS.join(sep).toUpperCase()}'`)).toBe(true);
    }
    expect(hit('the final boss, a fantasy')).toBe(false);
  });

  it('rule 2: the token and a number or a roman numeral, also inside identifiers', () => {
    for (const s of [`${T}1's steps`, `${t}1Travel`, `steps_${t}1_base.json`, `NON_${T}1`, `as ${T}6 does`, `${T}IV`,
      `non${T[0]}${t[0]}1Legs`, `${t}1-travel.yaml`, `${t}1Dungeon`]) {
      expect(hit(s), s).toBe(true);
    }
  });

  it('rule 2 does not match colours, hashes or longer words', () => {
    for (const s of [`#${t}1122`, `0x${T}10A0`, `color: #${T}0`, `"sha": "${t}40a6c7799bc422fb"`, `ab${t}12cd9e`,
      `${t}57871132bded99c5ca8533`, 'diff1 = a - b', 'off2 = Stab()', 'BUFF2', `0x${T}12`]) {
      expect(hit(s), s).toBe(false);
    }
  });

  it('rule 3: the token with a known suffix or prefix', () => {
    for (const s of [`an ${T}-style menu`, `as ${T}T has`, `${T}R's floors`, `${T}G_WORLD_LOCK_HELD=1`,
      `${T}_YAML_CACHE_DIR`, `'${t}.settings'`, `localStorage ${t}.debug.sandbox`]) {
      expect(hit(s), s).toBe(true);
    }
    expect(hit('the cliff. then', 'docs/a.md')).toBe(false);
    expect(hit(`np.${t}t.r${t}t(x)`, 'assets-src/audio/synth.py')).toBe(false);
    expect(hit(`by inverse ${T}T`, 'assets-src/audio/synth.py')).toBe(false); // the Fourier transform, audio only
  });

  it('rule 4: the bare token, in prose only (markdown, comment lines), never in a map grid or a string', () => {
    expect(hit(`classic ${T} names`, 'docs/a.md')).toBe(true);
    expect(hit(`// as ${T}'s message speed`)).toBe(true);
    expect(hit(`x = 1  # classic ${T}`, 'assets-src/a.py')).toBe(true);
    expect(hit(`# classic ${T} row`, 'assets/data/a.yaml')).toBe(true);
    expect(hit(`const s = '${T}';`)).toBe(false);
    expect(hit(`  WW--${T}__%%__${T}_WW`, 'assets-src/maps/a.yaml')).toBe(false);
    expect(hit(`  "grid": "${T} 00 ${T}"`, 'assets/a.json')).toBe(false);
  });

  it('rule 5: the folder name and its joined form, but not the retired scratch path (ruling 5A)', () => {
    expect(hit(`~/personal/${FOLDER}/.claude/worktrees`)).toBe(true);
    expect(hit(`/tmp/${FOLDER}-quest-mutate.lock`)).toBe(true);
    expect(hit(`dev.${t}game.nightly`)).toBe(true);
    expect(hit(`"pack": "${RETIRED}/packs/x"`, 'assets-src/gen/a.json')).toBe(false);
    expect(hit(`from ${RETIRED.replace('-', '')}-assets/tiles`, 'docs/a.md')).toBe(false);
    expect(hit(`${RETIRED} is retired; the folder ${FOLDER} is not`, 'docs/a.md')).toBe(true);
  });

  it('path names: a file or a folder name counts as one occurrence', () => {
    expect(nameMatches(`${t}1Chests.test.ts`)).toBe(true);
    expect(nameMatches(`${t}1-facts`)).toBe(true);
    expect(nameMatches(`STEPS_${T}1_PLAN.md`)).toBe(true);
    expect(nameMatches(`9a${t}54239def487c${t}50d16f.png`)).toBe(false);
    expect(nameMatches('diff1.png')).toBe(false);
  });
});

describe('the rename guard: what is scanned', () => {
  it('reads the files git lists (tracked, and untracked but not ignored), never an ignored or a binary one', () => {
    const root = mkdtempSync(`${tmpdir()}/rename-scan-`);
    try {
      const line = `// ${T}1's rule\n`;
      execFileSync('git', ['init', '-q'], { cwd: root });
      for (const dir of ['src', 'local/store', `docs/${t}1-facts`]) mkdirSync(`${root}/${dir}`, { recursive: true });
      writeFileSync(`${root}/.gitignore`, 'local/\n*.db\n.env*\n');
      writeFileSync(`${root}/src/tracked.ts`, line);
      writeFileSync(`${root}/src/untracked.ts`, line);
      writeFileSync(`${root}/docs/${t}1-facts/a.md`, 'clean\n');
      writeFileSync(`${root}/local/store/backup.darc`, line); // an ignored folder
      writeFileSync(`${root}/state.db`, line); // an ignored pattern
      writeFileSync(`${root}/.env.local`, line);
      writeFileSync(`${root}/blob.darc`, Buffer.concat([Buffer.from([1, 0, 2]), Buffer.from(line)])); // not ignored, binary
      execFileSync('git', ['add', 'src/tracked.ts'], { cwd: root });
      expect([...scanTree(root).keys()]).toEqual([`docs/${t}1-facts/`, 'src/tracked.ts', 'src/untracked.ts']);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });
});

describe('the rename guard: the allowlist only shrinks', () => {
  const clean = 'export const a = 1;';
  const dirty = `// ${T}1's rule`;
  const scan = (files: Record<string, string>): Map<string, ReturnType<typeof scanText>> => new Map(
    Object.entries(files).map(([p, text]) => [p, scanText(p, text)] as const).filter(([, hits]) => hits.length > 0),
  );

  it('passes when every path is at its entry', () => {
    expect(compareToAllowlist(scan({ 'src/a.ts': `${dirty}\n${clean}`, 'src/b.ts': clean }), { 'src/a.ts': 1 })).toEqual([]);
  });

  it('a new occurrence in a listed file fails, naming the file, the line and the replacement table', () => {
    const [problem, ...rest] = compareToAllowlist(scan({ 'src/a.ts': `${dirty}\n${clean}\n${dirty} again` }), { 'src/a.ts': 1 });
    expect(rest).toEqual([]);
    expect(problem).toContain('src/a.ts: 2 occurrences of the old name, 1 allowed');
    expect(problem).toContain(`line 3: ${dirty} again`);
    expect(problem).toContain(REPLACEMENTS);
  });

  it('an occurrence in an unlisted file fails, naming the file and the line', () => {
    const [problem] = compareToAllowlist(scan({ 'src/new.ts': `${clean}\n${dirty}` }), {});
    expect(problem).toContain('src/new.ts: 1 occurrence(s)');
    expect(problem).toContain(`line 2: ${dirty}`);
    expect(problem).toContain(REPLACEMENTS);
  });

  it('a count lowered without its entry fails', () => {
    const [problem] = compareToAllowlist(scan({ 'src/a.ts': dirty }), { 'src/a.ts': 2 });
    expect(problem).toContain('src/a.ts: the allowlist says 2, the path now has 1');
  });

  it('an entry for a file that is gone or clean fails', () => {
    const [problem] = compareToAllowlist(scan({ 'src/a.ts': clean }), { 'src/a.ts': 1 });
    expect(problem).toContain('src/a.ts: listed in tests/data/renameAllow.ts, but it is gone or clean');
  });
});
