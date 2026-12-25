import type { Game } from '../../core/Game.js';
import type { CollisionMap } from '../../rendering/CollisionMap.js';
import type { PlaceholderTextures } from '../../rendering/PlaceholderTextures.js';
import type { Direction } from '../../rendering/SpriteAnimation.js';
import type { MovementMode } from '../../entities/MovementMode.js';
import { PlayerController } from '../../entities/PlayerController.js';
import type { Character } from '../../entities/Character.js';
import type { PartyManager } from '../../entities/PartyManager.js';

/** The field hero and the class whose art it wears (the party leader's when it was built). */
export interface FieldPlayer {
  player: PlayerController;
  leaderClassId: string;
}

/**
 * The member the field sprite shows (QOL leader): the chosen `party.fieldLeader` while they live and are not stone;
 * else, as in the original (U5), the first living member; member 0 when all are down; null for an empty party.
 */
export function fieldLeadMember(party: Pick<PartyManager, 'all' | 'get'> & Partial<Pick<PartyManager, 'fieldLeader'>>): Character | null {
  const chosen = party.fieldLeader;
  if (chosen && chosen.currentHp > 0 && !chosen.statusTracker.has('stone')) return chosen;
  return party.all.find((m) => m.currentHp > 0) ?? party.get(0);
}

/** The class id the field sprite wears: `fieldLeadMember`'s, a warrior when the party is empty. */
export function leaderClassId(game: Pick<Game, 'party'>): string {
  return fieldLeadMember(game.party)?.classData.id ?? 'warrior';
}

/** Record the hero's tile and facing on the game (save/load, and the battle snapshot for Retry / Return to Field). */
export function recordPlayer(game: Pick<Game, 'playerPosition' | 'playerFacing'>, player: PlayerController): void {
  game.playerPosition = { x: player.gridX, y: player.gridY };
  game.playerFacing = player.direction;
}

/** Turn the hero to the facing Retry / Return to Field restored, once (`pendingFacing` clears). */
export function applyPendingFacing(game: Pick<Game, 'pendingFacing'>, player: PlayerController | null | undefined): void {
  if (game.pendingFacing && player) player.face(game.pendingFacing);
  game.pendingFacing = null;
}

/** Build the field hero on (x, y) wearing the leader's art (or the placeholder sprite when the atlas is missing). */
export function createFieldPlayer(
  game: Game, placeholders: PlaceholderTextures, collisionMap: CollisionMap,
  x: number, y: number, facing?: Direction, mode?: MovementMode,
): FieldPlayer {
  const classId = leaderClassId(game);
  const art = placeholders.getPlayerArt(classId);
  const player = new PlayerController({
    startX: x, startY: y,
    texture: art?.texture ?? placeholders.getPlayerTexture(),
    animation: art?.animation,
    displayScale: art?.displayScale,
    collisionMap, input: game.input, events: game.events,
    movementMode: mode,
  });
  if (facing) player.face(facing);
  return { player, leaderClassId: classId };
}
