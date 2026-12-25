/**
 * The scanner of the rename guard (pass RN, docs/RENAME_PLAN.md section 6): lists the checkout's files (from git, so
 * that ignored, machine-local files are never read) and counts, per file, the lines (and the file's own name) that
 * still carry the old name, then sets the exemptions of tests/data/renameAllow.ts against them. Used by
 * tests/data/renameGuard.test.ts and by the command line scripts/rename-guard.ts.
 *
 * Every pattern is built from parts, so that this file holds none of them.
 */
import { execFileSync } from 'node:child_process';
import { lstatSync, readdirSync, readFileSync } from 'node:fs';

const T = 'f'.repeat(2); // the two-letter token, lower case
const TU = T.toUpperCase();
const WORDS = ['fin' + 'al', 'fan' + 'tasy'];
/** The retired scratch folder's parent (ruling 5A and replacement row 13: `~/temp/<folder>...` is exempt everywhere). */
const RETIRED_PARENT = 'temp/';

/** Rule 1: the two words, any case, with a space, a hyphen, an underscore or nothing between them. */
const R_WORDS = new RegExp(`${WORDS[0]}[ _-]?${WORDS[1]}`, 'i');
/** Rule 2 candidates: the token and a number or a roman numeral; `tokenNumberAt` then reads the context. */
const R_NUMBER = new RegExp(`[${T[0]}${TU[0]}]{2}(?:\\d+|[IVX]+(?![A-Za-z0-9]))`, 'g');
/** Rule 3: the token with a known suffix or prefix (the style words, two later games, the variables, the keys). */
const R_AFFIX = new RegExp([
  `(?<![0-9A-Za-z#])${TU}[- ]?(?:style|like)`,
  `(?<![0-9A-Za-z#])${TU}R(?![0-9A-Za-z])`,
  `(?<![0-9A-Za-z])${TU}G?_[A-Z]`,
  `(?<![0-9A-Za-z_.#/-])${T}\\.[a-z]`,
].join('|'));
/** Rule 4: the bare token as a word (prose only: see `proseOf`). */
const R_BARE = new RegExp(`(?<![0-9A-Za-z_#-])${TU}(?![0-9A-Za-z_])`);
/** Rule 5: the folder name and its joined form, but not under the retired scratch folder. */
const R_FOLDER = new RegExp(`(?<![0-9A-Za-z])(?<!${RETIRED_PARENT})${T}[-_]?game`, 'i');
/**
 * Rule 3's `T` suffix (a later game) is also the usual short name of the fast Fourier transform: it does not count in
 * the audio synthesiser and the music plan, which mean the transform (decision of step 1).
 */
const R_TACTICS = new RegExp(`(?<![0-9A-Za-z#])${TU}T(?![0-9A-Za-z])`);
const FOURIER_PATHS = /^(assets-src\/audio\/|docs\/MUSIC_PLAN\.md$)/;
/** A row of a map grid in a YAML file: one run of tile characters, no space and no lower-case letter. */
const GRID_ROW = /^\s*[^\sa-z]+\s*$/;
/** A cheap test that every rule's match passes: lines and files without it are not looked at. */
const R_ANY = new RegExp(`${T}|${WORDS[0]}`, 'i');

const HEX = /[0-9A-Fa-f]/;
const isLower = (c: string): boolean => c >= 'a' && c <= 'z';
const isAlnum = (c: string): boolean => /[0-9A-Za-z]/.test(c);

/**
 * Rule 2 on one candidate: the token and its number count unless they sit in a colour or a hash (after `#` or `0x`,
 * or inside a run of six or more hexadecimal digits of one case) or end a longer word (`diff1`, `BUFF2`). A capital
 * after a lower-case letter is an identifier's word boundary (camel case), so it counts.
 */
function tokenNumberAt(line: string, at: number, length: number): boolean {
  let lo = at;
  let hi = at + length;
  while (lo > 0 && HEX.test(line[lo - 1])) lo -= 1;
  while (hi < line.length && HEX.test(line[hi])) hi += 1;
  const run = line.slice(lo, hi);
  const before = line.slice(Math.max(0, lo - 2), lo);
  if (before.endsWith('#') || /0x$/i.test(before)) return false;
  if (run.length >= 6 && (run === run.toLowerCase() || run === run.toUpperCase())) return false;
  const prev = at > 0 ? line[at - 1] : '';
  if (!isAlnum(prev)) return true;
  return isLower(prev) && line[at] === TU[0];
}

function hasTokenNumber(line: string): boolean {
  R_NUMBER.lastIndex = 0;
  for (let m = R_NUMBER.exec(line); m; m = R_NUMBER.exec(line)) {
    if (tokenNumberAt(line, m.index, m[0].length)) return true;
    R_NUMBER.lastIndex = m.index + 1;
  }
  return false;
}

const SLASH_COMMENT = /\.(ts|tsx|mjs|js)$/;
const HASH_COMMENT = /\.(py|sh|ya?ml)$/;
const YAML = /\.ya?ml$/;

/**
 * The prose of a line, for rule 4: the whole line of a markdown file, the comment of a code or data line (never a
 * map grid or a string), nothing elsewhere.
 */
export function proseOf(path: string, line: string): string {
  if (path.endsWith('.md')) return line;
  const lead = line.trimStart();
  if (SLASH_COMMENT.test(path)) {
    if (lead.startsWith('//') || lead.startsWith('*') || lead.startsWith('/*')) return lead;
    const at = line.indexOf(' // ');
    return at < 0 ? '' : line.slice(at);
  }
  if (HASH_COMMENT.test(path)) {
    if (lead.startsWith('#')) return lead;
    const at = line.indexOf(' # ');
    return at < 0 ? '' : line.slice(at);
  }
  return '';
}

/** Whether a line of the file at `path` carries the old name (rules 1 to 5 of the plan's section 6). */
export function lineMatches(path: string, line: string): boolean {
  if (!R_ANY.test(line)) return false;
  if (YAML.test(path) && GRID_ROW.test(line)) return false;
  if (R_TACTICS.test(line) && !FOURIER_PATHS.test(path)) return true;
  if (R_WORDS.test(line) || R_AFFIX.test(line) || R_FOLDER.test(line) || hasTokenNumber(line)) return true;
  const prose = proseOf(path, line);
  return prose !== '' && R_BARE.test(prose);
}

/** Whether a file or folder name carries the old name (the path rules: every rule but the prose one). */
export function nameMatches(name: string): boolean {
  return R_ANY.test(name) && (R_WORDS.test(name) || R_AFFIX.test(name) || R_TACTICS.test(name) || R_FOLDER.test(name) || hasTokenNumber(name));
}

/** Skipped at any depth (git lists the lock file; the others only matter to the fallback walk). */
const SKIP_NAMES = new Set(['node_modules', '.git', 'dist', '__pycache__', '.DS_Store', 'package-lock.json']);
/**
 * Skipped by path: the worktrees, the render cache (hash names) and the folders .gitignore keeps local to a machine
 * (the last only matter to the fallback walk: git's list leaves ignored paths out by itself).
 * The exemption list is skipped because it spells the phrases it exempts.
 */
const SKIP_PATHS = new Set([
  '.claude/worktrees', 'assets-src/gen/cache', 'assets-src/gen/out', 'assets-src/gen/refs', 'assets-src/preview',
  'coverage', '.vite', '.idea', '.vscode', '.playwright-mcp', 'playwright-responses', '.yolo-sisyphus',
  'tests/data/renameAllow.ts',
]);
const BINARY = /\.(png|jpe?g|gif|webp|ico|ogg|wav|mp3|ttf|woff2?|zip|gz|pdf|tsbuildinfo)$/i;
/** A file with a NUL in its first bytes is binary whatever its name (a database, an archive). */
const SNIFF_BYTES = 8192;

function skipped(path: string): boolean {
  const parts = path.split('/');
  let prefix = '';
  for (const part of parts) {
    prefix = prefix === '' ? part : `${prefix}/${part}`;
    if (SKIP_NAMES.has(part) || SKIP_PATHS.has(prefix)) return true;
  }
  return false;
}

/**
 * The files of the checkout as git sees them: tracked, plus untracked and not ignored (so `.gitignore` and
 * `.git/info/exclude` decide what is machine-local, not a list kept here). Null when git cannot answer.
 */
function gitFiles(root: string): string[] | null {
  try {
    const out = execFileSync('git', ['ls-files', '-z', '--cached', '--others', '--exclude-standard'],
      { cwd: root, encoding: 'utf-8', maxBuffer: 256 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'] });
    return [...new Set(out.split('\0').filter((p) => p !== '' && !p.endsWith('/')))];
  } catch (error) {
    console.warn(`renameScan: git ls-files failed, walking the directory instead: ${String(error)}`);
    return null;
  }
}

/** The fallback list, without git: every file under `root` outside the skip lists (symbolic links not followed). */
function walkFiles(root: string): string[] {
  const files: string[] = [];
  const walk = (dir: string): void => {
    for (const entry of readdirSync(dir === '' ? root : `${root}/${dir}`, { withFileTypes: true })) {
      const path = dir === '' ? entry.name : `${dir}/${entry.name}`;
      if (skipped(path)) continue;
      if (entry.isDirectory()) walk(path);
      else if (entry.isFile()) files.push(path);
    }
  };
  walk('');
  return files;
}

/** The text of a file, or null when it is binary (by its name, or by a NUL in its first bytes). */
function textOf(file: string): string | null {
  if (BINARY.test(file)) return null;
  const bytes = readFileSync(file);
  return bytes.subarray(0, SNIFF_BYTES).includes(0) ? null : bytes.toString('utf-8');
}

export interface RenameHit {
  /** 1-based line number; 0 is the file's or folder's own name. */
  line: number;
  /** The line, trimmed (the name for line 0). */
  text: string;
  /** The line is a comment before the file's first data line (a `#` header: the manifest's sources). */
  header?: true;
}

/**
 * One place where the old name stays (the list is tests/data/renameAllow.ts): a path prefix, the header of one
 * file, or a phrase in any path.
 */
export interface RenameExemption {
  /** Shown by the guard and by `scripts/rename-guard.ts --list`. */
  id: string;
  reason: string;
  /** The step of the pass that removes this exemption; absent on a permanent one. */
  until?: string;
  /** Every line of the paths with this prefix (a folder ends with a slash), and their names. */
  path?: string;
  /** Only the comment lines before the first data line of `path`. */
  headerOnly?: boolean;
  /**
   * A phrase, in any path: a line is exempt when it carries nothing of the old name once the phrase is taken out
   * (so the same line may not also hold some other occurrence).
   */
  phrase?: RegExp;
  /** Applied by the scanner itself (rule 5), listed here so that the exemptions are in one place. */
  inScanner?: true;
}

/** The hits of one file's text (not its name). */
export function scanText(path: string, text: string): RenameHit[] {
  if (!R_ANY.test(text)) return [];
  const hits: RenameHit[] = [];
  const lines = text.split('\n');
  let header = true;
  for (let i = 0; i < lines.length; i += 1) {
    const lead = lines[i].trim();
    if (header && lead !== '' && !lead.startsWith('#')) header = false;
    if (lineMatches(path, lines[i])) hits.push(header ? { line: i + 1, text: lead, header } : { line: i + 1, text: lead });
  }
  return hits;
}

/**
 * Every path of the checkout with a hit, to its hits. A folder is keyed with a trailing slash and has the one hit of
 * its name; a file has its name (line 0) and its matching lines. Paths are relative to `root`, with forward slashes.
 */
export function scanTree(root = '.'): Map<string, RenameHit[]> {
  const found = new Map<string, RenameHit[]>();
  const folders = new Set<string>();
  for (const path of gitFiles(root) ?? walkFiles(root)) {
    if (skipped(path)) continue;
    const parts = path.split('/');
    const name = parts[parts.length - 1];
    // Not a plain file: a link, a nested checkout, or a tracked file deleted from the disk.
    if (!lstatSync(`${root}/${path}`, { throwIfNoEntry: false })?.isFile()) continue;
    const text = textOf(`${root}/${path}`);
    for (let i = 1; i < parts.length; i += 1) {
      const folder = parts.slice(0, i).join('/');
      if (folders.has(folder)) continue;
      folders.add(folder);
      if (nameMatches(parts[i - 1])) found.set(`${folder}/`, [{ line: 0, text: parts[i - 1] }]);
    }
    const named: RenameHit[] = nameMatches(name) ? [{ line: 0, text: name }] : [];
    const hits = text === null ? named : [...named, ...scanText(path, text)];
    if (hits.length > 0) found.set(path, hits);
  }
  return new Map([...found].sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)));
}

/** Where a failure message sends the reader. */
export const REPLACEMENTS = 'docs/RENAME_PLAN.md section 3 ("Replacements")';

/** The exemption that covers a hit of `path`, if any (the first of the list that does). */
export function exemptionOf(path: string, hit: RenameHit, exempt: readonly RenameExemption[]): RenameExemption | undefined {
  return exempt.find((e) => {
    if (e.path !== undefined) {
      const inPath = e.path.endsWith('/') ? path.startsWith(e.path) : path === e.path;
      return inPath && (e.headerOnly !== true || hit.header === true);
    }
    if (e.phrase === undefined || hit.line === 0) return false;
    const without = hit.text.replace(e.phrase, '');
    return without !== hit.text && !lineMatches(path, without);
  });
}

const SHOWN = 12;
const WIDTH = 160;

/**
 * The guard's verdict: the problems of a scan against the exemptions (empty when nothing of the old name is left
 * outside them, and every exemption but the scanner's own still covers something).
 */
export function compareToExemptions(found: ReadonlyMap<string, RenameHit[]>, exempt: readonly RenameExemption[]): string[] {
  const problems: string[] = [];
  const used = new Set<string>();
  for (const [path, hits] of found) {
    const left = hits.filter((hit) => {
      const by = exemptionOf(path, hit, exempt);
      if (by) used.add(by.id);
      return by === undefined;
    });
    if (left.length === 0) continue;
    const shown = left.slice(0, SHOWN).map((h) => `    ${h.line === 0 ? 'name' : `line ${h.line}`}: ${h.text.slice(0, WIDTH)}`).join('\n')
      + (left.length > SHOWN ? `\n    ... and ${left.length - SHOWN} more` : '');
    problems.push(`${path}: ${left.length} occurrence(s) of the old name. Use the new wording of ${REPLACEMENTS}.\n${shown}`);
  }
  for (const e of exempt) {
    if (e.inScanner !== true && !used.has(e.id)) {
      problems.push(`the exemption "${e.id}" of tests/data/renameAllow.ts covers nothing any more: remove it`);
    }
  }
  return problems;
}
