/**
 * A short camera shake (playtest fix 2026-12-09, the Deepmine's blasts; reusable): pure timing, no PixiJS. The view
 * jolts on a fixed pattern of whole-pixel offsets that steps every `SHAKE_STEP_MS` and dies away linearly over the
 * shake's length, so it is the same on every run and every frame rate.
 */

/** How often the offset changes (ms): about every fourth frame at 60 Hz. */
export const SHAKE_STEP_MS = 50;
/** The default shake: 0.6 s, at most 12 px (an eighth of a 96 px field tile). */
export const SHAKE_DEFAULT_MS = 600;
export const SHAKE_DEFAULT_PX = 12;

/** The jolt directions (unit offsets), taken in turn; they alternate sides so the view never drifts. */
const PATTERN: ReadonlyArray<readonly [number, number]> = [
  [1, 0.5], [-1, -0.25], [0.75, -1], [-0.5, 1], [1, -0.5], [-1, 0.75], [0.25, -1], [-0.75, 0.5],
];

export interface ShakeOffset {
  dx: number;
  dy: number;
}

/** The offset `elapsed` ms into a shake of `duration` ms and `amplitude` px: {0, 0} before it starts and once it has
 *  run out; whole pixels, shrinking linearly to nothing. */
export function shakeOffset(elapsed: number, duration: number, amplitude: number): ShakeOffset {
  if (!(elapsed >= 0) || elapsed >= duration || duration <= 0 || amplitude <= 0) return { dx: 0, dy: 0 };
  const [ux, uy] = PATTERN[Math.floor(elapsed / SHAKE_STEP_MS) % PATTERN.length];
  const a = amplitude * (1 - elapsed / duration);
  return { dx: Math.round(ux * a) || 0, dy: Math.round(uy * a) || 0 };
}

/** One shake at a time, on a clock the owner passes in (a newer shake replaces a running one). */
export class CameraShake {
  private start = 0;
  private duration = 0;
  private amplitude = 0;

  begin(now: number, duration = SHAKE_DEFAULT_MS, amplitude = SHAKE_DEFAULT_PX): void {
    this.start = now;
    this.duration = duration;
    this.amplitude = amplitude;
  }

  /** The offset at `now`; the shake ends on its own. */
  offset(now: number): ShakeOffset {
    const o = shakeOffset(now - this.start, this.duration, this.amplitude);
    if (o.dx === 0 && o.dy === 0 && now - this.start >= this.duration) this.duration = 0;
    return o;
  }

  get active(): boolean {
    return this.duration > 0;
  }
}
