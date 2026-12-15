# Chat text story: starter files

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
  <title>chat text story (9:16)</title>
  <!-- templates/index.html: 35 s chat Short, 1080x1920 (templates/film-v.js as film.js). The 16:9 version is templates/index.html + templates/film.js. -->
  <link rel="stylesheet" href="fonts/fonts.css">
  <style>
    html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0B0D18; }
    #c { display: block; width: 1080px; height: 1920px; }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script>window.__timelines = window.__timelines || {};</script>
</head>
<body>
  <!-- data-duration must equal DUR in film.js -->
  <div id="root" data-composition-id="main" data-start="0" data-duration="35" data-width="1080" data-height="1920">
    <canvas id="c" width="1080" height="1920"></canvas>
    <!-- sound: add an <audio> clip here, see RENDER.md -->
  </div>
  <script src="engine/runtime.js"></script>
  <script src="engine/safe.js"></script>   <!-- vertical layout guard: hero/labels/framing QA (tools/layout-check.mjs), end card -->
  <script src="engine/look.js"></script>
  <script src="sets/props.js"></script>
  <script src="sets/scenes.js"></script>
  <script src="engine/chat.js"></script>
  <script src="film.js"></script>
</body>
</html>
````

### `templates/film-v.js`

````js
// film-v.js: the 9:16 demo Short (35 s, 1080x1920): "The tap" (actions speak louder than words), a chat told over four days.
// Copy with templates/vertical.html as index.html + film.js. The engine does layout, motion, the set, the light and the card.
// Phone-first layouts (engine/safe.js checks every frame): the phone is the hero, whole, 30-60% of the frame height.
//   T  chat on top (y 270-970), the phone standing below it (bottom at y 1650)
//   B  a 72 px headline caption in the band y 270-500, the phone under it, the chat below (y 1190-1750)
//   N  close beat on the phone alone (<= 60% of the height), caption above; at most one or two per film
// A new picture at least every 2 s: every shot changes place, layout, side or grade. 5 places: kitchen, sofa, desk, bedside, hall.
const DUR = 35;
// the phone stands at x = phoneX (world), its bottom at y 202; cam(...) puts its bottom at screen (sx, by) at zoom z
const SLOT = { desk: -300, bedside: -150, kitchen: -300, hall: -260, sofa: -260 };
const LAY = { T: { by: 1650, z: 1.32 }, B: { by: 1130, z: 1.3 }, N: { by: 1560, z: 2.3 } };
const pc = (px, sx, by, z) => [px - (sx - 540) / z, 202 - (by - 960) / z, z];
function shot(t0, t1, scene, L, sx, o = {}) {
  const set = o.set || {}, px = (set.flip ? -1 : 1) * SLOT[scene], l = LAY[L], z = o.z || l.z, dz = o.dz ?? 0.07, dx = o.dx ?? 24;
  return { t0, t1, scene, set, grade: o.grade || 'night', to: o.to, phoneX: px, float: L === 'T' ? 't' : L === 'B' ? 'b' : 'none',
    cam: [[t0, pc(px, sx, l.by, z)], [t1, pc(px, sx + dx, l.by, z + dz)]], caption: o.cap ? { text: o.cap } : undefined };
}
// code-drawn story photos (local box 0,0,w,h; t = film time)
const tap = (c, w, h, shine) => {
  c.fillStyle = shine ? '#d8dee8' : '#8a929e'; c.fillRect(w * 0.18, h * 0.16, w * 0.12, h * 0.3); c.beginPath(); c.roundRect(w * 0.18, h * 0.16, w * 0.5, h * 0.1, h * 0.05); c.fill();
  c.fillRect(w * 0.58, h * 0.16, w * 0.1, h * 0.2); c.fillStyle = shine ? '#f4f7ff' : '#b8bec8'; c.fillRect(w * 0.2, h * 0.18, w * 0.46, h * 0.025);
};
const PHOTOS = {
  drip: (c, w, h, t) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#3a4a5a'); g.addColorStop(1, '#1c2430'); c.fillStyle = g; c.fillRect(-w, -h, w * 3, h * 3);
    c.strokeStyle = 'rgba(255,255,255,0.08)'; c.lineWidth = 3; for (let x = 0; x < w; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
    c.fillStyle = '#c9d2dc'; c.beginPath(); c.ellipse(w * 0.5, h * 0.92, w * 0.42, h * 0.12, 0, 0, TAU); c.fill(); tap(c, w, h, false);
    for (let i = 0; i < 3; i++) { const u = ((t * 1.3 + i / 3) % 1), y = h * 0.36 + u * h * 0.5; c.fillStyle = '#7fc8ff'; c.beginPath(); c.ellipse(w * 0.63, y, 9 + 4 * u, 14 + 6 * u, 0, 0, TAU); c.fill(); }
    const r = (t * 1.3) % 1; c.strokeStyle = `rgba(127,200,255,${1 - r})`; c.lineWidth = 4; c.beginPath(); c.ellipse(w * 0.63, h * 0.88, 20 + r * 90, 6 + r * 22, 0, 0, TAU); c.stroke(); },
  bucket: (c, w, h, t) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#2e3a4a'); g.addColorStop(1, '#141a24'); c.fillStyle = g; c.fillRect(-w, -h, w * 3, h * 3);
    c.fillStyle = '#5a6678'; c.fillRect(0, h * 0.08, w, h * 0.06); tap(c, w, h * 0.6, false);
    c.fillStyle = '#ff7a59'; c.beginPath(); c.moveTo(w * 0.36, h * 0.42); c.lineTo(w * 0.76, h * 0.42); c.lineTo(w * 0.7, h * 0.94); c.lineTo(w * 0.42, h * 0.94); c.closePath(); c.fill();
    c.fillStyle = '#7fc8ff'; c.beginPath(); c.ellipse(w * 0.56, h * 0.43, w * 0.2, h * 0.04 + Math.sin(t * 6) * 3, 0, 0, TAU); c.fill();
    c.fillStyle = 'rgba(127,200,255,0.55)'; c.beginPath(); c.ellipse(w * 0.56, h * 0.95, w * 0.44 + Math.sin(t * 2) * 8, h * 0.05, 0, 0, TAU); c.fill();
    for (let i = 0; i < 4; i++) { const u = (t * 1.6 + i / 4) % 1; c.fillStyle = '#7fc8ff'; c.beginPath(); c.arc(w * (i % 2 ? 0.37 : 0.75) + (i % 2 ? -1 : 1) * u * 30, h * 0.44 + u * h * 0.48, 8, 0, TAU); c.fill(); } },
  fixed: (c, w, h, t) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#ffe0a8'); g.addColorStop(1, '#e8a86a'); c.fillStyle = g; c.fillRect(-w, -h, w * 3, h * 3);
    c.fillStyle = '#eef2f6'; c.beginPath(); c.ellipse(w * 0.5, h * 0.92, w * 0.42, h * 0.12, 0, 0, TAU); c.fill(); tap(c, w, h, true);
    c.save(); c.translate(w * 0.3, h * 0.66); c.rotate(-0.5 + Math.sin(t * 2) * 0.05); c.fillStyle = '#3a4a6a'; c.beginPath(); c.roundRect(-14, 0, 28, h * 0.26, 10); c.fill();
    c.beginPath(); c.arc(0, 0, 34, 0, TAU); c.fill(); c.fillStyle = '#ffe0a8'; c.fillRect(-12, -40, 24, 36); c.restore();
    for (let i = 0; i < 3; i++) { const p = 0.5 + 0.5 * Math.sin(t * 4 + i * 2), x = w * (0.5 + 0.14 * i), y = h * (0.12 + 0.06 * i), s = 10 + 16 * p; c.fillStyle = '#ffffff';
      c.beginPath(); c.moveTo(x, y - s); c.lineTo(x + s * 0.3, y); c.lineTo(x, y + s); c.lineTo(x - s * 0.3, y); c.closePath(); c.fill(); c.beginPath(); c.moveTo(x - s, y); c.lineTo(x, y + s * 0.3); c.lineTo(x + s, y); c.lineTo(x, y - s * 0.3); c.closePath(); c.fill(); } },
};
const STORY = {
  dur: DUR,
  day: 'Sunday',
  contact: { name: 'Mia', initial: 'M', color: '#7BE0C3' },
  history: [
    { from: 'them', text: 'the kitchen tap is dripping', time: 'Sun 18:40' },
    { from: 'me', text: 'on it. tomorrow', time: 'Sun 18:41' },
  ],
  events: [
    { at: 0.5, from: 'them', text: "it's dripping again", typing: 0.9, time: 'Mon 19:02' },
    { at: 1.9, from: 'them', photo: PHOTOS.drip, typing: 0, time: 'Mon 19:02' },
    { at: 3.6, from: 'me', text: 'fixing it tonight. promise', typed: true, typing: 1.1, time: 'Mon 19:05' },
    { at: 5.2, from: 'them', text: 'tonight tonight?', typing: 0.8, time: 'Mon 19:05' },
    { at: 6.7, from: 'me', text: '100%. tools are out', typed: true, typing: 1.0, time: 'Mon 19:06', read: 0.6 },
    { at: 8.4, from: 'them', text: "it's Tuesday.", typing: 0.9, time: 'Tue 22:31' },
    { at: 10.0, from: 'me', text: 'work ran late. tomorrow, swear', typed: true, typing: 1.1, time: 'Tue 22:33', react: { at: 11.2, glyph: 'eyes' } },
    { at: 12.4, from: 'them', text: 'the bucket is full', typing: 0.8, time: 'Wed 07:10' },
    { at: 13.8, from: 'them', photo: PHOTOS.bucket, typing: 0, time: 'Wed 07:10' },
    { at: 15.5, from: 'me', text: 'watched a video. easy fix', typed: true, typing: 1.0, time: 'Wed 07:16' },
    { at: 17.0, from: 'them', text: 'great.', typing: 0.6, time: 'Wed 07:16' },
    { at: 20.6, from: 'them', text: 'never mind', typing: 2.4, time: 'Thu 18:20' },
    { at: 22.0, from: 'them', photo: PHOTOS.fixed, typing: 0, time: 'Thu 18:20' },
    { at: 23.5, from: 'them', text: 'did it myself. 4 minutes', typing: 0.9, time: 'Thu 18:21', react: { at: 24.8, glyph: 'bang' } },
    { at: 26.0, from: 'me', text: 'i was about to start', typed: true, typing: 1.2, time: 'Thu 18:24' },
    { at: 27.6, from: 'them', text: 'sure you were', typing: 0.7, time: 'Thu 18:24' },
    { at: 36.0, from: 'me', text: 'dinner is on me', typed: true, typing: 3.0 },
  ],
  shots: [
    shot(0.0, 2.0, 'kitchen', 'B', 560, { grade: 'night', cap: 'DAY 1: "TOMORROW"' }),
    shot(2.0, 3.9, 'sofa', 'T', 620, { grade: 'warm' }),
    shot(3.9, 5.6, 'desk', 'B', 440, { grade: 'night', dx: -24 }),
    shot(5.6, 7.4, 'sofa', 'T', 420, { grade: 'warm', set: { flip: true } }),
    shot(7.4, 9.2, 'bedside', 'B', 560, { grade: 'night', cap: 'DAY 2' }),
    shot(9.2, 11.0, 'desk', 'T', 640, { grade: 'night', set: { flip: true }, dx: -24 }),
    shot(11.0, 12.6, 'hall', 'B', 520, { grade: 'dawn', cap: 'DAY 3' }),
    shot(12.6, 14.4, 'kitchen', 'T', 420, { grade: 'dawn' }),
    shot(14.4, 16.2, 'hall', 'T', 640, { grade: 'dawn', set: { flip: true }, dx: -24 }),
    shot(16.2, 18.0, 'desk', 'B', 540, { grade: 'day' }),
    shot(18.0, 19.4, 'sofa', 'N', 540, { grade: 'dread', cap: 'Mia is typing…', dz: 0.12 }),
    shot(19.4, 21.2, 'hall', 'B', 600, { grade: 'warm', set: { open: 0.35 }, cap: 'DAY 4' }),
    shot(21.2, 23.0, 'kitchen', 'T', 600, { grade: 'warm', set: { flip: true } }),
    shot(23.0, 24.8, 'bedside', 'T', 460, { grade: 'night', to: 'dread', set: { flip: true } }),
    shot(24.8, 26.6, 'desk', 'B', 520, { grade: 'dread', cap: '4 MINUTES.' }),
    shot(26.6, 27.8, 'sofa', 'T', 640, { grade: 'dread', dx: -24 }),
    shot(27.8, 29.0, 'bedside', 'B', 540, { grade: 'dread' }),
    shot(33.0, 35.0, 'kitchen', 'B', 540, { grade: 'warm', set: { flip: true }, cap: 'Fixed in 4 minutes' }),
  ],
  cards: [
    { at: 29.0, dur: 2.0, lines: ['ACTIONS', 'SPEAK', 'LOUDER'], sub: 'than "tomorrow, promise"' },
    { at: 31.0, dur: 2.0, lines: ['THAN', 'WORDS.'], sub: 'Mia fixed it herself', bg: '#7BE0C3', hi: '#FF7A59', grade: 'dawn' },
  ],
};
endCard(DUR - 2, DUR, ['Made by Claude Code', 'No video model']);
CHAT.mount(STORY);
````
