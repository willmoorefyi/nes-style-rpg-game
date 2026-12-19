/**
 * Pass ID: the display scale of a weapon picture in the card's image area (the twin of `fit_scale` in
 * assets-src/gen/weapon_portrait.py). The pixel page is stored at one px per art px and drawn at a whole number of
 * display px per art px (so every art pixel is the same size), at most twice the sheet's own; the soft page is drawn
 * at a uniform fit, at most 2.
 */
export interface PortraitSize { page: 'px' | 'soft'; w: number; h: number; artPx: number }

export function portraitScale(f: PortraitSize, areaW: number, areaH: number): number {
  const fit = Math.min(areaW / f.w, areaH / f.h);
  if (f.page === 'px') return Math.max(1, Math.min(2 * f.artPx, Math.floor(fit)));
  return Math.min(2, fit);
}
