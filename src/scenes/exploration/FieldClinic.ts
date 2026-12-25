import type { Game } from '../../core/Game.js';
import type { DialogManager } from '../../systems/DialogManager.js';
import { clinicQuote } from '../../systems/clinic.js';
import { ClinicScene } from '../ClinicScene.js';

/** The scene name the clinic's question is pushed under (re-registered on every visit). */
export const CLINIC_SCENE = '_clinic';

/** GAP-16: nobody fallen, a line; else the clinic's Yes / No over the town, and its result in the dialog box. */
export function openClinic(game: Game, dialog: Pick<DialogManager, 'start'>, price: number): void {
  if (clinicQuote(game.party.all, price).fallen.length === 0) {
    dialog.start(['Nobody here needs reviving.']);
    return;
  }
  game.scenes.register(CLINIC_SCENE, new ClinicScene(game, price, (lines) => dialog.start(lines)));
  game.scenes.push(CLINIC_SCENE).catch((e) => console.error('Clinic failed to open:', e));
}
