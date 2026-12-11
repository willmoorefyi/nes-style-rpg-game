import { describe, it, expect } from 'vitest';
import { Container, Sprite, Texture } from 'pixi.js';
import { FLOW_EDGE_MS, flagCellDelay, flowAlpha, flowDelays, flowDoneMs } from '../../src/rendering/patchFlow.js';
import { BakedMapRenderer } from '../../src/rendering/BakedMapRenderer.js';
import { Camera } from '../../src/rendering/Camera.js';
import { MistDrift } from '../../src/scenes/exploration/mist/MistDrift.js';
import type { MapData } from '../../src/types/index.js';
import type { MapPatch } from '../../src/types/quest.js';

/** A gutter from (2, 0) down to (2, 4) with a T west and east at row 4, and a 2x2 mist bank past its west end. */
const flow = { from: [2, 0] as [number, number], ms: 2400 };
const gutter: MapPatch = { id: 'g', flag: 'F', terrain: 8, flow,
  cells: [[2, 0], [2, 1], [2, 2], [2, 3], [2, 4], [1, 4], [3, 4], [4, 4]] };
const bank: MapPatch = { id: 'b', flag: 'F', terrain: 8, flow, cells: [[0, 4], [-1, 4], [0, 5], [-1, 5]] };

describe('CS-L146: a patch flow reveal (patchFlow.ts)', () => {
  it('delays each cell by its distance from the source through its group, the farthest at ms', () => {
    const d = flowDelays([gutter, bank]);
    const g = d.get('g')!;
    const b = d.get('b')!;
    expect(g.get('2,0')).toBe(0);
    // farthest: (-1, 5), 4 + 3 + 1 = 8 steps
    expect(b.get('-1,5')).toBe(2400);
    expect(g.get('2,4')).toBe(2400 * 4 / 8);
    expect(g.get('1,4')).toBe(g.get('3,4'));              // both arms of the T fill together
    expect(b.get('0,4')!).toBeGreaterThan(g.get('1,4')!); // the bank parts after the gutter reaches it
    const order = [[2, 0], [2, 2], [2, 4], [1, 4]].map(([x, y]) => g.get(`${x},${y}`)!);
    expect([...order].sort((p, q) => p - q)).toEqual(order);
    expect(flagCellDelay([gutter, bank], d, 'F', 0, 5)).toBe(b.get('0,5'));
    expect(flagCellDelay([gutter, bank], d, 'G', 0, 5)).toBeUndefined();
    expect(flowDoneMs(d)).toBe(2400 + FLOW_EDGE_MS);
  });

  it('a cell fades in over FLOW_EDGE_MS from its delay; a patch without flow has no delays', () => {
    expect(flowAlpha(500, 0)).toBe(0);
    expect(flowAlpha(500, 500 + FLOW_EDGE_MS / 2)).toBeCloseTo(0.5);
    expect(flowAlpha(500, Infinity)).toBe(1);
    expect(flowDelays([{ id: 'x', flag: 'F', terrain: 1, cells: [[0, 0]] }]).size).toBe(0);
  });

  it('a cell no step of its group reaches starts at ms (deterministic either way)', () => {
    const lone: MapPatch = { ...bank, id: 'lone', cells: [[9, 9]] };
    expect(flowDelays([gutter, lone]).get('lone')!.get('9,9')).toBe(2400);
    expect(flowDelays([gutter, bank])).toEqual(flowDelays([gutter, bank]));
  });
});

function map(): MapData {
  return { id: 'f', width: 16, height: 16, layers: [], tilesets: [], collision: new Array(256).fill(0), npcs: [],
    transitions: [], art: { tile: 48, chunk: 16, below: ['b.png'], above: [null] },
    inspect: [{ x: 5, y: 0, text: ['A tap.'], setFlag: 'F' }],
    patches: [{ ...gutter, cells: gutter.cells.map(([x, y]) => [x + 2, y + 2]), flow: { from: [4, 2], ms: 300 } }] };
}

describe('CS-L146: BakedMapRenderer draws a flow patch in cell by cell', () => {
  it('shows a flow patch whole when its flag is set at load, and reveals it from the source when it flips', async () => {
    let on = true;
    const m = map();
    const cam = new Camera(new Container());
    cam.setMapBounds(16, 16);
    cam.follow({ x: 0, y: 0 });
    cam.update();
    const at = new BakedMapRenderer(m, { below: [Texture.WHITE], above: [null], patches: { g: Texture.WHITE } }, { hasFlag: () => on });
    at.setCamera(cam);
    at.render();
    const node = at.container.children[at.container.children.length - 1] as Container;
    expect(node.children).toHaveLength(8);
    expect(node.visible).toBe(true);
    expect((node.children as Sprite[]).every((c) => c.alpha === 1)).toBe(true);

    on = false;
    const r = new BakedMapRenderer(m, { below: [Texture.WHITE], above: [null], patches: { g: Texture.WHITE } }, { hasFlag: () => on });
    r.setCamera(cam);
    r.render();
    const n2 = r.container.children[r.container.children.length - 1] as Container;
    expect(n2.visible).toBe(false);
    on = true;
    r.render();
    await new Promise((res) => setTimeout(res, 120));
    r.render();
    const cells = n2.children as Sprite[];
    expect(cells[0].alpha).toBeGreaterThan(0);              // the source cell first
    expect(cells[7].alpha).toBe(0);                          // the far arm's end not yet
    await new Promise((res) => setTimeout(res, 300 + FLOW_EDGE_MS));
    r.render();
    expect(cells.every((c) => c.alpha === 1)).toBe(true);
  });
});

describe('CS-L146: the mist parts with its bank flow', () => {
  it('a bank cell drifts on after its flag is set until the flow front reaches it; at load it is clear', () => {
    const mist = [{ flag: 'F', rows: [[4, -1, 0], [5, -1, 0]] as [number, number, number][], colors: [0xadb5a5, 0x394239] as [number, number] }];
    const drift = new MistDrift(mist, 48, [gutter, bank]);
    let set = false;
    drift.follow(() => set, 0);
    expect(drift.visibleCount).toBe(4);
    set = true;
    drift.follow(() => set, 1000);                            // the flip
    expect(drift.visibleCount).toBe(4);
    drift.follow(() => set, 1000 + 2400 * 6 / 8 + FLOW_EDGE_MS);   // past (0, 4): 6 steps
    expect(drift.visibleCount).toBeLessThan(4);
    drift.follow(() => set, 1000 + 2400 + FLOW_EDGE_MS);
    expect(drift.visibleCount).toBe(0);
    const loaded = new MistDrift(mist, 48, [gutter, bank]);
    loaded.follow(() => true, 0);
    expect(loaded.visibleCount).toBe(0);
  });
});
