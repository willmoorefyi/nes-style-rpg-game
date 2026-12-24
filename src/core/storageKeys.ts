/**
 * Every `localStorage` key of the game, in one rendering-free module (pass RN step 2, docs/RENAME_PLAN.md 3 row 4).
 * Source and tests import these; no file writes a key as a literal.
 */

/** A save slot's record is stored under this prefix followed by the slot number (`saveKey`). */
export const SAVE_KEY_PREFIX = 'tf.save.';
/** The key of save slot `slot`. */
export const saveKey = (slot: number): string => `${SAVE_KEY_PREFIX}${slot}`;
/** The player's global preferences (`Settings.ts`). */
export const SETTINGS_KEY = 'tf.settings';
/** 'true' once the first-run controls hint was dismissed (`ControlsHint.ts`). */
export const CONTROLS_SEEN_KEY = 'tf.controlsSeen';
/** '1' turns the field trace on (`diagnostics.ts`). */
export const TRACE_KEY = 'tf.trace';
/** The debug sandbox's last configuration (`sandboxSession.ts`). */
export const SANDBOX_KEY = 'tf.debug.sandbox';
