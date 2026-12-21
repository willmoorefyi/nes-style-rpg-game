import type { DataLoader } from '../core/DataLoader.js';
import type { CharacterClassData } from '../types/index.js';
import { setClassCopies } from './classRows.js';

export class ClassRegistry {
  private static classes: Map<string, CharacterClassData> = new Map();
  private static overlay: Map<string, CharacterClassData> | null = null;
  private static initialized = false;

  static async init(loader: DataLoader): Promise<void> {
    if (this.initialized) return;
    const data = await loader.loadClasses('assets/data/classes.yaml');
    for (const cls of data) {
      this.classes.set(cls.id, cls);
    }
    setClassCopies(data);   // D-HW48: a copy class reads its original's weapon-motion rows (classRows.ts)
    this.initialized = true;
  }

  /** Pass RP2: the class records Remix changes, in place of the classic ones while the mode is remix (null: none). */
  static setOverlay(classes: Map<string, CharacterClassData> | null): void {
    this.overlay = classes;
  }

  static getClass(id: string): CharacterClassData | undefined {
    return this.overlay?.get(id) ?? this.classes.get(id);
  }

  static getAll(): CharacterClassData[] {
    return Array.from(this.classes.values(), (c) => this.overlay?.get(c.id) ?? c);
  }

  static getAllClasses(): Map<string, CharacterClassData> {
    return this.overlay ? new Map(this.getAll().map((c) => [c.id, c])) : this.classes;
  }

  /** The classic records themselves, whatever the overlay. */
  static classicClasses(): CharacterClassData[] {
    return Array.from(this.classes.values());
  }

  static reset(): void {
    this.overlay = null;
    this.classes.clear();
    setClassCopies([]);
    this.initialized = false;
  }
}
