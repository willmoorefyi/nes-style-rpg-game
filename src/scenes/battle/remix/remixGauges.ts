/**
 * The ATB gauges of the Remix battle (docs/REMIX_ATB_CORE_PLAN.md 3): one slim bar per hero inside its row of the
 * party panel, under the HP bar (five rows leave no room beside it: the status tags sit there). Filling: blue; full
 * and waiting for a command: yellow (READY); a command waiting for the stage, or acting: white; hasted or slowed: the
 * frame is green or red. A fallen or stone hero's gauge is dark.
 */
import { Graphics } from 'pixi.js';
import type { Speed } from '../../../battle/remix/AtbClock.js';
import type { BattlePartyPanel } from '../BattlePartyPanel.js';
import { PANEL_FONT } from '../BattleSceneTypes.js';

/** Where the gauge sits in a panel row: the HP bar's column and width, in the row's last 6 px. */
export const GAUGE = { x: 420, width: 340, height: 6, y: PANEL_FONT - 6 } as const;
export const GAUGE_COLORS = { fill: 0x4a8cff, ready: 0xffe14a, queued: 0xffffff, back: 0x20243c, out: 0x101018, haste: 0x58d868, slow: 0xe05858 } as const;

export type GaugeState = 'filling' | 'ready' | 'queued' | 'out';
export interface GaugeView { share: number; state: GaugeState; speed: Speed | null }

export class RemixGauges {
  readonly bars: Graphics[] = [];
  private last: string[] = [];

  constructor(panel: BattlePartyPanel) {
    for (const row of panel.rows) {
      const g = new Graphics();
      g.position.set(GAUGE.x, GAUGE.y);
      row.root.addChild(g);
      this.bars.push(g);
    }
  }

  /** Redraw the bars that changed. */
  update(views: readonly GaugeView[]): void {
    views.forEach((v, i) => {
      const bar = this.bars[i];
      const px = Math.round(GAUGE.width * Math.min(1, Math.max(0, v.share)));
      const key = `${px}|${v.state}|${v.speed}`;
      if (!bar || this.last[i] === key) return;
      this.last[i] = key;
      bar.clear();
      const frame = v.speed === 'haste' ? GAUGE_COLORS.haste : v.speed === 'slow' ? GAUGE_COLORS.slow : null;
      if (frame !== null) bar.rect(-2, -2, GAUGE.width + 4, GAUGE.height + 4).fill(frame);
      bar.rect(0, 0, GAUGE.width, GAUGE.height).fill(v.state === 'out' ? GAUGE_COLORS.out : GAUGE_COLORS.back);
      if (v.state === 'out' || px <= 0) return;
      bar.rect(0, 0, px, GAUGE.height).fill(v.state === 'ready' ? GAUGE_COLORS.ready : v.state === 'queued' ? GAUGE_COLORS.queued : GAUGE_COLORS.fill);
    });
  }
}
