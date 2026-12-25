/**
 * Pass RA E4 (moved out of moveStage.ts for its line guideline): the drawing of a move's projectile. The weapon's
 * own sprite is a Sprite that takes the atlas frame pointing along its travel. An arrow, a bolt or a shot is its
 * drawn sprite of the battle-fx atlas (factory bead tf-dzs: weapon-motion.yaml `projectiles.sprites.<name>.glyph`,
 * its head at +x, centred and rotated); without the atlas's art it is the data's two-colour bar. The tether is one
 * line.
 */
import { Container, Graphics, Sprite } from 'pixi.js';
import { hexColour, WEAPON_SPRITE, type ProjectilesData } from '../../../types/attackMoves.js';
import type { WeaponFamily } from '../../../types/weapons.js';
import { WEAPON_SCALE, type WeaponFrames } from '../../../rendering/WeaponArt.js';
import type { FxAtlas } from '../fx/fxAtlas.js';
import { travelAngleIndex, travelRotation, type Pt } from './moveProjectile.js';

/** The drawn sprite a move's projectile `name` is for a weapon of `family`: the family's own (`projectiles.families`:
 *  a crossbow's bolt, a gun's shot), else the move's. The weapon's own sprite stays the weapon. */
export function projectileName(name: string, data: ProjectilesData, family: WeaponFamily | null | undefined): string {
  if (name === WEAPON_SPRITE || !family) return name;
  return data.families?.[family] ?? name;
}

/** `glyph`'s frame as a sprite at the weapons' scale, or null when the atlas has no art for it. */
export function glyphSprite(atlas: FxAtlas | null | undefined, glyph: string | undefined, frame = 0): Sprite | null {
  if (!glyph || !atlas?.hasArt || !atlas.glyph(glyph)) return null;
  const tex = atlas.texture(glyph, frame);
  if (!tex) return null;
  const out = new Sprite(tex);
  out.scale.set(WEAPON_SCALE / atlas.artScale);
  return out;
}

/** The projectile `name`: the weapon's frames when it is the weapon itself and its art is loaded, else the drawn
 *  sprite of that name (a weapon without art: the first drawn sprite stands in). */
export function buildProjectile(name: string, data: ProjectilesData, frames: WeaponFrames | null, atlas?: FxAtlas | null): Container {
  let out: Container;
  if (frames) {
    out = new Sprite();
  } else {
    const s = data.sprites[name] ?? Object.values(data.sprites)[0];
    const drawn = glyphSprite(atlas, s?.glyph);
    if (drawn) {
      drawn.anchor.set(0.5);
      out = drawn;
    } else {
      const k = WEAPON_SCALE;
      const g = new Graphics();
      if (s) {
        g.rect(-s.length * k / 2, -s.width * k / 2, (s.length - s.head) * k, s.width * k).fill(hexColour(s.colours[0]));
        g.rect((s.length / 2 - s.head) * k, -s.width * k / 2, s.head * k, s.width * k).fill(hexColour(s.colours[1]));
      }
      out = g;
    }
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
