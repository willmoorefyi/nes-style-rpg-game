/**
 * Pass ID / IA: the display scale of a card picture in its image area (the twin of `fit_scale` in
 * assets-src/gen/portrait_cut.py): a uniform fit, at most 2. A picture is drawn linear from its source size.
 */
export interface PortraitSize { w: number; h: number }

export function portraitScale(f: PortraitSize, areaW: number, areaH: number): number {
  return Math.min(2, areaW / f.w, areaH / f.h);
}
