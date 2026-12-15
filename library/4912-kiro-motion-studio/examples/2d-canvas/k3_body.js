// ===================== Kimi K3.1 Pro — KIRO news flash =====================
const END_T = 61.6;
function termPanel(x, X, Y, w, h, lines, lt, title, step) {
  x.save(); x.fillStyle = 'rgba(21,21,126,0.35)'; rr(x, X, Y, w, h, 14); x.fill(); x.strokeStyle = LAV; x.lineWidth = 1.5; x.stroke();
  for (let i = 0; i < 3; i++) { x.fillStyle = i ? LAV : BLUE; x.beginPath(); x.arc(X + 24 + i * 20, Y + 22, 5, 0, 7); x.fill(); }
  label(x, title, X + w / 2, Y + 27, 1, LAV, 13, 'center');
  const n = clamp(Math.floor(lt / step) + 1, 1, lines.length);
  for (let i = 0; i < n; i++) {
    const y = Y + 78 + i * 38, ok = lines[i].startsWith('[ OK ]');
    if (ok) { x.fillStyle = BLUE; x.fillRect(X + 18, y - 25, w - 36, 34); }
    x.font = MONO(17); x.fillStyle = ok || i === 0 ? WHITE : LAV; x.fillText(i === n - 1 && !ok ? typed(lines[i], clamp((lt - i * step) / 0.12)) : lines[i], X + 28, y);
  }
  x.restore();
}
function chip(x, X, Y, txt, u, fg, bgc, filled, size = 28) {
  if (u <= 0) return 0; x.save(); x.font = ZH(700, size); const w = x.measureText(txt).width + size * 1.4, h = size * 2;
  x.translate(X + w / 2, Y + h / 2); x.scale(u, u); x.translate(-X - w / 2, -Y - h / 2);
  rr(x, X, Y, w, h, h / 2); if (filled) { x.fillStyle = fg; x.fill(); } else { x.strokeStyle = fg; x.lineWidth = 2; x.stroke(); }
  x.fillStyle = filled ? bgc : fg; x.textAlign = 'center'; x.fillText(txt, X + w / 2, Y + h * 0.66); x.restore(); return w;
}
function source(x, txt, fg) { label(x, txt, W / 2, H - 52, 1, fg, 12, 'center'); }
function bigNum(x, str, px, py, size, col, align = 'left', scale = 1) { return word(x, str, px, py, U(900, size), size, { align, col, scale }); }
const cnt = (v, u, d = 1) => (v * oE(clamp(u))).toFixed(d);

// ---------- intro ----------
function kIntro(x, t) {
  bg(x, INK);
  const pg = oC(pr(t, 0, 1.6));
  x.save(); x.strokeStyle = LAV; x.globalAlpha = 0.1; x.lineWidth = 1;
  for (let i = 1; i <= 8; i++) { x.beginPath(); x.arc(W / 2, H / 2, i * 75 * pg, 0, 7); x.stroke(); }
  x.restore(); ticks(x, W / 2, H / 2, 470, 180, 6, -t * 0.1, LAV, 0.35 * pg);
  const a = aud(t), lw = oE(pr(t, 0, 0.5)) * W;
  x.save(); x.beginPath(); x.rect(W / 2 - lw / 2, 0, lw, H); x.clip(); x.strokeStyle = WHITE; x.globalAlpha = 0.45; x.lineWidth = 1.2; x.beginPath();
  for (let i = 0; i < 160; i++) { const px = i / 159 * W, py = H / 2 + 190 + a.wave[i] * 30 * Math.sin(i / 159 * Math.PI); i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.restore();
  chip(x, W / 2 - 110, H / 2 - 220, '抖音热搜 · HOT', oB(pr(t, 0.05, 0.35)), WHITE, BLUE, true, 26);
  label(x, 'BREAKING  ·  2026.10.24  01:15', W / 2, H / 2 - 60, pr(t, 0.1, 0.8), LAV, 30, 'center', 2);
  word(x, '月之暗面 凌晨发布', W / 2, H / 2 + 60, ZH(900, 110), 110, { col: WHITE, reveal: i => oE(pr(t, B(1) + i * 0.06, B(1) + 0.3 + i * 0.06)) });
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2 + 60, r: 480 }, dark: true };
}
// ---------- chorus 1 ----------
function kImpact(x, t) {
  const lt = t - B(4);
  bg(x, INK); rays(x, lt, 0.4);
  x.save(); x.strokeStyle = WHITE; x.lineWidth = 2; x.globalAlpha = 0.3;
  for (let i = 0; i < 90; i++) { const a = hash(i * 3.3) * 6.283, r1 = ((hash(i) * 1400 + lt * 2800) % 1400) + 90; x.beginPath(); x.moveTo(W / 2 + Math.cos(a) * r1, H / 2 + Math.sin(a) * r1); x.lineTo(W / 2 + Math.cos(a) * (r1 + 140), H / 2 + Math.sin(a) * (r1 + 140)); x.stroke(); }
  x.restore();
  for (let k = 4; k < 8; k++) { const u = pr(t, B(k), B(k) + 0.6); if (u > 0 && u < 1) { x.strokeStyle = k % 2 ? LAV : WHITE; x.globalAlpha = 1 - u; x.lineWidth = 2 + 10 * (1 - u); x.beginPath(); x.arc(W / 2, H / 2, 80 + oE(u) * 1300, 0, 7); x.stroke(); x.globalAlpha = 1; } }
  for (const s of SHARDS) { const l = t - B(s.k === 16 ? 4 : 6); if (l < 0) continue; const d = s.sp * l * (1 - 0.3 * l) + 60; x.save(); x.globalAlpha = clamp(1 - l * 0.9); x.translate(W / 2 + Math.cos(s.a) * d, H / 2 + Math.sin(s.a) * d); x.rotate(s.rs * l + s.a); x.fillStyle = s.c; x.beginPath(); x.moveTo(0, -s.sz); x.lineTo(s.sz * 0.3, s.sz * 0.6); x.lineTo(-s.sz * 0.25, s.sz * 0.2); x.closePath(); x.fill(); x.restore(); }
  const sc = 1 + 0.2 * beatPulse(t, 10);
  word(x, 'Kimi', W / 2, H / 2 - 230, U(200, 90), 90, { col: LAV, track: 30, reveal: i => oE(pr(t, B(4) + i * 0.05, B(4) + 0.3 + i * 0.05)) });
  extrude(x, 'K3.1 Pro', W / 2, H / 2 - 30, U(900, 250), 250, 20, Math.PI * 0.28 + Math.sin(lt * 2.2) * 0.6, WHITE, DEEP, 8, sc);
  const lu = oB(pr(t, B(6), B(6) + 0.3));
  if (lu > 0) { x.save(); x.translate(W / 2, H / 2 + 200); x.scale(lu, lu); x.fillStyle = BLUE; x.fillRect(-170, -78, 340, 156); x.font = ZH(900, 120); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('来了', 0, 44); x.restore(); }
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2 - 30, r: 760 }, dark: true };
}
function kTitle(x, t) {
  const lt = t - B(8);
  bg(x, BLUE);
  x.save(); x.translate(W / 2, H / 2); x.rotate(-0.08); x.scale(1.15, 1.15); x.translate(-W / 2, -H / 2);
  x.font = U(900, 130); const unit = x.measureText('K3.1 PRO   ').width;
  for (let j = 0; j < 8; j++) { const y = H / 2 + (j - 3.5) * 150, dir = j % 2 ? 1 : -1; let px = ((((dir * (lt * 380 + stepE(t, B(8)) * 220)) + j * 137) % unit) + unit) % unit - unit * 2; x.strokeStyle = WHITE; x.globalAlpha = 0.18; x.lineWidth = 2; for (; px < W + unit; px += unit) x.strokeText('K3.1 PRO', px, y + 46); }
  x.restore(); x.globalAlpha = 1;
  x.fillStyle = INK; x.fillRect(0, H / 2 - 250, W, 500);
  word(x, 'Kimi K3.1 Pro', 120, H / 2 - 120, U(900, 120), 120, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.025, 0.25 + i * 0.025)) });
  label(x, 'MOONSHOT AI  ::  K3.1 SERIES · NO.01  ::  首个 Pro', 124, H / 2 - 30, pr(lt, 0.1, 0.5), LAV, 16);
  const tags = ['3T 级参数', '1M 上下文', '开源权重', '速度版 2–3×'];
  let px = 120; tags.forEach((tg, i) => { const w = chip(x, px, H / 2 + 40, tg, oB(pr(t, B(8 + i), B(8 + i) + 0.3)), i === Math.min(3, Math.floor((t - B(8)) / BP)) ? WHITE : LAV, INK, i === Math.min(3, Math.floor((t - B(8)) / BP)), 34); px += (w || 260) + 24; });
  mark(x, W - 230, H / 2 - 90, 110, t, WHITE, 1, { disc: INK });
  label(x, 'KIRO · 热点速递', W - 230, H / 2 + 80, 1, LAV, 15, 'center');
  return { fg: WHITE, tgt: { x: W - 230, y: H / 2 - 90, r: 140 }, dark: true };
}
function kParams(x, t) {
  bg(x, INK);
  const lt = t - B(12), m = ioC(pr(t, B(13), B(16) - 0.1)), pulse = beatPulse(t, 6), sc = 330 * (1 + 0.1 * pulse), cxp = W * 0.66;
  const scanY = Math.sin(lt * 2.6) * 0.9, tilt = 0.35 + m * 0.6, scr = [];
  for (let i = 0; i < NP; i++) {
    let p = [lerp(SPH[i][0], TOR[i][0], m), lerp(SPH[i][1], TOR[i][1], m), lerp(SPH[i][2], TOR[i][2], m)];
    const inBand = Math.abs(p[1] - scanY) < 0.06; p = rotX(rotY(p, lt * 0.8), tilt);
    const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100, cxp, H / 2), dpt = clamp((1 - p[2]) / 2);
    x.fillStyle = inBand || dpt > 0.5 ? WHITE : LAV; x.globalAlpha = inBand ? 1 : 0.3 + 0.6 * dpt; const s = inBand ? 5 : 1.2 + 2.4 * dpt; x.fillRect(q[0] - s / 2, q[1] - s / 2, s, s);
    if (i % 9 === 0 && dpt > 0.55) scr.push(q);
  }
  x.globalAlpha = 1; plexus(x, scr, 95, LAV, 0.5);
  label(x, '01 / SCALE', 120, H * 0.26, 1, LAV, 18);
  const u = pr(t, B(12), B(13) + 0.2);
  bigNum(x, `${cnt(3, u)}T`, 110, H * 0.45, 300, WHITE, 'left', 1 + 0.06 * pulse);
  zlabel(x, '3T 级参数 · 开源最大', 120, H * 0.65, pr(t, B(13), B(13) + 0.4), WHITE, 56, 900);
  label(x, 'MoE  ::  总参 2.8T  /  激活 104B', 122, H * 0.65 + 60, pr(t, B(14), B(14) + 0.4), LAV, 18);
  zlabel(x, '* 官方口径 3T-class；参数拆分据 aisidaily', 122, H * 0.65 + 100, pr(t, B(14), B(14) + 0.4), LAV, 16, 500);
  return { fg: WHITE, tgt: { x: cxp, y: H / 2, r: 300 }, dark: true };
}
function kContext(x, t) {
  bg(x, INK);
  const lt = t - B(16);
  const rg = x.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 700); rg.addColorStop(0, 'rgba(38,38,230,0.55)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  const travel = lt * 1500 + stepE(t, B(16)) * 320, N = 13, sp = 280, f = 800, R = 560;
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.35); x.translate(-W / 2, -H / 2);
  x.strokeStyle = WHITE; x.lineWidth = 1.5;
  for (const s of STARS) { const z = ((s[2] - travel * 2.2) % 4000 + 4000) % 4000 + 30; const p1 = proj([s[0] * 0.6, s[1] * 0.6, z], f), p2 = proj([s[0] * 0.6, s[1] * 0.6, z + 220], f); x.globalAlpha = clamp(1 - z / 4000) * 0.8; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  const rings = []; for (let i = 0; i < N; i++) rings.push({ i, z: (((i * sp - travel) % (N * sp)) + N * sp) % (N * sp) + 80 }); rings.sort((a, b) => b.z - a.z);
  for (const { i, z } of rings) { const r = f * R / z; if (r > 1500) continue; const a = clamp((N * sp - z) / (N * sp * 0.6)) * clamp((1500 - r) / 400), col = i % 2 ? WHITE : LAV; x.strokeStyle = col; x.globalAlpha = a; x.lineWidth = Math.max(1, f * 4 / z); x.beginPath(); x.arc(W / 2, H / 2, r, 0, 7); x.stroke(); if (f * 38 / z > 5) ctext(x, '1,000,000 TOKENS • ', W / 2, H / 2, r * 0.9, (i % 2 ? 1 : -1) * lt * 0.9 + i * 0.4, f * 38 / z, col, a); }
  x.globalAlpha = 1; x.restore();
  x.fillStyle = INK; x.beginPath(); x.arc(W / 2, H / 2, 270, 0, 7); x.fill();
  ticks(x, W / 2, H / 2, 275, 100, 8, lt, WHITE, 0.8); dashedRing(x, W / 2, H / 2, 320, -lt * 1.5, LAV, 0.7, 2, 24);
  const n = Math.floor(1000000 * oE(pr(t, B(16), B(18))));
  word(x, n.toLocaleString('en-US'), W / 2, H / 2 - 40, U(900, 66), 66, { col: WHITE });
  word(x, '1M 上下文', W / 2, H / 2 + 70, ZH(900, 80), 80, { col: WHITE, scale: 1 + 0.1 * beatPulse(t, 9) });
  label(x, 'CONTEXT WINDOW  ::  一次读完整个代码库 / 整摞财报', W / 2, H / 2 + 380, pr(t, B(17), B(17) + 0.5), LAV, 18, 'center');
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2, r: 330 }, dark: true };
}
function padlock(x, cxp, cyp, s, open, col) {
  x.save(); x.strokeStyle = col; x.fillStyle = col; x.lineWidth = s * 0.14;
  x.save(); x.translate(cxp + s * 0.35, cyp - s * 0.55 - open * s * 0.45); x.rotate(-open * 0.5); x.beginPath(); x.arc(-s * 0.35, 0, s * 0.35, Math.PI, 0); x.lineTo(0, s * 0.25); x.moveTo(-s * 0.7, 0); x.lineTo(-s * 0.7, s * 0.2 + open * s * 0.1); x.stroke(); x.restore();
  rr(x, cxp - s * 0.6, cyp - s * 0.45, s * 1.2, s * 0.95, s * 0.12); x.fill();
  x.fillStyle = INK; x.beginPath(); x.arc(cxp, cyp, s * 0.12, 0, 7); x.fill(); x.fillRect(cxp - s * 0.04, cyp, s * 0.08, s * 0.25); x.restore();
}
function kOpen(x, t) {
  const lt = t - B(20); bg(x, INK); x.save(); x.translate(0, 80); floorGrid(x, lt, false); x.restore();
  const op = oB(pr(t, B(22), B(22) + 0.35));
  for (let i = 0; i < 70 && t > B(22); i++) { const l = t - B(22), a = hash(i) * 6.283, d = (300 + hash(i + 9) * 900) * oC(clamp(l * 1.2)); x.fillStyle = i % 2 ? WHITE : LAV; x.globalAlpha = clamp(1 - l); x.fillRect(W * 0.3 + Math.cos(a) * d, H * 0.45 + Math.sin(a) * d, 6, 6); }
  x.globalAlpha = 1;
  ticks(x, W * 0.3, H * 0.45, 230, 90, 6, lt, LAV, 0.6);
  padlock(x, W * 0.3, H * 0.47, 210, op, op > 0.5 ? WHITE : LAV);
  word(x, '开源权重', W * 0.52, H * 0.38, ZH(900, 150), 150, { align: 'left', col: WHITE, reveal: i => oE(pr(t, B(20) + i * 0.05, B(20) + 0.3 + i * 0.05)) });
  word(x, 'OPEN WEIGHTS', W * 0.52, H * 0.38 + 120, U(900, 56), 56, { align: 'left', col: LAV, track: 4 });
  zlabel(x, '11 月 4 日前开放完整权重', W * 0.52, H * 0.38 + 220, pr(t, B(22), B(22) + 0.5), WHITE, 44, 700);
  label(x, `STATUS  ::  ${op > 0.5 ? 'UNLOCKED' : 'LOCKED'}  ::  T-11 DAYS`, W * 0.52 + 2, H * 0.38 + 270, 1, LAV, 16);
  return { fg: WHITE, tgt: { x: W * 0.3, y: H * 0.45, r: 260 }, dark: true };
}
const CUTS1 = [['3T', INK], ['1M', BLUE], ['OPEN', PAPER], ['PRO', INK], ['K3.1', BLUE], ['编程', INK], ['3D', PAPER], ['金融', BLUE]];
function cutWord(x, t, list, t0, step) {
  const i = clamp(Math.floor((t - t0) / step), 0, list.length - 1), [w, c] = list[i], lt = t - t0 - i * step, fg = c === PAPER ? BLUE : WHITE;
  bg(x, c); grid(x, 80, fg, 0.1, lt * 300);
  ticks(x, W / 2, H / 2, 440, 144, 8, lt * (i % 2 ? 2 : -2), fg, 0.6); dashedRing(x, W / 2, H / 2, 500, -lt * 3, fg, 0.4, 2, 30);
  const isZ = /[一-龥]/.test(w), sz = isZ ? 360 : w.length > 3 ? 300 : 420;
  word(x, w, W / 2, H / 2, isZ ? ZH(900, sz) : U(900, sz), sz, { col: fg, stroke: true, lw: 2, scale: 1.15 });
  word(x, w, W / 2, H / 2, isZ ? ZH(900, sz) : U(900, sz), sz, { col: fg, scale: lerp(1.15, 1, oE(lt / step)) });
  label(x, `${String(i + 1).padStart(2, '0')} / ${String(list.length).padStart(2, '0')}`, 110, 140, 1, fg, 18);
  return { fg, tgt: { x: W / 2, y: H / 2, r: 420 }, dark: c !== PAPER };
}
const kRecap1 = (x, t) => cutWord(x, t, CUTS1, B(24), BP / 2);

// ---------- verse 1: abilities ----------
const ABIL = [['编程', 'CODE'], ['3D 创作', '3D'], ['金融研究', 'FINANCE'], ['长程 Agent', 'AGENT']];
function kWhere(x, t) {
  const lt = t - B(28), ox = W * 0.7, oy = H * 0.52;
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 20);
  const rings = [180, 250, 320, 390];
  rings.forEach((r, i) => dashedRing(x, ox, oy, r * oE(pr(lt, i * 0.1, i * 0.1 + 0.6)), lt * 0.2 * (i % 2 ? 1 : -1), BLUE, 0.45, 1.2, 30 + i * 6, 0.5));
  ticks(x, ox, oy, 430, 120, 5, lt * 0.1, BLUE, 0.4);
  rosette(x, ox, oy, 10, 3, 6, 150, lt * 0.3, ioC(pr(lt, 0, 2)), BLUE, 1, 0.5);
  x.fillStyle = BLUE; x.beginPath(); x.arc(ox, oy, 92, 0, 7); x.fill(); word(x, 'K3.1', ox, oy - 12, U(900, 46), 46, { col: WHITE }); label(x, 'PRO', ox, oy + 40, 1, WHITE, 16, 'center');
  ABIL.forEach(([z, e], i) => {
    const a = i * Math.PI / 2 - 0.7 + lt * 0.2 * (i % 2 ? 1 : -1), r = rings[i], nx = ox + Math.cos(a) * r, ny = oy + Math.sin(a) * r, tb = B(30 + i);
    const lu = oE(pr(t, tb, tb + 0.3)); if (lu <= 0) return;
    x.save(); x.strokeStyle = BLUE; x.lineWidth = 2; x.beginPath(); x.moveTo(ox + Math.cos(a) * 95, oy + Math.sin(a) * 95); x.lineTo(ox + Math.cos(a) * lerp(95, r, lu), oy + Math.sin(a) * lerp(95, r, lu)); x.stroke(); x.restore();
    chip(x, nx - 20, ny - 30, z, oB(pr(t, tb + 0.1, tb + 0.4)), BLUE, PAPER, true, 26);
    label(x, e, nx, ny + 46, pr(t, tb + 0.2, tb + 0.5), BLUE, 13);
  });
  word(x, '强在哪？', 110, H * 0.38, ZH(900, 150), 150, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(28) + 0.05 + i * 0.08, B(28) + 0.35 + i * 0.08)) });
  word(x, "WHAT'S NEW", 112, H * 0.38 + 125, U(900, 60), 60, { align: 'left', col: BLUE, track: 4 });
  zlabel(x, '基于 K3 后训练：算力大幅加码', 112, H * 0.38 + 210, pr(t, B(29), B(29) + 0.6), BLUE, 32, 500);
  zlabel(x, '大规模强化学习 → 长程任务全面提升', 112, H * 0.38 + 260, pr(t, B(30), B(30) + 0.6), BLUE, 32, 500);
  return { fg: BLUE, tgt: { x: ox, y: oy, r: 200 } };
}
const WALK_CODE = ['$ kimi code  /model kimi-k3.1-pro', '> task: humanoid walking sim', '> before: falls within seconds', '> fix: 36 moment-arm errors', '> tune gait + RL loop ...', '[ OK ]  walks 11.2 s'];
function walker(x, cxp, gy, s, ph, col) {
  const hip = [cxp, gy - s * 1.0 + Math.abs(Math.sin(ph)) * s * 0.05], sh = [cxp, gy - s * 1.75], head = [cxp, gy - s * 2.05];
  x.save(); x.strokeStyle = col; x.lineWidth = s * 0.08; x.lineCap = 'round';
  const leg = (p, sgn) => { const th = Math.sin(p) * 0.5 * sgn, kn = Math.max(0, Math.sin(p + 1.4 * sgn)) * 0.7; const k = [hip[0] + Math.sin(th) * s * 0.5, hip[1] + Math.cos(th) * s * 0.5]; const f = [k[0] + Math.sin(th - kn) * s * 0.5, k[1] + Math.cos(th - kn) * s * 0.5]; x.beginPath(); x.moveTo(...hip); x.lineTo(...k); x.lineTo(...f); x.stroke(); };
  leg(ph, 1); leg(ph + Math.PI, 1);
  const arm = sg => { const th = -Math.sin(ph) * 0.45 * sg; x.beginPath(); x.moveTo(...sh); x.lineTo(sh[0] + Math.sin(th) * s * 0.4, sh[1] + Math.cos(th) * s * 0.4); x.lineTo(sh[0] + Math.sin(th + 0.4) * s * 0.75, sh[1] + Math.cos(th + 0.4) * s * 0.75); x.stroke(); };
  arm(1); arm(-1);
  x.beginPath(); x.moveTo(...hip); x.lineTo(...sh); x.stroke(); x.beginPath(); x.arc(head[0], head[1], s * 0.17, 0, 7); x.stroke(); x.restore();
}
function kCode(x, t) {
  const lt = t - B(36);
  bg(x, INK); grid(x, 60, BLUE, 0.25, lt * 50);
  label(x, '01 / CODE  ::  编程', 110, H * 0.2, 1, LAV, 18);
  word(x, '长程编程', 110, H * 0.32, ZH(900, 120), 120, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.06, 0.3 + i * 0.06)) });
  let px = 110; ['Unity', 'Unreal', 'Godot', 'Three.js'].forEach((e, i) => { const w = chip(x, px, H * 0.42, e, oB(pr(t, B(37 + i), B(37 + i) + 0.3)), WHITE, INK, i === 3, 26); px += (w || 150) + 16; });
  label(x, 'TERMINAL-BENCH 4.0', 112, H * 0.62, pr(t, B(38), B(38) + 0.3), LAV, 18);
  bigNum(x, `${cnt(65.7, pr(t, B(38), B(40)))}%`, 106, H * 0.73, 150, WHITE);
  zlabel(x, '官方数据 · AA 实测 67%，为全部模型最高', 112, H * 0.83, pr(t, B(40), B(40) + 0.5), LAV, 22, 500);
  termPanel(x, W * 0.5, H * 0.16, 840, 300, WALK_CODE, lt, 'kimi code  —  agent', BP / 1.5);
  const PX = W * 0.5, PY = H * 0.16 + 330, PW = 840, PH = 300;
  x.save(); x.strokeStyle = LAV; x.lineWidth = 1.5; rr(x, PX, PY, PW, PH, 14); x.stroke(); x.beginPath(); x.rect(PX, PY, PW, PH); x.clip();
  const ok = lt > 5 * BP / 1.5, gy = PY + PH - 50;
  x.fillStyle = LAV; x.globalAlpha = 0.5; x.fillRect(PX, gy, PW, 2); x.globalAlpha = 1;
  for (let k = 0; k < 20; k++) { const tx = PX + ((k * 60 - lt * (ok ? 160 : 0)) % PW + PW) % PW; x.fillStyle = LAV; x.fillRect(tx, gy + 8, 2, 8); }
  if (ok) walker(x, PX + PW * 0.45, gy, 100, lt * 7, WHITE);
  else { x.save(); x.translate(PX + PW * 0.45, gy); x.rotate(Math.min(1.4, (lt % 1.2) * 2)); walker(x, 0, 0, 100, 0, LAV); x.restore(); }
  label(x, ok ? `SIM  ::  STABLE  ${Math.min(11.2, (lt - 5 * BP / 1.5) * 4).toFixed(1)} s` : 'SIM  ::  FALL', PX + 24, PY + 36, 1, ok ? WHITE : LAV, 15);
  x.restore();
  return { fg: WHITE, tgt: { x: PX + PW * 0.45, y: gy - 100, r: 150 }, dark: true };
}
function kThreeD(x, t) {
  const lt = t - B(44), cxp = W * 0.68, cyp = H * 0.54;
  bg(x, INK); grid(x, 60, BLUE, 0.2);
  const sl = lerp(1.1, -1.1, ioC(pr(t, B(45), B(51)))), R = 280, ry = lt * 0.6, f = 1100;
  const P = (a, b) => { let p = [Math.cos(b) * Math.cos(a), Math.sin(b), Math.cos(b) * Math.sin(a)]; const y = p[1]; p = rotX(rotY(p, ry), 0.35); return { q: proj([p[0] * R, p[1] * R, p[2] * R + 1200], f, cxp, cyp), y, z: p[2] }; };
  const seg = (A, Bq) => { const built = A.y > sl && Bq.y > sl; x.strokeStyle = built ? WHITE : LAV; x.globalAlpha = built ? 0.9 : 0.18; x.lineWidth = built ? 1.6 : 1; x.beginPath(); x.moveTo(A.q[0], A.q[1]); x.lineTo(Bq.q[0], Bq.q[1]); x.stroke(); };
  for (let i = 1; i < 12; i++) { const b = -Math.PI / 2 + i * Math.PI / 12; let prv = null; for (let k = 0; k <= 48; k++) { const c = P(k / 48 * 6.283, b); if (prv) seg(prv, c); prv = c; } }
  for (let k = 0; k < 16; k++) { let prv = null; for (let i = 0; i <= 24; i++) { const c = P(k / 16 * 6.283, -Math.PI / 2 + i * Math.PI / 24); if (prv) seg(prv, c); prv = c; } }
  x.globalAlpha = 1;
  const rs = Math.sqrt(Math.max(0, 1 - sl * sl)); x.save(); x.strokeStyle = BLUE; x.lineWidth = 3; x.beginPath();
  for (let k = 0; k <= 60; k++) { let p = [Math.cos(k / 60 * 6.283) * rs * 1.25, sl, Math.sin(k / 60 * 6.283) * rs * 1.25]; p = rotX(rotY(p, ry), 0.35); const q = proj([p[0] * R, p[1] * R, p[2] * R + 1200], f, cxp, cyp); k ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke(); x.restore();
  label(x, `LAYER ${Math.floor((1.1 - sl) / 2.2 * 240)} / 240`, cxp + 330, cyp - sl * R * 0.9, 1, WHITE, 14);
  label(x, '02 / 3D  ::  3D 创作', 110, H * 0.2, 1, LAV, 18);
  word(x, '一句话，建模', 110, H * 0.32, ZH(900, 110), 110, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.05, 0.3 + i * 0.05)) });
  let px = 110; ['文字', '草图', '参考图'].forEach((e, i) => { const w = chip(x, px, H * 0.42, e, oB(pr(t, B(45 + i), B(45 + i) + 0.3)), WHITE, INK, false, 28); px += (w || 120) + 14; });
  chip(x, px + 30, H * 0.42, '→ 3D 模型', oB(pr(t, B(48), B(48) + 0.3)), WHITE, INK, true, 28);
  zlabel(x, '直接写脚本操控 Blender / CAD', 112, H * 0.62, pr(t, B(48), B(48) + 0.5), WHITE, 34, 700);
  zlabel(x, '3D Make 已上线 · 可导出 3D 打印', 112, H * 0.69, pr(t, B(49), B(49) + 0.5), LAV, 30, 500);
  return { fg: WHITE, tgt: { x: cxp, y: cyp, r: 320 }, dark: true };
}
function kFinance(x, t) {
  const lt = t - B(52);
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 30);
  x.save(); x.strokeStyle = BLUE; x.globalAlpha = 0.25; x.lineWidth = 2; x.beginPath();
  for (let i = 0; i <= 80; i++) { const px = i / 80 * W, py = H * 0.85 - (Math.sin(i * 0.3 + lt) * 30 + i * 3 + hash(i) * 40); i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.restore();
  label(x, '03 / FINANCE  ::  金融研究', 110, H * 0.2, 1, BLUE, 18);
  word(x, '金融全流程', 110, H * 0.32, ZH(900, 110), 110, { align: 'left', col: BLUE, reveal: i => oE(pr(lt, i * 0.05, 0.3 + i * 0.05)) });
  let px = 110; ['检索', '交叉核对', '建模', '盈利分析'].forEach((e, i) => { const w = chip(x, px, H * 0.42, e, oB(pr(t, B(53 + i), B(53 + i) + 0.3)), BLUE, PAPER, i === Math.min(3, Math.floor((t - B(53)) / BP)), 26); px += (w || 120) + 12; if (i < 3) label(x, '→', px - 6, H * 0.42 + 36, 1, BLUE, 18, 'center'); });
  zlabel(x, 'OfficeQA Pro v2：64.4（官方称 SOTA）', 112, H * 0.62, pr(t, B(56), B(56) + 0.5), BLUE, 30, 700);
  const X = W * 0.56, Y = H * 0.24, Wd = 720;
  zlabel(x, '幻觉率', X, Y, 1, BLUE, 56, 900);
  label(x, 'KIMI HALLU BENCH HARD  ::  WITH TOOLS', X + 190, Y - 8, 1, BLUE, 14);
  [['K3', 23.4, LAV], ['K3.1 Pro', 8.3, BLUE]].forEach(([n, v, c], i) => {
    const y = Y + 90 + i * 150, u = oE(pr(t, B(54 + i * 1.5), B(54 + i * 1.5) + 0.5));
    label(x, n, X, y - 10, u, BLUE, 18);
    x.fillStyle = c; x.fillRect(X, y, Wd * (v / 25) * u, 70);
    bigNum(x, `${cnt(v, u)}%`, X + Wd * (v / 25) * u + 24, y + 36, 64, BLUE);
  });
  const du = oB(pr(t, B(57), B(57) + 0.35));
  if (du > 0) { x.save(); x.translate(X + 560, Y + 420); x.scale(du, du); x.fillStyle = BLUE; rr(x, -130, -50, 260, 100, 50); x.fill(); x.font = U(900, 52); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('-65%', 0, 20); x.restore(); }
  source(x, '数据来源：Kimi 官方博客（厂商自测）', BLUE);
  return { fg: BLUE, tgt: { x: X + 300, y: Y + 200, r: 300 } };
}
const AG = [['金融建模', 50.4, 57.6, '+7.2'], ['金融研究', 58.8, 70.4, '+11.6'], ['商业运营', 8.9, 37, '×4.2']];
function kAgent(x, t) {
  const lt = t - B(60);
  bg(x, INK); grid(x, 60, BLUE, 0.2, lt * 40);
  label(x, '04 / AGENT  ::  长程任务', 110, H * 0.2, 1, LAV, 18);
  word(x, '比 K3 强多少？', 110, H * 0.32, ZH(900, 100), 100, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.04, 0.3 + i * 0.04)) });
  const base = H * 0.82, X0 = W * 0.12, gw = 480, mh = 380;
  x.fillStyle = LAV; x.globalAlpha = 0.5; x.fillRect(X0 - 20, base, W * 0.78, 2); x.globalAlpha = 1;
  AG.forEach(([n, a, b, d], i) => {
    const gx0 = X0 + i * (gw + 80), u1 = oE(pr(t, B(61 + i), B(61 + i) + 0.4)), u2 = oE(pr(t, B(61 + i) + 0.15, B(61 + i) + 0.6));
    x.fillStyle = LAV; x.globalAlpha = 0.55; x.fillRect(gx0, base - mh * a / 75 * u1, 180, mh * a / 75 * u1); x.globalAlpha = 1;
    x.fillStyle = BLUE; x.fillRect(gx0 + 200, base - mh * b / 75 * u2, 180, mh * b / 75 * u2);
    label(x, `K3 ${cnt(a, u1)}`, gx0 + 90, base - mh * a / 75 * u1 - 14, u1, LAV, 16, 'center');
    label(x, `K3.1 ${cnt(b, u2)}`, gx0 + 290, base - mh * b / 75 * u2 - 14, u2, WHITE, 16, 'center');
    zlabel(x, n, gx0 + 190, base + 50, u1, WHITE, 30, 700, 'center');
    if (u2 > 0.5) { const s = oB(pr(t, B(61 + i) + 0.4, B(61 + i) + 0.7)); x.save(); x.translate(gx0 + 390, base - mh * b / 75 - 60); x.scale(s, s); x.font = U(900, 44); x.fillStyle = WHITE; x.fillText(d, 0, 0); x.restore(); }
  });
  source(x, '数据来源：Kimi 官方博客（内部评测）', LAV);
  return { fg: WHITE, tgt: { x: X0 + 2 * (gw + 80) + 290, y: base - 200, r: 160 }, dark: true };
}
// ---------- chorus 2: data ----------
function kPause(x, t) {
  bg(x, '#000'); x.font = ZH(500, 34); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('数据说话', W / 2, H / 2 + 12); x.textAlign = 'left';
  if (Math.floor(t * 8) % 2) x.fillRect(W / 2 + 80, H / 2 - 18, 14, 34);
  return { fg: WHITE, nohud: true };
}
function barRace(x, t, t0, title, rows, max, unit, note) {
  const lt = t - t0;
  bg(x, INK); rays(x, lt, 0.25); grid(x, 60, BLUE, 0.15, lt * 60);
  word(x, title, 110, H * 0.2, U(900, 72), 72, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.015, 0.25 + i * 0.015)) });
  const X = 520, Wd = W - X - 300;
  rows.forEach(([n, v, hl], i) => {
    const y = H * 0.36 + i * 150, u = oE(pr(t, t0 + i * BP * 0.5, t0 + i * BP * 0.5 + 0.6));
    if (hl) { x.fillStyle = 'rgba(38,38,230,0.25)'; x.fillRect(80, y - 20, W - 160, 130); }
    word(x, n, 110, y + 45, n.match(/[一-龥]/) ? ZH(900, 40) : U(hl ? 900 : 600, 34), 40, { align: 'left', col: hl ? WHITE : LAV });
    x.fillStyle = hl ? WHITE : LAV; x.globalAlpha = hl ? 1 : 0.6; x.fillRect(X, y + 10, Wd * v / max * u, 70); x.globalAlpha = 1;
    bigNum(x, `${cnt(v, u)}${unit}`, X + Wd * v / max * u + 24, y + 45, 60, hl ? WHITE : LAV);
  });
  source(x, note, LAV);
}
function kTB(x, t) {
  barRace(x, t, B(69), 'Terminal-Bench 4.0', [['Claude Opus 5.5', 66.4, false], ['Kimi K3.1 Pro', 65.7, true], ['GPT-6 Astra', 58.2, false]], 75, '%', '数据来源：Kimi 官方博客 · 厂商自测（AA 实测 K3.1 Pro 为 67%）');
  return { fg: WHITE, tgt: { x: 300, y: H * 0.36 + 195, r: 230 }, dark: true };
}
function kAA(x, t) {
  barRace(x, t, B(73), 'AA 智能指数', [['Claude Opus 5.5', 58, false], ['Claude Sonnet 5.5', 56, false], ['Muse Wonder Full', 56, false], ['Kimi K3.1 Pro', 55, true]], 70, '', '数据来源：Artificial Analysis Intelligence Index');
  const u = oB(pr(t, B(75), B(75) + 0.35));
  if (u > 0) { x.save(); x.translate(W - 250, H * 0.2); x.scale(u, u); x.fillStyle = BLUE; rr(x, -170, -70, 340, 140, 20); x.fill(); x.font = ZH(900, 72); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('全球第 4', 0, 26); x.restore(); }
  zlabel(x, '开源 vs 闭源差距：12 分 → 3 分', W - 110, H * 0.2 + 120, pr(t, B(76), B(76) + 0.4), WHITE, 30, 700, 'right');
  return { fg: WHITE, tgt: { x: W - 250, y: H * 0.2, r: 190 }, dark: true };
}
function kPrice(x, t) {
  const lt = t - B(77); bg(x, BLUE); grid(x, 60, WHITE, 0.1, lt * 80);
  word(x, '价格', 110, H * 0.18, ZH(900, 80), 80, { align: 'left', col: WHITE });
  label(x, 'USD / 1M TOKENS', 300, H * 0.18 + 10, 1, WHITE, 18);
  [['输入', '$2'], ['输出', '$10'], ['缓存命中', '$0.20']].forEach(([n, v], i) => {
    const u = oB(pr(t, B(77 + i), B(77 + i) + 0.3)); if (u <= 0) return;
    const X = 110 + i * 420, Y = H * 0.32;
    x.save(); x.translate(X + 190, Y + 160); x.scale(u, u); x.translate(-X - 190, -Y - 160);
    rr(x, X, Y, 380, 320, 18); x.fillStyle = INK; x.fill(); x.strokeStyle = WHITE; x.lineWidth = 2; x.stroke();
    x.font = ZH(700, 34); x.fillStyle = LAV; x.fillText(n, X + 30, Y + 60);
    bigNum(x, v, X + 30, Y + 190, 120, WHITE); x.restore();
  });
  const du = oB(pr(t, B(80), B(80) + 0.3));
  if (du > 0) { x.save(); x.translate(W - 300, H * 0.55); x.scale(du, du); x.rotate(-0.08); bigNum(x, '-33%', 0, 0, 170, WHITE, 'center'); x.font = ZH(900, 44); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('比 K3 全线下调', 0, 140); x.restore(); }
  source(x, '数据来源：aisidaily 引第一方定价', WHITE);
  return { fg: WHITE, tgt: { x: W - 300, y: H * 0.55, r: 230 }, dark: true };
}
function kSpeed(x, t) {
  const lt = t - B(81);
  bg(x, INK);
  const travel = lt * 3200; x.strokeStyle = WHITE; x.lineWidth = 2;
  for (const s of STARS) { const z = ((s[2] - travel) % 4000 + 4000) % 4000 + 30, p1 = proj([s[0], s[1], z], 800), p2 = proj([s[0], s[1], z + 500], 800); x.globalAlpha = clamp(1 - z / 4000); x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  x.globalAlpha = 1;
  const gx0 = W / 2, gy0 = H * 0.62, R = 330, a0 = Math.PI * 0.8, a1 = Math.PI * 2.2, v = oE(pr(t, B(81), B(83))) * (1 + 0.05 * Math.sin(lt * 30)), val = lerp(0, 3, clamp(v));
  x.fillStyle = 'rgba(7,7,12,0.8)'; x.beginPath(); x.arc(gx0, gy0, R + 20, 0, 7); x.fill();
  x.strokeStyle = LAV; x.lineWidth = 4; x.beginPath(); x.arc(gx0, gy0, R, a0, a1); x.stroke();
  x.strokeStyle = BLUE; x.lineWidth = 16; x.beginPath(); x.arc(gx0, gy0, R - 20, a0, a0 + (a1 - a0) * val / 3); x.stroke();
  for (let i = 0; i <= 30; i++) { const a = a0 + (a1 - a0) * i / 30, l = i % 10 ? 14 : 30; x.strokeStyle = WHITE; x.lineWidth = 2; x.beginPath(); x.moveTo(gx0 + Math.cos(a) * (R - 40), gy0 + Math.sin(a) * (R - 40)); x.lineTo(gx0 + Math.cos(a) * (R - 40 - l), gy0 + Math.sin(a) * (R - 40 - l)); x.stroke(); if (i % 10 === 0) label(x, `${i / 10}×`, gx0 + Math.cos(a) * (R - 100), gy0 + Math.sin(a) * (R - 100) + 6, 1, WHITE, 18, 'center'); }
  const na = a0 + (a1 - a0) * val / 3; x.strokeStyle = WHITE; x.lineWidth = 6; x.beginPath(); x.moveTo(gx0, gy0); x.lineTo(gx0 + Math.cos(na) * (R - 60), gy0 + Math.sin(na) * (R - 60)); x.stroke();
  bigNum(x, `${val.toFixed(1)}×`, gx0, gy0 + 150, 90, WHITE, 'center');
  word(x, 'K3.1 Pro Highspeed', W / 2, H * 0.14, U(900, 70), 70, { col: WHITE });
  zlabel(x, '速度是 Pro 的 2–3 倍', W / 2, H * 0.14 + 90, pr(t, B(82), B(82) + 0.4), LAV, 40, 700, 'center');
  return { fg: WHITE, tgt: { x: gx0, y: gy0, r: 360 }, dark: true };
}
function kGap(x, t) {
  const lt = t - B(85), inv = t >= B(88) && Math.floor((t - B(88)) / (BP / 4)) % 2 === 1, bgc = inv ? WHITE : INK, col = inv ? INK : WHITE;
  bg(x, bgc);
  x.save(); x.translate(W / 2, H / 2); x.transform(1, -0.1, 0.16, 1, 0, 0); x.scale(1.15, 1.15); x.translate(-W / 2, -H / 2);
  for (let j = -1; j < 11; j++) { const yy = H / 2 + (j - 4.5) * 122, dir = j % 2 ? 1 : -1, txt = j % 2 ? 'OPEN  ×  CLOSED  ×  ' : '开源  追平  闭源  '; x.font = j % 2 ? COMBO_F[j % 5] : ZH(900, 100); const unit = x.measureText(txt).width; let px = (((dir * lt * (800 + hash(j + 3) * 1200) + hash(j) * unit) % unit) + unit) % unit - unit * 2; x.fillStyle = col; x.globalAlpha = 0.4; for (; px < W + unit; px += unit) x.fillText(txt, px, yy + 40); x.globalAlpha = 1; }
  x.restore();
  const ph = oE(pr(lt, 0, 0.25)); x.fillStyle = INK; x.fillRect(0, H / 2 - 170 * ph, W, 340 * ph); x.fillStyle = BLUE; x.fillRect(0, H / 2 - 170 * ph, W, 4); x.fillRect(0, H / 2 + 170 * ph - 4, W, 4);
  if (t < B(87)) word(x, '国产开源', W / 2, H / 2 - 10, ZH(900, 170), 170, { col: WHITE, reveal: i => oE(pr(t, B(85) + 0.05 + i * 0.05, B(85) + 0.3 + i * 0.05)) });
  else { const str = '追到了闭源身后', font = ZH(900, 160), { ws, total } = layout(x, str, font, 0); x.fillStyle = BLUE; x.fillRect(W / 2 - total / 2 - 14, H / 2 - 100, (ws[0] + ws[1] + ws[2] + 28) * oE(pr(t, B(87), B(87) + 0.2)), 180); word(x, str, W / 2, H / 2 - 10, font, 160, { col: WHITE, reveal: i => oE(pr(t, B(87) + i * 0.04, B(87) + 0.25 + i * 0.04)) }); }
  label(x, 'THE GAP  ::  12 → 3 PTS  (AA INDEX)', W / 2, H / 2 + 135, 1, LAV, 22, 'center');
  return { fg: col, tgt: { x: W / 2, y: H / 2, r: 600 }, dark: !inv };
}
const CUTS2 = [['3T', BLUE], ['1M', INK], ['65.7%', PAPER], ['55', BLUE], ['-33%', INK], ['3×', BLUE]];
const kRecap2 = (x, t) => cutWord(x, t, CUTS2, B(89), BP / 2);
// ---------- outro verse ----------
function kAccess(x, t) {
  const lt = t - B(92);
  bg(x, INK); x.save(); x.translate(0, 120); floorGrid(x, lt, false, 600); x.restore();
  word(x, '在哪用？', 110, H * 0.2, ZH(900, 110), 110, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.06, 0.3 + i * 0.06)) });
  label(x, 'WHERE TO USE  ::  已全量上线', 114, H * 0.2 + 80, pr(lt, 0.2, 0.5), LAV, 18);
  const cards = [['Kimi.ai', '网页端'], ['Kimi App', '手机端'], ['Kimi Work', '桌面 3.1.0+'], ['Kimi Code', '/model 切换'], ['Kimi API', '两个模型 ID']];
  const cw = 316, g = 22, x0 = W / 2 - (5 * cw + 4 * g) / 2, y0 = H * 0.38;
  cards.forEach(([n, d], i) => {
    const u = oB(pr(t, B(93 + i * 0.5), B(93 + i * 0.5) + 0.3)); if (u <= 0) return; const X = x0 + i * (cw + g);
    x.save(); x.translate(X + cw / 2, y0 + 110); x.scale(u, u); x.translate(-X - cw / 2, -y0 - 110);
    rr(x, X, y0, cw, 220, 16); x.fillStyle = i === 4 ? BLUE : 'rgba(182,178,246,0.07)'; x.fill(); x.strokeStyle = i === 4 ? WHITE : LAV; x.lineWidth = 1.5; x.stroke();
    x.font = U(900, 34); x.fillStyle = WHITE; x.fillText(n, X + 24, y0 + 80); x.font = ZH(500, 28); x.fillStyle = i === 4 ? WHITE : LAV; x.fillText(d, X + 24, y0 + 140);
    label(x, `0${i + 1}`, X + cw - 24, y0 + 190, 1, i === 4 ? WHITE : LAV, 14, 'right'); x.restore();
  });
  termPanel(x, W / 2 - 560, H * 0.66, 1120, 210, ['$ curl api.moonshot.cn  ...', 'model: "kimi-k3.1-pro"', 'model: "kimi-k3.1-pro-highspeed"'], t - B(96), 'kimi api', BP);
  zlabel(x, '* 企业版需管理员手动开启', W - 110, H * 0.66 + 240, pr(t, B(97), B(97) + 0.4), LAV, 18, 500, 'right');
  return { fg: WHITE, tgt: { x: x0 + 4 * (cw + g) + cw / 2, y: y0 + 110, r: 190 }, dark: true };
}
function kWeights(x, t) {
  const lt = t - B(100);
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 20);
  const flip = pr(t, B(102), B(102) + 0.35), cxp = W * 0.3, cyp = H * 0.5;
  x.save(); x.translate(cxp, cyp); x.scale(1, Math.max(0.02, Math.abs(Math.cos(flip * Math.PI)))); rr(x, -300, -200, 600, 400, 24); x.fillStyle = BLUE; x.fill();
  x.fillStyle = PAPER; x.fillRect(-300, -6, 600, 6); bigNum(x, flip < 0.5 ? '10.24' : '11.04', 0, -10, 170, WHITE, 'center'); x.restore();
  label(x, flip < 0.5 ? 'RELEASE' : 'WEIGHTS', cxp, cyp + 250, 1, BLUE, 22, 'center');
  ticks(x, cxp, cyp, 380, 120, 6, lt * 0.3, BLUE, 0.4);
  word(x, '11 月 4 日前', W * 0.56, H * 0.36, ZH(900, 120), 120, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(100) + i * 0.05, B(100) + 0.3 + i * 0.05)) });
  word(x, '开放完整权重', W * 0.56, H * 0.36 + 140, ZH(900, 120), 120, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(101) + i * 0.05, B(101) + 0.3 + i * 0.05)) });
  zlabel(x, '开放后将成为 AA 指数最高的开源权重模型', W * 0.56, H * 0.36 + 260, pr(t, B(103), B(103) + 0.5), BLUE, 30, 700);
  label(x, `COUNTDOWN  ::  T-${String(11 - Math.min(11, Math.floor(pr(t, B(102), B(106)) * 11))).padStart(2, '0')} DAYS`, W * 0.56, H * 0.36 + 310, pr(t, B(103), B(103) + 0.4), BLUE, 18);
  return { fg: BLUE, tgt: { x: cxp, y: cyp, r: 320 } };
}
function kTake(x, t) {
  const lt = t - B(108);
  bg(x, INK);
  gx.setTransform(1, 0, 0, 1, 0, 0); gx.fillStyle = '#000'; gx.fillRect(0, 0, W / 2, H / 2);
  rosette(gx, W * 0.37, H / 4, 11, 4, 7, 220, lt * 0.4, 1, BLUE, 2, 1); x.save(); x.globalCompositeOperation = 'lighter'; x.filter = 'blur(12px)'; x.drawImage(G, 0, 0, W, H); x.filter = 'none'; x.restore();
  rosette(x, W * 0.74, H / 2, 11, 4, 7, 440, lt * 0.4, 1, BLUE, 1.6, 0.9); rosette(x, W * 0.74, H / 2, 11, 4, 7, 360, -lt * 0.5, 1, LAV, 1, 0.7);
  mark(x, W * 0.74, H / 2, 130, t, WHITE, 1, { disc: INK });
  word(x, 'KIRO 怎么看', 110, H * 0.22, ZH(900, 96), 96, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.05, 0.3 + i * 0.05)) });
  ['开源阵营的天花板，又被抬高了', '长程任务 + 更便宜 = 真能干活', '值不值？实测见分晓'].forEach((s, i) => {
    const tb = B(109 + i * 2), u = pr(t, tb, tb + 0.4), y = H * 0.42 + i * 120;
    if (u <= 0) return; x.fillStyle = i === 2 ? BLUE : 'rgba(182,178,246,0.08)'; x.fillRect(110, y - 62, 860 * oE(u), 92);
    zlabel(x, s, 140, y + 2, u, WHITE, 46, i === 2 ? 900 : 700);
  });
  return { fg: WHITE, tgt: { x: W * 0.74, y: H / 2, r: 180 }, dark: true };
}
function kEnd(x, t) {
  const t0 = B(116), lt = t - t0;
  if (t >= 60.2) {
    bg(x, INK); const a = 1 - pr(t, 60.9, 61.5);
    x.globalAlpha = a; mark(x, W / 2, H / 2 - 40, 38, t, WHITE, 1);
    x.font = MONO(20); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('K I R O', W / 2, H / 2 + 46); x.font = ZH(500, 18); x.fillText('AI 热点 · 第一时间实测', W / 2, H / 2 + 80); x.textAlign = 'left'; x.globalAlpha = 1;
    return { fg: WHITE, nohud: true };
  }
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.25);
  const mx0 = W * 0.27, gA = pr(lt, 0.1, 0.5) * (1 - pr(lt, 2.0, 2.6));
  rosette(x, mx0, H / 2, 8, 3, 5, 330, lt * 0.15, oC(pr(lt, 0, 1.5)), BLUE, 1, 0.3);
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 1; x.globalAlpha = 0.6 * gA; x.setLineDash([4, 6]);
  for (const k of [1.25, 1.618, 2.0]) { x.beginPath(); x.arc(mx0, H / 2, 165 * k * oE(pr(lt, 0, 0.6)), 0, 7); x.stroke(); }
  x.beginPath(); x.moveTo(mx0, 0); x.lineTo(mx0, H); x.moveTo(0, H / 2); x.lineTo(W, H / 2); x.stroke(); x.restore();
  mark(x, mx0, H / 2, 165, t, BLUE, pr(lt, 0, 0.6), { disc: PAPER });
  const pos = word(x, 'KIRO', W * 0.41, H / 2 - 70, U(900, 220), 220, { align: 'left', col: BLUE, track: lerp(4, 22, oC(pr(lt, 0, 5))), reveal: i => oE(pr(lt, 0.08 + i * 0.08, 0.45 + i * 0.08)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  x.fillStyle = BLUE; x.fillRect(W * 0.41, H / 2 + 50, ww * oE(pr(lt, 0.4, 0.9)), 3);
  zlabel(x, '会用 AI 把事做完的人', W * 0.41, H / 2 + 120, pr(lt, 0.5, 1.0), BLUE, 52, 900);
  const cu = oB(pr(lt, 1.0, 1.35));
  if (cu > 0) { const cx0 = W * 0.41, cy0 = H / 2 + 170, s = 1 + 0.05 * beatPulse(t, 6); x.save(); x.translate(cx0 + 150, cy0 + 36); x.scale(cu * s, cu * s); x.translate(-cx0 - 150, -cy0 - 36); rr(x, cx0, cy0, 300, 72, 36); x.fillStyle = BLUE; x.fill(); x.font = ZH(900, 32); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('＋ 关注 KIRO', cx0 + 150, cy0 + 48); x.restore(); }
  zlabel(x, '第一时间实测 Kimi K3.1 Pro', W * 0.41 + 330, H / 2 + 216, pr(lt, 1.3, 1.8), BLUE, 26, 700);
  return { fg: BLUE, tgt: gA > 0.05 ? { x: mx0, y: H / 2, r: 210 } : null };
}

// ---------- timeline ----------
const KS = [[0, B(4), kIntro, 'BREAKING'], [B(4), B(8), kImpact, '01 — 来了'], [B(8), B(12), kTitle, '01 — K3.1 PRO'], [B(12), B(16), kParams, '01 — 3T'], [B(16), B(20), kContext, '01 — 1M CONTEXT'], [B(20), B(24), kOpen, '01 — OPEN WEIGHTS'], [B(24), B(28), kRecap1, '01 — RECAP'],
  [B(28), B(36), kWhere, '02 — 能力'], [B(36), B(44), kCode, '02 — CODE'], [B(44), B(52), kThreeD, '02 — 3D'], [B(52), B(60), kFinance, '02 — FINANCE'], [B(60), B(68), kAgent, '02 — AGENT'],
  [B(68), B(69), kPause, ''], [B(69), B(73), kTB, '03 — TERMINAL-BENCH'], [B(73), B(77), kAA, '03 — AA INDEX'], [B(77), B(81), kPrice, '03 — PRICE'], [B(81), B(85), kSpeed, '03 — HIGHSPEED'], [B(85), B(89), kGap, '03 — GAP'], [B(89), B(92), kRecap2, '03 — RECAP'],
  [B(92), B(100), kAccess, '04 — ACCESS'], [B(100), B(108), kWeights, '04 — WEIGHTS'], [B(108), B(116), kTake, '04 — TAKE'], [B(116), 99, kEnd, 'KIRO']];
const KSHUT = new Map([[B(8), INK], [B(12), BLUE], [B(16), LAV], [B(20), BLUE], [B(28), INK], [B(36), BLUE], [B(44), LAV], [B(52), INK], [B(60), BLUE], [B(73), BLUE], [B(77), INK], [B(81), BLUE], [B(85), LAV], [B(92), BLUE], [B(100), INK], [B(108), BLUE], [B(116), BLUE]]);
const isDrop = t => { const b = curBeat(t); return (b >= 4 && b < 28) || (b >= 69 && b < 92); };
const KH = [];
for (let k = 0; k < 132; k++) { const d = (k >= 4 && k < 28) || (k >= 69 && k < 92); if (k !== 68) KH.push([B(k), d ? 1 : 0.32]); }
for (let i = 1; i < 8; i += 2) KH.push([B(24) + i * BP / 2, 0.9]);
for (let i = 1; i < 6; i += 2) KH.push([B(89) + i * BP / 2, 0.9]);
KH.push([60.2, 0.8]);
const khit = t => KH.reduce((m, [ht, s]) => Math.max(m, s * dec(t, ht, 13)), 0);
const KCH = [['01', 'NEWS', '发布', B(4), B(28)], ['02', 'ABILITY', '能力', B(28), B(68)], ['03', 'DATA', '数据', B(68), B(92)], ['04', 'ACCESS', '上手', B(92), B(116)]];
function kChapters(x, t, fg) {
  if (t < B(4) || t >= B(116)) return;
  const sw = 190, g = 14, x0 = W / 2 - (4 * sw + 3 * g) / 2, y = 84;
  x.save(); x.fillStyle = fg;
  KCH.forEach(([n, e, z, a, b], i) => { const p = pr(t, a, b), on = t >= a && t < b, px = x0 + i * (sw + g); x.globalAlpha = on ? 1 : 0.4; x.font = MONO(12); x.fillText(`${n} ${e}`, px, y); x.font = ZH(on ? 900 : 500, 13); x.fillText(z, px + 92, y); x.globalAlpha = 0.25; x.fillRect(px, y + 9, sw, 2); x.globalAlpha = on ? 1 : 0.6; x.fillRect(px, y + 9, sw * p, 2); });
  x.restore();
}
function watermark(x, t, fg) {
  x.save(); mark(x, W - 66, 66, 22, t, fg, 1); x.font = U(900, 24); x.fillStyle = fg; x.textAlign = 'right'; x.fillText('KIRO', W - 100, 75); x.restore();
}
function drawScene(t) {
  NOW = t;
  sx.setTransform(1, 0, 0, 1, 0, 0); sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over'; sx.filter = 'none';
  const sc = KS.find(s => t >= s[0] && t < s[1]) || KS[KS.length - 1];
  sx.save(); const r = sc[2](sx, t); sx.restore();
  sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over';
  if (KSHUT.has(sc[0])) shutter(sx, t - sc[0], KSHUT.get(sc[0]));
  let fl = Math.max(dec(t, B(4), 9), dec(t, B(69), 9));
  if (t >= B(3.75) && t < B(4)) fl = Math.max(fl, Math.pow(pr(t, B(3.75), B(4)), 4));
  if (fl > 0.01) { sx.fillStyle = WHITE; sx.globalAlpha = fl; sx.fillRect(0, 0, W, H); sx.globalAlpha = 1; }
  if (!r.nohud) { tech(sx, t, r.fg, r.tgt, sc[3], r.dark); kChapters(sx, t, r.fg); }
  watermark(sx, t, r.fg || WHITE);
}
const SAMPLES = Number(process.env.SAMPLES || 3), SHUTTER = 0.5 / 60;
function frame(t, fi) {
  for (let s = 0; s < SAMPLES; s++) { const ts = Math.max(0, t - (SAMPLES > 1 ? (s / (SAMPLES - 1)) * SHUTTER : 0)); drawScene(ts); ax.globalCompositeOperation = 'source-over'; ax.globalAlpha = 1 / (s + 1); ax.drawImage(S, 0, 0); }
  ax.globalAlpha = 1;
  const h = khit(t), inDrop = isDrop(t), shake = inDrop ? h : h * 0.3;
  const ox = (hash(fi * 1.7) - 0.5) * 30 * shake, oy = (hash(fi * 2.3 + 5) - 0.5) * 30 * shake, zs = 1 + 0.035 * shake + (inDrop ? 0.012 : 0), d = 1.5 + h * (inDrop ? 14 : 7);
  const place = (ctx, src, dx) => { ctx.save(); ctx.translate(W / 2 + ox + dx, H / 2 + oy); ctx.scale(zs, zs); ctx.drawImage(src, -W / 2, -H / 2); ctx.restore(); };
  t1.globalCompositeOperation = 'source-over'; t1.drawImage(A, 0, 0); t1.globalCompositeOperation = 'multiply'; t1.fillStyle = '#ff0000'; t1.fillRect(0, 0, W, H);
  t2.globalCompositeOperation = 'source-over'; t2.drawImage(A, 0, 0); t2.globalCompositeOperation = 'multiply'; t2.fillStyle = '#00ffff'; t2.fillRect(0, 0, W, H);
  cx.globalCompositeOperation = 'source-over'; cx.fillStyle = '#000'; cx.fillRect(0, 0, W, H);
  place(cx, T2, -d); cx.globalCompositeOperation = 'lighter'; place(cx, T1, d); cx.globalCompositeOperation = 'source-over';
  if (h > 0.3) {
    t1.globalCompositeOperation = 'source-over'; t1.drawImage(C, 0, 0); const n = Math.floor(3 + h * 6);
    for (let i = 0; i < n; i++) { const y = hash(fi * 7.1 + i * 3.3) * H, hh = 6 + hash(fi + i * 9.7) * 70, dx = (hash(fi * 3.7 + i) - 0.5) * 220 * h; cx.drawImage(T1, 0, y, W, hh, dx, y, W, hh); if (hash(i * 5 + fi) > 0.7) { cx.globalCompositeOperation = 'difference'; cx.fillStyle = WHITE; cx.globalAlpha = 0.9; cx.fillRect(dx * 0.5, y, W, hh * 0.3); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over'; } }
  }
  cx.globalCompositeOperation = 'overlay'; cx.globalAlpha = 0.09; cx.drawImage(grains[fi % 4], 0, 0, W, H); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const vg = cx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.38)'); cx.fillStyle = vg; cx.fillRect(0, 0, W, H);
}
const mode = process.argv[2] || 'video';
if (mode === 'sheet') {
  const times = process.argv[3].split(',').map(Number), cols = Number(process.env.COLS || 3), tw = 640, th = 360;
  const sheet = createCanvas(tw * cols, th * Math.ceil(times.length / cols)), shx = sheet.getContext('2d');
  times.forEach((tt, i) => { frame(tt, Math.round(tt * 60)); shx.drawImage(C, (i % cols) * tw, Math.floor(i / cols) * th, tw, th); shx.fillStyle = '#f0f'; shx.font = MONO(14); shx.fillText(tt.toFixed(2), (i % cols) * tw + 6, Math.floor(i / cols) * th + 16); });
  fs.writeFileSync(process.argv[4], sheet.toBuffer('image/jpeg', 88));
} else {
  const FPS = 60, out = process.argv[3], N = Math.ceil(END_T * FPS), from = Number(process.argv[4] || 0), to = Math.min(N, Number(process.argv[5] || N));
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  ff.on('close', () => { fs.writeFileSync(out + '.done', 'ok'); });
  (async () => {
    const t0 = Date.now();
    for (let fi = from; fi < to; fi++) { frame(fi / FPS, fi); if (!ff.stdin.write(C.data())) await new Promise(r => ff.stdin.once('drain', r)); if (fi % 120 === 0) console.log(`frame ${fi}/${to}  ${((Date.now() - t0) / 1000).toFixed(1)}s`); }
    ff.stdin.end();
  })();
}
