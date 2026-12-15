// apps.js — software that RUNS. A screen with a static picture reads as a prop; a screen where
// a cursor moves, code types, a playhead sweeps and a progress bar fills reads as a real machine.
// Each app draws into any rect of any 2D context, driven only by time. Typical use:
//   const scr = apps.screen();                         // offscreen canvas for a 3D device
//   apps.timeline(scr.g, { w: scr.width, h: scr.height, t: env.T });  device.show(scr);
import { clamp, prog, ease, lerp, rng } from './core.js';
import { code as drawCode } from './ui2d.js';

export function screen(w = 1280, h = 720) { const c = document.createElement('canvas'); c.width = w; c.height = h; c.g = c.getContext('2d'); return c; }
const SANS = (s, wt = 400) => `${wt} ${s}px "Segoe UI", system-ui, sans-serif`;
const MONO = s => `${s}px "Cascadia Mono", Consolas, monospace`;

// Animated mouse pointer. keys: [{ t, x, y, click? }] ; loop = seconds (0 = no loop).
export function cursor(g, keys, t, { loop = 0, size = 1 } = {}) {
  if (loop) t = ((t % loop) + loop) % loop;
  let i = 0; while (i < keys.length - 2 && t >= keys[i + 1].t) i++;
  const a = keys[i], b = keys[i + 1] || a;
  const u = b === a ? 0 : ease.inOutCubic(clamp((t - a.t) / (b.t - a.t)));
  const x = lerp(a.x, b.x, u), y = lerp(a.y, b.y, u);
  for (const k of keys) if (k.click && t >= k.t && t < k.t + 0.4) { // click ripple
    const r = (t - k.t) / 0.4; g.save(); g.strokeStyle = `rgba(255,255,255,${0.8 * (1 - r)})`; g.lineWidth = 3 * size;
    g.beginPath(); g.arc(k.x, k.y, (6 + 30 * ease.outCubic(r)) * size, 0, 7); g.stroke(); g.restore();
  }
  g.save(); g.translate(x, y); g.scale(size, size);
  g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 22); g.lineTo(6, 17); g.lineTo(10, 26); g.lineTo(14, 24); g.lineTo(10, 15.5); g.lineTo(17, 15.5); g.closePath();
  g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 1.6; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 6; g.fill(); g.shadowColor = 'transparent'; g.stroke();
  g.restore();
}

// ---------------------------------------------------------------------------------------------
// Video-editing app: viewer, effect sliders that keep moving, a keyframe graph with a travelling
// dot, five tracks of clips, a sweeping playhead, one clip being nudged, and a busy cursor.
// o: { x, y, w, h, t, accent, seed, preview: canvas }
// ---------------------------------------------------------------------------------------------
export function timeline(g, o = {}) {
  const { x = 0, y = 0, w = 1280, h = 720, t = 0, accent = '#ff5a4d', seed = 3 } = o;
  const k = w / 1280, H = h / k;
  g.save(); g.translate(x, y); g.scale(k, k);
  g.beginPath(); g.rect(0, 0, 1280, H); g.clip();
  g.fillStyle = '#17181d'; g.fillRect(0, 0, 1280, H);
  g.fillStyle = '#0f1014'; g.fillRect(0, 0, 1280, 34);
  g.font = SANS(13); g.fillStyle = '#8a8fa3'; g.textBaseline = 'middle';
  ['File', 'Edit', 'Clip', 'Sequence', 'Effects', 'Window', 'Help'].forEach((m, i) => g.fillText(m, 18 + i * 74, 17));
  // viewer
  g.fillStyle = '#000'; g.fillRect(16, 46, 600, 338);
  if (o.preview) g.drawImage(o.preview, 16, 46, 600, 338);
  else { const gr = g.createLinearGradient(16, 46, 616, 384); gr.addColorStop(0, '#2b2f45'); gr.addColorStop(1, '#151722'); g.fillStyle = gr; g.fillRect(16, 46, 600, 338); }
  const fr = Math.floor(t * 30); g.font = MONO(15); g.fillStyle = '#d5d9e8';
  g.fillText(`00:00:${String(Math.floor(fr / 30) % 60).padStart(2, '0')}:${String(fr % 30).padStart(2, '0')}`, 24, 366);
  // effect controls: sliders that never sit still
  g.fillStyle = '#1d1e25'; g.fillRect(632, 46, 632, 338);
  g.font = SANS(13, 600); g.fillStyle = '#9da2b8'; g.fillText('Effect Controls', 648, 64);
  ['Position', 'Scale', 'Rotation', 'Opacity'].forEach((name, i) => {
    const yy = 92 + i * 30, v = 0.5 + 0.42 * Math.sin(t * (0.7 + i * 0.31) + i * 1.9);
    g.font = SANS(12); g.fillStyle = '#7d8299'; g.fillText(name, 648, yy);
    g.fillStyle = '#2c2e3a'; g.fillRect(740, yy - 2, 380, 4); g.fillStyle = '#5b8cff'; g.fillRect(740, yy - 2, 380 * v, 4);
    g.beginPath(); g.arc(740 + 380 * v, yy, 6, 0, 7); g.fillStyle = '#dfe3f2'; g.fill();
    g.font = MONO(12); g.fillStyle = '#b9bed3'; g.fillText((v * 100).toFixed(1), 1140, yy);
    g.fillStyle = accent; g.save(); g.translate(1210, yy); g.rotate(Math.PI / 4); g.fillRect(-4, -4, 8, 8); g.restore();
  });
  // keyframe graph
  const gx = 648, gy = 222, gw = 600, gh = 148;
  g.fillStyle = '#14151b'; g.fillRect(gx, gy, gw, gh); g.strokeStyle = '#262834'; g.lineWidth = 1;
  for (let i = 1; i < 8; i++) { g.beginPath(); g.moveTo(gx + i * gw / 8, gy); g.lineTo(gx + i * gw / 8, gy + gh); g.stroke(); }
  for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(gx, gy + i * gh / 4); g.lineTo(gx + gw, gy + i * gh / 4); g.stroke(); }
  const curve = u => { const s = u * 3, seg = Math.min(2, Math.floor(s)), f = ease.inOutCubic(s - seg), pts = [0.15, 0.85, 0.35, 0.7]; return lerp(pts[seg], pts[seg + 1], f); };
  g.strokeStyle = accent; g.lineWidth = 2.5; g.beginPath();
  for (let i = 0; i <= 80; i++) { const u = i / 80, px = gx + 14 + u * (gw - 28), py = gy + gh - 12 - curve(u) * (gh - 24); i ? g.lineTo(px, py) : g.moveTo(px, py); }
  g.stroke();
  for (let i = 0; i < 4; i++) { const u = i / 3, px = gx + 14 + u * (gw - 28), py = gy + gh - 12 - curve(u) * (gh - 24); g.save(); g.translate(px, py); g.rotate(Math.PI / 4); g.fillStyle = '#fff'; g.fillRect(-5, -5, 10, 10); g.restore(); }
  { const u = (t * 0.33) % 1, px = gx + 14 + u * (gw - 28), py = gy + gh - 12 - curve(u) * (gh - 24); g.beginPath(); g.arc(px, py, 7, 0, 7); g.fillStyle = '#ffe14a'; g.fill(); }
  // tracks
  const ty = 396; g.fillStyle = '#121318'; g.fillRect(0, ty, 1280, H - ty);
  g.font = MONO(11); g.fillStyle = '#5c6178';
  for (let i = 0; i < 24; i++) { const xx = 80 + i * 50; g.fillRect(xx, ty + 14, 1, 8); if (i % 2 === 0) g.fillText(`${i / 2}s`, xx + 4, ty + 10); }
  const colsV = ['#4e7cff', '#7a5cff', '#2fb38a', '#d9862f', '#c94f6d'];
  ['V3', 'V2', 'V1', 'A1', 'A2'].forEach((lab, r) => {
    const ry = ty + 28 + r * 56, rr = rng(seed * 31 + r * 7), audio = r > 2;
    g.fillStyle = '#1a1b22'; g.fillRect(0, ry, 1280, 50); g.fillStyle = '#23242d'; g.fillRect(0, ry, 72, 50);
    g.font = SANS(13, 600); g.fillStyle = '#9da2b8'; g.fillText(lab, 24, ry + 25);
    let cx = 80 + rr() * 60, idx = 0;
    while (cx < 1240) {
      const cw = 70 + rr() * 170, sel = r === 1 && idx === 2;
      const ox = sel ? Math.sin(t * 2.4) * 22 : 0;
      g.fillStyle = audio ? '#2a7a5c' : colsV[Math.floor(rr() * colsV.length)];
      g.globalAlpha = 0.92; g.beginPath(); g.roundRect(cx + ox, ry + 4, cw, 42, 5); g.fill(); g.globalAlpha = 1;
      if (audio) { g.fillStyle = 'rgba(255,255,255,.55)'; for (let b = 4; b < cw - 4; b += 4) { const hh = 4 + rr() * 30; g.fillRect(cx + b, ry + 25 - hh / 2, 2, hh); } }
      else { g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(cx + ox, ry + 4, cw, 12); }
      if (sel) { g.strokeStyle = '#fff'; g.lineWidth = 2.5; g.beginPath(); g.roundRect(cx + ox, ry + 4, cw, 42, 5); g.stroke(); }
      cx += cw + 4 + (rr() < 0.25 ? rr() * 60 : 0); idx++;
    }
  });
  const ph = 80 + ((t * 95) % 1180);
  g.fillStyle = accent; g.fillRect(ph - 1, ty + 4, 2.5, H - ty - 4);
  g.beginPath(); g.moveTo(ph - 8, ty + 2); g.lineTo(ph + 9, ty + 2); g.lineTo(ph, ty + 16); g.closePath(); g.fill();
  cursor(g, [{ t: 0, x: 430, y: 500 }, { t: 0.7, x: 330, y: 505, click: 1 }, { t: 1.5, x: 1010, y: 122, click: 1 }, { t: 2.2, x: 880, y: 300, click: 1 }, { t: 3.0, x: 520, y: 560, click: 1 }, { t: 3.8, x: 430, y: 500 }], t, { loop: 3.8, size: 1.5 });
  g.restore();
}

// ---------------------------------------------------------------------------------------------
// Code editor: file tree, tabs, code that types, a live preview pane with scrubber and a
// filmstrip that fills, and a terminal whose log streams and progress bar advances.
// o: { x, y, w, h, T, typeT, cps, lines, highlight, accent, tabs, files, logs:[{t,text,color}],
//      progress 0..1, frameText, preview: canvas, strip:[{img, t}], s: env.s, radius }
// ---------------------------------------------------------------------------------------------
export function ide(g, o = {}) {
  const { x = 0, y = 0, w = 1920, h = 1080, T = 0, accent = '#ff5a4d', lines = [], logs = [], strip = [], s = 1 } = o;
  const k = w / 1920, H = h / k, R = (o.radius ?? 16) / k;
  g.save(); g.translate(x, y); g.scale(k, k); g.textBaseline = 'middle';
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 60 * s; g.shadowOffsetY = 22 * s;
  g.fillStyle = '#12131a'; g.beginPath(); g.roundRect(0, 0, 1920, H, R); g.fill(); g.shadowColor = 'transparent';
  g.beginPath(); g.roundRect(0, 0, 1920, H, R); g.clip();
  // title bar + tabs
  g.fillStyle = '#1b1c25'; g.fillRect(0, 0, 1920, 46);
  ['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(28 + i * 24, 23, 7, 0, 7); g.fill(); });
  (o.tabs || ['film.js', 'scenes.js', 'captions.js']).forEach((tab, i) => {
    const tx = 290 + i * 190;
    if (i === 0) { g.fillStyle = '#12131a'; g.fillRect(tx, 4, 184, 42); g.fillStyle = accent; g.fillRect(tx, 4, 184, 3); }
    g.font = SANS(17); g.fillStyle = i === 0 ? '#e6e9f5' : '#6b7089'; g.fillText(tab, tx + 22, 26);
  });
  // file tree
  g.fillStyle = '#0e0f15'; g.fillRect(0, 46, 270, H - 46);
  g.font = SANS(14, 600); g.fillStyle = '#5c6178'; g.fillText('EXPLORER', 24, 78);
  (o.files || [['v', 'my-video', 0], ['', 'film.js', 1, 1], ['', 'script.txt', 1], ['v', 'engine', 1], ['', 'core.js', 2], ['', 'transitions.js', 2], ['', 'type.js', 2], ['v', 'assets', 1], ['', 'vo.mp3', 2], ['', 'words.json', 2], ['>', 'out', 1]]).forEach((f, i) => {
    const fy = 112 + i * 32;
    if (f[3]) { g.fillStyle = '#1d1f2b'; g.fillRect(0, fy - 16, 270, 32); }
    g.font = SANS(17); g.fillStyle = f[3] ? '#e6e9f5' : f[0] ? '#9da2b8' : '#7d8299';
    g.fillText((f[0] === 'v' ? '▾ ' : f[0] === '>' ? '▸ ' : '   ') + f[1], 24 + f[2] * 20, fy);
  });
  // terminal
  const th = 190, ty = H - th;
  g.fillStyle = '#0c0d12'; g.fillRect(270, ty, 1650, th); g.fillStyle = '#232533'; g.fillRect(270, ty, 1650, 1.5);
  g.font = SANS(14, 600); g.fillStyle = '#9da2b8'; g.fillText('TERMINAL', 294, ty + 24); g.fillStyle = accent; g.fillRect(294, ty + 38, 76, 2);
  const shown = logs.filter(l => T >= l.t).slice(-3);
  shown.forEach((l, i) => { const a = clamp((T - l.t) / 0.15); g.globalAlpha = a; g.font = MONO(18); g.fillStyle = l.color || '#aab0c6'; g.fillText(l.text, 294, ty + 66 + i * 28); g.globalAlpha = 1; });
  const pr = clamp(o.progress ?? 0), n = 46, bx = 294, by = ty + 160;
  for (let i = 0; i < n; i++) { g.fillStyle = i < Math.round(pr * n) ? accent : '#262836'; g.fillRect(bx + i * 14, by - 8, 10, 16); }
  g.font = MONO(18); g.fillStyle = '#d5d9e8'; g.fillText(`${String(Math.round(pr * 100)).padStart(3, ' ')}%   ${o.frameText || ''}`, bx + n * 14 + 16, by);
  // preview pane
  const px = 1920 - 470; g.fillStyle = '#101118'; g.fillRect(px, 46, 470, ty - 46); g.fillStyle = '#232533'; g.fillRect(px, 46, 1.5, ty - 46);
  g.font = SANS(14, 600); g.fillStyle = '#5c6178'; g.fillText('PREVIEW', px + 24, 78);
  g.fillStyle = '#000'; g.fillRect(px + 24, 100, 422, 237); if (o.preview) g.drawImage(o.preview, px + 24, 100, 422, 237);
  g.strokeStyle = '#2c2e3c'; g.lineWidth = 1.5; g.strokeRect(px + 24, 100, 422, 237);
  g.fillStyle = '#262836'; g.fillRect(px + 24, 356, 422, 5); g.fillStyle = accent; g.fillRect(px + 24, 356, 422 * pr, 5);
  g.beginPath(); g.arc(px + 24 + 422 * pr, 358.5, 8, 0, 7); g.fillStyle = '#fff'; g.fill();
  strip.forEach((f, i) => {
    const u = prog(T, f.t, 0.3); if (u <= 0 || !f.img) return; const sc = ease.outBack(u), cx = px + 24 + 49 + i * 108, cy = 414;
    g.save(); g.translate(cx, cy); g.scale(sc, sc); g.drawImage(f.img, -49, -27.5, 98, 55); g.strokeStyle = '#fff'; g.lineWidth = 2; g.strokeRect(-49, -27.5, 98, 55); g.restore();
  });
  // editor
  g.save(); g.beginPath(); g.rect(270, 46, px - 270, ty - 46); g.clip();
  drawCode(g, lines, o.typeT ?? T, { x: 360, y: 98, size: o.codeSize || 27, lineH: (o.codeSize || 27) * 1.42, cps: o.cps || 22, highlight: o.highlight ?? -1, highlightColor: o.highlightColor || 'rgba(255,90,77,0.22)', w: px - 270 });
  g.restore();
  g.restore();
}

// ---------------------------------------------------------------------------------------------
// Messaging app, portrait (draw into a 720x1560 screen). Built like the real thing: status bar,
// header with avatar, message history with timestamps, a keyboard whose keys light as each
// letter is typed, a send button that depresses, the bubble that flies up from the input field,
// and a delivery receipt. o: { w, h, T, accent, name, history:[{me,text,time}],
//   draft, typeAt, cps, sendAt, deliveredAt,      // sender side
//   incoming:{ text, at } }                       // receiver side
// ---------------------------------------------------------------------------------------------
export function chat(g, o = {}) {
  const { x = 0, y = 0, w = 720, h = 1560, T = 0, accent = '#2f7bff', name = 'Maya', history = [] } = o;
  const k = w / 720, H = h / k;
  g.save(); g.translate(x, y); g.scale(k, k); g.textBaseline = 'middle';
  g.beginPath(); g.rect(0, 0, 720, H); g.clip();
  g.fillStyle = '#0b0c10'; g.fillRect(0, 0, 720, H);
  // status bar
  g.font = SANS(28, 600); g.fillStyle = '#fff'; g.textAlign = 'left'; g.fillText(o.clock || '16:19', 54, 58);
  for (let i = 0; i < 4; i++) { g.fillStyle = i < 3 ? '#fff' : '#555a66'; g.fillRect(520 + i * 11, 68 - (i + 1) * 6, 7, (i + 1) * 6); }
  g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.roundRect(606, 46, 52, 25, 7); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(610, 50, 32, 17, 4); g.fill(); g.fillRect(661, 54, 4, 9);
  g.fillStyle = '#000'; g.beginPath(); g.roundRect(260, 34, 200, 52, 26); g.fill();           // camera island
  // header
  g.fillStyle = '#12141a'; g.fillRect(0, 104, 720, 116); g.fillStyle = '#20232c'; g.fillRect(0, 219, 720, 1.5);
  g.strokeStyle = accent; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(52, 144); g.lineTo(34, 162); g.lineTo(52, 180); g.stroke();
  const av = g.createLinearGradient(86, 122, 166, 202); av.addColorStop(0, '#ff9a6b'); av.addColorStop(1, '#d94f8a');
  g.fillStyle = av; g.beginPath(); g.arc(126, 162, 40, 0, 7); g.fill();
  g.font = SANS(34, 600); g.fillStyle = '#fff'; g.textAlign = 'center'; g.fillText(name[0], 126, 164); g.textAlign = 'left';
  g.font = SANS(32, 600); g.fillText(name, 186, 148);
  const typingThem = o.themTyping && T >= o.themTyping[0] && T < o.themTyping[1];
  g.font = SANS(22); g.fillStyle = typingThem ? accent : '#7d8394'; g.fillText(typingThem ? 'typing…' : 'online', 186, 186);
  g.fillStyle = '#35d07f'; g.beginPath(); g.arc(156, 192, 9, 0, 7); g.fill(); g.strokeStyle = '#12141a'; g.lineWidth = 4; g.stroke();
  // geometry of the lower area
  const sender = o.draft != null, kbH = sender ? 470 : 0, inY = H - kbH - 108;
  // bubbles
  const bubble = (text, me, by, alpha = 1, sc = 1, sub) => {
    g.font = SANS(30); const tw = Math.min(g.measureText(text).width, 440), bw = tw + 52, bh = 74, bx = me ? 720 - 34 - bw : 34;
    g.save(); g.globalAlpha = alpha; g.translate(bx + (me ? bw : 0), by + bh / 2); g.scale(sc, sc); g.translate(-(bx + (me ? bw : 0)), -(by + bh / 2));
    g.fillStyle = me ? accent : '#22252e'; g.beginPath(); g.roundRect(bx, by, bw, bh, 34); g.fill();
    g.fillStyle = '#fff'; g.fillText(text, bx + 26, by + bh / 2 + 1);
    if (sub) { g.font = SANS(20); g.fillStyle = '#7d8394'; g.textAlign = me ? 'right' : 'left'; g.fillText(sub, me ? 720 - 40 : 40, by + bh + 22); g.textAlign = 'left'; }
    g.restore(); return bh;
  };
  const sent = sender && o.sendAt != null && T >= o.sendAt, got = o.incoming && T >= o.incoming.at;
  const rise = sent ? ease.outCubic(prog(T, o.sendAt, 0.38)) : got ? ease.outCubic(prog(T, o.incoming.at, 0.3)) : 0;
  let by = 268 - rise * 0;
  g.font = SANS(20); g.fillStyle = '#5c6274'; g.textAlign = 'center'; g.fillText('Today', 360, by - 14); g.textAlign = 'left';
  history.forEach(m => { bubble(m.text, m.me, by, 1, 1, m.time); by += 122; });
  if (sent) { // the new bubble flies from the input field up into the thread
    const fy = lerp(inY + 6, by, rise), delivered = o.deliveredAt != null && T >= o.deliveredAt;
    bubble(o.draft, true, fy, 1, 1, rise > 0.95 ? (delivered ? 'Delivered ✓✓' : 'Sending…') : null);
  }
  if (got) bubble(o.incoming.text, false, by, clamp(rise * 3), lerp(0.4, 1, ease.outBack(prog(T, o.incoming.at, 0.34))), rise > 0.9 ? 'now' : null);
  // input row
  g.fillStyle = '#12141a'; g.fillRect(0, inY - 14, 720, H - inY + 14);
  g.fillStyle = '#1c1f27'; g.beginPath(); g.roundRect(28, inY, 560, 84, 42); g.fill();
  const n = sender ? clamp(Math.floor((T - (o.typeAt || 0)) * (o.cps || 16)), 0, o.draft.length) : 0;
  const shownText = sent ? '' : sender ? o.draft.slice(0, n) : '';
  g.font = SANS(30);
  if (shownText) { g.fillStyle = '#fff'; g.fillText(shownText, 62, inY + 43); } else { g.fillStyle = '#5c6274'; g.fillText('Message', 62, inY + 43); }
  if (sender && !sent && Math.floor(T * 2.6) % 2 === 0) { g.fillStyle = accent; g.fillRect(62 + g.measureText(shownText).width + 4, inY + 22, 3, 42); }
  const press = sender && o.sendAt != null ? 1 - 0.16 * Math.max(0, 1 - Math.abs(T - o.sendAt) / 0.12) : 1;
  const ready = sender && n >= o.draft.length && !sent;
  g.save(); g.translate(646, inY + 42); g.scale(press, press);
  g.fillStyle = ready || (sent && T < o.sendAt + 0.2) ? accent : '#2a2e39'; g.beginPath(); g.arc(0, 0, 42, 0, 7); g.fill();
  g.strokeStyle = '#fff'; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(0, 18); g.lineTo(0, -18); g.moveTo(-15, -3); g.lineTo(0, -18); g.lineTo(15, -3); g.stroke(); g.restore();
  if (sender && o.sendAt != null && T >= o.sendAt && T < o.sendAt + 0.45) { const r = (T - o.sendAt) / 0.45; g.strokeStyle = `rgba(255,255,255,${0.7 * (1 - r)})`; g.lineWidth = 5; g.beginPath(); g.arc(646, inY + 42, 42 + 60 * ease.outCubic(r), 0, 7); g.stroke(); }
  // keyboard
  if (sender) {
    const ky = H - kbH + 6, rowsK = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'], cur = !sent && n > 0 && n <= o.draft.length && (T - (o.typeAt || 0)) * (o.cps || 16) - n < 0.75 ? o.draft[n - 1].toLowerCase() : '';
    g.fillStyle = '#1a1c23'; g.fillRect(0, ky - 6, 720, kbH);
    rowsK.forEach((row, ri) => {
      const kw = 62, gap = 8, total = row.length * (kw + gap) - gap, x0 = (720 - total) / 2;
      [...row].forEach((ch, ci) => {
        const kx = x0 + ci * (kw + gap), kyy = ky + 14 + ri * 98, hit = ch === cur;
        g.fillStyle = hit ? accent : '#3a3e4b'; g.beginPath(); g.roundRect(kx, kyy - (hit ? 6 : 0), kw, 82, 11); g.fill();
        g.font = SANS(32); g.fillStyle = '#fff'; g.textAlign = 'center'; g.fillText(ch, kx + kw / 2, kyy + 40 - (hit ? 6 : 0)); g.textAlign = 'left';
      });
    });
    const sy = ky + 14 + 3 * 98, spaceHit = cur === ' ';
    g.fillStyle = '#2a2d37'; g.beginPath(); g.roundRect(24, sy, 150, 82, 11); g.fill(); g.beginPath(); g.roundRect(546, sy, 150, 82, 11); g.fill();
    g.fillStyle = spaceHit ? accent : '#3a3e4b'; g.beginPath(); g.roundRect(184, sy, 352, 82, 11); g.fill();
    g.font = SANS(24); g.fillStyle = '#c9cede'; g.textAlign = 'center'; g.fillText('123', 99, sy + 42); g.fillText('space', 360, sy + 42); g.fillText('return', 621, sy + 42); g.textAlign = 'left';
  }
  g.fillStyle = '#fff'; g.globalAlpha = 0.85; g.beginPath(); g.roundRect(250, H - 22, 220, 8, 4); g.fill();   // home bar
  g.restore();
}

// Small heads-up panel that lists packets as they pass (sequence, size, hop, time). Real-looking
// telemetry is cheap proof that something is actually happening. o: { x, y, w, T, t0, rows, accent, hop }
export function packetLog(g, o = {}) {
  const { x = 0, y = 0, w = 520, T = 0, t0 = 0, rows = 6, accent = '#4aa8ff', hop = 'router' } = o;
  const k = w / 520; g.save(); g.translate(x, y); g.scale(k, k); g.textBaseline = 'middle';
  g.fillStyle = 'rgba(8,10,16,0.72)'; g.beginPath(); g.roundRect(0, 0, 520, 60 + rows * 34, 14); g.fill();
  g.font = MONO(17); g.fillStyle = '#6f7690'; g.fillText('SEQ   BYTES   HOP          T+ms', 22, 30);
  g.fillStyle = '#262a38'; g.fillRect(18, 48, 484, 1.5);
  const first = Math.max(0, Math.floor((T - t0) * 14));
  for (let i = 0; i < rows; i++) {
    const seq = first + i, a = clamp((T - t0) * 14 - seq + rows);
    const r = rng(seq * 13 + 5), bytes = 1200 + Math.floor(r() * 260);
    g.globalAlpha = clamp(a) * (1 - i * 0.1); g.fillStyle = i === 0 ? accent : '#c3c8da';
    g.fillText(`${String(seq % 48).padStart(3, '0')}   ${bytes}    ${hop.padEnd(11, ' ')}  ${(o.ms ?? 0).toFixed(1).padStart(5, ' ')}`, 22, 72 + (rows - 1 - i) * 34);
  }
  g.restore();
}
