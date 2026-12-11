/** Pure maths of the depth layers (types/depth.ts; no PixiJS): where a layer's tiled texture sits for a camera. */

/** A depth rect's area in world px (inclusive cell rect -> [x, y, w, h]). */
export function depthRectPx(rect: readonly [number, number, number, number], tile: number): [number, number, number, number] {
  const [x0, y0, x1, y1] = rect;
  return [x0 * tile, y0 * tile, (x1 - x0 + 1) * tile, (y1 - y0 + 1) * tile];
}

/**
 * The texture offset (world px, along one axis) of a layer moving with `factor` of the map's motion, for the camera's
 * view centre `camCenter` and the rect's centre `rectCenter`: the layer drifts by (1 - factor) of the camera's travel
 * against the map, so on screen it moves `factor` as far as the rock. Snapped to whole art px (`scale` world px per
 * art px), so the layer never draws between pixels; 0 while the camera is centred on the rect.
 */
export function depthOffset(camCenter: number, rectCenter: number, factor: number, scale: number): number {
  const art = Math.round(((camCenter - rectCenter) * (1 - factor)) / scale);
  return art === 0 ? 0 : art * scale;   // never -0
}

/** True when a world-px rect [x, y, w, h] overlaps the view [vx, vy, vw, vh]. */
export function depthInView(r: readonly number[], v: readonly number[]): boolean {
  return r[0] < v[0] + v[2] && r[0] + r[2] > v[0] && r[1] < v[1] + v[3] && r[1] + r[3] > v[1];
}
