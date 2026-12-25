/**
 * The 2x field atlas's pages (2026-12-25): one image had grown to 8736 x 8448, past the 8192 px MAX_TEXTURE_SIZE of
 * headless Chromium and many integrated GPUs, where every field sprite drew as a black box. The build stage field_ai
 * now lays the sheets on pages of at most 4096 px a side; a sheet names its page (absent = 0, the main file).
 */
import { Assets, type Texture } from 'pixi.js';

export interface FieldAtlasPage { file: string; w: number; h: number }

/** Load every page of the atlas (`pages` absent: the one main file). The main page failing rejects (the caller falls
 *  back to legacy art); another page failing logs one console.error and stays null (only its sheets fall back). */
export async function loadFieldPages(pages: FieldAtlasPage[] | undefined, mainPath: string): Promise<(Texture | null)[]> {
  const dir = mainPath.slice(0, mainPath.lastIndexOf('/'));
  const files = pages?.length ? pages.map((p) => `${dir}/${p.file}`) : [mainPath];
  const out: (Texture | null)[] = [];
  for (const [i, file] of files.entries()) {
    try {
      const tex = await Assets.load<Texture>(file);
      tex.source.scaleMode = 'nearest';
      out.push(tex);
    } catch (err) {
      if (i === 0) throw err;
      console.error(`Field character page ${file} unavailable; its sheets use legacy art`, err);
      out.push(null);
    }
  }
  return out;
}
