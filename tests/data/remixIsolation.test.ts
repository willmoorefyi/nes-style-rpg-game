/**
 * Pass RP2 (docs/REMIX_PLACEMENT_REVIEW.md F9; RX 3.5's static guard): which classic source files name a Remix module.
 * A new importer fails here until it is listed with its reason, so the Remix world cannot spread through the classic
 * code unnoticed. The Remix modules themselves are free to import each other.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const REMIX = ['src/data/remix/', 'src/battle/remix/', 'src/scenes/battle/remix/', 'src/types/remix.ts', 'src/systems/remixDrops.ts', 'src/systems/brew.ts', 'src/scenes/ModeSelectScene.ts', 'src/data/RemixGear.ts'];
/** The classic files that may import a Remix module (types included), and why. */
const ALLOWED: Record<string, string> = {
  'src/core/Game.ts': 'loads the Remix files; holds and applies the game mode',
  'src/main.ts': 'registers the mode select scene',
  'src/systems/SaveManager.ts': 'the save keeps the mode; applies it before the party is rebuilt',
  'src/systems/MapLoader.ts': 'passes a loaded map\'s NPCs through RemixWorld.npc in Remix',
  'src/systems/BattleTrigger.ts': 'rolls a Remix drop after a won battle; opens the Remix battle scene when the ATB rules are loaded; counts a won battle for the brew',
  'src/scenes/PartyCreationScene.ts': 'pass RE1: the party\'s size and the one-hero-per-line rule come from the mode',
  'src/systems/DebugScenarioLoader.ts': 'a debug scenario may name its game mode',
  'src/types/quest.ts': 'routes the Remix field types to the shared records (types/index.ts is at its ceiling)',
  'src/data/PreviewWeapons.ts': 'pass RA after the merge with pass RG: a family\'s preview weapon is its first Remix item (RemixGear; debug previews only)',
  'src/rendering/WeaponArt.ts': 'pass RG: a Remix weapon\'s battle shape reads the draft records (RemixGear)',
  'src/scenes/bestiary/BestiaryScene.ts': 'step B3b: in Remix the bestiary shows the Remix copies (HP, armour, ward, type)',
  'src/scenes/FieldMagicScene.ts': 'step B5: in Remix a field heal is the battle\'s amount (it grows with the caster\'s intelligence)',
  'src/scenes/StatusScene.ts': 'step B5: in Remix the Status screen shows what a hero\'s armour and ward take off a hit',
  'src/scenes/FieldOrderScene.ts': 'step B4: in Remix the Order screen shows and changes each hero\'s battle row',
  'src/scenes/exploration/FieldBrew.ts': 'the brew (ruling of 2026-12-24): the one field module that asks RemixWorld.brew; FieldNpcActions calls it after an NPC\'s dialog',
  'src/scenes/battle/partySpriteView.ts': 'pass RG: the preview loader shows a Remix weapon in battle (RemixGear)',
};

function sources(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const path = join(dir, e.name);
    if (e.isDirectory()) return e.name === '__tests__' ? [] : sources(path);
    return path.endsWith('.ts') ? [path] : [];
  });
}

describe('pass RP2: Remix isolation (invariant)', () => {
  it('only the listed classic files import a Remix module', () => {
    const importers = sources('src').filter((file) => !REMIX.some((r) => file.startsWith(r)))
      .filter((file) => /from '[^']*(\/remix\/|\/remix\.js|remixDrops|systems\/brew\.js|ModeSelectScene|RemixGear)[^']*'|import\('[^']*(ModeSelectScene|RemixGear)/.test(readFileSync(file, 'utf-8')));
    expect(importers.sort()).toEqual(Object.keys(ALLOWED).sort());
  });
});
