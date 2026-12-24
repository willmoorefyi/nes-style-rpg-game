/**
 * An effect is drawn on its target's resting place (the Remix battle's report of 2026-12-24): the Remix presenter
 * starts a cast while the enemy that has just attacked still runs home, and the effect's box, measured once as it
 * starts, was where the enemy stood on that frame (beside the hero). The enemy view records an attacker's displacement
 * (restOffset.ts) and ActionFx measures without it; a sprite that is not in an attack motion is measured as before.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Graphics, Sprite, Texture, TextureSource } from 'pixi.js';
import { AiEnemyView } from '../../../src/scenes/battle/AiEnemyView.js';
import { BattleLayers } from '../../../src/scenes/battle/BattleLayers.js';
import { BattleActionFx } from '../../../src/scenes/battle/fx/ActionFx.js';
import { FxSource } from '../../../src/scenes/battle/fx/fxSource.js';
import { toFxData } from '../../../src/scenes/battle/fx/fxDefs.js';
import type { FxAtlasMeta } from '../../../src/scenes/battle/fx/fxAtlas.js';
import { restOffsetIn, setRestOffset } from '../../../src/scenes/battle/restOffset.js';
import { validateSpellEffects } from '../../../src/core/schemaValidationFx.js';
import { testEnemy } from '../../helpers/testUtils.js';
import type { NextActionInfo } from '../../../src/battle/BattleStateMachine.js';
import type { EnemyData } from '../../../src/types/index.js';

const yaml = <T>(file: string): T => parse(readFileSync(`assets/data/${file}`, 'utf-8')) as T;
const META = JSON.parse(readFileSync('assets/sprites/battle-fx.json', 'utf-8')) as FxAtlasMeta;
const DATA = toFxData(validateSpellEffects(yaml('spell-effects.yaml')));
const FIR2: NextActionInfo = { actorId: 'party_0', actorName: 'BLM', actionType: 'magic', targetId: 'enemy_0', targetName: 'Ogre A',
  spellId: 'fir2', spellName: 'FIR2' };
const BREATH: NextActionInfo = { actorId: 'enemy_0', actorName: 'Red Dragon', actionType: 'fight', targetId: 'party_0', targetName: 'BLM' };

function source(): FxSource {
  const s = new FxSource();
  s.setData(DATA, yaml<EnemyData[]>('enemies.yaml'));
  s.atlas.set(META, new Texture({ source: new TextureSource({ width: 1024, height: 1024 }) }));
  return s;
}

/** A 64 x 64 enemy body at (x, y) of the actors layer. */
function body(layers: BattleLayers, x: number, y: number): Container {
  const g = new Graphics().rect(0, 0, 64, 64).fill(0xffffff);
  g.position.set(x, y);
  layers.actors.addChild(g);
  return g;
}

/** Every sprite an action (FIR2 unless given) draws on `target` over its first 12 frames, as "frame:x,y" (a fresh fx:
 *  the same seed each time). */
function drawnOn(layers: BattleLayers, target: Container, info: NextActionInfo = FIR2, actor: Container | null = null): string[] {
  const fx = new BattleActionFx(layers, source());
  fx.play(info, { done: true, messages: [], damageEvents: [], missed: false },
    { targetIds: [info.targetId ?? 'enemy_0'], targets: [target], actor, diff: [] });
  const out: string[] = [];
  for (let t = 0; t < 12; t++) {
    for (const batch of layers.fx.spell.children) {
      for (const s of batch.children) if (s instanceof Sprite && s.visible) out.push(`${t}:${Math.round(s.x)},${Math.round(s.y)}`);
    }
    layers.update(1);
  }
  return out;
}

describe('an effect on an enemy in its attack motion', () => {
  it('is drawn at the enemy\'s resting place, not where the motion holds it', () => {
    const layers = BattleLayers.of(new Container());
    const home = drawnOn(layers, body(layers, 200, 300));
    expect(home.length).toBeGreaterThan(0);

    const moving = BattleLayers.of(new Container());
    const ogre = body(moving, 200 + 430, 300 - 24);     // on its way back from the hero: 430 px right, 24 px up
    setRestOffset(ogre, { dx: 430, dy: -24 });
    expect(drawnOn(moving, ogre)).toEqual(home);

    // the guard of the test itself: without the recorded motion the effect is where the sprite stands
    const unrecorded = BattleLayers.of(new Container());
    expect(drawnOn(unrecorded, body(unrecorded, 200 + 430, 300 - 24))).not.toEqual(home);
  });

  it('an actor-anchored effect (a ranged enemy\'s breath) leaves the actor where it is drawn, lunged', () => {
    // the Red Dragon starts fire_breath at the contact frame of its in-place attack, still lunged: the cone's mouth
    // is on the sprite on screen, so a recorded displacement of the actor changes nothing (Classic and Remix)
    const breath = (dx: number): string[] => {
      const layers = BattleLayers.of(new Container());
      const dragon = body(layers, 200 + dx, 300);
      return drawnOn(layers, body(layers, 900, 320), BREATH, dragon);
    };
    const lunged = breath(18);
    expect(lunged.length).toBeGreaterThan(0);
    const layers = BattleLayers.of(new Container());
    const dragon = body(layers, 218, 300);
    setRestOffset(dragon, { dx: 18, dy: 0 });
    expect(drawnOn(layers, body(layers, 900, 320), BREATH, dragon)).toEqual(lunged);
    // the guard of the test itself: the cone does depend on where the actor is measured
    expect(breath(0)).not.toEqual(lunged);
  });

  it('a mirrored group (Surrounded): the displacement is read through the parent\'s flip', () => {
    const space = new Container();
    const group = new Container();
    group.scale.x = -1;
    group.x = 800;
    space.addChild(group);
    const s = new Container();
    group.addChild(s);
    setRestOffset(s, { dx: 100, dy: 10 });
    expect(restOffsetIn(s, space)).toEqual({ dx: -100, dy: 10 });
    setRestOffset(s, null);
    expect(restOffsetIn(s, space)).toEqual({ dx: 0, dy: 0 });
  });

  it('the enemy view records an attacker\'s lunge and travel every frame, and nothing once it is home', () => {
    const layers = BattleLayers.of(new Container());
    const view = new AiEnemyView([testEnemy(), testEnemy()], { getMonsterFrames: () => null });
    const sprites = view.build();
    sprites.forEach((s) => layers.actors.addChild(s));
    view.update(1, sprites);
    const rest = sprites.map((s) => ({ x: s.x, y: s.y }));
    view.poses.playAttack(0, { travel: 300, rise: -20 });
    let far = 0, frames = 0;
    for (; frames < 400 && (frames === 0 || view.poses.isLunging(0)); frames++) {
      view.update(1, sprites);
      const o = restOffsetIn(sprites[0], layers.actors);
      expect({ x: sprites[0].x - o.dx, y: sprites[0].y - o.dy }, `frame ${frames}`).toEqual(rest[0]);
      expect(restOffsetIn(sprites[1], layers.actors)).toEqual({ dx: 0, dy: 0 });
      far = Math.max(far, Math.abs(o.dx));
    }
    expect(frames).toBeLessThan(400);
    expect(far).toBeGreaterThanOrEqual(300);
    expect(sprites[0].x).toBe(rest[0].x);
    expect(restOffsetIn(sprites[0], layers.actors)).toEqual({ dx: 0, dy: 0 });
  });
});
