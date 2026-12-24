import type { Game } from '../../core/Game.js';
import type { MapData, MapNPC, ScriptedEncounter } from '../../types/index.js';
import type { NPC } from '../../entities/NPC.js';
import type { DialogManager } from '../../systems/DialogManager.js';
import { dueEncounterWhere, guardFlagOf, npcOutcome, type FieldState, type NpcOutcome } from '../../systems/fieldRules.js';
import { ClassRegistry } from '../../data/ClassRegistry.js';
import { upgradeParty } from '../../systems/ClassUpgradeSystem.js';
import { clinicQuote, DEFAULT_CLINIC_PRICE } from '../../systems/clinic.js';
import { foundText, goldFoundText, leftBehindText, receivedText, cantCarryText, itemPhrase } from '../../systems/pickupText.js';
import { ClinicScene } from '../ClinicScene.js';
import { PurchaseScene } from '../PurchaseScene.js';
import { openShopScene } from './FieldSystems.js';
import { fieldStateOf } from './fieldState.js';
import { GuardWatch } from './guardBattle.js';

/** What the NPC actions need from the exploration scene. */
export interface NpcActionHost {
  game: Game;
  dialog: DialogManager;
  map: () => MapData | null;
  playCutscene: (id: string) => Promise<void>;
  /** Show the encounter's message, then start its battle. */
  startEncounter: (encounter: ScriptedEncounter) => void;
  /** Pass CS M1: the party's gold changed (a gold chest), for the HUD. */
  goldChanged?: () => void;
}

/** The map-data view of an NPC built from the entity, for an NPC the map data doesn't list (it is present). */
function npcDef(npc: NPC): MapNPC {
  return {
    id: npc.id, x: npc.tileX, y: npc.tileY, sprite: '', dialog: npc.dialog, shopId: npc.shopId, action: npc.action,
    chestItem: npc.chestItem, chestFlag: npc.chestFlag, chestGold: npc.chestGold, giftItem: npc.giftItem, giftFlag: npc.giftFlag,
    cutscene: npc.cutscene, wander: npc.wander,
  };
}

/** The scene name the clinic's question is pushed under (re-registered on every visit). */
export const CLINIC_SCENE = '_clinic';
/** The scene name a trader's "Pay N G?" question is pushed under (re-registered on every visit). */
export const PURCHASE_SCENE = '_purchase';

/**
 * Talking to an NPC in the field (docs/WORLD_PLAN.md 5.1-5.2; W1-B): chests, gifts, trades (`requiredItem`,
 * `takeItem`, `takeGold`), the actions that follow the dialog (a fight it starts, a cutscene, the class upgrade on
 * its `actionFlag`, the clinic, a shop). What an NPC yields comes from fieldRules.npcOutcome; this applies it to the
 * game, with the bag limit.
 */
export class FieldNpcActions {
  /** The NPC whose post-dialog action runs once the dialog closes. */
  private pending: NPC | null = null;

  private readonly guard: GuardWatch;
  constructor(private readonly host: NpcActionHost) { this.guard = new GuardWatch(host.game.events); }

  clear(): void { this.pending = null; this.guard.cancel(); }

  /** The NPC's map record (all its fields: trades, actionFlag, clinicPrice), else one built from the entity. */
  private def(npc: NPC): MapNPC {
    return this.host.map()?.npcs.find((n) => n.id === npc.id) ?? npcDef(npc);
  }

  private state(): FieldState {
    return { ...fieldStateOf(this.host.game, 'walking'), gold: this.host.game.party.gold };
  }

  private outcome(npc: NPC): NpcOutcome {
    return npcOutcome(this.def(npc), this.state(), this.host.map()?.scriptedEncounters ?? []);
  }

  /** The due encounter that talking to the NPC `id` starts (`ScriptedEncounter.npc`, B1). */
  private fight(id: string | undefined): ScriptedEncounter | null {
    return dueEncounterWhere(this.host.map()?.scriptedEncounters ?? [], (e) => e.npc !== undefined && e.npc === id, this.state());
  }

  /** Apply a gift or trade: the bag limit first, then the take (item, gold), the gift and the flags. */
  private applyGift(out: NpcOutcome, lines: string[]): void {
    const { game } = this.host;
    if (out.give && !game.inventory.canAdd(out.give)) {
      lines.push(cantCarryText(out.give));
      return;
    }
    if (out.take?.item && !game.inventory.remove(out.take.item, 1)) {
      console.error(`NPC trade: the party no longer holds ${out.take.item}`);
      return;
    }
    if (out.take?.gold && !game.party.spendGold(out.take.gold)) {
      console.error(`NPC trade: the party can't pay ${out.take.gold} G`);
      return;
    }
    if (out.take?.gold) lines.push(`You paid ${out.take.gold} G.`);
    if (out.give) {
      game.inventory.add(out.give, 1);
      lines.push(receivedText(out.give));
    }
    for (const f of out.setFlags) game.gameFlags.set(f);
  }

  /** Confirm reached `npc`. Returns false when it had nothing to say or do (the field goes on). */
  talk(npc: NPC): boolean {
    const { game, dialog } = this.host;
    const out = this.outcome(npc);
    if ((npc.chestItem || npc.chestGold !== undefined) && npc.chestFlag) {
      if (!out.give && out.gold === undefined) {
        dialog.start(out.dialog);
        return true;
      }
      // pass CG-2: a monster-in-a-box fights before it opens (run allowed; loot only after the victory)
      const guard = this.def(npc).guard;
      if (guard && guard.length > 0 && !game.gameFlags.has(guardFlagOf(npc.chestFlag))) {
        this.startGuardFight(npc, guard, guardFlagOf(npc.chestFlag));
        return true;
      }
      this.openChest(npc, out, (lines) => dialog.start(lines));
      return true;
    }
    if (npc.dialog.length > 0) {
      const lines = out.dialog;
      // a sale for gold waits for the player's Yes (after the dialog); every other gift is given at once
      if ((out.give || out.setFlags.length > 0) && !out.take?.gold) this.applyGift(out, lines);
      if (lines.length > 0) {
        // the post-dialog action: a shop, the class upgrade, the clinic, a cutscene, a fight it starts (B1)
        const after = this.outcome(npc); // on the flags as they are now (a gift's flag may start a cutscene)
        if (npc.shopId || after.take?.gold || after.action || after.cutscene || after.battle !== undefined) this.pending = npc;
        dialog.start(lines);
        return true;
      }
    }
    // an NPC with nothing to say who starts a fight (B1)
    const fight = this.fight(npc.id);
    if (!fight) return false;
    this.host.startEncounter(fight);
    return true;
  }

  /** Open a reached chest: the bag limit (E1), the item, the flags, the open sprite and the found line. */
  private openChest(npc: NPC, out: NpcOutcome, show: (lines: string[]) => void): void {
    const { game } = this.host;
    if (out.gold !== undefined) {   // pass CS M1: a gold chest never meets the bag limit
      game.party.addGold(out.gold);
      this.host.goldChanged?.();
      for (const f of out.setFlags) game.gameFlags.set(f);
      npc.setOpened();
      show(out.dialog.length > 0 ? out.dialog : [goldFoundText(out.gold)]);
      return;
    }
    if (!out.give) return;
    if (!game.inventory.canAdd(out.give)) {
      // E1: a full bag leaves the chest closed for later
      show([foundText(out.give), leftBehindText(out.give)]);
      return;
    }
    game.inventory.add(out.give, 1);
    for (const f of out.setFlags) game.gameFlags.set(f);
    npc.setOpened();
    // the chest's own line ("You found a Potion!", U9), else the shared wording
    show(out.dialog.length > 0 ? out.dialog : [foundText(out.give)]);
  }

  /**
   * pass CG-2: a monster-in-a-box. Opening starts the guard fight (run allowed, as the original's); the victory sets the
   * guard flag (`BattleTrigger`'s boss-flag path) and the loot is granted at once, its line queued behind any
   * level-up lines. An escape or a defeat leaves the chest closed; once the guard flag is set it never re-fights.
   */
  private startGuardFight(npc: NPC, guard: string[], flag: string): void {
    const { game, dialog } = this.host;
    this.guard.arm(() => {
      // the exploration scene's battleEnd handler ran first (registered earlier), so a victory has set the flag
      if (!game.gameFlags.has(flag)) return;   // escaped or fell: the chest stays closed
      this.openChest(npc, this.outcome(npc), (lines) => dialog.enqueue(lines));
    });
    this.host.startEncounter({ x: npc.tileX, y: npc.tileY, enemyIds: [...guard], flag, isBoss: false,
      message: 'Monsters guard the chest!' });
  }

  /** After the dialog closed: run the pending NPC's action. Returns whether there was one. */
  runPending(): boolean {
    const npc = this.pending;
    if (!npc) return false;
    this.pending = null;
    const fight = this.fight(npc.id);
    if (fight) {
      this.host.startEncounter(fight);
      return true;
    }
    if (this.outcome(npc).take?.gold) {
      this.openPurchase(npc);
      return true;
    }
    const cutscene = this.outcome(npc).cutscene;
    const def = this.def(npc);
    if (cutscene) {
      // then its `fight` starts at once (CS-L340: the false king), or a class-upgrade NPC (Bahamut's seal) upgrades
      this.host.playCutscene(cutscene).then(() => {
        const next = this.fight(def.cutscene?.fight);
        if (next) this.host.startEncounter(next);
        else if (npc.action === 'classUpgrade') this.upgrade(def);
      }).catch((e) => console.error(`Cutscene ${cutscene} failed:`, e));
      return true;
    }
    if (npc.action === 'classUpgrade') {
      this.upgrade(def);
      return true;
    }
    if (npc.action === 'clinic') {
      this.openClinic(def.clinicPrice ?? DEFAULT_CLINIC_PRICE);
      return true;
    }
    if (npc.shopId) openShopScene(this.host.game, npc.shopId);
    return true;
  }

  /** P2-09: a sale for gold asks Yes / No; Yes pays, hands over the gift and says so, No leaves the offer standing. */
  private openPurchase(npc: NPC): void {
    const { game, dialog } = this.host;
    const out = this.outcome(npc);
    const gold = out.take?.gold ?? 0;
    const what = out.give ? itemPhrase(out.give) : 'this';
    const pay = (yes: boolean): void => {
      if (!yes) {
        dialog.start(['Another time, then.']);
        return;
      }
      const lines: string[] = [];
      const now = this.outcome(npc); // on the state as it is now
      if (now.take?.gold) this.applyGift(now, lines);
      if (lines.length > 0) dialog.start(lines);
    };
    game.scenes.register(PURCHASE_SCENE, new PurchaseScene(game, `Pay ${gold} G for ${what}?`, pay));
    game.scenes.push(PURCHASE_SCENE).catch((e) => console.error('Purchase failed to open:', e));
  }

  /** The class upgrade on the NPC's `actionFlag` (GAP-8), and its messages in the dialog box. */
  private upgrade(def: MapNPC): void {
    const game = this.host.game;
    const messages = upgradeParty([...game.party.all], game.gameFlags, ClassRegistry.getAllClasses(), def.actionFlag);
    this.host.dialog.start(messages.length > 0 ? messages : ['You are not yet ready for this.']);
  }

  /** GAP-16: nobody fallen, a line; else the clinic's Yes / No over the town, and its result in the dialog box. */
  private openClinic(price: number): void {
    const { game, dialog } = this.host;
    if (clinicQuote(game.party.all, price).fallen.length === 0) {
      dialog.start(['Nobody here needs reviving.']);
      return;
    }
    game.scenes.register(CLINIC_SCENE, new ClinicScene(game, price, (lines) => dialog.start(lines)));
    game.scenes.push(CLINIC_SCENE).catch((e) => console.error('Clinic failed to open:', e));
  }
}
