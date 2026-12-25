import { Character } from './Character.js';
import type { CharacterSaveData } from '../types/index.js';
import { xpShare } from '../battle/Rewards.js';

/** Gold a new party starts with (the original: 400, NG-5). */
export const STARTING_GOLD = 400;

export class PartyManager {
  private members: Character[] = [];
  private _gold = 0;
  /** The member the player chose to lead on the field (QOL leader); null = the default rule (the first living). */
  private _fieldLeader: Character | null = null;
  /** The most heroes: 4, or the Remix party's 5 (pass RE1; the caller passes the mode's size). */
  constructor(readonly maxSize = 4) {}

  add(character: Character): boolean {
    if (this.members.length >= this.maxSize) return false;
    this.members.push(character);
    return true;
  }

  remove(index: number): Character | null {
    if (index < 0 || index >= this.members.length) return null;
    const [gone] = this.members.splice(index, 1);
    if (gone === this._fieldLeader) this._fieldLeader = null;
    return gone;
  }

  get(index: number): Character | null {
    return this.members[index] ?? null;
  }

  get size(): number { return this.members.length; }
  get all(): readonly Character[] { return this.members; }

  swap(i: number, j: number): boolean {
    if (i < 0 || j < 0 || i >= this.members.length || j >= this.members.length) return false;
    [this.members[i], this.members[j]] = [this.members[j], this.members[i]];
    return true;
  }

  /**
   * The chosen field leader (QOL leader): a member reference, not a slot, so a later reorder keeps the same hero in
   * front on the field without moving them in the party. Null when none is chosen (the first living member leads).
   */
  get fieldLeader(): Character | null {
    return this._fieldLeader && this.members.includes(this._fieldLeader) ? this._fieldLeader : null;
  }

  /** Choose member `index` as the field leader (its slot is unchanged); an index off the party clears the choice. */
  setFieldLeader(index: number): boolean {
    this._fieldLeader = this.members[index] ?? null;
    return this._fieldLeader !== null;
  }

  get gold(): number { return this._gold; }
  addGold(amount: number): void { this._gold += amount; }
  setGold(amount: number): void { this._gold = amount; }
  spendGold(amount: number): boolean {
    if (this._gold < amount) return false;
    this._gold -= amount;
    return true;
  }

  distributeXp(amount: number): boolean[] {
    const living = this.members.filter(m => m.currentHp > 0);
    if (living.length === 0) return [];
    const share = xpShare(amount, living.length);
    return living.map(m => m.addXp(share));
  }

  /** `fieldLeader` (the chosen leader's slot) only when one is chosen, so older saves and snapshots look the same. */
  toJSON(): object {
    const json: { members: CharacterSaveData[]; gold: number; fieldLeader?: number } =
      { members: this.members.map(m => m.toJSON()), gold: this._gold };
    const lead = this.fieldLeader;
    if (lead) json.fieldLeader = this.members.indexOf(lead);
    return json;
  }

  /** A missing or invalid `fieldLeader` (a save from before QOL leader) loads with none chosen. */
  static fromJSON(data: { members: CharacterSaveData[]; gold: number; fieldLeader?: number }): PartyManager {
    const party = new PartyManager(Math.max(4, data.members.length));
    for (const memberData of data.members) {
      const char = Character.fromJSON(memberData);
      if (char) party.members.push(char);
    }
    party._gold = data.gold;
    // a member that failed to load shifts the slots, so the index is only trusted when every member loaded
    const lead = data.fieldLeader;
    if (typeof lead === 'number' && Number.isInteger(lead) && party.members.length === data.members.length) {
      party.setFieldLeader(lead);
    }
    return party;
  }
}