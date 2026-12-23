/** The scene contract and the asset manifest (split out of types/index.ts by pass TD, docs/TECH_DEBT_PLAN.md W4; index.ts re-exports it). */
import type { Container } from 'pixi.js';

export interface Scene {
  readonly container: Container;
  /** When true, `SceneManager.push` leaves the scene below visible (an overlay such as the inn). */
  readonly transparent?: boolean;
  enter(): void | Promise<void>;
  update(dt: number): void;
  exit(): void | Promise<void>;
  onPause?(): void;
  onResume?(): void;
}

export interface AssetManifest {
  bundles: Array<{
    name: string;
    assets: Array<{ alias: string; src: string }>;
  }>;
}

/** The scenes registered by name: main.ts's, and the two BattleTrigger registers for a fight. */
export const SCENE_NAMES = [
  'title', 'modeSelect', 'partyCreation', 'exploration', 'status', 'fieldMenu', 'itemMenu', 'equip', 'fieldMagic',
  'fieldOrder', 'fieldLeader', 'saveMenu', 'loadMenu', 'boosts', 'config', 'bestiary', 'debugMenu', 'debugSandbox',
  'mode7Pilot', 'battle', 'gameover',
] as const;

/** A name `SceneManager` takes: a registered scene, or a temporary one (`_shop_<id>`, `_clinic`, `_purchase`). */
export type SceneName = (typeof SCENE_NAMES)[number] | `_${string}`;
