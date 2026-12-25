/**
 * Task T2 of docs/REMIX_ATTACK_OPEN_ISSUES.md 8 (D-RG19, D-RA3): the off-hand slot of the two-weapon classes. In Remix
 * the barbarian line, the blade dancer and the sky captain hold a second weapon in the shield slot (access.yaml
 * `offhand`): the access rows, the Equip screen, the save round trip and the battle view that reads the worn piece.
 */
import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { fitsOffhand, slotTypes } from '../../src/entities/EquipmentRules.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld, type RemixFiles } from '../../src/data/remix/RemixWorld.js';
import { offhandFamilies } from '../../src/data/remix/remixAccess.js';
import { EquipScene } from '../../src/scenes/EquipScene.js';
import { buildMember } from '../../src/systems/debugParty.js';
import { PartySpriteView } from '../../src/scenes/battle/partySpriteView.js';
import { setDebugOffhands } from '../../src/scenes/battle/weapon/offhand.js';
import { equipmentLines } from '../../src/scenes/status/statusLines.js';
import type { WeaponArt } from '../../src/rendering/WeaponArt.js';
import type { Game } from '../../src/core/Game.js';
import type { RemixAccess } from '../../src/types/remix.js';
import { loadRealRegistries, tapInput, visibleLabels } from '../helpers/realData.js';
import { MOTION } from '../helpers/raIsolation.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const files = (): RemixFiles => ({
  items: read('assets/data/remix/items.yaml'), access: read('assets/data/remix/access.yaml'),
  shops: read('assets/data/remix/shops.yaml'), treasure: read('assets/data/remix/treasure.yaml'),
  drops: read('assets/data/remix/drops.yaml'),
});
const hero = (cls: string, level = 30): Character => new Character({ name: cls.slice(0, 5).toUpperCase(), classData: ClassRegistry.getClass(cls)!, level });
const item = (id: string) => ItemRegistry.getItem(id)!;
const DUAL = ['barbarian', 'berserker', 'blade_dancer', 'sky_captain'];

function openEquip(c: Character, bag: Record<string, number>) {
  const inventory = new Inventory();
  for (const [id, n] of Object.entries(bag)) inventory.add(id, n);
  const input = tapInput();
  const game = { input, inventory, party: { all: [c], get: (i: number) => (i === 0 ? c : undefined) }, scenes: { pop: () => undefined } };
  const scene = new EquipScene(game as unknown as Game);
  scene.enter();
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => scene.update(1));
  return { scene, tap, inventory };
}
/** A battle view of one hero on the real move table (no sprite is built). */
function viewOf(c: Character): PartySpriteView {
  return new PartySpriteView([c], { motion: MOTION, load: () => Promise.resolve(), frames: () => null } as unknown as WeaponArt);
}

beforeAll(async () => {
  await loadRealRegistries();
  RemixWorld.install(files());
});
afterEach(() => { RemixWorld.apply('classic'); setDebugOffhands([]); });

describe('task T2: the access rows of the off-hand slot', () => {
  it('access.yaml `offhand` names the barbarian line (every family), the blade dancer (sword, knife) and the sky captain (pistol), each a class with a dual move', () => {
    const access = read<RemixAccess>('assets/data/remix/access.yaml');
    const off = offhandFamilies(access);
    expect([...off.keys()].sort()).toEqual(DUAL);
    expect([off.get('barbarian'), off.get('berserker'), off.get('blade_dancer'), off.get('sky_captain')])
      .toEqual(['all', 'all', ['sword', 'knife'], ['pistol']]);
    for (const cls of DUAL) expect(Object.values(MOTION.attackMoves?.[cls]?.moves ?? {}).some((m) => m.place === 'dual'), cls).toBe(true);
    expect(() => offhandFamilies({ ...access, offhand: [{ lines: ['barbarian'], families: ['sword', 'no_such'] }] })).toThrow(/unknown family no_such/);
    expect(() => offhandFamilies({ ...access, offhand: [{ lines: ['no_line'], families: 'all' }] })).toThrow(/unknown line no_line/);
  });

  it('only the Remix class records carry the slot; Classic and the one-handed base classes hold no second weapon', () => {
    for (const cls of DUAL) expect(ClassRegistry.getClass(cls)!.offhandFamilies, cls).toBeUndefined();
    const classic = hero('berserker');
    expect(classic.canEquipIn('shield', item('hand_axe'))).toBe(false);
    RemixWorld.apply('remix');
    expect(ClassRegistry.getClass('sky_captain')!.offhandFamilies).toEqual(['pistol']);
    for (const cls of ['aeronaut', 'dancer_hero', 'warrior', 'knight']) {
      expect(ClassRegistry.getClass(cls)!.offhandFamilies, cls).toBeUndefined();
      expect(slotTypes(ClassRegistry.getClass(cls)!, 'shield')).toEqual(['armor']);
    }
    expect(hero('knight').canEquipIn('shield', item('long_sword'))).toBe(false);
  });

  it('the slot takes a weapon of the class\'s off-hand families that the class may equip, and still its off-hand pieces', () => {
    RemixWorld.apply('remix');
    const sky = hero('sky_captain'), dancer = hero('blade_dancer'), barb = hero('barbarian');
    expect([sky.canEquipIn('shield', item('flintlock')), sky.canEquipIn('shield', item('long_sword')), sky.canEquipIn('weapon', item('flintlock'))])
      .toEqual([true, false, true]);
    expect([dancer.canEquipIn('shield', item('long_sword')), dancer.canEquipIn('shield', item('paper_fan')), dancer.canEquipIn('shield', item('flintlock'))])
      .toEqual([true, true, false]);
    // the dancer line holds the knife since factory task tf-1aa, so the blade dancer's row gives it to the off hand too
    expect([fitsOffhand(dancer.classData, item('small_knife')), dancer.canEquip(item('small_knife')), dancer.canEquipIn('shield', item('small_knife'))])
      .toEqual([true, true, true]);
    expect(hero('dancer_hero').canEquipIn('shield', item('small_knife'))).toBe(false);
    expect([barb.canEquipIn('shield', item('hand_axe')), barb.canEquipIn('shield', item('flintlock')), barb.canEquipIn('shield', item('leather_armor'))])
      .toEqual([true, true, false]);
    expect(fitsOffhand(barb.classData, item('wooden_shield'))).toBe(false);
  });
});

describe('task T2: the Equip screen', () => {
  it('a sky captain\'s third row reads "Off hand" and equips a pistol from the bag; Status names the slot the same', () => {
    RemixWorld.apply('remix');
    const sky = hero('sky_captain');
    sky.equip('weapon', item('long_sword'));
    const { scene, tap, inventory } = openEquip(sky, { flintlock: 1, long_sword: 1 });
    tap('confirm');   // the member
    expect(visibleLabels(scene.container)).toContain('Off hand: -');
    tap('down'); tap('down');
    expect(scene.helpText).toBe('Off hand: nothing equipped.');
    tap('confirm');   // the off hand: empty, so the cursor opens on the first piece
    expect(visibleLabels(scene.container).filter((l) => l === 'Flintlock' || l === 'Long Sword')).toEqual(['Flintlock']);
    tap('confirm');
    expect([sky.getEquipped('weapon')?.id, sky.getEquipped('shield')?.id, inventory.has('flintlock')]).toEqual(['long_sword', 'flintlock', false]);
    expect(visibleLabels(scene.container)).toContain('Off hand: Flintlock');
    expect(equipmentLines(sky)[2]).toBe('Off hand: Flintlock');
  });

  it('a blade dancer equips a second sword (its own copy from the bag) or a fan, and takes it off again', () => {
    RemixWorld.apply('remix');
    const dancer = hero('blade_dancer');
    dancer.equip('weapon', item('long_sword'));
    const { scene, tap, inventory } = openEquip(dancer, { long_sword: 1, paper_fan: 1 });
    tap('confirm'); tap('down'); tap('down'); tap('confirm');
    expect(visibleLabels(scene.container).filter((l) => l === 'Paper Fan' || l === 'Long Sword')).toEqual(['Paper Fan', 'Long Sword']);
    tap('down'); tap('confirm');   // the sword, listed after the off-hand pieces
    expect([dancer.getEquipped('weapon')?.id, dancer.getEquipped('shield')?.id, inventory.has('long_sword')]).toEqual(['long_sword', 'long_sword', false]);
    tap('down'); tap('down'); tap('confirm'); tap('confirm');   // back on the slot list; a worn slot opens on "(Unequip)"
    expect([dancer.getEquipped('shield'), inventory.has('long_sword')]).toEqual([null, true]);
  });

  it('a knight\'s row stays "Shield" and lists no weapon', () => {
    RemixWorld.apply('remix');
    const { scene, tap } = openEquip(hero('knight'), { long_sword: 1, wooden_shield: 1 });
    tap('confirm');
    expect(visibleLabels(scene.container)).toContain('Shield: -');
    tap('down'); tap('down'); tap('confirm');
    expect(visibleLabels(scene.container).filter((l) => l === 'Wooden Shield' || l === 'Long Sword')).toEqual(['Wooden Shield']);
  });
});

describe('task T2: the save round trip', () => {
  it('the second weapon is saved in the shield field and comes back in the off hand', () => {
    RemixWorld.apply('remix');
    for (const [cls, main, off] of [['sky_captain', 'long_sword', 'flintlock'], ['blade_dancer', 'long_sword', 'long_sword'], ['berserker', 'hand_axe', 'hammer']]) {
      const c = hero(cls);
      expect([c.equip('weapon', item(main)), c.equip('shield', item(off))], cls).toEqual([null, null]);
      const saved = JSON.parse(JSON.stringify(c.toJSON())) as ReturnType<Character['toJSON']>;
      expect(saved.equipment.shield, cls).toBe(off);
      const back = Character.fromJSON(saved)!;
      expect([back.getEquipped('weapon')?.id, back.getEquipped('shield')?.id], cls).toEqual([main, off]);
    }
  });
});

describe('task T2: the battle view reads the worn off-hand piece (no debug scenario)', () => {
  it('a sky captain pointing a sword shows the worn pistol in the off hand; an empty slot shows none', () => {
    RemixWorld.apply('remix');
    const sky = hero('sky_captain');
    sky.equip('weapon', item('long_sword'));
    const view = viewOf(sky);
    expect([view.moveOf(0)?.move.place, view.offhandOf(0)]).toEqual(['dual', null]);
    sky.equip('shield', item('flintlock'));
    expect(view.offhandOf(0)?.id).toBe('flintlock');
    expect(sky.equip('weapon', item('throwing_ring'))).not.toBe(false);   // the swoop is a one-weapon move: nothing in the off hand
    expect([view.moveOf(0)?.move.place, view.offhandOf(0)]).toEqual(['held', null]);
  });

  it('a blade dancer shows its second sword, or its fan beside the sword (as a weapon, so it is drawn); a debug `offhand` still wins', () => {
    RemixWorld.apply('remix');
    const dancer = hero('blade_dancer');
    dancer.equip('weapon', item('long_sword'));
    dancer.equip('shield', item('long_sword'));
    const view = viewOf(dancer);
    expect([view.moveOf(0)?.move.place, view.offhandOf(0)?.id]).toEqual(['dual', 'long_sword']);
    dancer.equip('shield', item('paper_fan'));
    expect([view.weaponOf(0)?.id, view.offhandOf(0)?.id, view.offhandOf(0)?.type]).toEqual(['long_sword', 'paper_fan', 'weapon']);
    dancer.unequip('weapon');                   // the fan alone: the piece it shows, in both hands (pass RW)
    expect([view.weaponOf(0)?.id, view.offhandOf(0)?.id]).toEqual(['paper_fan', 'paper_fan']);
    setDebugOffhands([item('hand_axe')]);
    expect(view.offhandOf(0)?.id).toBe('hand_axe');
  });

  it('a barbarian crosses its main weapon and the worn second one', () => {
    RemixWorld.apply('remix');
    const barb = hero('barbarian', 20);
    barb.equip('weapon', item('long_sword'));
    barb.equip('shield', item('hand_axe'));
    expect(viewOf(barb).offhandOf(0)?.id).toBe('hand_axe');
  });

  it('a debug member\'s second weapon goes to the slot (scenario remix_offhand); in Classic it replaces the first as before', () => {
    const member = { class: 'sky_captain', name: 'SKYC', level: 30, equipment: ['long_sword', 'flintlock'], spells: [] };
    const classic = buildMember(member, 'test')!;
    expect(classic.getEquipped('shield')).toBeNull();
    RemixWorld.apply('remix');
    const c = buildMember(member, 'test')!;
    expect([c.getEquipped('weapon')?.id, c.getEquipped('shield')?.id]).toEqual(['long_sword', 'flintlock']);
    const scenarios = read<{ id: string; gameMode?: string; party: { class: string; offhand?: string }[] }[]>('assets/data/debug-scenarios.yaml');
    const mine = scenarios.find((x) => x.id === 'remix_offhand')!;
    expect([mine.gameMode, mine.party.some((m) => m.offhand), mine.party.map((m) => m.class).sort()])
      .toEqual(['remix', false, ['barbarian', 'berserker', 'blade_dancer', 'blade_dancer', 'sky_captain']]);
  });
});
