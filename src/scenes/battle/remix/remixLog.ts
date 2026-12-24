/**
 * The Remix battle's log (docs/REMIX_ATB_CORE_PLAN.md 1.4): three short lines in the message window, newest last
 * ("WAR>Ogre 212", "Ogre>THF 40", "BLM FIR2>All 88"), in place of the classic announce and result holds. A banner
 * (the opening, a boss's phase line, the end line) takes the window while it is up.
 */
import { BitmapText, Container } from 'pixi.js';
import { PASSES_THROUGH, RESISTED, STAGGERED, WEAK } from '../../../battle/remix/remixFight.js';
import type { NextActionInfo } from '../../../battle/types.js';
import { NES_FONT } from '../../../ui/NESFont.js';
import { BATTLE_MESSAGE_FONT } from '../BattleSceneTypes.js';
import { actionLabel, compactResult, entryTarget, fitEntry } from '../TurnList.js';

export const LOG_LINES = 3;
export const LOG_FONT = 28;
export const LOG_PITCH = 30;
const OLD_TINT = 0x9aa0b8;
/** How long a type's hint stays up at the start of a battle (frames; confirm skips it). */
export const HINT_FRAMES = 150;

/** The battle lines of a type or an element, as the log's short mark after the result. */
const MARKS: Record<string, string> = { [PASSES_THROUGH]: ' thru', [WEAK]: ' WEAK', [RESISTED]: ' res', [STAGGERED]: ' STG' };
/** Break's line, as the log's mark: the stacks now on the target. */
const BROKEN = /'s armour breaks! \((\d)\)$/;

/** A Sentinel or a Cover took the strike (the log's mark COV). */
const COVERED = / covers .+!$/;

/** One log line for an action: `ACTOR LABEL>TARGET RESULT`, fitted to `widthPx` (the turn list's rules). */
export function logLine(info: NextActionInfo, messages: Array<{ text: string }>, widthPx: number): string {
  const row = info.actionType === 'row' ? messages.map((m) => / moves to the (rear|front)\.$/.exec(m.text)?.[1]).find(Boolean) : undefined;
  if (row) return `${info.actorName} ROW ${row}`;   // step B4
  if (info.actionType === 'defend') return `${info.actorName} DEF`;
  const label = info.actionType === 'fight' ? '' : info.actionType === 'ability' ? info.abilityName ?? 'Ability' : actionLabel(info);
  // abilities step A4b: an ability on the hero itself is its name (Focus with the stacks now banked)
  const own = info.actionType === 'ability' ? messages.map((m) => /(?: stands guard\.| rages!| steadies\.| focuses\. \((\d)\)| loads (\w+) rounds\.)$/.exec(m.text)).find(Boolean) : undefined;
  if (own) return `${info.actorName} ${label}${own[1] ?? own[2] ? ` ${own[1] ?? own[2]}` : ''}`;
  // step B3b: what the target's type or element did to the action
  const stacks = messages.map((m) => BROKEN.exec(m.text)?.[1]).find(Boolean);
  const stole = messages.map((m) => /^Stole (.+)!$/.exec(m.text)?.[1]).find(Boolean);
  const mark = (stacks ? ` BRK${stacks}` : '') + (stole ? ` +${stole}` : '') + (messages.some((m) => COVERED.test(m.text)) ? ' COV' : '') + Object.entries(MARKS).filter(([text]) => messages.some((m) => m.text === text)).map(([, m]) => m).join('');
  return fitEntry(info.actorName, label, entryTarget(info), strikeResults(messages, info).join(' + ') + mark, widthPx * (24 / LOG_FONT));
}

/** The result of each strike of the action: one, or the two of a Fight whose off hand struck too (plan E13 of
 *  docs/REMIX_ATTACK_PLAN.md: `x3 210! + 229`, `Miss + 57KO`). */
function strikeResults(messages: Array<{ text: string }>, info: NextActionInfo): string[] {
  const strike = (text: string): boolean => text.startsWith(`${info.actorName} hits `) || text === `${info.actorName} missed!`;
  const second = info.actionType === 'fight' ? messages.findIndex((m, i) => i > 0 && strike(m.text) && messages.slice(0, i).some((b) => strike(b.text))) : -1;
  if (second < 0) return [compactResult(messages, info.actorName)];
  return [compactResult(messages.slice(0, second), info.actorName), compactResult(messages.slice(second), info.actorName)];
}

export class RemixLog {
  readonly container = new Container();
  private readonly lines: string[] = [];
  private readonly texts: BitmapText[] = [];
  private readonly bannerText: BitmapText;

  constructor(readonly widthPx: number) {
    for (let i = 0; i < LOG_LINES; i++) {
      const t = new BitmapText({ text: '', style: { fontFamily: NES_FONT, fontSize: LOG_FONT, fill: 0xffffff } });
      t.y = i * LOG_PITCH;
      this.texts.push(t);
      this.container.addChild(t);
    }
    this.bannerText = new BitmapText({ text: '', style: { fontFamily: NES_FONT, fontSize: BATTLE_MESSAGE_FONT, fill: 0xffffff,
      wordWrap: true, wordWrapWidth: widthPx } });
    this.bannerText.visible = false;
    this.container.addChild(this.bannerText);
  }

  /** The lines on screen, oldest first. */
  get shown(): readonly string[] { return this.lines; }
  get banner(): string | null { return this.bannerText.visible ? this.bannerText.text : null; }
  get lineTexts(): readonly BitmapText[] { return this.texts; }

  add(line: string): void {
    if (!line) return;
    this.lines.push(line);
    if (this.lines.length > LOG_LINES) this.lines.shift();
    this.texts.forEach((t, i) => {
      t.text = this.lines[i] ?? '';
      t.tint = i === this.lines.length - 1 ? 0xffffff : OLD_TINT;
    });
  }

  /** Show `text` over the log (null: back to the log). */
  setBanner(text: string | null): void {
    this.bannerText.visible = text !== null;
    this.bannerText.text = text ?? '';
    for (const t of this.texts) t.visible = text === null;
  }
}
