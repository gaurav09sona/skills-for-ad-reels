/* templates/story-v.js: a 9:16 STORY film, driven by one SHOT LIST (STORY.md). Copy to the kit root as film.js next to
   templates/story.html (as index.html); data-duration = the sum of the shot durs (35 here). Change the story, keep the shape:
     CAST    who acts (characters/people.js: child, woman, man, elder; one fixed design each)
     PLACES  the sets this film uses (sets/places.js), with their time of day
     WORDS   the voice's word timings [{word,start,end}] (audio/words.json from Whisper / ElevenLabs / hyperframes transcribe)
     SHOTS   one line per picture: set, cast (x, to, act, emo), focus, size, move, cut, grade (engine/story.js header)
   Shape of every story: HOOK (frame 0 already in action, the premise said in the first 2 s) -> BUILD (the problem grows) ->
   TURN (one moment changes it) -> PAYOFF (the feeling lands) -> END BEAT (one quiet picture that closes it).
   The example, "Theo's first keynote": at 71 Theo built an app and has to show it on a stage; he practises all night, freezes in
   the spotlight, his granddaughter waves from the third row, he laughs and the words come back. */
(function () {
  var CAST = { theo: { kind: 'elder', name: 'Theo' }, mia: { kind: 'child', name: 'Mia' }, ana: { kind: 'woman', name: 'Ana' } };
  var PLACES = {
    room: function () { return PLACE.room({ monitor: 1.1 }); },
    home: function () { return PLACE.home({ tod: 'night' }); },
    house: function () { return PLACE.house({ tod: 'night' }); },
    street: function () { return PLACE.street({ tod: 'day', signs: ['CAFE', 'BOOKS', '24/7', 'FIX', 'FLOWERS'] }); },
    hall: function () { return PLACE.hall({ kind: 'racks' }); },
    stage: function () { return PLACE.stage({}); },
    seats: function () { return PLACE.school({ kind: 'audience' }); },
  };
  var WORDS = DKS.words('audio/words.json');
  var SHOTS = [
    // HOOK: mid-gesture at his own app, the premise in the subtitles from frame 0
    { dur: 2, set: 'room', cast: [{ who: 'theo', x: 470, act: 'point', emo: 'happy', du: 0.5 }], size: 'wide', move: 'push', cut: 'hard', grade: 'night' },
    // BUILD: tomorrow, a stage; he paces, says the lines, gets them wrong
    { dur: 2, set: 'home', cast: [{ who: 'theo', x: 360, to: 640, act: 'walk', emo: 'scared', talk: 1 }], size: 'wide', move: 'truck', follow: true, cut: 'hard' },
    { dur: 2, set: 'home', cast: [{ who: 'theo', x: 600, to: 740, t1: 0.6, act: 'walk>sit@0.6', emo: 'angry' }], size: 'full', move: 'pull', cut: 'hard', cx: 640 },
    { dur: 2, set: 'house', cast: [{ who: 'theo', x: 540, act: 'slump', emo: 'sad' }], size: 'wide', move: 'tilt', cut: 'dip' },
    // the next morning: Mia runs in, takes his hand
    { dur: 2, set: 'street', cast: [{ who: 'theo', x: 690, act: 'idle', emo: 'surprised', dir: -1 }, { who: 'mia', x: 330, to: 520, act: 'run', emo: 'happy', t1: 1.3 }], focus: 'theo', size: 'wide', move: 'pan', cut: 'time', card: 'Next morning', cx: 560 },
    { dur: 2, set: 'street', cast: [{ who: 'theo', x: 380, to: 600, act: 'walk', emo: 'calm' }, { who: 'mia', hold: 'theo', act: 'walk', emo: 'happy', dir: 1, side: 1, talk: 1 }], focus: 'theo', size: 'wide', move: 'truck', follow: true, cut: 'hard' },
    { dur: 1.8, set: 'street', cast: [{ who: 'mia', x: 560, act: 'talk', emo: 'happy', dir: -1 }], size: 'close', move: 'push', cut: 'hard' },
    // backstage: his hands shake, Ana holds them
    { dur: 2, set: 'hall', cast: [{ who: 'theo', x: 430, act: 'idle', emo: 'scared' }, { who: 'ana', hold: 'theo', act: 'idle', emo: 'calm', dir: -1, side: 1 }], focus: 'theo', size: 'medium', move: 'shake', cut: 'whip', grade: 'night' },
    // the spotlight: smash cut, he walks on, freezes
    { dur: 2, set: 'stage', cast: [{ who: 'theo', x: 380, to: 540, act: 'walk', emo: 'scared' }], size: 'wide', move: 'crane', cut: 'smash', grade: ['night', 'focus'] },
    { dur: 1.8, set: 'stage', cast: [{ who: 'theo', x: 540, act: 'idle', emo: 'scared' }], size: 'xclose', move: 'push', cut: 'hard', grade: 'focus' },
    { dur: 1.8, set: 'stage', cast: [{ who: 'theo', x: 540, act: 'idle', emo: 'scared' }], size: 'wide', move: 'pull+defocus', cut: 'hard', grade: 'night' },
    // TURN: third row, a small hand waves (over Theo's shoulder)
    { dur: 2, set: 'seats', cast: [{ who: 'theo', act: 'idle', emo: 'scared' }, { who: 'mia', x: 470, act: 'wave', emo: 'happy', dir: -1 }, { who: 'ana', x: 680, act: 'idle', emo: 'happy', dir: -1 }], ots: 'theo', focus: 'mia', size: 'ots', move: 'focus', cut: 'hard', grade: 'focus' },
    { dur: 2, set: 'stage', cast: [{ who: 'theo', x: 540, act: 'idle', emo: 'laughing' }], size: 'medium', move: 'push', cut: 'whip', grade: 'focus' },
    { dur: 2, set: 'stage', cast: [{ who: 'theo', x: 470, act: 'point', emo: 'happy', talk: 1 }], size: 'wide', move: 'pan', cut: 'hard', grade: ['focus', 'win'] },
    // PAYOFF: four hundred people stand; he looks for one
    { dur: 2, set: 'seats', cast: [{ who: 'mia', x: 470, act: 'cheer', emo: 'laughing', dir: -1 }, { who: 'ana', x: 690, act: 'cheer', emo: 'happy', dir: -1, du: 0.3 }], focus: 'mia', size: 'wide', move: 'push+shake', cut: 'flash', grade: 'win', crowd: 1 },
    { dur: 2, set: 'stage', cast: [{ who: 'theo', x: 700, act: 'idle', emo: 'surprised', dir: -1 }, { who: 'mia', x: 300, to: 520, act: 'run', emo: 'happy', t1: 1.4 }], focus: 'theo', size: 'wide', move: 'truck', cut: 'hard', grade: 'win', cx: 540 },
    { dur: 1.8, set: 'stage', cast: [{ who: 'theo', x: 470, act: 'hugdown', emo: 'happy' }, { who: 'mia', with: 'theo', act: 'hug', emo: 'laughing', side: 1, z: 210 }], focus: 'theo', size: 'full', move: 'push', cut: 'match', grade: ['win', 'gold'] },
    // END BEAT: the two of them, small in the gold light
    { dur: 1.8, set: 'stage', cast: [{ who: 'theo', x: 470, act: 'hugdown', emo: 'happy', du: 1.8 }, { who: 'mia', with: 'theo', act: 'hug', emo: 'happy', side: 1, du: 1.8, z: 210 }], focus: 'theo', size: 'wide', move: 'pull', cut: 'hard', grade: 'gold', confetti: 1 },
  ];

  DKS.story({
    shots: SHOTS, cast: CAST, places: PLACES, words: WORDS, accent: '#7CF5C8',
    build: function (S) {   // the story's own pieces inside the sets
      var scr = S.place.room.monitor._screen;
      DK.el(scr, '', 'THEO', { position: 'absolute', left: '0', top: '34px', width: '408px', textAlign: 'center', font: '900 64px/1 Inter,sans-serif', color: '#F2F5FA' });
      DK.el(scr, 'dk-pill acc', 'My app', { left: '74px', top: '130px', width: '260px', height: '84px', justifyContent: 'center', padding: '0', fontSize: '46px' });
      var st = S.place.stage.screen;
      S.title = DK.el(st, '', 'My first app', { position: 'absolute', left: '0', top: '392px', width: '940px', textAlign: 'center', font: '900 100px/1 Inter,sans-serif', letterSpacing: '-.04em', color: '#F2F5FA' });
      S.byline = DK.el(st, '', 'by Theo, 71', { position: 'absolute', left: '0', top: '504px', width: '940px', textAlign: 'center', font: '500 48px/1 "JetBrains Mono",monospace', letterSpacing: '.1em', color: 'var(--accent)' });
      S.app = DK.el(st, 'dk-pill acc', 'Open', { left: '380px', top: '560px', width: '180px', height: '52px', justifyContent: 'center', padding: '0', fontSize: '34px', transformOrigin: '50% 50%' });
      var R = DK.rng(9), C = ['#7CF5C8', '#7CA8FF', '#FFB454', '#B58CFF', '#F2F5FA'];
      S.conf = []; for (var i = 0; i < 36; i++) { var c = DK.el(S.place.stage.mid, '', null, { position: 'absolute', left: '0', top: '0', width: '30px', height: '18px', borderRadius: '5px', background: C[i % 5], zIndex: 250 }); c._a = R() * Math.PI; c._v = 500 + R() * 600; c._r = R() * 720; c._x = 120 + R() * 840; S.conf.push(c); }
    },
    each: function (t, S, sh, u) {   // moving set pieces: the app button breathes, confetti falls on the last beat
      // the screen text sits low on the screen (below the subtitle band y 270-500) and hides on medium / close shots, where the
      // zoom would push it into the subtitles (story films: words on a set never collide with the subtitles)
      var tight = /^(medium|close|xclose)$/.test(sh.size || ''); [S.title, S.byline, S.app].forEach(function (e) { e.style.visibility = tight ? 'hidden' : 'visible'; });
      S.app.style.transform = 'scale(' + (1 + 0.04 * Math.sin(t * 5)).toFixed(3) + ')';
      S.conf.forEach(function (c) {
        c.style.display = sh.confetti ? 'block' : 'none'; if (!sh.confetti) return;
        var a = u + 0.6, y = 300 + ((c._v * a * 0.6 + c._x) % 1100), x = c._x + Math.sin(a * 3 + c._a) * 40;
        c.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) rotate(' + (c._r * a).toFixed(0) + 'deg)';
      });
    },
  });
})();
