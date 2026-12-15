// =====================================================================
//  templates/story-v.js: a 35 s VERTICAL (1080x1920) STORY film from ONE shot list: "Where is Dot?"
//  Copy it as film.js next to templates/story.html (as index.html). Read STORY.md first.
//  Dot the cat leaps out of the window; Pip runs after her, loses her, asks the park and the school with his LOST CAT poster,
//  searches until dark and cries on the kerb; Nana comes with her lantern, hears a tiny bell, and they find Dot asleep in
//  Otto's bread basket. Next morning the poster says FOUND.  Cast: pip, nana, otto, june, dot. Places: home street park school night shop.
//    hook 0-1.8 (Dot mid-leap) · build 1.8-14 (the chase, the poster, nobody saw her) · low point 14-17.8 (night, tears) ·
//    turn 17.8-24.8 (Nana, the bell, the bakery) · payoff 24.8-30.5 (found, everybody laughs, FOUND) · ending beat 30.5-35
//  Every shot names a set, an action, a feeling and a camera move; the cut says how it comes in. Change the SHOTLIST, keep the
//  rules: wides carry the film (main character 27-41% of the frame), close-ups 1-3 short beats, a new picture every <= 2 s.
// =====================================================================
const DUR = 35;
const TIMINGS = typeof WORDS !== 'undefined' ? WORDS : [];   // tools/words.mjs output (words.js) times the subtitles to a real voice

// ---- this film's own story objects (the kit's pen + markers), each a figure('prop') so it is checked whole
function breadBasket(x, y, cat = true) {
  figure('prop', () => {
    shape(ellP(x, y - 150, 170, 34, 28), { c: '#9C6A44', seed: 801, hatch: false, w: 6 });   // back rim
    for (let i = 0; i < 3; i++) shape(ellP(x - 90 + i * 90, y - 170 - (i % 2) * 16, 56, 30, 18), { c: '#E2A35E', seed: 802 + i, hc: '#9C6A44', w: 5 });
    if (cat) actor({ who: 'dot', name: 'dot', x: x + 10, y: y - 150, act: 'sleep', dir: 1, t0: 0, track: false, noMeasure: true });
    shape(splineP([[x - 175, y - 150], [x + 175, y - 150], [x + 140, y], [x - 140, y], [x - 175, y - 150]], 3), { c: '#D9A473', seed: 806, hc: '#9C6A44', w: 6, gap: 22 });
    for (let k = 0; k < 4; k++) ink([[x - 165 + k * 6, y - 118 + k * 30], [x + 165 - k * 6, y - 118 + k * 30]], { c: '#9C6A44', w: 5, seed: 807 + k, dbl: false });
  }, 'bread basket');
  unmeasured(() => fillLoose(ellP(x, y + 4, 170, 14, 20), { c: PAL.pencil, hatch: false, off: [0, 0], a: 0.4, base: false, seed: 809 }));
}
function leapDot(P, from, to, h, t0, t1) {   // Dot in a leap arc (stretch on the way up, tuck at the top); a backdrop beat, not measured
  const k = seg(P.u, t0, t1), x = lerp(from[0], to[0], k), y = lerp(from[1], to[1], EZ.io(k)) - Math.sin(Math.PI * k) * h;
  actor({ who: 'dot', name: 'dot', x, y, act: k < 1 ? 'run' : 'sit', dir: to[0] < from[0] ? -1 : 1, t0: 0, track: false, noMeasure: true });
}
const F = FLOOR;

// ---- THE SHOT LIST: set · time · cast (who, x, to, act, ex, hold) · size · move · cut · sub
const SHOTLIST = [
  // HOOK: frame 0 is Dot already in the air, Pip already startled
  { len: 1.8, set: 'home', time: 'day', size: 'establish', at: -20, move: 'push', cut: 'hard', sub: 'Dot jumped out of the window!', mark: ['bang', 170, -60],
    cast: [{ who: 'pip', x: 90, act: [[0, 'startle'], [0.5, 'reach']], ex: 'surprised', dir: -1 }],
    under: (P) => leapDot(P, [P.x(-30), F - 30], [P.x(-200), F - 334], 170, -0.3, 0.8) },
  { len: 1.8, set: 'street', time: 'day', size: 'establish', frame: 'L', move: 'truck', cut: 'whip', sub: 'Pip ran after her.',
    cast: [{ who: 'pip', x: -380, to: 40, act: 'run', ex: 'scared' }, { who: 'dot', x: -150, to: 250, act: 'run' }] },
  { len: 1.6, set: 'street', time: 'day', size: 'full', move: 'panl', cut: 'hard', sub: 'But Dot was gone.', mark: ['question', 150, -90],
    cast: [{ who: 'pip', x: 160, act: 'scared', ex: [[0, 'surprised'], [0.6, 'scared']], look: [-0.8, -0.2], dir: -1 }] },
  { len: 1.6, set: 'street', time: 'day', mood: 'cold', size: 'close', move: 'push', cut: 'hard', sub: 'Dot? Where are you?',
    cast: [{ who: 'pip', x: 160, act: 'idle', ex: 'sad', talk: [0.05, 1.0], dir: -1 }] },
  // BUILD: the poster, nobody saw her
  { len: 1.9, set: 'park', time: 'day', size: 'ots', move: 'push', cut: 'whip', sub: 'Have you seen my cat?',
    cast: [{ who: 'pip', x: 120, act: 'reach', ex: 'sad', talk: [0.1, 1.2], hold: 'sign:LOST CAT', dir: -1 }, { who: 'otto', x: -160, act: 'idle', dir: 1, hold: 'bag' }] },
  { len: 1.8, set: 'park', time: 'day', size: 'wide', move: 'pan', cut: 'hard', sub: 'Nobody had seen her.',
    cast: [{ who: 'pip', x: -170, act: 'idle', ex: 'sad', hold: 'sign:LOST CAT', dir: 1 }, { who: 'otto', x: 120, act: 'talk', ex: 'sad', dir: -1, hold: 'bag' }] },
  { len: 1.8, set: 'school', time: 'day', size: 'wide', move: 'tilt', cut: 'match', sub: 'Not even Miss June.',
    cast: [{ who: 'pip', x: 150, act: 'reach', ex: 'sad', hold: 'sign:LOST CAT', dir: 1 }, { who: 'june', x: -60, act: 'talk', ex: 'sad', dir: 1 }] },
  { len: 1.8, set: 'park', time: 'dusk', size: 'establish', frame: 'L', move: 'truck', cut: 'dip', dip: PAL.lilac, sub: 'He looked until the sun went down.',
    cast: [{ who: 'pip', x: -420, to: -40, act: 'walk', ex: 'sad', talk: true, hold: 'sign:LOST CAT' }] },
  // LOW POINT: night, the kerb, tears
  { len: 2.0, set: 'night', time: 'night', size: 'establish', move: 'focus', cut: 'dip', sub: 'Then he sat down and cried.',
    cast: [{ who: 'pip', x: 120, act: 'sit+cry', ex: 'sad', dir: -1 }] },
  // TURN: Nana, the lantern, the bell
  { len: 1.8, set: 'night', time: 'night', size: 'wide', move: 'still', cut: 'hard', sub: 'Nana came with her lantern.',
    cast: [{ who: 'nana', x: -300, to: -140, act: 'walk', ex: 'content', hold: 'lantern' }, { who: 'pip', x: 110, act: 'sit+cry', ex: [[0, 'sad'], [1.2, 'surprised']], dir: -1 }] },
  { len: 1.8, set: 'night', time: 'night', mood: 'warm', size: 'medium', move: 'push', cut: 'hard', sub: '"Don\'t cry, little one."', mark: ['heart', 0, -170],
    cast: [{ who: 'pip', x: -40, act: 'hug', ex: [[0, 'sad'], [0.9, 'content']], partner: 1, dir: 1 }, { who: 'nana', x: 85, act: 'hug', ex: 'content', talk: [0.1, 1.3], partner: 0, dir: -1 }] },
  { len: 1.8, set: 'night', time: 'night', size: 'ots', move: 'push', cut: 'hard', sub: '"Listen... a tiny bell!"', mark: ['music', -170, -120],
    cast: [{ who: 'nana', x: 175, act: 'point', ex: 'happy', talk: [0.05, 1.4], dir: -1, hold: 'lantern' }, { who: 'pip', x: -150, act: 'idle', dir: 1 }] },
  { len: 1.8, set: 'night', time: 'night', size: 'wide', move: 'truck', cut: 'hard', sub: 'They followed it, hand in hand.',
    cast: [{ who: 'pip', x: -400, to: -60, act: 'walk+hand', ex: 'happy', partner: 1 }, { who: 'nana', x: -250, to: 90, act: 'walk+hand', ex: 'content', partner: 0 }] },
  // PAYOFF: the bakery, the basket, everybody laughs
  { len: 1.8, set: 'shop', time: 'night', mood: 'warm', size: 'wide', move: 'still', cut: 'hard', sub: 'Otto the baker laughed.', keep: [-170, 190],
    cast: [{ who: 'otto', x: 200, act: 'laugh+point', ex: 'laugh', dir: -1 }, { who: 'pip', x: -260, to: -180, act: 'walk', ex: 'surprised' }],
    under: (P) => breadBasket(P.x(10), F + 30) },
  { len: 1.6, set: 'shop', time: 'night', mood: 'warm', size: 'close', move: 'still', cut: 'smash', sub: 'Dot was asleep in the bread!', mark: ['spark', 170, -60],
    cast: [{ who: 'pip', x: -200, act: [[0, 'idle'], [0.7, 'laugh']], ex: [[0, 'surprised'], [0.7, 'laugh']], dir: 1 }] },
  { len: 1.8, set: 'shop', time: 'night', mood: 'warm', size: 'wide', move: 'still', cut: 'hard', sub: 'Everybody laughed.',
    cast: [{ who: 'otto', x: 200, act: 'laugh', ex: 'laugh', dir: -1 }, { who: 'pip', x: 0, act: 'laugh', ex: 'laugh', hold: 'cat', dir: 1 }, { who: 'nana', x: -210, act: 'laugh', ex: 'laugh', dir: 1 }] },
  { len: 2.0, set: 'home', time: 'morning', mood: 'gold', size: 'full', move: 'tiltdown', cut: 'card', card: 'NEXT MORNING', sub: 'FOUND!',
    cast: [{ who: 'pip', x: 60, act: 'reach', ex: 'laugh', hold: 'sign:FOUND!', dir: 1 }, { who: 'dot', x: -180, act: 'sit', dir: 1 }] },
  // ENDING BEAT: Dot eyes the window again; the window stays shut
  { len: 1.8, set: 'home', time: 'morning', mood: 'gold', size: 'establish', move: 'still', cut: 'flash', sub: 'This time the window stays shut.', mark: ['anger', 160, -80],
    cast: [{ who: 'nana', x: 60, act: 'laugh', ex: 'laugh', dir: -1 }, { who: 'pip', x: -120, act: 'point', ex: 'laugh', dir: -1 }, { who: 'dot', x: -300, y: F - 334, act: 'sit', dir: 1 }] },
  { len: 2.7, set: 'home', time: 'morning', mood: 'gold', size: 'wide', move: 'pull', cut: 'hard', sub: 'Home, all three of them.', mark: ['heart', 150, -120],
    cast: [{ who: 'nana', x: 150, act: 'wave', ex: 'happy', dir: -1 }, { who: 'pip', x: -20, act: 'cheer', ex: 'laugh' }, { who: 'dot', x: -190, act: 'jump', jt: 0.2, jd: 0.6, jh: 160, dir: 1 }] },
];

story(SHOTLIST, { words: TIMINGS, end: ['The End'], endLen: 1.3 });
mountFilm(DUR);
