/**
 * Staging steps of a field cutscene (CS-L351, the classic playtest of 2026-12-12: the giant of the tunnel stands up,
 * walks to his niche with the ground shaking under each step, and lies down asleep). Pure: no PixiJS; the field host
 * implements StageDeps (src/scenes/exploration/FieldActors.ts). What a cutscene stages is drawing only and lasts only
 * while it plays; where things end up after it is the flags' (an NPC's showIf / hideIf, a patch's flag), so a save
 * taken afterwards loads them in their place.
 *
 *  - `actor {npc, sprite, x, y, facing?}`: a cutscene-only figure (a field sheet), gone when the cutscene ends.
 *  - `npc_walk {npc, path: [[x, y], ...], stepMs?, shake?: {ms, px?}}`: an actor or a map NPC walks the path cell by
 *    cell (each 4-adjacent to the one before) with its walk frames, `stepMs` a step (default 300); with `shake`,
 *    the view jolts at every footstep (src/rendering/cameraShake.ts).
 *  - `actor_remove {npc}`: the actor leaves at once.
 *  - `shake {duration, px?}`: one camera shake.
 *  - `patch_view {patch, hidden}`: keep a patch overlay out of view (hidden: true) whatever its flag, or let it show
 *    again (false); every hold is released when the cutscene ends.
 */

export type StageStepType = 'actor' | 'npc_walk' | 'actor_remove' | 'shake' | 'patch_view';
export const STAGE_STEP_TYPES: readonly StageStepType[] = ['actor', 'npc_walk', 'actor_remove', 'shake', 'patch_view'];

type Facing = 'up' | 'down' | 'left' | 'right';

/** The fields of the staging steps (on CutsceneStep). */
export interface StageStepFields {
  npc?: string;
  sprite?: string;
  path?: [number, number][];
  stepMs?: number;
  shake?: { ms: number; px?: number };
  patch?: string;
  hidden?: boolean;
  px?: number;
}

export interface StageStep extends StageStepFields {
  type: string;
  x?: number;
  y?: number;
  facing?: Facing;
  duration?: number;
}

/** What the field gives the staging steps; a host without one logs and the cutscene goes on. */
export interface StageDeps {
  spawnActor?: (id: string, sprite: string, x: number, y: number, facing?: Facing) => void;
  /** Walk `id` along `path`; resolves when it stands on the last cell. `onStep` is called as each step starts. */
  walkNpc?: (id: string, path: readonly [number, number][], stepMs: number, onStep: () => void) => Promise<void>;
  removeActor?: (id: string) => void;
  shake?: (ms: number, px?: number) => void;
  patchView?: (patch: string, hidden: boolean) => void;
}

/** The default pace of a cutscene walk (ms a step): NPC.WALK_FRAMES at 60 Hz. */
export const STAGE_STEP_MS = 300;

const isCell = (c: unknown): c is [number, number] =>
  Array.isArray(c) && c.length === 2 && c.every((v) => Number.isInteger(v));
const positive = (v: unknown): boolean => typeof v === 'number' && Number.isFinite(v) && v > 0;

/** Why a staging step can't be played, or null (CutsceneRegistry drops the script). */
export function stageProblem(step: StageStep): string | null {
  const needNpc = typeof step.npc !== 'string' || !step.npc;
  switch (step.type) {
    case 'actor':
      if (needNpc || typeof step.sprite !== 'string' || !step.sprite) return 'an actor needs npc and sprite';
      if (!Number.isInteger(step.x) || !Number.isInteger(step.y)) return 'an actor needs x and y';
      return null;
    case 'npc_walk': {
      if (needNpc) return 'an npc_walk needs npc';
      const path = step.path;
      if (!Array.isArray(path) || !path.length || !path.every(isCell)) return 'an npc_walk needs a path of [x, y] cells';
      for (let i = 1; i < path.length; i++) {
        if (Math.abs(path[i][0] - path[i - 1][0]) + Math.abs(path[i][1] - path[i - 1][1]) !== 1) {
          return `npc_walk path cell ${i} is not one step from the one before`;
        }
      }
      if (step.stepMs !== undefined && !positive(step.stepMs)) return 'npc_walk stepMs must be > 0';
      if (step.shake !== undefined && !positive(step.shake?.ms)) return 'npc_walk shake needs ms > 0';
      return null;
    }
    case 'actor_remove':
      return needNpc ? 'an actor_remove needs npc' : null;
    case 'shake':
      return positive(step.duration) ? null : 'a shake needs a duration > 0';
    case 'patch_view':
      if (typeof step.patch !== 'string' || !step.patch || typeof step.hidden !== 'boolean') {
        return 'a patch_view needs patch and hidden (true / false)';
      }
      return null;
    default:
      return null;
  }
}

/** Play one staging step through `deps` (a missing dep logs once per step and is skipped). */
export async function playStageStep(step: StageStep, deps: StageDeps): Promise<void> {
  const missing = (what: string) => console.error(`Cutscene ${step.type} skipped: this host has no ${what}`);
  switch (step.type) {
    case 'actor':
      if (deps.spawnActor) deps.spawnActor(step.npc!, step.sprite!, step.x!, step.y!, step.facing);
      else missing('actors');
      return;
    case 'npc_walk': {
      if (!deps.walkNpc) { missing('NPC walks'); return; }
      const shake = step.shake;
      await deps.walkNpc(step.npc!, step.path!, step.stepMs ?? STAGE_STEP_MS, () => {
        if (shake) deps.shake?.(shake.ms, shake.px);
      });
      return;
    }
    case 'actor_remove':
      if (deps.removeActor) deps.removeActor(step.npc!);
      else missing('actors');
      return;
    case 'shake':
      if (deps.shake) deps.shake(step.duration!, step.px);
      else missing('camera shake');
      return;
    case 'patch_view':
      if (deps.patchView) deps.patchView(step.patch!, step.hidden!);
      else missing('patch view');
      return;
  }
}
