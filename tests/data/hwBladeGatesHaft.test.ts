/**
 * Pass HW-F F3 (the `haft` hold group: hammers and axes): the mechanical gates G1-G15 on the group's committed hold
 * tables (`assets-src/gen/hero_hw_hold/haft/`, `hero_hw_gates.py check --group haft`: the group's intent table and
 * the haft handling model's rules; G11 needs a pre-change snapshot and is skipped here), and G10 against the
 * runtime: for every case the tool lists (class x art shape of a hammer or an axe x hold row, with no animation and
 * inside each animation showing the frame) HeroWeaponView places the weapon where the twin does, by the row alone
 * (no idle hold, midpoint or carry grip: D-HW39's carry is retired for this group, ruling R23).
 * D-HW42b: every class that had a haft table (knight, ninja, warrior, white mage, white wizard) is now on rod copies,
 * which carry no hold tables (their old tables are in `approved/_retired/<class>_hw_v1/hold/haft/`). With no committed
 * table there is nothing to gate, so the test is skipped until a solver class commits one again.
 * Its own file beside hwBladeGates.test.ts (the sword tables) to keep each inside the play tier's 90 s a file.
 */
import { describe, it } from 'vitest';
import { join } from 'node:path';
import { groupGates, TABLES, tablesIn } from '../helpers/hwGates.js';

describe('pass HW-F F3: the haft hold gates', () => {
  it.skipIf(tablesIn(join(TABLES, 'haft')) === 0)('G1-G15 on the committed haft tables, and G10 against the runtime', () => {
    groupGates('haft');
  }, 300_000);
});
