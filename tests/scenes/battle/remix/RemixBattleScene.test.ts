/**
 * The Remix battle scene (docs/REMIX_ATB_CORE_PLAN.md 3, acceptance B1b.1 to B1b.3): a menu takes input while an
 * action plays; battle time stops in a list or on a cursor and not on the root menu; the cycle key and Pause; every
 * action is presented inside its stage time; a lost turn, Run, a boss's phase line, the victory; the layout of the
 * gauges and the log; and which scene the battle trigger opens.
 */
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { RemixBattleScene } from '../../../../src/scenes/battle/remix/RemixBattleScene.js';
import { GAUGE } from '../../../../src/scenes/battle/remix/remixGauges.js';
import { LOG_FONT, LOG_LINES, LOG_PITCH, logLine } from '../../../../src/scenes/battle/remix/remixLog.js';
import { BattleScene } from '../../../../src/scenes/BattleScene.js';
import { glyphWidth } from '../../../../src/scenes/battle/battleMessageUtils.js';
import { BATTLE_MESSAGE_HEIGHT, PANEL_FONT } from '../../../../src/scenes/battle/BattleSceneTypes.js';
import { BattleTrigger } from '../../../../src/systems/BattleTrigger.js';
import type { Game } from '../../../../src/core/Game.js';
import type { Opening } from '../../../../src/battle/openingRound.js';
import { Inventory } from '../../../../src/entities/Inventory.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../../src/data/remix/remixBattle.js';
import { ENEMIES, SPELLS, enemyCopy } from '../../../helpers/balanceData.js';
import { mulberry32 } from '../../../helpers/battlePolicies.js';
import { atbRules } from '../../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../../helpers/remixKits.js';
import { createMockBattleSceneDeps, createMockGame } from '../../../helpers/testUtils.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

interface Opts { opening?: Opening; canRun?: boolean; enemyHp?: Record<number, number>; before?: (party: ReturnType<typeof remixParty>) => void }
function setup(enemies: string[], o: Opts = {}) {
  let pressed: string | null = null;
  const input = { isPressed: vi.fn(() => false), isJustPressed: vi.fn((a: string) => a === pressed) };
  const deps = createMockBattleSceneDeps(input as never);
  const party = remixParty('R', 2);
  o.before?.(party);
  const scene = new RemixBattleScene(deps, { party, enemies: enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)), spells: SPELLS,
    inventory: new Inventory(), opening: o.opening ?? 'first', canRun: o.canRun ?? false, rng: mulberry32(5), atb: atbRules(),
    ...(o.enemyHp ? { enemyHp: o.enemyHp } : {}) });
  scene.enter();
  /** `n` frames; `key` is pressed on the first. */
  const step = (key: string | null = null, n = 1): void => {
    for (let i = 0; i < n; i++) { pressed = i === 0 ? key : null; scene.update(1); }
    pressed = null;
  };
  const ended = () => (deps.events.emit as ReturnType<typeof vi.fn>).mock.calls.find((c) => c[0] === 'battleEnd')?.[1];
  step('confirm');   // skip the intro
  return { scene, deps, party, step, ended };
}
const time = (s: RemixBattleScene): number => s.battle.clock.time;

describe('menus while actions play', () => {
  it('the next hero\'s menu opens and takes input while the first hero\'s action is on stage', () => {
    const { scene, step } = setup(['garland']);
    step();
    expect([scene.uiPhase, scene.menu.state, scene.menu.heroId]).toEqual(['battle', 'command', 'party_0']);
    step(null, 11);
    step('confirm');                       // Fight
    expect(scene.menu.state).toBe('target');
    step('confirm');                       // the target
    step();
    expect(scene.battle.stage?.action.actorId).toBe('party_0');
    expect(scene.presenter.playing).toBe(true);
    expect([scene.menu.state, scene.menu.heroId]).toEqual(['command', 'party_1']);
    step(null, 11);
    step('confirm');
    expect(scene.menu.state).toBe('target');
    expect(scene.presenter.playing).toBe(true);
  });

  it('battle time runs on the root menu and stops on a target cursor; the action on stage still finishes', () => {
    const { scene, step } = setup(['garland']);
    step(null, 12);
    const t0 = time(scene);
    expect(t0).toBeGreaterThan(0);
    step('confirm'); step('confirm'); step();   // party_0 fights; party_1's menu
    step(null, 11);
    step('confirm');                            // party_1's cursor
    step();
    const frozen = time(scene);
    step(null, 120);
    expect(time(scene)).toBe(frozen);
    expect(scene.presenter.playing).toBe(false);
    expect(scene.battle.stage).toBeNull();
    step('cancel');
    step(null, 5);
    expect(scene.menu.state).toBe('command');
    expect(time(scene)).toBeGreaterThan(frozen);
  });

  it('select hands the menu to the next ready hero; cancel at the root does the same', () => {
    const { scene, step } = setup(['garland']);
    step();
    expect(scene.menu.heroId).toBe('party_0');
    step('select'); step();
    expect(scene.menu.heroId).toBe('party_1');
    expect(scene.battle.ready[scene.battle.ready.length - 1]).toBe('party_0');
    step(null, 11);
    step('cancel'); step();
    expect(scene.menu.heroId).toBe('party_2');
  });

  it('Pause (start) stops everything under a banner, and lets go on the next press', () => {
    const { scene, step } = setup(['garland']);
    step(null, 5);
    step('start');
    const at = time(scene);
    step(null, 60);
    expect([scene.banner, time(scene)]).toEqual(['PAUSED', at]);
    step('start');
    step(null, 5);
    expect(scene.banner).toBeNull();
    expect(time(scene)).toBeGreaterThan(at);
  });

  it('a menu closes when its hero is no longer ready (put to sleep), and the next ready hero gets one', () => {
    const { scene, step, party } = setup(['garland']);
    step();
    party[0].statusTracker.apply('sleep');
    step(); step();
    expect(scene.menu.heroId).toBe('party_1');
  });
});

/** Play with confirm held down (Fight, the first target; then the end prompt) until the battle ends. */
function autoplay(t: ReturnType<typeof setup>, each: () => void = () => {}, max = 20000): void {
  for (let i = 0; i < max && !t.ended(); i++) { t.step('confirm'); each(); }
}

describe('the stage', () => {
  it('every action is presented inside its stage time, and its line reaches the log (no announce or result hold)', () => {
    const t = setup(['garland'], { opening: 'normal' });
    let actions = 0, late = 0, last: unknown = null;
    autoplay(t, () => {
      const on = t.scene.battle.stage?.action;
      if (on && on !== last) { last = on; actions++; }
      if (on && t.scene.presenter.playing && !t.scene.presenter.presented && t.scene.presenter.frame >= Math.round(on.seconds * 60) - 1) late++;
    });
    expect(actions).toBeGreaterThan(5);
    expect(late).toBe(0);
    expect(t.scene.actions).toBe(actions);
    expect(t.ended()).toMatchObject({ victory: true, escaped: false });
  });

  it('a won battle: the victory line with the XP share, the end prompt, then battleEnd; no level-up line in the battle', () => {
    const t = setup(['goblin']);
    const seen = new Set<string>();
    autoplay(t, () => { if (t.scene.banner) seen.add(t.scene.banner); for (const l of t.scene.logLines) seen.add(l); });
    expect([...seen].some((l) => /^Victory! \d+ XP each, \d+ Gold\.$/.test(l))).toBe(true);
    expect([...seen].some((l) => /Level/.test(l))).toBe(false);
    expect(t.ended().xpReward).toBeGreaterThan(0);
    expect((t.deps.events.emit as ReturnType<typeof vi.fn>).mock.calls.some((c) => c[0] === 'battleVictory')).toBe(true);
  });

  it('a lost turn plays as a short beat with its word in the log', () => {
    const t = setup(['garland'], { before: (party) => party[0].statusTracker.apply('sleep') });
    let line: string | undefined;
    for (let i = 0; i < 200 && !line; i++) { t.step(); line = t.scene.logLines.find((l) => l.includes('Asleep')); }
    expect(line).toMatch(new RegExp(`^${t.party[0].name} Asleep`));
  });

  it('Run in a first strike: the party runs off, then the battle ends as an escape', () => {
    const t = setup(['goblin', 'goblin'], { canRun: true });
    t.step(null, 12);
    for (const key of ['down', 'down', 'down', 'confirm']) t.step(key);
    const phases = new Set<string>();
    for (let i = 0; i < 600 && !t.ended(); i++) { t.step(t.scene.uiPhase === 'end' ? 'confirm' : null); phases.add(t.scene.uiPhase); }
    expect(phases.has('escaping')).toBe(true);
    expect(t.ended()).toMatchObject({ victory: false, escaped: true });
  });

  it('a boss\'s phase line shows as a banner with battle time stopped, after the action that brought it on', () => {
    const t = setup(['garland'], { enemyHp: { 0: 0.76 } });
    let shownAt = -1, moved = false;
    autoplay(t, () => {
      if (t.scene.banner !== 'Garland\'s attacks grow fiercer!') return;
      if (shownAt < 0) shownAt = time(t.scene); else if (time(t.scene) !== shownAt) moved = true;
    }, 4000);
    expect(shownAt).toBeGreaterThan(0);
    expect(moved).toBe(false);
  });
});

describe('layout', () => {
  it('each gauge sits inside its row of the party panel (five rows), under the HP bar', () => {
    const { scene } = setup(['garland']);
    const panel = scene.partyPanel;
    expect(scene.gaugeBars.bars.length).toBe(5);
    expect(GAUGE.y + GAUGE.height).toBeLessThanOrEqual(PANEL_FONT);
    expect(PANEL_FONT).toBeLessThanOrEqual(panel.rowHeight);
    panel.rows.forEach((row, i) => {
      expect(scene.gaugeBars.bars[i].parent).toBe(row.root);
      expect(row.root.y + PANEL_FONT).toBeLessThanOrEqual(panel.window.contentY + panel.window.contentHeight);
    });
  });

  it('the log\'s three lines fit the message window, and the longest line fits its width', () => {
    const { scene } = setup(['garland']);
    expect(LOG_LINES * LOG_PITCH).toBeLessThanOrEqual(BATTLE_MESSAGE_HEIGHT - 24);
    const long = logLine({ actorId: 'enemy_0', actorName: 'Drowned Sovereign B', actionType: 'magic', spellName: 'LIT3', targetId: 'party_1',
      targetName: 'arquebusier1' }, [{ text: 'Drowned Sovereign B casts LIT3!' }, { text: 'arquebusier1 takes 9999 damage!' }], scene.logView.widthPx);
    scene.logView.add(long);
    expect(long).toContain('9999');
    expect(long.length * glyphWidth(LOG_FONT)).toBeLessThanOrEqual(scene.logView.widthPx);
    expect(scene.logLines).toEqual([long]);
  });
});

describe('which scene the battle trigger opens', () => {
  async function opened(ids: string[]): Promise<unknown> {
    const game = createMockGame();
    game.data.loadEnemies.mockResolvedValue(ENEMIES.map((e) => structuredClone(e)));
    game.data.loadSpells.mockResolvedValue(SPELLS);
    Object.assign(game.party, { all: remixParty('R', 8) });
    await new BattleTrigger(game as unknown as Game, { ensure: async () => {} }).triggerBattle(ids);
    return game.scenes.register.mock.calls.find((c: unknown[]) => c[0] === 'battle')?.[1];
  }

  it('Remix with the ATB rules loaded: the Remix scene; a fight with a form chain (Chaos) keeps the classic scene', async () => {
    expect(await opened(['goblin'])).toBeInstanceOf(RemixBattleScene);
    expect(await opened(['chaos'])).toBeInstanceOf(BattleScene);
  });

  it('Classic: the classic scene', async () => {
    RemixWorld.apply('classic');
    try { expect(await opened(['goblin'])).toBeInstanceOf(BattleScene); } finally { RemixWorld.apply('remix'); }
  });
});
