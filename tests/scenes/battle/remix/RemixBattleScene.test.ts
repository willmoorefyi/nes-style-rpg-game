/**
 * The Remix battle scene (docs/REMIX_ATB_CORE_PLAN.md 3, acceptance B1b.1 to B1b.3): a menu takes input while an
 * action plays; battle time stops in a list or on a cursor and not on the root menu; the cycle key and Pause; every
 * action is presented inside its stage time; a lost turn, Run, a boss's phase line, the victory; the layout of the
 * gauges and the log; and which scene the battle trigger opens.
 */
import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { resetSettingsCache, setBattleMode } from '../../../../src/core/Settings.js';
import { RemixBattleScene } from '../../../../src/scenes/battle/remix/RemixBattleScene.js';
import { REAR_DX, ROW_WALK_FRAMES } from '../../../../src/scenes/battle/remix/remixRowView.js';
import { GAUGE } from '../../../../src/scenes/battle/remix/remixGauges.js';
import { LOG_FONT, LOG_LINES, LOG_PITCH, logLine } from '../../../../src/scenes/battle/remix/remixLog.js';
import { BattleScene } from '../../../../src/scenes/BattleScene.js';
import { glyphWidth } from '../../../../src/scenes/battle/battleMessageUtils.js';
import { BATTLE_MESSAGE_HEIGHT, PANEL_FONT } from '../../../../src/scenes/battle/BattleSceneTypes.js';
import { BattleTrigger } from '../../../../src/systems/BattleTrigger.js';
import type { Game } from '../../../../src/core/Game.js';
import type { Opening } from '../../../../src/battle/openingRound.js';
import { Inventory } from '../../../../src/entities/Inventory.js';
import { formChain } from '../../../../src/battle/bossForms.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../../src/data/remix/remixBattle.js';
import { ENEMIES, SPELLS, enemyCopy } from '../../../helpers/balanceData.js';
import { mulberry32 } from '../../../helpers/battlePolicies.js';
import { atbRules } from '../../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../../helpers/remixKits.js';
import { createMockBattleSceneDeps, createMockGame } from '../../../helpers/testUtils.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });
afterEach(() => { resetSettingsCache(); });   // an Active test must not leave its mode to the next test

interface Opts { forms?: boolean; promoted?: boolean | 'R'; typeHints?: string[]; opening?: Opening; canRun?: boolean; enemyHp?: Record<number, number>; before?: (party: ReturnType<typeof remixParty>) => void }
function setup(enemies: string[], o: Opts = {}) {
  let pressed: string | null = null;
  const input = { isPressed: vi.fn(() => false), isJustPressed: vi.fn((a: string) => a === pressed), holdOff: vi.fn() };
  const deps = createMockBattleSceneDeps(input as never);
  const party = o.forms ? remixParty('S', 8, 40) : o.promoted === 'R' ? remixParty('R', 5) : o.promoted ? remixParty('S', 5) : remixParty('R', 2);
  o.before?.(party);
  const foes = enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules));
  const scene = new RemixBattleScene(deps, { party, enemies: foes, spells: SPELLS,
    ...(o.forms ? { forms: formChain(foes, ENEMIES).map((e) => remixEnemy(structuredClone(e), RemixWorld.rules)) } : {}),
    inventory: new Inventory(), opening: o.opening ?? 'first', canRun: o.canRun ?? false, rng: mulberry32(5), atb: atbRules(),
    ...(o.enemyHp ? { enemyHp: o.enemyHp } : {}), ...(o.typeHints ? { typeHints: o.typeHints } : {}) });
  scene.enter();
  /** `n` frames; `key` is pressed on the first. */
  const step = (key: string | null = null, n = 1): void => {
    for (let i = 0; i < n; i++) { pressed = i === 0 ? key : null; scene.update(1); }
    pressed = null;
  };
  const ended = () => (deps.events.emit as ReturnType<typeof vi.fn>).mock.calls.find((c) => c[0] === 'battleEnd')?.[1];
  if (!o.typeHints) step('confirm');   // skip the intro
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
    for (const key of ['down', 'down', 'down', 'confirm']) t.step(key);   // Fight, Magic, Item, Run
    const phases = new Set<string>();
    for (let i = 0; i < 600 && !t.ended(); i++) { t.step(t.scene.uiPhase === 'end' ? 'confirm' : null); phases.add(t.scene.uiPhase); }
    expect(phases.has('escaping')).toBe(true);
    expect(t.ended()).toMatchObject({ victory: false, escaped: true });
  });

  it('step B4, Row (the left key since abilities step A1): the hero moves to the rear, the log says so and the turn is spent', () => {
    const t = setup(['garland']);
    t.step(null, 12);
    expect(t.scene.battle.rows.hero('party_0')).toBe('front');
    t.step('left');
    expect([t.scene.menu.state, t.scene.menu.sideCommand, t.scene.menu.commandMenu.visible]).toEqual(['side', 'row', false]);
    t.step('confirm');
    for (let i = 0; i < 400 && t.scene.battle.rows.hero('party_0') === 'front'; i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    expect(t.scene.battle.rows.hero('party_0')).toBe('rear');
    for (let i = 0; i < 200 && !t.scene.logLines.some((l) => l.endsWith(' ROW rear')); i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    expect(t.scene.logLines.some((l) => l.endsWith(' ROW rear'))).toBe(true);
  });

  it('ruling R6: a Row command walks the sprite to the rear over ROW_WALK_FRAMES inside the action\'s stage time, and it stays there when the action ends', () => {
    const t = setup(['garland']);
    const sprite = t.scene.partySprites[0];
    const home = sprite.x;                               // the warrior starts in the front: no offset
    t.step(null, 12);
    t.step('left');
    t.step('confirm');
    for (let i = 0; i < 400 && t.scene.battle.rows.hero('party_0') === 'front'; i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    expect(t.scene.battle.stage?.action.command?.type).toBe('row');
    const stageFrames = Math.round(t.scene.battle.stage!.action.seconds * 60);
    expect(stageFrames).toBe(30);                        // the lost turn's stage time, unchanged
    const xs: number[] = [sprite.x - home];
    for (let i = 0; i < stageFrames + 10; i++) { t.step(t.scene.menu.state === 'command' ? 'select' : null); xs.push(sprite.x - home); }
    expect(xs[0]).toBeGreaterThan(0);
    expect(xs[0]).toBeLessThan(REAR_DX / 4);              // no snap: the first frame is a short step
    expect(xs[Math.floor(ROW_WALK_FRAMES / 2) - 1]).toBe(REAR_DX / 2);
    for (let i = 1; i < xs.length; i++) expect(xs[i]).toBeGreaterThanOrEqual(xs[i - 1]);
    expect(xs.slice(ROW_WALK_FRAMES - 1).every((x) => x === REAR_DX)).toBe(true);   // arrived, and not put back when the stage ends
  });

  it('abilities step A1, Defend (the right key): the hero defends, the panel says DEF until its next turn, the log says so', () => {
    const t = setup(['garland']);
    t.step(null, 12);
    t.step('right');
    expect([t.scene.menu.state, t.scene.menu.sideCommand]).toEqual(['side', 'defend']);
    t.step('cancel');
    expect([t.scene.menu.state, t.scene.menu.sideCommand, t.scene.menu.commandMenu.visible]).toEqual(['command', null, true]);
    t.step('right'); t.step('left');                       // the other direction returns too
    expect(t.scene.menu.state).toBe('command');
    t.step('right'); t.step('confirm');
    const idle = (): string | null => (t.scene.menu.state === 'command' ? 'select' : null);
    for (let i = 0; i < 400 && !t.scene.battle.marks.isDefending('party_0'); i++) t.step(idle());
    expect(t.scene.battle.marks.isDefending('party_0')).toBe(true);
    t.step();
    expect(t.scene.partyPanel.rows[0].status.text).toBe('DEF');
    expect(t.scene.logLines.some((l) => l.endsWith(' DEF'))).toBe(true);
  });

  it('abilities step A4a: a warrior\'s second row is Break; it aims, strikes, logs its name and then reads "Break 2T", greyed', () => {
    const t = setup(['garland']);
    t.step(null, 12);
    expect(t.scene.menu.heroId).toBe('party_0');
    expect(t.scene.menu.abilityRow?.id).toBe('break');
    t.step('down');
    expect(t.scene.menu.commandMenu.selectedItem).toMatchObject({ label: 'Break', value: 'magic' });
    t.step('confirm');
    expect(t.scene.menu.state).toBe('target');
    t.step('confirm');
    const idle = (): string | null => (t.scene.menu.state === 'command' && t.scene.menu.heroId !== 'party_0' ? 'select' : null);
    for (let i = 0; i < 600 && !t.scene.logLines.some((l) => / Break>Garland/.test(l)); i++) t.step(idle());
    expect(t.scene.logLines.some((l) => /^\S+ Break>Garland/.test(l))).toBe(true);
    for (let i = 0; i < 900 && !(t.scene.menu.state === 'command' && t.scene.menu.heroId === 'party_0'); i++) t.step(idle());
    t.step('down');
    expect(t.scene.menu.commandMenu.selectedItem).toMatchObject({ label: 'Break 2T', enabled: false });
    t.step('confirm', 12);
    expect(t.scene.menu.state).toBe('command');           // a cooling row cannot be taken
  });

  it('abilities step A4b: a knight\'s second row is its verb and opens the list (Break, Sentinel; Cover is passive); cancel returns; Sentinel shows SENT', () => {
    const t = setup(['ogre', 'ogre'], { promoted: true });
    const idle = (): string | null => (t.scene.menu.state === 'command' && t.scene.menu.heroId !== 'party_0' ? 'select' : null);
    for (let i = 0; i < 900 && !(t.scene.menu.state === 'command' && t.scene.menu.heroId === 'party_0'); i++) t.step(idle());
    t.step(null, 12);
    expect(t.scene.menu.abilityRow).toBeNull();
    t.step('down');
    expect(t.scene.menu.commandMenu.selectedItem).toMatchObject({ label: 'Guard', value: 'magic' });
    t.step('confirm');
    expect(t.scene.menu.state).toBe('ability_ui');
    expect(t.scene.menu.stopsTime).toBe(true);
    expect(t.scene.menu.commandMenu.visible).toBe(false);
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Break', value: 'break' });
    t.step('cancel');
    expect([t.scene.menu.state, t.scene.menu.abilityMenu, t.scene.menu.commandMenu.visible]).toEqual(['command', null, true]);
    t.step('confirm', 12);
    t.step('down');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Sentinel', value: 'sentinel', enabled: true });
    t.step('confirm');
    expect(t.scene.menu.state).toBe('closed');
    for (let i = 0; i < 600 && !t.scene.battle.marks.isSentinel('party_0'); i++) t.step(idle());
    expect(t.scene.battle.marks.isSentinel('party_0')).toBe(true);
    t.step();
    expect(t.scene.partyPanel.rows[0].status.text).toBe('SENT');
    for (let i = 0; i < 300 && t.scene.logLines.length === 0; i++) t.step(idle());
    expect(t.scene.logLines.some((l) => /^\S+ Sentinel/.test(l))).toBe(true);
  });

  it('abilities step A4b: a raging berserker gets no menu; the master\'s Burst row is blocked with nothing banked and Focus counts its stacks', () => {
    const t = setup(['ogre', 'ogre', 'ogre', 'ogre'], { promoted: true });
    const at = (hero: string): void => { for (let i = 0; i < 900 && !(t.scene.menu.state === 'command' && t.scene.menu.heroId === hero); i++) t.step(t.scene.menu.state === 'command' ? 'select' : null); t.step(null, 12); };
    at('party_2');
    t.step('down');
    expect(t.scene.menu.commandMenu.selectedItem).toMatchObject({ label: 'Chi' });
    t.step('confirm');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Focus', enabled: true });
    t.step('down');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Burst -', enabled: false });
    t.step('cancel');
    at('party_1');
    t.step('down'); t.step('confirm'); t.step('down');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Rage', value: 'rage' });
    t.step('confirm');
    for (let i = 0; i < 600 && !t.scene.battle.marks.isRaging('party_1'); i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    expect(t.scene.battle.marks.isRaging('party_1')).toBe(true);
    t.step();
    expect(t.scene.partyPanel.rows[1].status.text).toBe('RAGE');
    const name = t.party[1].name, fought = (): boolean => t.scene.logLines.some((l) => l.startsWith(`${name}>`));
    for (let i = 0; i < 2500 && !fought() && !t.ended(); i++) {
      expect(t.scene.menu.heroId).not.toBe('party_1');
      t.step(t.scene.menu.state === 'command' ? 'select' : null);
    }
    expect(fought()).toBe(true);
  });

  it('abilities step A5b: the rifleman\'s Arms list offers Rounds; its own list shows four elements with the Powder cost; a pick loads it and the title counts PP down', () => {
    const t = setup(['ogre', 'ogre', 'ogre', 'ogre'], { promoted: 'R' });
    for (let i = 0; i < 900 && !(t.scene.menu.state === 'command' && t.scene.menu.heroId === 'party_1'); i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    t.step(null, 12);
    const pp = t.party[1].mp;
    t.step('down');
    expect(t.scene.menu.commandMenu.selectedItem).toMatchObject({ label: 'Arms' });
    t.step('confirm');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Steady' });
    t.step('down');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Rounds', enabled: true });
    t.step('confirm');
    expect(t.scene.menu.state).toBe('ability_ui');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Fire 4PP', value: 'fire' });
    t.step('cancel');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Steady' });   // back in the ability list
    t.step('down'); t.step('confirm'); t.step('down');
    expect(t.scene.menu.abilityMenu?.selectedItem).toMatchObject({ label: 'Ice 4PP', value: 'ice' });
    t.step('confirm');
    expect(t.scene.menu.state).toBe('closed');
    for (let i = 0; i < 600 && !t.scene.battle.abilities.roundOf('party_1'); i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    expect(t.scene.battle.abilities.roundOf('party_1')).toBe('ice');
    expect(t.party[1].mp).toBe(pp - 4);
    for (let i = 0; i < 300 && !t.scene.logLines.some((l) => / Rounds ice$/.test(l)); i++) t.step(t.scene.menu.state === 'command' ? 'select' : null);
    expect(t.scene.logLines.some((l) => / Rounds ice$/.test(l))).toBe(true);
  });

  it('abilities step A5: the thief\'s second row is Steal, the arquebusier\'s Steady, the hunter\'s Aim; a mage keeps Magic', () => {
    const t = setup(['garland']);
    t.step(null, 12);
    const rowOf = (hero: string): { label: string; enabled?: boolean } | null => {
      for (let i = 0; i < 900; i++) {
        if (t.scene.menu.state === 'command' && t.scene.menu.heroId === hero) { t.step('down'); return t.scene.menu.commandMenu.selectedItem; }
        t.step(t.scene.menu.state === 'command' ? 'select' : null);
      }
      return null;
    };
    expect(rowOf('party_1')).toMatchObject({ label: 'Steady', enabled: true });
    expect(rowOf('party_2')).toMatchObject({ label: 'Aim', enabled: true });
    expect(rowOf('party_3')).toMatchObject({ label: 'Steal', enabled: true });
    expect(rowOf('party_4')).toMatchObject({ label: 'Magic', enabled: true });    // the black mage
  });

  it('the side keys\' hint sits inside the command window, under the list', () => {
    const t = setup(['garland']);
    t.step(null, 12);
    const hint = t.scene.menu.hintText, menu = t.scene.menu.commandMenu;
    expect(hint.text).toBe('<Row  Defend>');
    expect(hint.text.length * glyphWidth(PANEL_FONT)).toBeLessThanOrEqual(340 - 2 * 24);   // the command window's content width
    expect(hint.visible).toBe(true);
    expect(hint.y).toBeGreaterThanOrEqual(menu.y + 4 * 36);
    expect(hint.y + PANEL_FONT).toBeLessThanOrEqual(300 - 24);   // the strip's height less the window's padding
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

  it('abilities step A4b, the log: an ability on the hero itself is its name (Focus with its stacks); a covered strike is marked COV', () => {
    const own = (abilityName: string, text: string): string => logLine({ actorId: 'party_0', actorName: 'KNT', actionType: 'ability', abilityName }, [{ text }], 600);
    expect(own('Sentinel', 'KNT stands guard.')).toBe('KNT Sentinel');
    expect(own('Rage', 'KNT rages!')).toBe('KNT Rage');
    expect(own('Focus', 'KNT focuses. (2)')).toBe('KNT Focus 2');
    expect(own('Steady', 'KNT steadies.')).toBe('KNT Steady');
    const stole = logLine({ actorId: 'party_3', actorName: 'THF', actionType: 'ability', abilityName: 'Steal', targetId: 'enemy_0', targetName: 'Ogre' },
      [{ text: 'THF hits Ogre for 12!' }, { text: 'Stole Potion!' }], 600);
    expect(stole).toMatch(/^THF Steal>Ogre .*12.* \+Potion$/);
    const covered = logLine({ actorId: 'enemy_0', actorName: 'Ogre', actionType: 'fight', targetId: 'party_3', targetName: 'WHM' },
      [{ text: 'KNT covers WHM!' }, { text: 'KNT takes 31 damage!' }], 600);
    expect(covered).toMatch(/^Ogre>WHM .*31.* COV$/);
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

  it('Remix with the ATB rules loaded: the Remix scene, for a fight with a form chain (Chaos) too (step B6)', async () => {
    expect(await opened(['goblin'])).toBeInstanceOf(RemixBattleScene);
    expect(await opened(['chaos'])).toBeInstanceOf(RemixBattleScene);
  });

  it('Classic: the classic scene', async () => {
    RemixWorld.apply('classic');
    try { expect(await opened(['goblin'])).toBeInstanceOf(BattleScene); } finally { RemixWorld.apply('remix'); }
  });
});

describe('Active mode (docs/REMIX_ATB_CORE_PLAN.md 13.1)', () => {
  it('battle time runs with a target cursor up and with the spell list open; Pause still stops it', () => {
    setBattleMode('active');
    const { scene, step } = setup(['garland'], { opening: 'normal' });
    while (scene.menu.state !== 'command') step();
    step(null, 11);
    step('confirm');
    expect(scene.menu.state).toBe('target');
    const t0 = time(scene);
    let enemyActed = false;
    for (let i = 0; i < 600 && !enemyActed; i++) { step(); enemyActed = scene.battle.stage?.action.isEnemy ?? false; }
    expect(scene.menu.state).toBe('target');
    expect(time(scene)).toBeGreaterThan(t0);
    expect(enemyActed).toBe(true);
    step('cancel');
    for (let i = 0; i < 2000 && !scene.battle.ready.includes('party_4'); i++) step();
    for (let i = 0; i < 8 && scene.menu.heroId !== 'party_4'; i++) { step(null, 11); step('select'); step(); }
    expect(scene.menu.heroId).toBe('party_4');
    step(null, 11); step('down'); step('confirm');
    expect(scene.menu.state).toBe('spell_ui');
    const t1 = time(scene);
    step(null, 30);
    expect(time(scene)).toBeGreaterThan(t1);
    step('start');
    const t2 = time(scene);
    step(null, 30);
    expect(time(scene)).toBe(t2);
  });

  it('the cursor stays on its target when another falls under it, and moves to one left standing when its own falls', () => {
    setBattleMode('active');
    const { scene, step } = setup(['goblin', 'goblin', 'goblin']);
    const [a, b, c] = scene.battle.allEnemies;
    step(); step(null, 11);
    step('confirm'); step('down'); step('down');   // the cursor on the third
    a.currentHp = 0;
    step();
    step('confirm'); step();
    expect(scene.battle.stage?.action.command?.targetId).toBe(c.id);
    step(null, 11); step('confirm'); step('down');  // the next hero's cursor on the last of the two left
    c.currentHp = 0;
    step();
    step('confirm');
    expect(scene.battle.waitingActions.some((q) => q.command?.targetId === b.id)).toBe(true);
  });

  it('a hero put to sleep with its spell list open loses the list; the next ready hero\'s menu waits out the confirm guard', () => {
    setBattleMode('active');
    const { scene, step, party } = setup(['garland']);
    step();
    for (let i = 0; i < 8 && scene.menu.heroId !== 'party_4'; i++) { step(null, 11); step('select'); step(); }
    step(null, 11); step('down'); step('confirm');
    expect(scene.menu.state).toBe('spell_ui');
    party[4].statusTracker.apply('sleep');
    step(); step();
    expect([scene.menu.state, scene.menu.heroId]).toEqual(['command', 'party_0']);
    step('confirm');
    expect(scene.menu.state).toBe('command');   // the guard: the press that was meant for the list picks nothing
  });
});

describe('music (music tranche 1, docs/MUSIC_PLAN.md 11)', () => {
  it('a Remix battle plays battle_remix', () => {
    const { deps } = setup(['goblin']);
    expect(deps.audio?.playMusic).toHaveBeenCalledWith('battle_remix');
  });
});

describe('step B3b: the enemy types on screen', () => {
  it('a type met for the first time is explained after the encounter line, before the gauges start', () => {
    const { scene, step } = setup(['shadow'], { typeHints: ['Plain steel passes through a spectral foe.'] });
    expect(scene.banner).toMatch(/appeared/i);
    step('confirm');
    expect([scene.uiPhase, scene.banner]).toEqual(['intro', 'Plain steel passes through a spectral foe.']);
    expect(time(scene)).toBe(0);
    step('confirm');
    expect(scene.uiPhase).toBe('battle');
    step(null, 30);
    expect(time(scene)).toBeGreaterThan(0);
  });
  it('the Remix copy carries the word the target line shows', () => {
    const { scene } = setup(['shadow']);
    expect(scene.battle.allEnemies[0].data.typeWord).toBe('spectral');
  });
});

describe('a form chain (step B6)', () => {
  it('the change waits for its action to end, holds battle time while the interlude plays, and the new form then acts first', () => {
    const { scene, deps, step } = setup(['chaos'], { forms: true, enemyHp: { 0: 0.701 }, opening: 'normal' });
    const form = (): string => scene.battle.allEnemies[0].data.id;
    const changed = (): boolean => (deps.events.emit as ReturnType<typeof vi.fn>).mock.calls.some((c) => c[0] === 'battle:formChange');
    for (let i = 0; i < 4000 && form() === 'chaos'; i++) step(i % 3 === 0 ? 'confirm' : null);
    expect(form()).toBe('chaos_orrery');                    // the machine changed it with the action that reached the floor
    expect(changed()).toBe(false);                          // the view has not: that action is still on stage
    const during = scene.battle.stage?.action;
    expect(during?.formChange).toMatchObject({ from: 'chaos', to: 'chaos_orrery' });
    let held = 0;
    for (let i = 0; i < 4000 && scene.battle.stage?.action === during; i++) {
      const t = time(scene);
      step(i % 3 === 0 ? 'confirm' : null);
      if (time(scene) === t) held++;
    }
    expect(changed()).toBe(true);                           // the swap was shown before the next action
    expect(held).toBeGreaterThan(0);                        // battle time stood still for it
    expect(scene.battle.stage?.action).toMatchObject({ actorId: 'enemy_0', isEnemy: true });   // the arrival turn
  });
});

