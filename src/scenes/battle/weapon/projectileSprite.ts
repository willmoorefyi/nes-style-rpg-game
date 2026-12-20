/**
 * Pass RA E4 (moved out of moveStage.ts for its line guideline): the drawing of a move's projectile. The weapon's
 * own sprite is a Sprite that takes the atlas frame pointing along its travel; an arrow or a shot is a two-colour bar
 * drawn from weapon-motion.yaml `projectiles.sprites` (its head at +x) and rotated; the tether is one line.
 */
import { Container, Graphics, Sprite } from 'pixi.js';
import { hexColour, type ProjectilesData } from '../../../types/attackMoves.js';
import { WEAPON_SCALE, type WeaponFrames } from '../../../rendering/WeaponArt.js';
import { travelAngleIndex, travelRotation, type Pt } from './moveProjectile.js';

/** The projectile `name`: the weapon's frames when it is the weapon itself and its art is loaded, else the drawn
 *  sprite of that name (a weapon without art: the first drawn sprite stands in). */
export function buildProjectile(name: string, data: ProjectilesData, frames: WeaponFrames | null): Container {
  let out: Container;
  if (frames) {
    out = new Sprite();
  } else {
    const s = data.sprites[name] ?? Object.values(data.sprites)[0];
    const k = WEAPON_SCALE;
    const g = new Graphics();
    if (s) {
      g.rect(-s.length * k / 2, -s.width * k / 2, (s.length - s.head) * k, s.width * k).fill(hexColour(s.colours[0]));
      g.rect((s.length / 2 - s.head) * k, -s.width * k / 2, s.head * k, s.width * k).fill(hexColour(s.colours[1]));
    }
    out = g;
  }
  out.label = `projectile.${name}`;
  return out;
}

/** Put `shot` at `at`, pointing from `a` to `b`. */
export function aimProjectile(shot: Container, frames: WeaponFrames | null, at: Pt, a: Pt, b: Pt): void {
  if (shot instanceof Sprite && frames) {
    const i = travelAngleIndex(a, b);
    const [, , w, h] = frames.frames[i] ?? [0, 0, 0, 0];
    shot.texture = frames.textures[i] ?? shot.texture;
    shot.position.set(at.x - (w * WEAPON_SCALE) / 2, at.y - (h * WEAPON_SCALE) / 2);
  } else {
    shot.position.set(at.x, at.y);
    shot.rotation = travelRotation(a, b);
  }
}

/** The tether: one line from the hand to the projectile. */
export function drawTether(line: Graphics, tether: ProjectilesData['tether'], hand: Pt, at: Pt): void {
  line.clear().moveTo(hand.x, hand.y).lineTo(at.x, at.y).stroke({ width: tether.width * WEAPON_SCALE, color: hexColour(tether.colour) });
}
