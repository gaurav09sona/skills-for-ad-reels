// =====================================================================
//  templates/story-v.js: a 36 s VERTICAL story film from ONE shot list (STORY.md). Copy it to the project root as film.js,
//  templates/story.html as index.html and templates/timings.js as timings.js. Change the FILM, keep the engine.
//  Story "The cake": Pip runs Gran's birthday cake home, falls, the cake is ruined; Mum finds Pip in the park; the bakery is
//  sold out; Dad's plan: bake a new one; that night Gran opens the door and laughs. Hook (running, the cake in hand, by 2 s) →
//  build → the fall (turn) → help → the new cake → payoff (Gran's hug) → ending beat (everyone cheers, under the end card).
//  Every shot names a set, the cast with an action and an emotion, a shot size, a camera move and how it cuts in.
//  Framing (owner 12-11): wides carry the film (the whole child ~30% of the frame, the place around), close-ups are 1.5 s beats.
// =====================================================================
const DUR = 36;
const Z = 0.76;   // the depth the cast stands at in most shots (a child ~28% of the frame, an adult ~42%)
const sad = 'sad', happy = 'happy';

const FILM = [
  // 1 HOOK: already running, the cake box in both hands, the place streaming past (follow)
  { d: 2, set: 'street', mood: 'dusk', size: 'wide', move: 'follow', cut: 'hard', hero: 'pip', sub: "Pip had one job:",
    cast: [{ id: 'pip', x: 260, z: Z, acts: [[0, 'run']], emo: happy, hold: 'box' }] },
  { d: 2, set: 'street', mood: 'dusk', size: 'medium', move: 'follow+push', cut: 'match', hero: 'pip', sub: "carry Gran's birthday cake home.",
    cast: [{ id: 'pip', x: 900, z: Z, acts: [[0, 'run']], emos: [[0, happy]], hold: 'box' }] },
  // 3 TURN: the trip; the cut lands mid-tumble
  { d: 1, set: 'street', mood: 'dusk', size: 'medium', frac: 0.46, move: 'follow+shake', cut: 'hard', hero: 'pip', sub: "Then the curb...",
    props: [['lamp', 160, 0.3], ['sign', 930, 0.32, 'MAIN ST']],
    cast: [{ id: 'pip', x: 300, z: Z, acts: [[0, 'run', { speed: 380 }], [0.45, 'fall']], emos: [[0, happy], [0.42, 'surprised']], hold: 'box', holdUntil: 0.5 }] },
  // 4 SMASH CUT: the box lands, SPLAT, Pip sits up on the road
  { d: 1.5, set: 'street', mood: 'dusk', size: 'medium', frac: 0.46, move: 'push', cut: 'smash', hero: 'pip', sub: "SPLAT.", fx: ['SPLAT!', 0.05, 560, 720],
    props: [['lamp', 960, 0.3]],
    cast: [{ id: 'pip', x: 380, z: Z, dir: 1, acts: [[0, 'kneel']], emos: [[0, 'surprised'], [0.7, 'sad']] }],
    world: (t, S) => { const u = t - FILM[3].t0; ktFurniture('squashed', 700, S.base(Z) + 30, S.sc(Z) * 1.2, t, S.G, Math.min(1.05, 0.55 + spring(u * 1.5, 7, 0.4) * 0.5)); } },
  // 5 the face: tears (extreme close-up, 1.5 s)
  { d: 1.5, set: 'street', mood: 'dusk', size: 'ecu', move: 'push', cut: 'hard', hero: 'pip', sub: "The cake was ruined.",
    cast: [{ id: 'pip', x: 540, z: Z, acts: [[0, 'idle']], emo: sad }] },
  // 5 anger: stomping next to the mess (pull back reveals the street)
  { d: 1.5, set: 'street', mood: 'dusk', size: 'wide', move: 'pull', cut: 'hard', hero: 'pip', sub: "Pip was SO angry.",
    props: [['squashed', 700, 0.8, 1], ['lamp', 980, 0.25]],
    cast: [{ id: 'pip', x: 430, z: Z, dir: 1, acts: [[0, 'stomp']], emo: 'angry' }] },
  // 6 alone in the park at dusk (dip from violet, focus racks onto Pip)
  { d: 2, set: 'park', mood: 'dusk', size: 'wide', move: 'rack', cut: 'dip', hero: 'pip', sub: "and hid in the park.",
    props: [['bench', 560, Z - 0.002, seatFor('pip', 'park', Z)], ['tree', 950, 0.35]],
    cast: [{ id: 'pip', x: 520, z: Z, acts: [[0, 'sit']], emo: sad }] },
  // 7 Mum walks in (parallax truck)
  { d: 2, set: 'park', mood: 'dusk', size: 'wide', move: 'truck', cut: 'hard', hero: 'maya', sub: "Mum found Pip.",
    props: [['bench', 690, Z - 0.002, seatFor('pip', 'park', Z)]],
    cast: [{ id: 'pip', x: 650, z: Z, dir: -1, acts: [[0, 'sit']], emos: [[0, sad], [1.3, 'surprised']] },
           { id: 'maya', x: 170, z: Z - 0.04, dir: 1, acts: [[0, 'walk'], [0.8, 'wave']], emos: [[0, 'surprised'], [1.0, happy]] }] },
  // 8 over Pip's shoulder: Mum kneels and talks
  { d: 2, set: 'park', mood: 'dusk', size: 'ots', move: 'focus', cut: 'hard', hero: 'maya', over: { id: 'pip', side: -1, emo: sad }, sub: "Cakes can be made again.",
    cast: [{ id: 'maya', x: 640, z: Z, dir: -1, acts: [[0, 'kneel']], emo: happy, talk: true }] },
  // 9 the hug: sad turns to a smile
  { d: 2, set: 'park', mood: 'dusk', size: 'medium', move: 'push', cut: 'hard', hero: 'pip', sub: "Pip held on tight.",
    pairs: [{ hug: ['pip', 'maya'], x: 540, z: Z, at: 0.15, A: { emos: [[0, sad], [1.1, happy]] }, B: { emo: happy } }] },
  // 10 the bakery: sold out (whip in)
  { d: 2, set: 'shop', size: 'wide', move: 'pan', cut: 'whip', hero: 'pip', sub: "But the bakery was sold out.",
    props: [['counter', 540, 0.42, 'SOLD OUT']],
    cast: [{ id: 'pip', x: 320, z: 0.8, dir: 1, acts: [[0, 'idle']], emos: [[0, 'surprised'], [0.8, 'scared']] },
           { id: 'maya', x: 880, z: 0.74, dir: -1, acts: [[0, 'point']], emo: 'surprised' }] },
  // 11 home: Dad has a plan (talks), the oven glows
  { d: 2, set: 'home', size: 'wide', move: 'pan', cut: 'hard', hero: 'pip', sub: "Dad had a plan.",
    props: [['table', 520, 0.45, 'bowl'], ['oven', 930, 0.4]],
    cast: [{ id: 'maya', x: 520, z: 0.62, dir: 1, acts: [[0, 'idle']], emo: happy },
           { id: 'dan', x: 780, z: Z, dir: -1, acts: [[0, 'talk']], emo: happy, talk: true },
           { id: 'pip', x: 300, z: 0.8, dir: 1, acts: [[0, 'idle']], emos: [[0, sad], [1.0, 'surprised']] }] },
  // 12 Dad points at the oven, Pip jumps (tilt down from the lamp)
  { d: 2, set: 'home', size: 'medium', move: 'tilt', cut: 'flash', hero: 'pip', sub: "Bake a brand new one!",
    props: [['oven', 960, 0.45]],
    cast: [{ id: 'dan', x: 640, z: Z, dir: 1, acts: [[0, 'point']], emo: 'laughing' },
           { id: 'pip', x: 360, z: 0.8, dir: 1, acts: [[0, 'jump'], [0.9, 'cheer']], emos: [[0, 'surprised'], [0.7, happy]] }] },
  // 13 close: Pip laughing with the new cake
  { d: 1.5, set: 'home', size: 'close', move: 'push', cut: 'hard', hero: 'pip', sub: "Pip laughed and laughed.",
    cast: [{ id: 'pip', x: 540, z: Z, dir: 1, acts: [[0, 'idle']], emo: 'laughing', hold: 'cake' }] },
  // 14 time jump
  { d: 1, card: ['THAT', 'NIGHT'], col: PAL.violet, cut: 'dip', dipCol: PAL.ink2 },
  // 15 walking to Gran's, hand in hand; Mum carries the cake (truck past the house)
  { d: 2, set: 'nightext', size: 'wide', move: 'truck', cut: 'hard', hero: 'dan', sub: "Off to Gran's house.",
    pairs: [{ hands: ['pip', 'dan'], x: 330, z: Z, acts: [[0, 'walk', { speed: 170 }]], A: { emo: happy }, B: { emo: happy } }],
    cast: [{ id: 'maya', x: 640, z: 0.66, dir: 1, acts: [[0, 'walk', { speed: 170 }]], emo: happy, hold: 'cake' }] },
  // 16 the door opens (whip in), Gran is surprised
  { d: 2, set: 'nightext', size: 'medium', move: 'push', cut: 'whip', whipDir: -1, hero: 'gran', sub: "Gran opened the door...",
    props: [['door', 600, 0.18, (t) => EZ.o3(seg(t, FILM[16].t0, FILM[16].t0 + 0.5))]],
    cast: [{ id: 'gran', x: 640, z: 0.48, dir: -1, acts: [[0, 'idle'], [0.9, 'wave']], emos: [[0, 'surprised']] },
           { id: 'pip', x: 330, z: 0.8, dir: 1, acts: [[0, 'idle']], emo: happy, hold: 'cake' }] },
  // 17 Gran's face: she laughs
  { d: 1.5, set: 'nightext', size: 'ecu', move: 'push+shake', cut: 'hard', hero: 'gran', sub: "and she laughed!",
    cast: [{ id: 'gran', x: 600, z: 0.6, dir: -1, acts: [[0, 'idle']], emo: 'laughing' }] },
  // 18 PAYOFF + ending beat: the hug at the door, Dad cheers, Mum lifts the cake; it keeps playing under the end card
  { d: 4.5, set: 'nightext', mood: 'gold', size: 'wide', move: 'pull', cut: 'flash', hero: 'pip', sub: "Happy birthday, Gran!", fx: ['HOORAY!', 1.0, 540, 640],
    props: [['door', 600, 0.18, 1]],
    pairs: [{ hug: ['pip', 'gran'], x: 560, z: Z, at: 0.1, A: { emo: 'laughing' }, B: { emo: happy } }],
    cast: [{ id: 'dan', x: 880, z: 0.62, dir: -1, acts: [[0, 'idle'], [0.6, 'cheer']], emo: 'laughing' },
           { id: 'maya', x: 230, z: 0.64, dir: 1, acts: [[0, 'idle']], emo: happy, hold: 'cake' }] },
];
let _t = 0; FILM.forEach((s) => { s.t0 = _t; _t += s.d; });   // shot start times (world() hooks and props read them)

gradeTrack([[0, 'dusk'], [9.5, 'cold', 0.6], [19.5, 'hearth', 0.6], [26, 'night', 0.5], [31.5, 'gold', 0.8]]);
storyFilm(FILM, { dur: DUR });
endCard(DUR - 2, DUR, ['The End']);
mountFilm(DUR);
