/**
 * The follow-up to ruling R5 (the browser check of the mirrored and two-sided views, 2026-12-24): what the first pass
 * saw and left. A mirrored hero's status icons sit on the side away from the enemies; a target label on a mirrored
 * field keeps off the other enemies; the arrow and the label follow a target that moves (an ATB cursor opens while
 * actions play). A battle with no mirrored actor places all three as before (invariants).
 */
import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { Container, Sprite, Texture } from 'pixi.js';
import { GAME_WIDTH } from '../../../src/core/LayoutConstants.js';
import { BattleFieldTargeting } from '../../../src/scenes/battle/BattleFieldTargeting.js';
import type { BattleDisplayManager } from '../../../src/scenes/battle/BattleDisplayManager.js';
import type { BattleStateMachine } from '../../../src/battle/BattleStateMachine.js';
import type { InputManager } from '../../../src/core/InputManager.js';
import { BattleLayers } from '../../../src/scenes/battle/BattleLayers.js';
import { setMirrored } from '../../../src/scenes/battle/fieldMirror.js';
import { BattleStatusFx, type StatusFxDisplay } from '../../../src/scenes/battle/fx/statusFx.js';
import { FxAtlas, type FxAtlasMeta } from '../../../src/scenes/battle/fx/fxAtlas.js';
import { opaqueBox, type Pixels } from '../../../src/scenes/battle/fx/texturePixels.js';
import { clearSpot } from '../../../src/scenes/battle/targetLabelPlace.js';
import type { PresentedState } from '../../../src/scenes/battle/presentedState.js';
import { createMockInput } from '../../helpers/testUtils.js';
import { loadStatusVisuals } from '../../helpers/statusVisuals.js';

const META = JSON.parse(readFileSync(resolve(__dirname, '../../../assets/sprites/battle-fx.json'), 'utf8')) as FxAtlasMeta;
const box = (x: number, y: number, size = 100): Sprite => {
  const s = new Sprite(Texture.WHITE);
  s.scale.set(size);
  s.position.set(x, y);
  return s;
};

/** The first icon's x less the hero's middle, a hero at x 300 in a normal battle's coordinates. */
function iconSide(mirrored: boolean): number {
  const layers = BattleLayers.of(new Container());
  const hero = box(300, 500);
  layers.actors.addChild(hero);
  setMirrored(hero, layers.actors, mirrored);
  const presented: PresentedState = { enemies: [], party: [{ hp: 10, statuses: ['stone'] }] };   // stone: an icon and no overlay
  const display: StatusFxDisplay = { enemySprites: [], partySprites: [hero], presented };
  const atlas = new FxAtlas();
  atlas.set(META, Texture.WHITE);
  const fx = new BattleStatusFx(layers, display, atlas, loadStatusVisuals);
  fx.sync();
  expect(fx.iconsOn('party_0')).toHaveLength(1);
  const shown = fx.containerOf('party_0')?.children.filter((k) => k.visible) ?? [];
  const middle = mirrored ? GAME_WIDTH - 350 : 350;
  return shown.map((k) => k.getBounds().x + k.getBounds().width / 2 - middle).reduce((far, d) => (Math.abs(d) > Math.abs(far) ? d : far), 0);   // the icon is the draw farthest from the head
}

function field(mirrored: boolean) {
  const layers = BattleLayers.of(new Container());
  // two enemies in a column, 10 px apart: the lower one's label row is the upper one's feet
  const enemySprites = [box(300, 200), box(300, 310)];
  layers.actors.addChild(...enemySprites);
  enemySprites.forEach((s) => setMirrored(s, layers.actors, mirrored));
  const display = { enemySprites, partySprites: [], enemyListTexts: [], listIndexFor: () => undefined, updateEnemyListDeadTints: vi.fn(),
    partyPanel: { targetIndex: -1, setTarget: vi.fn(), blinkTarget: vi.fn() } } as unknown as BattleDisplayManager;
  const enemies = [{ id: 'enemy_0', displayName: 'Ogre A', currentHp: 5, data: {} }, { id: 'enemy_1', displayName: 'Ogre B', currentHp: 5, data: {} }];
  const battle = { allEnemies: enemies, get livingEnemies() { return enemies.filter((e) => e.currentHp > 0); }, allParty: [] } as unknown as BattleStateMachine;
  const targeting = new BattleFieldTargeting(layers.hud, battle, display, createMockInput() as unknown as InputManager, () => undefined);
  expect(targeting.enterFieldTargeting(false, false, vi.fn(), vi.fn(), 'enemy_1')).toBe(true);
  return { targeting, enemySprites, enemies };
}

describe('a mirrored hero\'s status icons', () => {
  it('sit to the right of the head in a normal battle (invariant) and to the left of a mirrored hero: away from the enemies', () => {
    const normal = iconSide(false);
    expect(normal).toBeGreaterThan(0);
    expect(iconSide(true)).toBe(-normal);
  });
});

describe('the target label on a mirrored field', () => {
  it('goes under its enemy when the row above it is another enemy; in a normal battle it stays above (invariant)', () => {
    const normal = field(false).targeting.targetLabel!;
    expect(normal.y).toBe(280);                       // 30 px over the lower enemy's top, on the upper one's feet
    const { targeting, enemies, enemySprites } = field(true);
    expect(targeting.targetLabel!.y).toBe(416);       // 6 px under the lower enemy's box
    expect(targeting.targetArrow!.y).toBe(290);       // the arrow stays over its enemy
    // the upper enemy fell: nothing is in the way, the label is above again
    enemies[0].currentHp = 0;
    enemySprites[0].visible = false;
    targeting.updateFieldTargeting();   // the cursor stays on its enemy as the list changes
    targeting.updateTargetVisuals();
    expect(targeting.targetLabel!.y).toBe(280);
  });

  it('the arrow and the label follow a target that moves', () => {
    for (const mirrored of [false, true]) {
      const { targeting, enemySprites } = field(mirrored);
      const [ax, lx] = [targeting.targetArrow!.x, targeting.targetLabel!.x];
      enemySprites[1].x += 60;   // toward its enemies, in its own space
      enemySprites[1].y += 20;
      targeting.updateTargetVisuals();
      const dx = mirrored ? -60 : 60;
      expect([targeting.targetArrow!.x - ax, targeting.targetLabel!.x - lx, targeting.targetArrow!.y]).toEqual([dx, dx, 310]);
    }
  });

  it('clearSpot takes the first spot that is clear of the others, and the first when none is', () => {
    const [above, under] = [{ x: 0, y: 0, width: 50, height: 16 }, { x: 0, y: 100, width: 50, height: 16 }];
    const other = { x: 40, y: 10, width: 30, height: 30 };
    expect(clearSpot([above, under], [])).toBe(above);
    expect(clearSpot([above, under], [other])).toBe(under);
    expect(clearSpot([above, under], [other, { x: 0, y: 90, width: 10, height: 20 }])).toBe(above);
    // 3 px off is too near (the margin is 4); 5 px off is clear
    expect(clearSpot([above, under], [{ x: 0, y: 19, width: 50, height: 10 }])).toBe(under);
    expect(clearSpot([above, under], [{ x: 0, y: 21, width: 50, height: 10 }])).toBe(above);
  });

  it('opaqueBox is the box of a frame\'s opaque pixels (null for an empty frame or no pixels)', () => {
    const data = new Uint8ClampedArray(4 * 4 * 4);
    for (const [x, y] of [[1, 1], [2, 3]]) data[(y * 4 + x) * 4 + 3] = 255;
    const px: Pixels = { data, w: 4, h: 4 };
    expect(opaqueBox({} as Texture, () => px)).toEqual({ x: 1, y: 1, width: 2, height: 3 });
    expect(opaqueBox({} as Texture, () => ({ data: new Uint8ClampedArray(16), w: 2, h: 2 }))).toBeNull();
    expect(opaqueBox({} as Texture, () => null)).toBeNull();
  });
});
