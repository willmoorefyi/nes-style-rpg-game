import type { EnemyData } from '../types/index.js';

/** The track every boss fight plays unless one of its enemies names its own. */
export const BOSS_MUSIC = 'boss';

/**
 * The track a battle opens with (music tranche 2, docs/MUSIC_PLAN.md 4): the `music` of the first enemy of the
 * formation that names one (the four fiends: `fiend`; Chaos: `chaos`, and `chaos_final` for a fight that starts on
 * its last body), else `boss` for a boss fight. `undefined` leaves the scene its default (`battle`). A form change
 * switches the track by its interlude's `music` step (assets/data/battle-interludes.yaml), not here.
 */
export function battleMusic(enemies: readonly Pick<EnemyData, 'music'>[], isBoss: boolean): string | undefined {
  return enemies.find((e) => e.music)?.music ?? (isBoss ? BOSS_MUSIC : undefined);
}
