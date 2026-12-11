/**
 * NPCs follow their `showIf` / `hideIf` as flags change (P3-03): those no longer passing leave, those now passing
 * appear. Moved out of ExplorationScene for CS-L151 (playtest fix 3), which adds the patch-bound fades: a chest or NPC
 * standing on a lever-driven patch of its own flag (`patchCellFade.patchFadeAt`; the Millrace's barge chest on lock
 * B's drained bed) changes the moment the lever acts, under the lever's dialog too, and fades in step with the patch at
 * its cell (the crossfade, or the `flow` reaching it). Its presence for the rules (talk, collision) changes at once,
 * as the patch's terrain does; only the drawing fades, and a leaving one's sprite stays until its fade is done. Every
 * other presence change still waits for the dialog to close, as before (a story NPC never vanishes mid-talk).
 */
import type { Container } from 'pixi.js';
import type { NPC } from '../../entities/NPC.js';
import { npcPresent, type MapData, type MapNPC } from '../../types/index.js';
import { flowDelays } from '../../rendering/patchFlow.js';
import { fadeProgress, patchFadeAt, type CellFade } from '../../rendering/patchCellFade.js';
import { npcPresenceChanges } from './NpcPresence.js';

export interface NpcPresenceHost {
  map(): MapData | null;
  /** Every NPC def of the map (flag-hidden ones too). */
  defs(): readonly MapNPC[];
  npcs(): NPC[];
  /** The present NPCs changed: the scene keeps them (and hands them to the talk and collision rules). */
  setNpcs(npcs: NPC[]): void;
  hasFlag(flag: string): boolean;
  /** Cells no NPC may appear on now (the hero's and the one about to be entered). */
  heroCells(): { x: number; y: number }[];
  createNpc(def: MapNPC): NPC;
  world(): Container;
  clock?: () => number;
}

interface Fade { npc: NPC; fade: CellFade; start: number; leaving: boolean }

const now = (): number => (typeof performance !== 'undefined' ? performance.now() : Date.now());

export class FieldNpcPresence {
  private signature = '';
  private fades: Fade[] = [];
  private delays: Map<string, Map<string, number>> | null = null;

  constructor(private readonly host: NpcPresenceHost) {}

  /** A new map: no signature, no fades (its sprites went with the old map). */
  reset(): void {
    this.signature = '';
    this.fades = [];
    this.delays = null;
  }

  /** The NPCs fading now (tests, the browser check). */
  get fading(): { id: string; alpha: number; leaving: boolean }[] {
    return this.fades.map((f) => ({ id: f.npc.id, alpha: f.npc.sprite.alpha, leaving: f.leaving }));
  }

  /** Apply the presence changes; `inDialog`: only the patch-bound ones (the rest wait for the dialog to close). */
  refresh(inDialog = false): void {
    const t = (this.host.clock ?? now)();
    this.stepFades(t);
    const map = this.host.map();
    if (!map) return;
    const hasFlag = (f: string): boolean => this.host.hasFlag(f);
    const defs = this.host.defs();
    const signature = defs.map((d) => (d.showIf || d.hideIf ? (npcPresent(d, hasFlag) ? '1' : '0') : '')).join('');
    if (signature === this.signature) return; // no flagged NPC changed since the last refresh
    const npcs = this.host.npcs();
    const { gone: allGone, appear: allAppear } = npcPresenceChanges(npcs, defs, hasFlag);
    const fadeOf = (d: Pick<MapNPC, 'showIf' | 'hideIf' | 'x' | 'y'>): CellFade | null =>
      patchFadeAt(map, this.delays ??= flowDelays(map.patches ?? []), [d.showIf, d.hideIf], d.x, d.y, hasFlag);
    const byId = new Map(defs.map((d) => [d.id, d]));
    const gone = allGone.filter((n) => !inDialog || fadeOf(byId.get(n.id) as MapNPC));
    // never drop one onto the hero's cell (or the cell about to be entered): it appears a frame later
    const hero = this.host.heroCells();
    const appear = allAppear.filter((d) => (!inDialog || fadeOf(d)) && !hero.some((c) => c.x === d.x && c.y === d.y));
    if (gone.length === allGone.length && appear.length === allAppear.length) this.signature = signature;
    if (gone.length === 0 && appear.length === 0) return;
    for (const npc of gone) {
      const fade = fadeOf(byId.get(npc.id) as MapNPC);
      if (fade) this.fades.push({ npc, fade, start: t, leaving: true });
      else npc.sprite.parent?.removeChild(npc.sprite);
    }
    const added = appear.map((d) => {
      const npc = this.host.createNpc(d);
      const fade = fadeOf(d);
      if (fade) this.fades.push({ npc, fade, start: t, leaving: false });
      this.host.world().addChild(npc.sprite);
      return npc;
    });
    this.fades = this.fades.filter((f) => !gone.includes(f.npc) || f.leaving);   // one leaving mid-fade-in: its own fade
    this.stepFades(t);
    const next = [...npcs.filter((n) => !gone.includes(n)), ...added];
    const live = new Set(next.map((n) => n.id));
    map.npcs = defs.filter((d) => live.has(d.id)); // the field rules read the present NPCs (a deferred one: not yet)
    this.host.setNpcs(next);
  }

  /** Each fading sprite's alpha at its cell's progress; a leaving one is removed once it is clear. */
  private stepFades(t: number): void {
    if (this.fades.length === 0) return;
    this.fades = this.fades.filter((f) => {
      const p = fadeProgress(f.fade, t - f.start);
      f.npc.sprite.alpha = f.leaving ? 1 - p : p;
      if (p < 1) return true;
      if (f.leaving) f.npc.sprite.parent?.removeChild(f.npc.sprite);
      return false;
    });
  }
}
