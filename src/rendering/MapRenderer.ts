import type { Container } from 'pixi.js';
import type { Camera } from './Camera.js';
import type { RoomTextures } from '../scenes/exploration/FieldRooms.js';

/** What ExplorationScene needs from a map renderer (legacy tiles or baked 2x chunks). */
export interface MapRenderer {
  /** Drawn under the characters. */
  readonly container: Container;
  /** Drawn over the characters (roof ridges, tree crowns); absent for legacy tile maps. */
  readonly aboveContainer?: Container;
  /** PT3-R1: the rooms' roof overlays and door frames (baked maps only; FieldRooms draws them). */
  readonly roomTextures?: RoomTextures;
  setCamera(camera: Camera): void;
  render(): void;
  /** Streamed baked maps: resolves once the chunks in view are drawn (absent: nothing to wait for). */
  ready?(): Promise<void>;
  markDirty(): void;
  /** CS-L351: baked maps only: the patch ids drawn as off whatever their flags (a cutscene's `patch_view`). */
  readonly heldPatches?: Set<string>;
  readonly width: number;
  readonly height: number;
}
