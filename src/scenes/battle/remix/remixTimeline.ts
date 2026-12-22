/**
 * The Remix battle's timeline (docs/REMIX_ATB_CORE_PLAN.md 13.2): one text row along the top of the battlefield,
 * `NEXT` and the next actors as the clock predicts them (`predictOrder`), soonest first. A hero is its name; an enemy
 * is `!` and its name, in orange, so the side does not rest on colour alone; the actor on stage is yellow. A model:
 * it knows nothing of what an actor will choose, a lost turn, a Haste or Slow running out, or the player's delay.
 */
import { BitmapText, Container } from 'pixi.js';
import type { RemixBattleMachine } from '../../../battle/remix/RemixBattleMachine.js';
import { predictOrder } from '../../../battle/remix/atbPredict.js';
import { nameOf } from '../../../battle/remix/remixInfo.js';
import { NES_FONT } from '../../../ui/NESFont.js';
import { FONT_SIZE } from '../../../core/LayoutConstants.js';
import { glyphWidth } from '../battleMessageUtils.js';
import { BATTLE_MESSAGE_HEIGHT } from '../BattleSceneTypes.js';

export const TIMELINE_COUNT = 8;
export const TIMELINE_FONT = FONT_SIZE;
/** The row's top: just under the message window. */
export const TIMELINE_Y = BATTLE_MESSAGE_HEIGHT + 8;
/** The letters of a name; an enemy's entry is one longer (`!`). */
export const TIMELINE_NAME = 7;
const HERO = 0xffffff, ENEMY = 0xffa040, ACTING = 0xffff88, LABEL = 0x9aa0b8;

/** The ids of the next `count` actors: the one on stage, the orders in line, the ready heroes, then by the gauges. */
export function timelineOrder(machine: RemixBattleMachine, count = TIMELINE_COUNT): string[] {
  const { clock } = machine;
  const ids = [...machine.allParty.map((_c, i) => `party_${i}`), ...machine.allEnemies.map((e) => e.id)];
  const units = ids.map((id) => {
    const fillSeconds = clock.isHeld(id) ? Infinity : clock.fillSeconds(id);
    // a staggered enemy held out of the queue (abilities step A1b): it is as far from acting as its hold has left
    const held = machine.staggerHeldUntil(id);
    const gauge = held === null || !Number.isFinite(fillSeconds) ? clock.gauge(id) : 100 * (1 - Math.max(0, held - clock.time) / fillSeconds);
    return { id, gauge, fillSeconds };
  });
  const stage = machine.stage;
  const waiting = [...(stage ? [stage.action.actorId] : []), ...machine.waitingActions.map((q) => q.id), ...machine.ready];
  return predictOrder(units, waiting, machine.rules.meanStage, count, stage?.left);
}

/** A name cut to `TIMELINE_NAME` letters, keeping the letter that tells two of a kind apart ("Goblin B" -> "Gobli B"). */
export function shortName(name: string): string {
  if (name.length <= TIMELINE_NAME) return name;
  const tail = /^(.*) ([A-Z])$/.exec(name);
  return tail ? `${tail[1].slice(0, TIMELINE_NAME - 2).trimEnd()} ${tail[2]}` : name.slice(0, TIMELINE_NAME).trimEnd();
}

export class RemixTimeline {
  readonly container = new Container();
  private readonly texts: BitmapText[] = [];
  private shown = '';

  constructor(private readonly machine: RemixBattleMachine, layer: Container, x: number) {
    this.container.position.set(x, TIMELINE_Y);
    layer.addChild(this.container);
    for (let i = 0; i <= TIMELINE_COUNT; i++) {
      const t = new BitmapText({ text: i === 0 ? 'NEXT' : '', style: { fontFamily: NES_FONT, fontSize: TIMELINE_FONT, fill: 0xffffff } });
      t.tint = LABEL;
      this.texts.push(t);
      this.container.addChild(t);
    }
  }

  /** The entries on screen, soonest first. */
  get entries(): string[] { return this.texts.slice(1).map((t) => t.text).filter((t) => t); }

  /** Redraw when the order changed; `show`: the battle is running (hidden in the intro and at the end). */
  update(show: boolean): void {
    const { machine } = this;
    this.container.visible = show;
    if (!show) return;
    const order = timelineOrder(machine);
    const acting = machine.stage?.action.actorId;
    const key = `${acting ?? ''}|${order.join(',')}`;
    if (key === this.shown) return;
    this.shown = key;
    let x = glyphWidth(TIMELINE_FONT) * 6;
    this.texts.slice(1).forEach((t, i) => {
      const id = order[i];
      const hero = id?.startsWith('party_') ?? false;
      const name = id ? nameOf(machine, id) ?? '' : '';
      t.text = hero ? name.slice(0, TIMELINE_NAME) : name ? `!${shortName(name)}` : '';
      t.tint = i === 0 && id === acting ? ACTING : hero ? HERO : ENEMY;
      t.x = x;
      x += glyphWidth(TIMELINE_FONT) * (t.text.length + 2);
    });
  }
}
