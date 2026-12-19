import { HELP_RECT } from '../../ui/HelpWindow.js';
import { SCREEN_MARGIN } from '../../core/LayoutConstants.js';

/** A window's rectangle on screen (for layout tests). */
export interface ItemMenuRect { x: number; y: number; width: number; height: number }

const WINDOW_HEIGHT = HELP_RECT.y - 2 * SCREEN_MARGIN;
/** The item list (left) and the party window (right: the party rows, or the item card on gear, pass ID) never overlap (E7). */
export const ITEM_LIST_RECT: ItemMenuRect = { x: SCREEN_MARGIN, y: SCREEN_MARGIN, width: 1000 - SCREEN_MARGIN, height: WINDOW_HEIGHT };
export const ITEM_PARTY_RECT: ItemMenuRect = { x: 1016, y: SCREEN_MARGIN, width: 1896 - 1016, height: WINDOW_HEIGHT };
