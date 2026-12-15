// =====================================================================
//  templates/story-v.js: a 35 s VERTICAL (1080x1920) STORY film from ONE shot list, "The Second Kite".
//  Copy it to the project root as film.js next to templates/story.html (as index.html). Read STORY.md first.
//  Lily's kite (Grandpa Gus made it) snaps loose into a tree; Gus draws a new one, they build it at night, it flies the next
//  morning, Gus falls, laughs, and ends up holding the string. Four people (lily, nora, gus, max), five places, six feelings.
//    hook 0-3.4 (the string snaps) · build 3.4-16 (loss, anger, the new plan) · turn 16-26.6 (the build, the wind wins, Gus
//    falls) · payoff 26.6-30.6 (it flies, the hug) · ending beat 30.6-35 (Gus will not let go; a pinned credit note from 33)
//  Every shot names a set, an action, a feeling and a camera move; the cut says how it comes in. Change the SHOTS, keep the rules (SHOTLIST, not SHOTS: engine/wb.js owns that name):
//  wides carry the film (main character 25-40% of the frame, standing height), close-ups are 1-2 short beats, a new picture every <= 2 s.
// =====================================================================
const DUR = 35;

// ---- this film's story objects, drawn live in the kit's marker line (paintOps = the same boiling ink as the cast)
const INKC = PAL.ink;
function kite(g, t, x, y, o = {}) {   // a diamond kite: paper, cross sticks, a tail with bows that sways; o = { s, ang, col, name, nameK, torn }
  const s = o.s ?? 1, col = o.col || PAL.hot, sw = (i) => 14 * Math.sin(t * 5 + i * 0.9) * (i / 6);
  g.save(); g.translate(x, y); g.rotate(o.ang ?? 0); g.scale(s, s); g.lineCap = 'round'; g.lineJoin = 'round';
  const tail = []; for (let i = 0; i <= 7; i++) tail.push([sw(i) + (o.torn ? i * 6 : 0), 175 + i * 42]);
  const ops = [{ pts: tail, w: 6, col: INKC },
    { pts: [[0, -150], [104, -30], [0, 180], [-104, -30], [0, -150]], w: 11, col: INKC, fill: col },
    { pts: [[0, -150], [104, -30], [0, -30], [0, -150]], w: 0, fill: 'rgba(255,255,255,0.28)', flat2: true },
    { pts: [[0, -150], [0, 180]], w: 8, col: '#6b4a2e' }, { pts: [[-104, -30], [104, -30]], w: 8, col: '#6b4a2e' }];
  for (const i of [2, 4, 6]) { const [bx, by] = tail[i]; ops.push({ pts: [[bx - 22, by - 14], [bx + 22, by + 14], [bx + 22, by - 14], [bx - 22, by + 14], [bx - 22, by - 14]], w: 5, col: INKC, fill: i === 4 ? PAL.hi : '#fbf7ef' }); }
  if (o.torn) ops.push({ pts: [[-40, -60], [-10, -20], [-30, 20], [10, 60]], w: 7, col: INKC });
  paintOps(g, ops, t, 9);
  if (o.name) {   // the name written on it with the marker (nameK 0-1 = how much is written; the pen rides the tip)
    const size = 46, S = subStrokes(o.name, size, 5150), tw = textWidth(o.name, size), k = o.nameK ?? 1, tot = S.reduce((a, q) => a + Math.max(q.L, 30), 0);
    g.save(); g.translate(-tw / 2, 40); let acc = 0, tip = null;
    for (const q of S) { const a = acc / tot, b = (acc += Math.max(q.L, 30)) / tot; if (k > a) { const kk = hand(clamp((k - a) / (b - a))); tracePath(g, q, kk, '#fbf7ef', 1); if (kk < 1) tip = strokeTip({ ...q, t0: 0, t1: 1 }, kk); } }
    if (tip && k < 1) { const m = g.getTransform(); g.setTransform(1, 0, 0, 1, 0, 0); drawMarker(g, m.a * tip[0] + m.c * tip[1] + m.e, m.b * tip[0] + m.d * tip[1] + m.f, 0.8, 0, PAL.ink, Math.sin(t * 9) * 0.03); }
    g.restore();
  }
  g.restore();
}
function kiteString(g, t, a, b, sag = 40) {   // the line from a hand to the kite, a little sag and flutter
  const mx = (a[0] + b[0]) / 2 + 6 * Math.sin(t * 7), my = (a[1] + b[1]) / 2 + sag;
  g.save(); g.strokeStyle = INKC; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(mx, my, b[0], b[1]); g.stroke(); g.restore();
}
function snapBurst(g, t, x, y, u) {   // the moment the string breaks: hot marker spikes that pop and fade
  if (u < 0 || u > 0.45) return; const k = EZ.o3(u / 0.45);
  g.save(); g.strokeStyle = PAL.hot; g.lineWidth = 10; g.lineCap = 'round'; g.globalAlpha = 1 - k * 0.7;
  for (let i = 0; i < 8; i++) { const a = i * TAU / 8 + 0.3, r0 = 20 + 40 * k, r1 = 60 + 90 * k; g.beginPath(); g.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); g.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); g.stroke(); }
  g.restore();
}
const OLD_KITE = (g, t, P) => kite(g, t, P.x(-410), STORY.F - 760, { s: 0.55, ang: -0.5, col: PAL.sig, torn: true });   // stuck in the park tree
const F = STORY.F;

// ---- THE SHOT LIST: set · cast (who, x, act, ex) · size · move · cut · sub. Times come from len.
const SHOTLIST = [
  // HOOK: mid-run, the kite already pulling (frame 0 is action)
  { len: 1.8, set: 'park', time: 'day', size: 'establish', frame: 'L', move: 'truck', cut: 'hard', sub: "Lily's kite pulled hard.",
    cast: [{ who: 'lily', x: -320, to: 60, act: 'run', ex: 'happy', hold: 'spool' }],
    over: (g, t, P) => { const h = P.hand(0), k = [h[0] + 290 + 30 * Math.sin(t * 3), F - 840 + 40 * Math.sin(t * 2.2)]; kiteString(g, t, h, [k[0], k[1] + 20], 30); kite(g, t, k[0], k[1], { s: 0.62, ang: 0.25 * Math.sin(t * 2.6), col: PAL.sig }); } },
  { len: 1.6, set: 'park', time: 'day', size: 'medium', frame: 'L', move: 'shake', cut: 'smash', sub: 'Then the string snapped!',
    cast: [{ who: 'lily', x: 0, act: [[0, 'reach'], [0.45, 'surprised']], ex: [[0, 'happy'], [0.42, 'surprised']], hold: 'spool', target: [0, 0] }],
    fx: (P) => { P.cast[0].target = [P.x(260), F - 560]; },
    over: (g, t, P) => { const h = P.hand(0), u = P.u, sp = [h[0] + 190, h[1] - 230];
      if (u < 0.45) kiteString(g, t, h, [h[0] + 420, h[1] - 520], 10);
      else { const k = EZ.o3(seg(u, 0.45, 0.9)); kiteString(g, t, h, [lerp(sp[0], h[0] + 60, k), lerp(sp[1], h[1] + 120, k)], 30 + 60 * k); }
      snapBurst(g, t, sp[0], sp[1], u - 0.45); } },
  { len: 1.8, set: 'park', time: 'day', size: 'establish', frame: 'R', move: 'pull', cut: 'whip', sub: 'It flew into the old tree.',
    cast: [{ who: 'lily', x: -150, act: 'reach', ex: 'sad', hold: 'spool' }],
    fx: (P) => { P.cast[0].target = [P.x(-300), F - 640]; },
    over: (g, t, P) => { OLD_KITE(g, t, P); const h = P.hand(0); kiteString(g, t, h, [h[0] + 40, h[1] + 140], 40); } },
  { len: 1.6, set: 'park', time: 'day', mood: 'cold', size: 'close', move: 'push', cut: 'hard', sub: 'Grandpa made that kite.', mark: ['tears', 170, -20], erase: true,
    cast: [{ who: 'lily', x: -150, act: 'cry', ex: 'sad' }] },
  // BUILD: home in silence, anger, Grandpa's answer, the plan
  { len: 2.0, set: 'street', time: 'dusk', mood: 'cold', size: 'full', move: 'truck', cut: 'dip', sub: 'She walked home without a word.',
    cast: [{ who: 'nora', x: -380, to: 120, act: 'hand', ex: 'firm', partner: 1 }, { who: 'lily', x: -160, to: 340, act: 'hand', ex: 'sad', partner: 0 }] },
  { len: 1.8, set: 'home', time: 'dusk', size: 'wide', zoom: 0.9, move: 'push', cut: 'hard', sub: 'It is gone, Grandpa!', mark: ['anger', 120, -90], erase: true,
    cast: [{ who: 'lily', x: -40, act: 'stomp', ex: 'angry', talk: true, dir: 1 }, { who: 'gus', x: 330, act: 'sit', seat: 198, ex: [[0, 'neutral'], [0.5, 'surprised']], dir: -1 }] },
  { len: 1.8, set: 'home', time: 'dusk', size: 'ots', move: 'push', cut: 'hard', sub: 'Then we make a better one.',
    cast: [{ who: 'gus', x: 330, act: [[0, 'sit+talk'], [1.0, 'sit+point']], seat: 198, ex: 'happy', talk: [0, 1.0], dir: -1 }, { who: 'lily', x: 0, act: 'idle', ex: 'sad', dir: 1 }] },
  { len: 1.8, set: 'home', time: 'dusk', size: 'establish', at: 40, move: 'push', cut: 'hard', sub: 'He drew it, line by line.',
    cast: [{ who: 'lily', x: -210, act: 'idle', ex: 'surprised', dir: 1 }, { who: 'gus', x: -40, act: 'point', ex: 'happy', dir: 1 }],
    fx: (P) => {   // an easel with a sheet; the plan is drawn live by the floating marker (the kit's native move)
      const x0 = P.x(80), x1 = P.x(350), y0 = F - 820, y1 = F - 480;
      draw([[x0 + 30, y1, x0 - 10, F], [x1 - 30, y1, x1 + 10, F], [(x0 + x1) / 2, y0, (x0 + x1) / 2, F - 40]], P.T - 1, 0.2, { nopen: true, w: 12, col: '#6b4a2e' });
      wash(rectW(x0, y0, x1 - x0, y1 - y0), '#fbfaf5', P.T - 1, 0.2, {}); draw(box(x0, y0, x1 - x0, y1 - y0, 6), P.T - 1, 0.2, { nopen: true, w: 10 });
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2 - 10;
      draw([[cx, cy - 130, cx + 85, cy - 25, cx, cy + 140, cx - 85, cy - 25, cx, cy - 130]], P.T + 0.15, 0.6, { col: 'hot', w: 12 });
      draw([[cx, cy - 130, cx, cy + 140], [cx - 85, cy - 25, cx + 85, cy - 25]], P.T + 0.8, 0.4, { col: 'ink', w: 10 });
      draw(curve([cx, cy + 140, cx + 30, cy + 170, cx - 10, cy + 200, cx + 40, cy + 230], 6), P.T + 1.25, 0.35, { col: 'sig', w: 9 });
    } },
  { len: 1.8, set: 'shop', time: 'day', size: 'establish', move: 'still', cut: 'match', sub: 'Red paper. Strong string.',
    cast: [{ who: 'lily', x: -230, act: 'cheer', ex: 'happy', hold: 'paper', dir: 1 }, { who: 'nora', x: 20, act: 'idle', ex: 'happy', hold: 'bag', dir: -1 }, { who: 'max', x: 230, act: 'wave', ex: 'happy', talk: true, dir: -1 }] },
  // TURN: the build at night, the name, the windy morning, the fall
  { len: 2.0, set: 'night', time: 'night', size: 'wide', move: 'focus', cut: 'dip', sub: 'They built it under the porch light.', mark: ['spark', -150, -120],
    cast: [{ who: 'gus', x: 150, act: 'sit+reach', seat: 133, ex: 'happy', dir: -1 }, { who: 'lily', x: -90, act: 'sit+reach', seat: 133, ex: 'happy', dir: 1 }],
    fx: (P) => { P.cast[0].target = [P.x(60), F - 300]; P.cast[1].target = [P.x(-20), F - 290]; },
    over: (g, t, P) => kite(g, t, P.x(25), F - 330, { s: 0.6, ang: 1.25, col: PAL.hot }) },
  { len: 1.6, set: 'night', time: 'night', size: 'wide', move: 'push', cut: 'hard', sub: 'Lily wrote her name on it.',
    cast: [{ who: 'lily', x: -150, act: 'reach', ex: 'laugh', dir: 1 }, { who: 'gus', x: 170, act: 'sit+laugh', seat: 133, ex: 'laugh', dir: -1 }],
    fx: (P) => { P.cast[0].target = [P.x(-60), F - 380]; },
    over: (g, t, P) => kite(g, t, P.x(-10), F - 430, { s: 0.72, ang: 0.08, name: 'LILY', nameK: seg(P.u, 0.15, 1.3) }) },
  { len: 1.8, set: 'park', time: 'morning', size: 'establish', move: 'panr', cut: 'card', card: 'NEXT MORNING',
    cast: [{ who: 'lily', x: -260, to: 40, act: 'walk', ex: 'happy' }, { who: 'gus', x: -500, to: -260, act: 'walk', ex: 'happy', hold: 'cane' }],
    over: (g, t, P) => { OLD_KITE(g, t, P); const h = P.hand(0); kite(g, t, h[0] + 120, h[1] - 90, { s: 0.45, ang: 0.5, name: 'LILY' }); } },
  { len: 1.6, set: 'park', time: 'morning', size: 'wide', frame: 'L', move: 'shake', cut: 'hard', sub: 'The wind pulled too hard.', mark: ['bang', -130, -80], erase: true,
    cast: [{ who: 'lily', x: 0, act: 'reach', ex: 'scared', hold: 'spool', dir: 1 }],
    fx: (P) => { P.cast[0].target = [P.x(200), F - 560]; },
    over: (g, t, P) => { const h = P.hand(0), k = [h[0] + 300 + 40 * Math.sin(t * 6), F - 470 + 70 * Math.sin(t * 4.3)]; kiteString(g, t, h, k, 0); kite(g, t, k[0], k[1], { s: 0.55, ang: 0.9 * Math.sin(t * 5), name: 'LILY' }); } },
  { len: 1.8, set: 'park', time: 'morning', size: 'establish', move: 'shake', cut: 'smash', sub: 'Grandpa grabbed it and fell!', mark: ['shock', 0, -150],
    cast: [{ who: 'lily', x: 60, act: [[0, 'reach'], [0.4, 'surprised']], ex: [[0, 'scared'], [0.4, 'surprised']], dir: 1 }, { who: 'gus', x: -40, act: [[0, 'reach'], [0.3, 'fall']], ex: [[0, 'firm'], [0.3, 'surprised']], dir: -1 }],
    fx: (P) => { P.cast[0].target = [P.x(160), F - 500]; P.cast[1].target = [P.x(-160), F - 700]; },
    over: (g, t, P) => { const h = P.hand(1), k = [P.x(-200) + 30 * Math.sin(t * 5), F - 880]; kiteString(g, t, h, k, 20); kite(g, t, k[0], k[1], { s: 0.55, ang: 0.4 * Math.sin(t * 4), name: 'LILY' }); } },
  { len: 1.8, set: 'park', time: 'morning', size: 'establish', move: 'push', cut: 'hard', sub: 'He laughed and laughed.', mark: ['spark', 140, -90], erase: true,
    cast: [{ who: 'lily', x: 120, act: 'laugh', ex: 'laugh', dir: 1 }, { who: 'gus', x: -40, act: [[0, 'lying'], [0.9, 'getup']], ex: 'laugh', dir: -1 }],
    over: (g, t, P) => { const h = P.hand(1), k = [P.x(-120) + 30 * Math.sin(t * 5), F - 840]; kiteString(g, t, h, k, 30); kite(g, t, k[0], k[1], { s: 0.5, ang: 0.3 * Math.sin(t * 3), name: 'LILY' }); } },
  // PAYOFF: it flies, the hug
  { len: 2.0, set: 'park', time: 'morning', mood: 'gold', size: 'establish', move: 'tilt', cut: 'whip', sub: 'Up, up it went!',
    cast: [{ who: 'lily', x: -260, to: 80, act: 'run', ex: 'laugh', hold: 'spool' }],
    over: (g, t, P) => { const h = P.hand(0), u = P.u / 2, k = [h[0] + 260, F - 700 - 330 * EZ.io(u)]; kiteString(g, t, h, k, 40); kite(g, t, k[0], k[1], { s: 0.6, ang: 0.2 * Math.sin(t * 2.5), name: 'LILY' }); } },
  { len: 2.0, set: 'park', time: 'morning', mood: 'gold', size: 'wide', move: 'push', cut: 'hard', sub: 'Higher than the old one.', mark: ['heart', 0, -170],
    cast: [{ who: 'lily', x: -40, act: 'hug', ex: 'content', partner: 1, dir: 1 }, { who: 'gus', x: 80, act: 'hug', ex: 'content', partner: 0, dir: -1 }, { who: 'nora', x: -300, act: 'cheer', ex: 'laugh', dir: 1 }] },
  // ENDING BEAT: Grandpa holds the string and will not let go (a credit note pinned by magnets from 33 s)
  { len: 4.4, set: 'park', time: 'morning', mood: 'gold', size: 'wide', move: 'pull', cut: 'flash', sub: 'Now Grandpa never lets go.',
    cast: [{ who: 'gus', x: 60, act: 'reach', ex: 'laugh', hold: 'spool', dir: 1 }, { who: 'lily', x: -190, act: 'cheer', ex: 'laugh', dir: 1 }],
    fx: (P) => { P.cast[0].target = [P.x(150), F - 560]; },
    over: (g, t, P) => { OLD_KITE(g, t, P); const h = P.hand(0), k = [P.x(250) + 25 * Math.sin(t * 1.7), F - 860 + 30 * Math.sin(t * 2.1)]; kiteString(g, t, h, k, 50); kite(g, t, k[0], k[1], { s: 0.62, ang: 0.15 * Math.sin(t * 2), name: 'LILY' }); } },
];

// words: paste your voice's word timings here ([{ word, start, end }, ...] from Whisper / ElevenLabs) to time the subtitles to it
const WORDS = typeof window !== 'undefined' && window.WORDS ? window.WORDS : [];
story(SHOTLIST, { words: WORDS, end: ['The End'] });
mount(DUR);
