/**
 * Classic pass T0 (CS-L205; rule 43: "no unexplained teleport"): the shimmer of a transition with `effect: warp`, the
 * teleport pads of the Sky Castle 2F and the Citadel of Trials 2F. Pure (no PixiJS), like the whiteout
 * (whiteoutMotion.ts). At t in [0, 1] (0 the field, 1 the hero gone in light) a pillar of light rises over the hero's
 * screen point, sparks spiral in to it, the pillar's core brightens and a pale veil fills the screen; the arrival
 * plays the same frames from 1 back to 0 over the hero's new point. Deterministic (a fixed seeded spark table),
 * 15-bit colours, whole px; one frame is `WARP_FRAMES` of `WARP_FRAME_MS`.
 */
export const WARP_FRAMES = 32;
export const WARP_FRAME_MS = 16;
export const SPARKS = 48;
/** The colours (15-bit): the core white, the pillar's cyan, the sparks' pale blue. The veil is the second. */
export const WARP_COLORS: readonly number[] = [0xf8f8f8, 0xa0e8f8, 0x70b0f8];

export interface WarpFrame {
  /** The pillar: its left x, top y, width, height (screen px) and alpha. */
  pillar: [number, number, number, number, number];
  /** The pillar's bright core (the same shape, narrower) and its alpha. */
  core: [number, number, number, number, number];
  /** The sparks: x, y (screen px), size (px), colour index. */
  sparks: [number, number, number, number][];
  /** The veil's alpha over the whole screen (0 none). */
  veil: number;
}

function table(n: number): number[][] {
  let a = 0x57415250;                                       // "WARP"
  const rnd = (): number => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return Array.from({ length: n }, () => [rnd(), rnd(), rnd()]);
}
const SEEDS = table(SPARKS);

const smooth = (e0: number, e1: number, x: number): number => {
  const k = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return k * k * (3 - 2 * k);
};

/** The frame at t (clamped to [0, 1]) round the hero's screen point (cx, cy: the feet) on a `h`-px-high screen. */
export function warpFrame(t: number, cx: number, cy: number, h: number): WarpFrame {
  const u = Math.min(1, Math.max(0, t));
  const grow = smooth(0, 0.6, u);
  const pw = Math.round(24 + 72 * grow) & ~1;              // 24 .. 96 px wide, an even width
  const top = Math.round(cy - (cy + 40) * grow);           // rises from the feet to the screen's top
  const pillar: WarpFrame['pillar'] = [Math.round(cx - pw / 2), top, pw, Math.max(0, Math.round(cy - top + 8)),
    0.75 * smooth(0, 0.4, u)];
  const cw = Math.max(2, Math.round(pw * 0.35)) & ~1;
  const core: WarpFrame['core'] = [Math.round(cx - cw / 2), top, cw, pillar[3], smooth(0.2, 0.8, u)];
  const sparks: [number, number, number, number][] = [];
  const shown = Math.round(SPARKS * smooth(0, 0.5, u));
  for (let i = 0; i < shown; i++) {
    const [sa, sr, sz] = SEEDS[i];
    const r = (40 + 160 * sr) * (1 - smooth(0.1, 0.9, u));   // spirals in to the pillar
    const ang = 2 * Math.PI * sa + 6 * u;
    const x = Math.round(cx + r * Math.cos(ang));
    const y = Math.min(h, Math.max(0, Math.round(cy - 40 + r * 0.6 * Math.sin(ang) - 60 * u * sz)));
    sparks.push([x, y, 4 + Math.floor(sz * 3) * 2, sz < 0.5 ? 2 : 1]);
  }
  return { pillar, core, sparks, veil: 0.85 * smooth(0.55, 1, u) };
}

/** The t of frame `f` (0 .. WARP_FRAMES) going out (`out`) or coming in (the same frames reversed). */
export function warpT(f: number, dir: 'out' | 'in'): number {
  const k = Math.min(WARP_FRAMES, Math.max(0, f)) / WARP_FRAMES;
  return dir === 'out' ? k : 1 - k;
}
