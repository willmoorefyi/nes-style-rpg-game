/**
 * CS-2 fix: the cs2 pack's matched texture sheet (`gen/approved/town/cs2_textures`) rebuilds byte for byte from the
 * tracked renders. Split out of siteTextures.test.ts at int-cs7 (the two together went over the fast tier's 90 s guard
 * in test:full); the assertion is unchanged.
 */
import { execFileSync } from 'node:child_process';
import { describe, expect, it } from 'vitest';

describe('CS-2 fix: the matched texture sets (rebuild)', () => {
  it('the sheet rebuilds from the tracked renders (cs2_tex_cut.py --pack cs2 --check)', () => {
    expect(execFileSync('python3', ['-I', 'assets-src/gen/cs2_tex_cut.py', '--pack', 'cs2', '--check'], { encoding: 'utf-8' })).toContain('OK');
  });
});
