/**
 * The rename guard (pass RN, docs/RENAME_PLAN.md section 6): the game's old name does not come back. The scan
 * (tests/helpers/renameScan.ts) reads every text file and every path name of the checkout; the exemptions
 * (tests/data/renameAllow.ts) are the few places where the old name stays, each with its reason.
 *
 * It fails on any occurrence outside the exemptions (use the new wording of the plan's replacement table, section 3)
 * and on an exemption that covers nothing any more (remove it: the one marked `until` ends with step 9; step 8 removed the one of the launchd labels).
 * `npx vite-node scripts/rename-guard.ts --list` prints every occurrence with the exemption that covers it.
 *
 * The patterns are built from parts here and in the scanner, so that these files hold none of them (the scan reads
 * them too, and no exemption covers them).
 *
 * Time (measured at step 1, 2026-12-24, 14 cores): the scan of the tree takes 0.6 s (git's list of tracked and
 * untracked-but-not-ignored files, about 5,900 of them text, 59 MB; ignored machine-local files are never read);
 * the file about 0.9 s in the play project. The plan's target is under 3 s.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { describe, it, expect } from 'vitest';
import { RENAME_EXEMPT } from './renameAllow.js';
import { compareToExemptions, exemptionOf, lineMatches, nameMatches, scanText, scanTree, REPLACEMENTS } from '../helpers/renameScan.js';
import type { RenameExemption } from '../helpers/renameScan.js';

const T = 'F'.repeat(2);
const t = T.toLowerCase();
const WORDS = ['Final', 'Fantasy'];
const FOLDER = `${t}-game`;
const RETIRED = `~/temp/${FOLDER}`;

describe('the rename guard: the tree', () => {
  const started = Date.now();
  const found = scanTree('.');
  const seconds = (Date.now() - started) / 1000;

  it('has no occurrence of the old name outside the exemptions, and every exemption still covers something', () => {
    const problems = compareToExemptions(found, RENAME_EXEMPT);
    expect(problems, `\n${problems.join('\n')}\n`).toEqual([]);
  });

  it('the exemptions are the plan\'s end state: each has a reason, and only the one that ends with step 9 is temporary (step 8 removed the one of the launchd labels)', () => {
    expect(RENAME_EXEMPT.map((e) => e.id)).toEqual(
      ['bibliography', 'manifest-header', 'rename-plan', 'retired-scratch-path', 'repo-folder']);
    for (const e of RENAME_EXEMPT) expect(e.reason.length, e.id).toBeGreaterThan(40);
    expect(RENAME_EXEMPT.filter((e) => e.until !== undefined).map((e) => e.id)).toEqual(['repo-folder']);
  });

  it('does not exempt the guard\'s own files', () => {
    for (const path of ['tests/data/renameGuard.test.ts', 'tests/helpers/renameScan.ts', 'scripts/rename-guard.ts']) {
      expect(exemptionOf(path, { line: 1, text: `// ${T}1's rule` }, RENAME_EXEMPT), path).toBeUndefined();
      expect(found.has(path), path).toBe(false);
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

describe('the rename guard: the exemptions', () => {
  const clean = 'export const a = 1;';
  const dirty = `// ${T}1's rule`;
  const label = `dev.${t}game.verify`;
  const scan = (files: Record<string, string>): Map<string, ReturnType<typeof scanText>> => new Map(
    Object.entries(files).map(([p, text]) => [p, scanText(p, text)] as const).filter(([, hits]) => hits.length > 0),
  );
  const folder: RenameExemption = { id: 'facts', path: 'docs/facts/', reason: 'r' };
  const header: RenameExemption = { id: 'header', path: 'data/m.yaml', headerOnly: true, reason: 'r' };
  const phrase: RenameExemption = { id: 'label', phrase: new RegExp(`dev\\.${t}game\\.[a-z-]+`, 'g'), reason: 'r' };

  it('passes on a clean tree with no exemption, and with the scanner\'s own', () => {
    expect(compareToExemptions(scan({ 'src/a.ts': clean }), [])).toEqual([]);
    expect(compareToExemptions(scan({ 'src/a.ts': clean }), [{ id: 'retired', inScanner: true, reason: 'r' }])).toEqual([]);
  });

  it('an occurrence outside every exemption fails, naming the file, the line and the replacement table', () => {
    const [problem, ...rest] = compareToExemptions(scan({ 'src/new.ts': `${clean}\n${dirty}`, 'docs/facts/a.md': dirty }), [folder]);
    expect(rest).toEqual([]);
    expect(problem).toContain('src/new.ts: 1 occurrence(s) of the old name');
    expect(problem).toContain(`line 2: ${dirty}`);
    expect(problem).toContain(REPLACEMENTS);
  });

  it('a path exemption covers its folder (or its one file), not a path that only starts alike', () => {
    expect(compareToExemptions(scan({ 'docs/facts/deep/a.md': dirty }), [folder])).toEqual([]);
    expect(compareToExemptions(scan({ 'docs/facts.md': dirty, 'docs/facts/a.md': dirty }), [folder])).toHaveLength(1);
    const file: RenameExemption = { id: 'plan', path: 'docs/PLAN.md', reason: 'r' };
    expect(compareToExemptions(scan({ 'docs/PLAN.md': dirty }), [file])).toEqual([]);
    expect(compareToExemptions(scan({ 'docs/PLAN.md.bak': dirty, 'docs/PLAN.md': dirty }), [file])).toHaveLength(1);
  });

  it('a header exemption covers the comment lines before the first data line only', () => {
    expect(compareToExemptions(scan({ 'data/m.yaml': `# ${T}1 source\n\n# more: ${T}1\ngear:\n- a: 1` }), [header])).toEqual([]);
    const [problem] = compareToExemptions(scan({ 'data/m.yaml': `# ${T}1 source\ngear:\n# ${T}1 row\n- a: 1` }), [header]);
    expect(problem).toContain('data/m.yaml: 1 occurrence(s)');
    expect(problem).toContain('line 3');
  });

  it('a phrase exemption covers a line that holds nothing else of the old name, any number of times', () => {
    expect(compareToExemptions(scan({ 'docs/a.md': `the agents \`${label}\` and \`${label}-site\`` }), [phrase])).toEqual([]);
    expect(compareToExemptions(scan({ 'docs/a.md': `the agent ${label}\nand again ${label}` }), [phrase])).toEqual([]);
    const [problem] = compareToExemptions(scan({ 'docs/a.md': `the agent ${label} of the ${T}1 game\n${label}` }), [phrase]);
    expect(problem).toContain('docs/a.md: 1 occurrence(s)');
    expect(problem).toContain('line 1');
  });

  it('an exemption that covers nothing fails, so a finished step removes its own', () => {
    const [problem, ...rest] = compareToExemptions(scan({ 'docs/facts/a.md': dirty }), [folder, phrase]);
    expect(rest).toEqual([]);
    expect(problem).toContain('the exemption "label" of tests/data/renameAllow.ts covers nothing any more');
  });
});
