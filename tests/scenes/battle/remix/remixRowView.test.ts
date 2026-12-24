/** Step B4: a rear hero's sprite stands REAR_DX right of its slot at the battle's start; a Row command walks it between
 *  the rows on its walk keys (ruling R6); a sprite swapped mid-walk takes over the place. */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { Container } from 'pixi.js';
import { BattleRows } from '../../../../src/battle/remix/remixRows.js';
import { REAR_DX, ROW_WALK_FRAMES, RemixRowView, rowViewHost } from '../../../../src/scenes/battle/remix/remixRowView.js';
import type { BattleDisplayManager } from '../../../../src/scenes/battle/BattleDisplayManager.js';
import type { BattlePose } from '../../../../src/rendering/CharacterAtlas.js';
import { RemixWorld } from '../../../../src/data/remix/RemixWorld.js';
import { installRemix, remixParty } from '../../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

function setup(formation?: 'back' | 'surrounded') {
  const party = remixParty('R', 2);   // warrior, arquebusier, hunter, thief, black mage
  const rows = new BattleRows(RemixWorld.rules!.battle!.rows, new Map(party.map((c, i) => [`party_${i}`, c])), [], formation);
  const sprites = party.map((_, i) => { const s = new Container(); s.x = 1000 + i * 10; return s; });
  return { rows, sprites, view: new RemixRowView(rows, () => sprites) };
}
const dx = (sprites: Container[]) => sprites.map((s, i) => s.x - 1000 - i * 10);

describe('RemixRowView', () => {
  it('rear heroes stand REAR_DX to the right; syncing twice moves nothing more', () => {
    const { sprites, view } = setup();
    view.sync();
    view.sync();
    expect(dx(sprites)).toEqual([0, REAR_DX, REAR_DX, 0, REAR_DX]);
  });
  it('a snap sync after a Row command moves the sprite at once, both ways', () => {
    const { rows, sprites, view } = setup();
    view.sync();
    rows.move('party_0');
    rows.move('party_1');
    view.sync();
    expect(dx(sprites)).toEqual([REAR_DX, 0, REAR_DX, 0, REAR_DX]);
    expect(view.walking).toBe(false);
  });
  it('ruling R6: a Row command walks both ways over ROW_WALK_FRAMES, through whole-pixel places, to exactly the row\'s offset', () => {
    const { rows, sprites, view } = setup();
    view.sync();
    rows.move('party_0');   // front to rear
    rows.move('party_1');   // rear to front
    view.sync(true);
    expect(dx(sprites)).toEqual([0, REAR_DX, REAR_DX, 0, REAR_DX]);   // nothing moves until the walk is advanced
    const seen: number[][] = [];
    for (let f = 1; f <= ROW_WALK_FRAMES; f++) { view.update(1); seen.push(dx(sprites).slice(0, 2)); }
    expect(seen[0]).toEqual([REAR_DX / ROW_WALK_FRAMES, REAR_DX - REAR_DX / ROW_WALK_FRAMES]);
    expect(seen[ROW_WALK_FRAMES / 2 - 1]).toEqual([REAR_DX / 2, REAR_DX / 2]);
    expect(seen[ROW_WALK_FRAMES - 2][0]).toBeLessThan(REAR_DX);
    expect(seen.every(([a, b]) => Number.isInteger(a) && a + b === REAR_DX)).toBe(true);
    expect(seen.every(([a], i) => i === 0 || a > seen[i - 1][0])).toBe(true);
    expect(dx(sprites)).toEqual([REAR_DX, 0, REAR_DX, 0, REAR_DX]);
    expect(view.walking).toBe(false);
    view.update(5);
    view.sync(true);                                                  // the next action presented: nothing more
    expect(dx(sprites)).toEqual([REAR_DX, 0, REAR_DX, 0, REAR_DX]);
    expect(view.walking).toBe(false);
  });
  it('a walk ends at the same place whatever the frame step (the speed boost, a slow frame)', () => {
    for (const dt of [0.25, 1.5, 3, 40]) {
      const { rows, sprites, view } = setup();
      view.sync();
      rows.move('party_0');
      view.sync(true);
      for (let t = 0; t < ROW_WALK_FRAMES + dt; t += dt) view.update(dt);
      expect(dx(sprites)[0]).toBe(REAR_DX);
      expect(view.walking).toBe(false);
    }
  });
  it('the walk shows the sheet\'s walk keys once through, in order, then gives the pose back', () => {
    const { rows, sprites } = setup();
    const shown: (string | null)[] = [];
    const view = new RemixRowView(rows, { sprites: () => sprites, walk: (i) => (i === 0 ? ['walk_a', 'walk_b', 'walk_c', 'walk_d'] : null),
      frame: (i, frame) => { if (i === 0) shown.push(frame); } });
    view.sync();
    rows.move('party_0');
    rows.move('party_1');   // a sheet with no walk keys: it slides, no frame is asked for
    view.sync(true);
    for (let f = 0; f < ROW_WALK_FRAMES; f++) view.update(1);
    const per = ROW_WALK_FRAMES / 4;
    expect(shown).toEqual([...Array<string>(per).fill('walk_a'), ...Array<string>(per).fill('walk_b'), ...Array<string>(per).fill('walk_c'),
      ...Array<string>(per).fill('walk_d'), null]);
    expect(dx(sprites).slice(0, 2)).toEqual([REAR_DX, 0]);
  });
  it('a sprite swapped mid-walk takes over the place and finishes the walk; the old one is left alone', () => {
    const { rows, sprites, view } = setup();
    view.sync();
    rows.move('party_0');
    view.sync(true);
    for (let f = 0; f < ROW_WALK_FRAMES / 2; f++) view.update(1);
    const old = sprites[0], next = new Container();
    next.x = 1000;                                     // built at its slot
    sprites[0] = next;
    view.swapped(next);
    expect(next.x).toBe(1000 + REAR_DX / 2);
    for (let f = 0; f < ROW_WALK_FRAMES; f++) view.update(1);
    expect(next.x).toBe(1000 + REAR_DX);
    expect(old.x).toBe(1000 + REAR_DX / 2);
  });
  it('a Row command taken back mid-walk turns round from where the hero is', () => {
    const { rows, sprites, view } = setup();
    view.sync();
    rows.move('party_0');
    view.sync(true);
    for (let f = 0; f < 4; f++) view.update(1);
    const at = dx(sprites)[0];
    rows.move('party_0');
    view.sync(true);
    view.update(1);
    expect(dx(sprites)[0]).toBeLessThan(at);
    for (let f = 0; f < ROW_WALK_FRAMES; f++) view.update(1);
    expect(dx(sprites)[0]).toBe(0);
  });
  it('a swapped sprite takes the old one\'s row', () => {
    const { sprites, view } = setup();
    view.sync();
    const next = new Container();
    next.x = 1010;
    sprites[1] = next;
    view.swapped(next);
    expect(next.x).toBe(1010 + REAR_DX);
  });
  it('a Back Attack shows the rows swapped; Surrounded shows one line', () => {
    const back = setup('back'), around = setup('surrounded');
    back.view.sync();
    around.view.sync();
    expect(dx(back.sprites)).toEqual([REAR_DX, 0, 0, REAR_DX, 0]);
    expect(dx(around.sprites)).toEqual([0, 0, 0, 0, 0]);
  });
  it('in a Back Attack a Row command walks by the swapped rows: a front-set hero stands in the rear and walks toward the enemies', () => {
    const { rows, sprites, view } = setup('back');
    view.sync();
    rows.move('party_0');
    view.sync(true);
    view.update(1);
    expect(dx(sprites)[0]).toBe(REAR_DX - REAR_DX / ROW_WALK_FRAMES);
    for (let f = 0; f < ROW_WALK_FRAMES; f++) view.update(1);
    expect(dx(sprites)[0]).toBe(0);
  });
});

describe('rowViewHost (the battle display as the host)', () => {
  function display(poses: readonly string[] | null) {
    const state = { pose: 'ready' as BattlePose };
    const party = { frameOverride: new Map<number, string>(), animOverride: new Map<number, string>(), heroPoses: () => poses };
    const d = { partySprites: [new Container()], party, partyPose: () => state.pose } as unknown as BattleDisplayManager;
    return { host: rowViewHost(d), party, state };
  }
  it('reads the walk keys of a redrawn sheet: four keys, two keys through READY, none on an old sheet', () => {
    expect(display(['ready', 'walk_a', 'walk_b', 'walk_c', 'walk_d']).host.walk?.(0)).toEqual(['walk_a', 'walk_b', 'walk_c', 'walk_d']);
    expect(display(['ready', 'walk_a', 'walk_b']).host.walk?.(0)).toEqual(['walk_a', 'ready', 'walk_b', 'ready']);
    expect(display(['ready', 'attack']).host.walk?.(0)).toBeNull();
    expect(display(null).host.walk?.(0)).toBeNull();
  });
  it('shows a walk key in the walk animation over an idle pose and gives the pose back at the end', () => {
    const { host, party } = display(['ready', 'walk_a']);
    host.frame?.(0, 'walk_a');
    expect([party.frameOverride.get(0), party.animOverride.get(0)]).toEqual(['walk_a', 'walk']);
    host.frame?.(0, null);
    expect([party.frameOverride.size, party.animOverride.size]).toEqual([0, 0]);
  });
  it('a hero hit on the way (hurt, a kneel, down) shows the battle\'s pose; the walk keys return when it stands again', () => {
    const { host, party, state } = display(['ready', 'walk_a', 'walk_b']);
    host.frame?.(0, 'walk_a');
    for (const pose of ['hurt', 'kneel', 'down'] as const) {
      state.pose = pose;
      host.frame?.(0, 'walk_b');
      expect(party.frameOverride.has(0)).toBe(false);
    }
    state.pose = 'idle_b';
    host.frame?.(0, 'walk_b');
    expect(party.frameOverride.get(0)).toBe('walk_b');
  });
  it('a frame a preview set is left alone', () => {
    const { host, party } = display(['ready', 'walk_a']);
    party.frameOverride.set(0, 'attack');
    host.frame?.(0, 'walk_a');
    host.frame?.(0, null);
    expect(party.frameOverride.get(0)).toBe('attack');
  });
});
