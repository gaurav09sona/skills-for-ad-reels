// chars.js: the hero (a cream bean, continuous-outline rig; the marker headband from the decision on, colour
// LOOK.C.band) and his shadow (the same bean, black, red rim + glow). Both are pure functions of their parameters.
// Angles: 0 = limb hanging down, + swings toward the facing side.
// Rig rules learned the hard way (styles/dark-motivational.md, section 4):
// - arm IK bends with -f (the forearm folds toward the facing side); +f puts every forward reach's elbow up and back.
// - seated, the shoulder must sit well above the desk top (SIT in film.js), or a correct elbow drops behind the desk.
// - the near arm grows out of the body: a body-coloured cap between the outline and fill passes hides its shoulder end.
(() => {
const { clamp, lerp } = U, C = LOOK.C;
const CH = window.CH = {};

CH.D = { headR: 46, torso: 66, bodyR: 41, upper: 54, fore: 50, limbW: 21, thigh: 40, shin: 40, foot: 15, legW: 23, shW: 15, hipW: 9, handR: 12.5 };

const dirF = (a, f) => [Math.sin(a) * f, Math.cos(a)];
const add = (p, d, L) => [p[0] + d[0] * L, p[1] + d[1] * L];
const pl = (c, pts) => { c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); };

// Skeleton for the hero. o.sit: (x, y) is the hip; otherwise (x, y) is the ground under the feet.
CH.skel = (o) => {
  const D = CH.D, s = o.s || 1, f = o.f || 1, lean = o.lean || 0;
  const hip = o.sit ? [o.x, o.y + (o.bob || 0) * s] : [o.x, o.y - (D.thigh + D.shin + 4) * s + (o.bob || 0) * s];
  const up = [Math.sin(lean) * f, -Math.cos(lean)];
  const neck = add(hip, up, D.torso * s);
  const ht = lean + (o.tilt || 0), hup = [Math.sin(ht) * f, -Math.cos(ht)];
  const head = add(neck, hup, (D.headR + 2) * s);
  const shBase = add(hip, up, (D.torso + 2) * s);
  const shN = [shBase[0] + D.shW * 0.25 * s * f, shBase[1]], shF = [shBase[0] - D.shW * 0.55 * s * f, shBase[1] + 2 * s];
  const arm = (sh, a, bendDef) => {
    if (a && a.rel) a = { ...a, to: [sh[0] + a.rel[0] * s * f, sh[1] + a.rel[1] * s] };
    if (a && a.to) { const el = ORIG.ik2(sh, a.to, D.upper * s, D.fore * s, a.bend ?? bendDef); const d = Math.hypot(a.to[0] - sh[0], a.to[1] - sh[1]);
      const hand = d > (D.upper + D.fore) * s - 0.01 ? add(sh, [(a.to[0] - sh[0]) / d, (a.to[1] - sh[1]) / d], (D.upper + D.fore) * s - 0.01) : a.to; return [sh, el, hand]; }
    const [u, l] = a || [0.1, 0.15]; const el = add(sh, dirF(u, f), D.upper * s); return [sh, el, add(el, dirF(u + l, f), D.fore * s)];
  };
  const leg = (hp, a) => {
    if (a && a.to) { const kn = ORIG.ik2(hp, a.to, D.thigh * s, D.shin * s, a.bend ?? f); return [hp, kn, a.to, [a.to[0] + D.foot * s * f, a.to[1]]]; }
    const [u, l] = a || [0, 0]; const kn = add(hp, dirF(u, f), D.thigh * s), an = add(kn, dirF(u - l, f), D.shin * s);
    return [hp, kn, an, [an[0] + D.foot * s * f, an[1]]];
  };
  const hpN = [hip[0] + D.hipW * 0.3 * s * f, hip[1]], hpF = [hip[0] - D.hipW * 0.6 * s * f, hip[1]];
  return { s, f, D, hip, neck, head, headR: D.headR * s, up, hup,
    armN: arm(shN, o.armN, -f), armF: arm(shF, o.armF, -f), legN: leg(hpN, o.legN), legF: leg(hpF, o.legF) };
};

// Faces. e = { look:[x,y], lid, blink, brow, browUp, mouth, open, bags, refl, tear }
CH.face = (c, S, e = {}, tint = 0) => {
  const R = S.headR, f = S.f, [hx, hy] = S.head, s = S.s, ink = C.ink;
  const skin = LOOK.mixHex(C.skin, '#A8D2F0', tint * 0.55);
  const lk = e.look || [0, 0], lid = Math.max(e.lid || 0, e.blink || 0);
  const eyes = [[hx + f * R * 0.06, hy + R * 0.04], [hx + f * R * 0.5, hy + R * 0.04]];
  c.save(); c.lineCap = 'round'; c.lineJoin = 'round';
  // bags (tired)
  if (e.bags) { c.strokeStyle = LOOK.alpha('#7B7466', 0.85 * e.bags); c.lineWidth = 2.6 * s;
    for (const [ex, ey] of eyes) { c.beginPath(); c.arc(ex, ey + R * 0.1, R * 0.13, 0.25 * Math.PI, 0.75 * Math.PI); c.stroke(); } }
  for (const [ex0, ey0] of eyes) {
    const ex = ex0 + lk[0] * R * 0.07 * f, ey = ey0 + lk[1] * R * 0.06, rx = R * 0.1, ry = R * 0.13;
    if (e.happy) { c.strokeStyle = ink; c.lineWidth = 3.4 * s; c.beginPath(); c.arc(ex, ey + ry * 0.4, rx * 1.15, 1.15 * Math.PI, 1.85 * Math.PI); c.stroke(); continue; }
    if (lid >= 0.96) { c.strokeStyle = ink; c.lineWidth = 3.2 * s; c.beginPath(); c.moveTo(ex - rx * 1.1, ey + ry * 0.3); c.quadraticCurveTo(ex, ey + ry * 0.75, ex + rx * 1.1, ey + ry * 0.3); c.stroke(); continue; }
    c.fillStyle = ink; c.beginPath(); c.ellipse(ex, ey, rx, ry, 0, 0, U.TAU); c.fill();
    if (e.refl) { c.fillStyle = LOOK.alpha('#9FE4FF', 0.95 * e.refl); c.fillRect(ex - rx * 0.15, ey - ry * 0.55, rx * 0.55, ry * 0.5); }
    if (lid > 0.02) { const top = ey - ry - 1, yl = ey - ry + lid * 2 * ry;
      c.fillStyle = skin; c.fillRect(ex - rx * 1.4, top - 2, rx * 2.8, yl - top + 2);
      c.strokeStyle = ink; c.lineWidth = 2.8 * s; c.beginPath(); c.moveTo(ex - rx * 1.25, yl); c.lineTo(ex + rx * 1.25, yl); c.stroke(); }
  }
  // brows: brow > 0 angry (inner ends down), < 0 worried (inner ends up)
  const bw = e.brow || 0, bu = (e.browUp || 0) * R * 0.08;
  c.strokeStyle = ink; c.lineWidth = 3.6 * s;
  eyes.forEach(([ex, ey], i) => { const inner = i === 0 ? 1 : -1, by = ey - R * 0.3 - bu, half = R * 0.13;
    const xin = ex + inner * half * f, xout = ex - inner * half * f;
    c.beginPath(); c.moveTo(xout, by - bw * R * 0.02); c.lineTo(xin, by + bw * R * 0.09); c.stroke(); });
  // mouth
  const mx = hx + f * R * 0.3, my = hy + R * 0.45, mw = R * 0.15 * (1 + (e.wide || 0)), cv = (e.mouth || 0) * R * 0.1, op = e.open || 0;
  if (op > 0.05) { c.fillStyle = '#3A1E1E'; c.beginPath(); c.ellipse(mx, my + op * R * 0.04, mw * 0.9, R * 0.03 + op * R * 0.1, 0, 0, U.TAU); c.fill();
    c.strokeStyle = ink; c.lineWidth = 2.6 * s; c.stroke(); }
  else { c.strokeStyle = ink; c.lineWidth = 3.2 * s; c.beginPath(); c.moveTo(mx - mw, my - cv * 0.3); c.quadraticCurveTo(mx, my + cv, mx + mw, my - cv * 0.3); c.stroke(); }
  if (e.tear) { c.fillStyle = LOOK.alpha('#9FD7F5', e.tear); c.beginPath(); c.ellipse(eyes[1][0] + R * 0.06 * f, eyes[1][1] + R * 0.28, R * 0.035, R * 0.06, 0, 0, U.TAU); c.fill(); }
  c.restore();
};

// The bean body: one capsule from just under the hip up to the neck, plus the round head. Shared by the hero and his
// shadow so the two are always the same shape.
CH.bean = (S) => { const Rb = S.D.bodyR * S.s; return { a: add(S.hip, S.up, Rb - 6 * S.s), b: S.neck, w: 2 * Rb }; };

// The hero: a bare cream bean like the reference's character. o: skeleton params + { band 0..1 (the red headband,
// tied on at the decision), t (time, for the headband tails), e: face, tint (blue screen light on the front 0..1),
// warm (amber light 0..1), hold: fn(c, S) drawn in front of the near hand, holdBack: fn behind the near arm,
// sil: { fill, line } draws a flat silhouette in those two colours (no face, no details) }
CH.hero = (c, o) => {
  const S = CH.skel(o), s = S.s, f = S.f, D = S.D, lw = (o.lw || 3.4) * s, sil = o.sil, ink = sil ? sil.line : C.ink;
  const tint = o.tint || 0, warm = o.warm || 0;
  const tone = (col) => { if (sil) return sil.fill; let k = LOOK.mixHex(col, '#9CCBEA', tint * 0.35); return warm ? LOOK.mixHex(k, '#FFC57A', warm * 0.22) : k; };
  const skin = tone(C.skin), far = tone(C.skinFar);
  c.save(); c.lineCap = 'round'; c.lineJoin = 'round';
  const limb = (pts, w, col, pass) => { c.strokeStyle = pass ? col : ink; c.lineWidth = w + (pass ? 0 : 2 * lw); pl(c, pts); c.stroke(); };
  const dot = (p, r, col, pass) => { c.fillStyle = pass ? col : ink; c.beginPath(); c.arc(p[0], p[1], r + (pass ? 0 : lw), 0, U.TAU); c.fill(); };
  const legP = (L, col, pass) => { limb(L.slice(0, 3), D.legW * s, col, pass); limb([L[2], L[3]], D.legW * s, col, pass); };
  // far side: the limbs a shade darker
  for (const pass of [0, 1]) { legP(S.legF, far, pass); limb(S.armF, D.limbW * s, far, pass); dot(S.armF[2], D.handR * s, far, pass); }
  const [hx, hy] = S.head, R = S.headR, band = sil ? 0 : clamp(o.band || 0), bk = MO.smooth(band);
  const by = hy - R * 0.5, bw = R * 0.22, knot = [hx - f * R * 0.9, by + R * 0.04], tk = MO.smooth(clamp((band - 0.8) / 0.2));
  // headband tails behind the head, fluttering
  if (tk > 0.01) {
    const t = o.t || 0;
    for (const [i, len] of [[0, 1.05], [1, 0.8]]) {
      const pts = []; for (let j = 0; j <= 8; j++) { const u = j / 8, L = len * R * tk;
        pts.push([knot[0] - f * u * L, knot[1] + u * L * (0.18 + i * 0.22) + Math.sin(u * 3.2 - t * 9 - i * 1.7) * u * R * 0.1]); }
      for (const pass of [0, 1]) limb(pts, bw * 0.75, C.band, pass);
    }
  }
  // body: near leg + the bean (one outline around both)
  const B = CH.bean(S);
  for (const pass of [0, 1]) { legP(S.legN, skin, pass); limb([B.a, B.b], B.w, skin, pass); dot(S.head, R, skin, pass); }
  // headband across the forehead, clipped to the head
  if (bk > 0.01) {
    c.save(); c.beginPath(); c.arc(hx, hy, R, 0, U.TAU); c.clip();
    const xa = hx + f * R * 1.2, xb = xa - f * R * 2.4 * bk; c.beginPath(); c.rect(Math.min(xa, xb), hy - R, Math.abs(xb - xa), R); c.clip();
    const strip = (w, col) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(hx - f * R * 1.1, by + R * 0.06);
      c.quadraticCurveTo(hx, by + R * 0.12, hx + f * R * 1.1, by - R * 0.04); c.stroke(); };
    strip(bw + 2 * lw * 0.8, ink); strip(bw, C.band);
    c.strokeStyle = LOOK.mixHex(C.band, '#000', 0.35); c.lineWidth = 2 * s; c.beginPath();   // a crease
    c.moveTo(hx - f * R * 0.2, by + R * 0.07); c.lineTo(hx + f * R * 0.05, by + R * 0.04); c.stroke();
    c.restore();
    if (tk > 0.01) { c.fillStyle = ink; c.beginPath(); c.arc(knot[0], knot[1], (bw * 0.55 + lw * 0.8) * tk, 0, U.TAU); c.fill();
    c.fillStyle = C.band; c.beginPath(); c.arc(knot[0], knot[1], bw * 0.55 * tk, 0, U.TAU); c.fill(); }
  }
  if (!sil) CH.face(c, S, o.e || {}, tint);
  if (o.holdBack) o.holdBack(c, S);
  // near arm; it grows out of the body, so the shoulder end gets no outline (a body-coloured cap between the passes)
  const sh = S.armN[0];
  for (const pass of [0, 1]) {
    if (pass && !sil) { c.fillStyle = skin; c.beginPath(); c.arc(sh[0], sh[1], D.limbW * 0.5 * s + lw * 1.25, 0, U.TAU); c.fill(); }
    limb(S.armN, D.limbW * s, skin, pass); dot(S.armN[2], D.handR * s, skin, pass); }
  if (o.hold) o.hold(c, S);
  c.restore();
  return S;
};

// ---- the shadow: his own bean silhouette, black with a red glow and a red face ----
// o: the same skeleton params as the hero (usually a larger s) + k (presence 0..1), t (glow shimmer), sm (smile 0..1),
// eyes: 'narrow' | 'happy' | 'wide'
CH.shadow = (c, o) => {
  const k = clamp(o.k ?? 1), t = o.t || 0; if (k <= 0.001) return CH.skel(o);
  const sh = 0.85 + 0.15 * Math.sin(t * 5.3) * Math.sin(t * 2.1 + 1);
  const S = CH.skel(o), D = S.D, sc = S.s;
  // one merged silhouette in a single colour, grown by g px: glow, then red rim, then the black body
  // o.only = 'armN' draws just the near arm (to lay its hand over something drawn after the body)
  const sil = (col, g) => {
    c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round'; c.lineJoin = 'round';
    const L = (pts, w) => { c.lineWidth = w + 2 * g; pl(c, pts); c.stroke(); };
    const arm = (A) => { L(A, D.limbW * sc); c.beginPath(); c.arc(A[2][0], A[2][1], D.handR * sc + g, 0, U.TAU); c.fill(); };
    if (o.only === 'armN') { arm(S.armN); return; }
    for (const leg of [S.legF, S.legN]) { L(leg.slice(0, 3), D.legW * sc); L([leg[2], leg[3]], D.legW * 0.95 * sc); }
    arm(S.armF); if (!o.noArmN) arm(S.armN);
    const B = CH.bean(S); L([B.a, B.b], B.w);
    c.beginPath(); c.arc(S.head[0], S.head[1], S.headR + g, 0, U.TAU); c.fill();
  };
  // rim 0..1: 0 = a plain cast shadow, 1 = lit red outline + glow; face 0..1 fades the eyes and grin in
  const rim = clamp(o.rim ?? 1), fa = clamp(o.face ?? 1);
  c.save(); c.globalAlpha = k;
  if (rim > 0) { c.save(); c.filter = `blur(${Math.round(14 * sc)}px)`; c.globalAlpha = k * 0.9 * sh * rim; sil(C.redDeep, 9 * sc); c.restore();
    c.save(); c.globalAlpha = k * rim; sil(C.red, 2.6 * sc); c.restore(); }
  sil(o.body || '#060607', 0);
  // face: glowing red eyes + smile
  const R = S.headR, f = S.f, [hx, hy] = S.head, s = S.s;
  if (fa <= 0.001 || o.only) { c.restore(); return S; }
  c.save(); c.globalAlpha = k * fa; c.fillStyle = C.red; c.strokeStyle = C.red; c.lineCap = 'round'; c.shadowColor = C.red; c.shadowBlur = 10 * s;
  [hx + f * R * 0.06, hx + f * R * 0.5].forEach((ex, i) => { const ey = hy + R * 0.02, inner = i === 0 ? 1 : -1;
    if (o.eyes === 'happy') { c.lineWidth = 4 * s; c.beginPath(); c.arc(ex, ey + R * 0.08, R * 0.12, 1.15 * Math.PI, 1.85 * Math.PI); c.stroke(); }
    else if (o.eyes === 'wide') { c.beginPath(); c.ellipse(ex, ey, R * 0.1, R * 0.13, 0, 0, U.TAU); c.fill(); }
    else { c.lineWidth = 4.5 * s; c.beginPath(); c.moveTo(ex - inner * f * R * 0.14, ey - R * 0.03); c.lineTo(ex + inner * f * R * 0.12, ey + R * 0.03); c.stroke(); } });
  const sm = o.sm ?? 0.8, mx = hx + f * R * 0.3, my = hy + R * 0.42; c.lineWidth = 4 * s;
  c.beginPath(); c.moveTo(mx - R * 0.24, my - sm * R * 0.06); c.quadraticCurveTo(mx, my + sm * R * 0.22, mx + R * 0.24, my - sm * R * 0.06); c.stroke();
  c.restore(); c.restore();
  return S;
};
})();
