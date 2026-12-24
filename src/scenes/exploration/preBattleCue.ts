/**
 * A boss's words before its fight (docs/MUSIC_PLAN.md 14): a scripted encounter's `preBattleMusic` is the track that
 * plays under its pre-fight lines. Those lines are the dialog of the encounter's `npc` (talking to it starts the
 * fight once the dialog closes) and then the encounter's own `message`; the cue starts at the first of them and the
 * battle's music ends it. The field's track comes back with the scene's resume after the battle.
 */
import type { Game } from '../../core/Game.js';
import type { MapData } from '../../types/index.js';
import { dueEncounterWhere } from '../../systems/fieldRules.js';
import { fieldStateOf } from './fieldState.js';

/** The cue of the due fight that talking to the NPC `npcId` leads to, if it names one. */
export function preBattleCue(map: Pick<MapData, 'scriptedEncounters'> | null, npcId: string, game: Game): string | undefined {
  const state = { ...fieldStateOf(game, 'walking'), gold: game.party.gold };
  return dueEncounterWhere(map?.scriptedEncounters ?? [], (e) => e.npc === npcId, state)?.preBattleMusic;
}

/** Start that cue through `play` (the field's music resolver) as the NPC's talk opens. */
export function playPreBattleCue(map: Pick<MapData, 'scriptedEncounters'> | null, npcId: string, game: Game, play: (track: string) => void): void {
  const cue = preBattleCue(map, npcId, game);
  if (cue) play(cue);
}
