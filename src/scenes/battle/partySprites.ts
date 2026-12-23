/**
 * The party's battle sprites (moved out of BattleDisplayManager to keep it under 250 lines, docs/CHAOS_FORMS_PLAN.md
 * 4.5): the slot positions on the battle plain and the sprite (2x battle art, else a coloured placeholder box).
 */
import { Graphics, Sprite, type Container } from 'pixi.js';
import type { Character } from '../../entities/Character.js';
import { characterAtlas, type BattleFrames } from '../../rendering/CharacterAtlas.js';
import { setHeroBody } from './heroBody.js';

/** Party battle art (80x80 native at 2x): feet line per slot on the background's battle plain
 *  (docs/ART_BATTLE_PLAN.md: every actor's feet at y 360-745, B13), and x per slot (a slight diagonal). */
export const PARTY_FEET_Y = [425, 530, 635, 740];
export const PARTY_X = [1380, 1425, 1470, 1515];
/** Pass RE1: a party of five (Remix) stands on the same band at a closer pitch; four or fewer keep the slots above. */
export const PARTY5_FEET_Y = [410, 492, 575, 657, 740];
export const PARTY5_X = [1380, 1414, 1448, 1482, 1516];
/** Slot i's x and feet line in a party of `size`. */
export function partySlot(i: number, size = 4): { x: number; feetY: number } {
  return size > 4 ? { x: PARTY5_X[i], feetY: PARTY5_FEET_Y[i] } : { x: PARTY_X[i], feetY: PARTY_FEET_Y[i] };
}
const PLACEHOLDER_SIZE = 64;
const PLACEHOLDER_COLORS = [0x4488ff, 0xff4444, 0x44ff44, 0xffff44];

/** Screen position (top-left) for a party battle sprite whose feet are on `art.footRow`. Pass CL
 *  (docs/CLASS_LANCE_PLAN.md 7.1): an oversize hero is placed by its body box, so the body lands where an 80 x 80
 *  hero's cell does and the lance overhangs up and to the left. */
export function partySpritePosition(i: number, art: { footRow: number; scale: number; body?: { x: number } }, size = 4): { x: number; y: number } {
  const slot = partySlot(i, size);
  return { x: slot.x - (art.body?.x ?? 0) * art.scale, y: slot.feetY - (art.footRow + 1) * art.scale };
}

/** Party member i's sprite and its battle art (null for the placeholder box). */
export function buildPartySprite(char: Character, i: number, size = 4): { sprite: Container; art: BattleFrames | null } {
  const art = characterAtlas.getBattleFrames(char.classData.id);
  if (art) {
    const sprite = new Sprite(art.frames[0]);
    const pos = partySpritePosition(i, art, size);
    sprite.position.set(pos.x, pos.y);
    setHeroBody(sprite, art);
    return { sprite, art };
  }
  const g = new Graphics();
  g.rect(0, 0, PLACEHOLDER_SIZE, PLACEHOLDER_SIZE).fill(PLACEHOLDER_COLORS[i % PLACEHOLDER_COLORS.length]);
  g.position.set(partySlot(i, size).x + (160 - PLACEHOLDER_SIZE) / 2, partySlot(i, size).feetY - PLACEHOLDER_SIZE);
  return { sprite: g, art: null };
}
