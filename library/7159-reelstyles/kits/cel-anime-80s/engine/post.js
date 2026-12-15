// =====================================================================
//  engine/post.js: videotape + CRT pass. Deterministic (seeded by frame number), restrained:
//  bloom (bright pass, two widths, warm halation), chroma bleed, scanlines, grille, vignette, faint noise,
//  tracking-noise bursts, flash cuts, then subtitles on top of the grade.
// =====================================================================
let _b1, _b2, _ch, _noise, _scan, _vig, _cb;
// TAPE: how hard the videotape shows. The default is the 16:9 sample's; templates/story-v.js sets TAPE_STRONG so the grade reads on
// a phone (owner art review 12-11: scanlines, chroma bleed and noise were too faint, the film read as a clean digital cartoon).
//   scan: scanline darkness · noise: grain · bleed: R/B channel offset px · smear: low-res colour smear (chroma bleed) · head: head-switch band at the bottom · wob: line wobble px
const TAPE = { scan: 0.2, noise: 0.045, bleed: 2.5, smear: 0, head: 0, wob: 0 };
const TAPE_STRONG = { scan: 0.32, noise: 0.11, bleed: 5, smear: 0.42, head: 1, wob: 1.6 };
function mk(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function initPost() {
  if (_b1) return;
  const bw = W >= H ? 480 : 270, bv = W >= H ? 120 : 68;   // bloom buffers keep the frame's aspect
  _b1 = mk(bw, Math.round(bw * H / W)); _b2 = mk(bv, Math.round(bv * H / W)); _ch = mk(W, H);
  _noise = mk(256, 256); const nc = _noise.getContext('2d'), id = nc.createImageData(256, 256), r = RNG(5);
  for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  nc.putImageData(id, 0, 0);
  _scan = mk(4, 4); const sc = _scan.getContext('2d'); sc.fillStyle = `rgba(0,0,0,${TAPE.scan})`; sc.fillRect(0, 2, 4, 2); sc.fillStyle = `rgba(255,255,255,${TAPE.scan * 0.15})`; sc.fillRect(0, 0, 4, 1);
  _cb = mk(Math.round(W / 6), Math.round(H / 2));
  _vig = mk(W, H); const vc = _vig.getContext('2d'), g = vc.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.02);
  g.addColorStop(0, 'rgba(8,4,24,0)'); g.addColorStop(1, 'rgba(8,4,24,0.62)'); vc.fillStyle = g; vc.fillRect(0, 0, W, H);
}
function POST(t) {
  initPost();
  const c = ctx, fr = Math.floor(t * FPS + 1e-6), rn = RNG(fr + 101);
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  // 1. bloom: bright pass at two widths; the wide one is tinted warm (halation)
  const b1 = _b1.getContext('2d'), b2 = _b2.getContext('2d');
  b1.filter = 'brightness(0.62) contrast(2.6) saturate(1.6) blur(5px)'; b1.clearRect(0, 0, _b1.width, _b1.height); b1.drawImage(c.canvas, 0, 0, _b1.width, _b1.height); b1.filter = 'none';
  b2.filter = 'brightness(0.62) contrast(2.4) saturate(1.5) blur(4px)'; b2.clearRect(0, 0, _b2.width, _b2.height); b2.drawImage(c.canvas, 0, 0, _b2.width, _b2.height); b2.filter = 'none';
  c.save(); c.globalCompositeOperation = 'lighter';
  c.globalAlpha = 0.55; c.drawImage(_b1, 0, 0, W, H);
  c.globalAlpha = 0.4; c.drawImage(_b2, 0, 0, W, H);
  c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0; c.restore();
  // 2. tape: chroma bleed (red right, blue left) + tracking glitch slices
  const k = _ch.getContext('2d'); k.globalCompositeOperation = 'source-over'; k.drawImage(c.canvas, 0, 0);
  let gl = 0; for (const [g0, gd] of GLITCHES) if (t >= g0 && t < g0 + gd) gl = Math.max(gl, 1 - (t - g0) / gd);
  c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  const hop = gl ? Math.round((rn() - 0.5) * 40 * gl) : 0;
  const chan = (col, dx) => {
    const tmp = (chan._t = chan._t || mk(W, H)), x = tmp.getContext('2d');
    x.globalCompositeOperation = 'source-over'; x.drawImage(_ch, 0, 0);
    x.globalCompositeOperation = 'multiply'; x.fillStyle = col; x.fillRect(0, 0, W, H);
    c.globalCompositeOperation = 'lighter'; c.drawImage(tmp, dx, hop);
  };
  chan('#ff0000', TAPE.bleed + gl * 12); chan('#00ff00', 0); chan('#0000ff', -TAPE.bleed - gl * 12);
  c.globalCompositeOperation = 'source-over';
  if (TAPE.smear) {   // chroma bleed: colour smeared sideways at a sixth of the width, laid back as colour only
    const cb = _cb.getContext('2d'); cb.drawImage(_ch, 0, 0, _cb.width, _cb.height);
    c.save(); c.globalCompositeOperation = 'color'; c.globalAlpha = TAPE.smear; c.imageSmoothingEnabled = true; c.drawImage(_cb, 4, 0, W, H); c.restore();
  }
  if (TAPE.wob) { for (let y = 0; y < H; y += 96) { const dx = Math.round(Math.sin(fr * 0.7 + y * 0.013) * TAPE.wob); if (dx) c.drawImage(c.canvas, 0, y, W, 96, dx, y, W, 96); } }
  c.globalCompositeOperation = 'source-over';
  if (gl) for (let i = 0; i < 7; i++) {   // tearing slices
    const y = Math.floor(rn() * H), h = 10 + Math.floor(rn() * 60), dx = Math.round((rn() - 0.5) * 220 * gl);
    c.drawImage(_ch, 0, y, W, h, dx, y, W, h);
    c.fillStyle = `rgba(255,255,255,${0.12 * gl})`; c.fillRect(0, y, W, 2);
  }
  // 3. scanlines, noise, vignette
  c.fillStyle = c.createPattern(_scan, 'repeat'); c.fillRect(0, 0, W, H);
  c.globalAlpha = TAPE.noise + gl * 0.12; c.globalCompositeOperation = 'overlay';
  c.drawImage(_noise, Math.floor(rn() * 256) - 256, Math.floor(rn() * 256) - 256, 1024, 1024); c.drawImage(_noise, 600 - Math.floor(rn() * 200), 300, 1024, 1024);
  c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.drawImage(_vig, 0, 0);
  if (TAPE.head) {   // head-switching noise: a thin torn band at the very bottom, as on a replayed tape
    const hy = H - 14 - Math.floor(rn() * 6); c.drawImage(c.canvas, 0, hy, W, H - hy, 18 + Math.floor(rn() * 14), hy, W, H - hy);
    c.globalAlpha = 0.25; c.drawImage(_noise, Math.floor(rn() * 200), 0, 256, 8, 0, hy, W, H - hy); c.globalAlpha = 1;
  }
  // 4. white flash cuts
  for (const [f0, fd] of FLASHES) if (t >= f0 && t < f0 + fd) { c.fillStyle = `rgba(255,248,235,${1 - (t - f0) / fd})`; c.fillRect(0, 0, W, H); }
  if (typeof storyOverlay === 'function' && !(typeof END !== 'undefined' && END && t >= END.t0)) storyOverlay(t);   // engine/story.js: cut pops, time card, word subtitles
  // 5. subtitles: composited after the grade, one line at a time, always inside the frame
  for (const s of SUBS) if (t >= s.t0 && t < s.t1) {
    // vertical (engine/safe.js): the subtitle sits on a dark tape plate above the tracked hero's head in the label band
    // (x 108-918), complete from its first frame (no fade in); s.free keeps the SUBBOX place
    const auto = H > W && !s.free && typeof LAYOUT !== 'undefined';
    if (!auto) {
      c.globalAlpha = Math.min(1, (t - s.t0) / 0.12, (s.t1 - t) / 0.12);
      fitText(s.text, SUBBOX.x, SUBBOX.y, { size: SUBBOX.size, maxW: SUBBOX.maxW, stroke: '#150a2e', sw: 12, fill: '#fff0b8' });
      c.globalAlpha = 1; continue;
    }
    const maxW = Math.min(SUBBOX.maxW, VSAFE.lx1 - VSAFE.lx0 - 70);
    c.font = `${SUBBOX.size}px ${FONT}`; const size = Math.max(MINPX, Math.min(SUBBOX.size, Math.floor(SUBBOX.size * maxW / c.measureText(s.text).width)));
    c.font = `${size}px ${FONT}`; const pw = c.measureText(s.text).width + 64, ph = size * 1.55;
    const sx = (VSAFE.lx0 + VSAFE.lx1) / 2, sy = labelY(ph), pop = 1 + 0.05 * Math.max(0, 1 - (t - s.t0) / 0.15) * Math.sin((t - s.t0) * 40);
    c.save(); c.translate(sx, sy); c.scale(pop, pop);
    c.fillStyle = 'rgba(14,8,40,0.78)'; c.strokeStyle = PAL.cyan; c.lineWidth = 4; c.beginPath(); c.roundRect(-pw / 2, -ph / 2, pw, ph, 14); c.fill(); c.stroke();
    fitText(s.text, 0, 3, { size, maxW, stroke: '#150a2e', sw: 10, fill: '#fff0b8' });
    c.restore();
    LAYOUT.push({ kind: 'label', name: s.text, x0: sx - pw / 2, y0: sy - ph / 2, x1: sx + pw / 2, y1: sy + ph / 2 });
  }
}
