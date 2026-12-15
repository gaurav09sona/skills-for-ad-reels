// =====================================================================
//  characters/cast.js: the STORY CAST of the cel-anime-80s look. Four posable people in the kit's fixed 80s OVA design
//  (long egg faces, almond eyes with a thick upper lash line and an outward flick, tall layered irises with two highlights,
//  hair in sharp locks with an angel-ring highlight, flat cels with a HARD shadow crescent, hard highlight, neon rim, coloured
//  outlines), plus the acting library. Load after engine/cel.js. Used by engine/story.js; can be called by hand too:
//
//    person(who, x, gy, s, L, o)   draw one person, feet on the ground at (x, gy), scale s, local time L (s)
//        o.act   'idle' | [[0,'walk'],[1.2,'wave']] (acts switch with eased overlap; arms follow 0.08 s late)
//        o.ex    'calm' | [[0,'sad'],[0.8,'cry']] (faces), o.dir 1 right / -1 left, o.phase (walk cycle, from distance walked)
//        o.says  [{start,end}] word times (s, local) -> the mouth talks; o.with {x, dir} partner for hug / hands
//        o.kind 'hero' | 'extra' (layout tracking), o.track false (no tracking), o.reflect: draw a wet-ground reflection
//    CAST      the designs: child (Kai, 8), woman (Rei, the courier in her coral jacket), man (Goro, noodle cook), elder (Grandma Fumi)
//    ACT       acting: idle walk run sit fall getup talk point wave hug hands cry laugh scared surprised angry cheer lookup kneel
//    FACE      faces: calm happy sad cry angry surprised scared laugh firm
//  Poses are stepped on twos (12 fps) like real cels; blinks on threes. Every act is a pure function of time.
// =====================================================================
const CAST = {
  child: { name: 'Kai', h: 400, headRx: 37, headRy: 44, neck: 10, torso: 112, thigh: 82, shin: 80, upper: 66, fore: 62, sw: 34, hip: 20,
    skin: PAL.skin, skinSh: PAL.skinSh, skinLn: PAL.skinLn, top: '#18b8c8', topSh: '#0f6f8f', topHi: '#9ff4ff', topLn: '#0a3550',
    pants: '#2c2a6e', pantsSh: '#1a174a', shoe: '#ff5a4e', hair: '#3a1e2a', hairSh: '#1e0e18', hairHi: '#a86a8a', hairLn: '#12060c', iris: ['#3a1a10', '#a5562a', '#ffb36a'], style: 'spiky', eyeK: 1.25, legK: 1.2, armK: 1.15, handK: 1.1, cuff: '#0f6f8f' },
  woman: { name: 'Rei', h: 600, headRx: 34, headRy: 45, neck: 20, torso: 170, thigh: 140, shin: 138, upper: 108, fore: 100, sw: 46, hip: 30,
    skin: PAL.skin, skinSh: PAL.skinSh, skinLn: PAL.skinLn, top: PAL.coral, topSh: PAL.coralSh, topHi: PAL.coralHi, topLn: PAL.coralLn,
    pants: '#2c2a6e', pantsSh: '#1a174a', shoe: '#241f4e', hair: PAL.hair, hairSh: PAL.hairSh, hairHi: PAL.hairHi, hairLn: PAL.hairLn, iris: ['#2a1a86', '#6a45f0', '#2fd2ff'], style: 'pony', eyeK: 1, waist: 0.6, cuff: PAL.cream },
  man: { name: 'Goro', h: 640, headRx: 37, headRy: 46, neck: 22, torso: 190, thigh: 150, shin: 148, upper: 118, fore: 108, sw: 60, hip: 36,
    skin: '#e9a782', skinSh: '#c07070', skinLn: '#6a2e2e', top: '#3b3a9a', topSh: '#24206a', topHi: '#7a78e8', topLn: '#100c3a', apron: '#b89c7c', apronSh: '#8a6a9e',
    pants: '#24204e', pantsSh: '#120f30', shoe: '#1a1430', hair: '#1a1238', hairSh: '#0c0820', hairHi: '#5e4cc0', hairLn: '#06041a', iris: ['#201040', '#5a3a2a', '#d68a4a'], style: 'band', eyeK: 0.9, rolled: true, armK: 1.15, legK: 1.1, waist: 0.7 },
  elder: { name: 'Fumi', h: 540, headRx: 34, headRy: 42, neck: 14, torso: 160, thigh: 122, shin: 120, upper: 98, fore: 92, sw: 42, hip: 32, hunch: 0.14,
    skin: '#eeb294', skinSh: '#c98278', skinLn: '#73383a', top: '#7a3a8e', topSh: '#4a1e62', topHi: '#c07ad8', topLn: '#2a0a3a',
    pants: '#3a2a5e', pantsSh: '#22163e', shoe: '#2a1a30', hair: '#cfc4e8', hairSh: '#8f80b8', hairHi: '#ffffff', hairLn: '#4a3a70', iris: ['#2a1a40', '#6a5a8a', '#b8a8e8'], style: 'bun', eyeK: 0.85, glasses: true, cane: true, skirt: true, pantsHi: '#6a58a8', waist: 0.7, hem: 0.9 },
};
const standH = (who) => CAST[who].h;
const CAST_NOTRACK_G = () => false;

// ---------------- poses: numbers that blend. angles in radians, 0 = limb hangs straight down, + swings forward (toward dir)
const P0 = { lean: 0, bob: 0, rot: 0, dx: 0, dy: 0, head: 0, aB: 0.12, eB: 0.18, aF: 0.12, eF: 0.18, lB: 0, kB: 0, lF: 0, kF: 0, sit: 0, shake: 0, hug: 0, hand: 0, cane: 1 };
const sn = Math.sin;
const ACT = {
  idle: (L) => ({ bob: sn(L * 2.4) * 2.5, head: sn(L * 0.9) * 0.04, aB: 0.1 + sn(L * 2.4) * 0.03, eB: 0.3, aF: 0.08 - sn(L * 2.4 + 0.4) * 0.03, eF: 0.38, lF: 0.1, kF: 0.2, lB: -0.04, kB: 0.02 }),
  walk: (L, ph) => { const p = (ph ?? L * 0.9) * TAU; return { lean: 0.05, bob: -Math.abs(sn(p)) * 8, head: sn(p * 2) * 0.03,
    lF: sn(p) * 0.5, kF: Math.max(0, -sn(p - 0.9)) * 0.75, lB: -sn(p) * 0.5, kB: Math.max(0, sn(p - 0.9)) * 0.75,
    aF: -sn(p) * 0.45, eF: 0.25 + Math.max(0, -sn(p)) * 0.3, aB: sn(p) * 0.45, eB: 0.25 + Math.max(0, sn(p)) * 0.3 }; },
  run: (L, ph) => { const p = (ph ?? L * 1.5) * TAU; return { lean: 0.22, bob: -Math.abs(sn(p)) * 18 + 6, head: -0.08,
    lF: sn(p) * 0.62, kF: 0.5 + Math.max(0, -sn(p - 0.6)) * 1.2, lB: -sn(p) * 0.62, kB: 0.4 + Math.max(0, sn(p - 0.6)) * 1.3,
    aF: -sn(p) * 1.0, eF: 1.5, aB: sn(p) * 1.0, eB: 1.5 }; },
  sit: (L) => ({ sit: 1, lF: 1.5, kF: 1.5 + Math.sin(L * 5) * 0.15, lB: 1.45, kB: 1.45 - Math.sin(L * 5 + 1) * 0.15, aF: 0.5, eF: 0.9, aB: 0.45, eB: 0.9, bob: sn(L * 2.2) * 2, head: sn(L * 0.8) * 0.05 }),
  fall: (L) => { const u = EZ.i2(seg(L, 0, 0.5)), land = seg(L, 0.5, 0.7); return { rot: 1.42 * u, lean: -0.2 * u, aF: 2.4 * u, eF: 0.4, aB: 2.2 * u, eB: 0.5, lF: 0.6 * u, kF: 0.5 * u, lB: -0.2 * u, kB: 0.6, dy: -10 * sn(land * Math.PI), head: -0.3 * u }; },
  getup: (L) => { const u = EZ.io(seg(L, 0, 0.9)); return { rot: 1.42 * (1 - u), sit: 0, lF: 1.2 * (1 - u) * sn(u * Math.PI + 0.3), kF: 1.4 * sn(u * Math.PI), lB: 0, kB: 0.6 * (1 - u), aF: 1.0 * (1 - u), eF: 0.8, aB: 0.6 * (1 - u), eB: 0.6, head: 0.2 * (1 - u) }; },
  kneel: (L) => ({ sit: 0.8, lF: 1.4, kF: 1.6, lB: 0.1, kB: 1.6, aF: 0.6, eF: 0.8, aB: 0.2, eB: 0.4, bob: sn(L * 2) * 2 }),
  talk: (L) => ({ bob: sn(L * 2.4) * 2, aF: 0.55 + sn(L * 3.1) * 0.25, eF: 1.3 + sn(L * 2.3) * 0.25, head: sn(L * 3.3) * 0.06 }),
  point: (L) => { const u = EZ.back(seg(L, 0, 0.35)); return { lean: 0.04, aF: 1.5 * u, eF: 0.1, aB: 0.1, head: -0.08 * u, hand: 1 }; },
  pointup: (L) => { const u = EZ.back(seg(L, 0, 0.35)); return { aF: 2.5 * u, eF: 0.1, head: -0.18 * u, hand: 1 }; },
  wave: (L) => { const u = EZ.back(seg(L, 0, 0.3)); return { aF: 2.6 * u, eF: (0.35 + sn(L * 13) * 0.45) * u, bob: sn(L * 6) * 2, head: sn(L * 3) * 0.05 }; },
  hug: (L) => { const u = EZ.o3(seg(L, 0, 0.45)); return { lean: 0.1 * u, aF: 1.3 * u, eF: 0.55 * u, aB: 1.2 * u, eB: 0.65 * u, hug: u, bob: sn(L * 2) * 2 * u, head: 0.12 * u }; },
  hands: (L, ph) => Object.assign(ACT.walk(L, ph), { aF: 0.55, eF: 0.15, hand: 1 }),
  holdhands: (L) => ({ bob: sn(L * 2.4) * 2, aF: 0.55, eF: 0.15, hand: 1 }),
  cry: (L) => ({ lean: 0.12, head: 0.22, aF: 1.0, eF: 2.5, aB: 0.9, eB: 2.4, shake: 1, bob: sn(L * 14) * 2 }),
  laugh: (L) => ({ lean: -0.1 + sn(L * 11) * 0.03, head: -0.16, aF: 0.5, eF: 1.5, aB: 0.35, eB: 1.4, bob: -Math.abs(sn(L * 11)) * 7 }),
  scared: (L) => ({ lean: -0.12, head: -0.06, aF: 0.9, eF: 2.1, aB: 0.8, eB: 2.0, shake: 1, bob: 4 }),
  surprised: (L) => { const u = EZ.back(seg(L, 0, 0.25)); return { lean: -0.1 * u, dy: -14 * sn(seg(L, 0, 0.35) * Math.PI), aF: 1.0 * u, eF: 1.4 * u, aB: 0.9 * u, eB: 1.3 * u, head: -0.1 * u }; },
  angry: (L) => ({ lean: 0.12, aF: 0.3, eF: 1.9, aB: 0.25, eB: 1.9, shake: 0.6, head: 0.08, bob: sn(L * 9) * 2 }),
  cheer: (L) => { const u = EZ.back(seg(L, 0, 0.3)); return { aF: 2.7 * u, eF: 0.2, aB: 2.6 * u, eB: 0.2, dy: -26 * Math.abs(sn(L * 5)) * u, head: -0.12 * u }; },
  lookup: (L) => ({ head: -0.22, lean: -0.05, aF: 0.15, aB: 0.12, bob: sn(L * 2) * 2 }),
  give: (L) => { const u = EZ.o3(seg(L, 0, 0.4)); return { aF: 0.85 * u, eF: 0.75 * u, aB: 0.75 * u, eB: 0.8, lean: 0.08 * u, hand: 1 }; },
};
const FACE = {   // eye open, brow angle (+ = inner end down = angry), brow lift, mouth, extras
  calm: { open: 1, brow: 0, lift: 0, mouth: 'line' }, happy: { open: 0.9, brow: -0.1, lift: 2, mouth: 'smile', blush: 0.6 },
  sad: { open: 0.7, brow: -0.45, lift: 3, mouth: 'frown' }, cry: { open: 0.55, brow: -0.55, lift: 4, mouth: 'wail', tears: 1, blush: 0.8 },
  angry: { open: 0.85, brow: 0.55, lift: -3, mouth: 'grit' }, surprised: { open: 1.3, brow: -0.15, lift: 8, mouth: 'o', small: true },
  scared: { open: 1.25, brow: -0.5, lift: 7, mouth: 'wobble', small: true, sweat: 1 }, laugh: { open: 0, brow: -0.15, lift: 3, mouth: 'laugh', blush: 0.9 },
  firm: { open: 0.85, brow: 0.25, lift: -1, mouth: 'line' },
};
const atTime = (spec, L) => { if (!Array.isArray(spec)) return [spec, 0, null, 0]; let cur = spec[0], prev = null;
  for (const e of spec) if (L >= e[0]) { prev = cur === e ? prev : cur; cur = e; } return [cur[1], cur[0], prev ? prev[1] : null, cur[0]]; };
function poseAt(spec, L, ph) {
  const [name, t0, prevName] = atTime(spec, L), f = ACT[name] || ACT.idle, cur = Object.assign({}, P0, f(L - t0, ph));
  if (!prevName || L - t0 > 0.5) return cur;
  const pv = Object.assign({}, P0, (ACT[prevName] || ACT.idle)(L, ph)), kb = EZ.io((L - t0) / 0.28), ka = EZ.io((L - t0 - 0.06) / 0.36), out = {};   // arms overlap: they settle after the body
  for (const k in cur) out[k] = lerp(pv[k], cur[k], /^[ae][BF]$/.test(k) ? ka : kb);
  return out;
}
// a limb with a width per point (thigh -> knee -> calf -> ankle): real tapers and a knee, never a tube
function limbW(pts, ws) {
  const Lp = [], Rp = [], n = pts.length;
  for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; let dx = b[0] - a[0], dy = b[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    const w = ws[i] / 2; Lp.push([pts[i][0] - dy * w, pts[i][1] + dx * w]); Rp.push([pts[i][0] + dy * w, pts[i][1] - dx * w]); }
  return smooth([...Lp, ...Rp.reverse()]);
}
const rot = (x, y, a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
const add = (p, v) => [p[0] + v[0], p[1] + v[1]];
const down = (len, a) => [Math.sin(a) * len, Math.cos(a) * len];   // a limb segment hanging at angle a (0 = down, + = forward)

// ---------------- the face (head local space: centre 0,0; rx, ry; view turned toward +x by 'turn')
function almondEye(x, y, w, h, F, D, L, near, flip, closed) {
  const c = ctx, op = closed ? 0 : clamp(F.open, 0, 1.4);
  c.save(); c.translate(x, y); c.scale(flip, 1);
  if (op < 0.12) {   // closed: a happy arc (laugh) or a lid line
    c.strokeStyle = '#150a34'; c.lineWidth = h * 0.34; c.lineCap = 'round'; c.beginPath();
    if (F.mouth === 'laugh') { c.moveTo(-w / 2, h * 0.2); c.quadraticCurveTo(0, -h * 0.9, w / 2, h * 0.2); } else { c.moveTo(-w / 2, 0); c.quadraticCurveTo(0, h * 0.4, w / 2, -h * 0.05); }
    c.stroke(); c.restore(); return;
  }
  const top = -h * op, bot = h * 0.62 * Math.min(1, op);
  const sock = new Path2D(); sock.moveTo(-w / 2, h * 0.1); sock.bezierCurveTo(-w * 0.3, top * 1.25, w * 0.25, top * 1.35, w / 2, -h * 0.12 * op); sock.bezierCurveTo(w * 0.3, bot * 1.3, -w * 0.3, bot * 1.35, -w / 2, h * 0.1); sock.closePath();
  c.fillStyle = '#fff7f2'; c.fill(sock); c.save(); c.clip(sock);
  const ir = h * (F.small ? 0.62 : 0.88), ix = w * 0.08 * (near ? 1 : 0.6), iy = h * 0.1;
  const iris = ell(ix, iy, ir * 0.74, ir * 1.12), g = c.createLinearGradient(0, iy - ir, 0, iy + ir);
  g.addColorStop(0, D.iris[0]); g.addColorStop(0.55, D.iris[1]); g.addColorStop(1, D.iris[2]); c.fillStyle = g; c.fill(iris);
  c.fillStyle = 'rgba(10,5,40,0.85)'; c.fill(ell(ix, iy - ir * 0.1, ir * 0.74, ir * 0.42));                       // layered iris: dark upper ring
  c.fillStyle = g; c.fill(ell(ix, iy + ir * 0.15, ir * 0.55, ir * 0.7));
  c.fillStyle = '#0c0624'; c.fill(ell(ix, iy, ir * 0.28, ir * 0.46));
  c.fillStyle = '#fff'; c.fill(ell(ix - ir * 0.3, iy - ir * 0.48, ir * 0.24, ir * 0.3)); c.fill(circ(ix + ir * 0.3, iy + ir * 0.5, ir * 0.12));   // two highlights
  c.fillStyle = 'rgba(60,20,90,0.45)'; c.fillRect(-w, top * 1.3, w * 2, h * 0.45 * op + 1);                       // hard lid shadow
  c.restore();
  c.strokeStyle = '#150a34'; c.lineCap = 'round'; c.lineJoin = 'round';
  c.lineWidth = Math.max(2.2, h * 0.3); c.beginPath(); c.moveTo(-w / 2 - 2, h * 0.14); c.bezierCurveTo(-w * 0.3, top * 1.3, w * 0.25, top * 1.42, w / 2 + 2, -h * 0.12 * op);
  c.lineTo(w / 2 + w * 0.22, -h * 0.45 * op - h * 0.1); c.stroke();                                            // thick upper lash line + outward flick
  c.lineWidth = Math.max(1.4, h * 0.12); c.strokeStyle = D.skinLn; c.beginPath(); c.moveTo(-w * 0.2, bot * 1.05); c.quadraticCurveTo(w * 0.15, bot * 1.25, w * 0.42, bot * 0.55); c.stroke();
  c.restore();
}
function drawFace(D, F, L, o) {
  const c = ctx, rx = D.headRx, ry = D.headRy, tq = q8(L), turn = 0.22;
  const fx = rx * turn;   // features shifted toward the facing side (3/4 view)
  // egg face: wide brow, long jaw to a soft point on the facing side
  const face = smooth([[-rx, -ry * 0.35], [-rx * 0.92, -ry * 0.82], [-rx * 0.4, -ry * 1.02], [rx * 0.35, -ry * 1.0], [rx * 0.95, -ry * 0.75], [rx * 1.04, -ry * 0.2],
    [rx * 0.96, ry * 0.3], [rx * 0.7, ry * 0.72], [rx * 0.3 + fx * 0.6, ry * 1.04], [-rx * 0.15, ry * 0.9], [-rx * 0.7, ry * 0.5], [-rx * 0.98, ry * 0.05]]);
  cel(face, { fill: D.skin, sh: D.skinSh, hi: '#ffe0c8', line: D.skinLn, lw: 2.4, d: rx * 0.22, lx: 0.55, ly: -0.5, paint: (k) => {   // HARD cel shadow planes: the far cheek and the fringe's cast shadow on the forehead (STYLE.md: a hard shadow crescent)
    k.fillStyle = D.skinSh; k.beginPath(); k.moveTo(-rx * 0.35, -ry * 1.1); k.quadraticCurveTo(-rx * 0.62, -ry * 0.1, -rx * 0.18, ry * 1.1); k.lineTo(-rx * 1.3, ry * 1.1); k.lineTo(-rx * 1.3, -ry * 1.1); k.fill();
    k.beginPath(); k.moveTo(-rx * 1.2, -ry * 0.62); for (let i = 0; i <= 6; i++) k.lineTo(-rx * 1.1 + i * rx * 0.38, -ry * (0.42 + (i % 2) * 0.14)); k.lineTo(rx * 1.2, -ry * 1.2); k.lineTo(-rx * 1.2, -ry * 1.2); k.fill(); } });
  // ear on the far side
  cel(ell(-rx * 0.92, ry * 0.05, rx * 0.16, ry * 0.2), { fill: D.skin, sh: D.skinSh, line: D.skinLn, lw: 2, d: 3 });
  const blinkPh = (tq + (o.seed || 0)) % 3.3, blink = blinkPh > 3.1 && F.open > 0.2;
  const ew = rx * 0.64 * D.eyeK, eh = ry * 0.26 * D.eyeK, ey = -ry * 0.02, open = blink ? 0 : F.open, Fe = Object.assign({}, F, { open });
  if (F.blush) { c.save(); c.globalAlpha = 0.5 * F.blush; c.fillStyle = '#ff5a7a'; for (const s of [-1, 1]) { const bx = fx + s * rx * 0.48; for (let i = 0; i < 3; i++) c.fillRect(bx - rx * 0.18 + i * rx * 0.13, ry * 0.28, rx * 0.06, ry * 0.12); } c.restore(); }
  almondEye(fx - rx * 0.44, ey, ew * 0.86, eh, Fe, D, L, false, -1, open < 0.12);
  almondEye(fx + rx * 0.42, ey, ew, eh, Fe, D, L, true, 1, open < 0.12);
  // brows (thin, angled by the feeling)
  c.strokeStyle = D.hairLn; c.lineCap = 'round'; c.lineWidth = Math.max(2, ry * 0.07);
  const by = ey - eh * 1.9 - (F.lift || 0) * ry * 0.025;
  for (const s of [-1, 1]) { const bx = fx + s * rx * 0.43, a = (F.brow || 0) * s; c.beginPath(); c.moveTo(bx - s * ew * 0.45, by + Math.sin(a) * ew * 0.4); c.quadraticCurveTo(bx, by - ry * 0.05, bx + s * ew * 0.55, by - Math.sin(a) * ew * 0.35 + ry * 0.02); c.stroke(); }
  if (D.glasses) { c.strokeStyle = '#d8c070'; c.lineWidth = Math.max(1.6, rx * 0.06); for (const s of [-1, 1]) { c.beginPath(); c.ellipse(fx + s * rx * 0.43, ey, ew * 0.62, eh * 1.6, 0, 0, TAU); c.stroke(); } c.beginPath(); c.moveTo(fx - rx * 0.1, ey - eh * 0.3); c.lineTo(fx + rx * 0.1, ey - eh * 0.3); c.stroke(); }
  // nose: one hard shadow tick on the facing side
  c.fillStyle = D.skinSh; c.beginPath(); c.moveTo(fx + rx * 0.06, ry * 0.12); c.lineTo(fx + rx * 0.2, ry * 0.34); c.lineTo(fx + rx * 0.02, ry * 0.36); c.fill();
  // mouth (talk overrides the shape)
  const my = ry * 0.6, mx = fx + rx * 0.08, mw = rx * 0.36; let m = F.mouth;
  if (o.talk) m = o.talk;
  c.strokeStyle = D.skinLn; c.lineWidth = Math.max(1.8, ry * 0.06); c.fillStyle = '#5a1530';
  const mouthOpen = (w, h) => { c.beginPath(); c.ellipse(mx, my + h * 0.3, w, h, 0, 0, TAU); c.fill(); c.stroke(); c.fillStyle = '#ff7a8a'; c.beginPath(); c.ellipse(mx, my + h * 0.8, w * 0.6, h * 0.35, 0, 0, TAU); c.fill(); };
  if (m === 'smile') { c.beginPath(); c.moveTo(mx - mw, my - 2); c.quadraticCurveTo(mx, my + ry * 0.14, mx + mw, my - 4); c.stroke(); }
  else if (m === 'frown') { c.beginPath(); c.moveTo(mx - mw * 0.8, my + 4); c.quadraticCurveTo(mx, my - ry * 0.08, mx + mw * 0.8, my + 4); c.stroke(); }
  else if (m === 'wail') mouthOpen(mw * 0.9, ry * (0.14 + 0.03 * Math.sin(L * 16)));
  else if (m === 'laugh' || m === 'A') { c.beginPath(); c.moveTo(mx - mw, my - 2); c.quadraticCurveTo(mx, my + ry * (m === 'A' ? 0.22 : 0.3), mx + mw, my - 2); c.closePath(); c.fill(); c.stroke(); }
  else if (m === 'o' || m === 'O') mouthOpen(mw * 0.42, ry * 0.12);
  else if (m === 'E') mouthOpen(mw * 0.8, ry * 0.06);
  else if (m === 'wobble') { c.beginPath(); c.moveTo(mx - mw * 0.7, my); for (let i = 1; i <= 4; i++) c.lineTo(mx - mw * 0.7 + i * mw * 0.35, my + (i % 2 ? -3 : 3)); c.stroke(); }
  else if (m === 'grit') { c.fillStyle = '#fff'; c.fillRect(mx - mw * 0.7, my - 3, mw * 1.4, ry * 0.1); c.strokeRect(mx - mw * 0.7, my - 3, mw * 1.4, ry * 0.1); }
  else { c.beginPath(); c.moveTo(mx - mw * 0.55, my); c.lineTo(mx + mw * 0.55, my - 1); c.stroke(); }
  // tears: two streams + drops that fall (light-blue cel with a white glint)
  if (F.tears) for (const s of [-1, 1]) { const tx = fx + s * rx * 0.42 + rx * 0.05;
    const grow = clamp(0.35 + mod(q8(L) * 0.9, 1) * 0.65), ty = ey + eh * 0.5, by2 = ty + (ry * 0.62 - ty) * grow, tw = rx * 0.07;   // a thin stream that runs down the cheek curve, then one drop gathers at the jaw and falls
    c.fillStyle = '#b8ecff'; c.strokeStyle = '#3a78c0'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(tx - tw, ty); c.quadraticCurveTo(tx - tw * 2 + s * rx * 0.04, (ty + by2) / 2, tx - tw * 0.6 + s * rx * 0.08, by2); c.lineTo(tx + tw * 1.4 + s * rx * 0.08, by2); c.quadraticCurveTo(tx + tw + s * rx * 0.04, (ty + by2) / 2, tx + tw, ty); c.closePath(); c.fill(); c.stroke();
    const u = mod(q12(L) * 1.4 + (s > 0 ? 0.4 : 0), 1), dy2 = ry * 0.66 + u * u * ry * 0.7, dr = rx * 0.07; c.globalAlpha = 1 - u * 0.6;
    c.beginPath(); c.moveTo(tx + s * rx * 0.1, dy2 - dr * 1.8); c.quadraticCurveTo(tx + s * rx * 0.1 + dr * 1.2, dy2 + dr * 0.2, tx + s * rx * 0.1, dy2 + dr); c.quadraticCurveTo(tx + s * rx * 0.1 - dr * 1.2, dy2 + dr * 0.2, tx + s * rx * 0.1, dy2 - dr * 1.8); c.fill(); c.stroke();
    c.fillStyle = '#fff'; c.fillRect(tx + s * rx * 0.1 - dr * 0.4, dy2 - dr * 0.4, dr * 0.45, dr * 0.6); c.globalAlpha = 1; }
  if (F.sweat) { c.fillStyle = '#c9f6ff'; c.strokeStyle = '#2a6aa8'; c.lineWidth = 1.6; const sx = -rx * 0.75, sy = -ry * 0.45 + mod(q12(L) * 0.8, 1) * 8; c.beginPath(); c.moveTo(sx, sy - 10); c.quadraticCurveTo(sx + 8, sy + 4, sx, sy + 8); c.quadraticCurveTo(sx - 8, sy + 4, sx, sy - 10); c.fill(); c.stroke(); }
}
// hair (back part drawn before the face, front part after) per design
function hairBack(D, L) {
  const rx = D.headRx, ry = D.headRy, tq = q12(L);
  if (D.style === 'pony') for (let i = 0; i < 3; i++) { const lk = ribbonPts(-rx * 0.8, -ry * 0.5, Math.PI * 0.62 + i * 0.12, ry * (2.3 - i * 0.3), 8 + i * 3, tq, 6, i * 1.7, 10);
    cel(limb(lk, rx * (0.55 - i * 0.1), 0), { fill: i === 1 ? D.hair : '#2a2070', sh: D.hairSh, hi: D.hairHi, line: D.hairLn, lw: 2.2, d: 5 }); }
  if (D.style === 'bun') cel(circ(-rx * 0.55, -ry * 0.95, rx * 0.5), { fill: D.hair, sh: D.hairSh, hi: D.hairHi, line: D.hairLn, lw: 2.2, d: 6 });
  // the back mass: overlapping locks with sharp uneven tips at the nape (never a smooth helmet)
  const sway = Math.sin(tq * 2.1) * rx * 0.04, nape = D.style === 'bun' ? 0.45 : D.style === 'spiky' ? 0.6 : 0.85;
  const m = new Path2D(); m.moveTo(rx * 0.95, -ry * 0.55); m.bezierCurveTo(rx * 0.7, -ry * 1.25, -rx * 0.9, -ry * 1.3, -rx * 1.2, -ry * 0.45);
  const tips = [[-1.3, nape * 0.9], [-1.0, nape * 0.55], [-0.95, nape * 1.15], [-0.62, nape * 0.6], [-0.5, nape * 1.0], [-0.25, 0.45]];
  for (let i = 0; i < tips.length; i++) m.lineTo(rx * tips[i][0] + sway * (i % 2 ? 0.5 : 1), ry * tips[i][1]);
  m.lineTo(rx * 0.2, ry * 0.1); m.closePath();
  cel(m, { fill: D.hairSh, sh: D.hairLn, hi: D.hair, line: D.hairLn, lw: 2.4, d: rx * 0.18 });
}
function hairFront(D, L) {
  const rx = D.headRx, ry = D.headRy, tq = q12(L), sway = Math.sin(tq * 2.3) * 2;
  const cap = new Path2D();
  if (D.style === 'spiky') {   // a boy's spiky crown: sharp uneven tips
    cap.moveTo(-rx * 1.1, ry * 0.1); const tips = [[-rx * 1.35, -ry * 0.5], [-rx * 0.9, -ry * 0.75], [-rx * 1.1, -ry * 1.3], [-rx * 0.4, -ry * 1.15], [-rx * 0.2, -ry * 1.55], [rx * 0.3, -ry * 1.15], [rx * 0.8, -ry * 1.35], [rx * 0.95, -ry * 0.8], [rx * 1.3, -ry * 0.75], [rx * 1.0, -ry * 0.45]];
    const base = [[-rx * 0.95, -ry * 0.4], [-rx * 0.8, -ry * 0.9], [-rx * 0.55, -ry * 1.0], [-rx * 0.1, -ry * 1.0], [rx * 0.2, -ry * 1.0], [rx * 0.6, -ry * 0.95], [rx * 0.85, -ry * 0.7], [rx * 1.0, -ry * 0.6], [rx * 1.0, -ry * 0.35]];
    for (let i = 0; i < tips.length; i++) { cap.lineTo(tips[i][0] + sway, tips[i][1]); if (base[i]) cap.lineTo(base[i][0], base[i][1]); }
    cap.lineTo(rx * 0.75, -ry * 0.3); cap.lineTo(rx * 0.5, -ry * 0.55); cap.lineTo(rx * 0.35, -ry * 0.22); cap.lineTo(rx * 0.1, -ry * 0.5); cap.lineTo(-rx * 0.1, -ry * 0.2); cap.lineTo(-rx * 0.35, -ry * 0.48); cap.lineTo(-rx * 0.7, -ry * 0.1); cap.closePath();
  } else {   // fringe of pointed locks under a smooth crown
    cap.moveTo(-rx * 1.12, ry * (D.style === 'pony' ? 0.5 : 0.15)); cap.bezierCurveTo(-rx * 1.3, -ry * 0.8, -rx * 0.5, -ry * 1.38, rx * 0.3, -ry * 1.22); cap.bezierCurveTo(rx * 0.9, -ry * 1.12, rx * 1.2, -ry * 0.6, rx * 1.1, -ry * 0.2);
    const n = D.style === 'bun' ? 3 : 5; for (let i = 0; i < n; i++) { const u = i / n, x0 = lerp(rx * 1.1, -rx * 0.8, u), x1 = lerp(rx * 1.1, -rx * 0.8, u + 1 / n), dep = (D.style === 'bun' ? 0.25 : 0.5) + ((i * 37) % 5) * 0.05;
      cap.lineTo(lerp(x0, x1, 0.5) + sway * (1 - u), -ry * (0.9 - dep) + (i % 2) * ry * 0.06); cap.lineTo(x1, -ry * (0.7 - (i % 2) * 0.1)); }
    cap.lineTo(-rx * 0.95, ry * 0.05); cap.closePath();
  }
  cel(cap, { fill: D.hair, sh: D.hairSh, hi: D.hairHi, line: D.hairLn, lw: 2.4, d: rx * 0.2,
    paint: (k) => { k.strokeStyle = D.style === 'bun' ? 'rgba(255,255,255,0.9)' : 'rgba(200,180,255,0.85)'; k.lineWidth = Math.max(2.5, ry * 0.08); k.beginPath(); k.moveTo(-rx * 0.85, -ry * 0.72); k.quadraticCurveTo(-rx * 0.2, -ry * 1.05, rx * 0.55, -ry * 0.92); k.stroke(); } });   // angel-ring highlight
  if (D.style === 'pony') { cel(circ(-rx * 0.85, ry * 0.12, rx * 0.36), { fill: '#2a2670', sh: '#16134a', hi: '#6a62d0', line: '#0b0824', lw: 2, d: 4 }); cel(circ(-rx * 0.85, ry * 0.12, rx * 0.14), { fill: PAL.cyan, line: '#0b0824', lw: 1.5, d: 2 }); }   // the courier's headset
  if (D.style === 'band') { const b = new Path2D(); b.moveTo(-rx * 1.15, -ry * 0.5); b.quadraticCurveTo(0, -ry * 0.82, rx * 1.12, -ry * 0.5); b.lineTo(rx * 1.1, -ry * 0.3); b.quadraticCurveTo(0, -ry * 0.6, -rx * 1.15, -ry * 0.28); b.closePath();
    cel(b, { fill: '#ff2e5a', sh: '#a8143e', hi: '#ff9ab0', line: '#5a0a22', lw: 2.2, d: 4 }); cel(limb(ribbonPts(-rx * 1.1, -ry * 0.4, Math.PI * 0.85, rx * 0.9, 5, tq, 8), 9, 2), { fill: '#ff2e5a', sh: '#a8143e', line: '#5a0a22', lw: 2, d: 3 }); }
}

// props held in a hand (o.hold): 'bowl' (steaming noodles), 'tape' (a cassette), 'flower'. Big and bold (about 22% of the figure height)
function heldProp(kind, p, H, L, rim) {
  const c = ctx, r = H * 0.1, x = p[0] + r * 0.15, y = p[1] - r * 0.5;
  if (kind === 'bowl') {
    for (let i = 0; i < 3; i++) { const sx = x - r * 0.5 + i * r * 0.5, ph = L * 3 + i * 1.7; c.save(); c.globalAlpha = 0.75; c.strokeStyle = PAL.cream; c.lineWidth = r * 0.09; c.lineCap = 'round'; c.beginPath();
      c.moveTo(sx, y - r * 0.35); c.bezierCurveTo(sx + Math.sin(ph) * r * 0.25, y - r * 0.8, sx - Math.sin(ph) * r * 0.25, y - r * 1.1, sx + Math.sin(ph + 1) * r * 0.15, y - r * 1.5); c.stroke(); c.restore(); }   // steam
    cel(ell(x, y - r * 0.32, r * 1.02, r * 0.26), { fill: '#f2c46a', sh: '#c88a3a', hi: '#fff0c0', line: '#6a3a12', lw: r * 0.06, d: r * 0.1 });   // noodles + broth
    c.save(); c.strokeStyle = '#fff4d8'; c.lineWidth = r * 0.05; for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(x - r * 0.45 + i * r * 0.3, y - r * 0.3, r * 0.14, Math.PI, 0); c.stroke(); } c.restore();
    const bowl = new Path2D(); bowl.moveTo(x - r * 1.05, y - r * 0.32); bowl.quadraticCurveTo(x - r * 0.95, y + r * 0.62, x, y + r * 0.66); bowl.quadraticCurveTo(x + r * 0.95, y + r * 0.62, x + r * 1.05, y - r * 0.32); bowl.quadraticCurveTo(x, y - r * 0.12, x - r * 1.05, y - r * 0.32); bowl.closePath();
    cel(bowl, { fill: '#ff2e5a', sh: '#a8143e', hi: '#ff9ab0', rim, line: '#4a0a20', lw: r * 0.07, d: r * 0.28, paint: (k) => { k.fillStyle = PAL.cream; k.fillRect(x - r, y + r * 0.05, r * 2, r * 0.1); } });
    c.save(); c.strokeStyle = '#d8a050'; c.lineWidth = r * 0.07; c.lineCap = 'round'; c.beginPath(); c.moveTo(x + r * 0.3, y - r * 0.4); c.lineTo(x + r * 1.1, y - r * 1.1); c.moveTo(x + r * 0.45, y - r * 0.35); c.lineTo(x + r * 1.25, y - r * 0.98); c.stroke(); c.restore();   // chopsticks
  } else if (kind === 'tape') {
    const w = r * 1.5, h = r * 0.95; cel(poly([[x - w / 2, y - h], [x + w / 2, y - h], [x + w / 2, y], [x - w / 2, y]]), { fill: '#1b1535', sh: '#0b0820', hi: '#4a3d8a', rim, line: '#08051a', lw: r * 0.06, d: r * 0.15,
      paint: (k) => { k.fillStyle = PAL.magenta; k.fillRect(x - w * 0.42, y - h * 0.88, w * 0.84, h * 0.3); k.fillStyle = PAL.cream; k.fillRect(x - w * 0.3, y - h * 0.5, w * 0.6, h * 0.3); k.fillStyle = '#1b1535'; for (const s2 of [-1, 1]) { k.beginPath(); k.arc(x + s2 * w * 0.17, y - h * 0.35, h * 0.1, 0, TAU); k.fill(); } } });
  } else if (kind === 'flower') {
    c.save(); c.strokeStyle = '#2a8a4a'; c.lineWidth = r * 0.08; c.beginPath(); c.moveTo(x, y + r * 0.3); c.lineTo(x + r * 0.1, y - r * 1.1); c.stroke(); c.restore();
    for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + L; cel(circ(x + r * 0.1 + Math.cos(a) * r * 0.32, y - r * 1.2 + Math.sin(a) * r * 0.32, r * 0.26), { fill: PAL.pink, sh: '#d4608f', hi: '#ffe0ee', line: '#8a2a56', lw: r * 0.05, d: r * 0.08 }); }
    cel(circ(x + r * 0.1, y - r * 1.2, r * 0.18), { fill: PAL.gold, sh: '#c88a3a', line: '#6a3a12', lw: r * 0.05, d: r * 0.06 });
  }
}
function ik(S, T, a, b) {
  let dx = T[0] - S[0], dy = T[1] - S[1], dd = Math.hypot(dx, dy); const m = (a + b) * 0.995; if (dd > m) { dx *= m / dd; dy *= m / dd; dd = m; }
  const th = Math.atan2(dy, dx), al = Math.acos(clamp((a * a + dd * dd - b * b) / (2 * a * dd), -1, 1)), sg = dx >= 0 ? 1 : -1;
  const E = [S[0] + Math.cos(th + al * sg) * a, S[1] + Math.sin(th + al * sg) * a];
  return [S, E, [S[0] + dx, S[1] + dy]];
}
// ---------------- the body
function person(who, x, gy, s, L, o = {}) {
  const D = CAST[who], c = ctx, Lq = q12(L), dir = o.dir || 1;
  const P = poseAt(o.act || 'idle', Lq, o.phase);
  const [exName] = atTime(o.ex || 'calm', Lq), F = FACE[exName] || FACE.calm;
  if (o.with && P.hug > 0.01) { P.aF = lerp(P.aF, 1.35, P.hug); P.aB = lerp(P.aB, 1.25, P.hug);
    if (CAST[o.with.who].h < D.h * 0.8) { const k = P.hug; P.sit = 0.8 * k; P.lF = lerp(P.lF, 1.4, k); P.kF = lerp(P.kF, 1.6, k); P.lB = lerp(P.lB, 0.1, k); P.kB = lerp(P.kB, 1.6, k); P.aF = lerp(P.aF, 1.0, k); P.aB = lerp(P.aB, 0.95, k); } }   // hugging a smaller one: kneel down to them
  const shake = P.shake ? Math.sin(Lq * 60) * 2.5 * P.shake : 0;
  const legLen = D.thigh + D.shin, hunch = D.hunch || 0;
  // contact shadow on the ground (soft, coloured), never floating: it shrinks only when the body lifts
  c.save(); c.translate(x, gy); c.scale(s, s);
  c.fillStyle = 'rgba(8,4,26,0.5)'; c.beginPath(); c.ellipse(P.rot ? dir * legLen * 0.6 * Math.sin(P.rot) : 0, 4, D.h * (0.16 + 0.35 * Math.sin(P.rot || 0)), D.h * 0.025, 0, 0, TAU); c.fill();
  c.scale(dir, 1); c.rotate(P.rot);
  const hipY = (o.seat && P.sit > 0.5 ? -o.seat - D.hip * 0.4 : -legLen * (1 - P.sit * 0.62)) + P.bob + P.dy;
  const pelvis = [P.dx + shake, hipY], lean = P.lean + hunch;
  const chest = add(pelvis, rot(0, -D.torso, lean)), neck = add(chest, rot(0, -D.neck, lean + P.head * 0.5));
  const headC = add(neck, rot(0, -D.headRy * 0.92, lean + P.head));
  const shF = add(chest, rot(D.sw * 0.78, D.torso * 0.1, lean)), shB = add(chest, rot(-D.sw * 0.7, D.torso * 0.1, lean));
  const hipF = add(pelvis, [D.hip * 0.45, 0]), hipB = add(pelvis, [-D.hip * 0.45, 0]);
  const legPts = (h, a, k) => { const kn = add(h, down(D.thigh, a)), ft = add(kn, down(D.shin, a - k)); return [h, kn, ft]; };
  const armPts = (sh, a, e) => { const el = add(sh, down(D.upper, a + lean)), hd = add(el, down(D.fore, a + e + lean)); return [sh, el, hd]; };
  let LB = legPts(hipB, P.lB, P.kB), LF = legPts(hipF, P.lF, P.kF);
  if (!P.rot && !P.sit && P.dy >= -1) {   // planted feet stay on the ground (the lower one touches y 0): no hovering
    const low = Math.max(LB[2][1], LF[2][1]), dy = -low; if (Math.abs(dy) < 40) { const sh = (p) => p.map((q) => [q[0], q[1] + dy]); LB = sh(LB); LF = sh(LF); pelvis[1] += dy; chest[1] += dy; neck[1] += dy; headC[1] += dy; shF[1] += dy; shB[1] += dy; } }
  let AB = armPts(shB, P.aB, P.eB), AF = armPts(shF, P.aF, P.eF);
  if (o.with && P.hug > 0.05) {   // hug: both arms wrap round the partner's back (IK to points behind their torso); the one drawn later covers the other's arms, so they read as round the back
    const pd = CAST[o.with.who], rel = (o.with.x - x) / s * dir, k = EZ.io(P.hug);
    const theirChest = -(pd.thigh + pd.shin) - pd.torso * 0.7;
    const hy = clamp(theirChest, Math.min(shF[1], shB[1]) - D.upper * 0.2, Math.max(shF[1], shB[1]) + D.upper * 0.9);
    const tF = [rel + pd.sw * 0.55, hy + pd.torso * 0.12], tB = [rel + pd.sw * 0.35, hy - pd.torso * 0.08];
    const aF2 = ik(shF, tF, D.upper, D.fore), aB2 = ik(shB, tB, D.upper, D.fore), mix = (A0, A1) => A0.map((p, i) => [lerp(p[0], A1[i][0], k), lerp(p[1], A1[i][1], k)]);
    AF = mix(AF, aF2); AB = mix(AB, aB2);
  }
  if (o.with && P.hand > 0.5 && P.hug < 0.05) {   // hold hands: two-bone IK to a hand point halfway to the partner
    const pd = CAST[o.with.who], rel = (o.with.x - x) / s * dir, fwd = rel >= 0, S = fwd ? shF : shB;
    const theirSh = -(pd.thigh + pd.shin + pd.torso * 0.94), reach = Math.min(D.upper + D.fore, pd.upper + pd.fore);
    const T = [rel / 2, (S[1] + theirSh) / 2 + reach * 0.62], arm = ik(S, T, D.upper, D.fore);
    if (fwd) AF = arm; else AB = arm;
  }
  const tr = o.track !== false && !CAST_NOTRACK_G() && typeof track === 'function';
  if (tr) { const top = Math.min(headC[1] - D.headRy * 1.5, AF[2][1] - 14, AB[2][1] - 14), xs = [headC[0] - D.headRx * 1.4, headC[0] + D.headRx * 1.4, AF[2][0], AB[2][0], LF[2][0], LB[2][0], pelvis[0] - D.sw];
    track(o.kind || 'hero', Math.min(...xs) - 10, top, Math.max(...xs, pelvis[0] + D.sw) + 10, Math.max(LF[2][1], LB[2][1], 0) + 8, D.name);
    track('face', headC[0] - D.headRx * 1.2, headC[1] - D.headRy * 1.35, headC[0] + D.headRx * 1.2, headC[1] + D.headRy * 1.1); }
  const rim = o.rim || PAL.cyan, H = D.h, actNow = atTime(o.act || 'idle', Lq)[0];
  // 12-11 art review: no capsules, no stick limbs. Shaped torso (shoulders, chest, waist, hem), tapered sleeves and trousers with a
  // knee, real hands (palm, thumb, fingers) and shoes, every piece a cel: flat fill, HARD shadow crescent, hard highlight, neon rim
  // on the lit side, coloured outline. Widths come from the design's height so every person keeps one fixed build.
  const lw = Math.max(2.6, H * 0.0062), legW = [H * 0.078 * (D.legK || 1), H * 0.048 * (D.legK || 1)], armW = [H * 0.07 * (D.armK || 1), H * 0.044 * (D.armK || 1)];
  const cloth = { fill: D.top, sh: D.topSh, hi: D.topHi, rim, line: D.topLn, lw, d: H * 0.028 };
  const clothFar = { fill: D.topSh, sh: D.topLn, hi: D.top, rim: null, line: D.topLn, lw, d: H * 0.02 };
  const pants = { fill: D.pants, sh: D.pantsSh, hi: D.pantsHi || '#5a55c8', line: '#0e0c30', lw, d: H * 0.02 };
  const skin = { fill: D.skin, sh: D.skinSh, hi: '#ffe0c8', line: D.skinLn, lw: lw * 0.85, d: H * 0.012 };
  const shoe = (p, far) => { const L2 = H * 0.05, sh = smooth([[p[0] - L2 * 0.45, p[1] - L2 * 0.62], [p[0] + L2 * 0.35, p[1] - L2 * 0.66], [p[0] + L2 * 1.05, p[1] - L2 * 0.36], [p[0] + L2 * 1.25, p[1] - L2 * 0.05], [p[0] + L2 * 0.9, p[1] + 1], [p[0] - L2 * 0.5, p[1] + 1]]);
    cel(sh, { fill: far ? D.shoeSh || '#0b0826' : D.shoe, sh: '#0b0826', hi: D.shoeHi || '#ff9a80', line: '#08051a', lw, d: L2 * 0.28 });
    c.save(); c.fillStyle = 'rgba(255,241,214,0.85)'; c.fillRect(p[0] - L2 * 0.5, p[1] - L2 * 0.14, L2 * 1.6, L2 * 0.13); c.restore(); };   // a cream sole stripe: the 80s sneaker
  const leg = (P3, near) => {
    if (D.skirt) { cel(limb(P3, legW[0] * 0.55, legW[1] * 0.7), { fill: near ? '#3a2850' : '#22163a', sh: '#140c26', hi: '#5a4878', line: '#0e0820', lw, d: 4 }); shoe(P3[2], !near); return; }
    const kn = P3[1], mid = [lerp(P3[0][0], kn[0], 0.5), lerp(P3[0][1], kn[1], 0.5)], cf = [lerp(kn[0], P3[2][0], 0.45), lerp(kn[1], P3[2][1], 0.45)];
    const W0 = legW[0], an = [lerp(kn[0], P3[2][0], 0.9), lerp(kn[1], P3[2][1], 0.9)];
    cel(limbW([P3[0], mid, kn, cf, an, P3[2]], [W0 * 1.08, W0 * 0.9, W0 * 0.66, W0 * 0.7, W0 * 0.62, W0 * 0.66]), Object.assign({}, pants, near ? { rim } : { fill: D.pantsSh, sh: '#0b0826', hi: D.pants }));
    c.save(); c.strokeStyle = 'rgba(8,4,30,0.55)'; c.lineWidth = lw * 0.8; c.lineCap = 'round'; c.beginPath(); c.moveTo(kn[0] - legW[0] * 0.2, kn[1] - 4); c.quadraticCurveTo(kn[0], kn[1] + 6, kn[0] + legW[0] * 0.25, kn[1] - 2); c.stroke(); c.restore();   // knee crease
    shoe(P3[2], !near); };
  // a hand: palm + thumb + fingers, oriented along the forearm. kind: 'rest' (curled), 'open' (wave, give), 'point', 'fist'
  const hand = (A, near, kind) => {
    const e = A[1], w = A[2], ang = Math.atan2(w[1] - e[1], w[0] - e[0]), hs = H * 0.04 * (D.handK || 1);
    c.save(); c.translate(w[0], w[1]); c.rotate(ang);
    const sk = Object.assign({}, skin, near ? { rim } : { fill: D.skinSh, sh: D.skinLn, hi: D.skin });
    if (kind === 'open') for (let i = 0; i < 4; i++) { const a = (i - 1.5) * 0.28; cel(limb([[hs * 0.9, (i - 1.5) * hs * 0.32], [hs * 0.9 + Math.cos(a) * hs * 1.05, (i - 1.5) * hs * 0.32 + Math.sin(a) * hs * 1.05]], hs * 0.32, hs * 0.24), sk); }
    if (kind === 'point') cel(limb([[hs * 0.9, -hs * 0.25], [hs * 2.3, -hs * 0.3]], hs * 0.34, hs * 0.26), sk);
    const palm = smooth([[-hs * 0.15, -hs * 0.55], [hs * 0.7, -hs * 0.62], [hs * (kind === 'open' ? 1.15 : 1.25), -hs * 0.2], [hs * (kind === 'open' ? 1.1 : 1.2), hs * 0.45], [hs * 0.6, hs * 0.7], [-hs * 0.15, hs * 0.5]]);
    cel(palm, Object.assign({}, sk, { paint: kind === 'open' ? null : (k) => { k.strokeStyle = D.skinLn; k.lineWidth = Math.max(1.2, lw * 0.5); for (let i = 0; i < 3; i++) { k.beginPath(); k.moveTo(hs * 0.7, -hs * 0.3 + i * hs * 0.32); k.lineTo(hs * 1.25, -hs * 0.3 + i * hs * 0.32); k.stroke(); } } }));
    cel(limb([[hs * 0.25, -hs * 0.45], [hs * 0.75, -hs * 0.95]], hs * 0.36, hs * 0.26), sk);   // thumb
    c.restore(); };
  const handKind = (near) => (/wave|cheer/.test(actNow) ? 'open' : /point/.test(actNow) && near ? 'point' : /give|surprised|scared/.test(actNow) ? 'open' : /angry/.test(actNow) ? 'fist' : 'rest');
  const arm = (A, near) => {
    const el = A[1], m1 = [lerp(A[0][0], el[0], 0.5), lerp(A[0][1], el[1], 0.5)], wr = [lerp(el[0], A[2][0], 0.86), lerp(el[1], A[2][1], 0.86)];
    if (D.rolled) {   // rolled sleeves (the cook): cloth to the elbow, skin forearm
      cel(limb([el, A[2]], armW[1] * 1.05, armW[1] * 0.9), Object.assign({}, skin, near ? { rim } : { fill: D.skinSh }));
      cel(limb([A[0], m1, el], armW[0], armW[0] * 0.85), near ? cloth : clothFar);
      cel(limb([[lerp(m1[0], el[0], 0.75), lerp(m1[1], el[1], 0.75)], el], armW[0] * 1.02, armW[0] * 0.92), Object.assign({}, near ? cloth : clothFar, { fill: D.topHi, sh: D.top }));
    } else {
      cel(limbW([A[0], m1, el, wr], [armW[0] * 1.05, armW[0] * 0.88, armW[0] * 0.74, armW[1] * 1.05]), near ? cloth : clothFar);
      cel(limb([[lerp(el[0], wr[0], 0.7), lerp(el[1], wr[1], 0.7)], wr], armW[1] * 1.12, armW[1] * 1.12), Object.assign({}, near ? cloth : clothFar, { fill: D.cuff || D.topSh, sh: D.topLn }));   // cuff
    }
    hand(A, near, handKind(near)); };
  // cane (elder): stands on the ground beside the far hand
  if (D.cane && !P.rot && !P.sit) { const hx = AB[2][0] + H * 0.03, hy = AB[2][1]; cel(limb([[hx, hy - 8], [hx - 4, -2]], H * 0.018, H * 0.016), { fill: '#a8642a', sh: '#6a3612', hi: '#e0a060', line: '#3a1a06', lw, d: 3 });
    cel(limb([[hx, hy - 8], [hx + H * 0.035, hy - 14]], H * 0.02, H * 0.02), { fill: '#a8642a', sh: '#6a3612', hi: '#e0a060', line: '#3a1a06', lw, d: 3 }); }
  if (D.style === 'spiky' && P.hug < 0.5) { const hb = add(chest, rot(-D.sw * 0.35, -D.torso * 0.04, lean)); cel(ell(hb[0], hb[1], D.sw * 0.62, D.torso * 0.14, lean - 0.2), { fill: D.topSh, sh: D.topLn, hi: D.top, line: D.topLn, lw, d: 5 }); }   // the hood behind the neck
  arm(AB, false); leg(LB, false);
  if (!D.skirt) leg(LF, true);
  // torso: a shaped jacket / hoodie / cardigan, never a capsule
  const tq = (dx, dy) => add(chest, rot(dx, dy, lean)), sw = D.sw * 1.22, T = D.torso;
  const waist = D.waist || 0.62, hem = D.hem || 1.04;
  if (D.skirt) {   // the elder's long skirt over the legs: sways with the walk, hem just above the shoes
    const kx = (LF[1][0] + LB[1][0]) / 2, fy = Math.min(LF[2][1], LB[2][1]), sway = Math.sin(Lq * 5) * 4 + (LF[2][0] - LB[2][0]) * 0.18;
    const sk = smooth([add(pelvis, [-D.hip * 1.2, -T * 0.08]), add(pelvis, [D.hip * 1.25, -T * 0.08]), [kx + D.hip * 2.6 + sway, fy - H * 0.075], [kx + D.hip * 1.4 + sway, fy - H * 0.06], [kx - D.hip * 1.2 + sway, fy - H * 0.06], [kx - D.hip * 2.4 + sway, fy - H * 0.08], [pelvis[0] - D.hip * 1.7, pelvis[1] + T * 0.3]]);
    cel(sk, { fill: D.pants, sh: D.pantsSh, hi: D.pantsHi || '#6a58a8', rim, line: '#160c2e', lw, d: H * 0.03,
      paint: (k) => { k.strokeStyle = 'rgba(10,4,30,0.45)'; k.lineWidth = lw; for (let i = -1; i <= 1; i++) { k.beginPath(); k.moveTo(pelvis[0] + i * D.hip * 0.6, pelvis[1] + 10); k.lineTo(kx + i * D.hip * 1.1 + sway, fy - H * 0.08); k.stroke(); } } });
    shoe(LF[2], false);
  }
  cel(limb([chest, add(neck, rot(0, -D.headRy * 0.35, lean))], D.headRx * 0.58, D.headRx * 0.46), Object.assign({}, skin, { paint: (k) => { k.fillStyle = D.skinSh; k.beginPath(); k.moveTo(neck[0] - D.headRx, neck[1] - D.headRy * 0.3); k.lineTo(neck[0] + D.headRx, neck[1] - D.headRy * 0.3); k.lineTo(neck[0] + D.headRx * 0.2, neck[1] + D.neck * 0.55 + D.headRx * 0.25); k.lineTo(neck[0] - D.headRx * 0.6, neck[1] + D.neck * 0.8 + D.headRx * 0.3); k.fill(); } }));   // hard jaw shadow cast on the neck (a slanted cel plane)
  const bodyPts = [tq(-sw * 0.22, -T * 0.05), tq(sw * 0.2, -T * 0.06), tq(sw * 0.82, -T * 0.02), tq(sw * 1.0, T * 0.1), tq(sw * 0.86, T * 0.32), tq(sw * 0.62, T * waist), tq(sw * 0.76, T * hem * 0.97), tq(sw * 0.74, T * hem), tq(sw * 0.74, T * hem), tq(0, T * hem * 1.02),
    tq(-sw * 0.7, T * hem), tq(-sw * 0.7, T * hem), tq(-sw * 0.72, T * hem * 0.97), tq(-sw * 0.64, T * waist), tq(-sw * 0.84, T * 0.3), tq(-sw * 0.96, T * 0.06), tq(-sw * 0.7, -T * 0.03)];
  const body = smooth(bodyPts);
  cel(body, Object.assign({}, cloth, { d: sw * 0.42, paint: (k) => {
    k.fillStyle = D.topSh; k.beginPath(); const a = tq(-sw * 1.1, T * 0.12), b = tq(-sw * 0.25, T * 0.2), e = tq(-sw * 0.1, T * 1.1), f = tq(-sw * 1.1, T * 1.1); k.moveTo(a[0], a[1]); k.lineTo(b[0], b[1]); k.lineTo(e[0], e[1]); k.lineTo(f[0], f[1]); k.fill();   // hard form shadow on the back half
    if (who === 'woman') { k.save(); const s0 = tq(-sw * 1.2, T * 0.36); k.translate(s0[0], s0[1]); k.rotate(lean); k.fillStyle = PAL.cream; k.fillRect(0, 0, sw * 2.5, T * 0.07); k.fillStyle = '#24184e'; k.fillRect(0, T * 0.09, sw * 2.5, T * 0.03); k.restore();
      k.fillStyle = PAL.cyan; const p1 = tq(sw * 0.3, -T * 0.06), p2 = tq(sw * 1.05, T * 0.06), p3 = tq(sw * 0.95, T * 0.22), p4 = tq(sw * 0.2, T * 0.12); k.beginPath(); k.moveTo(p1[0], p1[1]); k.lineTo(p2[0], p2[1]); k.lineTo(p3[0], p3[1]); k.lineTo(p4[0], p4[1]); k.fill();   // the courier's cyan shoulder panel
      k.strokeStyle = D.topLn; k.lineWidth = lw; const z0 = tq(sw * 0.3, T * 0.05), z1 = tq(sw * 0.22, T * hem); k.beginPath(); k.moveTo(z0[0], z0[1]); k.lineTo(z1[0], z1[1]); k.stroke(); }   // zip line
    if (who === 'child') { k.fillStyle = D.topSh; const p = tq(-sw * 0.25, T * 0.6); k.beginPath(); k.ellipse(p[0] + sw * 0.35, p[1], sw * 0.62, T * 0.16, lean, 0, TAU); k.fill();   // kangaroo pocket
      k.fillStyle = PAL.gold; k.beginPath(); const z = [[-0.9, 0.26], [-0.45, 0.2], [-0.1, 0.32], [0.3, 0.2], [0.7, 0.3], [1.1, 0.22], [1.1, 0.33], [0.7, 0.41], [0.3, 0.31], [-0.1, 0.43], [-0.45, 0.31], [-0.9, 0.37]];
      z.forEach(([u, v], i) => { const q = tq(sw * u, T * v); i ? k.lineTo(q[0], q[1]) : k.moveTo(q[0], q[1]); }); k.fill();   // the 80s zig-zag stripe
      k.strokeStyle = PAL.cream; k.lineWidth = lw; for (const u of [0.05, 0.35]) { const q0 = tq(sw * u, T * 0.02), q1 = tq(sw * (u + 0.05), T * 0.2); k.beginPath(); k.moveTo(q0[0], q0[1]); k.lineTo(q1[0], q1[1]); k.stroke(); } }   // drawstrings
    if (who === 'elder') { k.fillStyle = D.topHi; const s0 = tq(sw * 0.12, -T * 0.05), s1 = tq(sw * 0.4, T * 0.95), s2 = tq(sw * 0.1, T * 0.95), s3 = tq(-sw * 0.1, -T * 0.04); k.beginPath(); k.moveTo(s0[0], s0[1]); k.lineTo(s1[0], s1[1]); k.lineTo(s2[0], s2[1]); k.lineTo(s3[0], s3[1]); k.fill();   // cardigan placket
      k.fillStyle = PAL.gold; for (let i = 0; i < 4; i++) { const a2 = tq(sw * 0.24, T * (0.2 + i * 0.2)); k.beginPath(); k.arc(a2[0], a2[1], H * 0.008, 0, TAU); k.fill(); } }
    if (who === 'man') { k.fillStyle = '#ffffff22'; for (let i = 0; i < 3; i++) { const a2 = tq(-sw * 0.8 + i * sw * 0.6, 0); k.fillRect(a2[0], a2[1], sw * 0.12, T); } }   // shirt stripes
  } }));
  // collar: a popped jacket collar, a cardigan shawl, a shirt collar
  const col = smooth([tq(-sw * 0.55, -T * 0.08), tq(-sw * 0.1, -T * 0.16), tq(sw * 0.45, -T * 0.1), tq(sw * 0.55, T * 0.06), tq(sw * 0.15, T * (who === 'elder' ? 0.3 : 0.12)), tq(-sw * 0.4, T * 0.06)]);
  cel(col, { fill: who === 'woman' ? PAL.coralHi : who === 'child' ? D.topSh : D.topHi, sh: D.topSh, hi: '#ffffff', rim, line: D.topLn, lw, d: sw * 0.2 });
  if (who === 'man') { const ap = poly([tq(-sw * 0.6, T * 0.42), tq(sw * 0.72, T * 0.42), add(pelvis, [D.hip * 1.9, D.thigh * 0.8]), add(pelvis, [D.hip * 0.2, D.thigh * 0.86]), add(pelvis, [-D.hip * 1.5, D.thigh * 0.8])]);
    cel(ap, { fill: D.apron, sh: D.apronSh, hi: '#e8d8bc', line: '#5a3a6a', lw, d: sw * 0.4,
      paint: (k) => { k.strokeStyle = '#8a6a9e'; k.lineWidth = lw * 0.8; const p = tq(-sw * 0.66, T * 0.6), q = tq(sw * 0.7, T * 0.6); k.beginPath(); k.moveTo(p[0], p[1]); k.lineTo(q[0], q[1]); k.stroke(); } });   // the cook's cream apron: hard violet crescent, never flat white
    const st = tq(-sw * 0.1, T * 0.5); cel(limb([st, add(st, rot(-sw * 0.7, T * 0.3, lean))], H * 0.012, H * 0.006), { fill: D.apron, sh: D.apronSh, line: '#5a3a6a', lw: lw * 0.7, d: 2 }); }
  if (who === 'woman') { const sc = ribbonPts(neck[0] - 4, neck[1] + 6, Math.PI * 0.9, T * 0.9, 10, Lq, 9); cel(limb(sc, H * 0.04, 0), { fill: PAL.pink, sh: '#d4608f', hi: '#ffe0ee', line: '#8a2a56', lw, d: 5 }); }
  // head
  c.save(); c.translate(headC[0], headC[1]); c.rotate(lean * 0.3 + P.head);
  hairBack(D, Lq);
  let talk = null;
  if (o.says) { const w = o.says.find((q) => Lq >= q.start && Lq < q.end); if (w) talk = ['A', 'E', 'O', 'A', 'line'][Math.floor((Lq - w.start) * 9) % 5]; }
  drawFace(D, F, Lq, { talk, seed: D.h * 0.01 });
  hairFront(D, Lq);
  c.restore();
  arm(AF, true);
  if (o.hold || actNow === 'give') heldProp(o.hold || 'bowl', AF[2], H, Lq, rim);   // a key prop sits in the front hand (give: a steaming bowl)
  c.restore();
  return { head: [x + dir * headC[0] * s, gy + headC[1] * s] };
}
