/**
 * The field side of a cutscene's staging steps (CS-L351, src/systems/cutsceneStage.ts): cutscene-only actors (field
 * sheets drawn as NPCs, never saved, never talked to), walks of actors and map NPCs cell by cell with their walk
 * frames and a camera shake per footstep, and patch overlays held out of view. `clear()` ends it all when the
 * cutscene ends (or the map changes): the actors go, every hold is released, an unfinished walk resolves.
 */
import type { Container } from 'pixi.js';
import type { NPC } from '../../entities/NPC.js';
import type { MapRenderer } from '../../rendering/MapRenderer.js';
import type { StageDeps } from '../../systems/cutsceneStage.js';

export interface FieldActorsHost {
  world: () => Container | null;
  /** A drawn NPC for an actor (MapLoader.createNpc of a talk-free def). */
  make: (id: string, sprite: string, x: number, y: number) => NPC;
  npcs: () => readonly NPC[];
  tilemap: () => MapRenderer | null;
  shake: (ms: number, px?: number) => void;
}

interface Walk { npc: NPC; path: readonly [number, number][]; i: number; frames: number; onStep: () => void; done: () => void }

/** Frames of the field loop per ms (dt counts 60 Hz frames). */
const FRAMES_PER_MS = 60 / 1000;
const DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] } as const;

export class FieldActors {
  private readonly actors = new Map<string, NPC>();
  private walks: Walk[] = [];
  private readonly held = new Set<string>();

  constructor(private readonly host: FieldActorsHost) {}

  /** The StageDeps a field cutscene plays its staging steps through. */
  deps(): StageDeps {
    return {
      spawnActor: (id, sprite, x, y, facing) => this.spawn(id, sprite, x, y, facing),
      walkNpc: (id, path, stepMs, onStep) => this.walk(id, path, stepMs, onStep),
      removeActor: (id) => this.remove(id),
      shake: (ms, px) => this.host.shake(ms, px),
      patchView: (patch, hidden) => this.patchView(patch, hidden),
    };
  }

  /** The actors on the field now (for tests and the depth sort). */
  get live(): readonly NPC[] { return [...this.actors.values()]; }

  private spawn(id: string, sprite: string, x: number, y: number, facing?: keyof typeof DIRS): void {
    this.remove(id);
    const npc = this.host.make(id, sprite, x, y);
    if (facing) npc.faceToward(x + DIRS[facing][0], y + DIRS[facing][1]);
    this.actors.set(id, npc);
    this.host.world()?.addChild(npc.sprite);
  }

  private remove(id: string): void {
    const npc = this.actors.get(id);
    if (!npc) return;
    this.actors.delete(id);
    npc.sprite.parent?.removeChild(npc.sprite);
    npc.sprite.destroy();
  }

  private walk(id: string, path: readonly [number, number][], stepMs: number, onStep: () => void): Promise<void> {
    const npc = this.actors.get(id) ?? this.host.npcs().find((n) => n.id === id);
    if (!npc) {
      console.error(`Cutscene npc_walk: no actor or NPC ${id} on this map`);
      return Promise.resolve();
    }
    return new Promise<void>((done) => {
      this.walks.push({ npc, path, i: 0, frames: stepMs * FRAMES_PER_MS, onStep, done });
    });
  }

  private patchView(patch: string, hidden: boolean): void {
    const held = this.host.tilemap()?.heldPatches;
    if (!held) { console.error(`Cutscene patch_view ${patch}: this map draws no patches`); return; }
    if (hidden) { held.add(patch); this.held.add(patch); } else { held.delete(patch); this.held.delete(patch); }
  }

  /** One field frame: the walks step on and the actors animate. */
  update(dt: number): void {
    for (const w of this.walks) {
      if (w.npc.moving) continue;
      while (w.i < w.path.length && w.path[w.i][0] === w.npc.tileX && w.path[w.i][1] === w.npc.tileY) w.i++;
      if (w.i >= w.path.length) continue;
      const [x, y] = w.path[w.i++];
      w.onStep();
      w.npc.stepTo(x, y, w.frames);
    }
    const ended = this.walks.filter((w) => !w.npc.moving && w.i >= w.path.length);
    this.walks = this.walks.filter((w) => !ended.includes(w));
    for (const n of this.actors.values()) n.update(dt, () => false);
    for (const w of this.walks) if (w.npc.moving && !this.actors.has(w.npc.id)) w.npc.update(dt, () => false);   // a map NPC
    for (const w of ended) w.done();
  }

  /** The cutscene ended (or the map changed): actors gone, holds released, walks resolved where they stand. */
  clear(): void {
    for (const id of [...this.actors.keys()]) this.remove(id);
    const held = this.host.tilemap()?.heldPatches;
    for (const p of this.held) held?.delete(p);
    this.held.clear();
    const walks = this.walks;
    this.walks = [];
    for (const w of walks) w.done();
  }
}
