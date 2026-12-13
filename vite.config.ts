/// <reference types="vitest" />
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import { configDefaults } from 'vitest/config';

/** This checkout's `.claude/` (absolute, so a dev server run from inside a worktree still watches its own files). */
const CLAUDE_DIR = fileURLToPath(new URL('./.claude', import.meta.url));

/** TS2-1: the tests' yaml parse cache (tests/helpers/yamlParseCache.ts), in the git common dir beside the mutation
 *  cache, shared by every worktree; '' (no cache) outside a git checkout. */
function yamlCacheDir(): string {
  try {
    const common = execFileSync('git', ['rev-parse', '--git-common-dir'], { encoding: 'utf-8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
    return resolve(common, 'ff-cache', 'yaml-parse');
  } catch (err) {
    console.error('vite.config: no git common dir, the tests parse yaml uncached:', err);
    return '';
  }
}

export default defineConfig({
  base: './',
  build: {
    target: 'esnext',
  },
  server: {
    watch: {
      // agent worktrees (.claude/worktrees/*) change under the dev server and caused full page reloads mid-session
      ignored: [`${CLAUDE_DIR}/**`],
    },
  },
  test: {
    // TS2-1: the bare `yaml` import of the tests and the code they load is the parse cache (the real package beneath)
    alias: [{ find: /^yaml$/, replacement: fileURLToPath(new URL('./tests/helpers/yamlParseCache.ts', import.meta.url)) }],
    env: { FF_YAML_CACHE_DIR: process.env.FF_YAML_CACHE_DIR ?? yamlCacheDir() },
    // per-file timings and the fast-tier guard (tests/timingReporter.ts; tiers: vitest.workspace.ts, tests/tiers.ts)
    reporters: ['default', './tests/timingReporter.ts'],
    // agent worktrees (.claude/worktrees/*) are full repo copies; their tests are not this checkout's
    exclude: [...configDefaults.exclude, '.claude/**'],
  },
});
