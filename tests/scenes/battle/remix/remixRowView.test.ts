/** Step B4: a rear hero's sprite stands REAR_DX right of its slot; it follows a Row command and a sprite swap. */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { Container } from 'pixi.js';
import { BattleRows } from '../../../../src/battle/remix/remixRows.js';
import { REAR_DX, RemixRowView } from '../../../../src/scenes/battle/remix/remixRowView.js';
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
  it('a Row command moves the sprite at the next sync, both ways', () => {
    const { rows, sprites, view } = setup();
    view.sync();
    rows.move('party_0');
    rows.move('party_1');
    view.sync();
    expect(dx(sprites)).toEqual([REAR_DX, 0, REAR_DX, 0, REAR_DX]);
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
});
