import { describe, it, expect, vi } from 'vitest';
import { Texture, TextureSource } from 'pixi.js';
import { OpeningSequence, DIM_TINT, playOpening } from '../../src/scenes/partyCreation/OpeningSequence.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { CutsceneRegistry } from '../../src/systems/CutsceneRegistry.js';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

const texture = (): Texture => new Texture({ source: new TextureSource({ width: 1920, height: 1080 }) });

describe('U16: the opening dims its first backdrop', () => {
  it("backdrop('dark_forest', { dim: 0.35 }) lays a black overlay of alpha 0.65 over a cool-tinted sprite", async () => {
    const load = vi.fn(async () => texture());
    const opening = new OpeningSequence(load);
    await opening.showBackdrop('dark_forest', { dim: 0.35 });
    expect(load).toHaveBeenCalledWith('assets/backgrounds/dark_forest.webp');
    expect(opening.backdropDimAlpha).toBeCloseTo(0.65, 5);
    const sprite = opening.layer.children[0].children[0] as unknown as { tint: number };
    expect(sprite.tint).toBe(DIM_TINT);
  });

  it("backdrop('grassland') adds no overlay and no tint", async () => {
    const opening = new OpeningSequence(async () => texture());
    await opening.showBackdrop('dark_forest', { dim: 0.35 });
    await opening.showBackdrop('grassland');
    expect(opening.backdropDimAlpha).toBe(0);
    expect(opening.layer.children[0].children).toHaveLength(1);
    const sprite = opening.layer.children[0].children[0] as unknown as { tint: number };
    expect(sprite.tint).toBe(0xffffff);
  });

  it("the cutscene's backdrop step hands its dim to the opening's backdrop", async () => {
    const backdrop = vi.fn(async () => undefined);
    await playOpening({
      showDialog: async () => undefined, fadeOut: async () => undefined, fadeIn: async () => undefined,
      backdrop, flags: new GameFlags(), party: [],
    }, [{ type: 'backdrop', image: 'dark_forest', dim: 0.35 }, { type: 'backdrop', image: null }]);
    expect(backdrop).toHaveBeenNthCalledWith(1, 'dark_forest', { dim: 0.35 });
  });
});

describe('the opening plays a music step (docs/MUSIC_PLAN.md 14)', () => {
  const quiet = { showDialog: async () => undefined, fadeOut: async () => undefined, fadeIn: async () => undefined, backdrop: async () => undefined };

  it('a music step goes to the host\'s music hook, in order with the lines', async () => {
    const log: string[] = [];
    await playOpening({
      ...quiet, showDialog: async (text) => { log.push(`say ${text}`); }, music: (track) => { log.push(`music ${track}`); },
      flags: new GameFlags(), party: [],
    }, [{ type: 'music', track: 'sad' }, { type: 'dialog', text: 'one' }, { type: 'music', track: 'tension' }, { type: 'dialog', text: 'two' }]);
    expect(log).toEqual(['music sad', 'say one', 'music tension', 'say two']);
  });

  it('a host without the hook skips the step', async () => {
    const said: string[] = [];
    await playOpening({ ...quiet, showDialog: async (text) => { said.push(text); }, flags: new GameFlags(), party: [] },
      [{ type: 'music', track: 'sad' }, { type: 'dialog', text: 'one' }]);
    expect(said).toEqual(['one']);
  });

  it('OpeningSequence.play plays the real opening\'s cue through the audio host and leaves it playing at the end', async () => {
    const loadYaml = async <T>(path: string): Promise<T> => parse(readFileSync(path, 'utf-8')) as T;
    await CutsceneRegistry.init({ loadYaml } as unknown as Parameters<typeof CutsceneRegistry.init>[0]);
    const audio = { playMusic: vi.fn(async () => undefined), stopMusic: vi.fn() };
    const opening = new OpeningSequence(async () => texture());
    // the fades run on animation frames and the clock: both faked (node has no requestAnimationFrame)
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'performance'] });
    vi.stubGlobal('requestAnimationFrame', (cb: () => void) => setTimeout(cb, 16));
    let done = false;
    void opening.play(new GameFlags(), [], (t) => t, audio).then(() => { done = true; });
    // confirm is tapped every other frame until the opening ends (bounded: its three lines and 2.8 s of fades)
    let frame = 0;
    const input = { isJustPressed: (a: string) => a === 'confirm' && frame % 2 === 0, isPressed: () => false, holdOff: vi.fn() };
    try {
      for (; frame < 4000 && !done; frame++) {
        opening.update(1 / 60, input as unknown as Parameters<OpeningSequence['update']>[1]);
        await vi.advanceTimersByTimeAsync(16);
      }
    } finally {
      vi.unstubAllGlobals();
      vi.useRealTimers();
    }
    expect(done).toBe(true);
    expect(audio.playMusic.mock.calls).toEqual([['sad']]);
    expect(audio.stopMusic).not.toHaveBeenCalled();
  });

  it('a failing track is logged and the opening goes on', async () => {
    const error = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const steps = [{ type: 'music' as const, track: 'sad' }];
    const reg = vi.spyOn(CutsceneRegistry, 'get').mockReturnValue(steps);
    try {
      await new OpeningSequence(async () => texture()).play(new GameFlags(), [], (t) => t, { playMusic: async () => { throw new Error('no file'); } });
      await Promise.resolve();
      expect(error).toHaveBeenCalledWith('Opening music sad failed:', expect.any(Error));
    } finally {
      reg.mockRestore();
      error.mockRestore();
    }
  });
});
