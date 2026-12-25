/**
 * Pass HW P1 previews (docs/HERO_WEAPON_PLAN.md 3, the user's review): a debug scenario's `heroAnim` makes every hero
 * with a redrawn sheet loop in place: `profiles` plays each motion its class reaches once (slash, heavy, thrust,
 * a staff's heavy or bludgeon, punch bare-handed), `weapons` every weapon of the original it can equip, then bare hands. The battle
 * itself runs on; only the shown frame and the held weapon are overridden.
 * Pass RA (docs/REMIX_ATTACK_PLAN.md E9): `moves` loops a class's attack moves: the preview weapons of its
 * `classFamilies` (weapon-motion.yaml; src/data/PreviewWeapons.ts), then every weapon it can equip, then bare hands,
 * each on the move it resolves to (the move's own sequence). A class without moves, or a sheet without a move's keys,
 * plays the family's profile keys down to the core attack key, so a hero whose new sheet has not landed still loops.
 */
import type { CharacterClassData, ItemData } from '../../../types/index.js';
import type { MotionProfile, WeaponMotionData } from '../../../types/weapons.js';
import { ItemRegistry } from '../../../data/ItemRegistry.js';
import { profileFor, resolveProfile, sheetProfiles } from '../../../data/heroProfiles.js';
import { classFamiliesOf, hitStep } from '../../../data/attackMoves.js';
import { PreviewWeapons } from '../../../data/PreviewWeapons.js';
import { weaponArt } from '../../../rendering/WeaponArt.js';
import { moveSequence, profileSequence, profileSteps, sequenceLength, type SequenceStep } from './profileChoreography.js';
import { heroKeys } from './weaponProfiles.js';
import type { PartySpriteView } from '../partySpriteView.js';

export type HeroAnimMode = 'profiles' | 'weapons' | 'moves';

let mode: HeroAnimMode | null = null;

/** Set by the debug scenario loader before the battle starts (null: off). */
export function setHeroAnim(m: HeroAnimMode | null): void { mode = m; }
export function heroAnimMode(): HeroAnimMode | null { return mode; }

/** `anim`: the animation its frames play in (weapon-motion.yaml `weaponHands.animations`; a move's `attack_mv_<id>`). */
export interface PlayItem { weapon: ItemData | null; profile: MotionProfile | 'attack'; seq: SequenceStep[]; anim: string }

/** The loop of one class: its weapons (or one per profile) in items.yaml order, then bare hands. `moves`: the
 *  `preview` weapons of its class families first. */
export function playlist(m: HeroAnimMode, cls: Pick<CharacterClassData, 'id' | 'copyOf'>, weapons: readonly ItemData[],
  motion: WeaponMotionData, poses: readonly string[], preview: readonly ItemData[] = []): PlayItem[] {
  const has = sheetProfiles(poses);
  const usable = weapons.filter((w) => w.type === 'weapon' && w.family && w.usableBy.includes(cls.copyOf ?? cls.id));
  if (m === 'moves') {
    const fams = classFamiliesOf(motion, cls.id) ?? [];
    return [...fams.flatMap((f) => preview.filter((w) => w.family === f)), ...usable, null].map((w) => {
      const family = w?.family ?? null;
      const hk = heroKeys(motion, cls.id, w, poses);
      // a class without moves (or with none drawn): the three keys on the timing of the profile it plays
      const profile = hk.profile === 'attack' ? profileFor(motion, cls.id, family, has) : hk.profile;
      // E6: a move's step shows its overlay state (none named: shown), as in battle (moveStage.ts)
      const steps = hk.move ? hk.move.move.sequence.map((s) => ({ ...s, overlay: s.overlay ?? 'shown' as const })) : profileSteps(motion.profiles[profile]);
      return { weapon: w, profile: hk.profile, seq: moveSequence(hk.keys, steps, hk.move ? hitStep(hk.move.move) : 2),
        anim: hk.keys === 'attack' ? 'attack_core' : `attack_${hk.keys}` };   // a move's keys: attack_mv_<id>
    });
  }
  const out: PlayItem[] = [];
  const seen = new Set<MotionProfile>();
  for (const w of [...usable, null]) {
    // D-HW43: the step of the family's list the sheet carries (a staff: heavy, else bludgeon); none: not shown
    const { keys, profile, fellBack } = resolveProfile(motion, cls.id, w?.family ?? null, has);
    if (fellBack || keys === 'attack' || profile === 'attack') continue;
    if (m === 'profiles' && seen.has(profile)) continue;
    seen.add(profile);
    out.push({ weapon: w, profile, seq: profileSequence(keys, motion.profiles[profile]), anim: `attack_${keys}` });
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
      // an old sheet (no named frames) loops in `moves` only: its core attack poses
      const poses = view.heroPoses(i) ?? (mode === 'moves' ? [] : null);
      if (!poses) return;
      let list = this.lists.get(i);
      if (!list) this.lists.set(i, list = playlist(mode!, cls, ItemRegistry.getAllByType('weapon'), weaponArt.motion!, poses, PreviewWeapons.all()));
      const at = playAt(list, this.clock + i * 9);
      if (!at) return;
      view.weaponOverride.set(i, at.item.weapon);
      view.frameOverride.set(i, at.step.frame);
      // D-HW38: the attack's frames play in its animation (weapon-motion.yaml weaponHands.animations)
      view.animOverride.set(i, at.item.anim);
      if (at.step.overlay) view.overlayOverride.set(i, at.step.overlay); else view.overlayOverride.delete(i);
      if (at.step.named) view.namedOverride.set(i, at.step.named); else view.namedOverride.delete(i);
    });
  }

  reset(): void { this.clock = 0; this.lists.clear(); }
}

export const heroMotionPreview = new HeroMotionPreview();
