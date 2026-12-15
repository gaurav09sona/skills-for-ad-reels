// src/hopper.js - CharHopper: a side-view leaper (frogs, toads) for puppets. A frog file calls
// CharHopper.make({ name, body, palette, spots }) and registers the result in CharPuppets (see
// extras/puppets/frog.js and docs/ANIMALS-OTHER.md). The result follows the puppet contract of
// extras/puppets/bird.js: states, pose(state, since, t, ctx) -> numbers, render(numbers) -> SVG.
//
// Rig (side view, facing +x, origin on the ground under the sitting body, px, h up in the maths, y down in SVG):
//   body    a rigid blob about the hip joint H, pitched by psi (degrees, nose up +); squash sq keeps the volume
//   hind    hip, thigh, shin, long foot (ankle to toe tip); the knee folds forward, the foot lies forward when sitting
//   front   shoulder, upper arm, forearm, hand; the elbow points back
// A jump (hop, leap) is: anticipation (deeper crouch, x still), push (the hip travels along the launch line while
// the toes stay planted: hip and knee open first, then the heel lifts about the toes), a ballistic flight (x at a
// constant speed, height a parabola, body along the path, hind legs trailing straight, front legs tucked then
// reaching), landing (hands touch first where they will stay, the body squashes, hind legs fold back under).
// The stage moves x through ease(); pose reads the real x from ctx so planted hands and toes never slide.
(function (g) {
  'use strict';
  const D2R = Math.PI / 180, TAU = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const bell = u => (u <= 0 || u >= 1) ? 0 : Math.sin(Math.PI * u);
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const r1 = v => Math.round(v * 10) / 10;
  const r2 = v => Math.round(v * 100) / 100;
  const dirv = a => [Math.cos(a * D2R), Math.sin(a * D2R)];
  const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const angOf = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]) / D2R;
  const angLerp = (a, b, u) => a + ((((b - a) % 360) + 540) % 360 - 180) * u;

  // ---------- body from numbers ----------
  // lengths in body lengths (snout to rump); the body frame has the hip joint at the origin, x toward the snout, y up
  const BODY = { length: 50, thigh: 0.52, shin: 0.5, foot: 0.64, arm: 0.2, fore: 0.21, hand: 0.13, eye: 0.095, sac: 1,
    sitPitch: 24, hipHeight: 0.17, legWidth: 1 };
  const OUT = [[-0.16, 0.03], [-0.11, 0.15], [0.1, 0.23], [0.34, 0.24], [0.52, 0.24], [0.68, 0.19], [0.81, 0.11], [0.885, 0.03],
    [0.86, -0.04], [0.68, -0.1], [0.42, -0.15], [0.14, -0.15], [-0.08, -0.09]];
  const BELLY = [[-0.07, -0.08], [0.14, -0.14], [0.42, -0.14], [0.68, -0.09], [0.84, -0.04], [0.68, -0.05], [0.42, -0.07], [0.14, -0.07]];
  const SHOULDER = [0.44, -0.06], EYE = [0.6, 0.2], MOUTH = [0.86, -0.01], THROAT = [0.66, -0.1];
  // per-jump timings (s) and shape: ta anticipation, tp push, tf flight, tl landing; ang launch angle; crouch in body lengths
  const KIND = {
    leap: { ta: 0.26, tp: 0.16, tf: 0.44, tl: 0.32, ang: 34, crouch: 0.085, cap: 0.22 },
    hop: { ta: 0.15, tp: 0.1, tf: 0.26, tl: 0.18, ang: 46, crouch: 0.055, cap: 0.35 },
  };
  for (const k in KIND) KIND[k].T = r2(KIND[k].ta + KIND[k].tp + KIND[k].tf + KIND[k].tl);
  const CRAWL = 0.6;

  function ik(A, T, l1, l2, pref) {   // two bones from A toward T; the middle joint on the side of pref (a direction, or 1)
    const dx = T[0] - A[0], dy = T[1] - A[1], d0 = Math.hypot(dx, dy) || 1e-6;
    const d = clamp(d0, Math.abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3), u = [dx / d0, dy / d0];
    const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
    const p = [-u[1], u[0]], s = pref === 1 || p[0] * pref[0] + p[1] * pref[1] >= 0 ? 1 : -1;   // pref 1: always the left side of A->T
    const M = [A[0] + u[0] * a + p[0] * h * s, A[1] + u[1] * a + p[1] * h * s];
    return [M, add(A, u, d)];
  }
  const fk = (A, angs, lens) => { const out = []; let p = A; for (let i = 0; i < angs.length; i++) { p = add(p, dirv(angs[i]), lens[i]); out.push(p); } return out; };

  function bodyOf(spec) {
    const b = Object.assign({}, BODY, (spec && spec.body) || {});
    const L = b.length;
    b.th = b.thigh * L; b.sh = b.shin * L; b.ft = b.foot * L; b.ua = b.arm * L; b.fa = b.fore * L; b.hd = b.hand * L;
    b.hip = [-0.3 * L, b.hipHeight * L]; b.psi = b.sitPitch;
    b.heel = [b.hip[0] + 0.07 * L, 0.035 * L]; b.toe = [b.heel[0] + b.ft, 0.02 * L];
    const sh = add(b.hip, rot(SHOULDER, b.psi), L);
    b.wrist = [sh[0] + 0.06 * L, 0.035 * L]; b.handTip = [b.wrist[0] + b.hd, 0.015 * L];
    // the sitting legs, as absolute angles relative to the body pitch (for folding in the air)
    const fwd = dirv(b.psi), back = [-fwd[0], -fwd[1]];
    const [kn] = ik(b.hip, b.heel, b.th, b.sh, 1);
    b.hindRel = [angOf(b.hip, kn) - b.psi, angOf(kn, b.heel) - b.psi, angOf(b.heel, b.toe) - b.psi];
    const [el] = ik(sh, b.wrist, b.ua, b.fa, back);
    b.frontRel = [angOf(sh, el) - b.psi, angOf(el, b.wrist) - b.psi, angOf(b.wrist, b.handTip) - b.psi];
    b.height = r1(add(b.hip, rot([EYE[0], EYE[1] + b.eye], b.psi), L)[1] + 2);
    return b;
  }
  function rot(p, deg) { const c = Math.cos(deg * D2R), s = Math.sin(deg * D2R); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; }
  const shoulderOf = (B, H, psi) => add(H, rot(SHOULDER, psi), B.length);
  // the push: the hip lifts first, then drives forward along the launch line, speeding up to leave at about the
  // flight speed; the toes stay planted, the foot stays flat until thigh and shin are nearly straight, then the
  // heel lifts and the foot rolls over the toes (hip and knee open first, the ankle last)
  function pushHip(B, J, v) {
    const a = J.K.ang * D2R;
    return [J.Hc[0] + J.S * Math.cos(a) * Math.pow(v, 1.7), J.Hc[1] + J.S * Math.sin(a) * Math.pow(v, 1.1)];
  }
  function hindPush(B, H) {
    const lim = 0.985 * (B.th + B.sh), toe = B.toe, heel = B.heel;
    let an = heel.slice();
    if (Math.hypot(H[0] - heel[0], H[1] - heel[1]) > lim) {
      const dx = H[0] - toe[0], dy = H[1] - toe[1], d = Math.hypot(dx, dy), u = [dx / d, dy / d];
      if (d >= lim + B.ft) an = add(toe, u, B.ft);
      else {   // the circle (toe, foot) meets the circle (hip, lim): the upper point
        const a = (B.ft * B.ft - lim * lim + d * d) / (2 * d), h = Math.sqrt(Math.max(0, B.ft * B.ft - a * a));
        const c1 = [toe[0] + u[0] * a - u[1] * h, toe[1] + u[1] * a + u[0] * h], c2 = [toe[0] + u[0] * a + u[1] * h, toe[1] + u[1] * a - u[0] * h];
        an = c1[1] > c2[1] ? c1 : c2;
      }
    }
    const [kn] = ik(H, an, B.th, B.sh, 1);
    kn[1] = Math.max(kn[1], 0.04 * B.length);
    return [kn, an, toe.slice()];
  }

  // ---------- a jump ----------
  // d: distance of this jump (body px), H: apex height above the chord (body px)
  function plan(B, kind, d, H) {
    const K = KIND[kind], L = B.length;
    const Hc = [B.hip[0], B.hip[1] - K.crouch * L];
    const a = K.ang * D2R, ca = Math.cos(a), sa = Math.sin(a);
    const Lt = 0.985 * (B.th + B.sh + B.ft), vx = Hc[0] - B.toe[0], vy = Hc[1] - B.toe[1];
    const bq = 2 * (vx * ca + vy * sa), cq = vx * vx + vy * vy - Lt * Lt;
    const Sf = (-bq + Math.sqrt(Math.max(0, bq * bq - 4 * cq))) / 2;   // stroke to full extension
    const S = Math.max(0, Math.min(Sf, K.cap * d)), P1 = [Hc[0] + S * ca, Hc[1] + S * sa];
    // touchdown: hands reach the spot where they will rest when sitting again
    const psiT = kind === 'leap' ? -22 : -12, q2 = d + B.hip[0] - (kind === 'leap' ? 0.24 : 0.1) * L;
    const so = rot(SHOULDER, psiT).map(v => v * L), W = [d + B.wrist[0], B.wrist[1]], R = 0.95 * (B.ua + B.fa);
    const dq = W[0] - (q2 + so[0]);
    const P2 = [q2, W[1] + Math.sqrt(Math.max(R * R - dq * dq, 0.09 * R * R)) - so[1]];
    const ext = Sf > 0 ? S / Sf : 1, leap = kind === 'leap';
    return { K, kind, d, Hc, S, ext, open: leap ? 1 : 0.3 + 0.7 * ext, fold: leap ? 0.18 : 0.22 + 0.45 * (1 - ext), foldAt: leap ? 0.72 : 0.6 - 0.3 * (1 - ext), P1, P2, psiT, W, Hap: Math.max(H, 0.2 * L, P2[1] - P1[1] + 0.15 * L), psiP: 0.8 * K.ang };
  }
  // hip [q, h], pitch, squash and the phase at time tau of the jump
  function hipAt(B, J, tau) {
    const K = J.K, L = B.length;
    if (tau < K.ta) { const c = smooth(tau / K.ta); return { ph: 'a', v: tau / K.ta, H: [lerp(B.hip[0], J.Hc[0], c), lerp(B.hip[1], J.Hc[1], c)], psi: B.psi - 3 * c, sq: 0.14 * c }; }
    tau -= K.ta;
    if (tau < K.tp) {
      const v = tau / K.tp;
      return { ph: 'p', v, H: pushHip(B, J, v), psi: lerp(B.psi - 3, J.psiP, smooth(v)), sq: lerp(0.14, -0.1, smooth(v)) };
    }
    tau -= K.tp;
    if (tau < K.tf) {
      const w = tau / K.tf, dq = J.P2[0] - J.P1[0], dh = (J.P2[1] - J.P1[1]) + 4 * J.Hap * (1 - 2 * w);
      const tan = clamp((J.kind === 'leap' ? 0.75 : 0.45) * Math.atan2(dh, Math.max(1e-3, dq)) / D2R, -30, 42);
      let psi = lerp(J.psiP, tan, smooth(w / 0.2));
      psi = lerp(psi, J.psiT, smooth((w - 0.7) / 0.3));
      return { ph: 'f', v: w, H: [lerp(J.P1[0], J.P2[0], w), lerp(J.P1[1], J.P2[1], w) + 4 * J.Hap * w * (1 - w)], psi, sq: -0.1 * (1 - smooth(w / 0.5)) };
    }
    tau -= K.tf;
    const v = clamp(tau / K.tl, 0, 1), c = smooth(v), dip = bell(Math.min(1, v / 0.75)), cs = 1 - Math.pow(1 - v, 2.2);   // the body slides on over the planted hands
    return { ph: 'l', v, H: [lerp(J.P2[0], J.d + B.hip[0], cs), lerp(J.P2[1], B.hip[1], c) - 0.05 * L * dip], psi: lerp(J.psiT, B.psi, smooth((v - 0.12) / 0.88)), sq: 0.24 * dip };
  }

  function make(spec) {
    const B = bodyOf(spec), L = B.length;
    const C = Object.assign({ skin: '#7fb04a', skinDark: '#5b8834', spot: '#3d6a2a', belly: '#efe7c6', bellyDark: '#cfc29a',
      eye: '#e3b23c', pupil: '#1b1714', mask: '#4a5a2a', tongue: '#e9737f', mouth: '#7b2f35' }, spec.palette || {});
    const spots = spec.spots || [[0.08, 0.14, 0.05], [0.28, 0.19, 0.045], [0.18, 0.06, 0.035], [0.42, 0.15, 0.03]];
    const FAR = [0.05 * L, 0.025 * L];   // far limbs drawn this much forward and up, one shade darker

    // ---------- limbs ----------
    function hindPlanted(H, psi, heel, toe) {
      const [kn, an] = ik(H, heel, B.th, B.sh, 1);
      return [kn, an, toe.slice()];
    }
    const hindFK = (H, angs) => fk(H, angs, [B.th, B.sh, B.ft]);
    const angsOf = (R, j) => [angOf(R, j[0]), angOf(j[0], j[1]), angOf(j[1], j[2])];
    function frontPlanted(H, psi, wrist, tip) {
      const S = shoulderOf(B, H, psi), [el, wr] = ik(S, wrist, B.ua, B.fa, dirv(psi + 180));
      return [el, wr, add(wr, sub(tip, wrist))];
    }
    const frontFK = (H, psi, angs) => fk(shoulderOf(B, H, psi), angs, [B.ua, B.fa, B.hd]);
    const blendAngs = (a, b, u) => a.map((v, i) => angLerp(v, b[i], u));
    const rel = (arr, psi) => arr.map(v => v + psi);
    const TUCK = [-150, -35, -15], TRAIL = [192, 192, 186];

    function jumpPose(J, tau, p) {
      const K = J.K, hp = hipAt(B, J, tau), H = hp.H, psi = hp.psi;
      p.H = H; p.psi = psi; p.sq = hp.sq;
      let hind, front;
      if (hp.ph === 'a') { hind = hindPlanted(H, psi, B.heel, B.toe); front = frontPlanted(H, psi, B.wrist, B.handTip); }
      else if (hp.ph === 'p') {
        hind = hindPush(B, H);
        const fp = frontPlanted(H, psi, B.wrist, B.handTip), S = shoulderOf(B, H, psi);
        front = fk(S, blendAngs(angsOf(S, fp), rel(TUCK, psi), smooth(hp.v * 1.3)), [B.ua, B.fa, B.hd]);
      } else {
        const push = angsOf(J.P1, hindPush(B, J.P1));
        if (hp.ph === 'f') {
          const w = hp.v;
          // a full leap trails the legs straight; a short hop only half-opens them and folds sooner
          let a = blendAngs(push, rel(TRAIL, psi), smooth(w / 0.28) * J.open);
          a = blendAngs(a, rel(B.hindRel, psi), J.fold * smooth((w - J.foldAt) / (1 - J.foldAt)));
          hind = hindFK(H, a);
          for (const j of hind) j[1] = Math.max(j[1], 0.012 * L);
          const S = shoulderOf(B, H, psi), [el, wr] = ik(S, J.W, B.ua, B.fa, dirv(psi + 180));
          const reach = [angOf(S, el), angOf(el, wr), psi - 5];
          front = fk(S, blendAngs(rel(TUCK, psi), reach, smooth((w - 0.4) / 0.42)), [B.ua, B.fa, B.hd]);
        } else {
          const v = hp.v, f0 = hipAt(B, J, K.ta + K.tp + K.tf - 1e-6);
          let a0 = blendAngs(push, rel(TRAIL, f0.psi), J.open);
          a0 = blendAngs(a0, rel(B.hindRel, f0.psi), J.fold);
          hind = hindFK(H, blendAngs(a0, rel(B.hindRel, psi), smooth(v / 0.85)));
          for (const j of hind) j[1] = Math.max(j[1], 0.012 * L);
          front = frontPlanted(H, psi, J.W, [J.W[0] + B.hd, B.handTip[1]]);
        }
      }
      p.hind = hind; p.front = front;
      return p;
    }

    function crawlPose(m, k, f, sl, oq, p) {
      const H = [B.hip[0] + oq + 0.0, B.hip[1] - 0.03 * L + 0.008 * L * Math.sin(TAU * 2 * f)], psi = B.psi - 6 + 2 * Math.sin(TAU * f);
      const sw = (lo) => { const u = smooth((f - lo) / 0.5); return [u * sl, 0.07 * L * bell((f - lo) / 0.5)]; };
      const A = sw(0), Bb = sw(0.5);
      const hindAt = o => hindPlanted(H, psi, [B.heel[0] + o[0], B.heel[1] + o[1]], [B.toe[0] + o[0], B.toe[1] + o[1] * 0.6]);
      const frontAt = o => frontPlanted(H, psi, [B.wrist[0] + o[0], B.wrist[1] + o[1]], [B.handTip[0] + o[0], B.handTip[1] + o[1]]);
      p.H = H; p.psi = psi; p.hind = hindAt(Bb); p.front = frontAt(A); p.hindFar = hindAt(A); p.frontFar = frontAt(Bb);
      return p;
    }

    function blinkAt(t) { const k = Math.floor(t / 2.7), bt = k * 2.7 + 0.5 + hash(k + 3) * 1.6; return clamp(1 - Math.abs(t - bt) / 0.07, 0, 1); }
    function findMove(ctx, t, since) {
      const ms = ctx.moves || [], t0 = t - since;
      let m = ms.find(o => Math.abs(o.t0 - t0) < 1e-6);
      if (!m) for (const o of ms) if (o.t0 <= t + 1e-9) m = o;
      return m;
    }

    function pose(state, since, t, ctx) {
      ctx = ctx || {};
      const sc = ctx.scale || 1, args = ctx.args || {};
      const p = { H: B.hip.slice(), psi: B.psi + 0.6 * Math.sin(t * 1.3), sq: 0, hind: null, front: null, sac: 0.06 + 0.05 * Math.sin(t * TAU * 2.3), blink: blinkAt(t),
        eye: [0, 0], jaw: 0, tg: [0, 0, 0], breath: 0.012 * Math.sin(t * 1.9) };
      const sd = states[state] || {};
      if (sd.travel) {
        const m = findMove(ctx, t, since);
        if (m && Math.abs(m.to[0] - m.from[0]) > 1e-6) {
          const dW = Math.abs(m.to[0] - m.from[0]), dir = Math.sign(m.to[0] - m.from[0]), n = Math.max(1, m.n || 1), T = m.step || 1;
          const tt = clamp(t - m.t0, 0, n * T), k = Math.min(n - 1, Math.floor(tt / T)), tau = tt - k * T;
          const d = dW / n / sc, oq = ((ctx.x === undefined ? m.from[0] : ctx.x) - m.from[0]) * dir / sc - k * d;
          if (state === 'crawl') crawlPose(m, k, tau / T, d, oq, p);
          else {
            const J = plan(B, state, d, state === 'hop' ? (+args.height > 0 ? +args.height / sc : 0.5 * L) : clamp(0.28 * d, 0.6 * L, 2.6 * L));
            jumpPose(J, Math.min(tau, J.K.T), p);
            p.sac = 0;
          }
          // local x: subtract where the stage has put the origin (planted feet stay put whatever the ease did)
          const sh = j => j && (j[0] -= oq);
          sh(p.H); for (const a of [p.hind, p.front, p.hindFar, p.frontFar]) if (a) a.forEach(sh);
        }
      }
      if (!p.hind) { p.hind = hindPlanted(p.H, p.psi, B.heel, B.toe); p.front = frontPlanted(p.H, p.psi, B.wrist, B.handTip); }
      if (state === 'croak') {
        const per = 0.62, n = Math.max(1, Math.round(+args.times || 2)), i = Math.floor(since / per);
        if (i < n) {
          const u = since - i * per, s = smooth(u / 0.2) * (1 - smooth((u - 0.4) / 0.18));
          p.sac = Math.max(p.sac, s * (1 + 0.04 * Math.sin(u * 70))); p.psi += 4 * s; p.breath -= 0.03 * s;
        }
      }
      if (state === 'tongue' || state === 'look') {
        let w = null;
        if (args.at !== undefined && args.at !== '' && args.at !== 'front' && ctx.place) w = ctx.place(args.at);
        const f = ctx.facing || 1, mo = add(p.H, rot(MOUTH, p.psi), L);
        let tx = mo[0] + L, th = mo[1];
        if (w) { tx = (w[0] - ctx.x) * f / sc; th = (ctx.y - w[1]) / sc; }
        const dx = tx - mo[0], dh = th - mo[1], dd = Math.hypot(dx, dh) || 1;
        if (state === 'look') {
          const k = smooth(since / 0.3);
          p.eye = [r2(clamp(dx / dd, -1, 1) * k), r2(clamp(dh / dd, -1, 1) * k)];
          if (dx > 0) p.psi += k * clamp(Math.atan2(dh, dx) / D2R * 0.3, -6, 9);
        } else {
          const ext = since < 0.05 ? 0 : since < 0.13 ? smooth((since - 0.05) / 0.08) : since < 0.2 ? 1 : 1 - smooth((since - 0.2) / 0.16);
          const lunge = bell(clamp(since / 0.45, 0, 1));
          p.psi += lunge * clamp(Math.atan2(dh, Math.abs(dx)) / D2R * 0.25, -8, 8); p.H[0] += 0.04 * L * lunge;
          p.jaw = bell(clamp((since - 0.02) / 0.38, 0, 1));
          const len = Math.min(dd, 1.6 * L) * ext;
          p.tg = [r1(mo[0] + dx / dd * len), r1(mo[1] + dh / dd * len), r2(ext)];
          p.eye = [0.6, 0];
          p.front = frontPlanted(p.H, p.psi, B.wrist, B.handTip);
        }
      }
      if (sd.travel || state === 'tongue') p.blink = 0;
      p.H = p.H.map(r1); p.hind = p.hind.map(j => j.map(r1)); p.front = p.front.map(j => j.map(r1));
      p.hindFar = (p.hindFar || p.hind).map(j => j.map(r1)); p.frontFar = (p.frontFar || p.front).map(j => j.map(r1));
      p.psi = r1(p.psi); p.sq = r2(p.sq); p.sac = r2(p.sac); p.breath = r2(p.breath); p.jaw = r2(p.jaw); p.blink = r2(p.blink);
      return p;
    }

    // ---------- drawing ----------
    const Y = q => [r1(q[0]), r1(-q[1])];           // h up -> SVG y down
    const PS = q => { const v = Y(q); return v[0] + ' ' + v[1]; };
    function blobD(pts) {
      const n = pts.length, P = pts.map(Y);
      let d = 'M' + P[0][0] + ' ' + P[0][1];
      for (let i = 0; i < n; i++) {
        const p0 = P[(i - 1 + n) % n], p1 = P[i], p2 = P[(i + 1) % n], p3 = P[(i + 2) % n];
        d += `C${r1(p1[0] + (p2[0] - p0[0]) / 6)} ${r1(p1[1] + (p2[1] - p0[1]) / 6)} ${r1(p2[0] - (p3[0] - p1[0]) / 6)} ${r1(p2[1] - (p3[1] - p1[1]) / 6)} ${p2[0]} ${p2[1]}`;
      }
      return d + 'Z';
    }
    function bone(a, b, wa, wb, fill) {
      const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1e-6, nx = -dy / l, ny = dx / l, ra = wa / 2, rb = wb / 2;
      return `<path d="M${PS([a[0] + nx * ra, a[1] + ny * ra])}L${PS([b[0] + nx * rb, b[1] + ny * rb])}L${PS([b[0] - nx * rb, b[1] - ny * rb])}L${PS([a[0] - nx * ra, a[1] - ny * ra])}Z" fill="${fill}"/>` +
        `<circle cx="${Y(a)[0]}" cy="${Y(a)[1]}" r="${r1(ra)}" fill="${fill}"/><circle cx="${Y(b)[0]}" cy="${Y(b)[1]}" r="${r1(rb)}" fill="${fill}"/>`;
    }
    const bar = (a, b, u, w, col) => { const c = add(a, sub(b, a), u), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * w / 2, ny = (b[0] - a[0]) / l * w / 2;
      return `<path d="M${PS([c[0] + nx, c[1] + ny])}L${PS([c[0] - nx, c[1] - ny])}" stroke="${col}" stroke-width="${r1(0.045 * L)}" stroke-linecap="round"/>`; };
    function digits(base, tip, n, spread, len, w, col, web) {
      const a0 = angOf(base, tip);
      let o = '';
      const tips = [];
      for (let i = 0; i < n; i++) { const a = a0 + spread * (i - (n - 1) / 2); tips.push(add(base, dirv(a), len)); }
      if (web) o += `<path d="M${PS(base)}${tips.map(q => 'L' + PS(add(base, sub(q, base), 0.8))).join('')}Z" fill="${web}"/>`;
      for (const q of tips) o += `<path d="M${PS(base)}L${PS(q)}" stroke="${col}" stroke-width="${r1(w)}" stroke-linecap="round"/><circle cx="${Y(q)[0]}" cy="${Y(q)[1]}" r="${r1(w * 0.75)}" fill="${col}"/>`;
      return o;
    }
    function hindLeg(H, j, col, web, marks) {
      const lw = B.legWidth, [kn, an, toe] = j, mid = add(an, sub(toe, an), 0.55);
      let o = bone(an, mid, 0.075 * L * lw, 0.05 * L * lw, col) + digits(mid, toe, 3, 13, 0.45 * B.ft, 0.03 * L * lw, col, web);
      o += bone(kn, an, 0.1 * L * lw, 0.06 * L * lw, col);
      if (marks) o += bar(kn, an, 0.35, 0.09 * L * lw, C.spot) + bar(kn, an, 0.7, 0.07 * L * lw, C.spot);
      o += bone(H, kn, 0.2 * L * lw, 0.1 * L * lw, col);
      if (marks) o += bar(H, kn, 0.55, 0.15 * L * lw, C.spot) + bar(H, kn, 0.85, 0.1 * L * lw, C.spot);
      return o;
    }
    function frontLeg(S, j, col) {
      const lw = B.legWidth, [el, wr, tip] = j;
      return bone(S, el, 0.08 * L * lw, 0.065 * L * lw, col) + bone(el, wr, 0.065 * L * lw, 0.05 * L * lw, col) + digits(wr, tip, 3, 26, B.hd, 0.028 * L * lw, col, null);
    }

    function render(p) {
      const H = p.H, psi = p.psi, sq = p.sq || 0, ax = 1 + 0.5 * sq, ay = (1 - sq) * (1 + (p.breath || 0));
      const bp = q => add(H, rot([q[0] * ax, q[1] * ay], psi), L);
      const S = shoulderOf(B, H, psi);
      const far = j => j.map(q => add(q, FAR));
      let o = '';
      // far limbs behind the body, in the shadow tone
      o += hindLeg(add(H, FAR), far(p.hindFar), C.skinDark, C.skinDark, false) + frontLeg(add(S, FAR), far(p.frontFar), C.skinDark);
      // tongue behind the lower jaw
      const mo = bp(MOUTH);
      if (p.jaw > 0.02) o += `<path d="M${PS(bp([0.5, -0.02]))}L${PS(mo)}L${PS(bp([0.84, -0.04 - 0.12 * p.jaw]))}L${PS(bp([0.5, -0.06]))}Z" fill="${C.mouth}"/>`;
      if (p.tg && p.tg[2] > 0.02) {
        const tip = [p.tg[0], p.tg[1]];
        o += `<path d="M${PS(bp([0.62, -0.03]))}L${PS(tip)}" stroke="${C.tongue}" stroke-width="${r1(0.06 * L)}" stroke-linecap="round"/><circle cx="${Y(tip)[0]}" cy="${Y(tip)[1]}" r="${r1(0.06 * L)}" fill="${C.tongue}"/>`;
      }
      // body, belly, spots, mask, eardrum
      o += `<path d="${blobD(OUT.map(bp))}" fill="${C.skin}"/>`;
      o += `<path d="${blobD(BELLY.map(bp))}" fill="${C.belly}"/>`;
      for (const s of spots) { const c = bp([s[0], s[1]]); o += `<ellipse cx="${Y(c)[0]}" cy="${Y(c)[1]}" rx="${r1(s[2] * L * ax * 1.25)}" ry="${r1(s[2] * L * ay)}" transform="rotate(${r1(-psi)} ${Y(c)[0]} ${Y(c)[1]})" fill="${C.spot}"/>`; }
      o += `<path d="${blobD([[0.86, 0.04], [0.7, 0.14], [0.5, 0.12], [0.34, 0.08], [0.36, 0.03], [0.52, 0.06], [0.7, 0.05]].map(bp))}" fill="${C.mask}"/>`;
      const ty = Y(bp([0.43, 0.09]));
      o += `<circle cx="${ty[0]}" cy="${ty[1]}" r="${r1(0.055 * L)}" fill="${C.skinDark}"/>`;
      // vocal sac under the chin
      if (p.sac > 0.02) {
        const c = Y(bp(THROAT)), rx = r1((0.05 + 0.14 * p.sac) * L), ry = r1((0.025 + 0.15 * p.sac) * L);
        const cy = r1(c[1] + ry * 0.55);
        o += `<ellipse cx="${c[0]}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${C.belly}"/>` +
          `<path d="M${r1(c[0] - rx * 0.85)} ${r1(cy + ry * 0.3)}Q${c[0]} ${r1(cy + ry * 1.25)} ${r1(c[0] + rx * 0.85)} ${r1(cy + ry * 0.3)}Q${c[0]} ${r1(cy + ry * 0.85)} ${r1(c[0] - rx * 0.85)} ${r1(cy + ry * 0.3)}Z" fill="${C.bellyDark}"/>`;
      }
      // mouth line
      o += `<path d="M${PS(mo)}Q${PS(bp([0.7, -0.05]))} ${PS(bp([0.5, -0.02]))}" stroke="${C.skinDark}" stroke-width="${r1(0.025 * L)}" fill="none" stroke-linecap="round"/>`;
      // the eye: a bulge, a gold ball, a level pupil; a blink pulls the lid down
      const e = Y(bp(EYE)), er = B.eye * L;
      o += `<circle cx="${e[0]}" cy="${e[1]}" r="${r1(er * 1.22)}" fill="${C.skin}"/>`;
      o += `<circle cx="${e[0]}" cy="${e[1]}" r="${r1(er)}" fill="${C.eye}"/>`;
      const ex = (p.eye || [0, 0])[0], ey = (p.eye || [0, 0])[1];
      o += `<ellipse cx="${r1(e[0] + 0.3 * er * ex)}" cy="${r1(e[1] - 0.25 * er * ey)}" rx="${r1(er * 0.62)}" ry="${r1(er * 0.36)}" transform="rotate(${r1(-psi * 0.6)} ${e[0]} ${e[1]})" fill="${C.pupil}"/>`;
      o += `<circle cx="${r1(e[0] + 0.3 * er)}" cy="${r1(e[1] - 0.4 * er)}" r="${r1(er * 0.2)}" fill="#fff"/>`;
      const bl = clamp(p.blink || 0, 0, 1);
      if (bl > 0.05) { const lid = r1(e[1] - er * 1.1 + 2.2 * er * bl); o += `<path d="M${r1(e[0] - er * 1.15)} ${r1(e[1] - 0.2 * er)}A${r1(er * 1.15)} ${r1(er * 1.15)} 0 0 1 ${r1(e[0] + er * 1.15)} ${r1(e[1] - 0.2 * er)}Q${e[0]} ${lid} ${r1(e[0] - er * 1.15)} ${r1(e[1] - 0.2 * er)}Z" fill="${C.skinDark}"/>`; }
      // near limbs over the body: thigh on the flank, arm in front
      o += hindLeg(H, p.hind, C.skin, C.skinDark, true) + frontLeg(S, p.front, C.skin);
      return o;
    }

    const states = {
      sit: { loop: true, doc: 'sit: breathing, the throat pulsing, a blink now and then' },
      hop: { travel: 'ground', step: KIND.hop.T, stepLength: r1(1.3 * L), blend: 0.06, args: { height: 0 }, then: 'sit', doc: 'small hops to= (height= px of each hop)' },
      leap: { travel: 'ground', step: KIND.leap.T, stepLength: 1e6, blend: 0.06, then: 'sit', doc: 'one long leap to=: crouch, full extension, arc, front feet first, squash' },
      crawl: { travel: 'ground', step: CRAWL, stepLength: r1(0.22 * L), blend: 0.15, then: 'sit', doc: 'a slow crawl to=, diagonal limbs together' },
      croak: { dur: a => r2(0.62 * Math.max(1, Math.round(+a.times || 2)) + 0.25), args: { times: 2 }, then: 'sit', blend: 0.12, doc: 'croak times= times: the throat sac swells' },
      tongue: { dur: 0.6, args: { at: '' }, then: 'sit', blend: 0.08, doc: 'shoot the tongue at= a name or x and pull it back' },
      look: { loop: true, blend: 0.3, args: { at: 'front' }, doc: 'eyes (and a little pitch) toward at=' },
    };
    // x along a jump follows the hip (still in the crouch, fast in the push, steady in the air, settling on landing)
    function ease(u, m) {
      u = clamp(u, 0, 1);
      const kind = Math.abs(m.step - KIND.leap.T) < 1e-6 ? 'leap' : Math.abs(m.step - KIND.hop.T) < 1e-6 ? 'hop' : null;
      const n = Math.max(1, m.n || 1);
      if (!kind) return u;
      const dW = Math.abs(m.to[0] - m.from[0]), d = dW / n;
      if (d < 1e-6) return u;
      const k = Math.min(n - 1, Math.floor(u * n)), tau = (u * n - k) * KIND[kind].T;
      const J = plan(B, kind, d, 0), q = hipAt(B, J, tau).H[0] - B.hip[0];
      return clamp((k + clamp(q / d, 0, 1)) / n, 0, 1);
    }
    return { name: spec.name || 'frog', height: B.height, initial: 'sit', blend: 0.2, body: B, palette: C,
      states, pose, render, ease, draw: (t, st, since) => render(pose(st, since, t, {})) };
  }

  const CharHopper = { make, bodyOf, plan, hipAt, KIND };
  g.CharHopper = CharHopper;
  if (typeof module !== 'undefined' && module.exports) module.exports = CharHopper;
})(typeof globalThis !== 'undefined' ? globalThis : this);
