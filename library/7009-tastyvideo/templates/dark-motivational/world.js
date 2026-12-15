// world.js: the set and props, in world coordinates (1920x1080 base, floor at y = 880). All pure functions.
(() => {
const { clamp, lerp } = U, C = LOOK.C, Lk = LOOK;
const W = window.WORLD = {};

// Window on the back wall. sky: 0 = night, 1 = dawn grey-blue, 2 = sunrise (warm).
W.window = (c, x, y, w, h, { sky = 0, t = 0, moon = true, seed = 11 } = {}) => {
  const night = ['#0B1426', '#14213A'], dawn = ['#2A3550', '#59607A'], rise = ['#F2A65A', '#6C4A78'];
  const pick = (i) => sky <= 1 ? Lk.mixHex(night[i], dawn[i], sky) : Lk.mixHex(dawn[i], rise[i], sky - 1);
  c.save(); Lk.rrect(c, x, y, w, h, 14, { seed }); c.clip();
  const g = c.createLinearGradient(0, y + h, 0, y); g.addColorStop(0, pick(1)); g.addColorStop(1, pick(0)); c.fillStyle = g; c.fillRect(x, y, w, h);
  if (sky < 1.2) { const r = U.rng(seed); c.fillStyle = '#fff';
    for (let i = 0; i < 18; i++) { const sx = x + r() * w, sy = y + r() * h * 0.8, tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * (1.3 + r() * 2) + i));
      c.globalAlpha = tw * (1 - clamp(sky)) * 0.9; c.fillRect(sx, sy, 2.4, 2.4); } c.globalAlpha = 1; }
  if (moon && sky < 1) { c.globalAlpha = 1 - sky; c.fillStyle = '#E9E6DA'; c.beginPath(); c.arc(x + w * 0.7, y + h * 0.28, 22, 0, U.TAU); c.fill(); c.globalAlpha = 1; }
  if (sky > 1.2) { const k = clamp(sky - 1.2); Lk.glow(c, x + w * 0.5, y + h * 1.0, w * 0.9, '#FFD08A', k, 'screen');
    c.fillStyle = Lk.alpha('#3A2238', 0.9); c.beginPath(); c.moveTo(x, y + h); c.lineTo(x, y + h * 0.82); c.quadraticCurveTo(x + w * 0.3, y + h * 0.7, x + w * 0.55, y + h * 0.8); c.quadraticCurveTo(x + w * 0.8, y + h * 0.88, x + w, y + h * 0.76); c.lineTo(x + w, y + h); c.fill(); }
  c.restore();
  Lk.rrect(c, x, y, w, h, 14, { line: C.line, lw: 5, seed });
  Lk.line(c, [[x + w / 2, y + 6], [x + w / 2, y + h - 6]], { col: C.line, lw: 5, seed: seed + 1 });
  Lk.line(c, [[x + 6, y + h / 2], [x + w - 6, y + h / 2]], { col: C.line, lw: 5, seed: seed + 2 });
};

// Wall clock; hours as a float (21.5 = 9:30). Second hand optional.
W.clock = (c, x, y, r, hours, { sec = null, seed = 21 } = {}) => {
  Lk.ellipse(c, x, y, r, r, { fill: C.prop, line: C.line, lw: 4.5, seed, amp: 0.8 });
  c.strokeStyle = C.lineHi; c.lineCap = 'round';
  for (let i = 0; i < 12; i++) { const a = i / 12 * U.TAU; c.lineWidth = i % 3 ? 2 : 3.5; c.beginPath(); c.moveTo(x + Math.sin(a) * r * 0.78, y - Math.cos(a) * r * 0.78); c.lineTo(x + Math.sin(a) * r * 0.88, y - Math.cos(a) * r * 0.88); c.stroke(); }
  const ha = (hours % 12) / 12 * U.TAU, ma = (hours % 1) * U.TAU;
  c.strokeStyle = '#C9C5BA'; c.lineWidth = 5; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ha) * r * 0.48, y - Math.cos(ha) * r * 0.48); c.stroke();
  c.lineWidth = 3.5; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ma) * r * 0.72, y - Math.cos(ma) * r * 0.72); c.stroke();
  if (sec != null) { const sa = (sec % 60) / 60 * U.TAU; c.strokeStyle = '#B5574E'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(sa) * r * 0.8, y - Math.cos(sa) * r * 0.8); c.stroke(); }
  c.fillStyle = '#C9C5BA'; c.beginPath(); c.arc(x, y, 4.5, 0, U.TAU); c.fill();
};

// Desk: top slab + legs + a drawer on the right. Returns geometry for placing props.
W.desk = (c, x0, x1, top, { floor = 880, drawerOpen = 0, drawerRattle = 0, seam = 0, seed = 31 } = {}) => {
  const th = 26, dx0 = x1 - 270, dx1 = x1 - 30, dy0 = top + th, dy1 = top + th + 92;
  Lk.rrect(c, x0 + 26, top + th - 4, 26, floor - top - th + 4, 6, { fill: C.prop, line: C.line, lw: 4, seed: seed + 1 });
  Lk.rrect(c, x1 - 52, top + th - 4, 26, floor - top - th + 4, 6, { fill: C.prop, line: C.line, lw: 4, seed: seed + 2 });
  // drawer body
  Lk.rrect(c, dx0 - 14, dy0 - 4, dx1 - dx0 + 28, dy1 - dy0 + 18, 6, { fill: C.prop, line: C.line, lw: 4, seed: seed + 3 });
  const rx = drawerRattle ? Math.sin(drawerRattle * 90) * 3 : 0, ox = drawerOpen * 110;
  if (seam > 0) Lk.glow(c, (dx0 + dx1) / 2 + ox, dy0 + 10, 160 + 120 * seam, C.blueDeep, 0.55 * seam);
  Lk.rrect(c, dx0 + rx + ox, dy0 + 6, dx1 - dx0, dy1 - dy0, 6, { fill: C.prop2, line: C.line, lw: 4, seed: seed + 4 });
  Lk.line(c, [[(dx0 + dx1) / 2 - 26 + rx + ox, dy0 + 40], [(dx0 + dx1) / 2 + 26 + rx + ox, dy0 + 40]], { col: C.lineHi, lw: 7, seed: seed + 5 });
  if (seam > 0) { c.save(); c.globalAlpha = seam; c.strokeStyle = C.blue; c.lineWidth = 3; c.beginPath(); c.moveTo(dx0 + 8 + ox, dy0 + 5); c.lineTo(dx1 - 8 + ox, dy0 + 5); c.stroke(); c.restore(); }
  Lk.rrect(c, x0, top, x1 - x0, th, 8, { fill: C.prop3, line: C.line, lw: 4.5, seed });
  return { top, x0, x1, drawer: [dx0, dy0, dx1, dy1] };
};

// Chair seen from the side; f = which way the sitter faces.
W.chair = (c, x, seatY, f = 1, { seed = 41 } = {}) => {
  const bx = x - f * 62;
  Lk.rrect(c, Math.min(bx, bx + f * 16) - 0, seatY - 190, 18, 200, 8, { fill: C.prop2, line: C.line, lw: 4, seed });
  Lk.rrect(c, x - 70, seatY, 140, 20, 6, { fill: C.prop2, line: C.line, lw: 4, seed: seed + 1 });
  Lk.line(c, [[x - 52, seatY + 20], [x - 60, 880]], { col: C.line, lw: 7, seed: seed + 2 });
  Lk.line(c, [[x + 52, seatY + 20], [x + 60, 880]], { col: C.line, lw: 7, seed: seed + 3 });
};

// Desk lamp standing at (bx, by) facing left. on 0..1, flare 0..1 (the peak). Returns the bulb point.
W.lamp = (c, bx, by, on = 1, { flare = 0, seed = 51, t = 0 } = {}) => {
  const j = [bx + 20, by - 160], head = [bx - 70, by - 210];
  Lk.ellipse(c, bx, by - 8, 56, 12, { fill: C.prop2, line: C.line, lw: 4, seed });
  Lk.line(c, [[bx, by - 14], j, head], { col: C.line, lw: 9, seed: seed + 1 });
  Lk.line(c, [[bx, by - 14], j, head], { col: C.prop3, lw: 4, seed: seed + 1 });
  c.save(); c.translate(head[0], head[1]); c.rotate(-0.55);
  c.beginPath(); c.moveTo(-34, 20); c.lineTo(34, 20); c.lineTo(18, -26); c.lineTo(-18, -26); c.closePath();
  c.fillStyle = C.prop3; c.fill(); c.strokeStyle = C.line; c.lineWidth = 4; c.stroke();
  if (on > 0) { c.fillStyle = Lk.alpha('#FFE3A8', on); c.beginPath(); c.ellipse(0, 22, 28, 7, 0, 0, U.TAU); c.fill(); }
  c.restore();
  const bulb = [head[0] - 14, head[1] + 22];
  return { bulb, head };
};
// The lamp's light (drawn after the props and characters, screen blend): a soft cone + a pool on the desk.
W.lampLight = (c, bulb, deskY, on = 1, { flare = 0, poolX = null } = {}) => {
  if (on <= 0) return;
  const px = poolX ?? bulb[0] - 120;
  c.save(); c.globalCompositeOperation = 'screen';
  const g = c.createLinearGradient(bulb[0], bulb[1], px, deskY);
  g.addColorStop(0, Lk.alpha('#FFB547', 0.42 * on)); g.addColorStop(1, Lk.alpha('#FF9F2E', 0.08 * on));
  c.fillStyle = g; c.beginPath(); c.moveTo(bulb[0] - 18, bulb[1]); c.lineTo(bulb[0] + 22, bulb[1] + 6); c.lineTo(px + 190, deskY); c.lineTo(px - 220, deskY); c.closePath(); c.fill();
  c.restore();
  Lk.glow(c, px, deskY - 10, 300, '#FF9F2E', 0.55 * on);
  Lk.glow(c, bulb[0], bulb[1], 90, '#FFD892', 0.9 * on);
  if (flare > 0) { Lk.glow(c, bulb[0], bulb[1], 300 + 1500 * flare, '#FFB547', 0.9 * flare); }
};

// Open notebook lying on the desk (side view: a low slab with page edges), or open toward camera (k = how open).
W.notebook = (c, x, y, w = 190, { lines = 0.4, seed = 61, tilt = 0 } = {}) => {
  c.save(); c.translate(x, y); c.rotate(tilt);
  c.fillStyle = C.paper; c.strokeStyle = C.ink; c.lineWidth = 3;
  c.beginPath(); c.moveTo(-w / 2, 0); c.lineTo(-w / 2 + 10, -22); c.quadraticCurveTo(-w / 4, -30, 0, -20); c.quadraticCurveTo(w / 4, -30, w / 2 - 10, -22); c.lineTo(w / 2, 0); c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = C.paperLine; c.lineWidth = 2;
  for (let i = 0; i < 3; i++) { const yy = -15 + i * 5; if (i / 3 < lines) { c.beginPath(); c.moveTo(-w / 2 + 22, yy); c.lineTo(-10, yy - 2); c.stroke(); } if ((i + 3) / 6 < lines) { c.beginPath(); c.moveTo(12, yy - 2); c.lineTo(w / 2 - 22, yy); c.stroke(); } }
  c.restore();
};
// A stack of closed books/notebooks; cols cycle.
W.stack = (c, x, y, n, { w = 150, h = 26, seed = 71 } = {}) => {
  const cols = ['#3E4A5E', '#5B4A3E', '#3E5A4C', '#59405A', '#4B5160'];
  for (let i = 0; i < n; i++) { const r = U.hash(seed, i), ww = w * (0.85 + 0.2 * r), xx = x + (U.hash(seed + 1, i) - 0.5) * 16;
    Lk.rrect(c, xx - ww / 2, y - (i + 1) * h, ww, h - 2, 5, { fill: cols[i % cols.length], line: C.ink, lw: 3, seed: seed + i });
    c.fillStyle = C.paper; c.fillRect(xx + ww / 2 - 12, y - (i + 1) * h + 5, 6, h - 12); }
};

// Phone. mode 'flat' (lying on the desk, side view), 'held' (back toward us, screen toward the holder),
// 'face' (screen toward us). glow 0..1. ang in radians.
W.phone = (c, x, y, { mode = 'flat', glow = 0, ang = 0, s = 1, f = 1, seed = 81 } = {}) => {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s);
  if (mode === 'flat') {
    if (glow) Lk.glow(c, 0, 4, 110, C.blueDeep, 0.8 * glow);
    Lk.rrect(c, -40, -9, 80, 12, 5, { fill: '#15161B', line: C.lineHi, lw: 3, seed });
    if (glow) { c.fillStyle = Lk.alpha('#8FDcFF', glow); c.fillRect(-36, 2, 72, 2.5); }
  } else if (mode === 'held') {
    Lk.rrect(c, -9, -44, 18, 88, 6, { fill: '#1A1B21', line: C.lineHi, lw: 3, seed });
    if (glow) { c.fillStyle = Lk.alpha('#9FE4FF', 0.9 * glow); c.fillRect(f > 0 ? -12 : 9, -40, 3, 80); }
  }
  c.restore();
};
// Phone screen seen face-on (for inserts and the mirror). on = brightness, ui = draw a feed.
W.phoneFace = (c, x, y, w, h, { on = 1, seed = 82, t = 0, scroll = 0 } = {}) => {
  Lk.rrect(c, x - 10, y - 10, w + 20, h + 20, 46, { fill: '#121318', line: C.lineHi, lw: 5, seed });
  c.save(); c.beginPath(); c.roundRect(x, y, w, h, 36); c.clip();
  c.fillStyle = Lk.mixHex('#050608', '#0E2740', on); c.fillRect(x, y, w, h);
  if (on > 0.05) { const r = U.rng(seed);
    for (let i = -1; i < 8; i++) { const yy = y + 40 + i * 150 - (scroll % 150), hh = 120 + (r() * 0) ;
      c.globalAlpha = on * 0.9; c.fillStyle = Lk.mixHex('#173B5C', '#24557F', U.hash(seed, i + Math.floor(scroll / 150)));
      c.beginPath(); c.roundRect(x + 24, yy, w - 48, hh, 18); c.fill(); }
    c.globalAlpha = 1; }
  c.restore();
};

// Kitchen timer (amber dome). left = fraction of 25 min left.
W.timer = (c, x, y, r = 38, { left = 1, seed = 91, on = 1 } = {}) => {
  Lk.ellipse(c, x, y - r * 0.55, r, r * 0.85, { fill: Lk.mixHex(C.prop3, C.amber, 0.8 * on), line: C.ink, lw: 3.5, seed, amp: 0.6 });
  c.fillStyle = Lk.alpha('#3A2A12', 0.85); c.fillRect(x - r * 0.95, y - r * 0.12, r * 1.9, r * 0.2);
  const a = -Math.PI / 2 + (1 - left) * U.TAU * 0.98;
  c.strokeStyle = '#2A1E0E'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y - r * 0.55); c.lineTo(x + Math.cos(a) * r * 0.55, y - r * 0.55 + Math.sin(a) * r * 0.55); c.stroke();
  Lk.rrect(c, x - r * 0.25, y - r * 1.5, r * 0.5, r * 0.18, 3, { fill: C.prop3, line: C.ink, lw: 3, seed: seed + 1 });
};

// Bed (side view), for 3 AM.
W.bed = (c, x0, x1, top, { seed = 101 } = {}) => {
  Lk.rrect(c, x0, top - 150, 24, 880 - top + 150, 10, { fill: C.prop2, line: C.line, lw: 4, seed });
  Lk.rrect(c, x0 + 10, top, x1 - x0 - 10, 60, 12, { fill: C.prop2, line: C.line, lw: 4, seed: seed + 1 });
  Lk.rrect(c, x1 - 24, top - 60, 24, 880 - top + 60, 10, { fill: C.prop2, line: C.line, lw: 4, seed: seed + 2 });
  Lk.line(c, [[x0 + 40, top + 60], [x0 + 40, 880]], { col: C.line, lw: 7, seed: seed + 3 });
  Lk.line(c, [[x1 - 40, top + 60], [x1 - 40, 880]], { col: C.line, lw: 7, seed: seed + 4 });
};
W.blanket = (c, x0, x1, top, { seed = 111, lift = 0 } = {}) => {
  Lk.shape(c, [[x0, top + 4], [x0 + 60, top - 40 - lift], [(x0 + x1) / 2, top - 52 - lift], [x1 - 40, top - 36], [x1, top + 4], [x1, top + 30], [x0, top + 30]], { fill: '#2B3550', line: C.ink, lw: 4, seed });
};

// A sheet of paper / letter held up toward the camera.
W.letter = (c, x, y, w, h, { text = '', ang = 0, seed = 121, a = 1 } = {}) => {
  c.save(); c.translate(x, y); c.rotate(ang); c.globalAlpha = a;
  Lk.rrect(c, -w / 2, -h / 2, w, h, 6, { fill: '#F1ECDD', line: C.ink, lw: 3.5, seed });
  c.strokeStyle = '#B9B2A0'; c.lineWidth = 2.5; for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(-w * 0.35, h * 0.12 + i * h * 0.12); c.lineTo(w * 0.35 - i * 10, h * 0.12 + i * h * 0.12); c.stroke(); }
  if (text) { c.font = `700 ${Math.round(h * 0.17)}px Kalam`; c.fillStyle = '#2F7D4F'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, 0, -h * 0.17); }
  c.restore();
};

// Phone box ("phone jail") standing on the desk: bottom centre (x, y). lid 0..1 = open angle, rattle = time (jiggle when > 0),
// glow 0..1 red light from inside, book = a heavy book lying on the lid (0..1 drop progress handled by the caller).
W.box = (c, x, y, { lid = 0, rattle = 0, glow = 0, seed = 131, w = 100, h = 58, latch = 0 } = {}) => {
  const jx = rattle ? Math.sin(rattle * 70) * 2.5 : 0, jy = rattle ? -Math.abs(Math.sin(rattle * 55)) * 2.5 : 0;
  c.save(); c.translate(x + jx, y + jy);
  if (glow > 0) Lk.glow(c, 0, -h, 120 + 160 * glow, C.redDeep, 0.6 * glow);
  Lk.rrect(c, -w / 2, -h, w, h, 6, { fill: '#3A2E26', line: C.ink, lw: 3.5, seed });
  c.strokeStyle = '#2A211B'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(-w / 2 + 8, -h * 0.5); c.lineTo(w / 2 - 8, -h * 0.5); c.stroke();
  // lid hinged at the back (right) edge
  const a = lid * 1.55;   // opens up and back around the hinge
  if (glow > 0 && lid > 0.05) { c.save(); c.globalAlpha = Math.min(1, glow * 1.4); c.fillStyle = C.red; c.fillRect(-w / 2 + 6, -h - 3, w - 12, 4); c.restore(); }
  else if (glow > 0) { c.save(); c.globalAlpha = glow; c.fillStyle = C.red; c.fillRect(-w / 2 + 6, -h - 1.5, w - 12, 2.5); c.restore(); }
  if (latch > 0) { c.save(); c.translate(0, -h + 4); c.rotate((1 - latch) * -1.2); c.fillStyle = '#C9A24A'; c.strokeStyle = C.ink; c.lineWidth = 2.5;
    c.beginPath(); c.roundRect(-9, -6, 18, 22, 4); c.fill(); c.stroke(); c.restore(); }
  c.save(); c.translate(w / 2, -h); c.rotate(a);
  Lk.rrect(c, -w - 4, -12, w + 8, 14, 5, { fill: '#4A3A30', line: C.ink, lw: 3.5, seed: seed + 1 });
  c.restore();
  c.restore();
  return { top: [x, y - h - 12] };
};
// Pen held in a hand at p, pointing down-right by ang.
W.pen = (c, p, ang = 0.6) => {
  c.save(); c.translate(p[0], p[1]); c.rotate(ang);
  c.strokeStyle = C.ink; c.lineCap = 'round'; c.lineWidth = 9; c.beginPath(); c.moveTo(-22, 0); c.lineTo(24, 0); c.stroke();
  c.strokeStyle = '#D9A441'; c.lineWidth = 5; c.beginPath(); c.moveTo(-20, 0); c.lineTo(18, 0); c.stroke();
  c.strokeStyle = '#222'; c.lineWidth = 3; c.beginPath(); c.moveTo(18, 0); c.lineTo(25, 0); c.stroke();
  c.restore();
};
// Door on the back wall (left edge x, floor at 880). open 0..1 (swings away). light = warm light through the gap.
W.door = (c, x, { w = 190, h = 420, seed = 141, light = 0 } = {}) => {
  const top = 880 - h;
  Lk.rrect(c, x - 10, top - 10, w + 20, h + 10, 6, { fill: C.prop, line: C.line, lw: 4, seed });
  Lk.rrect(c, x, top, w, h, 4, { fill: C.prop2, line: C.line, lw: 4, seed: seed + 1 });
  Lk.ellipse(c, x + w - 26, top + h * 0.52, 8, 8, { fill: C.lineHi, line: C.ink, lw: 2, seed: seed + 2 });
  if (light > 0) { c.save(); c.globalAlpha = light; c.fillStyle = '#FFC56E'; c.fillRect(x, 875, w, 5); c.restore(); Lk.glow(c, x + w / 2, 880, 240, '#FFB547', 0.5 * light); }
};
// Envelope lying flat (side view) or held up (open = letter visible).
W.envelope = (c, x, y, { ang = 0, s = 1, seed = 151 } = {}) => {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s);
  Lk.rrect(c, -46, -30, 92, 60, 4, { fill: '#E9E1CB', line: C.ink, lw: 3, seed });
  c.strokeStyle = '#B8AE95'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(-44, -28); c.lineTo(0, 4); c.lineTo(44, -28); c.stroke();
  c.fillStyle = '#C2453A'; c.beginPath(); c.arc(0, 4, 7, 0, U.TAU); c.fill();
  c.restore();
};
// Bus interior strip for the montage: window band with passing city lights (scroll = px), seat back.
W.bus = (c, scroll, t, { seed = 161 } = {}) => {
  c.fillStyle = '#121218'; c.fillRect(-400, 0, 2800, 1080);
  c.save(); Lk.rrect(c, 120, 230, 1680, 330, 30, { seed }); c.clip();
  const g = c.createLinearGradient(0, 230, 0, 560); g.addColorStop(0, '#0B1222'); g.addColorStop(1, '#1A2236'); c.fillStyle = g; c.fillRect(120, 230, 1680, 330);
  const r = U.rng(seed);
  const blds = []; for (let i = 0; i < 14; i++) blds.push([r() * 3000, 140 + r() * 180, 120 + r() * 160]);
  for (const [bx, bh, bw] of blds) { const xx = 120 + (((bx - scroll * 0.5) % 3000) + 3000) % 3000 - 300;
    c.fillStyle = '#0E1420'; c.fillRect(xx, 560 - bh, bw, bh);
    for (let k = 0; k < 6; k++) { c.fillStyle = (U.hash(bx | 0, k) > 0.5) ? 'rgba(255,200,120,.55)' : 'rgba(255,200,120,.12)'; c.fillRect(xx + 14 + (k % 3) * (bw / 3.4), 560 - bh + 20 + Math.floor(k / 3) * 40, 14, 18); } }
  for (let i = 0; i < 6; i++) { const lx = 120 + (((i * 520 - scroll * 1.6) % 3120) + 3120) % 3120 - 300; Lk.glow(c, lx, 330, 70, '#FFC46B', 0.7); }
  c.restore();
  Lk.rrect(c, 120, 230, 1680, 330, 30, { line: C.line, lw: 6, seed });
  Lk.line(c, [[-400, 880], [2400, 880]], { col: C.floorLine, lw: 3 });
  // pole
  Lk.line(c, [[1500, 96], [1500, 880]], { col: '#6B6E78', lw: 12, seed: seed + 2 });
};
W.busSeat = (c, x, seatY, { seed = 171 } = {}) => {
  Lk.rrect(c, x - 110, seatY - 230, 34, 250, 12, { fill: '#5A2E34', line: C.ink, lw: 4, seed });
  Lk.rrect(c, x - 110, seatY, 200, 34, 10, { fill: '#5A2E34', line: C.ink, lw: 4, seed: seed + 1 });
  Lk.line(c, [[x - 10, seatY + 34], [x - 10, 880]], { col: C.line, lw: 8, seed: seed + 2 });
};
// Dinner table (side view) with a plate.
W.table = (c, x0, x1, top, { seed = 181 } = {}) => {
  Lk.rrect(c, x0 + 30, top + 20, 22, 880 - top - 20, 6, { fill: C.prop, line: C.line, lw: 4, seed });
  Lk.rrect(c, x1 - 52, top + 20, 22, 880 - top - 20, 6, { fill: C.prop, line: C.line, lw: 4, seed: seed + 1 });
  Lk.rrect(c, x0, top, x1 - x0, 24, 8, { fill: '#3A3036', line: C.line, lw: 4.5, seed: seed + 2 });
};
W.plate = (c, x, y, { seed = 191, food = 1 } = {}) => {
  if (food > 0) Lk.ellipse(c, x, y - 12, 48, 16 * food, { fill: '#C98A4B', line: C.ink, lw: 3, seed: seed + 1 });
  Lk.rrect(c, x - 70, y - 8, 140, 10, 5, { fill: '#D9D4C7', line: C.ink, lw: 3, seed });
};
W.spoon = (c, p, ang, { full = 1 } = {}) => {
  c.save(); c.translate(p[0], p[1]); c.rotate(ang);
  c.strokeStyle = C.ink; c.lineWidth = 8; c.lineCap = 'round'; c.beginPath(); c.moveTo(-14, 0); c.lineTo(34, 0); c.stroke();
  c.strokeStyle = '#B9BCC4'; c.lineWidth = 4; c.beginPath(); c.moveTo(-12, 0); c.lineTo(32, 0); c.stroke();
  c.fillStyle = '#B9BCC4'; c.strokeStyle = C.ink; c.lineWidth = 3; c.beginPath(); c.ellipse(44, 0, 13, 8, 0, 0, U.TAU); c.fill(); c.stroke();
  if (full > 0) { c.fillStyle = '#C98A4B'; c.beginPath(); c.ellipse(44, -3, 9 * full, 5 * full, 0, 0, U.TAU); c.fill(); }
  c.restore();
};
// Dust specks + a cobweb (for the neglected desk).
W.dust = (c, x0, x1, y, n = 26, seed = 201) => { const r = U.rng(seed); c.fillStyle = 'rgba(160,155,140,.55)'; for (let i = 0; i < n; i++) c.fillRect(x0 + r() * (x1 - x0), y - 22 + r() * 18, 2.5, 2.5); };
W.cobweb = (c, x, y, r = 60) => {
  c.save(); c.strokeStyle = 'rgba(200,200,205,.45)'; c.lineWidth = 1.6;
  for (let i = 0; i <= 4; i++) { const a = Math.PI / 2 + i / 4 * Math.PI / 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * r * -1, y + Math.sin(a) * r); c.stroke(); }
  for (let k = 1; k <= 3; k++) { c.beginPath(); for (let i = 0; i <= 4; i++) { const a = Math.PI / 2 + i / 4 * Math.PI / 2, rr = r * k / 3.4; const px = x - Math.cos(a) * rr, py = y + Math.sin(a) * rr; i ? c.lineTo(px, py) : c.moveTo(px, py); } c.stroke(); }
  c.restore();
};
// A heavy book lying flat.
W.book = (c, x, y, { w = 130, h = 34, ang = 0, seed = 211, col = '#6A3B3B' } = {}) => {
  c.save(); c.translate(x, y); c.rotate(ang);
  Lk.rrect(c, -w / 2, -h, w, h, 6, { fill: col, line: C.ink, lw: 3.5, seed });
  c.fillStyle = C.paper; c.fillRect(w / 2 - 14, -h + 6, 7, h - 12);
  c.restore();
};
})();
