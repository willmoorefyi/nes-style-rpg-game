/**
 * Playtest fix 4 (cs-r4-mech, CS-L184; the user's round 4 of Hrimfell: "snow is blowing up and the screen turns to
 * white, and then it plays in reverse and you wind up in the new location"): the whiteout of a transition with
 * `effect: whiteout`, pure (no PixiJS). At time t in [0, 1] (0 the field, 1 all white) snow blows up the screen from
 * below, flakes slanting with the wind, more of them as t grows, while a white veil thickens over them; the arrival
 * plays the same frames from 1 back to 0. Deterministic (the flakes are a fixed seeded table), 15-bit colours, whole
 * px; one frame is `WHITEOUT_FRAMES` of `WHITEOUT_FRAME_MS`.
 */
export const WHITEOUT_FRAMES = 40;
export const WHITEOUT_FRAME_MS = 16;
export const FLAKES = 220;
/** The flakes' colours (15-bit): bright snow, its blue shade. The veil is the first. */
export const SNOW_COLORS: readonly number[] = [0xf8f8f8, 0xd0e0f0];

export interface WhiteoutFrame {
  /** The veil's alpha (0 none, 1 the screen white). */
  veil: number;
  /** The flakes shown: x, y (screen px, top left), size (px), colour index. */
  flakes: [number, number, number, number][];
}

/** A fixed pseudo-random table (mulberry32 on a constant seed): the same flakes every run. */
function table(n: number): number[][] {
  let a = 0x48524d46;                                       // "HRMF"
  const rnd = (): number => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return Array.from({ length: n }, () => [rnd(), rnd(), rnd(), rnd(), rnd()]);
}
const SEEDS = table(FLAKES);

const smooth = (e0: number, e1: number, x: number): number => {
  const k = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return k * k * (3 - 2 * k);
};

/** The frame at t (clamped to [0, 1]) on a `w` x `h` screen. */
export function whiteoutFrame(t: number, w: number, h: number): WhiteoutFrame {
  const u = Math.min(1, Math.max(0, t));
  const flakes: [number, number, number, number][] = [];
  const shown = Math.round(FLAKES * smooth(0, 0.7, u));
  for (let i = 0; i < shown; i++) {
    const [sx, sy, sp, sz, sc] = SEEDS[i];
    const rise = (0.6 + 1.4 * sp) * h * u * 1.6;            // up the screen, faster flakes further
    const y = Math.round(((sy * h + h - rise) % (h + 40) + h + 40) % (h + 40)) - 20;
    const x = Math.round(((sx * w + rise * (0.35 + 0.3 * sp)) % w + w) % w);   // slanting with the wind
    const size = 4 + Math.floor(sz * 4) * 2;                 // 4 to 10 px
    flakes.push([x, y, size, sc < 0.7 ? 0 : 1]);
  }
  return { veil: smooth(0.3, 1, u), flakes };
}

/** The t of frame `f` (0 .. WHITEOUT_FRAMES) going out (`out`) or coming in (the same frames reversed). */
export function whiteoutT(f: number, dir: 'out' | 'in'): number {
  const k = Math.min(WHITEOUT_FRAMES, Math.max(0, f)) / WHITEOUT_FRAMES;
  return dir === 'out' ? k : 1 - k;
}
