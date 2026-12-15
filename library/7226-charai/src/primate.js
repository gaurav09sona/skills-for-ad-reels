// src/primate.js - CharPrimate: a side-view monkey rig (long arms, short legs, a long tail on springs).
// CharPrimate.make({ name, body, palette, head }) -> a puppet (contract of extras/puppets/bird.js).
//
// Rig (facing +x, origin on the ground, px, y down):
//   torso   hip H and shoulder S (free points); on all fours S is higher than H (long arms)
//   arms    shoulder, upper arm, forearm (elbow behind), hand from the wrist at an angle
//   legs    hip, thigh, shin (knee forward), a long flat foot from the ankle
//   tail    segs segments, angles relative to the one before; the root carry is a damped spring
//   f       [near hand, far hand, near foot, far foot] = [wrist/ankle x, y, hand/foot angle deg]
// On all fours it runs its own footfall simulation (the one in src/quad.js with primate gaits): a
// diagonal-sequence walk (LH, RF, RH, LF, as monkeys walk) and a bounding lope. Planted hands and feet
// never slide. On two legs (walk legs=2) the steps follow the distance walked. Springs are integrated
// over a fixed window, so any seek order gives the same frame. Docs: docs/ANIMALS-MORE.md.
(function (g) {
  'use strict';
  const D2R = Math.PI / 180, TAU = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const bell = u => (u <= 0 || u >= 1) ? 0 : Math.sin(Math.PI * u);
  const frac = x => x - Math.floor(x);
  const wrap = x => x - Math.round(x);
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const r1 = v => Math.round(v * 10) / 10;
  const win = (x, a, b, c, d) => smooth((x - a) / (b - a)) * (1 - smooth((x - c) / (d - c)));
  const dirv = deg => [Math.cos(deg * D2R), -Math.sin(deg * D2R)];
  const P2 = p => r1(p[0]) + ' ' + r1(p[1]);
  const add = (a, b, k) => [a[0] + b[0] * (k === undefined ? 1 : k), a[1] + b[1] * (k === undefined ? 1 : k)];

  // ---------- gaits: off = touchdown phase of [near hand, far hand, near foot, far foot] ----------
  // diagonal-sequence walk: far foot 0, near hand .25, near foot .5, far hand .75 (LH RF RH LF)
  const GAITS = {
    walk: { off: [0.25, 0.75, 0.5, 0], duty: 0.62, f: 1.0, lift: [0.22, 0.22, 0.2, 0.2], bounce: 0, flex: 0 },
    lope: { off: [0.5, 0.62, 0.08, 0], duty: 0.3, f: 2.4, lift: [0.4, 0.4, 0.32, 0.32], bounce: 0.09, flex: 0.35 },
  };
  function gaitAt(B, vr) {
    const w = smooth((vr - B.runAt + 0.8) / 1.6), a = GAITS.walk, b = GAITS.lope;
    return { off: a.off.map((x, i) => frac(x + wrap(b.off[i] - x) * w)), duty: lerp(a.duty, b.duty, w), f: lerp(a.f + 0.15 * vr, b.f + 0.03 * vr, w),
      lift: a.lift.map((x, i) => lerp(x, b.lift[i], w)), bounce: lerp(a.bounce, b.bounce, w), flex: lerp(a.flex, b.flex, w), w };
  }
  function chainAt(moves, t) {
    let m = null;
    for (const mm of moves || []) if (mm.t0 <= t && mm.t1 > mm.t0) m = mm;
    if (!m) return null;
    let c0 = m;
    for (let k = 0; k < 50; k++) { const pr = moves.find(o => o !== c0 && o.t1 > o.t0 && Math.abs(o.t1 - c0.t0) < 1e-6); if (!pr) break; c0 = pr; }
    return { first: c0, last: m };
  }
  // footfall simulation from the start of the move chain (1/60 s steps): contact points in local px
  function locomote(B, ctx, t) {
    const L = B.L, N = B.neutral;
    const out = { feet: N.map(x => [x, 0]), stance: [1, 1, 1, 1], phase: 0, vr: 0, v: 0, w: 0, bob: 0, g: gaitAt(B, 0) };
    const ch = ctx && ctx.path ? chainAt(ctx.moves, t) : null;
    if (!ch) return out;
    const ts = ch.first.t0, F = Math.sign(ch.first.to[0] - ch.first.from[0]) || 1, x0 = ctx.path(ts).x;
    const D = tt => (ctx.path(tt).x - x0) * F;
    const legs = N.map(nx => ({ st: 1, D: nx, lift: nx, cur: nx, y: 0, s: 0, p: null }));
    let Phi = 0, dPrev = 0, tt = ts, v = 0, G = gaitAt(B, 0), f = 0;
    while (tt < t - 1e-9) {
      const h = Math.min(1 / 60, t - tt); tt += h;
      const d = D(tt); v = (d - dPrev) / h; dPrev = d;
      const vr = Math.abs(v) / L;
      G = gaitAt(B, vr);
      f = G.f * B.fk * clamp(vr / 1.2, 0, 1);
      if (vr < 1.2) {
        let far = 0;
        for (let i = 0; i < 4; i++) far = Math.max(far, Math.abs((legs[i].st ? legs[i].D : legs[i].cur) - d - N[i]));
        if (far > 0.12 * L || legs.some(l => !l.st)) f = Math.max(f, 1.6 * B.fk);
      }
      Phi += f * h;
      for (let i = 0; i < 4; i++) {
        const lg = legs[i], p = frac(Phi - G.off[i]), pp = lg.p === null ? p : lg.p;
        if (lg.p === null) lg.armed = p < G.duty;
        const wrapped = pp - p > 0.5;
        if (wrapped) { if (!lg.st) { lg.st = 1; lg.D = lg.cur; lg.y = 0; } lg.armed = true; }
        else if (!lg.st && p < G.duty && pp >= G.duty) { lg.st = 1; lg.D = lg.cur; lg.y = 0; lg.armed = true; }
        if (lg.st && lg.armed && p >= G.duty && !wrapped) { lg.st = 0; lg.armed = false; lg.lift = lg.D; }
        if (!lg.st) {
          const s = clamp((p - G.duty) / (1 - G.duty), 0, 1), fe = Math.max(f, 0.3);
          const reach = clamp(0.5 * v * G.duty / fe, -0.9 * L, 0.9 * L);
          const tgt = d + v * (1 - s) * (1 - G.duty) / fe + N[i] + reach;
          lg.cur = lerp(lg.lift, tgt, 0.5 - 0.5 * Math.cos(Math.PI * s));
          lg.y = -G.lift[i] * L * (0.5 + 0.5 * clamp(vr / 3, 0, 1)) * Math.pow(bell(s), 0.8); lg.s = s;
        }
        lg.p = p;
      }
    }
    const d = dPrev, vr = Math.abs(v) / L;
    out.phase = Phi; out.v = v; out.vr = vr; out.w = G.w; out.g = G;
    let air = 1;
    for (let i = 0; i < 4; i++) { const lg = legs[i]; out.stance[i] = lg.st; out.feet[i] = [(lg.st ? lg.D : lg.cur) - d, lg.st ? 0 : lg.y, lg.s]; if (lg.st) air = 0; }
    out.bob = (air ? 1 : 0.2) * G.bounce * L * clamp(vr / 3, 0, 1);
    return out;
  }
  function twoBone(A, C, l1, l2, bend) {
    const dx = C[0] - A[0], dy = C[1] - A[1], dd = Math.hypot(dx, dy) || 1e-6, d = clamp(dd, Math.abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3);
    const al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)) * bend, ux = dx / dd, uy = dy / dd;
    const M = [A[0] + (ux * Math.cos(al) - uy * Math.sin(al)) * l1, A[1] + (ux * Math.sin(al) + uy * Math.cos(al)) * l1];
    const ex = C[0] - M[0], ey = C[1] - M[1], el = Math.hypot(ex, ey) || 1;
    return [M, [M[0] + ex / el * l2, M[1] + ey / el * l2]];
  }
  function spring(drv, t, hz, zeta, span) {
    const w = TAU * hz, dt = 1 / 120, n = Math.round(span / dt), t0 = t - n * dt;
    let x = drv(t0), v = 0;
    for (let k = 1; k <= n; k++) { v += (w * w * (drv(t0 + k * dt) - x) - 2 * zeta * w * v) * dt; x += v * dt; }
    return x;
  }
  const blobD = pts => {
    const n = pts.length; let d = 'M' + P2(pts[0]);
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      d += 'C' + P2([p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6]) + ' ' + P2([p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]) + ' ' + P2(p2);
    }
    return d + 'Z';
  };
  const blob = (pts, fill) => `<path d="${blobD(pts)}" fill="${fill}"/>`;
  function limb(a, b, wa, wb, fill) {
    const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1e-6, nx = -dy / l, ny = dx / l, ra = wa / 2, rb = wb / 2;
    return `<path d="M${P2([a[0] + nx * ra, a[1] + ny * ra])}L${P2([b[0] + nx * rb, b[1] + ny * rb])}A${r1(rb)} ${r1(rb)} 0 0 0 ${P2([b[0] - nx * rb, b[1] - ny * rb])}L${P2([a[0] - nx * ra, a[1] - ny * ra])}A${r1(ra)} ${r1(ra)} 0 0 0 ${P2([a[0] + nx * ra, a[1] + ny * ra])}Z" fill="${fill}"/>`;
  }
  const ell = (c, rx, ry, rot, fill) => `<ellipse cx="${r1(c[0])}" cy="${r1(c[1])}" rx="${r1(rx)}" ry="${r1(ry)}" transform="rotate(${r1(rot)} ${r1(c[0])} ${r1(c[1])})" fill="${fill}"/>`;

  // ---------- the monkey ----------
  const BODY = { torso: 54, chest: 30, arm: [31, 31, 13], leg: [24, 24, 17], head: 30, neck: 6, tail: 115, segs: 9,
    walk: 95, run: 300, runAt: 4.2, leap: 330, swing: 260 };

  function make(spec) {
    const b = Object.assign({}, BODY, spec.body || {});
    const c = b.chest, A = b.arm, Lg = b.leg, NT = b.segs;
    const C = Object.assign({ fur: '#7b5234', furDark: '#5d3c25', cap: '#3d2b20', face: '#ecc9a2', faceDark: '#cfa77d', skin: '#5b4537', skinDark: '#45342a',
      eye: '#1d1410', mouth: '#5a2a24', fruit: '#e0a32e', fruitDark: '#b97f1c', leaf: '#5f8f3a', vine: '#6b5a2e' }, spec.palette || {});
    // all fours: wrists under the shoulders on nearly straight arms, knees bent, the back slopes up to the shoulders
    const SH = 0.96 * (A[0] + A[1]) + 0.8 * A[2], HH = 0.8 * (Lg[0] + Lg[1]) + 0.3 * Lg[2];
    const run = Math.sqrt(Math.max(1, b.torso * b.torso - (SH - HH) * (SH - HH)));
    const FOUR = { hx: -run / 2, hy: -HH, sx: run / 2, sy: -SH };
    const B = { L: (A[0] + A[1] + Lg[0] + Lg[1]) / 2, neutral: [run / 2 + 4, run / 2 - 2, -run / 2 + 12, -run / 2 + 18], fk: 1.25, runAt: b.runAt };
    const blink = t => { const k = Math.floor(t / 2.6), bt = k * 2.6 + 0.4 + hash(k + (spec.seed || 9)) * 1.6; return clamp(1 - Math.abs(t - bt) / 0.07, 0, 1); };
    const states = {
      rest: { loop: true, doc: 'rest on all fours: looks about, tail swaying' },
      walk: { travel: 'ground', speed: b.walk, ramp: 0.4, then: 'rest', args: { legs: 4 }, doc: 'walk to= on all fours (diagonal-sequence walk); legs=2 walks upright' },
      run: { travel: 'ground', speed: b.run, ramp: 0.5, then: 'rest', doc: 'run to= (a bounding lope, back flexing)' },
      sit: { loop: true, blend: 0.5, doc: 'sit upright on the haunches, hands on the ground' },
      stand: { loop: true, blend: 0.5, doc: 'stand upright on bent legs, long arms hanging, tail up for balance' },
      scratch: { dur: 1.8, then: 'sit', blend: 0.3, args: { where: 'head' }, doc: 'scratch where=head|side with the near hand (sitting)' },
      pickup: { dur: 3.0, then: 'sit', blend: 0.3, doc: 'reach down, pick up a fruit, bring it to the face and look at it; keeps holding it' },
      hoot: { dur: a => r1(0.42 * (+a.times || 3) + 0.5), then: 'sit', blend: 0.2, args: { times: 3 }, doc: 'hoot times= times with pursed lips, head up' },
      leap: { travel: 'air', speed: b.leap, ramp: 0.45, then: 'rest', doc: 'leap to=: crouch, stretch out in the air, land hands first' },
      swing: { travel: 'ground', speed: b.swing, ramp: 0.6, then: 'rest', doc: 'swing to=: jump up, swing by one arm from a vine overhead, drop and land' },
    };
    // the posture a state leaves the monkey in: 4 all fours, 1 sitting, 2 upright
    const postureOf = (st, args) => st === 'sit' || st === 'scratch' || st === 'pickup' ? 1 : st === 'stand' || (st === 'walk' && +(args || {}).legs === 2) ? 2 : 4;
    const changeAt = (ctx, t) => { let c0 = null, prev = null; for (const ch of ctx.changes || []) if (ch.t <= t) { prev = c0; c0 = ch; } return { cur: c0, prev }; };
    const held = (ctx, t) => (ctx.changes || []).some(ch => ch.state === 'pickup' && t - ch.t > 0.95);

    const SIT = (() => {
      const hx = -8, hy = -9, lean = 12, sx = hx + b.torso * Math.sin(lean * D2R), sy = hy - b.torso * Math.cos(lean * D2R);
      return { hx, hy, sx, sy, f: [[sx + 16, -9, -80], [sx + 10, -9, -80], [hx + 30, -5, 0], [hx + 34, -5, 0]] };
    })();
    const STAND = (() => {
      const hx = 0, hy = -(0.86 * (Lg[0] + Lg[1]) + 0.3 * Lg[2]), lean = 30, sx = hx + b.torso * Math.sin(lean * D2R), sy = hy - b.torso * Math.cos(lean * D2R);
      return { hx, hy, sx, sy, f: [[sx + 8, sy + 0.9 * (A[0] + A[1]), -70], [sx + 3, sy + 0.9 * (A[0] + A[1]), -70], [hx + 7, -0.3 * Lg[2], 0], [hx - 5, -0.3 * Lg[2], 0]] };
    })();
    function base(t, posture) {
      const P = posture === 1 ? SIT : posture === 2 ? STAND : FOUR, br = Math.sin(t * 2.2);
      const p = { hx: P.hx, hy: P.hy, sx: P.sx, sy: P.sy - 0.6 * br, head: posture === 4 ? 4 : 0, neck: 0, jaw: 0, purse: 0, blink: 0, squint: 0,
        tail: [0, 0, 0, 0, 0, 0, 0, 0, 0].slice(0, NT), carry: 0, rot: 0, ox: 0, oy: 0, vine: 0, vx: 0, vy: 0, fruit: 0, fx: 0, fy: 0, hold: 0,
        f: P.f ? P.f.map(q => q.slice()) : null };
      if (!p.f) p.f = B.neutral.map((x, i) => i < 2 ? [x - 0.04 * A[2], -0.8 * A[2], -90] : [x - 0.3 * Lg[2], -0.3 * Lg[2], 0]);
      return p;
    }
    // look about: quick monkey head turns (snaps, then holds)
    function glance(p, t, k) {
      const n = Math.floor(t / 0.9), e = t - n * 0.9, a0 = (hash(n + 3) - 0.5) * 36, a1 = (hash(n + 4) - 0.5) * 36;
      p.head += k * lerp(a0, a1, smooth(e / 0.15));
    }
    const tailBase = posture => posture === 1 ? [-38, -12, -10, -6, 0, 6, 12, 18, 24] : posture === 2 ? [42, 22, 16, 10, 4, -4, -14, -24, -34] : [28, 22, 16, 8, 0, -10, -20, -30, -38];

    function pose(state, since, t, ctx) {
      ctx = ctx || {};
      const args = ctx.args || {}, sd = states[state] || {};
      const dur = +args.for || (typeof sd.dur === 'function' ? sd.dur(args) : sd.dur) || 1e9;
      let posture = postureOf(state, args);
      if (state === 'hoot') { const pr = changeAt(ctx, t - since - 1e-6).cur; posture = pr ? postureOf(pr.state, pr.args) : 4; if (posture === 4) posture = 1; }
      const p = base(t, posture);
      let near = null;   // override of the near arm's wrist target [x, y, handAngle]
      if (state === 'walk' || state === 'run') {
        if (posture === 2) biped(p, t, ctx);
        else {
          const lo = locomote(B, ctx, t), w = lo.w;
          p.f = lo.feet.map((f, i) => i < 2 ? [f[0] - 0.04 * A[2], f[1] - 0.8 * A[2], -90 - 70 * bell(f[2])] : [f[0] - 0.3 * Lg[2], f[1] - 0.3 * Lg[2], -45 * bell(f[2])]);
          const fc = Math.cos(TAU * (lo.phase - 0.1)), k = clamp(lo.vr / 3, 0, 1);
          // lope: the back gathers (hind end comes under) and extends; the body bounds
          p.hx += 0.22 * b.torso * w * fc * k; p.hy -= lo.bob + 3 * w * Math.max(0, fc); p.sy -= lo.bob;
          p.sy += 0.6 * Math.sin(TAU * 2 * lo.phase) * (1 - w);
          p.head -= 6 * w + 4 * w * Math.sin(TAU * lo.phase);
          p.carry = 10 * w;
        }
      } else if (state === 'rest') glance(p, t, 1);
      else if (state === 'sit') { glance(p, t, 0.8); }
      else if (state === 'stand') { glance(p, t, 0.6); p.hx += 1.5 * Math.sin(t * 1.7); p.sx += 2 * Math.sin(t * 1.7 - 0.4); }
      else if (state === 'scratch') {
        const k = win(since, 0, 0.3, dur - 0.3, dur), sc = Math.sin(TAU * 6 * since);
        if (args.where === 'side') near = [lerp(p.hx, p.sx, 0.5) + 6 + 3 * sc, lerp(p.hy, p.sy, 0.5) + 2 * sc, -150];
        else { near = [p.sx - 12 + 3 * sc, p.sy - 34 - 2 * sc, -20]; p.head -= 14 * k; }
        p.squint = 0.8 * k; p.head += 8 * k; p.neck += 4 * k * sc;
        near.push(k);
      } else if (state === 'pickup') {
        const down = win(since, 0, 0.5, 0.75, 1.15), up = smooth((since - 0.85) / 0.4) * (1 - smooth((since - dur + 0.35) / 0.35));
        const G = [p.sx + 34, -4], face = [p.sx + 26, p.sy - 14];
        const w = [lerp(G[0], face[0], up), lerp(G[1], face[1], up)];
        near = [w[0] + 1.5 * Math.sin(TAU * 1.3 * since) * up, w[1] + 2 * Math.sin(TAU * 0.9 * since) * up, lerp(-60, 20, up), Math.max(down, up)];
        p.sx += 8 * down; p.sy += 10 * down; p.head -= 35 * down;
        p.head += -18 * up + 14 * up * Math.sin(TAU * 0.6 * (since - 1)) * smooth((since - 1.3) / 0.3);   // turns it over and peers at it
        p.neck += 6 * up;
        p.fruit = since < 0.15 ? since / 0.15 : 1; p.fx = G[0]; p.fy = G[1];
        p.hold = since > 0.9 ? 1 : 0;
      } else if (state === 'hoot') {
        const n = Math.max(1, Math.round(+args.times || 3)); let h = 0;
        for (let k = 0; k < n; k++) h = Math.max(h, win(since - 0.25 - 0.42 * k, 0, 0.08, 0.22, 0.36));
        const on = win(since, 0, 0.25, dur - 0.25, dur);
        p.purse = on; p.head += 22 * on + 8 * h; p.sy -= 4 * h; p.jaw = 0.4 * h;
        p.carry = 15 * h;
      } else if (state === 'leap') leap(p, t, since, ctx);
      else if (state === 'swing') swing(p, t, since, ctx);
      // held fruit: once picked up it stays in the near hand
      if (state !== 'pickup' && held(ctx, t)) { p.hold = 1; p.fruit = 1; if (posture !== 4 && !near) near = [p.sx + 16, p.sy + 10, 40, 1]; }
      if (near) { const k = near[3] === undefined ? 1 : near[3]; p.f[0] = [lerp(p.f[0][0], near[0], k), lerp(p.f[0][1], near[1], k), lerp(p.f[0][2], near[2], k)]; }
      // tail: a spring on the root carry (posture changes overshoot), a wave down the chain
      const tb = tailBase(posture);
      const drv = tt => { const ch = changeAt(ctx, tt).cur; return ch ? tailBase(postureOf(ch.state, ch.args))[0] : tb[0]; };
      const root = ctx.changes ? spring(drv, t, 1.3, 0.3, 1.2) : tb[0];
      const amp = state === 'run' ? 10 : state === 'walk' ? 7 : 4;
      for (let i = 0; i < NT; i++) p.tail[i] = (i ? tb[i] : root) + amp * Math.sin(TAU * 0.5 * t - 0.7 * i) * (0.4 + i / NT) - (i ? 0 : p.carry);
      p.blink = blink(t);
      return p;
    }
    // upright walk: distance-driven steps (feet never slide), bent knees, arms up for balance, a waddle
    function biped(p, t, ctx) {
      const m = (ctx.moves || []).filter(o => o.t0 <= t).pop();
      if (!m || !ctx.path) return;
      const dist = Math.abs(m.to[0] - m.from[0]), S0 = 0.85 * (Lg[0] + Lg[1]), n = Math.max(1, Math.round(dist / S0)), S = dist / n;
      const d = Math.abs(ctx.path(t).x - m.from[0]), duty = 0.6;
      for (const i of [2, 3]) {
        const o = i === 2 ? 0 : 0.5, u = d / S + o, f = frac(u), nx = p.f[i][0];
        let x, y = p.f[i][1];
        if (f < duty) x = nx + S * (duty / 2 - f);
        else { const s = (f - duty) / (1 - duty); x = nx + S * (-duty / 2 + duty * (0.5 - 0.5 * Math.cos(Math.PI * s))); y -= 0.3 * Lg[1] * bell(s); }
        p.f[i] = [x, y, 0];
      }
      const ph = d / S;
      p.hy -= 2 * Math.abs(Math.sin(Math.PI * ph)); p.sy -= 2 * Math.abs(Math.sin(Math.PI * ph));
      p.head += 3 * Math.sin(TAU * ph);
      p.f[0] = [p.sx + 18, p.sy - 18 + 4 * Math.sin(TAU * ph / 2), 60]; p.f[1] = [p.sx + 10, p.sy - 14 - 4 * Math.sin(TAU * ph / 2), 60];
    }
    // leap: the stage carries the body on an arc; crouch, stretch out, reach forward, land hands first
    function leap(p, t, since, ctx) {
      const m = (ctx.moves || []).filter(o => o.t0 <= t + 1e-9).pop();
      const T = m ? m.t1 - m.t0 : 1, u = since / T, a = LEAP[0], z = LEAP[1];
      const crouch = win(u, 0, a * 0.7, a * 0.8, a), air = win(u, a * 0.85, a + 0.08, z - 0.1, z), land = win(u, z - 0.05, z, 0.95, 1);
      p.hy += 14 * crouch + 8 * land; p.sy += 12 * crouch + 12 * land;
      if (air > 0) {
        const fl = smooth((u - a) / (z - a));
        p.sx = lerp(p.sx, p.hx + b.torso * 0.98, air); p.sy = lerp(p.sy, p.hy - 6 - 10 * (1 - fl), air);
        const reachF = [p.sx + 0.8 * (A[0] + A[1]), p.sy - 14 + 30 * fl];
        p.f[0] = [lerp(p.f[0][0], reachF[0], air), lerp(p.f[0][1], reachF[1], air), lerp(-90, -10, air)];
        p.f[1] = [lerp(p.f[1][0], reachF[0] - 6, air), lerp(p.f[1][1], reachF[1] + 3, air), lerp(-90, -10, air)];
        const trail = [p.hx - 0.75 * (Lg[0] + Lg[1]), p.hy + 6];
        p.f[2] = [lerp(p.f[2][0], trail[0], air), lerp(p.f[2][1], trail[1], air), lerp(0, -60, air)];
        p.f[3] = [lerp(p.f[3][0], trail[0] + 5, air), lerp(p.f[3][1], trail[1] - 3, air), lerp(0, -60, air)];
        p.head += 10 * air; p.carry = 30 * air;
      }
    }
    const LEAP = [0.22, 0.86];
    // swing: grab the end of a vine hanging from overhead, swing under it, let go and drop
    function swing(p, t, since, ctx) {
      const m = (ctx.moves || []).filter(o => o.t0 <= t + 1e-9).pop();
      if (!m || !ctx.path) return;
      const T = m.t1 - m.t0, u = clamp(since / T, 0, 1), D = Math.abs(m.to[0] - m.from[0]);
      const Lh = A[0] + A[1] + b.torso + 0.8 * (Lg[0] + Lg[1]), R = Math.max(60, 0.55 * D), clear = 24;
      const th0 = Math.asin(clamp(0.32 * D / (R + Lh), 0.15, 0.85));
      const anchor = [D / 2, -(clear + Lh + R)];
      const hand = th => [anchor[0] + R * Math.sin(th), anchor[1] + R * Math.cos(th)];
      const feet = th => add(hand(th), [Math.sin(th), Math.cos(th)], Lh);
      const a = 0.2, z = 0.78;
      let X, Y, th = 0, hang = 0;
      if (u < a) {   // jump up to the vine
        const k = smooth((u - 0.06) / (a - 0.06)), F0 = feet(-th0);
        X = lerp(0, F0[0], k); Y = lerp(0, F0[1], k) - 30 * bell(k); th = -th0 * k; hang = k;
        p.hy += 12 * win(u, 0, 0.04, 0.05, 0.08); p.sy += 10 * win(u, 0, 0.04, 0.05, 0.08);
      } else if (u < z) {   // pendulum: fast at the bottom
        const k = (u - a) / (z - a); th = -th0 * Math.cos(Math.PI * k); const F = feet(th); X = F[0]; Y = F[1]; hang = 1;
      } else {   // let go: a short fall to the ground at to=
        const k = smooth((u - z) / (1 - z)), F1 = feet(th0);
        X = lerp(F1[0], D, k); Y = lerp(F1[1], 0, k * k) - 10 * bell(k); th = th0 * (1 - k); hang = 1 - smooth((u - z) / 0.12);
        p.hy += 10 * win(u, 0.93, 0.97, 0.98, 1); p.sy += 12 * win(u, 0.93, 0.97, 0.98, 1);
      }
      const here = Math.abs(ctx.path(t).x - m.from[0]);
      p.ox = X - here; p.oy = Y;
      if (hang > 0) {   // hanging pose: near arm straight up over the head, body long, legs together
        const top = [0, -Lh], sx = 3, sy = top[1] + A[0] + A[1];
        const H2 = [-2, sy + b.torso];
        const mix = (q, r) => [lerp(q[0], r[0], hang), lerp(q[1], r[1], hang)];
        const S2 = mix([p.sx, p.sy], [sx, sy]), Hh = mix([p.hx, p.hy], H2);
        p.sx = S2[0]; p.sy = S2[1]; p.hx = Hh[0]; p.hy = Hh[1];
        p.f[0] = [lerp(p.f[0][0], 0, hang), lerp(p.f[0][1], top[1] + 4, hang), lerp(p.f[0][2], 90, hang)];
        p.f[1] = [lerp(p.f[1][0], 16, hang), lerp(p.f[1][1], sy + 30, hang), lerp(p.f[1][2], -60, hang)];
        const sw = 12 * Math.sin(th * 2);
        p.f[2] = [lerp(p.f[2][0], -4 + sw, hang), lerp(p.f[2][1], -4, hang), lerp(p.f[2][2], -50, hang)];
        p.f[3] = [lerp(p.f[3][0], 4 + sw, hang), lerp(p.f[3][1], -8, hang), lerp(p.f[3][2], -50, hang)];
        p.rot = -th / D2R * hang; p.vx = 0; p.vy = -Lh;
        p.head += 20 * hang; p.carry = -20 * hang;
      }
      p.vine = 1; p.ax = anchor[0] - X; p.ay = anchor[1] - Y; p.gx = hand(th)[0] - X; p.gy = hand(th)[1] - Y;
    }
    // leap timing: crouch, then the arc, then a landing crouch
    function ease(u, m) {
      if (m.travel === 'air') return clamp((u - LEAP[0]) / (LEAP[1] - LEAP[0]), 0, 1);
      return smooth(u);
    }

    // ---- render ----
    function render(p) {
      const H = [p.hx, p.hy], S = [p.sx, p.sy], dx = S[0] - H[0], dy = S[1] - H[1], Ls = Math.hypot(dx, dy) || 1;
      const u = [dx / Ls, dy / Ls], n = [u[1], -u[0]], pitch = Math.atan2(-dy, dx) / D2R;
      const at = (s, h) => add(add(H, u, s * Ls), n, h * c);
      const arm = i => {
        const w = p.f[i], hd = dirv(w[2]);
        const root = add(S, [i === 1 ? -2 : 0, 0]), [el, wr] = twoBone(root, [w[0], w[1]], A[0], A[1], 1);
        return { root, el, wr, tip: add(wr, hd, A[2]) };
      };
      const leg = i => {
        const w = p.f[i], fd = dirv(w[2]);
        const root = add(H, [i === 3 ? 3 : 0, 0]), [kn, an] = twoBone(root, [w[0], w[1]], Lg[0], Lg[1], -1);
        return { root, kn, an, toe: add(an, fd, Lg[2]), heel: add(an, fd, -0.25 * Lg[2]) };
      };
      const drawArm = i => {
        const J = arm(i), col = i ? C.furDark : C.fur, sk = i ? C.skinDark : C.skin;
        return limb(J.root, J.el, 0.42 * c, 0.3 * c, col) + limb(J.el, J.wr, 0.3 * c, 0.24 * c, col) + limb(J.wr, J.tip, 0.24 * c, 0.2 * c, sk);
      };
      const drawLeg = i => {
        const J = leg(i), col = i === 3 ? C.furDark : C.fur, sk = i === 3 ? C.skinDark : C.skin;
        return limb(J.root, J.kn, 0.6 * c, 0.34 * c, col) + limb(J.kn, J.an, 0.34 * c, 0.24 * c, col) + limb(J.heel, J.toe, 0.24 * c, 0.18 * c, sk);
      };
      // tail
      const tp = [at(-0.02, 0.1)];
      let ta = 180;
      const sl = b.tail / NT;
      for (let i = 0; i < NT; i++) { ta -= p.tail[i]; const q = tp[i], d = dirv(ta); tp.push([q[0] + d[0] * sl, Math.min(q[1] + d[1] * sl, -0.06 * c + (p.oy || 0) * 0)]); }
      let tail = '';
      for (let i = 0; i < NT; i++) tail += limb(tp[i], tp[i + 1], lerp(0.3, 0.14, i / NT) * c, lerp(0.3, 0.14, (i + 1) / NT) * c, C.furDark);
      const torso = [at(-0.12, 0.05), at(-0.06, 0.5), at(0.3, 0.55), at(0.75, 0.62), at(1.06, 0.45), at(1.12, 0), at(1.02, -0.5), at(0.7, -0.52), at(0.4, -0.42), at(0.05, -0.48)];
      // head
      const N0 = at(1.0, 0.3), nd = dirv(pitch * 0.4 + 15 + p.neck), N1 = add(N0, nd, b.neck);
      const kit = { r1, P2, blob, limb, ell, dirv, lerp, C, B: b };
      const headSvg = spec.head ? spec.head(p, b, C, kit) : ell([0.5 * b.head, -0.3 * b.head], 0.5 * b.head, 0.45 * b.head, 0, C.fur);
      let o = '';
      if (p.vine) {
        const G = [p.gx, p.gy], An = [p.ax, p.ay];
        o += `<path d="M${P2([An[0], An[1] - 900])}L${P2(An)}L${P2(G)}" stroke="${C.vine}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
      }
      if (p.fruit && !p.hold) o += fruit([p.fx, p.fy - 5], p.fruit);
      let body = drawArm(1) + drawLeg(3) + tail + blob(torso, C.fur) + drawLeg(2) + `<g transform="translate(${P2(N1)}) rotate(${r1(-p.head)})">${headSvg}</g>` + drawArm(0);
      if (p.hold) { const J = arm(0); body += fruit(add(J.wr, dirv(p.f[0][2]), 0.7 * A[2]), 1); }
      if (p.rot) body = `<g transform="rotate(${r1(p.rot)} ${P2([p.vx, p.vy])})">${body}</g>`;
      o += body;
      if (p.ox || p.oy) o = `<g transform="translate(${P2([p.ox, p.oy])})">${o}</g>`;
      return o;
    }
    const fruit = (q, k) => ell(q, 5.5 * k, 6.5 * k, 0, C.fruit) + ell([q[0] + 1.6 * k, q[1] + 1.2 * k], 2.5 * k, 3.6 * k, 0, C.fruitDark) + ell([q[0] + 2, q[1] - 7 * k], 3 * k, 1.4 * k, -30, C.leaf);

    return { name: spec.name || 'monkey', height: Math.round(-STAND.sy + 1.1 * b.head), initial: 'rest', blend: 0.3, primate: true, body: b, rig: B,
      states, pose, render, ease, locomote: (ctx, t) => locomote(B, ctx, t), draw: (t, state, since) => render(pose(state, since, t, {})) };
  }

  const CharPrimate = { make, GAITS, gaitAt, locomote };
  g.CharPrimate = CharPrimate;
  if (typeof module !== 'undefined' && module.exports) module.exports = CharPrimate;
})(typeof globalThis !== 'undefined' ? globalThis : this);
