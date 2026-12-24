import type { DataLoader } from '../core/DataLoader.js';
import type { SpellData, SpellType } from '../types/index.js';

export class SpellRegistry {
  private static spells: Map<string, SpellData> = new Map();
  private static initialized = false;

  static async init(loader: DataLoader): Promise<void> {
    if (this.initialized) return;
    const data = await loader.loadSpells('assets/data/spells.yaml');
    for (const spell of data) {
      this.spells.set(spell.id, spell);
    }
    this.initialized = true;
  }

  static getSpell(id: string): SpellData | undefined {
    return this.spells.get(id);
  }

  static getByLevel(level: number): SpellData[] {
    return Array.from(this.spells.values()).filter(s => s.level === level);
  }

  /**
   * The list order of spells (QOL 2026-12-03): by level, then by spells.yaml's order within the level (the original's slot
   * order: the white spells, then the black); an id the registry doesn't know sorts last. Used by every spell list.
   */
  static compare(a: string, b: string): number {
    const sa = this.spells.get(a), sb = this.spells.get(b);
    if (!sa || !sb) return (sa ? 0 : 1) - (sb ? 0 : 1);
    if (sa.level !== sb.level) return sa.level - sb.level;
    const ids = Array.from(this.spells.keys());
    return ids.indexOf(a) - ids.indexOf(b);
  }

  /** Spell ids in list order (see compare). */
  static sortIds(ids: readonly string[]): string[] {
    return [...ids].sort((a, b) => this.compare(a, b));
  }

  static getByType(type: SpellType): SpellData[] {
    return Array.from(this.spells.values()).filter(s => s.type === type);
  }

  static reset(): void {
    this.spells.clear();
    this.initialized = false;
  }
}
