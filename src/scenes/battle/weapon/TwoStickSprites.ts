/**
 * Pass RA E8: the same for any chain weapon (weapon-motion.yaml `twoStick.families`): the held piece is its handle,
 * the far piece its head (`TwoStickArt.head`), or the handle's own frames when the art has none (the nunchaku).
 * Pass HW, D-HW45: the sprites of the two-stick nunchaku beside the held stick (which is HeroWeaponView's weapon
 * sprite): the chain links and the second stick, siblings of the hero's body in its layer like the weapon itself.
 * The chain and a hanging second stick sit on the held stick's layer, under the fist; a tucked second stick (READY)
 * sits under the body. Both copy the body's transform and look on every render. Placement: twoStick.ts.
 */
import { Container, Sprite, Texture } from 'pixi.js';
import type { WeaponFrames } from '../../../rendering/WeaponArt.js';
import { stickTopLeft, type TwoStickLayout } from './twoStick.js';
import { unionBox, type Box } from './gripPlacement.js';

export class TwoStickSprites {
  readonly chain = new Container();
  readonly second = new Sprite(Texture.EMPTY);
  private lay: TwoStickLayout | null = null;
  private at = { x: 0, y: 0 };
  private size = { width: 0, height: 0 };

  constructor(private readonly body: () => Sprite) {
    for (const s of [this.chain, this.second]) {
      s.visible = false;
      s.label = 'heroWeapon';
      s.onRender = () => this.follow(s);
    }
  }

  get layout(): TwoStickLayout | null { return this.lay; }

  /** Show layout `lay` with weapon `wf`'s art at `scale` texture px per native px, or nothing (null). */
  show(lay: TwoStickLayout | null, wf: WeaponFrames | null, stone: boolean, scale: number): void {
    const art = wf?.twoStick;
    this.lay = lay && wf && art ? lay : null;
    this.chain.visible = this.second.visible = !!this.lay;
    if (!this.lay || !wf || !art) return;
    const [, , , , lx, ly] = art.link;
    const links = this.lay.links;
    while (this.chain.children.length > links.length) this.chain.removeChildAt(this.chain.children.length - 1).destroy();
    while (this.chain.children.length < links.length) this.chain.addChild(new Sprite(Texture.EMPTY));
    links.forEach(([x, y], i) => {
      const s = this.chain.children[i] as Sprite;
      s.texture = stone ? art.stone : art.texture;
      s.position.set(Math.round(x - lx) * scale, Math.round(y - ly) * scale);
    });
    const { a, end } = this.lay.second;
    // pass RA E8: the far piece is the weapon's head when its art has one, else the handle's own frames (a nunchaku)
    const far = art.head ?? { frames: wf.frames, textures: wf.textures, stone: wf.stone, reach: art.reach };
    const [x, y] = stickTopLeft(far.frames, a, end, far.reach);
    this.second.texture = (stone ? far.stone : far.textures)[a];
    this.at = { x: Math.round(x) * scale, y: Math.round(y) * scale };
    this.size = { width: far.frames[a][2] * scale, height: far.frames[a][3] * scale };
  }

  /** `box` united with the second stick's (body local px). */
  extent(box: Box): Box {
    return this.lay ? unionBox(box, { ...this.at, ...this.size }) : box;
  }

  detach(): void {
    for (const s of [this.chain, this.second]) if (s.parent) s.parent.removeChild(s);
  }

  /** Into the body's layer: the chain and a hanging stick just under `fist` (over the held stick), a tucked stick
   *  under the body. Call after the weapon, its bar and the fist are in place. */
  attach(fist: Sprite): void {
    const parent = this.body().parent;
    this.detach();
    if (!this.lay || !parent || fist.parent !== parent) return;
    parent.addChildAt(this.chain, parent.getChildIndex(fist));
    if (this.lay.second.z === this.lay.linkZ) parent.addChildAt(this.second, parent.getChildIndex(fist));
    else parent.addChildAt(this.second, Math.min(parent.getChildIndex(this.body()), parent.getChildIndex(this.chain)));
  }

  private follow(s: Container): void {
    const b = this.body();
    s.visible = !!this.lay && b.visible && !!b.parent;
    s.alpha = b.alpha;
    s.tint = b.tint;
    s.scale.set(b.scale.x, b.scale.y);
    const off = s === this.second ? this.at : { x: 0, y: 0 };
    s.pivot.set(b.pivot.x - off.x, b.pivot.y - off.y);
    s.position.set(b.x, b.y);
  }

  destroy(): void {
    for (const s of [this.chain, this.second]) {
      s.onRender = null;
      s.destroy({ children: true });
    }
  }
}
