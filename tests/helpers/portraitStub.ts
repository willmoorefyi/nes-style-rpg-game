import { readFileSync } from 'node:fs';
import { Texture } from 'pixi.js';
import type { PortraitFrame, PortraitMeta, PortraitSource } from '../../src/rendering/WeaponPortraits.js';

/** The committed weapon-portraits.json (pass ID). */
export function portraitMeta(): PortraitMeta {
  return JSON.parse(readFileSync('assets/sprites/weapon-portraits.json', 'utf8')) as PortraitMeta;
}

export interface StubPortraits extends PortraitSource {
  /** How many times `load` was called. */
  loads: number;
  /** Finish the pending load (`ok` false: it rejects). Only for `stubPortraits({ loaded: false })`. */
  finish(ok?: boolean): Promise<void>;
}

/**
 * A portrait source for scene tests: the committed frames' sizes with an empty texture, nothing fetched.
 * `loaded: false` keeps `frame` null until `finish()` resolves the load.
 */
export function stubPortraits(o: { loaded?: boolean } = {}): StubPortraits {
  const meta = portraitMeta();
  let loaded = o.loaded ?? true;
  let settle: { resolve: () => void; reject: (e: Error) => void } | null = null;
  let pending: Promise<void> | null = null;
  const stub: StubPortraits = {
    loads: 0,
    load(): Promise<void> {
      stub.loads++;
      if (loaded) return Promise.resolve();
      pending ??= new Promise<void>((resolve, reject) => { settle = { resolve, reject }; });
      return pending;
    },
    frame(id: string): PortraitFrame | null {
      const f = meta.frames[id];
      return loaded && f ? { texture: Texture.EMPTY, page: f.page, w: f.w, h: f.h, artPx: f.artPx } : null;
    },
    async finish(ok = true): Promise<void> {
      if (ok) loaded = true;
      const s = settle;
      settle = null;
      if (s && ok) s.resolve();
      if (s && !ok) s.reject(new Error('stub: the pages failed to load'));
      await pending?.catch(() => undefined);
      pending = null;
      await Promise.resolve();
    },
  };
  return stub;
}
