import type { Container } from 'pixi.js';
import type { AttackKind } from './enemyAttackTables.js';

/**
 * The draw order of the enemy sprites during an attack (AiEnemyView). D5': a travelling (melee) attacker is the top
 * child of its parent, above every actor; D5: an in-place attacker takes the highest enemy slot only. When the attack
 * ends the sprites go back in enemy-index order.
 */
export class EnemyDrawOrder {
  private raised = -1;
  /** D5': the child slots the enemy sprites held before a travelling attacker was put on top (null: D5 or none). */
  private homeSlots: number[] | null = null;

  /** `attackKind`: the kind of the attack enemy i is playing (EnemyPoseController.attackKind; null: none). */
  constructor(private readonly attackKind: (i: number) => AttackKind | null) {}

  /** Once a frame: `lunging` is the index of the enemy in its attack (-1: none). */
  update(lunging: number, sprites: Container[]): void {
    if (lunging >= 0 && (lunging !== this.raised || this.isOnTopNow(lunging, sprites))) {
      if (this.raised >= 0 && lunging !== this.raised) this.restoreOrder(sprites);
      this.raise(lunging, sprites);
    } else if (lunging < 0 && this.raised >= 0) {
      this.restoreOrder(sprites);
    }
  }

  /** A travelling attacker that is not (any longer, e.g. after a sprite swap) the top child of its parent. */
  private isOnTopNow(i: number, sprites: Container[]): boolean {
    const s = sprites[i];
    return this.homeSlots !== null && !!s?.parent && s.parent.getChildIndex(s) !== s.parent.children.length - 1;
  }

  /** D5': a travelling (melee) attacker becomes the top child of its parent, above every actor (the effects and the
   *  message window are in later layers). D5: an in-place attacker takes the highest enemy slot only. */
  private raise(i: number, sprites: Container[]): void {
    this.raised = i;
    const s = sprites[i];
    const parent = s?.parent;
    if (parent && this.attackKind(i) !== 'inplace' && this.attackKind(i) !== null) {
      this.homeSlots ??= sprites.filter((e) => e?.parent === parent).map((e) => parent.getChildIndex(e)).sort((a, b) => a - b);
      parent.setChildIndex(s, parent.children.length - 1);
      return;
    }
    this.reorder(sprites, (a, b) => (a === i ? 1 : b === i ? -1 : a - b));
  }

  /** Put the enemy sprites back in enemy-index order: into the slots they held before a D5' raise, else inside the
   *  child slots they occupy. A two-sided field (Surrounded) keeps its enemies under two parents: the slots are those
   *  of the raised sprite's own parent, and each parent's sprites are ordered among themselves. */
  private restoreOrder(sprites: Container[]): void {
    const home = sprites[this.raised]?.parent;
    this.raised = -1;
    const slots = this.homeSlots;
    this.homeSlots = null;
    if (slots && home) {
      const idx = sprites.map((_, i) => i).filter((i) => sprites[i]?.parent === home);
      for (const i of idx) home.removeChild(sprites[i]);
      idx.forEach((e, k) => home.addChildAt(sprites[e], Math.min(slots[k] ?? home.children.length, home.children.length)));
    }
    this.reorder(sprites, (a, b) => a - b);
  }

  private reorder(sprites: Container[], cmp: (a: number, b: number) => number): void {
    const parents = new Set(sprites.map((s) => s?.parent).filter((p): p is Container => !!p));
    for (const parent of parents) {
      const idx = sprites.map((_, i) => i).filter((i) => sprites[i]?.parent === parent);
      const slots = idx.map((i) => parent.getChildIndex(sprites[i])).sort((a, b) => a - b);
      const want = [...idx].sort(cmp);
      if (want.every((e, k) => parent.getChildIndex(sprites[e]) === slots[k])) continue;
      for (const i of idx) parent.removeChild(sprites[i]);
      want.forEach((e, k) => parent.addChildAt(sprites[e], slots[k]));
    }
  }
}
