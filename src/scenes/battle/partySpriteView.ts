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
import { ThrownWeapon } from './weapon/ThrownWeapon.js';
import { RemixGear } from '../../data/RemixGear.js';
import type { ProfileMotion } from '../../types/weapons.js';
import { frameIndex } from './weapon/heroFrames.js';
import { profileFrame } from './weapon/profileChoreography.js';
import { classOfSheet, heroKeys, heroWeapon } from './weapon/weaponProfiles.js';
import { setHeroWeaponBoxes } from './heroBody.js';

export class PartySpriteView {
  readonly sprites: Container[] = [];
  private arts: (BattleFrames | null)[] = [];
  private weapons: (HeroWeaponView | null)[] = [];
  private readonly thrown = new ThrownWeapon();
  /** Preview / scenario: a weapon per member (null: bare hands) and a frame shown over the pose. */
  readonly weaponOverride = new Map<number, ItemData | null>();
  readonly frameOverride = new Map<number, string>();
  /** D-HW38: the animation the overridden frame plays in (the preview loop's attack), for the weapon hand rules; the
   *  battle's own frames name their animation by themselves (weaponHands.ts `animationOf`). */
  readonly animOverride = new Map<number, string>();

  constructor(private readonly party: readonly Character[], private readonly art: WeaponArt = weaponArt) {}

  create(layer: Container): void {
    for (let i = 0; i < this.party.length; i++) {
      const built = buildPartySprite(this.party[i], i, this.party.length);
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
      const built = buildPartySprite(this.party[i], i, this.party.length);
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
    const forced = id ? ItemRegistry.getItem(id) ?? RemixGear.get(id) ?? null : null;   // a Remix draft: previews only
    const opts = this.weaponOverride.has(i) ? { override: this.weaponOverride.get(i) ?? null, forced } : { forced };
    return heroWeapon(this.party[i]?.getEquipped('weapon') ?? null, opts);
  }

  /** Pass RG: the motion of member i's weapon profile (null: an old sheet, no motion data, the core attack). */
  private motionOf(i: number): ProfileMotion | null {
    const hero = this.arts[i]?.hero;
    const m = this.art.motion;
    if (!hero || !m || !this.weapons[i]) return null;
    const p = heroKeys(m, classOfSheet(hero.id), this.weaponOf(i), hero.poses).profile;
    return p === 'attack' ? null : m.profiles[p] ?? null;
  }

  /** Pass RG: member i attacks from its place (`advance: false`: a thrown chakram, a bow, a gun). */
  ranged(i: number): boolean { return this.motionOf(i)?.advance === false; }

  /** Pass RG: member i's projectile, `off` px from the hand (null: none). `weapon`: the weapon itself, out and back,
   *  the hand empty meanwhile. `shot`: a streak on the way out only. Any other profile shows nothing. */
  throwWeapon(i: number, off: { dx: number; dy: number; back?: true } | null): void {
    const view = this.weapons[i];
    const sprite = this.sprites[i];
    const item = this.weaponOf(i);
    const kind = off ? this.motionOf(i)?.projectile : undefined;
    const wf = view && item && kind === 'weapon' ? this.art.frames(item) : null;
    const on = !!off && (kind === 'shot' ? !off.back : !!wf);
    const box = this.thrown.flying ? { x: 0, y: 0, width: 0, height: 0 } : view?.box;   // read once, at the release
    if (view) view.away = on && !!wf && !!box;
    if (on && off && box && sprite instanceof Sprite) this.thrown.show(sprite, box, wf, off); else this.thrown.hide();
  }

  /** The frame name member i shows for `pose` (an @hw sheet: through its weapon profile). */
  frameName(i: number, pose: string): string {
    const hero = this.arts[i]?.hero;
    const want = this.frameOverride.get(i) ?? pose;
    if (!hero) return want;
    const keys = heroKeys(this.art.motion, classOfSheet(hero.id), this.weaponOf(i), hero.poses).keys;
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
        view.setWeapon(this.weaponOf(i));
        view.show(name, stone, this.frameOverride.has(i) ? this.animOverride.get(i) : undefined);
        setHeroWeaponBoxes(sprite, view.boxAt(this.frameName(i, 'attack')), view.box);
      }
    } else {
      tex = art.frames[BATTLE_POSES.indexOf(pose)] ?? art.frames[0];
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
    this.thrown.destroy();
  }
}
