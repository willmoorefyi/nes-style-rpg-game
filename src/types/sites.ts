/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 3.1, 3.2 G3): the map, NPC and inspect fields of the Classic sites. `MapData`
 * and `MapNPC` take them through `MapDataQuestFields` / `MapNPCQuestFields` (types/quest.ts); `MapInspectCell`
 * extends `MapInspectSiteFields` in place (types/index.ts). The fields are allowed only on the maps `sites.yaml`
 * lists (D-CS18, `schemaValidationSites.ts`). Later waves add their mechanics' fields here (D-CS7).
 */
import type { CellXY } from './quest.js';
import type { MapDataTideFields } from './sitesTide.js';

/** M3: step plates and ordered stones. A plate is a sequence of one cell. */
export interface MapSequence {
  id: string;
  /** The cells in the order they must be stepped on; a wrong one resets the progress. */
  cells: CellXY[];
  /** The flag the final cell sets. */
  flag: string;
  /** Lines shown when the final cell sets the flag ("Something clicks under your feet."). */
  text?: string[];
  /** CS-2 (site 6): lines shown on each correct step that does not complete it ("The stone hums."). */
  stepText?: string[];
  /** CS-2: lines shown when a wrong cell resets progress already made ("The hum dies away."). */
  resetText?: string[];
  /** CS-2 fix2 (L26): one display flag per cell, set while that cell is stepped on in order (each moon stone lit as it
   *  is stepped, all dark again on a reset, all set once solved), so a patch per cell can draw the progress. Drawing
   *  only: they gate nothing, and a map load clears them with the in-memory progress. */
  stepFlags?: string[];
}

/** M7 (CS-2): dark halls with a carried light. Inside `rects` (or the whole map with `all`), only the cells within
 *  the light's radius of the hero are drawn; `radius` while `lightFlag` is set, else `radiusUnlit`. Drawing only: the
 *  dark never changes walking. */
export interface MapDark {
  /** The dark areas, inclusive [x0, y0, x1, y1]; absent with `all`. */
  rects?: [number, number, number, number][];
  all?: boolean;
  lightFlag: string;
  radius: number;
  radiusUnlit: number;
}

/** CS-2 fix2 (L28): a map's water (or T0's lava) effect, by the compiler: runs [y, x0, x1], two 15-bit colours. */
export interface MapWater {
  rows: [number, number, number][];
  ripple: number;
  glint: number;
  /** CS-3: the water patches (their cells wet or dry while their flags are set). */
  patches?: MapWaterPatch[];
}

/** CS-3 (M6): water cells a patch adds (`wet`) or dries up (not `wet`) while its flag is set, so the shimmer follows
 *  the water level (a drained basin stops shimmering). Patches apply in list order; the last one set wins. */
export interface MapWaterPatch {
  flag: string;
  rows: [number, number, number][];
  wet: boolean;
}

/** CS-3 (M5): a rail line. Stepping onto `path[0]` (its parked cart) boards the first line there whose `requiredFlag`
 *  holds; the party rides every cell to `path[last]` (a transition on the path ends the ride and is taken). Cells
 *  after the first may block walking (rail-only: a trestle over a chasm, a line over a clay sink). `back` marks a
 *  return line (its far end is reached on foot too, so the "rides are needed" check skips it).
 *  int-beacon (the Gloam's chute, user playtest 2026-12-09): `ride: slide` is a chute, slid faster and with no cart;
 *  `keepFacing` keeps the hero's facing (pushed back off a chute's foot); `text` shows once a map load, at the ride's
 *  end ("The chute is too steep and slick to climb."). */
export interface MapConveyor {
  id: string;
  path: [number, number][];
  requiredFlag?: string;
  ride?: 'cart' | 'slide';
  back?: boolean;
  keepFacing?: boolean;
  text?: string[];
}

/** CS-3: a warden's blink on real time (in memory, never saved; D-CS22): its eyes are shut for `shutMs` (the last
 *  `warnMs` of it flickering), then open for `openMs`. `flag` is held while they are open (a hazard and the glare
 *  read it); `eyesFlag` while they show open (open, and the flicker's on beats: the warden's art). */
export interface MapBlink {
  flag: string;
  eyesFlag: string;
  openMs: number;
  shutMs: number;
  warnMs: number;
  phaseMs: number;
  /** Lines shown the first time its glare hurts on a map load ("The warden's eyes burn into you."). */
  text?: string[];
}

/** CS-3: a rot-mist bank's slow drift, drawn over its cells (`rows`, as `MapWater`) while `flag` is unset, in two
 *  15-bit colours (0xRRGGBB). Drawing only: the bank's collision is its base terrain and a patch on `flag`. */
export interface MapMist {
  flag: string;
  rows: [number, number, number][];
  colors: [number, number];
}

/** CS-L172 (rule 38): a step into a blocked cell of `rects` ([x0, y0, x1, y1] inclusive) says `text` once per press
 *  (FieldGateRefusal.blocked) unless `unlessFlag` is held; the cells still block by their own terrain. */
export interface MapRefusal {
  rects: [number, number, number, number][];
  text: string[];
  unlessFlag?: string;
}

import type { MapCrack, MapGust } from './sitesWind.js';
export type { GustDir, MapCrack, MapGust } from './sitesWind.js';

/** The site fields of `MapData` (CS-0: M3's sequences; CS-2: M7's dark; CS-2 fix2: the water; CS-3: the rails, the
 *  blinks and the mist; CS-4: M5's glare ice, `slick`: rects [x0, y0, x1, y1] inclusive, fieldRulesIce.ts). */
export interface MapDataSiteFields extends MapDataTideFields {   // CS-6: M11's tide and timers (sitesTide.ts)
  sequences?: MapSequence[];
  dark?: MapDark;
  water?: MapWater;
  lava?: MapWater;   // T0 (CS-L207): any map's (not site-only), lava/lavaMotion.ts
  conveyors?: MapConveyor[];
  blinks?: MapBlink[];
  mist?: MapMist[];
  slick?: [number, number, number, number][];
  /** CS-5: M5's gusts and M9's cracking floors (fieldRulesWind.ts). */
  gusts?: MapGust[];
  cracks?: MapCrack[];
  refusals?: MapRefusal[];
  noCanoe?: true;   // CS-L70: the canoe never launches here (every site map: lava, sand and water are gates)
  canoe?: true;     // CS-L330: a world-map stand-in (test-dock) takes the canoe; no other map but overworld does
}

/** The site fields of `MapNPC` (CS-0: M1's gold chests). */
export interface MapNPCSiteFields {
  /** M1: a chest of gold (with `chestFlag`, no `chestItem`): the party gains this much gold once. */
  chestGold?: number;
  /** CS-7 (M10): the cells this NPC may stand on (a herd beast). Each map entry picks one (`fieldRulesHerd.ts`,
   *  a seeded index advancing per entry, in memory); its own `x`, `y` is the first. The solver blocks every one. */
  placements?: CellXY[];
}

/** The site fields of an inspect cell (M2: levers and toggles). At most one of `setFlag`, `clearFlag`, `toggleFlag`. */
export interface MapInspectSiteFields {
  setFlag?: string;
  clearFlag?: string;
  toggleFlag?: string;
  /** The lever works only while this flag is set; else `blockedText` shows and no flag changes. */
  requiredFlag?: string;
  /** CS-7: every one of these flags too (the barrow capstone's two wards, Nocturne's two-rune moon doors). */
  requiredFlags?: string[];
  blockedText?: string[];
  /** A toggle's lines once it is set / cleared (else `text`). */
  onText?: string[];
  offText?: string[];
  /** A second pull shows `text` and changes nothing (a `setFlag` lever that stays down). */
  once?: boolean;
  /** Playtest fix 2026-12-09: the view shakes for this many ms when the lever acts (the Deepmine's blasts). */
  shake?: number;
}

/** The site-only field names (D-CS18): a map not in `sites.yaml` may carry none of them. */
export const SITE_MAP_FIELDS = ['sequences', 'dark', 'water', 'conveyors', 'blinks', 'mist', 'slick', 'gusts', 'cracks', 'noCanoe', 'tide', 'timers'] as const;
export const SITE_NPC_FIELDS = ['chestGold', 'placements'] as const;
export const SITE_INSPECT_FIELDS = ['setFlag', 'clearFlag', 'toggleFlag', 'requiredFlag', 'requiredFlags', 'blockedText',
  'onText', 'offText', 'once', 'shake'] as const;

/** `assets/data/sites.yaml` (D-CS3): one map of a site, with its treasure band. */
export interface SiteMap {
  id: string;
  band: string;
  /** CS-1L (L10): the place type (crypt, house, cellar, tower, sea_cave, den, ...); its materials and props come from
   *  that type's list (`layouts/sites/site_places.json`, siteMaterials.test.ts). */
  place: string;
}

/** A door into a site: a world transition (`kind: world`, on `overworld`) or a town one (`kind: town`). */
export interface SiteDoor {
  kind: 'world' | 'town';
  /** The map the door stands on, and the entrance there that the site's way out arrives at. */
  map: string;
  entrance: string;
  /** The world door's spot (a world door only). */
  spot?: string;
  /** The site map and entrance the door leads to. */
  target: string;
  targetEntrance: string;
  /** The site flags the party needs to reach this door from outside (site 3's islet: CS03_BEACON). */
  reachNeeds?: string[];
  /** CS-5: the door is reached only by air (its landing within 12 steps, `worldgen/gates_sites_air.py`). */
  vehicle?: 'airship';
}

/** A site's element on a non-site map (plan 4.2 item 1): forced on, the verifier's proofs must hold. */
export interface SiteWorldElement {
  kind: 'patch';
  id: string;
  map: string;
  flag: string;
  /** The Water cells the element may cut off from the ship lanes (dead-end water). */
  pocket?: [number, number][];
}

/** An encounter-table enemy outside its band's tables, with the reason (siteTables.test.ts). */
export interface SiteTableException {
  enemy: string;
  reason: string;
}

/** CS-1L (L5): a clue to a site whose route starts outside it (a world element): an NPC's line (`npc`, an id on
 *  `map`) or an inspect cell (a sign) within 3 cells of the spot or entrance `near`, whose text names `says` while
 *  the band's start flags and `from` are held and the site's own flags are not. */
export interface SiteClue {
  map: string;
  npc?: string;
  near?: string;
  from?: string[];
  says: string;
}

export interface SiteData {
  id: string;
  number: number;
  name: string;
  region: string;
  band: string;
  maps: SiteMap[];
  doors: SiteDoor[];
  worldElements?: SiteWorldElement[];
  needs?: string[];
  shortcuts?: string[];
  /** The boss's flag (`CS<nn>_BOSS`); none for a quiet site (CS-5: the hermit's hut, CS-L73). */
  boss?: string;
  chests: number;
  /** The named Remix anchor entrances (`cs<nn>_anchor_<role>`, D-CS11), each on one of the site's maps. */
  anchors?: string[];
  tableExceptions?: SiteTableException[];
  /** CS-1L (L5): the clues outside the site (required when it has world elements). */
  clues?: SiteClue[];
  /** CS-2 fix2 (L29): the party level at which a careful party beats the boss about 80 % of the time (the boss sim);
   *  it must suit the door's distance from the start (siteDistance.test.ts). */
  bossLevel?: number;
}

/** A treasure and fight band (plan 5): its stages and caps. */
export interface SiteBand {
  stages: string[];
  gold: [number, number];
  gearCap: number;
  consumableCap: number;
}

export interface SitesData {
  bands?: Record<string, SiteBand>;
  sites: SiteData[];
}
