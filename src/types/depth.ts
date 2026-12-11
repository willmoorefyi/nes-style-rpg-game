/** Depth layers under a chasm (playtest fix 2, CS-L150; assets-src/tools/depth_bake.py): the void cells inside
 *  `rects` are clear in the compiled chunks, and the field draws `layers` (far to near) under the map there, each
 *  tiled and moving with `factor` of the map's motion (0 < factor < 1: a smaller factor lies deeper). */
export interface DepthLayerArt {
  /** The layer image, an asset path (`assets/sprites/depth/<name>.png`). */
  image: string;
  factor: number;
}

export interface DepthArt {
  /** Inclusive cell rects [x0, y0, x1, y1] the layers fill. */
  rects: [number, number, number, number][];
  layers: DepthLayerArt[];
}

/** `BakedMapArt` fields of the depth layers. */
export interface BakedDepthArt {
  depth?: DepthArt;
}
