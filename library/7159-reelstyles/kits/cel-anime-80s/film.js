// =====================================================================
//  templates/story-v.js: a 35 s 9:16 STORY film, "Lost in the Neon", driven by ONE shot list (engine/story.js, STORY.md).
//  Copy to the kit root as film.js next to templates/story.html (as index.html). Edit SHOTS: one object per shot.
//  Hook (0-2 s: Kai runs scared through the neon rain) -> build (alone and crying; mum Rei searches the bridge and the park;
//  Grandma waits at home) -> turn (a noodle cook takes him in, feeds him, makes him laugh, points the way) -> payoff (mum finds him,
//  the hug, home to Grandma) -> ending beat (next morning, hand in hand; he waves at the school gate; end card from 33 s).
//  Cast: child (Kai), woman (Rei), man (Goro), elder (Grandma Fumi). Places: street, bridge, park, home, shop, school.
// =====================================================================
Object.assign(TAPE, TAPE_STRONG);   // the replayed-tape grade a phone can see

const SHOT_LIST = [
  // ---- HOOK: frame 0 is already moving
  { beat: 'hook', set: 'street', time: 'night', dur: 1.2, size: 'wide', move: 'truck', cut: 'hard',
    cast: [{ who: 'child', x: [330, 640], act: 'run', ex: 'scared' }], sub: 'Kai lost his mum' },
  { beat: 'build', set: 'street', time: 'night', setOpts: { lamps: [980] }, dur: 1.6, size: 'medium', move: 'push', cut: 'hard', screenX: 470,
    cast: [{ who: 'child', x: 560, dir: -1, act: [[0, 'scared'], [0.7, 'cry']], ex: [[0, 'scared'], [0.7, 'cry']] }], sub: 'in the neon rain' },
  { beat: 'build', set: 'street', time: 'night', dur: 1.3, size: 'close', move: 'push+shake', cut: 'hard',
    cast: [{ who: 'child', x: 520, dir: -1, act: 'cry', ex: 'cry' }], sub: 'Mum? Mum!' },
  { beat: 'build', set: 'bridge', time: 'night', dur: 2.0, size: 'wide', move: 'pan', cut: 'whip',
    cast: [{ who: 'woman', x: [700, 380], act: 'run', ex: 'scared' }], sub: 'Rei searched every street' },
  { beat: 'build', set: 'park', time: 'night', setOpts: { benchX: 760, lampX: 120 }, dur: 2.1, size: 'full', move: 'focus', cut: 'hard',
    cast: [{ who: 'woman', x: 480, dir: 1, act: [[0, 'scared'], [0.5, 'talk']], ex: [[0, 'scared'], [0.5, 'cry']], says: true }], sub: 'Kai! Where are you?' },
  { beat: 'build', set: 'home', time: 'night', setOpts: { lamp: 0.6, tableX: 820 }, dur: 2.0, size: 'full', move: 'drift', cut: 'dip',
    cast: [{ who: 'elder', x: 520, dir: -1, act: [[0, 'idle'], [0.6, 'scared']], ex: [[0, 'sad'], [0.6, 'scared']] }], sub: 'Grandma waited by the window' },
  // ---- TURN: a stranger is kind
  { beat: 'turn', set: 'shop', time: 'night', setOpts: { stools: [300] }, dur: 1.8, size: 'two', feetY: 1540, move: 'tilt', cut: 'hard',
    cast: [{ who: 'man', x: 640, dir: -1, act: [[0, 'idle'], [0.5, 'surprised']], ex: [[0, 'calm'], [0.5, 'surprised']] }, { who: 'child', x: 400, dir: 1, act: 'cry', ex: 'cry' }], sub: 'A cook saw him crying' },
  { beat: 'turn', set: 'shop', time: 'night', setOpts: { stools: [180] }, dur: 2.1, size: 'ots', move: 'push', cut: 'hard',
    cast: [{ who: 'child', x: 420, dir: 1, act: [[0, 'idle'], [0.9, 'lookup']], ex: [[0, 'sad'], [0.9, 'surprised']] }, { who: 'man', x: 700, act: 'talk' }], sub: 'Hungry, little one?' },
  { beat: 'turn', set: 'shop', time: 'night', setOpts: { stools: [400] }, dur: 1.8, size: 'two', move: 'pull', cut: 'hard',
    cast: [{ who: 'child', x: 400, dir: 1, act: 'sit', seat: 150, ex: [[0, 'sad'], [0.8, 'happy']] }, { who: 'man', x: 640, dir: -1, act: 'give', ex: 'happy' }], sub: 'Hot noodles helped' },
  { beat: 'turn', set: 'shop', time: 'night', setOpts: { stools: [380] }, dur: 1.9, size: 'medium', move: 'push', cut: 'hard',
    cast: [{ who: 'man', x: 650, dir: -1, act: [[0, 'laugh'], [0.9, 'point']], ex: [[0, 'laugh'], [0.9, 'happy']], says: true }, { who: 'child', x: 380, dir: 1, act: 'sit', seat: 150, ex: 'laugh' }], sub: 'Your mum will come' },
  { beat: 'turn', set: 'bridge', time: 'night', dur: 1.8, size: 'full', move: 'truck', cut: 'whip',
    cast: [{ who: 'woman', x: [320, 700], act: 'run', ex: 'firm' }], sub: 'Rei saw the noodle sign' },
  // ---- PAYOFF
  { beat: 'payoff', set: 'street', time: 'night', setOpts: { lamps: [-80] }, dur: 2.0, size: 'two', move: 'pull', cut: 'smash',
    cast: [{ who: 'woman', x: 700, dir: -1, act: [[0, 'surprised'], [0.8, 'run']], ex: 'surprised' }, { who: 'child', x: [300, 470], act: 'run', ex: 'happy' }], sub: 'MUM!' },
  { beat: 'payoff', set: 'street', time: 'night', dur: 1.2, size: 'close', move: 'push', cut: 'hard',
    cast: [{ who: 'woman', x: 560, dir: -1, act: 'idle', ex: [[0, 'cry'], [0.6, 'happy']], says: true }], sub: 'Kai!' },
  { beat: 'payoff', set: 'street', time: 'night', setOpts: { lamps: [960] }, dur: 2.2, size: 'two', lead: 1, move: 'pull+shake', cut: 'flash',
    cast: [{ who: 'woman', x: 615, dir: -1, act: 'hug', with: 1, ex: [[0, 'cry'], [1.2, 'happy']] }, { who: 'child', x: 445, dir: 1, act: 'hug', with: 0, ex: [[0, 'cry'], [1.0, 'laugh']] }], sub: 'She held him tight' },
  { beat: 'payoff', set: 'home', time: 'night', setOpts: { lamp: 1, tableX: 900 }, dur: 2.0, size: 'two', move: 'drift', cut: 'dip',
    cast: [{ who: 'elder', x: 640, dir: -1, act: [[0, 'surprised'], [0.6, 'laugh']], ex: [[0, 'surprised'], [0.6, 'laugh']] }, { who: 'child', x: 420, dir: 1, act: 'wave', ex: 'laugh' }], sub: 'Grandma laughed and cried' },
  // ---- ENDING BEAT: next morning, the last picture keeps moving under the end card
  { beat: 'end', set: 'park', time: 'dawn', dur: 2.6, size: 'wide', move: 'truck', cut: 'time', card: 'NEXT MORNING',
    cast: [{ who: 'woman', x: [260, 520], act: 'hands', with: 1, ex: 'happy' }, { who: 'child', x: [380, 640], act: 'hands', with: 0, ex: 'happy' }], sub: 'Hand in hand' },
  { beat: 'end', set: 'school', time: 'day', dur: 2.6, size: 'wide', move: 'pull', cut: 'hard',
    cast: [{ who: 'child', x: 640, dir: -1, act: 'wave', ex: 'laugh' }, { who: 'woman', x: 380, dir: 1, act: 'wave', ex: 'happy' }], sub: 'Bye, Mum!' },
  { beat: 'end', set: 'school', time: 'day', dur: 2.8, size: 'close', move: 'push', cut: 'hard',   // a new picture (never one framing on 3 seconds): his face to end on
    cast: [{ who: 'child', x: 560, dir: -1, act: [[0, 'laugh'], [1.4, 'lookup']], ex: [[0, 'laugh'], [1.4, 'happy']] }], sub: 'He never got lost again' },
];

const DUR = storyFilm(SHOT_LIST, { end: ['Made with', 'ReelStyles'] });   // { words: WORDS } when a voice track has word timings
mountFilm(DUR);
