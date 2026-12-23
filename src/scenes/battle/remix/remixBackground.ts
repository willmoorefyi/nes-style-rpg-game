/**
 * The battle's backdrop for the Remix scene: the two-tone fallback, and the stage picture over it when the battle
 * names one (screen-ready; a failed load keeps the fallback), as the classic scene draws it.
 */
import { Assets, Graphics, Sprite, type Container, type Texture } from 'pixi.js';
import { GAME_HEIGHT, GAME_WIDTH } from '../../../core/LayoutConstants.js';

export function drawBattleBackground(layer: Container, path: string | undefined): void {
  const bg = new Graphics();
  bg.rect(0, 0, GAME_WIDTH, GAME_HEIGHT / 2).fill(0x16213e);
  bg.rect(0, GAME_HEIGHT / 2, GAME_WIDTH, GAME_HEIGHT / 2).fill(0x1a1a2e);
  bg.rect(0, GAME_HEIGHT / 2 - 1, GAME_WIDTH, 2).fill(0x2a2a4e);
  layer.addChild(bg);
  if (!path) return;
  Assets.load<Texture>(path).then((texture) => {
    const picture = new Sprite(texture);
    const scale = Math.max(GAME_WIDTH / texture.width, GAME_HEIGHT / texture.height);
    picture.scale.set(scale);
    picture.position.set((GAME_WIDTH - texture.width * scale) / 2, (GAME_HEIGHT - texture.height * scale) / 2);
    layer.addChild(picture);
  }).catch((err) => console.warn('Failed to load battle background:', path, err));
}
