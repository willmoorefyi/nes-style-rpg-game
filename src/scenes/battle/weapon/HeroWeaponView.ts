/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.1 B1, 2.9): a hero's weapon and fist patch, drawn as siblings of its body
 * sprite in the same layer (PixiJS 8 cannot draw a child behind its parent): `back` weapon under the body, `front`
 * weapon over it and the fist over the weapon. The body stays the party sprite every reader already reads (D-HW11);
 * the siblings copy its transform, alpha, visibility and tint on every render (`onRender`), so a lunge, a shake, the
 * KO fade, a status tint and the run-away mirror carry the weapon too.
 * Pass HW-S: a blade of a family the sheet's `bladeHold` opts in is held by that table (bladeHold.ts): its grip
 * replaces the recorded one, and on a `front` hold the fist sprite shows the frame's over texture (the fist's own px)
 * instead of the fist band's patch. Every other weapon takes the paths below unchanged.
 * Pass HW-F: the sheet may hold one table a hold group (hammer and axe, staff ...); a frame with a row is placed by
 * the row alone (bladeHold.ts `placeHold`), so the idle hold, the midpoint grip and the carry grip are not consulted.
 * D-HW45: a nunchaku is two sticks and a chain on every frame but the flail keys (twoStick.ts): the weapon sprite is
 * the held stick, the chain and the second stick are TwoStickSprites' (a tucked second stick under the body).
 */
import { Graphics, Sprite, Texture, type Container } from 'pixi.js';
import type { ItemData } from '../../../types/index.js';
import type { HeroSheetFrames } from '../../../rendering/heroSheet.js';
import { WEAPON_SCALE, type WeaponArt } from '../../../rendering/WeaponArt.js';
import { stoneTextures } from '../fx/stoneTextures.js';
import { namedFrame, placeNamed, placeWeapon, placeholderBar, unionBox, WHIRL_STEP, type Box, type Grip, type Placement } from './gripPlacement.js';
import type { WeaponFrames } from '../../../rendering/WeaponArt.js';
import { idleHoldFor, placeHeld, type HeldPose } from './idleHold.js';
import { restOnGround } from './groundRule.js';
import { midFramesCached, midGrip, midGripFor, type MidPose } from './midGrip.js';
import { classOfSheet } from './weaponProfiles.js';
import { handGrip } from './weaponHands.js';
import { carryGripFor } from './carryGrip.js';
import { bladeGrip, holdOf, placeHold, type BladeGrip, type HoldPlace, type HoldVia } from './bladeHold.js';
import { twoStickApplies, twoStickLayout } from './twoStick.js';
import { TwoStickSprites } from './TwoStickSprites.js';

export class HeroWeaponView {
  readonly weapon = new Sprite(Texture.EMPTY);
  readonly fist = new Sprite(Texture.EMPTY);
  readonly bar = new Graphics();
  private placed: Placement | null = null;
  private barOn = false;
  private fistOn = false;
  private item: ItemData | null = null; private via: HoldVia | undefined;
  /** D-HW38: the animation the shown frame plays in (weaponHands.ts `animationOf`), or undefined (unknown). */
  private anim: string | undefined;
  /** HW-F: how the shown frame's hold row is placed (bladeHold.ts `placeHold`), or undefined (no hold applied). */
  private hold: HoldPlace | undefined;
  /** A named-frame weapon (the nunchaku) on `flail_whirl`: its frames alternate while the key holds. */
  private whirl: { g: Grip; wf: WeaponFrames; stone: boolean; tick: number } | null = null;
  /** D-HW45: the chain and the second stick of a two-stick weapon (its layout is null on every other frame). */
  readonly sticks = new TwoStickSprites(() => this.body);

  constructor(private body: Sprite, private readonly hero: HeroSheetFrames, private readonly art: WeaponArt) {
    for (const s of [this.weapon, this.fist, this.bar]) {
      s.visible = false;
      s.label = 'heroWeapon';
      s.onRender = () => this.follow(s);
    }
  }

  /** The late-art swap: the new body sprite keeps the weapon (D-HW11). */
  rebind(body: Sprite): void {
    this.body = body;
    this.order();
  }

  /** Pass RA: `via`, the fallback hold group of a class with attack moves (bladeHold.ts `holdTableFor`). */
  setWeapon(item: ItemData | null, via?: HoldVia): void { this.item = item; this.via = via; }
  get weaponItem(): ItemData | null { return this.item; }

  /** Show frame `name` (a column of the sheet): the weapon at its grip, the fist patch, or nothing.
   *  D-HW38: `anim` is the animation it plays in (`idle`, `walk`, `cast`, `attack_slash` ...; weapon-motion.yaml
   *  `weaponHands.animations`); the grip is the frame's recorded one unless that animation overrides it (another hand,
   *  layer or point), and with no animation (a single pose, the class preview) the frame's own animation, if it has
   *  only one, else the recorded grip. */
  show(name: string, stone: boolean, anim?: string): void {
    const hg = this.gripAt(name, anim);
    const g: Grip | undefined = hg.grip ?? undefined;
    this.anim = hg.anim;
    this.hold = holdOf(hg);
    const wf = this.item && g ? this.art.frames(this.item) : null;
    this.whirl = wf?.named && g && name === 'flail_whirl' ? { g, wf, stone, tick: 0 } : null;
    const two = this.art.motion?.twoStick;
    const floor = this.hero.footRow === undefined ? undefined : this.hero.footRow + 1;   // the soles' bottom edge
    this.sticks.show(two && wf?.twoStick && g && twoStickApplies(two, this.item?.family, name)
      ? twoStickLayout(two, classOfSheet(this.hero.id), name, g, wf.twoStick, floor) : null, wf, stone, WEAPON_SCALE);
    this.placed = wf && g ? this.placeAt(name, g, wf, stone, 0) : null;
    this.weapon.visible = !!this.placed;
    // The z-order is the placement's (a hold override may change it, D-HW35), not only the recorded grip's.
    // The fist patch is cut round the recorded grip's hand: a hold that names its own fist (the thief's front fist on
    // the kneel) holds the weapon in another hand, so that patch is not drawn (D-HW36).
    // HW-F: a hold row replaces the idle hold, so its own-fist override never applies (the row's over cell does).
    const ownFist = !!(this.placed && !wf?.named && !this.hold && this.holdAt(name)?.fist);
    // D-HW38: an override that moves the grip to another point or hides the hand (H7) has no correct patch (the
    // atlas holds the recorded hand's only), so none is drawn, at the old hand or the new.
    // HW-S: a blade hold draws its own over texture instead (the hand's own px, right for any grip point and angle);
    // `hg.over` is undefined when no hold applied, so every other weapon keeps the expression above.
    // The over px are drawn twice (body, then this sprite, both at the body's alpha: `follow`), as the fist patch
    // always was: during the KO fade they are slightly denser than the body. At most a fist's px, accepted.
    const patchTex = !ownFist && hg.patch ? this.hero.fists[this.hero.poses.indexOf(name)] : null;
    const fistTex = this.placed && this.placed.z === 'front' ? (hg.over !== undefined ? hg.over : patchTex) : null;
    this.fistOn = !!fistTex;
    this.fist.visible = this.fistOn;
    if (fistTex) this.fist.texture = stone ? stoneTextures.of(fistTex) : fistTex;
    this.barOn = !!(this.item && g && !wf && this.art.atlasFailed);
    this.bar.visible = this.barOn;
    if (this.barOn && g) {
      const [x0, y0, x1, y1] = placeholderBar(g).map((v) => v * WEAPON_SCALE);
      this.bar.clear().moveTo(x0, y0).lineTo(x1, y1).stroke({ width: 3 * WEAPON_SCALE, color: stone ? 0x9a9a9a : 0xb8b8c8 });
    }
    this.order(this.placed?.z ?? g?.z ?? 'back');
  }

  /** Place (and texture) the weapon at frame `name`: a named frame for a drawn-frame weapon, else its angle. */
  private placeAt(name: string, g: Grip, wf: WeaponFrames, stone: boolean, tick: number): Placement | null {
    const lay = this.sticks.layout;
    if (wf.named && !lay) {
      const k = namedFrame(name, tick);
      const f = wf.named.frames[k];
      if (!f) return null;
      this.weapon.texture = (stone ? wf.named.stone : wf.named.textures)[k];
      return placeNamed(g, f, WEAPON_SCALE);
    }
    const p = lay ? placeWeapon(lay.held, wf.frames, WEAPON_SCALE) : this.placeAngled(name, g, wf);
    if (p) this.weapon.texture = (stone ? wf.stone : wf.textures)[p.index];
    return p;
  }

  /** The weapon's box at frame `name` (the contact frame for the lunge's reach), local px; null without one. */
  boxAt(name: string, anim?: string): Box | null {
    const hg = this.gripAt(name, anim);
    const g = hg.grip;
    const wf = this.item && g ? this.art.frames(this.item) : null;
    if (!wf || !g) return null;
    if (wf.named) {
      const f = wf.named.frames[namedFrame(name)];
      return f ? placeNamed(g, f, WEAPON_SCALE).box : null;
    }
    const was = this.anim;
    const held = this.hold;
    this.anim = hg.anim;
    this.hold = holdOf(hg);
    try {
      return this.placeAngled(name, g, wf)?.box ?? null;
    } finally {
      this.anim = was;
      this.hold = held;
    }
  }

  /** D-HW38: frame `name`'s grip inside animation `anim` (weaponHands.ts), from the atlas's recorded grip.
   *  HW-S: the sheet's blade hold first (bladeHold.ts), for a weapon of an opted-in family on a frame with a row;
   *  `show` and `boxAt` both come through here, so the lunge's reach follows the hold too. */
  private gripAt(name: string, anim: string | undefined): BladeGrip<Texture> {
    const hands = this.art.motion?.weaponHands;
    return bladeGrip(this.hero, this.item?.family, name, hands, anim, this.via)
      ?? handGrip(hands, classOfSheet(this.hero.id), name, anim, this.hero.grips[name]);
  }

  /** A rotated weapon at frame `name`: upright and planted on a standing-hold frame (D-HW34), else at its grip.
   *  D-HW36: every placement but a planted hold and a `drop` grip is then rested on the ground (groundRule.ts).
   *  D-HW37: a staff with no hold on this frame (and no `drop` grip) is held at its midpoint (midGrip.ts): the ground
   *  rule then reads the same moved frames, so it turns the staff about the fist, not about the frame's old grip.
   *  HW-F: a frame with a hold row is placed by the row alone (`placeHold`): no idle hold, midpoint or carry grip. */
  private placeAngled(name: string, g: Grip, wf: WeaponFrames): Placement | null {
    const foot = this.hero.footRow;
    if (this.hold) return placeHold(g, this.hold, wf.frames, WEAPON_SCALE, foot, this.art.motion?.groundRule);
    const h = this.holdAt(name);
    const held = h && foot !== undefined ? placeHeld(g, h, wf.frames, WEAPON_SCALE, foot) : null;
    if (held?.planted) return held;
    const mid = !held && !g.drop ? this.midAt(name) : null;
    const frames = mid ? midFramesCached(wf.frames, mid.fraction) : wf.frames;
    const p = held ?? placeWeapon(mid ? midGrip(g, mid) : g, frames, WEAPON_SCALE);
    if (!p || foot === undefined || g.drop) return p;
    return restOnGround(p, frames, WEAPON_SCALE, foot, this.art.motion?.groundRule);
  }

  /** The midpoint grip (D-HW37) of frame `name` with the current weapon, or (D-HW39) its carry grip near the head on
   *  the idle and walk frames, or null. */
  private midAt(name: string): MidPose | null {
    const cls = classOfSheet(this.hero.id);
    return midGripFor(this.art.motion?.midGrip, cls, name, this.item?.family, this.anim)
      ?? carryGripFor(this.art.motion?.carryGrip, cls, name, this.item?.family, this.anim);
  }

  /** The hold (D-HW34) of frame `name` with the current weapon, or null; none without the sheet's soles row. */
  private holdAt(name: string): HeldPose | null {
    if (this.hero.footRow === undefined) return null;
    return idleHoldFor(this.art.motion?.idleHold, classOfSheet(this.hero.id), name, this.item?.family, this.anim);
  }

  /** The whirl's next render frame: every WHIRL_STEP frames the other whirl frame. */
  private spin(): void {
    const w = this.whirl;
    if (!w) return;
    w.tick += 1;
    if (w.tick % WHIRL_STEP === 0) this.placed = this.placeAt('flail_whirl', w.g, w.wf, w.stone, w.tick);
  }

  /** The weapon's box in the body's local px (null: no weapon shown). */
  get box(): Box | null { return this.placed?.box ?? null; }

  /** D-HW38: the shown weapon's layer, over (`front`) or under (`back`) the body (null: no weapon shown). */
  get z(): 'front' | 'back' | null { return this.placed?.z ?? null; }

  /** Body (its local cell) united with the weapon box, local px. */
  extent(cell: Box): Box {
    return this.sticks.extent(this.placed ? unionBox(cell, this.placed.box) : cell);
  }

  private order(z: 'front' | 'back' = this.placed?.z ?? 'back'): void {
    const parent: Container | null = this.body.parent;
    if (!parent) return;
    this.sticks.detach();
    this.place(parent, z);
    this.sticks.attach(this.fist);
  }

  private place(parent: Container, z: 'front' | 'back'): void {
    if (this.weapon.parent === parent && this.fist.parent === parent) {
      const w = parent.getChildIndex(this.weapon);
      const b = parent.getChildIndex(this.body);
      if (z === 'back' ? w + 3 === b : w === b + 1) return;      // already in place
    }
    for (const s of [this.weapon, this.bar, this.fist]) if (s.parent) s.parent.removeChild(s);
    const at = parent.getChildIndex(this.body) + (z === 'back' ? 0 : 1);   // back: under the body; front: over it
    parent.addChildAt(this.fist, at);       // the fist over the weapon, the weapon (or its bar) next to the body
    parent.addChildAt(this.bar, at);
    parent.addChildAt(this.weapon, at);
  }

  /** Copy the body's transform and look; the weapon's local origin sits at the body's local point of its placement. */
  private follow(s: Sprite | Graphics): void {
    const b = this.body;
    if (s === this.weapon) this.spin();
    const on = s === this.weapon ? !!this.placed : s === this.fist ? this.fistOn : this.barOn;
    s.visible = on && b.visible && !!b.parent;
    s.alpha = b.alpha;
    s.tint = b.tint;
    s.scale.set(b.scale.x, b.scale.y);
    const off = s === this.weapon && this.placed ? this.placed : { x: 0, y: 0 };
    s.pivot.set(b.pivot.x - off.x, b.pivot.y - off.y);
    s.position.set(b.x, b.y);
  }

  destroy(): void {
    for (const s of [this.weapon, this.fist, this.bar]) {
      s.onRender = null;
      s.destroy();
    }
    this.sticks.destroy();
  }
}
