// =====================================================================
//  characters/courier.js: the courier (coral jacket = her one accent colour) and her bike, drawn from code in cel style.
//    courierRide(x, y, s, t)     side view on the bike, origin = ground under the bike centre, facing right
//    courierEyes(cx, cy, s, t)   extreme close-up of the eyes (almond eyes, brows, fringe, headset band) with a moving city reflection
//  Poses run on twos (12 fps), blinks on threes (8 fps); hair, scarf and wheels are travelling-sine ribbons / rotations.
// =====================================================================
function wheel(x, y, r, ang) {
  const c = ctx;
  cel(circ(x, y, r), { fill: PAL.rubber, sh: '#0e0a24', hi: PAL.rubberHi, line: '#08051a', lw: 4, d: 12 });
  cel(circ(x, y, r * 0.68), { fill: '#d8d0ff', sh: '#8f80d8', hi: '#ffffff', line: PAL.bodyLn, lw: 3, d: 9 });
  c.save(); c.translate(x, y); c.rotate(ang);
  for (let i = 0; i < 3; i++) { c.rotate(TAU / 3); cel(limb([[0, 0], [r * 0.64, 0]], r * 0.22, r * 0.12), { fill: '#3b2f86', sh: '#241a5e', hi: '#6f60d0', line: PAL.bodyLn, lw: 2.5, d: 6 }); }
  c.restore();
  cel(circ(x, y, r * 0.2), { fill: PAL.brass, sh: '#a26d1e', hi: '#ffe49a', line: '#5a3a0a', lw: 3, d: 5 });
  // brake disc ring ticks
  c.save(); c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, r * 0.78, ang * 0.3, ang * 0.3 + 1.1); c.stroke(); c.restore();
}
function courierRide(x, y, s, t, o = {}) {   // o.extra: not the hero (no layout tracking)
  const c = ctx, tq = q12(t), bob = Math.sin(tq * 9.4) * 3.2 + Math.sin(tq * 3.1) * 2, lean = Math.sin(tq * 2.3) * 0.012;
  c.save(); c.translate(x, y + bob * 0.4); c.scale(s, s); c.rotate(lean - 0.01);
  if (typeof track === 'function' && !o.extra) { track('hero', -200, -625, 215, 0); track('face', 15, -625, 150, -485); }   // engine/safe.js layout QA: rider + ground (the bike ends may bleed off a tight frame)
  // cast shadow on the wet road: coloured, soft
  c.save(); c.globalAlpha = 0.5; c.fillStyle = '#05030f'; c.beginPath(); c.ellipse(0, 6, 420, 20, 0, 0, TAU); c.fill(); c.restore();
  // tail light streak (backlit, additive, flickers on ones)
  const fl = 0.8 + 0.2 * Math.sin(t * 40);
  c.save(); c.globalCompositeOperation = 'lighter'; const lg = c.createLinearGradient(-340, 0, -1500, 0); lg.addColorStop(0, `rgba(255,60,130,${0.95 * fl})`); lg.addColorStop(1, 'rgba(255,60,130,0)');
  c.fillStyle = lg; c.fillRect(-1500, -262, 1160, 9 + Math.sin(t * 17) * 2); c.restore();
  wheel(-250, -118, 118, -t * 6.2);
  // headlight beam on the road (additive cone)
  c.save(); c.globalCompositeOperation = 'lighter'; const bg = c.createLinearGradient(330, -215, 1100, -40); bg.addColorStop(0, 'rgba(255,240,200,0.55)'); bg.addColorStop(1, 'rgba(255,240,200,0)');
  c.fillStyle = bg; c.beginPath(); c.moveTo(325, -222); c.lineTo(1250, -150); c.lineTo(1250, 20); c.lineTo(325, -196); c.closePath(); c.fill(); c.restore();
  // swing arm + exhaust
  cel(limb([[-250, -118], [-120, -200]], 20, 26), { fill: '#6b5bd0', sh: '#3b2f86', hi: '#aaa0ff', line: PAL.bodyLn, lw: 3, d: 5 });
  cel(limb([[-300, -160], [-70, -170], [60, -200]], 30, 24), { fill: '#c9c1ff', sh: '#8f80d8', hi: '#fff', line: PAL.bodyLn, lw: 3, d: 6 });
  // front fork + bar
  cel(limb([[250, -118], [215, -300]], 18, 14), { fill: PAL.brass, sh: '#a26d1e', hi: '#ffe49a', line: '#5a3a0a', lw: 3, d: 5 });
  wheel(250, -118, 118, -t * 6.2);
  // body
  const body = smooth([[-352, -258], [-300, -304], [-190, -334], [-60, -322], [20, -356], [120, -330], [215, -300], [300, -250], [340, -222], [312, -190], [230, -176], [90, -168], [-20, -190], [-150, -204], [-290, -232]]);
  cel(body, { fill: PAL.body, sh: PAL.bodySh, hi: PAL.bodyHi, rim: PAL.cyan, line: PAL.bodyLn, lw: 3.5, d: 14,
    paint: (k) => { k.fillStyle = PAL.teal; k.beginPath(); k.moveTo(-340, -215); k.lineTo(340, -285); k.lineTo(340, -255); k.lineTo(-340, -183); k.fill();
      k.fillStyle = PAL.magenta; k.beginPath(); k.moveTo(-340, -178); k.lineTo(340, -248); k.lineTo(340, -240); k.lineTo(-340, -170); k.fill(); } });
  // windscreen (cyan glass, hard highlight)
  cel(poly([[210, -318], [262, -392], [292, -380], [258, -312]]), { fill: 'rgba(120,230,255,0.55)', hi: 'rgba(255,255,255,0.6)', line: PAL.bodyLn, lw: 3, d: 7 });
  glow(330, -216, 90, 'rgba(255,245,210,1)', 0.7 + 0.2 * Math.sin(t * 31));
  // rider ---------------------------------------------------------------
  const sw = Math.sin(tq * 8.6) * 2;
  // far leg (behind), near leg
  cel(limb([[-90, -300], [40, -296], [-14, -196]], 62, 40), { fill: '#2c2a6e', sh: '#1a174a', hi: '#5a55c8', line: '#0e0c30', lw: 3, d: 9 });
  cel(poly([[-60, -200], [-10, -214], [34, -196], [30, -170], [-62, -170]]), { fill: '#241f4e', sh: '#120f30', hi: '#5a50a8', line: '#0b0824', lw: 3, d: 7 });
  // torso (jacket)
  const torso = smooth([[-150, -300], [-120, -368], [-60, -430 + sw], [14, -478 + sw], [80, -466 + sw], [80, -430 + sw], [30, -384], [-20, -324], [-70, -282]]);
  cel(torso, { fill: PAL.coral, sh: PAL.coralSh, hi: PAL.coralHi, rim: PAL.pink, line: PAL.coralLn, lw: 3.5, d: 13,
    paint: (k) => { k.fillStyle = PAL.cream; k.fillRect(-150, -372, 260, 14); k.fillStyle = '#24184e'; k.fillRect(-150, -352, 260, 6); } });
  cel(poly([[-190, -392], [-96, -462], [-30, -420], [-122, -346]]), { fill: PAL.cyan, sh: '#1c9ab8', hi: '#c9f6ff', line: '#0b3a5a', lw: 3.5, d: 8,
    paint: (k) => { k.fillStyle = PAL.cream; k.beginPath(); k.moveTo(-150, -378); k.lineTo(-100, -414); k.lineTo(-92, -400); k.lineTo(-142, -362); k.fill(); } });
  // arm
  cel(limb([[32, -450 + sw], [118, -388], [196, -338]], 48, 36), { fill: PAL.coral, sh: PAL.coralSh, hi: PAL.coralHi, rim: PAL.pink, line: PAL.coralLn, lw: 3.5, d: 10 });
  cel(circ(204, -334, 22), { fill: '#241f4e', sh: '#120f30', hi: '#5a50a8', line: '#0b0824', lw: 3, d: 6 });
  // scarf ribbon streaming back, hair ponytail ribbons
  const sc = ribbonPts(-4, -462 + sw, Math.PI + 0.22, 360, 34, t, 11, 0);
  cel(limb(sc, 40, 0), { fill: PAL.pink, sh: '#d4608f', hi: '#ffe0ee', line: '#8a2a56', lw: 3, d: 8, rim: null });
  // head
  const hx = 76, hy = -548 + sw * 0.5;
  c.save(); c.translate(hx, hy); c.scale(1.12, 1.12); c.rotate(-0.06);
  for (let i = 0; i < 3; i++) {   // ponytail locks (travelling sine)
    const lk = ribbonPts(-34, -30, Math.PI + 0.1 + i * 0.17, 250 - i * 36, 22 + i * 6, tq, 9, i * 1.7);
    cel(limb(lk, 30 - i * 5, 0), { fill: i === 1 ? PAL.hair : '#2a2070', sh: PAL.hairSh, hi: PAL.hairHi, line: PAL.hairLn, lw: 2.5, d: 6 });
  }
  const face = smooth([[-46, -8], [-38, -36], [-8, -52], [26, -46], [42, -26], [46, -12], [52, -4], [62, 8], [48, 10], [50, 20], [46, 26], [51, 33], [42, 46], [20, 51], [-6, 38], [-30, 20], [-44, 10]]);
  cel(face, { fill: PAL.skin, sh: PAL.skinSh, hi: PAL.skinHi, line: PAL.skinLn, lw: 2.2, d: 7, lx: 0.3 });
  // blink on threes: one closed drawing
  const bt = q8(t), blink = (bt % 3.1) > 2.9 && (bt % 3.1) < 3.05;
  c.save(); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(20, -9); c.quadraticCurveTo(32, blink ? -9 : -19, 47, -10); c.quadraticCurveTo(34, blink ? -8 : 0, 20, -9); c.fill();
  if (!blink) { c.save(); c.clip(); c.fillStyle = '#5b3ad6'; c.beginPath(); c.ellipse(38, -9, 6.5, 9, 0, 0, TAU); c.fill(); c.fillStyle = '#1a0f4e'; c.beginPath(); c.ellipse(39, -9, 3.3, 5, 0, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.fillRect(35, -14, 3, 3); c.restore(); }
  c.strokeStyle = '#1a0f3e'; c.lineWidth = 3.4; c.lineCap = 'round'; c.beginPath(); c.moveTo(17, -10); c.quadraticCurveTo(32, blink ? -9 : -20, 50, -12); c.lineTo(56, -17); c.stroke();
  c.lineWidth = 2.2; c.beginPath(); c.moveTo(12, -26); c.quadraticCurveTo(32, -30, 50, -22); c.stroke();
  c.strokeStyle = PAL.skinLn; c.lineWidth = 2; c.beginPath(); c.moveTo(48, 10); c.lineTo(41, 12); c.moveTo(54, 24); c.lineTo(44, 25); c.stroke();
  c.restore();
  // hair cap with fringe locks
  const hair = new Path2D(); hair.moveTo(-52, 18); hair.bezierCurveTo(-64, -30, -22, -68, 22, -62); hair.bezierCurveTo(48, -58, 58, -38, 54, -22); hair.lineTo(40, -33); hair.lineTo(36, -13); hair.lineTo(25, -30); hair.lineTo(18, -4); hair.lineTo(8, -28); hair.lineTo(-6, -8); hair.lineTo(-14, -26); hair.lineTo(-30, 8); hair.lineTo(-34, -14); hair.lineTo(-40, 30); hair.closePath();
  cel(hair, { fill: PAL.hair, sh: PAL.hairSh, hi: PAL.hairHi, line: PAL.hairLn, lw: 2.6, d: 8,
    paint: (k) => { k.strokeStyle = 'rgba(190,170,255,0.9)'; k.lineWidth = 4; k.beginPath(); k.moveTo(-40, -30); k.quadraticCurveTo(-10, -52, 24, -44); k.lineTo(14, -38); k.stroke(); } });
  // headset: band + cup (cyan lamp)
  cel(circ(-14, 8, 17), { fill: '#2a2670', sh: '#16134a', hi: '#6a62d0', line: '#0b0824', lw: 2.5, d: 6 });
  cel(circ(-14, 8, 6), { fill: PAL.cyan, sh: '#18a6c0', line: '#0b0824', lw: 2, d: 3 });
  glow(-14 + hx, 8 + hy, 40, 'rgba(50,230,255,0.9)', 0.35);
  c.restore();
  c.restore();
}

// ---- extreme close-up: the eyes. 'look' in -1..1 shifts the irises; city reflection drifts through them; light bands sweep the held cel
function eye(cx, cy, w, h, flip, blinkK, look, t) {
  const c = ctx; c.save(); c.translate(cx, cy); c.scale(flip, 1);
  const top = -h * blinkK, bot = h * 0.62 * blinkK;
  const sock = new Path2D(); sock.moveTo(-w / 2, 4); sock.bezierCurveTo(-w * 0.3, top * 1.25, w * 0.25, top * 1.35, w / 2, -h * 0.08 * blinkK); sock.bezierCurveTo(w * 0.28, bot * 1.3, -w * 0.28, bot * 1.35, -w / 2, 4); sock.closePath();
  c.fillStyle = '#fff7f2'; c.fill(sock);
  c.save(); c.clip(sock);
  const ix = look * w * 0.12, iy = 2, ir = h * 0.9;
  const iris = ell(ix, iy, ir * 0.78, ir * 1.12);
  const ig = c.createLinearGradient(0, iy - ir, 0, iy + ir); ig.addColorStop(0, '#2a1a86'); ig.addColorStop(0.55, '#6a45f0'); ig.addColorStop(1, '#2fd2ff');
  c.fillStyle = ig; c.fill(iris);
  c.save(); c.clip(iris);   // city lights reflected, drifting on ones
  for (let i = 0; i < 6; i++) { const rx = ix - ir + mod(i * 38 - t * 60, ir * 2); c.fillStyle = ['rgba(255,46,147,0.55)', 'rgba(50,230,255,0.5)', 'rgba(255,198,90,0.5)'][i % 3]; c.fillRect(rx, iy - ir * 0.2, 9, ir * 1.1); }
  c.restore();
  c.fillStyle = '#10082e'; c.fill(ell(ix, iy, ir * 0.3, ir * 0.46));
  c.fillStyle = '#fff'; c.fill(ell(ix - ir * 0.32, iy - ir * 0.5, ir * 0.22, ir * 0.27)); c.fill(circ(ix + ir * 0.28, iy + ir * 0.55, ir * 0.1));
  c.fillStyle = 'rgba(40,10,70,0.5)'; c.fillRect(-w, top * 1.2, w * 2, h * 0.55 * blinkK + 1);   // lid shadow, hard
  c.restore();
  c.strokeStyle = '#150a34'; c.lineCap = 'round'; c.lineJoin = 'round';
  c.lineWidth = h * 0.17; c.beginPath(); c.moveTo(-w / 2 - 8, 8); c.bezierCurveTo(-w * 0.3, top * 1.3, w * 0.25, top * 1.42, w / 2, -h * 0.08 * blinkK); c.stroke(); c.beginPath(); c.moveTo(-w / 2 - 8, 8); c.lineTo(-w / 2 - 30, -h * 0.22 * blinkK - 2); c.stroke();
  c.lineWidth = 4; c.strokeStyle = PAL.skinLn; c.beginPath(); c.moveTo(-w / 2, h * 0.28); c.bezierCurveTo(-w * 0.2, bot * 1.5, w * 0.2, bot * 1.55, w / 2 - 20, bot * 0.5); c.stroke();
  c.restore();
}
function courierEyes(cx, cy, s, t, o = {}) {   // o.extra: not the key object
  const c = ctx, tq = q12(t), bt = q8(t);
  c.save(); c.translate(cx, cy); c.scale(s, s);
  if (typeof track === 'function' && !o.extra) track('key', -500, -175, -100, 110, 'eye');   // engine/safe.js: the left eye is the key object (the pair is wider than a tall frame: keep the camera on this one)
  // skin plate: one flat shape with a hard shadow under the brow ridge and the nose bridge
  const skin = new Path2D(); skin.rect(-1300, -800, 2600, 1600);
  c.fillStyle = '#e8a183'; c.fill(skin);
  const SH = '#b96a82', HI = '#f6c2a6';
  c.fillStyle = SH; c.beginPath(); c.moveTo(-1300, -60); c.bezierCurveTo(-700, -165, -300, -150, -110, -80); c.lineTo(-110, -300); c.lineTo(-1300, -300); c.fill();
  c.beginPath(); c.moveTo(1300, -60); c.bezierCurveTo(700, -165, 300, -150, 110, -80); c.lineTo(110, -300); c.lineTo(1300, -300); c.fill();
  c.fillStyle = SH; c.beginPath(); c.moveTo(-34, -70); c.quadraticCurveTo(-60, 120, -70, 330); c.lineTo(-12, 330); c.quadraticCurveTo(0, 150, 10, -70); c.fill();   // nose bridge shadow plane
  c.fillStyle = HI; c.beginPath(); c.moveTo(14, -50); c.quadraticCurveTo(30, 120, 26, 300); c.lineTo(46, 300); c.quadraticCurveTo(52, 120, 38, -50); c.fill();
  c.fillStyle = 'rgba(255,90,110,0.35)'; c.beginPath(); c.ellipse(-560, 190, 160, 34, 0, 0, TAU); c.ellipse(560, 190, 160, 34, 0, 0, TAU); c.fill();   // one faint blush layer
  // blink: one closed drawing on threes, every ~3.1 s
  const ph = bt % 3.1, k = ph > 2.85 && ph < 3.0 ? 0.12 : ph > 3.0 && ph < 3.05 ? 0.55 : 1;
  const look = Math.sin(t * 0.9) * 0.6;
  eye(-300, 20, 380, 120, 1, k, look, t); eye(300, 20, 380, 120, -1, k, look, t);
  // brows
  c.strokeStyle = '#1b1248'; c.lineCap = 'round'; c.lineWidth = 12;
  c.beginPath(); c.moveTo(-520, -112); c.quadraticCurveTo(-340, -170, -130, -130); c.stroke(); c.beginPath(); c.moveTo(520, -112); c.quadraticCurveTo(340, -170, 130, -130); c.stroke();
  c.fillStyle = PAL.hairSh; c.fillRect(-1300, -800, 2600, 560);
  // fringe locks: sharp uneven tips swaying (travelling sine, on twos)
  for (let layer = 0; layer < 2; layer++) for (let i = 0; i < 8; i++) {
    const bx = -760 + i * 220 + layer * 105, sway = Math.sin(tq * 2.2 + i * 1.3 + layer) * 16, len = (layer ? 80 : 125) + ((i * 53) % 70), dir = (i % 2 ? 1 : -1) * 26;
    const lock = new Path2D(); lock.moveTo(bx - 90, -330); lock.quadraticCurveTo(bx - 70 + sway * 0.3, -300 + len * 0.5, bx + dir + sway, -300 + len);
    lock.quadraticCurveTo(bx + 50 + sway * 0.2, -300 + len * 0.45, bx + 95, -330); lock.closePath();
    cel(lock, { fill: layer ? PAL.hair : PAL.hairSh, sh: PAL.hairSh, hi: PAL.hairHi, line: PAL.hairLn, lw: 4, d: 12 });
  }
  // headset band across the top
  cel(limb([[-1300, -270], [0, -300], [1300, -270]], 52, 52), { fill: '#2a2670', sh: '#16134a', hi: '#6a62d0', line: '#0b0824', lw: 4, d: 8 });
  c.restore();
  // light bands sweep the held cel (source-atop equivalent: additive, soft)
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 3; i++) { const bx = mod(t * (420 + i * 130) + i * 700, W + 600) - 300; const g = c.createLinearGradient(bx - 120, 0, bx + 120, 0); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, ['rgba(255,46,147,0.22)', 'rgba(50,230,255,0.2)', 'rgba(255,198,90,0.16)'][i]); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(bx - 120, 0, 240, H); }
  c.restore();
}
