// =====================================================================
//  templates/story-v.js: a 35 s VERTICAL 9:16 STORY film, "The Runaway Kite", driven by one SHOT LIST (engine/story.js reads it).
//  Copy to film.js next to templates/story.html (as index.html). To make your own film, keep the engine and REWRITE ONLY SHOTS
//  (STORY.md: write the shot list first, every shot names a place, an action, an emotion, a size and a move).
//  Arc: HOOK (0-4) the kite snaps loose · BUILD (4-12) the chase, the fall, tears, a hug · TURN (12-21) hand in hand, "we build a
//  new one", that night, dad brings paper · LOW (21-25) it rips, she's angry, grandpa laughs · PAYOFF (25-35) patched kite flies at
//  sunset, the family holds hands, grandpa and Mia hug under it (end card over the last 2 s).
//  Framing (owner 12-11): wides carry the film: 'wide' / 'mws' / 'ots' on >= 70% of it, 'close' only as 2 s beats.
// =====================================================================
// ---------- props (world units): the kite, its string, a roll of paper and sticks
function kite(x, y, rot, sc, o = {}) {
  kPush(); kTr(x, y, rot, sc); grp(400);
  const sw = Math.sin(K.t * 6) * 14, tail = [];
  for (let i = 0; i < 5; i++) tail.push([Math.sin(K.t * 5 + i * 0.9) * (10 + i * 5) + sw * i * 0.2, 110 + i * 46]);
  shape((p) => { p.moveTo(0, 100); for (const [tx, ty] of tail) p.lineTo(tx, ty); }, [], 4, { fill: false });
  for (const [tx, ty] of tail.slice(1)) shape(poly([[tx - 18, ty - 10], [tx, ty], [tx - 18, ty + 10]]), L.yellow, 4), shape(poly([[tx + 18, ty - 10], [tx, ty], [tx + 18, ty + 10]]), L.yellow, 4);
  shape(poly([[0, -110], [0, 0], [-80, -10]]), L.red, 0); shape(poly([[0, -110], [80, -10], [0, 0]]), L.yellow, 0);
  shape(poly([[-80, -10], [0, 0], [0, 100]]), L.yellow, 0); shape(poly([[80, -10], [0, 100], [0, 0]]), L.red, 0);
  if (o.torn) shape(poly([[10, -60], [50, -20], [30, 10], [60, 40], [20, 30]]), [], 0, { fill: true });   // the rip: bare paper
  shape(poly([[0, -110], [80, -10], [0, 100], [-80, -10]]), [], 8, { fill: false });
  shape(poly([[0, -110], [0, 100]], false), [], 5, { fill: false }); shape(poly([[-80, -10], [80, -10]], false), [], 5, { fill: false });
  if (o.patch) { shape(rect(20, -40, 46, 46), L.white, 5); shape(poly([[26, -34], [60, 0]], false), [], 3, { fill: false }); shape(poly([[60, -34], [26, 0]], false), [], 3, { fill: false }); }
  if (o.face) { shape(ell(-28, -30, 9), L.black, 0); shape(ell(28, -30, 9), L.black, 0); shape((p) => { p.moveTo(-30, 10); p.quadraticCurveTo(0, 40, 30, 10); }, [], 5, { fill: false }); }
  kPop();
}
function kiteString(x0, y0, x1, y1, sag = 60) { grp(401); shape((p) => { p.moveTo(x0, y0); p.quadraticCurveTo((x0 + x1) / 2, (y0 + y1) / 2 + sag, x1, y1); }, [], 4, { fill: false }); }
// where an actor's front hand is, roughly (world): for strings and props in fx
const handOf = (p, up) => { const sk = p.s * DESIGNS[p.a.who].k, f = p.a.face || 1; return up ? [p.x + f * 34 * sk, p.y - 262 * sk] : [p.x + f * 60 * sk, p.y - 150 * sk]; };
const paperRoll = () => { shape(rrect(-30, -150, 60, 190, 10), L.red, 6); shape(rect(-70, -40, 140, 14), WOOD, 4); shape(rect(-60, -70, 120, 12), WOOD, 4); };

const SHOTS = [
  // 1 HOOK: mid-run, the string snaps (frame 0 = running with the kite)
  { d: 2, place: 'park', tod: 'day', size: 'wide', move: 'truck', cut: 'hard', hit: 1.1, sub: "Grandpa's kite broke free!",
    cast: [{ who: 'kid', x: [420, 640], ease: 'lin', acts: [[0, 'run'], [1.1, 'reach']], emos: [[0, 'happy'], [1.1, 'surprised']], s: 2.7 },
           { who: 'elder', x: [250, 380], ease: 'lin', acts: [[0, 'walk'], [1.15, 'point']], up: true, emos: [[0, 'happy'], [1.2, 'surprised']] }],
    fx: (t, lt, A) => { const k = A[0], h = handOf(k, lt > 1.1), u = Math.max(0, lt - 1.1), kx = k.x + 200 + u * 220, ky = k.y - 1000 - u * 260;
      if (lt < 1.1) kiteString(h[0], h[1], kx, ky + 90, 30); else kiteString(kx - 20 - u * 60, ky + 300, kx, ky + 90, -20);
      kite(kx, ky, 8 + Math.sin(K.t * 3) * 6 + u * 20, 1.05);
      burst({ s: 'SNAP!', x: k.x + 60, y: k.y - 840, r: 160, n: 12, seed: 3, t0: 1.1, lt, size: 84, rot: -8 }); } },
  // 2 the kite sails off over the trees; she reaches, too late
  { d: 2, place: 'park', tod: 'day', size: 'wide', s: 3, move: 'tiltup', tilt: 120, cut: 'hard', sub: 'Up, up and away.',
    cast: [{ who: 'kid', x: 360, acts: [[0, 'reach']], emo: 'surprised' }],
    fx: (t, lt, A) => kite(680 + lt * 60, A[0].y - 1040 - lt * 60, 20 + lt * 10, 1.05 - lt * 0.12) },
  // 3 whip-pan: the chase down the shop street
  { d: 2, place: 'street', tod: 'day', set: { lampX: 1100 }, size: 'wide', s: 3, move: 'truck', cut: 'whip', sub: 'Mia ran after it.',
    cast: [{ who: 'kid', x: [360, 680], ease: 'lin', act: 'run', emo: 'scared' }],
    fx: (t, lt, A) => { kite(860 + lt * 30, A[0].y - 1230, 24, 0.75); streaks({ x: A[0].x - 520, y: A[0].y - 520, w: 380, h: 420, dir: 1, n: 10, seed: 7 }); } },
  // 4 smash cut: she trips
  { d: 2, place: 'street', tod: 'day', set: { lampX: 120, hydrantX: 1180 }, size: 'wide', s: 3, move: 'shake+push', feet: 1500, beat: { dx: 120, feet: 1380, roll: 2.5 }, cut: 'smash', hit: 0.4, sub: 'Then... THUD.',
    cast: [{ who: 'kid', x: [460, 600], ease: 'o3', span: [0, 0.6], acts: [[0, 'run'], [0.15, 'fall']], emos: [[0, 'scared'], [0.5, 'sad']] }],
    fx: (t, lt, A) => burst({ s: 'THUD!', x: A[0].x + 230, y: A[0].y - 620, r: 170, n: 13, seed: 5, t0: 0.4, lt, size: 92, rot: 7 }) },
  // 5 close beat: tears
  { d: 2, place: 'street', tod: 'day', set: { lampX: 900 }, size: 'close', s: 3, feet: 1560, move: 'push', cut: 'hard', sub: 'It was gone.',
    cast: [{ who: 'kid', x: 520, act: 'kneel', emo: 'sad', face: -1 }] },
  // 6 grandpa arrives and hugs her
  { d: 2, place: 'street', tod: 'day', set: { lampX: 1150 }, size: 'mws', feet: 1580, beat: { feet: 1540 }, move: 'pull', cut: 'hard', sub: "Grandpa didn't scold her.",
    cast: [{ who: 'elder', x: [320, 450], span: [0, 0.8], acts: [[0, 'walk'], [0.8, 'hug']], emos: [[0, 'sad'], [1.0, 'happy']] },
           { who: 'kid', x: 600, face: -1, acts: [[0, 'kneel'], [0.7, 'getup'], [1.3, 'hug']], emos: [[0, 'sad'], [1.5, 'happy']], z: 1 }] },
  // 7 dip to magenta: hand in hand at dusk
  { d: 2, place: 'street', tod: 'dusk', set: { lampX: 980 }, size: 'wide', move: 'truck', cut: 'dip', dip: 'm', sub: 'He took her hand.',
    cast: [{ who: 'elder', x: [220, 470], ease: 'lin', act: 'walk', emo: 'happy', hold: 1 },
           { who: 'kid', x: [360, 610], ease: 'lin', act: 'walk', emo: 'neutral', hold: 0, arm: 'back' }] },
  // 8 on the bus home: the plan
  { d: 2, place: 'bus', tod: 'dusk', size: 'mws', move: 'pan', pan: 70, cut: 'hard', say: 0, sub: "We'll build a new one.",
    cast: [{ who: 'elder', x: 400, act: 'talk', emo: 'happy' }, { who: 'kid', x: 640, face: -1, act: 'idle', emos: [[0, 'surprised'], [1.0, 'happy']] }] },
  // 9 time-jump card
  { d: 1, cut: 'card', card: 'That night...', sub: '' },
  // 10 dad walks home under the lamp with paper and sticks, mum waves from the door
  { d: 2, place: 'night', set: { houseX: 680, lampX: 120 }, tod: 'night', size: 'wide', move: 'push', cut: 'hard', sub: 'Dad brought paper and sticks.',
    cast: [{ who: 'man', x: [260, 470], ease: 'lin', act: 'walk', emo: 'happy', prop: paperRoll }, { who: 'woman', x: 770, face: -1, act: 'wave', emo: 'happy' }] },
  // 11 match cut: dad lands in the living room, everyone builds
  { d: 2, place: 'home', tod: 'night', set: { table: 560 }, size: 'mws', beat: { size: 'medium', dx: -80 }, move: 'pan', pan: 60, cut: 'match', sub: 'Everyone helped.',
    cast: [{ who: 'man', x: 300, act: 'think', emo: 'neutral' }, { who: 'kid', x: 560, act: 'carry', emo: 'happy' }, { who: 'elder', x: 760, face: -1, act: 'point', emo: 'happy' }],
    fx: (t, lt, A) => kite(560, 1580 - 330, 0, 0.9, { face: true }) },
  // 12 handheld: RIP! she's furious
  { d: 2, place: 'home', tod: 'night', set: { table: 580 }, size: 'mws', move: 'hand', cut: 'hard', hit: 0.3, say: 1, shout: true, sub: 'Oh no! It ripped!',
    cast: [{ who: 'woman', x: 330, act: 'scared', emo: 'surprised' }, { who: 'kid', x: 620, face: -1, acts: [[0, 'carry'], [0.4, 'angry']], emos: [[0, 'surprised'], [0.4, 'angry']] }],
    fx: (t, lt, A) => { kite(580, 1580 - 330, -6, 0.9, { torn: lt > 0.3 }); burst({ s: 'RIP!', x: 760, y: 900, r: 150, n: 12, seed: 9, t0: 0.3, lt, size: 92, rot: -6 }); } },
  // 13 over her shoulder, background soft: grandpa laughs, mum laughs, so does she
  { d: 2, place: 'home', tod: 'night', set: { table: 900 }, size: 'ots', cx: 690, move: 'focus+push', blur: 6, cut: 'hard', sub: 'Grandpa laughed. So did she.',
    cast: [{ who: 'elder', x: 540, face: -1, act: 'laugh', emo: 'laughing' }, { who: 'woman', x: 700, face: -1, act: 'laugh', emo: 'laughing' },
           { who: 'kid', near: true, nearX: 0.27, nearH: 0.42, act: 'laugh' }] },
  // 14 close beat: patched, with a face
  { d: 2, place: 'home', tod: 'night', set: { table: 2000 }, size: 'close', s: 3, move: 'push', cut: 'hard', sub: 'Patched. Better than new.',
    cast: [{ who: 'kid', x: 460, act: 'carry', emo: 'happy' }],
    fx: (t, lt, A) => kite(A[0].x + 150, A[0].y - 330, -8, 1.15, { patch: true, face: true }) },
  // 15 flash cut: sunset, the family runs, the kite goes up
  { d: 2, place: 'park', tod: 'dusk', size: 'wide', move: 'truck', lead: 1, cut: 'flash', sub: 'At sunset they ran.',
    cast: [{ who: 'man', x: [150, 380], ease: 'lin', act: 'run', emo: 'happy' }, { who: 'kid', x: [340, 590], ease: 'lin', act: 'run', emo: 'laughing' }],
    fx: (t, lt, A) => { const h = handOf(A[1], false), kx = A[1].x + 160, ky = A[1].y - 700 - lt * 160; kiteString(h[0], h[1], kx, ky + 90, 30); kite(kx, ky, 10 + Math.sin(K.t * 4) * 8, 1.0, { patch: true, face: true }); } },
  // 16 pull out: four in a row holding hands, the kite high
  { d: 2, place: 'park', tod: 'dusk', size: 'wide', feet: 1580, beat: { feet: 1560 }, move: 'pull', cut: 'hard', say: 1, sub: 'Look, Grandpa! It flies!',
    cast: [{ who: 'elder', x: 280, act: 'idle', emo: 'happy', hold: 1 }, { who: 'kid', x: 440, acts: [[0, 'reach']], emo: 'laughing', hold: 0, arm: 'back' },
           { who: 'woman', x: 600, act: 'cheer', emo: 'happy' }, { who: 'man', x: 750, face: -1, act: 'wave', emo: 'happy' }],
    fx: (t, lt, A) => { const h = handOf(A[1], true); kiteString(h[0], h[1], 640, 1580 - 1060, 40); kite(640, 1580 - 1150, 6 + Math.sin(K.t * 3) * 8, 1.0, { patch: true, face: true }); } },
  // 17 payoff: grandpa and Mia hug under the kite
  { d: 2, place: 'park', tod: 'dusk', size: 'wide', move: 'push', cut: 'hard', say: 0, sub: 'Some things you fix together.',
    cast: [{ who: 'elder', x: 430, act: 'hug', emo: 'laughing' }, { who: 'kid', x: 570, face: -1, act: 'hug', emo: 'happy', z: 1 }],
    fx: (t, lt, A) => { kiteString(620, 1580 - 190, 680, 1580 - 840, 50); kite(680, 1580 - 930, Math.sin(K.t * 3) * 10, 0.95, { patch: true, face: true }); } },
  // 18 ending beat: the whole family cheers under the kite, the camera pulls back (end card over these 2 s)
  { d: 2, place: 'park', tod: 'dusk', set: { lampX: 120 }, size: 'wide', move: 'pull', cut: 'hard', sub: '',
    cast: [{ who: 'man', x: 300, act: 'cheer', emo: 'laughing' }, { who: 'elder', x: 470, act: 'wave', emo: 'happy' }, { who: 'kid', x: 610, act: 'cheer', emo: 'laughing' }, { who: 'woman', x: 770, face: -1, act: 'cheer', emo: 'happy' }],
    fx: (t, lt, A) => { const h = handOf(A[2], true); kiteString(h[0], h[1], 560, 1580 - 1010, 40); kite(560, 1580 - 1100, Math.sin(K.t * 3) * 10, 0.95, { patch: true, face: true }); } },
];
mountStory(SHOTS, { end: ['The End'] });
