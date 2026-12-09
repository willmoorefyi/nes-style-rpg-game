/**
 * The bestiary's flipbook steps (user request 2026-12-10: every drawn stance plays in the rotation), pure: CHARGE
 * pulses between `charge` and `charge_b`, SPECIAL runs wind, the held special, release and recover. Durations are
 * frames of the bestiary clock (about 1.5 s each at 60 fps).
 */
import type { ExtraFrame } from '../../rendering/monsterExtraFrames.js';

export type FlipStep = 'charge' | 'special';

const PULSE: ReadonlyArray<readonly [ExtraFrame, number]> = [['charge', 12], ['charge_b', 12]];
export const FLIPBOOKS: Record<FlipStep, ReadonlyArray<readonly [ExtraFrame, number]>> = {
  charge: [...PULSE, ...PULSE, ...PULSE, ...PULSE],
  special: [['spc_wind', 14], ['special', 40], ['spc_release', 14], ['spc_recover', 14]],
};

/** A flipbook's length in frames. */
export const flipLength = (step: FlipStep): number => FLIPBOOKS[step].reduce((n, [, d]) => n + d, 0);

/** The frame shown `t` frames into a flipbook (its last frame from its length on). */
export function flipFrameAt(step: FlipStep, t: number): ExtraFrame {
  const book = FLIPBOOKS[step];
  let left = t;
  for (const [frame, d] of book) {
    if (left < d) return frame;
    left -= d;
  }
  return book[book.length - 1][0];
}
