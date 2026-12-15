// story-v.js: the STORY PACK demo (36 s, 1080x1920): "Ben's first text". Copy with templates/story.html as index.html + film.js.
// The whole film is the SHOT LIST below: one line of intent per shot, the engine (engine/story.js) does camera, cuts,
// light, acting (characters/cast.js), places (sets/places.js) and word-level subtitles. STORY.md explains every field.
//
// Shot fields: d (seconds) · set (living street park school porch bus kitchen) · opts (flip, night, open, view, board)
//   · grade (night dread dawn day warm neon; to = turn into it) · cast [{ who, x, dir, do, face, talk, seat, phone }]
//   · hero (who the camera frames) · size (wide full medium close ecu ots) · frame (l c r) · move (push pull pan tilt truck
//   follow shake focus, joined with +) · cut (hard match whip smash flash dip; card shots are time jumps) · sub (the spoken line)
//   · chat { name, initial, color, typing, msgs: [{ text, from, at, read }] } (the frosted glass chat slab) · fg (false = no lit phone
//   in the foreground; fgSide 1|-1) · insert { msgs, typing } (the phone close-up) · card { lines, time, note } (lock-screen time jump)
// Acting times inside a shot are seconds from the shot start: do: [[0, 'walk', { to: 300 }], [1.2, 'idle']].
// Story beats: hook (0-2 s: Ben already fighting the phone) · build (he fails, Lia waits) · turn (one more try, sent)
// · payoff (he comes in person, the hug) · ending beat (next day, his first real text).
const LIA = { name: 'Lia', initial: 'L', color: '#7BE0C3' }, OPA = { name: 'Opa Ben', initial: 'B', color: '#FFC857' };
const STORY = {
  dur: 36,
  // words: [{ word, start, end }, ...]   paste Whisper / ElevenLabs word timings here when you have a voice track (STORY.md step 6)
  shots: [
    // HOOK: frame 0 mid-action (Ben stabbing at the phone, Lia's texts already on the glass), the premise in the band
    { d: 1.5, set: 'school', grade: 'day', hero: 'ben', size: 'wide', frame: 'r', move: 'push+shake', cut: 'hard', sub: 'Ben is 81. Texting beats him.',
      chat: { ...LIA, msgs: [{ from: 'them', text: 'Opa, text me back!' }, { from: 'me', text: 'hrllo lai', at: 0.7 }] },
      cast: [{ who: 'sam', x: -330, dir: 1, do: 'point', face: 'happy', talk: true }, { who: 'ben', x: 60, dir: -1, do: 'type', face: [[0, 'angry']] }] },
    { d: 1.4, set: 'school', opts: { board: ' ', board2: ' ' }, grade: 'day', hero: 'ben', size: 'ecu', cut: 'smash', move: 'push', sub: 'Every try goes wrong.',
      insert: { name: 'Lia', initial: 'L', history: [{ from: 'them', text: 'Opa, text me back!' }, { from: 'me', text: 'hrllo lai' }], msgs: [{ from: 'me', text: 'jjjk??', at: 0.15 }, { from: 'me', text: 'kkk', at: 0.8 }] },
      cast: [{ who: 'ben', x: -160, dir: 1, do: 'type', face: 'angry' }] },
    { d: 1.4, set: 'school', grade: 'day', hero: 'ben', size: 'full', frame: 'l', move: 'pull', cut: 'hard', sub: 'He gives up',
      cast: [{ who: 'ben', x: -300, dir: 1, do: [[0, 'phone'], [0.45, 'slump']], face: [[0, 'angry'], [0.45, 'sad']] }, { who: 'sam', x: -60, dir: -1, do: [[0, 'idle'], [0.6, 'wave']], face: 'surprised' }] },
    { d: 1.5, set: 'street', grade: 'dawn', hero: 'ben', size: 'wide', move: 'follow', cut: 'whip', sub: 'and walks home alone.',
      cast: [{ who: 'ben', x: -420, dir: 1, do: [[0, 'walk', { to: 60 }]], face: 'sad' }] },
    { d: 1.5, set: 'street', opts: { flip: true }, grade: 'dawn', hero: 'sam', size: 'wide', frame: 'r', move: 'tilt', amt2: 160, cut: 'hard', sub: 'He trips on the kerb.',
      cast: [{ who: 'sam', x: 260, dir: -1, do: [[0, 'idle'], [0.5, 'point']], face: [[0, 'neutral'], [0.4, 'surprised']] }, { who: 'ben', x: -40, dir: -1, do: [[0, 'walk', { to: -100 }], [0.25, 'fall'], [0.95, 'getup']], face: [[0, 'sad'], [0.25, 'scared']] }] },
    // BUILD: the other side of the chat
    { d: 1.3, card: { lines: ['THAT NIGHT'], time: '21:47', note: 'Lia: are you there?' }, cut: 'card' },
    { d: 1.6, set: 'living', grade: 'night', hero: 'lia', size: 'wide', frame: 'l', move: 'truck', amt2: 90, cut: 'hard', sub: 'Lia waits for Opa.',
      chat: { ...OPA, w: 540, dx: -180, msgs: [{ from: 'me', text: 'are you there?' }, { from: 'me', text: 'Opa??', at: 0.6 }] },
      cast: [{ who: 'lia', x: 40, dir: 1, seat: -200, do: [[0, 'sit'], [0.1, 'phone']], face: 'sad' }, { who: 'ana', x: 400, dir: -1, do: 'idle', face: 'sad' }] },
    { d: 1.5, set: 'living', opts: { flip: true }, grade: 'night', to: 'dread', hero: 'lia', size: 'medium', frame: 'r', move: 'push+focus', cut: 'hard', sub: 'No text. Again.',
      cast: [{ who: 'lia', x: -160, dir: -1, seat: -200, do: [[0, 'sit'], [0.1, 'slump']], face: 'sad' }] },
    // TURN: one more try
    { d: 1.6, set: 'kitchen', grade: 'night', hero: 'ben', size: 'wide', frame: 'l', move: 'pull', cut: 'dip', dip: '#323C66', sub: 'Ben tries once more.',
      chat: { ...LIA, typing: [0, 1.6], msgs: [{ from: 'them', text: 'night Opa' }] },
      cast: [{ who: 'ben', x: -260, dir: 1, seat: -190, do: [[0, 'sit'], [0.1, 'type']], face: [[0, 'scared'], [1.0, 'surprised']] }] },
    { d: 1.4, set: 'kitchen', grade: 'warm', hero: 'ben', size: 'ecu', move: 'push', cut: 'smash', sub: 'Sent!',
      insert: { name: 'Lia', initial: 'L', history: [{ from: 'them', text: 'Opa, text me back!' }, { from: 'me', text: 'jjjk??' }, { from: 'them', text: 'night Opa' }], msgs: [{ from: 'me', text: 'I AM COMING', at: 0.25 }], typing: [0, 0.25] },
      cast: [{ who: 'ben', x: -260, dir: 1, do: 'type', face: 'happy' }] },
    { d: 1.5, set: 'living', grade: 'night', to: 'warm', hero: 'lia', size: 'full', frame: 'l', move: 'push', cut: 'hard', sub: 'Lia reads it.',
      chat: { ...OPA, msgs: [{ from: 'them', text: 'I AM COMING', at: 0.1 }] },
      cast: [{ who: 'lia', x: 90, dir: 1, seat: -200, do: [[0, 'phone'], [0.6, 'stand'], [1.0, 'cheer']], face: [[0, 'surprised'], [0.7, 'laughing']] }] },
    // PAYOFF: he comes in person
    { d: 1.4, set: 'kitchen', opts: { flip: true }, grade: 'warm', hero: 'ben', size: 'wide', frame: 'r', move: 'truck', way: -1, cut: 'whip', sub: 'He grabs his cap',
      cast: [{ who: 'ben', x: 260, dir: -1, do: [[0, 'run', { to: -40 }]], face: 'laughing' }] },
    { d: 1.5, set: 'street', opts: { night: true }, grade: 'night', hero: 'ben', size: 'wide', move: 'follow', cut: 'hard', sub: 'and runs for the bus.',
      cast: [{ who: 'ben', x: -380, dir: 1, do: [[0, 'run', { to: 160 }]], face: 'happy' }] },
    { d: 1.5, set: 'bus', grade: 'night', hero: 'ben', size: 'wide', frame: 'l', move: 'pan', cut: 'hard', sub: 'Bus 12.',
      chat: { ...LIA, msgs: [{ from: 'me', text: 'bus 12 !!', at: 0.3 }] },
      cast: [{ who: 'ben', x: -200, dir: 1, seat: -190, do: [[0, 'sit'], [0.1, 'type']], face: [[0, 'happy'], [0.9, 'laughing']] }] },
    { d: 1.4, set: 'bus', opts: { flip: true }, grade: 'night', hero: 'ben', size: 'medium', frame: 'r', move: 'push+shake', cut: 'hard', sub: 'Nine long stops.',
      cast: [{ who: 'ben', x: 200, dir: -1, seat: -190, do: [[0, 'sit'], [0.1, 'phone']], face: [[0, 'scared'], [0.8, 'surprised']] }] },
    { d: 1.6, set: 'porch', grade: 'night', hero: 'lia', size: 'wide', frame: 360, move: 'truck', amt2: 80, cut: 'hard', opts: { open: 1 }, sub: 'Lia runs out.',
      cast: [{ who: 'lia', x: -260, dir: 1, do: [[0, 'run', { to: -60 }], [0.8, 'idle']], face: 'laughing' }, { who: 'ben', x: 110, dir: -1, do: [[0, 'walk', { to: 60 }], [0.8, 'wave']], face: 'happy' }] },
    { d: 1.6, set: 'porch', grade: 'warm', hero: 'lia', size: 'full', frame: 'c', move: 'push', cut: 'match', opts: { open: 1 }, sub: 'Opa!', fgSide: -1,
      cast: [{ who: 'lia', x: 40, dir: 1, do: 'hug', face: 'laughing' }, { who: 'ben', x: 200, dir: -1, do: 'hug', face: 'sad' }] },
    { d: 1.4, set: 'porch', opts: { open: 1, flip: true }, grade: 'warm', hero: 'ana', size: 'wide', frame: 'r', move: 'pull', cut: 'flash', sub: 'Happy tears.',
      cast: [{ who: 'ana', x: 260, dir: -1, do: [[0, 'idle'], [0.3, 'wave']], face: 'sad' }, { who: 'lia', x: -170, dir: 1, do: 'hold', face: 'laughing' }, { who: 'ben', x: -30, dir: -1, do: 'hold', face: 'laughing' }] },
    // ENDING BEAT: next day, the lesson goes the other way
    { d: 1.3, card: { lines: ['NEXT DAY'], time: '10:05', note: 'Lia: lesson 2 :)', hi: '#7BE0C3' }, cut: 'card' },
    { d: 1.6, set: 'park', grade: 'day', hero: 'ben', size: 'wide', move: 'tilt', cut: 'hard', sub: 'Now Lia teaches him.',
      cast: [{ who: 'ben', x: 40, dir: 1, seat: -160, do: [[0, 'sit'], [0.1, 'phone']], face: [[0, 'surprised'], [1.0, 'laughing']] },
             { who: 'lia', x: 330, dir: -1, seat: -160, do: [[0, 'sit'], [0.3, 'point']], face: 'happy', talk: [[0.2, 1.4]] }] },
    { d: 1.5, set: 'park', opts: { flip: true }, grade: 'day', hero: 'ben', size: 'full', frame: 'l', move: 'push', cut: 'hard', sub: 'Lesson two: emojis.',
      chat: { ...LIA, msgs: [{ from: 'them', text: 'try a heart <3' }] },
      cast: [{ who: 'ben', x: -60, dir: 1, do: [[0, 'type']], face: [[0, 'scared'], [0.8, 'laughing']] }, { who: 'lia', x: 230, dir: -1, do: 'point', face: 'laughing', talk: true }] },
    { d: 1.6, set: 'park', grade: 'dawn', to: 'warm', hero: 'ben', size: 'wide', frame: 'l', move: 'truck', cut: 'dip', dip: '#FFC857', sub: 'His first text:',
      chat: { ...LIA, msgs: [{ from: 'me', text: 'love you Lia <3', at: 0.3, read: true }] },
      cast: [{ who: 'ben', x: -150, dir: 1, do: [[0, 'phone']], face: 'happy' }, { who: 'lia', x: 120, dir: -1, do: [[0, 'idle']], face: [[0, 'surprised'], [0.8, 'laughing']] }] },
    { d: 1.4, set: 'park', opts: { flip: true }, grade: 'warm', hero: 'ben', size: 'full', frame: 'c', move: 'push', cut: 'hard', sub: 'love you, Lia.',
      cast: [{ who: 'lia', x: -60, dir: 1, do: [[0, 'cheer']], face: 'laughing' }, { who: 'ben', x: 150, dir: -1, do: 'wave', face: 'laughing' }] },
    // the last 2 s carry the end card: no subtitle, no chat, a bright place, the pair still acting
    { d: 2.0, set: 'park', grade: 'day', hero: 'ben', size: 'wide', move: 'pull+truck', amt: 0.2, cut: 'hard', fg: false,
      cast: [{ who: 'ben', x: -130, dir: 1, do: [[0, 'walk', { to: -40 }], [0.6, 'hold']], face: 'happy' }, { who: 'lia', x: 160, dir: -1, do: [[0, 'cheer']], face: 'laughing' }] },
  ],
};
STORY.dur = STORY.shots.reduce((a, s) => a + s.d, 0);
const DUR = Math.round(STORY.dur * 100) / 100;
endCard(DUR - 2, DUR, ['Made by Claude Code', 'No video model']);
STORYE.mount(STORY);
