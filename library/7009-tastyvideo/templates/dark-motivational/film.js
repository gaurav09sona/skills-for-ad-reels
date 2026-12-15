// film.js: the dark-motivational starter (references/styles/dark-motivational.md). A 41 s demo of the format's spine on an 84 BPM
// grid: hook -> the pull -> the shadow speaks -> the decision (marker on) -> a failed first session -> title. The full
// format (spiral, rock bottom, montage, climax temptation, payoff, echo) is laid out in the style guide, with the
// 2:30 film these shots were cut from (FOCUS) as the worked example.
// Every frame is a pure function of t. Narrator lines and the shadow's bubbles come from each shot's `lines` table,
// which also feeds TEXTS (readcheck), the subtitle cues (EV 'line'), the notification sounds (EV 'ding') and the
// shadow's voice: a bubble with `v` is spoken (voice.py), `v: { say, asr, fx, speed }` overrides what TTS reads.
// Each shot start is an EV 'shot' { id, beats } so sound.py follows the shot table without a copy of it.
const { clamp, lerp } = U, C = LOOK.C, Wd = WORLD;
const BPM = 84, BT = 60 / BPM;
const seg = MO.seg, sm = MO.smooth, io = MO.cubicInOut;

// ---------- pose keyframing ----------
const mix = (a, b, k) => {
  if (a === undefined) return b; if (b === undefined) return a;
  if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * k;
  if (Array.isArray(a) && Array.isArray(b)) return a.map((v, i) => mix(v, b[i], k));
  if (a && b && typeof a === 'object' && typeof b === 'object') { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = mix(a[key], b[key], k); return o; }
  return k < 0.5 ? a : b;
};
// keys: [[t, value, ease?], ...] -> value at t (the ease belongs to the segment that ends at that key)
const KF = (t, keys, ease = io) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, a] = keys[i - 1], [t1, b, e] = keys[i]; return mix(a, b, (e || ease)(seg(t, t0, t1))); }
  return keys[keys.length - 1][1];
};
const blink = (t, seed = 0) => { const per = 3.1 + U.hash(seed, 3) * 1.6, ph = ((t + U.hash(seed, 7) * per) % per + per) % per; return ph < 0.15 ? Math.sin(ph / 0.15 * Math.PI) : 0; };
const breath = (t, per = 3.4) => Math.sin(t * U.TAU / per);
const camAt = (lt, keys) => CAM.at(keys.map(([t, x, y, z, e]) => ({ t, x, y, z, ease: e })), lt);

// ---------- set layout ----------
const DESK = { x0: 800, x1: 1440, top: 640 };
const SIT = { sit: true, x: 794, y: 676, s: 1.6, f: 1, legN: [1.5, 1.55], legF: [1.42, 1.5] };
const STAND = { legN: [0.05, 0.05], legF: [-0.05, 0.05] };
const NBX = 880, PHX = 960, BOXX = 1000, TIMX = 1090, STKX = 1240, LAMPX = 1380;
const BULB = [LAMPX - 84, DESK.top - 188];
// pen tip while writing; sp 1 = calm
const penTip = (lt, sp = 1, x0 = 868) => { const ph = (lt * sp / 2.1) % 1, line = Math.floor(lt * sp / 2.1);
  return [x0 + 78 * ph, DESK.top - 13 + 2.5 * Math.sin(lt * sp * 29) + (line % 2) * 3]; };
const writing = (lt, sp = 1) => { const p = penTip(lt, sp); return { to: [p[0] - 14, p[1] - 22] }; };
const penHold = () => (g, S) => Wd.pen(g, [S.armN[2][0] + 10, S.armN[2][1] + 12], 1.0);
const phoneHold = (glow = 1, ang = -0.3) => (g, S) => Wd.phone(g, S.armN[2][0] + 4, S.armN[2][1] - 18, { mode: 'held', glow, ang, s: 0.95, f: -1 });

// The room behind everything. o: sky, hours, sec, lit, wall, floor, doorLight, chair
function room(c, t, o = {}) {
  LOOK.stage(c, { lit: o.lit ?? 0.55, wall: o.wall, floor: o.floor });
  Wd.window(c, 1490, 210, 250, 260, { sky: o.sky ?? 0, t });
  if (o.clock !== false) Wd.clock(c, 650, 300, 52, o.hours ?? 21.0, { sec: o.sec ?? t });
  Wd.door(c, 250, { light: o.doorLight || 0 });
  if (o.chair !== false) Wd.chair(c, SIT.x - 22, SIT.y + 12, 1);
}
// The desk and everything on it. o: lines, phone {glow, jit}, box {lid, rattle, glow}, timer (fraction left), stack n,
// lamp on, dust, web, bookOnBox
function desk(c, t, o = {}) {
  Wd.desk(c, DESK.x0, DESK.x1, DESK.top);
  if (o.stack) Wd.stack(c, STKX, DESK.top, o.stack, { w: 130 });
  Wd.lamp(c, LAMPX, DESK.top, o.lamp ?? 1);
  if (o.web) Wd.cobweb(c, LAMPX - 40, DESK.top - 230, 60);
  Wd.notebook(c, NBX, DESK.top, 150, { lines: o.lines ?? 0.3 });
  if (o.dust) Wd.dust(c, NBX - 70, NBX + 70, DESK.top, 30);
  if (o.phone) Wd.phone(c, PHX + (o.phone.jit || 0), DESK.top - 2, { mode: 'flat', glow: o.phone.glow || 0 });
  if (o.timer != null) Wd.timer(c, TIMX, DESK.top, 30, { left: o.timer });
  if (o.box) Wd.box(c, BOXX, DESK.top, { latch: (o.box.lid || 0) > 0.02 ? 0 : 1, ...o.box });
  if (o.bookOnBox) Wd.book(c, BOXX, DESK.top - 58 - 12 + (o.bookOnBox.dy || 0), { w: 120, h: 30, ang: o.bookOnBox.ang || 0 });
}
const lampLight = (c, on = 1, flare = 0) => Wd.lampLight(c, BULB, DESK.top, on, { poolX: NBX + 20, flare });
const phoneGlow = (c, p, k = 1) => { LOOK.glow(c, p[0] - 40, p[1], 260, C.blueDeep, 0.75 * k); LOOK.glow(c, p[0] - 8, p[1], 38, '#BFEFFF', 0.28 * k); };
const dark = (c, a) => { if (a <= 0) return; c.save(); c.globalAlpha = clamp(a); c.fillStyle = '#000'; c.fillRect(0, 0, 1920, 1080); c.restore(); };

// ---------- lines (narrator, bubbles, big) ----------
// n: narrator (top centre, row 0/1/...); b: bubble at screen x,y (scale s; pop = time it bursts); big: big line; cnt: counter
function drawLines(c, lt, lines, dur) {
  for (const L of lines || []) {
    const t1 = L.t1 ?? dur - 0.15;
    if (L.k === 'n') LOOK.narr(c, L.text, LOOK.fadeAB(lt, L.t0, t1), { y: 200 + (L.row || 0) * 64, col: L.col || C.text });
    else if (L.k === 'big') LOOK.big(c, L.text, LOOK.fadeAB(lt, L.t0, t1, 0.25), { size: L.size || 96, y: L.y || 230 });
    else if (L.k === 'cnt') LOOK.counter(c, L.text, LOOK.fadeAB(lt, L.t0, t1, 0.2, 0.15));
    else if (L.k === 'b') {
      if (lt < L.t0) continue;
      if (L.pop != null && lt >= L.pop) { LOOK.burst(c, L.x, L.y, (lt - L.pop) / 0.35, { s: L.s || 1, seed: Math.round(L.x) }); continue; }
      const a = L.pop != null ? 1 : clamp((t1 - lt) / 0.2);
      c.save(); c.translate(L.x, L.y); c.scale(L.s || 1, L.s || 1); LOOK.bubble(c, 0, 0, L.text, (lt - L.t0) / 0.3, { a }); c.restore();
    }
  }
}
let MEASURE = null;
const textsOf = (lines, dur) => lt => (lines || []).map((L, i) => [L, i]).filter(([L]) => L.k !== 'cnt' && lt >= L.t0 + 0.15 && lt < (L.pop ?? L.t1 ?? dur - 0.15) - 0.05).map(([L, i]) => {
  if (L.k === 'b') { MEASURE = MEASURE || document.createElement('canvas').getContext('2d'); const w = LOOK.bubbleSize(MEASURE, L.text)[0] * (L.s || 1);
    return { id: 'b' + i, text: L.text, x0: L.x - w / 2, y0: L.y - 36, x1: L.x + w / 2, y1: L.y + 36 }; }
  const y = L.k === 'n' ? 200 + (L.row || 0) * 64 : (L.y || 230); return { id: L.k + i, text: L.text, x0: 960 - L.text.length * 11, y0: y - 30, x1: 960 + L.text.length * 11, y1: y + 30 };
});

// =====================================================================================================================
const SHOTS_DEF = [];
const shot = (id, beats, def) => SHOTS_DEF.push({ id, beats, ...def });

// 1 open: black, the line, the lamp clicks on, he opens his notebook -------------------------------------------------
shot('open', 6, {
  lines: [{ k: 'n', text: 'He had a plan tonight.', t0: 0.25, t1: 4.1 }],
  events: [{ at: 0.05, type: 'roomtone' }, { at: 2.14, type: 'click' }, { at: 2.6, type: 'page' }],
  draw(c, lt, t) {
    const on = lt < 2.14 ? 0 : clamp((lt - 2.14) / 0.06) * (lt < 2.3 ? 0.75 + 0.25 * Math.sin(lt * 90) : 1);
    CAM.with(c, camAt(lt, [[0, 1000, 520, 1.0], [4.3, 1000, 520, 1.06, MO.sineInOut]]), () => {
      room(c, t, { hours: 21.0 });
      const reach = sm(seg(lt, 2.35, 3.1));
      CH.hero(c, { ...SIT, lean: lerp(0.12, 0.3, reach) + 0.01 * breath(t), tilt: 0.05,
        armN: { to: mix([872, 640], [880, 622], reach) }, armF: { to: [858, 642] },
        e: { lid: 0.12, brow: 0.25, mouth: 0.1, look: [0.5, 0.5], blink: blink(t, 1) }, warm: on * 0.5 });
      desk(c, t, { lamp: on, lines: 0.05, phone: { glow: 0 } });
      lampLight(c, on);
    });
    dark(c, 0.8 * (1 - on));
    LOOK.finish(c);
  },
});

// 2 buzz: the phone lights up; his eyes slide over ---------------------------------------------------------------------
shot('buzz', 6, {
  lines: [{ k: 'b', text: '1 new notification', x: 1180, y: 330, t0: 0.75 }],
  events: [{ at: 0.7, type: 'buzz' }, { at: 1.5, type: 'buzz' }],
  draw(c, lt, t) {
    const buzzing = (lt > 0.7 && lt < 1.1) || (lt > 1.5 && lt < 1.9), glow = lt > 0.7 ? 1 : 0;
    const look = sm(seg(lt, 1.15, 1.6)), turn = sm(seg(lt, 2.6, 3.4)), stopPen = sm(seg(lt, 1.2, 1.5));
    CAM.with(c, camAt(lt, [[0, 900, 565, 1.55], [4.3, 925, 565, 1.62, MO.sineInOut]]), () => {
      room(c, t, { hours: 21.1 });
      CH.hero(c, { ...SIT, lean: 0.3 + 0.08 * turn + 0.01 * breath(t), tilt: 0.05 + 0.08 * turn, armN: writing(Math.min(lt, 1.2 + (lt - 1.2) * (1 - stopPen))), armF: { to: [858, 642] }, hold: penHold(),
        e: { lid: 0.12 - 0.1 * look, brow: lerp(0.25, -0.2, look), browUp: look, mouth: 0.05, look: [lerp(0.5, 1, look), lerp(0.5, 0.7, look)], blink: blink(t, 2) },
        tint: 0.25 * glow, warm: 0.5 });
      desk(c, t, { lines: 0.15, phone: { glow, jit: buzzing ? Math.sin(lt * 120) * 3 : 0 } });
      lampLight(c, 1);
      if (glow) LOOK.glow(c, PHX, DESK.top, 220, C.blueDeep, 0.8 * glow);
    });
    LOOK.finish(c);
  },
});

// 3 grab: he flips the phone up; blue floods his face ------------------------------------------------------------------
shot('grab', 5, {
  lines: [{ k: 'b', text: 'just one video', x: 1240, y: 300, t0: 0.6 }],
  events: [{ at: 0.28, type: 'whoosh' }, { at: 0.5, type: 'swell' }],
  draw(c, lt, t) {
    const up = MO.backOut(seg(lt, 0.15, 0.55)), k = sm(seg(lt, 0.35, 0.7));
    CAM.with(c, camAt(lt, [[0, 870, 560, 2.0], [0.6, 880, 555, 2.25, MO.EASE.enter], [3.6, 887, 555, 2.32]]), () => {
      room(c, t, { hours: 21.2 });
      const hand = mix([PHX - 6, DESK.top - 12], [918, 584], up);
      CH.hero(c, { ...SIT, lean: lerp(0.4, 0.12, up), tilt: -0.04, armN: { to: hand }, armF: { to: [858, 642] },
        hold: up > 0.05 ? phoneHold(k, lerp(-1.5, -0.3, up)) : null,
        e: { lid: lerp(0.0, 0.28, k), refl: k, look: [0.6, lerp(0.8, 0.2, up)], mouth: lerp(0, 0.15, k), bags: 0.4, blink: blink(t, 3) }, tint: 0.85 * k, warm: 0.5 * (1 - k) });
      desk(c, t, { lines: 0.15, phone: up < 0.05 ? { glow: 1 } : null });
      lampLight(c, 1);
      if (up >= 0.05) phoneGlow(c, [hand[0] + 4, hand[1] - 18], k);
    });
    LOOK.finish(c);
  },
});

// 4 the shadow: his own cast shadow on the wall stops copying him, lights up and stands -----------------------------
shot('shadow', 12, {
  lines: [{ k: 'b', text: 'you deserve a break', x: 1250, y: 300, t0: 3.0, t1: 5.9, v: true }, { k: 'b', text: 'start tomorrow', x: 1330, y: 400, t0: 4.4, t1: 7.2, v: true },
    { k: 'b', text: "everyone's scrolling", x: 1220, y: 500, t0: 5.4, t1: 8.5, v: { say: 'Everyone is scrolling.' } }],   // TTS swallowed the 's
  events: [{ at: 1.5, type: 'ignite' }, { at: 2.4, type: 'creep' }],
  draw(c, lt, t) {
    const ig = sm(seg(lt, 1.5, 2.2)), eyes = sm(seg(lt, 1.9, 2.4)), up = io(seg(lt, 2.4, 3.6)), reach = sm(seg(lt, 3.4, 4.3));
    const nod = lt > 6.6 && lt < 7.6 ? Math.sin(seg(lt, 6.6, 7.6) * Math.PI * 2) : 0;
    const hand = [918, 584 - Math.max(0, Math.sin(lt * 2.4 * U.TAU)) * 4];
    CAM.with(c, camAt(lt, [[0, 820, 545, 1.12], [8.6, 845, 545, 1.24, MO.sineInOut]]), () => {
      room(c, t, { hours: 25.7 });
      LOOK.glow(c, 640, 480, 470, '#1C3A5C', 0.9, 'screen');         // the phone's light on the wall
      // his shadow: the same pose, bigger, thrown up the wall by the phone ... until it stops copying him
      const K = 1.4, sx = 575, sy = 660, ss = 1.6 * K;
      const seatedS = { sit: true, x: sx, y: sy, s: ss, f: 1, legN: [1.5, 1.55], legF: [1.42, 1.5], lean: 0.08, tilt: 0.06,
        armN: { to: [sx + (hand[0] - SIT.x) * K, sy + (hand[1] - SIT.y) * K] }, armF: { to: [sx + 46 * K, sy - 94 * K] } };
      const freeS = { ...seatedS, tilt: 0.22, armN: { to: [sx + 70, sy + 40] }, armF: { to: [sx + 30, sy + 60] } };
      const standS = { sit: true, x: 600, y: 880 - 84 * ss, s: ss, f: 1, ...STAND, lean: 0.32, tilt: 0.15, armN: { to: [760, 610] }, armF: { to: [640, 740] } };
      const P = mix(mix(seatedS, freeS, ig), standS, up);
      if (reach > 0) P.armN = { to: mix(P.armN.to, [SIT.x - 44, SIT.y - 62], reach) };   // its hand settles on his shoulder
      const so = { ...P, t, rim: ig, face: eyes, sm: 1, eyes: 'narrow', body: '#08080A' };
      if (lt < 1.5) { const phS = CH.skel(so); c.save(); c.fillStyle = '#08080A'; c.translate(phS.armN[2][0] + 6, phS.armN[2][1] - 25); c.rotate(-0.3); c.fillRect(-12, -55, 24, 110); c.restore(); }  // the phone's shadow
      CH.shadow(c, { ...so, noArmN: reach > 0 });
      CH.hero(c, { ...SIT, lean: 0.08, tilt: 0.06 + 0.12 * nod, armN: { to: hand }, armF: { to: [858, 642] }, hold: phoneHold(1),
        e: { lid: 0.32, refl: 1, look: [0.6, 0.2], bags: 0.9, blink: blink(t, 9) }, tint: 0.85 });
      if (reach > 0) CH.shadow(c, { ...so, only: 'armN' });
      desk(c, t, { lines: 0.15, dust: true, lamp: 0.6 });
      lampLight(c, 0.6);
      phoneGlow(c, [hand[0] + 4, hand[1] - 18]);
    });
    LOOK.finish(c);
  },
});

// 5 decide: in front of the desk he looks at the phone, drops it in the box, slams it, latches it; ties the headband; timer
shot('decide', 8, {
  lines: [{ k: 'big', text: 'SESSION 1.', t0: 3.3, t1: 5.68, size: 100 }],
  events: [{ at: 0.95, type: 'drop' }, { at: 1.43, type: 'slam' }, { at: 1.65, type: 'latch' }, { at: 2.45, type: 'band' }, { at: 3.2, type: 'twist' }, { at: 3.55, type: 'session' }],
  draw(c, lt, t) {
    const slam = lt >= 1.43, shake = slam ? 6 * Math.exp(-(lt - 1.43) * 9) * Math.sin(lt * 80) : 0;
    const cam = camAt(lt, [[0, 955, 560, 1.34], [1.35, 960, 560, 1.38], [1.5, 970, 556, 1.48, MO.EASE.enter], [5.7, 972, 556, 1.52]]);
    cam.x += shake;
    CAM.with(c, cam, () => {
      room(c, t, { sky: 1, hours: 6.0 });
      const toss = seg(lt, 0.9, 1.18);
      const lid = KF(lt, [[0, 1], [1.28, 1], [1.43, 0, MO.cubicIn]]);
      desk(c, t, { lines: 0.15, box: { lid, glow: 0, latch: sm(seg(lt, 1.55, 1.7)) }, timer: lt < 3.1 ? 0 : lt < 3.45 ? sm(seg(lt, 3.1, 3.45)) : 1 - (lt - 3.45) / 1500, lamp: 0 });
      const hx = KF(lt, [[0, 905], [2.9, 905], [3.1, 945]]);
      // near arm: holds the phone at the chest, flicks it up into the box, then the headband and the timer
      const arm = KF(lt, [[0, [972, 692]], [0.75, [975, 686]], [0.9, [985, 668], MO.EASE.move], [1.05, [990, 676]], [1.6, [975, 700]],
        [2.2, [1000, 545]], [2.45, [1000, 528], MO.EASE.move], [2.8, [850, 522], MO.EASE.move], [2.95, [870, 560]], [3.1, [1080, 612]], [3.45, [1080, 612]], [3.9, [1010, 680]]]);
      // far arm (drawn behind his head): slams the lid and flips the latch
      const armF = KF(lt, [[0, [930, 700]], [1.1, [930, 700]], [1.3, [1000, 560], MO.EASE.move], [1.43, [1000, 582], MO.EASE.exit], [1.6, [990, 590]], [1.75, [930, 700]],
        [3.2, [930, 700]]]);
      const band = seg(lt, 2.45, 2.92);
      const lean = KF(lt, [[0, 0.12], [0.8, 0.12], [1.3, 0.28], [1.6, 0.28], [2.0, 0.05], [2.9, 0.08], [3.15, 0.36], [3.6, 0.36], [4.0, 0.12]]);
      CH.hero(c, { x: hx, y: 880, s: 1.6, f: 1, ...STAND, lean, tilt: lt < 0.8 ? 0.25 : 0.05, band, t, armN: { to: arm }, armF: { to: armF },
        hold: lt < 0.9 ? (g, S) => { const h = S.armN[2]; g.save(); g.translate(h[0] + 6, h[1] - 22); g.rotate(-0.15);
          LOOK.rrect(g, -22, -40, 44, 80, 9, { fill: '#1A1B21', line: '#8A8C96', lw: 3, seed: 7 }); g.fillStyle = '#5A5C66'; g.beginPath(); g.arc(-10, -28, 4, 0, U.TAU); g.fill(); g.restore(); } : null,
        e: { brow: lt < 1.0 ? -0.3 : 1, browUp: lt < 1.0 ? 0.6 : 0, mouth: lt < 1.0 ? -0.3 : -0.15, look: lt < 1.5 ? [0.8, 0.8] : lt < 2.9 ? [0.4, 0] : [0.8, 0.8], lid: lt > 2.5 && lt < 2.8 ? 0.96 : 0, blink: lt > 3.0 ? blink(t, 12) : 0 } });
      if (toss > 0 && toss < 1) { // the phone arcs from his hand into the box, tumbling
        const x = lerp(1004, BOXX, toss), y = lerp(662, 600, toss) - Math.sin(toss * Math.PI) * 40;
        c.save(); c.translate(x, y); c.rotate(toss * 5); LOOK.rrect(c, -16, -30, 32, 60, 7, { fill: '#1A1B21', line: '#8A8C96', lw: 3, seed: 7 }); c.restore(); }
      LOOK.glow(c, 1600, 330, 600, '#4A5878', 0.35, 'screen');
    });
    LOOK.finish(c);
  },
});

// session-montage helper: seated, headband on, writing in the lamp light
const sitWrite = (lt, t, o = {}) => ({ ...SIT, lean: 0.3 + 0.01 * breath(t), tilt: 0.1, band: 1, t, armN: writing(lt, o.sp || 1), armF: { to: [858, 642] }, hold: penHold(),
  e: { brow: 0.45, mouth: -0.05, look: [0.6, 0.85], lid: 0.1, blink: blink(t, o.seed || 13) }, warm: 0.6, ...o.over });

// 6 s1: the box rattles; he cracks after 7 minutes (the first try fails: the format needs it) ---------------------------------------------------------------------
shot('s1', 10, {
  lines: [{ k: 'cnt', text: 'SESSION 1', t0: 0, t1: 7.1 }, { k: 'b', text: "what if it's important?", x: 1230, y: 300, t0: 1.4, t1: 4.5, v: true },
    { k: 'b', text: 'just check', x: 1330, y: 410, t0: 2.85, t1: 5.25, v: { say: 'Go on, just check.' } },   // Kokoro read "just track"
    { k: 'b', text: 'told you.', x: 1210, y: 330, t0: 4.85, t1: 7.12, v: { say: 'Told. You.', asr: 'told you' } }],
  events: [{ at: 1.2, type: 'rattle', dur: 3.2 }, { at: 4.6, type: 'lunge' }, { at: 4.85, type: 'lidopen' }],
  draw(c, lt, t) {
    const lun = sm(seg(lt, 4.5, 4.95)), grab = sm(seg(lt, 5.0, 5.5)), sweat = sm(seg(lt, 2.4, 3.0));
    CAM.with(c, camAt(lt, [[0, 920, 560, 1.42], [4.4, 930, 560, 1.5, MO.sineInOut], [5.0, 950, 555, 1.56, MO.EASE.enter], [7.1, 950, 555, 1.56]]), () => {
      room(c, t, { sky: 0.4, hours: 19.5 });
      const rattle = lt > 1.2 && lt < 4.4 ? lt : 0;
      const pose = sitWrite(Math.min(lt, 2.2 + (lt - 2.2) * (1 - sm(seg(lt, 2.2, 2.6)))), t, { over: {
        e: { brow: lerp(0.45, -0.6, sweat), browUp: sweat, mouth: lerp(-0.05, -0.3, sweat), look: lt > 1.6 ? [1, 0.2] : [0.6, 0.85], lid: 0.1, blink: blink(t, 14) } } });
      let p = pose;
      if (lun > 0) {
        const handBox = [990, 575], handFace = [960, 560];
        p = mix(pose, { ...pose, x: 880, y: 742, lean: 0.45, legN: [0.5, 0.6], legF: [0.35, 0.5], armN: { to: handBox } }, lun);
        if (grab > 0) p = { ...p, x: lerp(880, 840, grab), lean: lerp(0.45, 0.15, grab), armN: { to: mix(handBox, handFace, grab) } };
        p.hold = grab > 0 ? phoneHold(1) : null;
        p.e = { lid: 0.25 * grab, refl: grab, look: [0.6, 0.3], brow: -0.4, mouth: 0, bags: 0.3 }; p.tint = 0.85 * grab;
      }
      CH.hero(c, p);
      desk(c, t, { lines: 0.3, box: { lid: lun > 0.6 ? sm(seg(lt, 4.75, 4.95)) : 0, rattle, glow: rattle ? 0.5 + 0.3 * Math.sin(lt * 9) : lun > 0.6 ? 0.6 : 0 }, timer: 1 - lt / 1500, lamp: 1 });
      lampLight(c, 1);
      if (grab > 0) phoneGlow(c, [p.armN.to[0] + 4, p.armN.to[1] - 18], grab);
    });
    LOOK.finish(c);
  },
});

// 7 title ------------------------------------------------------------------------------------------------------------
shot('title', 12, {
  enter: { type: 'dip', dur: 1.0 },
  lines: [{ k: 'n', text: 'Small sessions.', t0: 2.4, t1: 7.95, row: 7 }, { k: 'n', text: 'Every day.', t0: 3.4, t1: 7.95, row: 8, col: C.amber }],
  events: [{ at: 0.6, type: 'title' }],
  draw(c, lt, t) {
    c.fillStyle = '#0B0B0D'; c.fillRect(0, 0, 1920, 1080);
    LOOK.glow(c, 960, 520, 900, '#1E1E24', 0.7, 'lighter');
    const word = 'START', out = clamp((8.0 - lt) / 0.6), zs = 1 + 0.035 * MO.sineInOut(clamp(lt / 8.5));
    c.save(); c.translate(960, 520); c.scale(zs, zs); c.translate(-960, -520);
    c.font = '700 170px Kalam'; c.textBaseline = 'middle'; c.textAlign = 'left';
    const W0 = c.measureText(word).width; let x = 960 - W0 / 2;
    for (let i = 0; i < word.length; i++) { const k = sm(seg(lt, 0.6 + i * 0.12, 0.9 + i * 0.12)); c.globalAlpha = k * out; c.fillStyle = C.text;
      c.fillText(word[i], x, 470 + (1 - k) * 10); x += c.measureText(word[i]).width; }
    const u = sm(seg(lt, 1.4, 2.3)); c.globalAlpha = out; c.strokeStyle = C.amber; c.lineWidth = 9; c.lineCap = 'round';
    if (u > 0) { c.beginPath(); for (let i = 0; i <= 40 * u; i++) { const xx = 960 - W0 / 2 + 10 + (W0 - 20) * i / 40, yy = 560 + Math.sin(i * 0.5) * 3; i ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.stroke(); }
    c.restore();
    if (u > 0) LOOK.glow(c, 960, 560, 300, C.amberDeep, (0.2 + 0.08 * Math.sin(lt * 1.9)) * u * out);
    LOOK.finish(c);
  },
});

// title lines fade with the word
for (const L of SHOTS_DEF[SHOTS_DEF.length - 1].lines) L.t1 = 7.95;

// ---------------------------------------------------------------------------------------------------------------------
TRANSITIONS.dip = (c, A, B, p) => { const a = p < 0.5 ? A : B, k = p < 0.5 ? p * 2 : (1 - p) * 2; c.drawImage(a, 0, 0); c.fillStyle = `rgba(0,0,0,${clamp(k)})`; c.fillRect(0, 0, 1920, 1080); };

// lines -> TEXTS / subtitle cues / notification dings
let acc = 0;
const extraEv = [];
for (const s of SHOTS_DEF) {
  const dur = s.beats * BT, lines = s.lines, userDraw = s.draw;
  s.texts = textsOf(lines, dur);
  for (const L of lines || []) {
    if (L.k === 'cnt') continue;
    const t1 = L.pop ?? L.t1 ?? dur - 0.15;
    const ev = { t: +(acc + L.t0).toFixed(4), type: 'line', text: L.text, t1: +(acc + t1).toFixed(4), kind: L.k };
    if (L.v) ev.voice = L.v === true ? {} : L.v;                 // the shadow speaks this bubble (voice.py)
    extraEv.push(ev);
    if (L.k === 'b') extraEv.push({ t: +(acc + L.t0).toFixed(4), type: 'ding', shot: s.id });
  }
  s.draw = (c, lt, t, me) => { userDraw(c, lt, t, me); drawLines(c, lt, lines, dur); };
  extraEv.push({ t: +acc.toFixed(4), type: 'shot', id: s.id, beats: s.beats });
  acc += dur;
}

// YouTube thumbnail (index.html?thumb): his decided face in the lamp light, the shadow behind, big SESSION 1.
const THUMB = [{ id: 'thumb', beats: 4, lines: [], texts: () => [], draw(c, lt, t) {
  CAM.with(c, { x: 820, y: 520, z: 2.05 }, () => {
    room(c, 2, { hours: 21.0, lit: 0.4 });
    LOOK.glow(c, 700, 420, 520, C.redDeep, 0.45);
    CH.shadow(c, { x: 640, y: 900, s: 2.7, f: 1, ...STAND, lean: 0.3, tilt: 0.18, t: 1.1, armN: { to: [820, 560] }, armF: [0.3, 0.5], sm: 1, eyes: 'narrow' });
    CH.hero(c, { ...SIT, lean: 0.18, tilt: -0.05, band: 1, t, armN: { to: [930, 600] }, armF: { to: [858, 642] }, hold: penHold(),
      e: { brow: 1, mouth: -0.35, look: [1, -0.1], lid: 0 }, warm: 1 });
    desk(c, 2, { lines: 0.4, box: { glow: 0.6 }, timer: 1, lamp: 1 });
    lampLight(c, 1.2);
  });
  c.save(); c.font = '900 132px Nunito'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.strokeStyle = '#000'; c.lineWidth = 18; c.strokeText('SESSION 1.', 1010, 250); c.fillStyle = '#F4F0E6'; c.fillText('SESSION 1.', 1010, 250);
  c.strokeStyle = C.amber; c.lineWidth = 10; c.lineCap = 'round'; c.beginPath(); c.moveTo(1020, 330); c.quadraticCurveTo(1350, 345, 1690, 326); c.stroke(); c.restore();
  LOOK.finish(c, { bars: 0, vig: 0.55 });
} }];
const THUMB_MODE = /thumb/.test(location.search);
SHOTS.film({
  width: 1920, height: 1080, bpm: BPM, background: '#000',
  fonts: [{ family: 'Kalam', url: 'fonts/Kalam-Regular.ttf', desc: { weight: '400' } }, { family: 'Kalam', url: 'fonts/Kalam-Bold.ttf', desc: { weight: '700' } },
    { family: 'Nunito', url: 'fonts/Nunito.ttf', desc: { weight: '200 1000' } }],
  shots: THUMB_MODE ? THUMB : SHOTS_DEF,
  events: THUMB_MODE ? [] : extraEv,
});
SHOTS.preview();
