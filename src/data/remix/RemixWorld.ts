/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md): the Remix world, an overlay on the classic data read only while the game
 * mode is remix: the Remix items (real items: price, who may equip, hit and crit), the shop records, what the chests
 * hold and the monster drops. Pass RP2: also the classic gear and classes as Remix holds them (remixAccess.ts). `load` reads the five files of assets/data/remix/ once; `apply` installs or clears the
 * overlays (sync, idempotent). No map, classic record or classic file changes.
 */
import type { AssetLoader } from '../../core/AssetLoader.js';
import { validateItemData } from '../../core/schemaValidationItems.js';
import { validateShopData } from '../../core/schemaValidation.js';
import { ItemRegistry } from '../ItemRegistry.js';
import { ShopRegistry } from '../ShopRegistry.js';
import { foundText } from '../../systems/pickupText.js';
import type { ItemData, MapNPC, ShopData, SpellData } from '../../types/index.js';
import { ClassRegistry } from '../ClassRegistry.js';
import { classesOf, classicGear, lineOf, remixClasses, remixPotions } from './remixAccess.js';
import { remixHealOf } from '../../battle/remix/remixFight.js';
import { spellPotency } from '../../battle/remix/remixPotency.js';
import type { Character } from '../../entities/Character.js';
import { withFamily } from './remixFamilies.js';
import { validateAbilities } from './remixAbilities.js';
import { readBrew } from './remixBrew.js';
import type { AtbRules, EnemyAtb, GameMode, RemixAbility, RemixAccess, RemixBonus, RemixBrew, RemixDrops, RemixEnemyFile, RemixRules, RemixTreasure, RemixTreasureFile } from '../../types/remix.js';

export { classesOf };

const DIR = 'assets/data/remix';

/** The raw files, as parsed. */
export interface RemixFiles {
  items: unknown[];
  access: RemixAccess;
  shops: unknown[];
  treasure: RemixTreasureFile;
  drops: RemixDrops;
  /** The ATB battle's files (docs/REMIX_ATB_CORE_PLAN.md): without them a Remix battle runs on the classic machine. */
  enemies?: RemixEnemyFile;
  atb?: AtbRules;
  /** abilities.yaml (absent or malformed: logged, no class has an ability). */
  abilities?: unknown;
  /** brew.yaml (absent or malformed: logged, nobody brews). */
  brew?: unknown;
}

const words = (id: string): string => id.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());

const BONUS_WORDS: Array<[keyof RemixBonus, string]> = [['attack', 'ATK'], ['hit', 'Hit'], ['crit', 'Crit'], ['evade', 'Evade'],
  ['hp', 'HP'], ['agility', 'AGI'], ['magicDefense', 'M.Def']];

/** What a record's wired traits do, in the help line's words (pass RE1); an unwired trait is not named. */
function traitWords(item: ItemData): string[] {
  const out: string[] = [];
  if (item.battleSpell) out.push(`Use: ${item.battleSpell.toUpperCase()}`);
  for (const [key, word] of BONUS_WORDS) if (item.bonus?.[key]) out.push(`${word} +${item.bonus[key]}`);
  if (item.potency) out.push(`Spells +${item.potency}%`);
  if (item.bonusVsFamily) out.push(`Strong vs ${item.bonusVsFamily}`);
  if (item.element) out.push(`${words(item.element)}`);
  if (item.onHit) out.push(`${words(item.onHit.status)} touch`);
  if (item.drain) out.push('Drains HP');
  if (item.pierce) out.push('Pierces armour');
  // steps B2 and B3b: the family's rule and the marks, as the player meets them
  if (item.piercePct) out.push(`Passes ${Math.round(item.piercePct * 100)}% of armour`);
  if (item.reload) out.push('Reloads');
  if (item.bonusVsType) out.push(`Strong vs ${item.bonusVsType}`);
  if (item.enchanted) out.push('Enchanted');
  if (item.slay) out.push('May slay the weak');
  if (item.resist?.length) out.push(`Resists ${item.resist.join(', ')}`);
  if (item.ammoFor) out.push(`With a ${item.ammoFor.join(' or ')}`);
  return out;
}

/** The help line of a Remix record, in the classic style: "Spear. ATK 9, hit +15, crit 5. Strong vs aquatic." */
function describe(item: ItemData): string {
  const s = item.stats;
  const nums = item.type === 'weapon'
    ? [`ATK ${s.attack ?? 0}`, `hit +${item.hit ?? 0}`, `crit ${item.crit ?? 0}`]
    : [...(s.defense !== undefined || !(item.bonus || item.potency) ? [`DEF ${s.defense ?? 0}`] : []), ...(item.weight ? [`evade -${item.weight}`] : [])];
  const head = words(String(item.type === 'weapon' ? item.family : item.line));
  return [head, ...(nums.length ? [nums.join(', ')] : []), ...traitWords(item)].join('. ') + '.';
}

/** A Remix record as a real item: who may equip it (by own class id, access.yaml), its help line, and whether it is
 *  one of a kind ("the" in the pickup line, never sold). */
export function remixItem(rec: Record<string, unknown>, access: RemixAccess, unique = false): ItemData {
  const weapon = rec.type === 'weapon';
  const row = weapon ? access.families[String(rec.family)] : access.armour[String(rec.line)];
  if (!row) throw new Error(`remix item ${String(rec.id)}: no access row for ${String(weapon ? rec.family : rec.line)}`);
  if (weapon && (typeof rec.hit !== 'number' || typeof rec.crit !== 'number')) {
    throw new Error(`remix item ${String(rec.id)}: a weapon needs its own hit and crit`);
  }
  const item = validateItemData({
    stats: {}, ...rec, usableBy: classesOf(row, access), ownClass: true,
    ...(unique ? { unique: true, article: 'the' } : {}),
  });
  const ruled = withFamily(item, access.rules?.battle);
  return ruled.description ? ruled : { ...ruled, description: describe(ruled) };
}

/** The ability records, or none (logged) when the file is absent or bad: the battle runs without abilities. */
function installAbilities(raw: unknown): RemixAbility[] {
  if (raw === undefined) return [];
  try {
    return validateAbilities(raw);
  } catch (err) {
    console.error('Remix world: abilities.yaml is malformed; no class has an ability', err);
    return [];
  }
}

export class RemixWorld {
  private static items = new Map<string, ItemData>();
  private static access: RemixAccess | null = null;
  private static shops = new Map<string, ShopData>();
  private static treasure: RemixTreasure = {};
  private static dropTable: RemixDrops | null = null;
  private static enemyFile: RemixEnemyFile | null = null;
  private static atbRules: AtbRules | null = null;
  private static brewRule: RemixBrew | null = null;
  private static ready = false;
  private static current: GameMode = 'classic';

  /** True once the overlay files are installed (Remix can be chosen). */
  static get available(): boolean { return this.ready; }
  static get mode(): GameMode { return this.current; }

  /** Install parsed files (the loader, and tests). Throws on a bad record: Remix is then not available. */
  static install(files: RemixFiles): void {
    const unique = new Set(files.treasure.unique ?? []);
    this.items = new Map(files.items.map((r) => {
      const rec = r as Record<string, unknown>;
      const item = remixItem(rec, files.access, unique.has(String(rec.id)));
      return [item.id, item];
    }));
    this.access = files.access;
    this.shops = new Map(files.shops.map((r) => {
      const shop = validateShopData(r);
      return [shop.id, shop];
    }));
    this.treasure = files.treasure.chests;
    this.dropTable = files.drops;
    this.enemyFile = files.enemies ?? null;
    this.atbRules = files.atb ?? null;
    const battle = files.access.rules?.battle;
    if (battle) battle.abilities = installAbilities(files.abilities);
    this.brewRule = readBrew(files.brew);
    this.ready = true;
  }

  static async load(assets: Pick<AssetLoader, 'loadYaml'>): Promise<void> {
    try {
      const [items, access, shops, treasure, drops, enemies, atb] = await Promise.all([
        assets.loadYaml<unknown[]>(`${DIR}/items.yaml`), assets.loadYaml<RemixAccess>(`${DIR}/access.yaml`),
        assets.loadYaml<unknown[]>(`${DIR}/shops.yaml`), assets.loadYaml<RemixTreasureFile>(`${DIR}/treasure.yaml`),
        assets.loadYaml<RemixDrops>(`${DIR}/drops.yaml`), assets.loadYaml<RemixEnemyFile>(`${DIR}/enemies.yaml`),
        assets.loadYaml<AtbRules>(`${DIR}/atb.yaml`),
      ]);
      const abilities = await assets.loadYaml<unknown>(`${DIR}/abilities.yaml`).catch((err: unknown) => {
        console.error('Remix world: abilities.yaml failed to load; no class has an ability', err);
        return undefined;
      });
      const brew = await assets.loadYaml<unknown>(`${DIR}/brew.yaml`).catch((err: unknown) => {
        console.error('Remix world: brew.yaml failed to load; nobody brews', err);
        return undefined;
      });
      this.install({ items, access, shops, treasure, drops, enemies, atb, abilities, brew });
    } catch (err) {
      this.ready = false;
      console.error('Remix world: the overlay files failed to load; Remix mode is not available', err);
    }
  }

  /** Put the overlays in for `mode` (remix: only when available; else the classic world). Returns the mode in force. */
  static apply(mode: GameMode): GameMode {
    const remix = mode === 'remix' && this.ready;
    if (mode === 'remix' && !remix) console.error('Remix world: not loaded; the game runs as Classic');
    const access = remix ? this.access : null;
    // pass RP2: the classic gear and classes as Remix holds them (copies; built from the classic records)
    ItemRegistry.setOverlay(access ? new Map([...classicGear(ItemRegistry.classicItems(), access), ...remixPotions(ItemRegistry.classicItems(), access), ...this.items]) : null);
    if (access || this.current === 'remix') ClassRegistry.setOverlay(access ? remixClasses(ClassRegistry.classicClasses(), access) : null);
    ShopRegistry.setOverlay(remix ? this.shops : null);
    this.current = remix ? 'remix' : 'classic';
    return this.current;
  }

  /** Pass RE1: the mode's numbers (null in Classic), and the party's size. */
  static get rules(): RemixRules | null { return this.current === 'remix' ? this.access?.rules ?? null : null; }
  static get partySize(): number { return this.rules?.partySize ?? 4; }
  /** A story line as Remix words it (`rules.text`: the lines that count four heroes); Classic: the line itself. */
  static reword = (text: string): string =>
    (RemixWorld.rules?.text ?? []).reduce((t, [from, to]) => t.replace(from, to), text);
  /** True when `classId`'s line already has a hero among `picked` (D-RX45; never in Classic). */
  static lineTaken(classId: string, picked: readonly string[]): boolean {
    const access = this.current === 'remix' ? this.access : null;
    if (!access) return false;
    const line = lineOf(classId, access);
    return line !== undefined && picked.some((id) => lineOf(id, access) === line);
  }

  /** The ATB clock's numbers (null in Classic, or when the file is not installed). */
  /** Step B5: what a heal spell restores in the field in Remix (the battle's rule: it grows with the caster's
   *  intelligence); undefined in Classic. */
  static fieldHeal = (spell: SpellData, caster: Character, rng: () => number): number | undefined => {
    const battle = RemixWorld.rules?.battle;
    return battle ? remixHealOf(battle, spell, caster.stats.intelligence, rng, spellPotency(caster)) : undefined;
  };

  static get atb(): AtbRules | null { return this.current === 'remix' ? this.atbRules : null; }
  /** An enemy's ATB facts (remix/enemies.yaml), or undefined in Classic or for an unknown id. */
  static enemyAtb(id: string): EnemyAtb | undefined {
    const row = this.current === 'remix' ? this.enemyFile?.enemies[id] : undefined;
    return row && this.enemyFile ? { ...row, median: this.enemyFile.stages[row.stage].agility } : undefined;
  }

  /** The brewer's record (the ruling of 2026-12-24; null in Classic). */
  static get brew(): RemixBrew | null { return this.current === 'remix' ? this.brewRule : null; }
  /** The drop table in force (null in Classic). */
  static get drops(): RemixDrops | null { return this.current === 'remix' ? this.dropTable : null; }

  /** A map NPC as the Remix world has it (a new object when it differs): a chest's item with its found line, and the
   *  greeting of a keeper whose shop record has one. Classic: the NPC itself. */
  static npc(n: MapNPC): MapNPC {
    if (this.current !== 'remix') return n;
    const chest = n.chestFlag ? this.treasure[n.chestFlag] : undefined;
    if (chest && (n.chestItem || n.chestGold !== undefined)) {   // pass RP2: a unique may take a gold chest
      const { chestGold: _gold, ...rest } = n;
      return { ...rest, chestItem: chest.item, dialog: [foundText(chest.item)] };
    }
    const greeting = n.shopId ? this.shops.get(n.shopId)?.greeting : undefined;
    return greeting ? { ...n, dialog: greeting } : n;
  }

  static reset(): void {
    this.apply('classic');
    this.items = new Map();
    this.access = null;
    this.shops = new Map();
    this.treasure = {};
    this.dropTable = null;
    this.enemyFile = null;
    this.atbRules = null;
    this.brewRule = null;
    this.ready = false;
  }
}
