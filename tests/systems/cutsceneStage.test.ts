/**
 * CS-L351: the staging steps of a field cutscene (src/systems/cutsceneStage.ts, played by CutsceneManager through
 * StageDeps; the field host FieldActors.ts), and the giant's feast in the tunnel that uses them.
 */
import { describe, it, expect, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Texture } from 'pixi.js';
import { CutsceneManager, type CutsceneStep } from '../../src/systems/CutsceneManager.js';
import { scriptProblem } from '../../src/systems/CutsceneRegistry.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { NPC } from '../../src/entities/NPC.js';
import { FieldActors } from '../../src/scenes/exploration/FieldActors.js';
import type { StageDeps } from '../../src/systems/cutsceneStage.js';
import { TILE_SIZE } from '../../src/core/LayoutConstants.js';

const frames = () => ({ frames: Array.from({ length: 4 }, () => Array.from({ length: 7 }, () => Texture.WHITE)),
  frameHeight: 96, walkSequence: [1, 2, 3, 4, 5, 6], walkPhases: 3 });
const makeNpc = (id: string, sprite: string, x: number, y: number) =>
  new NPC({ id, sprite, x, y, dialog: [] }, Texture.WHITE, frames());

function field(npcs: NPC[] = []) {
  const world = new Container();
  const held = new Set<string>();
  const shake = vi.fn();
  const actors = new FieldActors({ world: () => world, make: makeNpc, npcs: () => npcs,
    tilemap: () => ({ heldPatches: held }) as never, shake });
  return { world, held, shake, actors };
}

/** Run the field frames until `p` settles (at most `max` frames). */
async function frames60(actors: FieldActors, p: Promise<void>, max = 2000): Promise<number> {
  let done = false;
  void p.then(() => { done = true; });
  let n = 0;
  while (!done && n < max) { actors.update(1); n++; await Promise.resolve(); }
  return n;
}

describe('staging steps: validation (CutsceneRegistry.scriptProblem)', () => {
  it('accepts well-formed steps', () => {
    expect(scriptProblem([
      { type: 'actor', npc: 'a', sprite: 'giant', x: 1, y: 2, facing: 'left' },
      { type: 'npc_walk', npc: 'a', path: [[2, 2], [2, 3]], stepMs: 400, shake: { ms: 200, px: 4 } },
      { type: 'actor_remove', npc: 'a' },
      { type: 'shake', duration: 300 },
      { type: 'patch_view', patch: 'p', hidden: true },
    ] as CutsceneStep[])).toBeNull();
  });

  it.each([
    [{ type: 'actor', npc: 'a', x: 1, y: 2 }, /npc and sprite/],
    [{ type: 'actor', npc: 'a', sprite: 's', x: 1 }, /x and y/],
    [{ type: 'npc_walk', npc: 'a', path: [] }, /path/],
    [{ type: 'npc_walk', npc: 'a', path: [[1, 1], [3, 1]] }, /not one step/],
    [{ type: 'npc_walk', npc: 'a', path: [[1, 1]], shake: { ms: 0 } }, /shake/],
    [{ type: 'actor_remove' }, /needs npc/],
    [{ type: 'shake' }, /duration/],
    [{ type: 'patch_view', patch: 'p' }, /hidden/],
  ])('refuses %j', (step, why) => {
    expect(scriptProblem([step] as unknown as CutsceneStep[])).toMatch(why);
  });
});

describe('staging steps: CutsceneManager plays them through StageDeps', () => {
  it('passes each step to its dep, and the walk shakes at every footstep', async () => {
    const calls: string[] = [];
    const deps: StageDeps = {
      spawnActor: (id, s, x, y, f) => calls.push(`spawn ${id} ${s} ${x},${y} ${f}`),
      walkNpc: async (id, path, ms, onStep) => { calls.push(`walk ${id} ${path.length} ${ms}`); for (const _ of path) onStep(); },
      removeActor: (id) => calls.push(`remove ${id}`),
      shake: (ms, px) => calls.push(`shake ${ms} ${px}`),
      patchView: (p, h) => calls.push(`patch ${p} ${h}`),
    };
    await new CutsceneManager({ showDialog: async () => {}, flags: new GameFlags(), party: [], ...deps }).play([
      { type: 'patch_view', patch: 'sleeps', hidden: true },
      { type: 'actor', npc: 'g', sprite: 'giant', x: 5, y: 5, facing: 'left' },
      { type: 'npc_walk', npc: 'g', path: [[4, 5], [3, 5]], shake: { ms: 200, px: 5 } },
      { type: 'actor_remove', npc: 'g' },
      { type: 'shake', duration: 400 },
      { type: 'patch_view', patch: 'sleeps', hidden: false },
    ]);
    expect(calls).toEqual(['patch sleeps true', 'spawn g giant 5,5 left', 'walk g 2 300', 'shake 200 5', 'shake 200 5',
      'remove g', 'shake 400 undefined', 'patch sleeps false']);
  });

  it('a host without the deps logs and the cutscene goes on', async () => {
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    const flags = new GameFlags();
    await new CutsceneManager({ showDialog: async () => {}, flags, party: [] }).play([
      { type: 'actor', npc: 'g', sprite: 'giant', x: 1, y: 1 }, { type: 'set_flag', flag: 'TITAN_FED' }]);
    expect(flags.has('TITAN_FED')).toBe(true);
    expect(err).toHaveBeenCalled();
    err.mockRestore();
  });
});

describe('FieldActors (the field host)', () => {
  it('an actor walks its path cell by cell with its walk frames, a shake per step, then stands on the last cell', async () => {
    const f = field();
    const d = f.actors.deps();
    d.spawnActor!('g', 'giant', 15, 10, 'left');
    expect(f.world.children.length).toBe(1);
    const seen: string[] = [];
    const walk = d.walkNpc!('g', [[14, 10], [13, 10], [13, 9]], 500, () => {
      const n = f.actors.live[0];
      seen.push(`${n.tileX},${n.tileY}`);
      f.shake(260, 6);
    });
    const n = await frames60(f.actors, walk);
    const g = f.actors.live[0];
    expect([g.tileX, g.tileY]).toEqual([13, 9]);
    expect(g.facingDirection).toBe('up');
    expect(seen).toEqual(['15,10', '14,10', '13,10']);        // each footstep starts from the cell before
    expect(f.shake).toHaveBeenCalledTimes(3);
    expect(n).toBeGreaterThanOrEqual(3 * 30);                  // 500 ms a step = 30 frames
    expect(g.sprite.x).toBe(13 * TILE_SIZE);
  });

  it('a map NPC can be walked too; an unknown id logs and resolves', async () => {
    const npc = makeNpc('m', 'farmer', 2, 2);
    const f = field([npc]);
    await frames60(f.actors, f.actors.deps().walkNpc!('m', [[2, 3]], 300, () => {}));
    expect([npc.tileX, npc.tileY]).toEqual([2, 3]);
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    await f.actors.deps().walkNpc!('nobody', [[1, 1]], 300, () => {});
    expect(err).toHaveBeenCalled();
    err.mockRestore();
  });

  it('patch_view holds a patch out of view; clear() removes the actors and releases every hold', () => {
    const f = field();
    const d = f.actors.deps();
    d.patchView!('ert_giant_sleeps', true);
    d.spawnActor!('g', 'giant', 1, 1);
    expect(f.held.has('ert_giant_sleeps')).toBe(true);
    f.actors.clear();
    expect(f.held.size).toBe(0);
    expect(f.world.children.length).toBe(0);
    expect(f.actors.live.length).toBe(0);
  });
});

describe('the giant of the tunnel (cutscenes.yaml ert_giant_feast)', () => {
  type Step = CutsceneStep & { path?: [number, number][] };
  const all = parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as { id: string; steps: Step[] }[];
  const steps = all.find((c) => c.id === 'ert_giant_feast')!.steps;
  const map = parse(readFileSync('assets/maps/ai/giant-tunnel.yaml', 'utf-8')) as {
    patches: { id: string; flag: string; cells: number[][] }[]; npcs: { id: string; x: number; y: number; showIf?: string }[] };

  it('is a valid script', () => expect(scriptProblem(steps)).toBeNull());

  it('holds the sleeping art back while TITAN_FED is set, walks him from the throat to the niche, then shows it', () => {
    const types = steps.map((s) => s.type);
    const i = (t: string, from = 0) => types.indexOf(t as never, from);
    const hold = steps.findIndex((s) => s.type === 'patch_view' && s.hidden === true);
    const release = steps.findIndex((s) => s.type === 'patch_view' && s.hidden === false);
    expect(hold).toBeGreaterThanOrEqual(0);
    expect(hold).toBeLessThan(i('set_flag'));
    expect(i('set_flag')).toBeLessThan(i('actor'));
    expect(i('npc_walk')).toBeLessThan(i('actor_remove'));
    expect(i('actor_remove')).toBeLessThan(release);
    const walk = steps[i('npc_walk')];
    expect(walk.shake).toBeDefined();
    const actor = steps[i('actor')];
    expect([actor.x, actor.y]).toEqual([15, 10]);                         // up from where he lay (the throat)
    const sleeps = map.patches.find((p) => p.id === steps[hold].patch)!;
    expect(sleeps.flag).toBe('TITAN_FED');                                 // where he ends up follows the flag
    const end = walk.path![walk.path!.length - 1];
    expect(sleeps.cells.some(([x, y]) => x === end[0] && y === end[1])).toBe(true);
  });

  it('his walking actor has a field sheet in both field atlases (2x and the legacy 1x)', () => {
    const sprite = steps.find((s) => s.type === 'actor')!.sprite!;
    for (const f of ['assets/sprites/characters-ai.json', 'assets/sprites/characters.json']) {
      expect(Object.keys(JSON.parse(readFileSync(f, 'utf-8')).sheets), f).toContain(sprite);
    }
  });

  it('after the event his place follows TITAN_FED: the asleep NPC and both patches (a save loads him in the niche)', () => {
    expect(map.npcs.find((n) => n.id === 'ert_giant_asleep')?.showIf).toBe('TITAN_FED');
    expect(map.patches.find((p) => p.id === 'ert_giant_moved')?.flag).toBe('TITAN_FED');
  });
});
