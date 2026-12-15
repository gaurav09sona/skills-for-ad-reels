// =====================================================================
//  templates/story-v.js: a 35 s 9:16 STORY film driven by one SHOT LIST ("Nana's Big Guess").
//    cp templates/story.html index.html && cp templates/story-v.js film.js && cp templates/story-words.js words.js
//  Every shot names: a set (place), its cast with an action + an emotion, a shot size, a camera move, the cut into it.
//  Shape (STORY.md): hook in the first 2 s (action under way + the premise said) → build (practice, a failed try, a small win)
//  → turn (the night before: tears) → action (the final round, she freezes, the card) → payoff (the reveal, the hug) → ending beat.
//  Framing (owner 12-11): wide / mwide carry the film (whole figures 27-42% of the height, the place around them);
//  close + ecu are 3 single beats (13% of the film). A new picture every <= 2 s (every shot 1.4-1.9 s).
//  Subtitles: WORDS (words.js) → one line of up to 3 words in the band above the heads, the spoken word on the accent plate.
//  DUR = the sum of the shot lengths = data-duration in index.html.
// =====================================================================
const CARD_CAT = { kind: 'card', item: 'cat', sil: true, g: ['#46E39B', '#17A6D6'] };
const CARD_ELE = { kind: 'card', item: 'elephant', sil: true, g: ['#5C9BFF', '#9457FF'] };
const SHOTS = [
  // ---- HOOK: Pip bursts in with the letter, Nana jumps
  { len: 1.8, set: 'home', tod: 'day', size: 'wide', move: 'push', cut: 'hard', focus: 1, sx: 720,
    cast: [{ who: 'pip', x: 250, x1: 450, dur: 1.0, act: [[0, 'run'], [1.0, 'show']], face: 'happy', talk: [[0, 1], [1.7, 0]], prop: { kind: 'letter' } },
           { who: 'jo', x: 820, seat: true, act: [[0, 'sit'], [0.9, 'shrug']], face: [[0, 'calm'], [0.8, 'surprised']], dir: -1 }] },
  { len: 1.6, set: 'home', tod: 'day', size: 'close', move: 'push', cut: 'hard', focus: 0, sx: 620,
    cast: [{ who: 'jo', x: 820, seat: true, act: [[0, 'sit'], [0.5, 'shrug']], face: [[0, 'surprised'], [0.6, 'scared']], talk: [[0.1, 1], [1.5, 0]], dir: -1 }] },
  // ---- BUILD: the practice cards
  { len: 1.8, set: 'school', tod: 'day', size: 'mwide', move: 'truck', cut: 'whip', focus: 0,
    cast: [{ who: 'pip', x: 540, act: [[0, 'think'], [0.7, 'show']], face: [[0, 'calm'], [0.6, 'happy']], prop: CARD_CAT }] },
  { len: 1.8, set: 'park', tod: 'day', size: 'mwide', move: 'pan', cut: 'hard', focus: 0, sx: 330,
    cast: [{ who: 'jo', x: 360, seat: true, act: [[0, 'think'], [0.9, 'shrug']], face: [[0, 'calm'], [0.9, 'surprised']], talk: [[0.85, 1], [1.75, 0]] },
           { who: 'pip', x: 690, act: 'show', face: 'happy', talk: [[0, 1], [0.7, 0]], prop: CARD_CAT, dir: -1 }] },
  { len: 1.6, set: 'park', tod: 'day', size: 'ots', ots: 1, move: 'push', cut: 'hard', focus: 0, sx: 640,
    cast: [{ who: 'pip', x: 760, act: 'laugh', face: 'laugh', prop: CARD_CAT, dir: -1, talk: [[0, 0.6]] },
           { who: 'jo', x: 360, seat: true, act: 'shrug', face: 'sad', side: -1 }] },
  { len: 1.8, set: 'street', tod: 'day', size: 'wide', move: 'truck', cut: 'whip', focus: 0, follow: true, sx: 420,
    cast: [{ who: 'jo', x: 200, x1: 470, act: 'walk', face: 'happy', ease: (k) => k },
           { who: 'pip', x: 380, x1: 690, dur: 1.0, act: [[0, 'run'], [1.0, 'point']], face: 'happy' }] },
  { len: 1.8, set: 'bus', tod: 'dusk', size: 'wide', move: 'shake', cut: 'hard', focus: 0, sx: 355,
    cast: [{ who: 'jo', x: 330, y: 1600, seat: true, act: [[0, 'think'], [0.85, 'point']], face: [[0, 'calm'], [0.85, 'surprised'], [1.4, 'happy']], talk: [[0.85, 1], [1.4, 0]] },
           { who: 'pip', x: 700, y: 1600, seat: true, act: [[0, 'show'], [1.4, 'cheer']], face: [[0, 'calm'], [1.4, 'laugh']], prop: CARD_ELE, dir: -1 }] },
  // ---- TURN: the night before
  { len: 1.9, set: 'porch', tod: 'night', size: 'wide', move: 'push', cut: 'card', card: 'THE NIGHT BEFORE', focus: 0, fy: 1610,
    cast: [{ who: 'jo', x: 540, seat: true, act: 'cry', face: 'sad' }] },
  { len: 1.6, set: 'porch', tod: 'night', size: 'close', move: 'focus', cut: 'hard', focus: 0,
    cast: [{ who: 'jo', x: 540, seat: true, act: 'idle', face: 'sad', talk: [[0.1, 1], [1.4, 0]], look: 0.6 }] },
  { len: 1.8, set: 'porch', tod: 'night', size: 'mwide', move: 'truck', cut: 'hard', focus: 0, sx: 400,
    cast: [{ who: 'jo', x: 400, seat: true, act: 'hands', partner: 690, face: [[0, 'sad'], [1.0, 'happy']] },
           { who: 'pip', x: 690, seat: true, act: 'hands', partner: 400, dir: -1, face: 'happy', talk: [[0.1, 1], [1.6, 0]] }] },
  { len: 1.7, set: 'porch', tod: 'night', size: 'wide', move: 'pull', cut: 'hard', focus: 0,
    cast: [{ who: 'jo', x: 470, act: 'hug', face: 'happy', talk: [[0.2, 0]] },
           { who: 'pip', x: 640, act: 'hug', face: 'happy', dir: -1, talk: [[0.2, 1], [1.0, 0]] }] },
  // ---- ACTION: the final round
  { len: 1.8, set: 'studio', size: 'wide', move: 'push', cut: 'smash', band: 'hard', focus: 0, screen: { item: 'elephant', band: 'hard' },
    cast: [{ who: 'rosa', x: 600, act: [[0, 'wave'], [0.9, 'talk']], face: 'happy', talk: [[0.1, 1], [1.2, 0]], prop: { kind: 'mic' } }] },
  { len: 1.8, set: 'studio', size: 'mwide', move: 'shake', cut: 'hard', band: 'hard', focus: 0, sx: 230, screen: { item: 'elephant', band: 'hard', ring: [0, 3.4] },
    cast: [{ who: 'jo', x: 250, act: 'scared', face: 'scared', look: 0.8 }] },
  { len: 1.4, set: 'studio', size: 'ecu', move: 'push', cut: 'hard', band: 'hard', focus: 0, screen: { item: 'elephant', band: 'hard', ring: [-1.8, 1.6] },
    cast: [{ who: 'jo', x: 250, act: 'scared', face: 'scared', look: 0.9 }] },
  { len: 1.8, set: 'studio', size: 'wide', move: 'push', cut: 'whip', band: 'hard', focus: 0, sx: 320, screen: { item: 'elephant', band: 'hard', ring: [-3.2, 0.2] },
    cast: [{ who: 'pip', x: 320, act: [[0, 'jump'], [0.6, 'show']], face: 'happy', prop: CARD_ELE },
           { who: 'sam', x: 600, act: 'cheer', face: 'happy', dir: -1 }] },
  // ---- PAYOFF
  { len: 1.7, set: 'studio', size: 'wide', move: 'push', cut: 'match', band: 'hard', focus: 0, sx: 320, screen: { item: 'elephant', band: 'hard', reveal: 0.55 },
    cast: [{ who: 'jo', x: 320, act: 'point', face: [[0, 'surprised'], [0.6, 'happy']], talk: [[0.1, 1], [0.95, 0]] }] },
  { len: 1.8, set: 'studio', size: 'wide', move: 'pull', cut: 'flash', band: 'hard', focus: 0, sx: 360, confetti: 0, screen: { item: 'elephant', band: 'hard', reveal: -2 },
    cast: [{ who: 'jo', x: 360, act: 'cheer', face: 'laugh' },
           { who: 'rosa', x: 760, act: [[0, 'cheer'], [1.0, 'talk']], face: 'happy', dir: -1, prop: { kind: 'mic' }, talk: [[0.1, 1], [0.8, 0]] }] },
  { len: 1.8, set: 'studio', size: 'mwide', move: 'pull', cut: 'hard', band: 'hard', focus: 0, sx: 400, confetti: -1.8, screen: { item: 'elephant', band: 'hard', reveal: -4 },
    cast: [{ who: 'jo', x: 430, act: [[0, 'cheer'], [0.7, 'hug']], face: 'laugh', front: true },
           { who: 'pip', x: 760, x1: 610, dur: 0.6, act: [[0, 'run'], [0.6, 'hug']], face: 'happy', dir: -1 }] },
  // ---- ENDING BEAT: home, asleep, the trophy
  { len: 1.8, set: 'home', tod: 'night', size: 'wide', move: 'push', cut: 'dip', focus: 0, sx: 480, fy: 1610,
    cast: [{ who: 'jo', x: 420, seat: true, act: 'sleep', face: 'happy', prop: { kind: 'trophy' } },
           { who: 'pip', x: 700, seat: true, act: 'sleep', face: 'happy', dir: -1 }] },
  { len: 1.9, set: 'home', tod: 'night', size: 'mwide', move: 'pan', cut: 'hard', focus: 0, sx: 420, fy: 1640,
    cast: [{ who: 'jo', x: 420, seat: true, act: 'sleep', face: 'happy', prop: { kind: 'trophy' } },
           { who: 'pip', x: 700, seat: true, act: 'sleep', face: 'happy', dir: -1 }] },
];
const DUR = storyFilm(SHOTS, { words: WORDS });   // 35
endCard(DUR - 2, DUR, ['The End']);
mountFilm(DUR);
