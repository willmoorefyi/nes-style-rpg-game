/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.9 "Party creation class preview"): under `?weapons=1` the class preview's
 * ready frame holds the class's `preview` weapon (weapon-motion.yaml) through the battle's HeroWeaponView.
 */
import { Sprite, type Container, type Texture } from 'pixi.js';
import type { CharacterClassData } from '../../types/index.js';
import type { Window } from '../../ui/Window.js';
import { buildClassPreview } from './PartyCreationViews.js';
import type { BattleFrames } from '../../rendering/CharacterAtlas.js';
import { ItemRegistry } from '../../data/ItemRegistry.js';
import { classField } from '../../data/classRows.js';
import { weaponArt, type WeaponArt } from '../../rendering/WeaponArt.js';
import { weaponOverlayOn } from '../../core/weaponOverlay.js';
import { HeroWeaponView } from '../battle/weapon/HeroWeaponView.js';

/** Attach the preview weapon to the preview window's `classPose` sprite; null when there is nothing to show. */
export function attachPreviewWeapon(win: Container, classId: string, art: BattleFrames | null,
  wa: WeaponArt = weaponArt): HeroWeaponView | null {
  const pose = win.getChildByLabel('classPose');
  if (!art?.hero || !weaponOverlayOn() || !(pose instanceof Sprite)) return null;
  const view = new HeroWeaponView(pose, art.hero, wa);
  const show = (): void => {
    // D-HW48: the class's own `preview`, else its `copyOf` class's (classRows.ts)
    const id = classField(wa.motion?.classes, classId, (c) => c.preview);
    view.setWeapon(id ? ItemRegistry.getItem(id) ?? null : null);
    view.show('ready', false);
  };
  show();
  if (!wa.isLoaded) void wa.load().then(show);
  return view;
}

/** The class preview window (PartyCreationViews.buildClassPreview) with its preview weapon attached. */
export function armedClassPreview(cls: CharacterClassData, pose: Texture | null,
  anchor: Parameters<typeof buildClassPreview>[2], copyName: string | undefined, art: BattleFrames | null): Window {
  const win = buildClassPreview(cls, pose, anchor, copyName);
  attachPreviewWeapon(win, cls.id, art);
  return win;
}
