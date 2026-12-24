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
 * Pass RA-F: a dual class's off-hand view (`place: off`) shows the off hand's own over texture on its fist sprite
 * (heldPlacement.ts `placedGrip`), over its weapon, where the sheet has one; nowhere else has the off hand a patch.
 */
import { Graphics, Sprite, Texture, type Container } from 'pixi.js';
import type { ItemData } from '../../../types/index.js';
import type { HeroSheetFrames } from '../../../rendering/heroSheet.js';
import { WEAPON_SCALE, type WeaponArt } from '../../../rendering/WeaponArt.js';
import { stoneTextures } from '../fx/stoneTextures.js';
import { namedFrame, namedStepFrame, profileStrikeFrame, strikeFrame, placeNamed, placeWeapon, placeholderBar, unionBox, WHIRL_STEP, type Box, type Grip, type Placement } from './gripPlacement.js';
import type { WeaponFrames } from '../../../rendering/WeaponArt.js';
import { classOfSheet } from './weaponProfiles.js';
import { holdOf, type HoldPlace, type HoldVia } from './bladeHold.js';
import { heldIdle, placeApart, placeAngled, placedGrip, type Held, type WeaponPlace } from './heldPlacement.js';
import type { NamedStepFrame } from '../../../types/attackMoves.js';

/** Pass RA E6: how the weapon is drawn on a frame. */
export type WeaponOverlay = 'shown' | 'hidden' | 'drawn';
/** Pass RA3: `overlay` (E6); `place` (heldPlacement.ts); `named` (E8): the item's own drawn frame a move's
 *  `overlay: named` step shows (an item without named frames: its normal sprite); `bob`: the float place's slow
 *  rise and fall outside a move (native px, frames a cycle). */
export interface WeaponStyle { overlay?: WeaponOverlay; place?: WeaponPlace; named?: NamedStepFrame; bob?: { amplitude: number; period: number } }
import { twoStickApplies } from './twoStick.js';
import { chainLayout, handOf, swingFrom } from './chainSwing.js';
import { tautRule } from './groundRule.js';
import type { GroundRuleData } from '../../../types/weapons.js';
import { TwoStickSprites } from './TwoStickSprites.js';

export class HeroWeaponView {
  readonly weapon = new Sprite(Texture.EMPTY);
  readonly fist = new Sprite(Texture.EMPTY);
  readonly bar = new Graphics();
  private placed: Placement | null = null;
  away = false;   // pass RG: the weapon is in the air (ThrownWeapon draws it): no weapon or fist patch in the hand
  private barOn = false;
  private fistOn = false;
  private item: ItemData | null = null; private via: HoldVia | undefined; private style: WeaponStyle = {};
  private bobTick = 0;
  /** D-HW38: the animation the shown frame plays in (weaponHands.ts `animationOf`), or undefined (unknown). */
  private anim: string | undefined;
  /** HW-F: how the shown frame's hold row is placed (bladeHold.ts `placeHold`), or undefined (no hold applied). */
  private hold: HoldPlace | undefined;
  /** A named-frame weapon (the nunchaku) on `flail_whirl`: its frames alternate while the key holds. */
  private whirl: { name: string; g: Grip; wf: WeaponFrames; stone: boolean; tick: number } | null = null;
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

  /** Pass RA: `via`, the fallback hold group of a class with attack moves (bladeHold.ts `holdTableFor`); `style`:
   *  E6 `overlay` (`hidden` draws nothing in the hand, `drawn` the weapon's second sprite, its normal one when it
   *  has none), and RA3's place, named frame and bob (`WeaponStyle`). */
  setWeapon(item: ItemData | null, via?: HoldVia, style: WeaponStyle = {}): void { this.item = item; this.via = via; this.style = style; }
  get weaponItem(): ItemData | null { return this.item; }
  /** The weapon drawn now: none while the overlay is hidden. */
  private get drawnItem(): ItemData | null { return this.style.overlay === 'hidden' ? null : this.item; }
  private get where(): WeaponPlace { return this.style.place ?? 'held'; }
  /** Pass RW: a chain weapon with a head (a flail) is the whole weapon, its chain taut, on a strike frame (its
   *  `drawn` set), and handle, chain and hanging head on every other. RA-I-222: of a move's frames only the hit
   *  key is taut; on the others the head swings (chainSwing.ts). The pieces are drawn in a hand (`chained`: held, and
   *  a flail in the off hand, taut on the off hand's own hit key), so a mounted flail stays the taut whole sprite. */
  private framesOf(item: ItemData, name = ''): WeaponFrames | null {
    const wf = this.art.frames(item);
    return this.style.overlay === 'drawn' || this.taut(wf, name) ? wf?.drawn ?? wf : wf;
  }
  private taut(wf: WeaponFrames | null, name: string): boolean {
    return !!wf?.twoStick?.head && strikeFrame(name) && !(this.chained(wf) && !!this.swingFrom(name));
  }
  /** The ground rule on frame `name`: a taut flail's tolerates no dip (groundRule.ts `tautRule`). */
  private ground(name: string): GroundRuleData | undefined {
    const rule = this.art.motion?.groundRule;
    return this.item && this.taut(this.art.frames(this.item), name) ? tautRule(rule) : rule;
  }
  /** RA-I-222: the frame before move frame `name` when the chain swings on it (null: no move frame, or its hit key). */
  private swingFrom(name: string): string | null { return swingFrom(this.art.motion, classOfSheet(this.hero.id), name, handOf(this.where)); }
  /** Whether the weapon is drawn as handle, chain and far piece here: in the weapon hand, or a flail in the off hand. */
  private chained(wf: WeaponFrames | null): boolean { return this.where === 'held' || (this.where === 'off' && !!wf?.twoStick?.head); }
  /** Pass RW: a weapon with named frames and no chain (a whip) shows them at rest and on a move's named steps; on a
   *  weapon profile's attack it is its own turned sprite. The nunchaku (a chain weapon) is always its named frames. */
  private usesNamed(wf: WeaponFrames, name: string): boolean {
    return !!wf.named && (!!this.style.named || !!wf.twoStick || !profileStrikeFrame(name));
  }

  /** Show frame `name` (a column of the sheet): the weapon at its grip, the fist patch, or nothing.
   *  D-HW38: `anim` is the animation it plays in (`idle`, `walk`, `cast`, `attack_slash` ...; weapon-motion.yaml
   *  `weaponHands.animations`); the grip is the frame's recorded one unless that animation overrides it (another hand,
   *  layer or point), and with no animation (a single pose, the class preview) the frame's own animation, if it has
   *  only one, else the recorded grip. */
  show(name: string, stone: boolean, anim?: string): void {
    const hg = placedGrip(this.held, name, anim, this.where);
    const g: Grip | undefined = hg.grip ?? undefined;
    this.anim = hg.anim;
    this.hold = holdOf(hg);
    const item = this.drawnItem;
    const wf = item && g ? this.framesOf(item, name) : null;
    const named = this.style.named;
    this.whirl = wf?.named && g && (named ? named === 'whirl' : name === 'flail_whirl') ? { name, g, wf, stone, tick: 0 } : null;
    const two = this.art.motion?.twoStick;
    const floor = this.hero.footRow === undefined ? undefined : this.hero.footRow + 1;   // the soles' bottom edge
    // E8: a chain weapon is handle, chain and head on every frame but a `named` step (and the nunchaku's flail keys)
    this.sticks.show(two && wf?.twoStick && g && !named && this.chained(wf) && twoStickApplies(two, item?.family, name)
      ? chainLayout(this.held, this.where, this.anim, two, name, g, wf.twoStick, floor) : null, wf, stone, WEAPON_SCALE);
    this.placed = wf && g ? this.placeAt(name, g, wf, stone, 0) : null;
    this.weapon.visible = !!this.placed;
    // The z-order is the placement's (a hold override may change it, D-HW35), not only the recorded grip's.
    // The fist patch is cut round the recorded grip's hand: a hold that names its own fist (the thief's front fist on
    // the kneel) holds the weapon in another hand, so that patch is not drawn (D-HW36).
    // HW-F: a hold row replaces the idle hold, so its own-fist override never applies (the row's over cell does).
    const ownFist = !!(this.placed && !wf?.named && !this.hold && this.where === 'held' && heldIdle(this.held, name, this.anim)?.fist);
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
    this.barOn = !!(item && g && !wf && this.art.atlasFailed);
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
    if (!lay && this.usesNamed(wf, name)) {
      const k = this.style.named ? namedStepFrame(this.style.named, tick) : namedFrame(name, tick);
      const f = wf.named!.frames[k];
      if (!f) return null;
      this.weapon.texture = (stone ? wf.named!.stone : wf.named!.textures)[k];
      return placeNamed(g, f, WEAPON_SCALE);
    }
    // RA3: a floating, mounted or off-hand weapon sits at its grip point and angle alone (no hold); the off hand's
    // is rested on the ground as the main hand's (heldPlacement.ts `placeApart`)
    const p = lay ? placeWeapon(lay.held, wf.frames, WEAPON_SCALE)
      : this.where !== 'held' ? placeApart(this.held, name, g, wf.frames, this.where) : placeAngled(this.held, name, g, wf.frames, this.anim, this.hold, this.ground(name));
    if (p) this.weapon.texture = (stone ? wf.stone : wf.textures)[p.index];
    return p;
  }

  /** The weapon's box at frame `name` (the contact frame for the lunge's reach), local px; null without one. */
  boxAt(name: string, anim?: string): Box | null {
    const hg = placedGrip(this.held, name, anim, this.where);
    const g = hg.grip;
    const item = this.drawnItem;
    const wf = item && g ? this.framesOf(item, name) : null;
    if (!wf || !g) return null;
    if (this.usesNamed(wf, name)) {
      const f = wf.named!.frames[this.style.named ? namedStepFrame(this.style.named) : namedFrame(name)];
      return f ? placeNamed(g, f, WEAPON_SCALE).box : null;
    }
    if (this.where !== 'held') return placeApart(this.held, name, g, wf.frames, this.where)?.box ?? null;
    return placeAngled(this.held, name, g, wf.frames, hg.anim, holdOf(hg), this.ground(name))?.box ?? null;
  }

  /** What the placement rules read (heldPlacement.ts): the sheet, the art, the weapon and its fallback hold group. */
  private get held(): Held { return { hero: this.hero, art: this.art, item: this.item, via: this.via }; }

  /** The whirl's next render frame: every WHIRL_STEP frames the other whirl frame. */
  private spin(): void {
    const w = this.whirl;
    if (!w) return;
    w.tick += 1;
    if (w.tick % WHIRL_STEP === 0) this.placed = this.placeAt(w.name, w.g, w.wf, w.stone, w.tick);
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
    const on = !this.away && (s === this.weapon ? !!this.placed : s === this.fist ? this.fistOn : this.barOn);
    s.visible = on && b.visible && !!b.parent;
    s.alpha = b.alpha;
    s.tint = b.tint;
    s.scale.set(b.scale.x, b.scale.y);
    const off = s === this.weapon && this.placed ? this.placed : { x: 0, y: 0 };
    s.pivot.set(b.pivot.x - off.x, b.pivot.y - off.y + (s === this.weapon ? this.bob() : 0));
    s.position.set(b.x, b.y);
  }

  /** RA3 float: how far the weapon is lifted this render frame (it rises first), whole native px x the art scale (0 without a bob). */
  private bob(): number {
    const bob = this.style.bob;
    if (!bob) { this.bobTick = 0; return 0; }
    return Math.round(bob.amplitude * Math.sin((2 * Math.PI * this.bobTick++) / bob.period)) * WEAPON_SCALE;
  }
  /** The bob's lift now, texture px, up positive (tests, previews). */
  get lift(): number { return this.weapon.pivot.y - (this.body.pivot.y - (this.placed?.y ?? 0)); }

  destroy(): void {
    for (const s of [this.weapon, this.fist, this.bar]) {
      s.onRender = null;
      s.destroy();
    }
    this.sticks.destroy();
  }
}
