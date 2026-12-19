/**
 * Pass IA (item art): the item picture pages rebuild byte for byte from the tracked sheets (`item_portrait.py check`,
 * which also re-reads the built pages for a pink edge or a grip-dot cyan px, and item_art.yaml for an item without a
 * row or a wrong `pending`). A verify test, through the rebuild cache (docs/agents/test-tiers.md).
 */
import { describe, expect, it } from 'vitest';
import { rebuildCheck } from '../helpers/rebuildCache.js';

describe('pass IA: the item picture pages rebuild', () => {
  it('item_portrait.py check', () => {
    expect(rebuildCheck('assets-src/gen/item_portrait.py', ['check']).stdout).toContain('item_portraits: OK');
  }, 120_000);
});
