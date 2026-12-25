/** Pass RN step 2 (docs/RENAME_PLAN.md 3 row 4): the game's `localStorage` keys, all under the `tf.` prefix. */
import { describe, expect, it } from 'vitest';
import * as keys from '../../src/core/storageKeys.js';

describe('storage keys', () => {
  it('are the five names of the rename plan', () => {
    expect(keys.SAVE_KEY_PREFIX).toBe('tf.save.');
    expect(keys.saveKey(2)).toBe('tf.save.2');
    expect(keys.SETTINGS_KEY).toBe('tf.settings');
    expect(keys.CONTROLS_SEEN_KEY).toBe('tf.controlsSeen');
    expect(keys.TRACE_KEY).toBe('tf.trace');
    expect(keys.SANDBOX_KEY).toBe('tf.debug.sandbox');
  });
});
