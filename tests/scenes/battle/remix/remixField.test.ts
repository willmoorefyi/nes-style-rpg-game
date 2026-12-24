/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): where a formation's actors stand in the
 * Remix battle scene. A Back Attack is mirrored with the rear-set heroes nearest the enemies; a Surrounded fight has
 * the party in one line in the middle and enemies on both sides, the heroes turning to their targets; a battle with
 * no formation and a Flank stand exactly where they stood (no mirrored group is made).
 */
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import type { Container } from 'pixi.js';
import { GAME_WIDTH } from '../../../../src/core/LayoutConstants.js';
import type { Formation } from '../../../../src/battle/remix/remixRows.js';
import { RemixBattleScene } from '../../../../src/scenes/battle/remix/RemixBattleScene.js';
import { REAR_DX } from '../../../../src/scenes/battle/remix/remixRowView.js';
import { ACTIVE_STEP } from '../../../../src/scenes/battle/ActiveHeroMarker.js';
import { isMirrored, screenRect } from '../../../../src/scenes/battle/fieldMirror.js';
import { formationWarning } from '../../../../src/scenes/battle/formationCheck.js';
import { partySlot } from '../../../../src/scenes/battle/partySprites.js';
import { SIDE_AREA, SIDE_PARTY_X } from '../../../../src/rendering/EnemyLayoutSides.js';
import { ENEMY_AREA } from '../../../../src/rendering/EnemyLayoutAi.js';
import { Inventory } from '../../../../src/entities/Inventory.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../../src/data/remix/remixBattle.js';
import { SPELLS, enemyCopy } from '../../../helpers/balanceData.js';
import { mulberry32 } from '../../../helpers/battlePolicies.js';
import { atbRules } from '../../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../../helpers/remixKits.js';
import { createMockBattleSceneDeps } from '../../../helpers/testUtils.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

/** Party R: 0 warrior (front), 1 arquebusier, 2 hunter (rear), 3 thief (front), 4 black mage (rear). */
const FRONT_SET = [0, 3], REAR_SET = [1, 2, 4];
const FRAMES = 60 * 120;

function setup(enemies: string[], formation?: Formation) {
  let pressed: string | null = null;
  const input = { isPressed: vi.fn(() => false), isJustPressed: vi.fn((a: string) => a === pressed), holdOff: vi.fn() };
  const deps = createMockBattleSceneDeps(input as never);
  const party = remixParty('R', 4);
  const scene = new RemixBattleScene(deps, { party, enemies: enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)), spells: SPELLS,
    inventory: new Inventory(), canRun: true, rng: mulberry32(5), atb: atbRules(), ...(formation ? { formation } : {}) });
  scene.enter();
  const step = (key: string | null = null, n = 1): void => {
    for (let i = 0; i < n; i++) { pressed = i === 0 ? key : null; scene.update(1); }
    pressed = null;
  };
  step('confirm');   // the intro
  /** Frames until `done` (the heroes kept up); false when it never came. */
  const until = (done: () => boolean): boolean => {
    for (let i = 0; i < FRAMES && !done(); i++) { for (const c of party) c.currentHp = c.maxHp; step(); }
    return done();
  };
  return { scene, party, step, until };
}
const xs = (sprites: readonly Container[]): number[] => sprites.map((s) => s.x);
const left = (s: Container): number => screenRect(s).x;
const right = (s: Container): number => screenRect(s).x + screenRect(s).width;
const mirrorGroups = (scene: RemixBattleScene): number => {
  const count = (c: Container): number => (c.label?.endsWith('.mirror') ? 1 : 0) + c.children.reduce((n, k) => n + count(k as Container), 0);
  return count(scene.container);
};

describe('a battle with no formation, and a Flank', () => {
  it('stand where they stood: the party in its slots (the rear REAR_DX behind), no mirrored group', () => {
    const plain = setup(['ogre', 'ogre_mage', 'ogre']), flank = setup(['ogre', 'ogre_mage', 'ogre'], 'flank');
    for (const { scene } of [plain, flank]) {
      const placeholder = 48;   // a placeholder box is 64 px wide in the middle of its 160 px cell
      expect(xs(scene.partySprites)).toEqual([0, 1, 2, 3, 4].map((i) => partySlot(i, 5).x + placeholder + (REAR_SET.includes(i) ? REAR_DX : 0)));
      expect(mirrorGroups(scene)).toBe(0);
      expect([...scene.partySprites, ...scene.enemySprites].every((s) => !isMirrored(s) && s.parent?.label === 'actors')).toBe(true);
      for (const e of scene.enemySprites) { expect(left(e)).toBeGreaterThanOrEqual(ENEMY_AREA.x0); expect(right(e)).toBeLessThanOrEqual(ENEMY_AREA.x1); }
    }
    expect(xs(flank.scene.enemySprites)).toEqual(xs(plain.scene.enemySprites));
    expect(flank.scene.enemySprites.map((s) => s.y)).toEqual(plain.scene.enemySprites.map((s) => s.y));
  });
  it('a hero\'s Fight in a battle with no formation makes no mirrored group either', () => {
    const { scene, step, until } = setup(['ogre']);
    expect(until(() => scene.menu.state === 'command')).toBe(true);
    step(null, 12); step('confirm'); step('confirm');
    expect(until(() => scene.presenter.playing)).toBe(true);
    step(null, 40);
    expect(mirrorGroups(scene)).toBe(0);
  });
});

describe('a Back Attack', () => {
  it('is mirrored: the party on the left, the enemies on the right, every actor in the mirrored group at its own coordinates', () => {
    const plain = setup(['ogre', 'ogre_mage', 'ogre']), back = setup(['ogre', 'ogre_mage', 'ogre'], 'back');
    const { scene } = back;
    expect([...scene.partySprites, ...scene.enemySprites].every(isMirrored)).toBe(true);
    // the enemies stand at a normal battle's coordinates, seen from the other side
    expect(xs(scene.enemySprites)).toEqual(xs(plain.scene.enemySprites));
    scene.enemySprites.forEach((s, i) => expect(left(s)).toBe(GAME_WIDTH - right(plain.scene.enemySprites[i])));
    const partyRight = Math.max(...scene.partySprites.map(right)), enemyLeft = Math.min(...scene.enemySprites.map(left));
    expect(partyRight).toBeLessThan(enemyLeft);
    expect(enemyLeft).toBeGreaterThanOrEqual(GAME_WIDTH - ENEMY_AREA.x1);
  });
  it('the rows are the swapped ones: the rear-set heroes stand nearest the enemies, the front-set REAR_DX behind', () => {
    const { scene } = setup(['ogre', 'ogre_mage', 'ogre'], 'back');
    const placeholder = 48;
    expect(xs(scene.partySprites)).toEqual([0, 1, 2, 3, 4].map((i) => partySlot(i, 5).x + placeholder + (FRONT_SET.includes(i) ? REAR_DX : 0)));
    // on screen: a front-set hero is REAR_DX further left than its slot's mirror
    for (const i of [0, 1, 2, 3, 4]) expect(right(scene.partySprites[i])).toBe(GAME_WIDTH - partySlot(i, 5).x - placeholder - (FRONT_SET.includes(i) ? REAR_DX : 0));
    expect(scene.battle.rows.formation).toBe('back');
  });
  it('the hero choosing a command steps toward the enemies (to the right); its arrow and the target cursor are on screen over their actors', () => {
    const { scene, step, until } = setup(['ogre', 'ogre_mage', 'ogre'], 'back');
    const home = xs(scene.partySprites);
    expect(until(() => scene.menu.state === 'command')).toBe(true);
    const i = Number(scene.menu.heroId!.split('_')[1]);
    const hero = scene.partySprites[i];
    expect(hero.x).toBe(home[i] - ACTIVE_STEP);            // its own coordinates: toward the enemies
    expect(left(hero)).toBe(GAME_WIDTH - home[i] - 64 + ACTIVE_STEP);   // on screen: to the right
    step(null, 12); step('confirm');
    expect(scene.menu.state).toBe('target');
    step();
    const hud = scene.container.children.find((c) => c.label === 'hud')!;
    const outline = hud.children[hud.children.length - 1];
    const foe = scene.enemySprites[0];
    expect(outline.x).toBe(left(foe));                     // the outline frames the enemy where the screen shows it
    expect(outline.x).toBeGreaterThan(Math.max(...scene.partySprites.map(right)));   // right of the whole party
  });
  it('a hero\'s Fight runs toward the enemies and the number lands over the enemy on screen', () => {
    const { scene, step, until } = setup(['ogre'], 'back');
    expect(until(() => scene.menu.state === 'command')).toBe(true);
    const i = Number(scene.menu.heroId!.split('_')[1]);
    const hero = scene.partySprites[i];
    step(null, 12); step('confirm'); step('confirm');
    expect(until(() => scene.battle.stage?.action.actorId === `party_${i}` && scene.presenter.playing)).toBe(true);
    const home = left(hero);
    let far = home;
    for (let k = 0; k < 200 && scene.presenter.playing && scene.battle.stage?.action.actorId === `party_${i}`; k++) { step(); far = Math.max(far, left(hero)); }
    expect(far).toBeGreaterThanOrEqual(home);              // never away from the enemies
    expect(isMirrored(hero)).toBe(true);
  });
});

describe('a Surrounded fight', () => {
  const FOES = ['ogre', 'ogre_mage', 'ogre', 'wolf', 'wolf'];
  it('the party stands in one line in the middle, enemies on both sides, each side inside its area', () => {
    const { scene } = setup(FOES, 'surrounded');
    for (const s of scene.partySprites) expect(left(s) + screenRect(s).width / 2).toBe(SIDE_PARTY_X);
    const ys = scene.partySprites.map((s) => s.y);
    expect([...ys].sort((a, b) => a - b)).toEqual(ys);     // top to bottom in party order
    const sides = scene.enemySprites.map((_, i) => scene.fieldView.sideOf(i));
    expect(new Set(sides)).toEqual(new Set(['left', 'right']));
    scene.enemySprites.forEach((s, i) => {
      expect(isMirrored(s)).toBe(sides[i] === 'right');
      if (sides[i] === 'left') { expect(left(s)).toBeGreaterThanOrEqual(SIDE_AREA.x0); expect(right(s)).toBeLessThanOrEqual(SIDE_AREA.x1); }
      else { expect(left(s)).toBeGreaterThanOrEqual(GAME_WIDTH - SIDE_AREA.x1); expect(right(s)).toBeLessThanOrEqual(GAME_WIDTH - SIDE_AREA.x0); }
    });
    expect(scene.battle.rows.formation).toBe('surrounded');
  });
  it('there are no rows: nobody stands behind the line', () => {
    const { scene } = setup(FOES, 'surrounded');
    expect(new Set(xs(scene.partySprites)).size).toBe(1);
  });
  it('the heroes face the two sides in turn at the start, and stay in place when they turn', () => {
    const { scene } = setup(FOES, 'surrounded');
    expect([0, 1, 2, 3, 4].map((i) => scene.fieldView.facingOf(i))).toEqual(['left', 'right', 'left', 'right', 'left']);
    expect(scene.partySprites.map(isMirrored)).toEqual([false, true, false, true, false]);
    const before = scene.partySprites.map(left);
    scene.fieldView.aim({ actorId: 'party_0', targetId: `enemy_${scene.enemySprites.findIndex((_, i) => scene.fieldView.sideOf(i) === 'right')}` });
    expect(scene.fieldView.facingOf(0)).toBe('right');
    expect(isMirrored(scene.partySprites[0])).toBe(true);
    expect(scene.partySprites.map(left)).toEqual(before);
  });
  it('a hero turns to the enemy it acts on and to an enemy that strikes it; an ally\'s spell turns nobody', () => {
    const { scene } = setup(FOES, 'surrounded');
    const on = (side: 'left' | 'right'): number => scene.enemySprites.findIndex((_, i) => scene.fieldView.sideOf(i) === side);
    scene.fieldView.aim({ actorId: 'party_1', targetId: `enemy_${on('left')}` });
    expect(scene.fieldView.facingOf(1)).toBe('left');
    scene.fieldView.aim({ actorId: `enemy_${on('right')}`, targetId: 'party_2' });
    expect(scene.fieldView.facingOf(2)).toBe('right');
    scene.fieldView.aim({ actorId: 'party_4', targetId: 'party_2' });
    scene.fieldView.aim({ actorId: `enemy_${on('left')}` });
    expect([0, 1, 2, 3, 4].map((i) => scene.fieldView.facingOf(i))).toEqual(['left', 'left', 'right', 'right', 'left']);
  });
  it('a hero whose side is empty turns to the other when the next action takes the stage', () => {
    const { scene } = setup(FOES, 'surrounded');
    scene.battle.allEnemies.forEach((e, i) => { if (scene.fieldView.sideOf(i) === 'right') e.currentHp = 0; });
    scene.fieldView.aim({ actorId: 'enemy_0' });
    expect([0, 1, 2, 3, 4].map((i) => scene.fieldView.facingOf(i))).toEqual(['left', 'left', 'left', 'left', 'left']);
  });
  it('one enemy stands on the left alone and the whole party faces it', () => {
    const { scene } = setup(['ogre'], 'surrounded');
    expect(scene.fieldView.sideOf(0)).toBe('left');
    expect(scene.partySprites.some(isMirrored)).toBe(false);
    expect(right(scene.enemySprites[0])).toBeLessThanOrEqual(SIDE_AREA.x1);
  });
  it('the cursor runs down the left side and then the right; right and left cross over', () => {
    const { scene, step, until } = setup(FOES, 'surrounded');
    expect(until(() => scene.menu.state === 'command')).toBe(true);
    step(null, 12); step('confirm');
    expect(scene.menu.state).toBe('target');
    const hud = scene.container.children.find((c) => c.label === 'hud')!;
    /** The enemy the outline frames. */
    const under = (): number => { step(); const o = hud.children[hud.children.length - 1]; return scene.enemySprites.findIndex((s) => left(s) === o.x && screenRect(s).y === o.y); };
    const side = (i: number) => scene.fieldView.sideOf(i);
    const first = under();
    expect(side(first)).toBe('left');
    step('right');
    const across = under();
    expect(side(across)).toBe('right');
    step('right');
    expect(under()).toBe(across);                          // already on the right
    step('left');
    expect(side(under())).toBe('left');
    const seen: number[] = [];
    for (let k = 0; k < FOES.length; k++) { seen.push(under()); step('down'); }
    expect(new Set(seen).size).toBe(FOES.length);          // down alone reaches every enemy
    expect(seen.map(side).join()).toMatch(/^(left,)+(right,?)+$/);
  });
  it('the hero choosing faces the side of the enemy under the cursor and stays in place; a cancel turns it back, a choice keeps it', () => {
    const { scene, step, until } = setup(FOES, 'surrounded');
    const side = (i: number) => scene.fieldView.sideOf(i);
    expect(until(() => scene.menu.state === 'command')).toBe(true);
    const i = Number(scene.menu.heroId!.split('_')[1]);
    const hero = scene.partySprites[i];
    const own = scene.fieldView.facingOf(i), others = [0, 1, 2, 3, 4].filter((k) => k !== i);
    const rest = others.map((k) => scene.fieldView.facingOf(k));
    const stepped = left(hero);
    const line = left(scene.partySprites[others[0]]);
    expect(Math.abs(stepped - line)).toBe(ACTIVE_STEP);   // the active hero stands a step off the line
    step(null, 12); step('confirm');
    expect(scene.menu.state).toBe('target');
    expect(scene.fieldView.facingOf(i)).toBe('left');      // the cursor opens on the left side's first enemy
    for (const key of ['right', 'left', 'right'] as const) {
      step(key);
      expect(scene.fieldView.facingOf(i)).toBe(key);
      expect(isMirrored(hero)).toBe(key === 'right');
      expect(left(hero)).toBe(stepped);                    // turned in place, the step kept
    }
    for (let k = 0; k < FOES.length; k++) {                // down through every enemy: the hero faces each one's side
      step('down');
      const hud = scene.container.children.find((c) => c.label === 'hud')!;
      const o = hud.children[hud.children.length - 1];
      const foe = scene.enemySprites.findIndex((s) => left(s) === o.x && screenRect(s).y === o.y);
      expect(scene.fieldView.facingOf(i)).toBe(side(foe));
      expect(left(hero)).toBe(stepped);
    }
    expect(others.map((k) => scene.fieldView.facingOf(k))).toEqual(rest);   // nobody else turned
    step('right'); step('cancel');
    expect(scene.menu.state).toBe('command');
    expect(scene.fieldView.facingOf(i)).toBe(own);         // cancelled: as it stood
    expect(left(hero)).toBe(stepped);
    step(null, 12); step('confirm'); step(own === 'left' ? 'right' : 'left'); step('confirm');
    expect(scene.menu.state).not.toBe('target');
    expect(scene.fieldView.facingOf(i)).not.toBe(own);     // chosen: it keeps facing its target
    expect(until(() => left(hero) === line)).toBe(true);   // and it comes back to its place in line (its action may be on stage now)
  });
  it('a cursor on an ally turns nobody, and a Back Attack\'s cursor turns nobody', () => {
    const { scene } = setup(FOES, 'surrounded');
    const before = [0, 1, 2, 3, 4].map((k) => scene.fieldView.facingOf(k));
    scene.fieldView.look('party_0', 'party_3');
    scene.fieldView.look('party_0', null, true);
    expect([0, 1, 2, 3, 4].map((k) => scene.fieldView.facingOf(k))).toEqual(before);
    const back = setup(FOES, 'back');
    const xsBefore = xs(back.scene.partySprites);
    back.scene.fieldView.look('party_0', 'enemy_0');
    expect(back.scene.partySprites.every(isMirrored)).toBe(true);
    expect(xs(back.scene.partySprites)).toEqual(xsBefore);
  });
  it('the line is drawn top to bottom whatever the heroes face: at the start, and after a turn to each side', () => {
    const { scene } = setup(FOES, 'surrounded');
    const actors = scene.partySprites.find((p) => !isMirrored(p))!.parent!;
    /** The party's indices in the order the actors layer draws them (depth first). */
    const drawn = (): number[] => {
      const out: number[] = [];
      const walk = (c: Container): void => { const i = scene.partySprites.indexOf(c); if (i >= 0) out.push(i); else c.children.forEach((k) => walk(k as Container)); };
      walk(actors);
      return out;
    };
    const on = (side: 'left' | 'right'): number => scene.enemySprites.findIndex((_, i) => scene.fieldView.sideOf(i) === side);
    expect(drawn()).toEqual([0, 1, 2, 3, 4]);
    scene.fieldView.aim({ actorId: 'party_2', targetId: `enemy_${on('right')}` });   // left to right
    expect(isMirrored(scene.partySprites[2])).toBe(true);
    expect(drawn()).toEqual([0, 1, 2, 3, 4]);
    scene.fieldView.aim({ actorId: 'party_1', targetId: `enemy_${on('left')}` });    // right to left
    scene.fieldView.aim({ actorId: 'party_2', targetId: `enemy_${on('left')}` });    // and back again
    expect(scene.partySprites.map(isMirrored)).toEqual([false, false, false, true, false]);
    expect(drawn()).toEqual([0, 1, 2, 3, 4]);
    // the right side's enemies (the layer's mirrored group) stay above the line; a turned-back hero leaves no wrapper
    expect(actors.children[actors.children.length - 1].label).toBe('actors.mirror');
    expect(mirrorGroups(scene)).toBeGreaterThanOrEqual(2);
    expect(actors.children.filter((c) => c.label === 'actors.turn.mirror')).toHaveLength(1);
    scene.fieldView.gather();
    expect(drawn()).toEqual([0, 1, 2, 3, 4]);
    expect(actors.children.filter((c) => c.label === 'actors.turn.mirror')).toHaveLength(0);
  });
  it('a formation that does not fit its two sides is laid out and warned of once, as in any battle', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    try {
      const fits = setup(FOES, 'surrounded');
      expect(fits.scene.enemySprites).toHaveLength(FOES.length);
      expect(warn.mock.calls.filter(([m]) => m === formationWarning(FOES))).toHaveLength(0);
      const crowd = Array<string>(9).fill('dragon');   // nine huge enemies: four or five a side do not fit 740 px
      const { scene } = setup(crowd, 'surrounded');
      expect(scene.enemySprites).toHaveLength(9);
      expect(warn.mock.calls.filter(([m]) => m === formationWarning(crowd))).toHaveLength(1);
    } finally { warn.mockRestore(); }
  });
  it('to run, the whole party turns left', () => {
    const { scene } = setup(FOES, 'surrounded');
    scene.fieldView.gather();
    expect(scene.partySprites.some(isMirrored)).toBe(false);
  });
});
