// =====================================================================
//  templates/story-v.js: a 35 s 9:16 STORY film, "The Lantern", driven by ONE shot list (engine/story.js, STORY.md).
//  Copy to the kit root as film.js next to templates/story.html (as index.html). Edit the SHOTS: one line of data per shot.
//  Hook (0-2 s: the lights die, Mia jumps) → build (Grandpa brings his lantern, they walk out, laugh under the stars) →
//  turn (20 years later: a call, Grandpa alone in a blackout, she runs, cries on the bus, runs to his door) → payoff (she walks in with the light,
//  his face, the hug) → ending beat (both on the porch, the lantern up; end card from 33 s).
//  Cast: child (Mia at 7), elder (Grandpa Abe), woman (Mia grown up). Places: home, yard, park, street, bus.
//  Every shot names a set, the cast with an act and a face, a size, a camera move, the cut into it and its words.
// =====================================================================
const flick = (L) => (L < 0.42 ? 0.55 + 0.45 * (Math.sin(L * 61) > -0.2 ? 1 : 0) * (Math.sin(L * 23) > -0.5 ? 1 : 0.2) : 0.12);   // the lamp dies
const open = (t0 = 0, t1 = 0.5) => (L) => EZ.o3(seg(L, t0, t1));
// the lantern standing on the bench between them (a prop on the subject plane; it is the light of the shot)
const benchLantern = (x) => (L, gy) => { lightAt(x, gy - 62 - 30, { r: 420, a: 1, color: '#ffc65a', key: true }); pool(x, gy, 300, 0.8, '#ffc65a'); lantern(x, gy - 62 - 71, 1, { light: false }); };
const tableLantern = (x) => (L, gy) => { lightAt(x, gy - 100 - 30, { r: 420, a: 1, color: '#ffc65a', key: true }); pool(x, gy, 320, 0.8, '#ffc65a'); lantern(x, gy - 100 - 71, 1, { light: false }); };

const SHOTS = [
  // ---- HOOK: frame 0 is already moving (the lamp flickers, Mia mid-step), the premise in the first words
  { beat: 'hook', set: 'home', time: 'night', setOpts: { lamp: flick, chairX: 780 }, dur: 1.6, size: 'full', screenX: 470, move: 'shake', cut: 'hard',
    cast: [{ who: 'child', x: [340, 440], move: [0, 0.55], act: [[0, 'walk'], [0.55, 'scared']], ex: [[0, 'calm'], [0.55, 'scared']] }],
    sub: 'The lights went out' },
  { beat: 'build', set: 'home', time: 'night', setOpts: { lamp: 0.12, tableX: 160, chairX: 760 }, dur: 1.5, size: 'medium', screenX: 560, move: 'push', cut: 'hard',
    cast: [{ who: 'child', x: 360, dir: 1, act: [[0, 'scared'], [0.5, 'crouch']], ex: [[0, 'scared'], [0.5, 'cry']] }],
    sub: 'Mia was scared' },
  { beat: 'build', set: 'home', time: 'night', setOpts: { lamp: 0.12, doorX: 660, door: open(0, 0.5), doorLight: open(0, 0.5), chairX: 1150 }, dur: 2.2, size: 'medium', feetY: 1560, move: [CAM.pan(-60, 0)], cut: 'hard',
    cast: [{ who: 'elder', x: [660, 590], move: [0.4, 2.2], act: 'walk', hold: 'lantern', ex: 'happy' }, { who: 'child', x: 470, dir: 1, act: [[0, 'crouch'], [1.0, 'lookup']], ex: [[0, 'cry'], [1.1, 'surprised']] }],
    sub: 'Then Grandpa came' },
  { beat: 'build', set: 'home', time: 'ember', setOpts: { lamp: 0.12, doorX: 860, door: 1, doorLight: 1, chairX: 1150 }, dur: 1.8, size: 'ots', move: 'push', cut: 'hard',
    cast: [{ who: 'elder', x: 560, dir: -1, act: [[0, 'kneel'], [0.6, 'give']], legs: 'kneel', hold: 'lantern', ex: 'happy', says: true }, { who: 'child', x: 420, dir: 1, act: 'idle', ex: 'sad' }],
    sub: 'Take my light, Mia' },
  { beat: 'build', set: 'home', time: 'ember', setOpts: { lamp: 0.12, tableX: 150, doorX: 1000, chairX: 800 }, dur: 1.6, size: 'medium', screenX: 500, move: 'pull', cut: 'hard',
    cast: [{ who: 'child', x: 470, dir: 1, act: [[0, 'hold'], [0.6, 'lookup']], hold: 'lantern', ex: [[0, 'surprised'], [0.6, 'happy']] }],
    sub: 'The dark was gone' },
  { beat: 'build', set: 'yard', time: 'night', setOpts: { lamp: 0.6, door: 1, doorLight: 1 }, dur: 2.0, size: 'wide', move: 'truck', cut: 'match',
    cast: [{ who: 'elder', x: [240, 420], act: 'hands', with: 1, ex: 'happy' }, { who: 'child', x: [340, 520], act: 'hands', with: 0, hold: 'lantern', holdHand: 1, ex: 'happy' }],
    sub: 'They walked into the night' },
  { beat: 'build', set: 'park', time: 'night', setOpts: { benchX: 505, lampX: 800, treeX: -260 }, dur: 1.9, size: 'two', move: 'pull', cut: 'whip',
    props: benchLantern(505),
    cast: [{ who: 'elder', x: 445, dir: 1, seat: 62, act: [[0, 'idle'], [0.3, 'pointup']], ex: 'happy', says: true }, { who: 'child', x: 568, dir: -1, seat: 62, act: [[0, 'idle'], [0.9, 'lookup']], ex: [[0, 'calm'], [0.9, 'surprised']] }],
    sub: 'Nothing to fear,' },
  { beat: 'build', set: 'park', time: 'night', setOpts: { benchX: 505, lampX: 160, treeX: 900, pondX: 200 }, dur: 1.4, size: 'full', feetY: 1580, screenX: 470, move: 'tilt', cut: 'hard',
    props: benchLantern(505),
    cast: [{ who: 'child', x: 568, dir: -1, seat: 62, act: [[0, 'lookup'], [0.5, 'laugh']], ex: [[0, 'happy'], [0.5, 'laugh']] }, { who: 'elder', x: 445, dir: 1, seat: 62, act: 'laugh', ex: 'laugh' }],
    sub: 'he said' },
  // ---- TURN: years later, the call
  { beat: 'turn', set: 'street', time: 'day', setOpts: { stopX: 780, benchX: 200 }, dur: 2.4, size: 'full', move: 'truck', cut: 'time', card: '20 years later',
    cast: [{ who: 'woman', x: [380, 560], act: 'walk', hold: 'phone', ex: [[0, 'calm'], [1.6, 'sad']], says: true }],
    sub: 'Then a call' },
  { beat: 'turn', set: 'street', time: 'day', setOpts: { stopX: 260, benchX: 800, binX: 120 }, dur: 1.5, size: 'medium', move: 'push+shake', cut: 'smash',
    cast: [{ who: 'woman', x: 520, dir: -1, act: 'scared', hold: 'phone', ex: 'scared' }],
    sub: "Grandpa's lights are out" },
  { beat: 'turn', set: 'street', time: 'dusk', setOpts: { stopX: 760, benchX: 140, lamps: [{ x: 420, on: 1 }], air: 'rain' }, dur: 2.0, size: 'wide', move: 'truck', cut: 'whip',
    cast: [{ who: 'woman', x: [320, 640], act: 'run', ex: 'firm' }],
    sub: 'She ran for the last bus' },
  { beat: 'turn', set: 'bus', time: 'sad', setOpts: { seats: [300, 560, 820] }, dur: 1.9, size: 'medium', move: 'focus', cut: 'dip',
    cast: [{ who: 'woman', x: 545, dir: -1, seat: 58, act: [[0, 'hold'], [0.9, 'lookup']], hold: 'lantern', lit: 0, ex: [[0, 'sad'], [0.9, 'cry']] }],
    sub: 'Holding his old lantern' },
  { beat: 'turn', set: 'home', time: 'night', setOpts: { lamp: 0, chairX: 590, chairDir: 1, doorX: 920, tableX: 180 }, dur: 1.8, size: 'full', feetY: 1580, move: 'tilt', cut: 'hard',
    cast: [{ who: 'elder', x: 604, dir: 1, seat: 58, act: [[0, 'idle'], [0.9, 'cry']], ex: [[0, 'sad'], [0.9, 'cry']] }],
    sub: 'Grandpa sat alone in the dark' },
  { beat: 'turn', set: 'yard', time: 'night', setOpts: { lamp: 0, windowLit: 0, door: 0 }, dur: 1.7, size: 'wide', move: 'truck', cut: 'whip',
    cast: [{ who: 'woman', x: [640, 340], act: 'run', hold: 'lantern', ex: 'firm' }],
    sub: 'She ran to his door' },
  // ---- PAYOFF
  { beat: 'payoff', set: 'home', time: 'ember', setOpts: { lamp: 0, chairX: 586, chairDir: 1, doorX: 800, door: open(0, 0.4), doorLight: open(0, 0.4) }, dur: 2.0, size: 'two', move: 'drift', cut: 'flash',
    cast: [{ who: 'woman', x: [800, 720], move: [0.2, 1.6], act: 'walk', dir: -1, hold: 'lantern', ex: 'happy' }, { who: 'elder', x: 600, dir: 1, seat: 58, act: [[0, 'idle'], [0.9, 'lookup']], ex: [[0, 'sad'], [0.9, 'surprised']] }],
    sub: 'She brought the light back' },
  { beat: 'payoff', set: 'home', time: 'ember', setOpts: { lamp: 0.5, chairX: 600, chairDir: 1, doorX: 1050, tableX: 200 }, dur: 1.5, size: 'close', screenX: 560, move: 'push', cut: 'hard',
    cast: [{ who: 'elder', x: 614, dir: 1, seat: 58, act: [[0, 'lookup'], [0.7, 'give']], ex: [[0, 'cry'], [0.7, 'happy']], says: true }],
    sub: 'My little Mia' },
  { beat: 'payoff', set: 'home', time: 'ember', setOpts: { lamp: 0.5, tableX: 330, chairX: 1150, doorX: 1050 }, dur: 2.2, size: 'two', move: 'pull', cut: 'hard',
    props: tableLantern(330),
    cast: [{ who: 'elder', x: 530, dir: 1, act: [[0, 'idle'], [0.2, 'hug']], with: 1, ex: 'happy' }, { who: 'woman', x: 655, dir: -1, act: [[0, 'idle'], [0.2, 'hug']], with: 0, ex: [[0, 'happy'], [1.0, 'laugh']] }],
    sub: 'He taught her not to fear' },
  // ---- ENDING BEAT: the last picture keeps moving under the end card
  { beat: 'end', set: 'yard', time: 'gold', setOpts: { lamp: 0.5, windowLit: 1, door: 1, doorLight: 0.6 }, dur: 4.0, size: 'wide', move: 'pull', cut: 'dip',
    cast: [{ who: 'elder', x: 430, dir: 1, act: [[0, 'idle'], [0.6, 'pointup']], ex: 'happy' }, { who: 'woman', x: 540, dir: -1, act: [[0, 'hold'], [1.4, 'wave']], hold: 'lantern', holdHand: 1, ex: 'happy' }],
    sub: 'Now she carries the light' },
];

const DUR = storyFilm(SHOTS, { end: ['The End'] });   // words: WORDS (tools/words.mjs) for a voice track
mountFilm(DUR);
