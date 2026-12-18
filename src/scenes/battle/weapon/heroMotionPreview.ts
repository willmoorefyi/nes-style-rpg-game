/**
 * Pass HW P1 previews (docs/HERO_WEAPON_PLAN.md 3, the user's review): a debug scenario's `heroAnim` makes every hero
 * with a redrawn sheet loop in place: `profiles` plays each motion its class reaches once (slash, heavy, thrust,
 * a staff's heavy or bludgeon, punch bare-handed), `weapons` every FF1 weapon it can equip, then bare hands. The battle
 * itself runs on; only the shown frame and the held weapon are overridden.
 */
import type { CharacterClassData, ItemData } from '../../../types/index.js';
import type { MotionProfile, WeaponMotionData } from '../../../types/weapons.js';
import { ItemRegistry } from '../../../data/ItemRegistry.js';
import { drawnOf, resolveProfile, sheetProfiles } from '../../../data/heroProfiles.js';
import { weaponArt } from '../../../rendering/WeaponArt.js';
import { profileSequence, sequenceLength, type SequenceStep } from './profileChoreography.js';
import type { PartySpriteView } from '../partySpriteView.js';

export type HeroAnimMode = 'profiles' | 'weapons';

let mode: HeroAnimMode | null = null;

/** Set by the debug scenario loader before the battle starts (null: off). */
export function setHeroAnim(m: HeroAnimMode | null): void { mode = m; }
export function heroAnimMode(): HeroAnimMode | null { return mode; }

export interface PlayItem { weapon: ItemData | null; profile: MotionProfile; seq: SequenceStep[] }

/** The loop of one class: its weapons (or one per profile) in items.yaml order, then bare hands. */
export function playlist(m: HeroAnimMode, cls: Pick<CharacterClassData, 'id' | 'copyOf'>, weapons: readonly ItemData[],
  motion: WeaponMotionData, poses: readonly string[]): PlayItem[] {
  const has = sheetProfiles(poses);
  const usable = weapons.filter((w) => w.type === 'weapon' && w.family && w.usableBy.includes(cls.copyOf ?? cls.id));
  const out: PlayItem[] = [];
  const seen = new Set<MotionProfile>();
  for (const w of [...usable, null]) {
    // D-HW43: the step of the family's list the sheet carries (a staff: heavy, else bludgeon); none: not shown
    const { keys, profile, fellBack } = resolveProfile(motion, cls.id, w?.family ?? null, has);
    if (fellBack || keys === 'attack' || profile === 'attack') continue;
    if (m === 'profiles' && seen.has(profile)) continue;
    seen.add(profile);
    out.push({ weapon: w, profile, seq: profileSequence(keys, motion.profiles[profile]) });
  }
  return out;
}

/** The item and step `t` frames into a playlist (each item plays its sequence once). */
export function playAt(list: readonly PlayItem[], t: number): { item: PlayItem; step: SequenceStep } | null {
  const total = list.reduce((n, p) => n + sequenceLength(p.seq), 0);
  if (!total) return null;
  let u = ((Math.floor(t) % total) + total) % total;
  for (const item of list) {
    const n = sequenceLength(item.seq);
    if (u < n) {
      for (const step of item.seq) {
        if (u < step.frames) return { item, step };
        u -= step.frames;
      }
    }
    u -= n;
  }
  return null;
}

class HeroMotionPreview {
  private clock = 0;
  private lists = new Map<number, PlayItem[]>();

  tick(view: PartySpriteView, classes: readonly CharacterClassData[], dt: number): void {
    if (!mode || !weaponArt.motion) return;
    this.clock += dt;
    classes.forEach((cls, i) => {
      const poses = view.heroPoses(i);
      if (!poses) return;
      let list = this.lists.get(i);
      if (!list) this.lists.set(i, list = playlist(mode!, cls, ItemRegistry.getAllByType('weapon'), weaponArt.motion!, poses));
      const at = playAt(list, this.clock + i * 9);
      if (!at) return;
      view.weaponOverride.set(i, at.item.weapon);
      view.frameOverride.set(i, at.step.frame);
      // D-HW38: the attack's frames play in its animation (weapon-motion.yaml weaponHands.animations)
      view.animOverride.set(i, `attack_${drawnOf(at.item.profile)}`);
    });
  }

  reset(): void { this.clock = 0; this.lists.clear(); }
}

export const heroMotionPreview = new HeroMotionPreview();
