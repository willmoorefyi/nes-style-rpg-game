/**
 * Pass MSR's drawn stances that no battle code plays yet (docs/MONSTER_REGEN_PLAN.md 2.4, L24): CHARGE (`charge`,
 * `charge_b`, a held threat before a big attack) and SPECIAL (`spc_wind`, `special`, `spc_release`, `spc_recover`).
 * BattleArt slices them into `MonsterFrames.extra` when the sheet has them; the bestiary plays them (bestiaryFlip.ts).
 */
export const EXTRA_FRAMES = ['charge', 'charge_b', 'spc_wind', 'special', 'spc_release', 'spc_recover'] as const;
export type ExtraFrame = (typeof EXTRA_FRAMES)[number];
export type ExtraTextures<T> = Partial<Record<ExtraFrame, T>>;

/** The sheet's own extra frames, sliced by `at`; undefined when it has none. */
export function extraTextures<T>(frames: object, at: (p: [number, number]) => T): ExtraTextures<T> | undefined {
  const own: Partial<Record<string, [number, number]>> = frames;
  const out = Object.fromEntries(EXTRA_FRAMES.flatMap((n) => { const p = own[n]; return p ? [[n, at(p)]] : []; }));
  return Object.keys(out).length ? out : undefined;
}
