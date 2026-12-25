/**
 * Pass CG-5 (docs/CLASSIC_GAPS_PLAN.md 8): the cutscene `music` step plays its track through the host's `music`; a
 * host without it skips the step; the registry refuses a music step without a track; the bridge cutscene plays the
 * opening theme (the original's bridge scene).
 */
import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { CutsceneManager, type CutsceneScript } from '../../src/systems/CutsceneManager.js';
import { CUTSCENE_STEP_TYPES } from '../../src/systems/CutsceneManager.js';
import { GameFlags } from '../../src/core/GameFlags.js';

const deps = () => ({ showDialog: vi.fn().mockResolvedValue(undefined), flags: new GameFlags(), party: [] });

describe('CG-5: the cutscene music step', () => {
  it('is a known step type and plays its track', async () => {
    expect(CUTSCENE_STEP_TYPES).toContain('music');
    const music = vi.fn();
    await new CutsceneManager({ ...deps(), music }).play([{ type: 'music', track: 'opening' }] as CutsceneScript);
    expect(music).toHaveBeenCalledWith('opening');
  });

  it('a host without music skips it and goes on', async () => {
    const d = deps();
    await new CutsceneManager(d).play([{ type: 'music', track: 'opening' }, { type: 'dialog', text: 'Hi' }] as CutsceneScript);
    expect(d.showDialog).toHaveBeenCalledWith('Hi');
  });

  it('the bridge cutscene plays the opening theme', () => {
    const scripts = parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as Array<{ id: string; steps: Array<{ type: string; track?: string }> }>;
    const bridge = scripts.find((s) => s.id === 'a1_bridge_finished')!;
    expect(bridge.steps.some((s) => s.type === 'music' && s.track === 'opening')).toBe(true);
  });
});
