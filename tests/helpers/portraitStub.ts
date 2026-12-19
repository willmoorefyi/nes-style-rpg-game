import { readFileSync } from 'node:fs';
import { Texture } from 'pixi.js';
import type { PortraitFrame, PortraitFrameMeta, PortraitMeta, PortraitSource } from '../../src/rendering/ItemPortraits.js';

/** The committed item-portraits.json (pass IA). */
export function portraitMeta(): PortraitMeta {
  return JSON.parse(readFileSync('assets/sprites/item-portraits.json', 'utf8')) as PortraitMeta;
}

export interface StubPortraits extends PortraitSource {
  /** How many times `load` (a page) was called. */
  loads: number;
  /** Finish the pending page load (`ok` false: it rejects). Only for `stubPortraits({ loaded: false })`. */
  finish(ok?: boolean): Promise<void>;
  /** Make the index known (`ok` false: it stays unknown, as after a failed fetch). Only for `{ index: false }`. */
  finishIndex(ok?: boolean): Promise<void>;
}

export interface StubOptions {
  /** Whether the pages are loaded (default true); false keeps `frame` null until `finish()`. */
  loaded?: boolean;
  /** Whether the index is known (default true); false keeps `has` false until `finishIndex()`. */
  index?: boolean;
  /** Card-only pictures of a chosen size (a soft frame; it replaces the committed frame of that id), by item id. */
  extra?: Record<string, { w: number; h: number }>;
  /** Item ids left out of the index: every item has a committed picture, so "no picture" needs a stub that lacks it. */
  missing?: string[];
}

/**
 * A portrait source for scene tests: the committed frames' sizes (with `extra`, without `missing`) and an empty
 * texture, nothing fetched.
 */
export function stubPortraits(o: StubOptions = {}): StubPortraits {
  const frames: Record<string, PortraitFrameMeta> = { ...portraitMeta().frames };
  for (const [id, s] of Object.entries(o.extra ?? {})) frames[id] = { page: 1, mode: 'soft', src: 'art', x: 0, y: 0, artPx: 4, ...s };
  for (const id of o.missing ?? []) delete frames[id];
  let loaded = o.loaded ?? true;
  let index = o.index ?? true;
  let settle: { resolve: () => void; reject: (e: Error) => void } | null = null;
  let pending: Promise<void> | null = null;
  let indexSettle: (() => void) | null = null;
  let indexPending: Promise<void> | null = null;
  const stub: StubPortraits = {
    loads: 0,
    loadIndex(): Promise<void> {
      if (index) return Promise.resolve();
      indexPending ??= new Promise<void>((resolve) => { indexSettle = resolve; });
      return indexPending;
    },
    has(id: string): boolean { return index && id in frames; },
    load(): Promise<void> {
      stub.loads++;
      if (loaded) return Promise.resolve();
      pending ??= new Promise<void>((resolve, reject) => { settle = { resolve, reject }; });
      return pending;
    },
    frame(id: string): PortraitFrame | null {
      const f = frames[id];
      return index && loaded && f ? { texture: Texture.EMPTY, mode: f.mode, w: f.w, h: f.h, artPx: f.artPx } : null;
    },
    async finish(ok = true): Promise<void> {
      if (ok) loaded = true;
      const s = settle;
      settle = null;
      if (s && ok) s.resolve();
      if (s && !ok) s.reject(new Error('stub: the page failed to load'));
      await pending?.catch(() => undefined);
      pending = null;
      await Promise.resolve();
    },
    async finishIndex(ok = true): Promise<void> {
      index = ok;
      const s: (() => void) | null = indexSettle;
      indexSettle = null;
      s?.();
      await indexPending;
      indexPending = null;
      await Promise.resolve();
    },
  };
  return stub;
}
