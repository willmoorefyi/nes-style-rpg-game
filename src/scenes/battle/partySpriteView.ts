/**
 * The party's battle sprites (pass HW P1, docs/HERO_WEAPON_PLAN.md 2.9: moved out of BattleDisplayManager so the
 * weapon overlay has room): creating them, the late-art swap, and showing a pose. A redrawn `<class>@hw` sheet (the
 * overlay on) is read by frame name: the attack choreography's poses map onto the hero's weapon profile, and its
 * HeroWeaponView draws the weapon and the fist at the frame's grip.
 */
import { Sprite, type Container, type Texture } from 'pixi.js';
import type { Character } from '../../entities/Character.js';
import type { ItemData } from '../../types/index.js';
import { BATTLE_POSES, type BattleFrames, type BattlePose } from '../../rendering/CharacterAtlas.js';
import { ItemRegistry } from '../../data/ItemRegistry.js';
import { weaponArt, type WeaponArt } from '../../rendering/WeaponArt.js';
import { forcedWeapon, weaponOverlayOn } from '../../core/weaponOverlay.js';
import { buildPartySprite } from './partySprites.js';
import { stoneTextures } from './fx/stoneTextures.js';
import { REST_TEXTURES } from './ActiveHeroMarker.js';
import { HeroWeaponView } from './weapon/HeroWeaponView.js';
import { frameIndex } from './weapon/heroFrames.js';
import { profileFrame } from './weapon/profileChoreography.js';
import { classOfSheet, heroKeys, heroWeapon } from './weapon/weaponProfiles.js';
import { resolveMove, type ResolvedMove } from '../../data/attackMoves.js';
import { setHeroWeaponBoxes } from './heroBody.js';

export class PartySpriteView {
  readonly sprites: Container[] = [];
  private arts: (BattleFrames | null)[] = [];
  private weapons: (HeroWeaponView | null)[] = [];
  /** Preview / scenario: a weapon per member (null: bare hands) and a frame shown over the pose. */
  readonly weaponOverride = new Map<number, ItemData | null>();
  readonly frameOverride = new Map<number, string>();
  /** D-HW38: the animation the overridden frame plays in (the preview loop's attack), for the weapon hand rules; the
   *  battle's own frames name their animation by themselves (weaponHands.ts `animationOf`). */
  readonly animOverride = new Map<number, string>();

  constructor(private readonly party: readonly Character[], private readonly art: WeaponArt = weaponArt) {}

  create(layer: Container): void {
    for (let i = 0; i < this.party.length; i++) {
      const built = buildPartySprite(this.party[i], i);
      layer.addChild(built.sprite);
      this.sprites.push(built.sprite);
      this.arts.push(built.art);
      this.weapons.push(this.viewFor(built.sprite, built.art));
    }
    if (this.weapons.some(Boolean)) void this.art.load();
  }

  hasArt(i: number): boolean { return !!this.arts[i]; }

  /** Late art: rebuild the placeholders; `swap(i, next)` puts each new sprite in its slot. */
  upgrade(swap: (i: number, next: Container) => void): void {
    for (let i = 0; i < this.sprites.length; i++) {
      if (this.arts[i]) continue;
      const built = buildPartySprite(this.party[i], i);
      if (!built.art) continue;
      this.arts[i] = built.art;
      swap(i, built.sprite);
      this.weapons[i]?.destroy();
      this.weapons[i] = this.viewFor(built.sprite, built.art);
      if (this.weapons[i]) void this.art.load();
    }
  }

  private viewFor(sprite: Container, art: BattleFrames | null): HeroWeaponView | null {
    if (!art?.hero || !weaponOverlayOn() || !(sprite instanceof Sprite)) return null;
    return new HeroWeaponView(sprite, art.hero, this.art);
  }

  /** The weapon member i shows (override, `&weapon=`, else its own). */
  weaponOf(i: number): ItemData | null {
    const id = forcedWeapon();
    const forced = id ? ItemRegistry.getItem(id) ?? null : null;
    const opts = this.weaponOverride.has(i) ? { override: this.weaponOverride.get(i) ?? null, forced } : { forced };
    return heroWeapon(this.party[i]?.getEquipped('weapon') ?? null, opts);
  }

  /** The class member i's weapon-motion rows are read for: its redrawn sheet's, else its own id. */
  private classOf(i: number): string {
    const hero = this.arts[i]?.hero;
    return hero ? classOfSheet(hero.id) : this.party[i]?.classData.id ?? '';
  }

  /** Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): the attack move member i plays with the weapon it shows, or null (its
   *  class has no moves, or the motion data is not loaded). */
  moveOf(i: number): ResolvedMove | null {
    return i >= 0 && i < this.party.length ? resolveMove(this.art.motion, this.classOf(i), this.weaponOf(i)?.family ?? null) : null;
  }

  /** The frame name member i shows for `pose` (an @hw sheet: through its weapon profile, or its move's keys). */
  frameName(i: number, pose: string): string {
    const hero = this.arts[i]?.hero;
    const want = this.frameOverride.get(i) ?? pose;
    if (!hero) return want;
    const keys = heroKeys(this.art.motion, this.classOf(i), this.weaponOf(i), hero.poses).keys;
    return hero.poses[frameIndex(hero.poses, profileFrame(want, keys))] ?? 'ready';
  }

  /** Show `pose` on member i (stone: the grey copies). */
  show(i: number, pose: BattlePose, stone: boolean): void {
    const art = this.arts[i];
    const sprite = this.sprites[i];
    if (!art || !(sprite instanceof Sprite)) return;
    let tex: Texture;
    const view = this.weapons[i];
    if (art.hero) {
      const name = this.frameName(i, pose);
      tex = art.hero.textures[art.hero.poses.indexOf(name)] ?? art.frames[0];
      if (view) {
        const mv = this.moveOf(i);   // pass RA: a class with moves holds a weapon outside its lists by its fallback group
        view.setWeapon(this.weaponOf(i), mv ? { group: mv.group, only: mv.groupOnly } : undefined);
        view.show(name, stone, this.frameOverride.has(i) ? this.animOverride.get(i) : undefined);
        setHeroWeaponBoxes(sprite, view.boxAt(this.frameName(i, 'attack')), view.box);
      }
    } else {
      // pass RA E9: the preview's frame on an old sheet too (a core pose; any other name keeps the battle's pose)
      const over = BATTLE_POSES.indexOf(this.frameOverride.get(i) as BattlePose);
      tex = art.frames[over >= 0 ? over : BATTLE_POSES.indexOf(pose)] ?? art.frames[0];
    }
    REST_TEXTURES.set(sprite, art.frames[0]);
    sprite.texture = stone ? stoneTextures.of(tex) : tex;
  }

  /** The frame names of member i's redrawn sheet (null: an old sheet or a placeholder). */
  heroPoses(i: number): readonly string[] | null { return this.arts[i]?.hero?.poses ?? null; }

  /** Member i's weapon view (tests, previews). */
  weaponView(i: number): HeroWeaponView | null { return this.weapons[i] ?? null; }

  destroy(): void {
    for (const w of this.weapons) w?.destroy();
  }
}
