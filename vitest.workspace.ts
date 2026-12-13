/**
 * Three test tiers (tests/tiers.ts, AGENTS.md "Testing"): `play` (everything not matched by the verify lists or the
 * heavy files: the per-merge gate), `verify` (the design-property files) and `world` (the heavy files). `vitest run`
 * runs all three; `--project <name>` (repeatable) runs a selection.
 */
import { defineWorkspace } from 'vitest/config';
import { configDefaults } from 'vitest/config';
import { HEAVY_FILES, NOT_PLAY, VERIFY_DIRS, VERIFY_FILES } from './tests/tiers';

export default defineWorkspace([
  {
    extends: './vite.config.ts',
    test: {
      name: 'play',
      exclude: [...configDefaults.exclude, '.claude/**', ...NOT_PLAY],
    },
  },
  {
    extends: './vite.config.ts',
    test: {
      name: 'verify',
      include: [...VERIFY_DIRS.map((d) => `${d}/*.test.ts`), ...VERIFY_FILES],
      exclude: [...configDefaults.exclude, '.claude/**', ...HEAVY_FILES],
    },
  },
  {
    extends: './vite.config.ts',
    test: {
      name: 'world',
      include: [...HEAVY_FILES],
      // NW-5: the 256x256 world's state graphs need more than the default 4 GB heap: child processes (forks) take the
      // 8 GB of the scripts' NODE_OPTIONS (package.json `test`, `test:full`, `test:world`), as `npm run quest` does
      pool: 'forks',
    },
  },
]);
