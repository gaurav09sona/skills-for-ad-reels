# Mid-century cartoon: starter files

Write these files into the film folder in the user's project, from this page, before you build a film.

Write `vertical.html` as `index.html` and `film-v.js` as `film.js` (9:16). For 16:9, set the stage to 1920x1080 and lay each shot out wide as `STYLE.md` describes.

They call helper functions that `STYLE.md` describes. Write the ones you need as small plain functions with the same names and arguments.
Scripts under `engine/`, `characters/` or `sets/` are not part of this plugin. The kind `'focus'` marks the main object of a shot.

### `templates/vertical.html`

````html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>mid-century film, vertical 9:16</title>
  <style>
    @font-face { font-family: "Oleo"; font-weight: 400; font-display: block; src: url("fonts/OleoScript-Regular.ttf") format("truetype"); }
    @font-face { font-family: "Oleo"; font-weight: 700; font-display: block; src: url("fonts/OleoScript-Bold.ttf") format("truetype"); }
    @font-face { font-family: "Slab"; font-weight: 400; font-display: block; src: url("fonts/AlfaSlabOne-Regular.ttf") format("truetype"); }
    @font-face { font-family: "Jost"; font-weight: 100 900; font-display: block; src: url("fonts/Jost.ttf") format("truetype"); }
    html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #F3E8D0; }
    #c { display: block; width: 1080px; height: 1920px; }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script>window.__timelines = window.__timelines || {};</script>
  <script>window.FRAME = { w: 1080, h: 1920 };   // engine/runtime.js reads this: the whole frame is 9:16</script>
</head>
<body>
  <!-- data-duration must equal DUR in film-v.js (copy this file to index.html and film-v.js to film.js) -->
  <div id="root" data-composition-id="main" data-start="0" data-duration="34" data-width="1080" data-height="1920">
    <canvas id="c" width="1080" height="1920"></canvas>
    <!-- sound: add an <audio> clip here, see STYLE.md Files -->
  </div>
  <script src="engine/runtime.js"></script>
  <script src="engine/safe.js"></script>   <!-- vertical layout guard: auto label placement (labelY), end card, layout QA (tools/layout-check.mjs) -->
  <script src="engine/toon.js"></script>
  <script src="engine/manual.js"></script>
  <script src="engine/look.js"></script>
  <script src="characters/icons.js"></script>
  <script src="characters/presenter.js"></script>
  <script src="characters/poses.js"></script>   <!-- named poses: idle walk point reach pour sip cheer slump shrug wave -->
  <script src="sets/sets.js"></script>
  <script src="sets/recipes.js"></script>
  <script src="sets/vertical.js"></script>   <!-- 9:16 scene recipes: vRoom, vLand, vHero, vCard (wide framing defaults) -->
  <script src="film.js"></script>
</body>
</html>
````

### `templates/film-v.js`

````js
// =====================================================================
//  templates/film-v.js: a 34 s vertical Short, "Perfect coffee in 4 steps", composed for 1080 x 1920 (Shorts / Reels / TikTok).
//  Copy it to film.js next to vertical.html (as index.html). World = the 1080 x 1920 frame, camera ~ [540, 960, 1.0-1.06].
//  One hero (June, fixed design) carries one through-line: hook (the pot already bubbling) → water → beans → heat too high
//  (the failed try: it boils over) → low and slow (turning point) → pour → the first sip outside (the win) → recap.
//  Framing (owner 11-02 + 12-11, wide not a crop): every wide = vHero at VF.s (~38-41% of the height, feet on the floor line
//  VF.fy, the set around her); 2 medium beats at VF.sMed (~52%), nothing above 60%. Key props are vCard boards / the pot /
//  the mug, >= 240 px, standing on a counter, a table or the floor with a contact shadow.
//  Sets (6): POSTER (sunburst wall) · KITCHEN (blue wall, window, counter) · DEN (rose wall, atom art, lamp, table)
//            STOVE (dusk, lamp light) · CLOCK WALL (avocado, sunburst clock) · NOOK (mustard stripes, window) · PORCH (gold sunrise)
//  A new picture every 2 s (keys(t0, 2.0, [...]) per set), hard cuts, labels via vSay() land above the head (labelY).
//  Run bash tools/render.sh (lint + layout check + render + vcheck); fix every line it prints.
// =====================================================================
const DUR = 34.0;
const CX = 540, CY = 960, FY = VF.fy;

// ---- vertical furniture
// vSay: the one label of a picture. Lands above the tracked hero's head (labelY) inside x 108-918, 84 px (>= 64), complete from its first frame.
function vSay(g, t, t0, t1, str) {
  if (t < t0 || t >= t1) return;
  const f = fit(g, str, `600 {px}px ${FAMS.sans}`, 84, 600, 1, 64);
  const w = Math.min(VSAFE.lx1 - VSAFE.lx0, measure(g, f.lines[0], f.font) + 150), h = 130, cx = (VSAFE.lx0 + VSAFE.lx1) / 2, cy = labelY(h), x = cx - w / 2, y = cy - h / 2;
  shape(g, rrect(x, y, w, h, 14), { fill: PAL.paper, line: 5, seed: 901, grain: 0.15, breaks: 0.05, off: [8, 8] });
  star(g, x + 40, cy, 16, { n: 8, inner: 0.4, fill: LOOK.accent, off: [0, 0], rot: t * 0.8 });
  star(g, x + w - 40, cy, 16, { n: 8, inner: 0.4, fill: LOOK.accent, off: [0, 0], rot: -t * 0.8 });
  text(g, f.lines[0], cx, cy + f.px * 0.34, { font: f.font, fill: PAL.ink, align: 'center' });
  LAYOUT.push({ kind: 'label', name: str, x0: x, y0: y, x1: x + w, y1: y + h });
}
// one eased camera move per 2 s picture: from [x0, y0, z0] to [x1, y1, z1]
const mv = (t0, a, b) => (t) => { const k = eio(seg(t, t0, t0 + 2)); return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; };
const push = (t0, x = CX, y = CY) => mv(t0, [x, y + 10, 1.0], [x + 10, y - 10, 1.055]);
const pull = (t0, x = CX, y = CY) => mv(t0, [x - 10, y - 10, 1.055], [x, y + 10, 1.0]);
const pan = (t0, x0, x1, y = CY, z = 1.02) => mv(t0, [x0, y, z], [x1, y, z + 0.02]);
const camKeys = (t0, list) => (t) => keys(t0, 2.0, list)(t);
const JUNE = OUTFITS.june;
// the percolator held in June's front hand, spout toward the dir she faces, tipped by k (0..1); returns the spout point
function heldPot(g, pose, k) {
  const J = armJoints(pose, 'F'), [hx, hy] = toScreen(pose, J.ha), d = pose.dir ?? 1, s = 0.62 * (pose.s ?? 1);
  g.save(); g.translate(hx, hy + 20 * s); g.scale(-d, 1); drawPercolator(g, 0, 140 * s, s, -0.9 * k); g.restore();
  const a = -0.9 * k, px = -130 * s, py = -200 * s + 140 * s;   // spout in pot space, rotated about the pot foot
  return [hx - d * (Math.cos(a) * px - Math.sin(a) * (py - 140 * s)), hy + 20 * s + 140 * s + Math.sin(a) * px + Math.cos(a) * (py - 140 * s)];
}
function bigNumber(g, x, y, str, px = 200, fill = PAL.coral) { text(g, str, x, y + px * 0.36, { font: `${px}px ${FAMS.slab}`, fill, plate: PAL.ink, off: [6, 6], align: 'center' }); }

// ---- 0-2 HOOK, POSTER: the pot already bubbling over its lid, June points at it, the title in the band above her head
shot(0, 2, (g) => {
  const u = TT, S = vRoom(g, { high: false, paper: 'burst', burst: [760, 1150], wall: PAL.paper, window: null, rug: PAL.rose, counter: { x: 560, w: 440, col: PAL.coral, colD: PAL.coralD },
    wallProps: [['shelfW', 790, 840, 1]], light: { kind: 'lamp', x: 900, y: 700, s: 1.2 } });
  drawPercolator(g, 790, S.top, 1.1, Math.sin(TT * 9) * 0.04, { light: 1, lid: 0.5 + 0.5 * Math.abs(Math.sin(TT * 7)), key: true });
  vSteam(g, 790, S.top - 360, 320, TT, 1);
  vHero(g, S.L, { x: 300, outfit: JUNE, face: 'wow', ...act('point', u + 0.45), blink: blinkAt(TT, [1.4]) });
  vFinish(g, { near: 'plant' });
  title(g, TT, -0.8, 'Perfect coffee', 'IN 4 STEPS', null, 540, 420);
}, 'hook', push(0));

// ---- 2-6 KITCHEN: step 1 water (the water board on the counter) · the fill gauge from the other side
const KITCHEN = (g, flip) => vRoom(g, { wall: '#CFE0E6', paper: 'dots', window: flip ? { x: 150, y: 520, w: 320, h: 360 } : { x: 600, y: 520, w: 320, h: 360 },
  wallProps: flip ? [['clock', 860, 640, 1]] : [['clock', 220, 600, 1]], rug: PAL.mustard, counter: flip ? { x: 60, w: 520 } : { x: 520, w: 520 },
  light: { kind: 'window', x: flip ? 300 : 760, y: 700 } });
shot(2, 6, (g) => keys(2, 2.0, [
  () => { const u = TT - 2, S = KITCHEN(g, false);
    vCard(g, 790, S.top, 340, 320, (x, y, m) => { icon(g, 'water', x, y, m * 0.8, { main: PAL.blue, dark: PAL.blueD }); }, { name: 'water' });
    vHero(g, S.L, { x: 300, outfit: JUNE, face: 'focus', ...act('point', u), blink: blinkAt(TT, [3.3]) }); vFinish(g, { near: 'plant' }); },
  () => { const u = TT - 4, S = KITCHEN(g, true), lvl = ss(seg(u, 0.1, 1.5));
    vCard(g, 310, S.top, 340, 340, (x, y) => {
      shape(g, rrect(x - 70, y - 130, 140, 260, 20), { fill: PAL.white, line: 6, seed: 300, grain: 0 });
      shape(g, rect(x - 64, y + 124 - 240 * lvl * 0.85, 128, 240 * lvl * 0.85), { fill: PAL.blue, line: 0, off: [0, 0], grain: 0.1 });
      ink(g, [[x - 110, y - 80], [x + 110, y - 80]], 10, { seed: 301, color: PAL.coral, taper: false });
      text(g, 'MAX', x + 120, y - 96, { font: `56px ${FAMS.slab}`, fill: PAL.coral, align: 'left' });
    }, { name: 'gauge' });
    vHero(g, S.L, { x: 790, dir: -1, outfit: JUNE, face: lvl > 0.8 ? 'happy' : 'focus', ...act('reach', u) }); vFinish(g, { near: 'plant' }); },
])(), 'kitchen', camKeys(2, [push(2), pan(4, 600, 520)]));

// ---- 6-10 DEN: step 2 beans (the beans board on the table) · medium beat: "2 spoons a cup", the count rolls 1 → 2
const DEN = (g, o = {}) => vRoom(g, { wall: PAL.rose, paper: 'atoms', window: null, wallProps: [['atom', 760, 700, 1.1], ['frame', 250, 640, 1.1]], rug: PAL.mustard,
  props: [['lamp', 120, 1.3], ['table', 790, 1.6]], light: { kind: 'lamp', x: 120, y: FY - 560, s: 1.1, hang: false }, ...o });
shot(6, 10, (g) => keys(6, 2.0, [
  () => { const u = TT - 6, S = DEN(g);
    vCard(g, 790, FY - 176, 340, 320, (x, y, m) => icon(g, 'beans', x, y, m * 0.82, { main: PAL.brown, light: PAL.brownL, dark: PAL.ink }), { name: 'beans' });
    vHero(g, S.L, { x: 380, outfit: JUNE, face: 'focus', ...act('reach', u), blink: blinkAt(TT, [7.4]) }); vFinish(g, { near: 'grass' }); },
  () => { const u = TT - 8, S = DEN(g, { props: [['lamp', 120, 1.3]] }), n = u < 0.9 ? '1' : '2';
    vCard(g, 800, FY + 60, 340, 380, (x, y) => { bigNumber(g, x, y - 40, n, 220, PAL.coral); text(g, 'SPOONS', x, y + 140, { font: `60px ${FAMS.slab}`, fill: PAL.ink, align: 'center' }); }, { name: 'count', legs: 120 });
    vHero(g, S.L, { x: 360, y: FY + 120, s: VF.sMed, outfit: JUNE, face: u < 0.9 ? 'focus' : 'happy', ...act('point', u) }); vFinish(g, { near: false }); },
])(), 'den', camKeys(6, [push(6), mv(8, [CX, CY, 1.0], [CX, CY + 20, 1.035])]));

// ---- 10-14 STOVE (dusk, one lamp): step 3 heat · the failed try: too hot, it boils over, the lid flies
const STOVE = (g, mood) => vRoom(g, { mood, wall: mood === 'hearth' ? '#B4633F' : '#D9A08A', paper: 'stripes', window: { x: 140, y: 500, w: 300, h: 340 }, wallProps: [['shelfW', 800, 760, 1]],
  rug: false, counter: { x: 520, w: 520, col: PAL.chromeD, colD: PAL.inkSoft, top: PAL.chrome }, light: { kind: 'lamp', x: 820, y: 560, s: 1.3 } });
shot(10, 14, (g) => keys(10, 2.0, [
  () => { const u = TT - 10, S = STOVE(g, 'dusk'), on = u > 0.6;
    fire(g, 790, S.top + 4, 0.55, TT, on ? 1 : 0.3);
    drawPercolator(g, 790, S.top - 6, 1.1, 0, { light: on ? 1 : 0, dial: on ? 0.9 : -0.8, key: true });
    vHero(g, S.L, { x: 320, outfit: JUNE, face: 'focus', ...act('reach', u) }); vFinish(g, { near: false, air: 'embers', airAt: { x: 790, y: S.top } }); },
  () => { const u = TT - 12, S = STOVE(g, 'hearth'), sh = Math.sin(TT * 40) * 0.05;
    fire(g, 740, S.top + 4, 0.7, TT, 1);
    drawPercolator(g, 740, S.top - 6, 1.1, sh, { light: 1, dial: 0.9, lid: 0, key: true });
    const lf = eo(seg(u, 0.1, 1.2)), lx = lerp(740, 600, lf), ly = S.top - 300 - Math.sin(lf * Math.PI * 0.8) * 380;   // the lid's arc ends well inside
    g.save(); g.translate(lx, ly); g.rotate(lf * 3); shape(g, spline([[-80, 0], [-50, -24], [50, -24], [80, 0]], true, 5), { fill: PAL.chrome, line: 5, seed: 244, grain: 0.1 }); g.restore();
    for (let i = 0; i < 5; i++) { const k = ss(seg(u, 0.05 + i * 0.1, 0.8 + i * 0.1)); shape(g, kidney(740 + (i - 2) * 70, S.top - 380 - i * 40 - k * 90, 60 + k * 50), { fill: PAL.white, line: 4, seed: 310 + i, grain: 0.1, alpha: 0.95 }); }
    vHero(g, S.L, { x: 300, outfit: JUNE, ...act('shrug', u) }); vFinish(g, { near: false }); },
])(), 'stove', camKeys(10, [push(10), pull(12)]));

// ---- 14-20 CLOCK WALL: the turning point "low and slow" · 5 minutes roll on the timer board · medium beat: it smells right
const CLOCKW = (g, o = {}) => vRoom(g, { wall: PAL.avocadoL, paper: 'dots', window: null, rug: PAL.coral, light: { kind: 'lamp', x: 900, y: 640 }, ...o });
shot(14, 20, (g) => keys(14, 2.0, [
  () => { const u = TT - 14, S = CLOCKW(g, { props: [['plant', 930, 1.5]] });
    wallClock(g, TT * 6, 720, 1060, 150); track('focus', 495, 835, 945, 1285, 'clock');
    vHero(g, S.L, { x: 280, outfit: JUNE, face: 'focus', ...act('pointUp', u), blink: blinkAt(TT, [15.5]) }); vFinish(g, { near: 'grass' }); },
  () => { const u = TT - 16, S = CLOCKW(g, { props: [['table', 290, 1.7]], wallProps: [['clock', 820, 640, 1.3]] }), m = Math.min(5, 1 + Math.floor(u * 2.4));
    fire(g, 200, FY - 190, 0.3, TT, 0.4);
    drawPercolator(g, 200, FY - 187, 0.75, 0, { light: 1, dial: 0 });
    vSteam(g, 200, FY - 430, 150, TT, 0.7, 3);
    vCard(g, 410, FY - 187, 250, 270, (x, y) => { bigNumber(g, x, y - 30, String(m), 170, PAL.teal); text(g, 'MIN', x, y + 100, { font: `54px ${FAMS.slab}`, fill: PAL.ink, align: 'center' }); }, { name: 'timer' });
    vHero(g, S.L, { x: 800, dir: -1, outfit: JUNE, face: 'neutral', ...act('point', u) }); vFinish(g, { near: 'plant' }); },
  () => { const u = TT - 18, S = CLOCKW(g, { props: [['table', 820, 1.7]], wallProps: [['clock', 260, 600, 1.2]] });
    drawPercolator(g, 820, FY - 187, 1.0, 0, { light: 1, dial: 0, key: true });
    vSteam(g, 790, FY - 520, 260, TT, 1, 4);
    vHero(g, S.L, { x: 380, y: FY + 120, s: VF.sMed, outfit: JUNE, face: u > 0.5 ? 'happy' : 'neutral', look: [3, -2] }); vFinish(g, { near: false }); },
])(), 'clock', camKeys(14, [push(14), pan(16, 520, 580), mv(18, [CX, CY + 10, 1.0], [CX + 10, CY, 1.03])]));

// ---- 20-24 NOOK: step 4 pour slowly into the mug · the full mug steams on the table
const NOOK = (g) => vRoom(g, { wall: PAL.mustardL, paper: 'stripes', window: { x: 560, y: 520, w: 360, h: 380 }, rug: PAL.teal, props: [['table', 700, 1.7], ['chair', 950, 1.3]],
  light: { kind: 'window', x: 740, y: 700 } });
shot(20, 24, (g) => keys(20, 2.0, [
  () => { const u = TT - 20, S = NOOK(g), k = ss(seg(u, 0.1, 0.6)), fill = ss(seg(u, 0.5, 1.9));
    const pose = { x: 350, y: FY, s: VF.s, dir: 1, outfit: JUNE, face: 'focus', armF: { a1: lerp(0.9, 0.05, k), a2: lerp(0.3, -0.35, k) }, handF: 'grip', look: [3, 2] };
    vHero(g, S.L, pose);
    const sp = heldPot(g, pose, k), mx = 700, my = FY - 187;
    drawMug(g, mx, my, 2.0, fill > 0.6 ? 1 : 0); track('focus', mx - 140, my - 240, mx + 230, my, 'mug');
    if (k > 0.8) ink(g, [[sp[0], sp[1]], [mx - 10, my - 230]], 12, { seed: 320, color: PAL.brown, taper: false });
    vFinish(g, { near: false }); },
  () => { const u = TT - 22, S = NOOK(g);
    drawMug(g, 700, FY - 187, 2.2, 1); track('focus', 546, FY - 187 - 264, 953, FY - 187, 'mug');
    vSteam(g, 700, FY - 470, 220, TT, 1, 3);
    vHero(g, S.L, { x: 300, outfit: JUNE, face: 'wink', ...act('wave', u) }); vFinish(g, { near: 'plant' }); },
])(), 'nook', camKeys(20, [push(20), mv(22, [CX + 20, CY + 30, 1.04], [CX, CY + 10, 1.0])]));

// ---- 24-30 PORCH (gold sunrise): the first sip outside · "Perfect." · the win with the check board
const PORCH = (g, o = {}) => vLand(g, { mood: 'gold', far: 'hills', sun: [800, 760], light: { kind: 'sun', x: 800, y: 760 }, props: [['fence', 860, 1.2], ['tree', 140, 1.6]], ...o });
shot(24, 30, (g) => keys(24, 2.0, [
  () => { const u = TT - 24, S = PORCH(g, { path: 520 });
    vHero(g, S.L, { x: lerp(300, 460, u / 2), outfit: JUNE, ...act('walk', u), armF: { a1: 1.0, a2: -0.9 }, handF: 'grip', prop: { kind: 'mug', hand: 'F', s: 0.5, steam: 1 } }); vFinish(g, { near: 'grass', air: 'leaves' }); },
  () => { const u = TT - 26, S = PORCH(g, { far: 'peaks', sun: [260, 720], light: { kind: 'sun', x: 260, y: 720 }, props: [['bench', 640, 1.8], ['mailbox', 950, 1.3]] });
    vHero(g, S.L, { x: 640, dir: -1, outfit: JUNE, ...act('sip', u) }); vFinish(g, { near: 'grass', air: 'leaves' }); },
  () => { const u = TT - 28, S = PORCH(g, { props: [['tree', 140, 1.6], ['house', 870, 1.2, FY - 120]] });
    vCard(g, 790, FY, 320, 300, (x, y, m) => icon(g, 'check', x, y, m * 0.8, { main: PAL.teal, dark: PAL.tealD }), { name: 'check', legs: 150 });
    vHero(g, S.L, { x: 340, outfit: JUNE, ...act('cheer', u), prop: { kind: 'mug', hand: 'F', s: 0.45, steam: 1 } }); vFinish(g, { near: 'grass', air: 'leaves' }); },
])(), 'porch', camKeys(24, [pan(24, 500, 580), push(26), pull(28)]));

// ---- 30-34 RECAP: back on the sunburst, the four steps on the shelf boards, the end card from 32 s over the running shot
shot(30, DUR, (g) => {
  const u = TT - 30, S = vRoom(g, { paper: 'burst', burst: [540, 1000], wall: PAL.paper, window: null, rug: PAL.pink, light: { kind: 'lamp', x: 870, y: 560 } });
  vCard(g, 255, FY, 280, 300, (x, y, m) => drawPercolator(g, x, y + 120, 0.75, 0, { light: 1 }), { name: 'pot', legs: 160 });
  vCard(g, 825, FY, 280, 300, (x, y, m) => drawMug(g, x - 20, y + 90, 1.3, 1), { name: 'cup', legs: 160 });
  vHero(g, S.L, { x: 540, view: 'front', outfit: JUNE, ...act('cheer', u) });
  vFinish(g, { near: false, air: 'dust' });
}, 'recap', mv(30, [CX, CY, 1.0], [CX, CY - 20, 1.05]));

overlay((g, t) => {
  vSay(g, t, 2.0, 4.0, '1 · Cold water');
  vSay(g, t, 4.0, 6.0, 'Fill to the line');
  vSay(g, t, 6.0, 8.0, '2 · Add beans');
  vSay(g, t, 8.0, 10.0, '2 spoons a cup');
  vSay(g, t, 10.0, 12.0, '3 · Heat it');
  vSay(g, t, 12.0, 14.0, 'Too hot = bitter!');
  vSay(g, t, 14.0, 16.0, 'Low and slow');
  vSay(g, t, 16.0, 18.0, 'Wait 5 minutes');
  vSay(g, t, 18.0, 20.0, 'Smells right');
  vSay(g, t, 20.0, 22.0, '4 · Pour slowly');
  vSay(g, t, 22.0, 24.0, 'Full and fresh');
  vSay(g, t, 24.0, 26.0, 'First sip outside');
  vSay(g, t, 26.0, 28.0, 'Perfect.');
  vSay(g, t, 28.0, 30.0, '4 steps. Done!');
  vSay(g, t, 30.0, 32.0, 'Your perfect cup');
});
endCard(DUR - 2, DUR, ['Made by Claude Code', 'No video model']);

mountFilm(DUR);
````
