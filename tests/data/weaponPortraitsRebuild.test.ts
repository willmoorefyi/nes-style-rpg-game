/**
 * Pass ID (2026-12-18): the weapon portrait pages rebuild byte for byte from the tracked weapon sheets
 * (`weapon_portrait.py check`, which also re-reads the built pages for a missing weapon, a pink edge or a cyan px).
 * A verify test, through the rebuild cache (docs/agents/test-tiers.md).
 */
import { describe, expect, it } from 'vitest';
import { rebuildCheck } from '../helpers/rebuildCache.js';

describe('pass ID: the weapon portrait pages rebuild', () => {
  it('weapon_portrait.py check', () => {
    expect(rebuildCheck('assets-src/gen/weapon_portrait.py', ['check']).stdout).toContain('weapon_portraits: OK');
  }, 120_000);
});
