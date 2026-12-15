// DEMO SET 1: a 1940s office, drawn entirely in code. Layers (back -> front) give the camera real parallax, and a
// seated character sits BETWEEN the chair and the desk (desk drawn in front: nothing is masked or cut off).
import type { Pen } from "../engine/pen";
import type { Layer } from "../engine/types";
import { shape, rect, rrect, lin, rad, box, soft, beam, glow, patch, dust, cel, smoothC, sweep, ell, HINK, lerpC, light, dark, rgba, hh, P2, Ctx } from "../engine/kit";

const FLOOR = 720, WOOD = "#5b3a28", WOOD_D = "#3e271c", PANEL = "#6b4630";
const C: Ctx = { light: -0.6, rim: 0.5, key: "#ffd9a0" };

const wall = (p: Pen, f: number) => {
  const g = p.g;
  // wall: dark wood, warmer toward the window (right)
  shape(p, rect(-300, -200, 2220, FLOOR), lin(p, -300, 0, 2220, 0, [[0, "#3a2620"], [0.55, "#5a3a2a"], [1, "#7a5038"]]), 0);
  // crown moulding + panels
  box(p, -300, -40, 2220, 10, "#4a2f22", 6);
  for (let x = -260; x < 2200; x += 250) {
    if (x > 1360 && x < 1880) continue; // the window bay
    shape(p, rrect(x + 22, 50, x + 228, 400, 6), lin(p, x, 50, x + 230, 400, [[0, light(PANEL, 0.06)], [1, dark(PANEL, 0.25)]]), 5);
    shape(p, rrect(x + 40, 68, x + 210, 382, 4), null, 3, rgba("#1e130e", 0.6));
    shape(p, rrect(x + 22, 440, x + 228, 660, 6), lin(p, x, 440, x + 230, 660, [[0, light(PANEL, 0.04)], [1, dark(PANEL, 0.3)]]), 5);
    for (let k = 0; k < 4; k++) sweep(p, [[x + 60 + k * 40, 90 + hh(x, k) * 40], [x + 64 + k * 40, 360]], 2, 1, rgba("#2a1810", 0.35)); // grain
  }
  box(p, -300, 410, 2220, 432, "#4a2f22", 5); // chair rail
  box(p, -300, 670, 2220, FLOOR, "#2e1d16", 6); // skirting
  // the window bay (right): frame, bright sky, half-down venetian blinds
  const wx0 = 1420, wx1 = 1840, wy0 = 70, wy1 = 640;
  box(p, wx0 - 26, wy0 - 26, wx1 + 26, wy1 + 30, "#e8dcc4", 7, 0.3);
  shape(p, rect(wx0, wy0, wx1, wy1), lin(p, 0, wy0, 0, wy1, [[0, "#cfe6f6"], [0.7, "#fff4dc"], [1, "#ffe7b8"]]), 5);
  for (let k = 0; k < 4; k++) box(p, wx0 + 6, wy0 + 40 + k * 9, wx1 - 6, wy0 + 44 + k * 9, "#efe6d2", 0, 0.15);
  for (let k = 0; k < 18; k++) shape(p, rect(wx0, wy0 + 60 + k * 15, wx1, wy0 + 69 + k * 15), lin(p, 0, 0, 0, 1, [[0, "#f4ead6"], [1, "#d9c9a8"]]), 1.5, rgba(HINK, 0.5));
  sweep(p, [[wx0 + 120, wy0], [wx0 + 120, wy0 + 340]], 3, 3, "#8a7a62"); sweep(p, [[wx1 - 120, wy0], [wx1 - 120, wy0 + 340]], 3, 3, "#8a7a62");
  box(p, wx0 - 10, (wy0 + wy1) / 2 + 60, wx1 + 10, (wy0 + wy1) / 2 + 74, "#e8dcc4", 5);
  box(p, (wx0 + wx1) / 2 - 6, (wy0 + wy1) / 2 + 70, (wx0 + wx1) / 2 + 6, wy1, "#e8dcc4", 4);
  box(p, wx0 - 40, wy1 + 20, wx1 + 40, wy1 + 46, "#e8dcc4", 6); // sill
  // big map of the North Atlantic, pinned
  const mx0 = 560, mx1 = 1240, my0 = 95, my1 = 470;
  soft(p, rect(mx0 + 12, my0 + 16, mx1 + 16, my1 + 22), 0.45);
  shape(p, rect(mx0, my0, mx1, my1), lin(p, mx0, my0, mx1, my1, [[0, "#efe2c2"], [1, "#d9c49a"]]), 6);
  shape(p, rect(mx0 + 22, my0 + 22, mx1 - 22, my1 - 22), "#a9c9d4", 3);
  const land = (pts: P2[]) => shape(p, smoothC(pts, 4), "#e3d2a6", 3, "#6a5236");
  land([[mx0 + 22, my0 + 40], [mx0 + 150, my0 + 30], [mx0 + 190, my0 + 110], [mx0 + 160, my0 + 190], [mx0 + 215, my0 + 250], [mx0 + 170, my1 - 60], [mx0 + 90, my1 - 30], [mx0 + 22, my1 - 22]]);
  land([[mx1 - 22, my0 + 22], [mx1 - 210, my0 + 40], [mx1 - 250, my0 + 110], [mx1 - 205, my0 + 160], [mx1 - 240, my0 + 230], [mx1 - 190, my1 - 70], [mx1 - 120, my1 - 22], [mx1 - 22, my1 - 22]]);
  land([[mx0 + 380, my0 + 40], [mx0 + 440, my0 + 34], [mx0 + 452, my0 + 62], [mx0 + 392, my0 + 70]]);
  const g2 = p.g; g2.setLineDash([12, 10]); sweep(p, [[mx0 + 200, my0 + 200], [mx0 + 330, my0 + 150], [mx0 + 470, my0 + 150], [mx1 - 245, my0 + 200]], 4, 4, "#2a3a5a"); g2.setLineDash([]);
  for (let i = 0; i < 7; i++) { const x = mx0 + 290 + hh(i, 4) * 220, y = my0 + 120 + hh(i, 5) * 120; sweep(p, [[x - 10, y - 10], [x + 10, y + 10]], 5, 5, "#b81c18"); sweep(p, [[x + 10, y - 10], [x - 10, y + 10]], 5, 5, "#b81c18"); }
  for (const [x, y] of [[mx0 + 14, my0 + 14], [mx1 - 14, my0 + 14], [mx0 + 14, my1 - 14], [mx1 - 14, my1 - 14]] as P2[]) shape(p, ell(x, y, 7, 7, 12), "#c0302a", 2);
  void g2;
  // floor: planks in perspective toward a vanishing point, warm toward the window
  shape(p, rect(-300, FLOOR, 2220, 1300), lin(p, 0, FLOOR, 0, 1300, [[0, "#4a2e20"], [1, "#6a442c"]]), 0);
  const vx = 960, vy = 300;
  for (let x = -1400; x < 3400; x += 150) { const t = (FLOOR - vy) / (1300 - vy); sweep(p, [[vx + (x - vx) * t, FLOOR], [x, 1300]], 3, 4, rgba("#22150e", 0.6)); }
  for (const y of [790, 880, 990, 1120]) sweep(p, [[-300, y], [2220, y]], 2, 2, rgba("#22150e", 0.35));
  soft(p, rect(-300, FLOOR - 6, 2220, FLOOR + 40), 0.5); // AO where wall meets floor
  // flag on its pole (left), filing cabinet (far left)
  sweep(p, [[400, 140], [400, 712]], 10, 10, "#c9a46a"); shape(p, ell(400, 132, 12, 12, 12), "#e8c45a", 4); shape(p, ell(400, 716, 46, 12, 20), "#3a3a40", 5);
  const wv = (x: number, k: number) => 10 * Math.sin(x / 40 + f * 0.08 + k);
  const fl: P2[] = []; for (let x = 0; x <= 200; x += 20) fl.push([400 + x, 160 + wv(x, 0) * (x / 200)]); for (let x = 200; x >= 0; x -= 20) fl.push([400 + x, 300 + wv(x, 1) * (x / 200)]);
  p.clip(fl, () => { for (let i = 0; i < 13; i++) { const y = 160 + i * 140 / 13; shape(p, rect(380, y, 620, y + 140 / 13), i % 2 ? "#f4efe4" : "#b82a2c", 0); } shape(p, rect(380, 140, 490, 236), "#2a3a6a", 0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) shape(p, ell(412 + j * 20, 168 + i * 18, 3, 3, 8), "#f4efe4", 0); });
  shape(p, fl, null, 5); soft(p, fl.map(([x, y]) => [x + 40, y + 20] as P2), 0.25);
  box(p, 60, 360, 300, 712, "#6a7068", 7, 0.35);
  for (let k = 0; k < 4; k++) { box(p, 80, 378 + k * 82, 280, 448 + k * 82, "#7a8078", 5, 0.3); box(p, 155, 404 + k * 82, 205, 418 + k * 82, "#c9b88a", 3, 0.2); }
  soft(p, rect(60, 700, 330, 740), 0.5);
};
/** high-backed leather chair behind the desk */
const chair = (p: Pen) => {
  const cx = 960;
  shape(p, smoothC([[cx - 150, 640], [cx - 160, 360], [cx - 120, 290], [cx, 272], [cx + 120, 290], [cx + 160, 360], [cx + 150, 640]], 5), lin(p, cx - 160, 0, cx + 160, 0, [[0, "#6a2e22"], [0.5, "#8a3e2c"], [1, "#4a2018"]]), 7);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) shape(p, ell(cx - 80 + i * 80, 330 + j * 70, 5, 5, 8), "#3a1a14", 0);
  sweep(p, [[cx - 120, 300], [cx - 126, 600]], 4, 3, rgba("#ffd0a0", 0.25));
};
/** the desk (in front of the seated General) with lamp, phone, papers */
const desk = (p: Pen, f: number) => {
  const x0 = 600, x1 = 1320, top = 590;
  soft(p, rect(x0 - 30, 870, x1 + 120, 950), 0.6);                         // shadow on the floor
  shape(p, rect(x0, top + 36, x1, 880), lin(p, x0, 0, x1, 0, [[0, "#3e2416"], [0.6, "#5a3420"], [1, "#4a2a1a"]]), 7);
  for (const [a, b] of [[x0 + 30, x0 + 240], [x0 + 260, x1 - 260], [x1 - 240, x1 - 30]] as P2[]) { shape(p, rrect(a, top + 70, b, 850, 5), lin(p, a, top + 70, b, 850, [[0, "#6a3e26"], [1, "#3a2216"]]), 4);
    sweep(p, [[a + 10, top + 80], [b - 10, top + 80]], 3, 3, rgba("#ffd9a0", 0.35)); }
  shape(p, [[x0 - 30, top], [x1 + 30, top], [x1 + 40, top + 40], [x0 - 40, top + 40]], lin(p, 0, top, 0, top + 40, [[0, "#8a5a38"], [1, "#5a3420"]]), 7);
  // papers, phone, nameplate, lamp
  shape(p, [[x0 + 200, top + 6], [x0 + 330, top + 2], [x0 + 336, top + 26], [x0 + 192, top + 30]], "#efe8d6", 4);
  shape(p, rrect(x0 + 40, top - 40, x0 + 130, top + 4, 12), "#1e1a1c", 5); shape(p, rrect(x0 + 28, top - 58, x0 + 142, top - 38, 9), "#2a2628", 5);
  shape(p, [[x0 + 470, top - 6], [x0 + 600, top - 6], [x0 + 606, top + 12], [x0 + 464, top + 12]], lin(p, 0, top - 30, 0, top, [[0, "#c9a46a"], [1, "#8a6a3a"]]), 4);
  const lx = x1 - 110;
  shape(p, ell(lx, top - 4, 60, 12, 20), "#b8944a", 5); sweep(p, [[lx, top - 6], [lx, top - 120], [lx - 10, top - 150]], 9, 7, "#b8944a");
  shape(p, [[lx - 110, top - 140], [lx + 70, top - 140], [lx + 50, top - 196], [lx - 90, top - 196]], lin(p, 0, top - 196, 0, top - 140, [[0, "#3f9a52"], [1, "#1e5a2c"]]), 6);
  const fl = 0.92 + 0.08 * Math.sin(f * 0.37) * Math.sin(f * 0.13);
  glow(p, lx - 20, top - 120, 260, "#ffd890", 0.55 * fl); patch(p, ell(lx - 20, top + 6, 160, 26, 24), "#ffdca0", 0.45 * fl);
};
/** window light: beams across the room and lit patches on floor, desk and wall; dust in the beams */
const lightFx = (p: Pen, f: number) => {
  const s = 0.9 + 0.1 * Math.sin(f * 0.05);
  beam(p, [1560, 120], [1060, 1080], 70, 210, "#ffe2b0", 0.32 * s);
  beam(p, [1740, 140], [1340, 1100], 60, 190, "#ffe2b0", 0.26 * s);
  patch(p, [[880, 960], [1260, 960], [1420, 1180], [960, 1180]], "#ffd9a0", 0.22 * s);
  patch(p, [[1180, 780], [1460, 780], [1560, 900], [1250, 900]], "#ffd9a0", 0.2 * s);
  dust(p, f, 1000, 150, 1700, 1000, 60);
};
export const OFFICE: Layer[] = [
  { par: 0.9, draw: wall },
  { par: 0.96, draw: (p) => chair(p) },
  { par: 0.97, cast: "behind" },
  { par: 1.0, draw: desk },
  { par: 1.04, cast: "front" },
  { par: 1.08, draw: lightFx },
];
void cel; void rad; void lerpC; void C;
