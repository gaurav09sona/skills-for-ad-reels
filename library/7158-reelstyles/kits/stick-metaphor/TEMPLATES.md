# Stick-figure metaphor Short: starter files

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
  <title>stick metaphor Short 9:16</title>
  <!-- templates/vertical.html: 9:16 (1080 x 1920, 30 fps). Copy to the kit root, then edit film.js. -->
  <link rel="stylesheet" href="fonts/fonts.css">
  <style>
    html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }
    #c { display: block; width: 1080px; height: 1920px; }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script>window.__timelines = window.__timelines || {};   // HyperFrames lint wants the registry declared in the page</script>
</head>
<body>
  <!-- data-duration must equal the sum of the beats in film.js (vertical: copy templates/film-v.js to film.js) -->
  <div id="root" data-composition-id="main" data-start="0" data-duration="34" data-width="1080" data-height="1920">
    <canvas id="c" width="1080" height="1920"></canvas>
    <!-- sound: add an <audio> clip here, see RENDER.md -->
  </div>
  <script src="engine/runtime.js"></script>
  <script src="engine/look.js"></script>   <!-- the cinematic layer: grades, light, depth, air, grain, captions, camera moves -->
  <script src="engine/safe.js"></script>   <!-- vertical layout guard: label placement, keys(), end card, layout QA (tools/layout-check.mjs) -->
  <script src="characters/stick.js"></script>
  <script src="sets/props.js"></script>
  <script src="sets/scenes.js"></script>
  <script src="sets/metaphors.js"></script>
  <script src="sets/metaphors-v.js"></script>
  <script src="film.js"></script>
</body>
</html>
````

### `templates/film-v.js`

````js
// =====================================================================
//  templates/film-v.js: the 34 s vertical Short (1080 x 1920), VS proverb format: "Small steps beat one giant leap".
//  Copy to the project root as film.js next to templates/vertical.html (as index.html). The 16:9 sample stays templates/film.js.
//  One hero (Pip, characters/stick.js, sc ~2 = 1300 px tall) and six metaphor sets (sets/metaphors-v.js) seen through a close
//  camera (zoom 2.2-2.4). Every beat is 4 s: picture A (0-2 s) = the weak way, picture B (2-4 s) = the strong way, each with its
//  own camera and pose (keys(t0, 2.0, ['A', 'B'])), a label above the head (labelV, after the figure).
//    0-4 wall/door · 4-8 stairs · 8-12 worry weight · 12-16 dominoes · 16-20 the gap · 20-24 wall again, then the summit
//    24-34 summit (payoff, end card from 32)
// =====================================================================
const DUR = 34;
const SC = 1.95, WIDE = 0.56;   // WIDE: every camera pulled back x0.56, Pip whole at ~38% (owner 12-11: wides <= 45%) with the metaphor set around him (owner 11-02: wide, not a crop)
// one beat: pics = [{ set, label, pose(L) → hero options, z0, z1 }]; set = MV name (picture-local L, side 'A'/'B')
function vbeat(pics) {
  const n = pics.length;
  beat(n * 2, (L) => {
    const i = keys(TT - L, 2.0, pics.map((_, k) => k)), p = pics[i], u = L - i * 2, side = p.side || (i % 2 ? 'B' : 'A'), M = MV[p.set];
    const at = M.at(u, side), o = { sc: SC, ...p.hero(u) };
    frameV(at, o, () => { M.draw(u, side); const J = heroV(at, o); if (M.top) M.top(u, side, J); });   // auto-framed: pose box centred, top at y ~525
    if (p.label) labelV(p.label, TT - u, TT - u + 2);
  }, { pop: false, cam: (L) => { const i = clamp(Math.floor(L / 2), 0, n - 1), p = pics[i], k = EZ.io((L - i * 2) / 2); return { z: WIDE * lerp(p.z0 ?? 2.2, p.z1 ?? 2.3, k), x: 500, y: 500 }; } });
}
const hv = (pose, ex, more = {}) => (u) => ({ pose: typeof pose === 'function' ? pose(u) : pose, ex: typeof ex === 'function' ? ex(u) : ex, ...more });
const blend = (a, b, t0, t1) => (u) => ({ from: a, to: b, k: seg(u, t0, t1) });

vbeat([
  { set: 'wall', label: 'FORCES THE WALL', hero: hv('push', 'shock', { ph: 0 }), z0: 2.2, z1: 2.3 },
  { set: 'wall', label: 'FINDS THE DOOR', hero: hv((u) => walk(u * 1.4), 'happy'), z0: 2.35, z1: 2.25 },
]);
vbeat([
  { set: 'stairs', label: 'ONE GIANT LEAP', hero: hv(blend('reach', 'recoil', 0, 0.4), 'shock'), z0: 2.2, z1: 2.3 },
  { set: 'stairs', label: 'ONE STEP A DAY', hero: hv((u) => walk(u), 'firm'), z0: 2.3, z1: 2.25 },
]);
vbeat([
  { set: 'weight', label: 'CARRIES EVERY WORRY', hero: hv('slump', 'sad'), z0: 2.2, z1: 2.3 },
  { set: 'weight', label: 'DROPS THE WEIGHT', hero: hv(blend('push', 'cheer', 0, 0.4), 'happy'), z0: 2.3, z1: 2.2 },
]);
vbeat([
  { set: 'domino', label: 'WAITS TO START BIG', hero: hv(blend('idle', 'slump', 0, 0.6), 'sad'), z0: 2.2, z1: 2.3 },
  { set: 'domino', label: 'STARTS SMALL', hero: hv(blend('idle', 'push', 0, 0.3), 'firm'), z0: 2.3, z1: 2.2 },
]);
vbeat([
  { set: 'gap', label: 'FEARS THE GAP', hero: hv(blend('idle', 'recoil', 0, 0.4), 'shock'), z0: 2.2, z1: 2.3 },
  { set: 'gap', label: 'BUILDS A BRIDGE', hero: hv((u) => walk(u * 1.3), 'firm'), z0: 2.3, z1: 2.2 },
]);
vbeat([
  { set: 'wall', side: 'A', label: 'STILL PUSHING', hero: hv('push', 'sad', { ph: 0 }), z0: 2.25, z1: 2.2 },
  { set: 'summit', side: 'B', label: 'SMALL STEPS', hero: hv(blend('walk', 'cheer', 0, 0.5), 'happy', { sc: 1.85 }), z0: 2.2, z1: 2.3 },
]);
vbeat([
  { set: 'summit', side: 'B', label: 'BEAT ONE', hero: hv('reach', 'happy'), z0: 2.3, z1: 2.4 },
  { set: 'summit', side: 'B', label: 'GIANT LEAP', hero: hv('cheer', 'happy', { dir: -1, sc: 1.85 }), z0: 2.4, z1: 2.3 },
  { set: 'summit', side: 'B', label: 'START SMALL', hero: hv(blend('idle', 'reach', 0, 0.4), 'firm'), z0: 2.25, z1: 2.35 },
  { set: 'summit', side: 'B', label: 'START TODAY', hero: hv('cheer', 'happy', { sc: 1.85 }), z0: 2.35, z1: 2.25 },
  { set: 'summit', side: 'B', hero: hv('cheer', 'happy', { dir: -1, sc: 1.85 }), z0: 2.25, z1: 2.3 },
]);
endCard(DUR - 2, DUR, ['Made by Claude Code', 'No video model']);
mountFilm(DUR);
````
