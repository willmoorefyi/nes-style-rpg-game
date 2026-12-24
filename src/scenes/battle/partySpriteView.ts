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
import { weaponArt, type WeaponArt, type WeaponFrames } from '../../rendering/WeaponArt.js';
import type { WeaponMotionData } from '../../types/weapons.js';
import { forcedWeapon, weaponOverlayOn } from '../../core/weaponOverlay.js';
import { buildPartySprite } from './partySprites.js';
import { stoneTextures } from './fx/stoneTextures.js';
import { REST_TEXTURES } from './ActiveHeroMarker.js';
import { HeroWeaponView, type WeaponOverlay, type WeaponStyle } from './weapon/HeroWeaponView.js';
import type { MoveKey, NamedStepFrame, OverlayState } from '../../types/attackMoves.js';
import { debugOffhand, debugShownWeapon } from './weapon/offhand.js';
import { ThrownWeapon } from './weapon/ThrownWeapon.js';
import { RemixGear } from '../../data/RemixGear.js';
import type { ProfileMotion } from '../../types/weapons.js';
import { frameIndex } from './weapon/heroFrames.js';
import { isAttackPose, profileFrame } from './weapon/profileChoreography.js';
import { classOfSheet, heroKeys, heroWeapon } from './weapon/weaponProfiles.js';
import { isMoveKeys, resolveMove, shownPiece, type ResolvedMove } from '../../data/attackMoves.js';
import { setHeroWeaponBoxes, type HeroBox } from './heroBody.js';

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
  /** Pass RA E6: the overlay state of the move's current step (the move stage, the preview loop); without one a
   *  class with moves shows its `rest` state, every other class its weapon. */
  readonly overlayOverride = new Map<number, OverlayState>();
  /** Pass RA E8: the item's own frame an `overlay: named` step shows (set beside `overlayOverride`). */
  readonly namedOverride = new Map<number, NamedStepFrame>();
  /** Pass RA-F: the key of its move a member shows now (the move stage sets it step by step): on a sheet that carries
   *  the move an attack pose then shows that key's own frame, `mv_<id>_k<key>`, so a move may have more keys than
   *  the choreography has poses. */
  readonly keyOverride = new Map<number, MoveKey>();
  /** Pass RA E7: a member's off-hand item (tests, previews); else the debug scenario's (weapon/offhand.ts). */
  readonly offhandOverride = new Map<number, ItemData | null>();
  private shown: ({ pose: BattlePose; stone: boolean } | undefined)[] = [];
  /** Pass RA E7: the off-hand weapon's view of a member whose move is `dual` (made when it first holds one). */
  private offs: (HeroWeaponView | null)[] = [];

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
      this.offs[i]?.destroy();
      this.offs[i] = null;
      this.weapons[i] = this.viewFor(built.sprite, built.art);
      if (this.weapons[i]) void this.art.load();
    }
  }

  private viewFor(sprite: Container, art: BattleFrames | null): HeroWeaponView | null {
    if (!art?.hero || !weaponOverlayOn() || !(sprite instanceof Sprite)) return null;
    return new HeroWeaponView(sprite, art.hero, this.art);
  }

  /** The weapon member i shows (override, `&weapon=`, else a debug scenario's `showWeapon`, else its own). */
  weaponOf(i: number): ItemData | null {
    const id = forcedWeapon();
    const forced = id ? ItemRegistry.getItem(id) ?? RemixGear.get(id) ?? null : null;   // a Remix draft: previews only
    const opts = this.weaponOverride.has(i) ? { override: this.weaponOverride.get(i) ?? null, forced } : { forced };
    return heroWeapon(debugShownWeapon(i) ?? this.ownPiece(i), opts);
  }

  /** Pass RW: member i's own weapon, or the off-hand piece its class's move is drawn for (attackMoves.ts `shownPiece`). */
  private ownPiece(i: number): ItemData | null {
    const c = this.party[i];
    return c ? shownPiece(this.art.motion, this.classOf(i), c.getEquipped('weapon'), c.getEquipped('shield')) : null;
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

  /** Pass RG: the motion of member i's weapon profile (null: an old sheet, no motion data, the core attack). */
  private motionOf(i: number): ProfileMotion | null {
    const hero = this.arts[i]?.hero;
    const m = this.art.motion;
    if (!hero || !m || !this.weapons[i] || this.moveOf(i)) return null;     // a class with attack moves (pass RA) plays its move, never a profile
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

  /** The frame name member i shows for `pose` (an @hw sheet: through its weapon profile, or its move's keys).
   *  `key` (pass RA-F): the move's key an attack pose stands for; its own frame on a sheet that carries the move. */
  frameName(i: number, pose: string, key?: MoveKey): string {
    const hero = this.arts[i]?.hero;
    const want = this.frameOverride.get(i) ?? pose;
    if (!hero) return want;
    const keys = heroKeys(this.art.motion, this.classOf(i), this.weaponOf(i), hero.poses).keys;
    const named = key !== undefined && want === pose && isAttackPose(pose) && isMoveKeys(keys) ? `${keys}_k${key}` : null;
    if (named && hero.poses.includes(named)) return named;
    return hero.poses[frameIndex(hero.poses, profileFrame(want, keys))] ?? 'ready';
  }

  /** The weapon motion data (null until it has loaded). */
  get motion(): WeaponMotionData | null { return this.art.motion; }
  /** The atlas frames of the weapon member i shows (E4: a thrown weapon's own sprite); null without art. */
  weaponFrames(i: number): WeaponFrames | null {
    const w = this.weaponOf(i);
    return w ? this.art.frames(w) : null;
  }

  /** How member i's weapon is drawn now (E6). `named` has no drawing of its own yet: it draws as `shown`. */
  overlayOf(i: number): WeaponOverlay {
    const o = this.overlayOverride.get(i) ?? this.moveOf(i)?.rest ?? 'shown';
    return o === 'named' ? 'shown' : o;
  }

  /** Pass RA3: how member i's weapon is drawn now: the overlay state, its move's place (`float`, `mount`; a dual
   *  class's main hand is `held`), a `named` step's frame, and the float place's bob outside a move. A class without
   *  moves: the plain held weapon. */
  styleOf(i: number): WeaponStyle {
    const place = this.moveOf(i)?.move.place;
    const named = this.overlayOverride.get(i) === 'named' ? this.namedOverride.get(i) : undefined;
    const bob = place === 'float' && !this.overlayOverride.has(i) ? this.art.motion?.places?.float.bob : undefined;
    return { overlay: this.overlayOf(i), place: place === 'float' || place === 'mount' ? place : 'held', named, bob };
  }

  /** Pass RA E7: the item in member i's off hand when its move is `dual` (null: an empty fist, nothing drawn). */
  offhandOf(i: number): ItemData | null {
    if (this.moveOf(i)?.move.place !== 'dual') return null;
    if (this.offhandOverride.has(i)) return this.offhandOverride.get(i) ?? null;
    // task T2: what the off-hand slot holds: a second weapon, or a piece with a family (pass RW: the blade dancer's
    // fan, beside a blade or in both hands when the fan is the piece it shows); a debug scenario's `offhand` wins
    const worn = this.party[i]?.getEquipped('shield') ?? null;
    const own = worn && (worn.type === 'weapon' || worn.family) ? worn : null;
    return debugOffhand(i) ?? (own && own.type !== 'weapon' ? { ...own, type: 'weapon' } : own);
  }

  /** Member i's off-hand weapon view (tests, previews); null until it has held one. */
  offView(i: number): HeroWeaponView | null { return this.offs[i] ?? null; }

  /** Show member i's last pose again (its overlay state changed between two poses: a thrown weapon came back). */
  reshow(i: number): void {
    const s = this.shown[i];
    if (s) this.show(i, s.pose, s.stone);
  }

  /** The weapon's box at `pose` (`key`: the move's key it stands for) in the sprite's parent space (E4: where a
   *  projectile leaves from); null without one. */
  weaponRect(i: number, pose: BattlePose, key?: MoveKey): HeroBox | null {
    const sprite = this.sprites[i];
    const box = this.weapons[i]?.boxAt(this.frameName(i, pose, key));
    return box && sprite ? { x: sprite.x + box.x * sprite.scale.x, y: sprite.y + box.y * sprite.scale.y, width: box.width * sprite.scale.x, height: box.height * sprite.scale.y } : null;
  }

  /** Show `pose` on member i (stone: the grey copies). */
  show(i: number, pose: BattlePose, stone: boolean): void {
    this.shown[i] = { pose, stone };
    const art = this.arts[i];
    const sprite = this.sprites[i];
    if (!art || !(sprite instanceof Sprite)) return;
    let tex: Texture;
    const view = this.weapons[i];
    if (art.hero) {
      const name = this.frameName(i, pose, this.keyOverride.get(i));
      tex = art.hero.textures[art.hero.poses.indexOf(name)] ?? art.frames[0];
      if (view) {
        const mv = this.moveOf(i);   // pass RA: a class with moves holds a weapon outside its lists by its fallback group
        const via = mv ? { group: mv.group, only: mv.groupOnly } : undefined;
        const anim = this.frameOverride.has(i) ? this.animOverride.get(i) : undefined;
        const style = this.styleOf(i);
        view.setWeapon(this.weaponOf(i), via, style);
        view.show(name, stone, anim);
        // E7: the off-hand weapon after the main one, so it sits next to the body on its layer every time
        const off = this.offhandOf(i);
        if (off && !this.offs[i]) this.offs[i] = new HeroWeaponView(sprite, art.hero, this.art);
        this.offs[i]?.setWeapon(off, via, { overlay: style.overlay, place: 'off' });
        this.offs[i]?.show(name, stone, anim);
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
    for (const w of [...this.weapons, ...this.offs]) w?.destroy();
    this.thrown.destroy();
  }
}
