// DEMO SET 2: a street corner with a hanging signboard. Shows the "text on things" rule: the place name is painted on a
// board that lives in the world and moves with the camera, never a floating sticker. CTX.sign sets the board text.
import type { Pen } from "../engine/pen";
import type { Layer } from "../engine/types";
import { shape, rect, rrect, lin, box, soft, glow, patch, sweep, ell, rgba, hh, board, hand, F, CTX, sm } from "../engine/kit";

const GROUND = 760;
const sky = (p: Pen, f: number) => {
  shape(p, rect(-600, -400, 2520, GROUND), lin(p, 0, -400, 0, GROUND, [[0, "#f6b46a"], [0.6, "#fbd9a0"], [1, "#ffe9c4"]]), 0);
  glow(p, 1500, 260, 420, "#fff2c8", 0.8);
  for (let i = 0; i < 4; i++) { const x = ((i * 640 + f * 0.4) % 2800) - 500, y = 80 + i * 40;
    shape(p, [...ell(x, y, 120, 34, 20, 180, 360), ...ell(x + 70, y - 10, 80, 40, 20, 180, 360)], rgba("#fff6e4", 0.85), 0); }
};
const far = (p: Pen) => { // distant skyline, cool and flat
  for (let i = 0; i < 14; i++) { const x = -500 + i * 220, h = 200 + hh(i, 1) * 260; shape(p, rect(x, GROUND - h, x + 200, GROUND), "#c98a6a", 0); }
  soft(p, rect(-600, GROUND - 40, 2520, GROUND), 0.25, "#6a3a3a");
};
const shop = (p: Pen, f: number) => { // the building we stand beside, with windows and a door
  box(p, 260, 120, 1180, GROUND, "#b5523a", 7, 0.35);
  for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const x = 330 + c * 280, y = 190 + r * 200;
    shape(p, rrect(x, y, x + 170, y + 140, 8), lin(p, x, y, x, y + 140, [[0, "#ffe7b0"], [1, "#f2b860"]]), 6);
    sweep(p, [[x + 85, y], [x + 85, y + 140]], 5, 5, "#5a2a1e"); sweep(p, [[x, y + 70], [x + 170, y + 70]], 5, 5, "#5a2a1e"); }
  shape(p, rrect(620, 560, 820, GROUND, 6), "#4a2a22", 6); shape(p, ell(790, 660, 8, 8, 12), "#e8c45a", 3);
  const k = 0.85 + 0.15 * Math.sin(f * 0.06); glow(p, 720, 520, 200, "#ffd890", 0.35 * k);
};
const ground = (p: Pen) => {
  shape(p, rect(-600, GROUND, 2520, 1400), lin(p, 0, GROUND, 0, 1400, [[0, "#8a7a70"], [1, "#5a4a46"]]), 0);
  for (let x = -600; x < 2520; x += 160) sweep(p, [[x, GROUND + 10], [x - 60, 1400]], 3, 4, rgba("#3a2a26", 0.4));
  soft(p, rect(-600, GROUND - 6, 2520, GROUND + 50), 0.45);
  patch(p, [[900, 840], [1500, 840], [1700, 1000], [980, 1000]], "#ffd9a0", 0.25);
};
const sign = (p: Pen, f: number) => { // hanging board on a bracket; the text eases in on CTX.at (shot-local frame)
  sweep(p, [[1180, 260], [1460, 260]], 14, 14, "#3a2a22");
  const sw = Math.sin(f * 0.05) * 0.02;
  board(p, 1380, 420, 440, 200, { rot: sw, ropes: 150 }, () => {
    const k = sm((f - (CTX.at ?? 0)) / 10);
    p.g.globalAlpha = k; hand(p, 0, -24, CTX.sign ?? "MAIN STREET", 70, "#fff3d6", { font: F.sign, sh: "#3a2414" });
    hand(p, 0, 52, CTX.sub ?? "EST. 1947", 36, "#3a2414", { font: F.paper, weight: "700" }); p.g.globalAlpha = 1;
  });
};
const lamp = (p: Pen) => { // foreground lamp post: moves fastest, sells the depth
  shape(p, rect(1760, 140, 1790, 1300), lin(p, 1760, 0, 1790, 0, [[0, "#3a3a44"], [1, "#1e1e26"]]), 5);
  shape(p, [[1720, 140], [1830, 140], [1810, 90], [1740, 90]], "#2a2a32", 5); glow(p, 1775, 150, 160, "#ffe2a0", 0.4);
};
export const STREET: Layer[] = [
  { par: 0.82, draw: sky }, { par: 0.88, draw: far }, { par: 0.95, draw: shop }, { par: 1.0, draw: ground },
  { par: 1.0, cast: "walk" }, { par: 1.02, draw: sign }, { par: 1.22, draw: lamp },
];
