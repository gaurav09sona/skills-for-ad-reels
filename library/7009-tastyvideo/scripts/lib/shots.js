// shots.js: the film engine. Turns a shot list into the page contract the render tools expect:
//   window.DUR, window.render(t), window.READY, window.EV (sound/cue events), window.TEXTS(t) (on-screen text boxes).
// Load after util.js, motion.js, camera.js, kit.js, paint.js, transitions.js.
//
//   SHOTS.film({
//     width: 1920, height: 1080,          // canvas size (transitions.js assumes 1920x1080)
//     bpm: 96,                            // optional beat grid: a shot may give `beats` instead of `dur`
//     canvas: document.getElementById('c'),
//     fonts: [{ family: 'Inter-700', url: 'fonts/Inter-700.woff2' }],   // optional, self-hosted
//     images: ['img/hero.png'],           // optional; available as IMG[src] in draw()
//     shots: [
//       { id: 'open', dur: 3.0, draw(c, lt, t, s) {...}, texts(lt) { return [{ id, text, x0, y0, x1, y1 }]; },
//         events: [{ at: 0.4, type: 'whoosh' }] },
//       { id: 'turn', beats: 8, enter: { type: 'iris', dur: 0.5, cx: 960, cy: 540, shock: true }, draw(c, lt, t, s) {...} },
//     ],
//     overlay(c, t) {},                   // optional: drawn on top of everything (captions, grain-free UI)
//   });
//
// Rules that keep it reliable:
//   - Deterministic: draw() may only depend on (lt, t). Seeded randomness only (U.rng(seed), U.hash), no Date.now(), no
//     state carried between frames. Any frame renders alone, in any order, in any worker.
//   - During a transition the PREVIOUS shot keeps running past its end (lt > dur), so camera pushes stay live.
//   - `enter.shock: true` adds a small beat accent: both layers scale 1.03 -> 1.0 over 0.33 s from the cut.
//   - Each shot's events are shifted to global time and exported as window.EV for the mixer.
(() => {
const SH = window.SHOTS = {};
SH.film = (cfg) => {
  const W = cfg.width || 1920, H = cfg.height || 1080;
  const cv = cfg.canvas || document.querySelector('canvas');
  cv.width = W; cv.height = H;
  if (U.setStage) U.setStage(W, H);
  const ctx = cv.getContext('2d');
  const beat = cfg.bpm ? 60 / cfg.bpm : null;
  let acc = 0;
  const shots = cfg.shots.map((s, i) => {
    const dur = s.dur != null ? s.dur : (s.beats != null && beat ? s.beats * beat : null);
    if (!(dur > 0)) throw new Error(`shot ${s.id || i}: give dur (seconds) or beats (with cfg.bpm)`);
    const o = { ...s, i, t0: acc, t1: acc + dur, dur };
    acc += dur; return o;
  });
  window.DUR = cfg.duration || acc;
  window.SHOT_LIST = shots.map(s => ({ id: s.id, t0: s.t0, t1: s.t1, enter: s.enter ? s.enter.type : null, enterDur: s.enter ? s.enter.dur || 0.5 : 0 }));
  window.EV = shots.flatMap(s => (s.events || []).map(e => ({ ...e, t: +(s.t0 + e.at).toFixed(4), shot: s.id })))
    .concat(cfg.events || []).sort((a, b) => a.t - b.t);
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const A = mk(), B = mk(), TMP = mk();
  const IMG = window.IMG = {};
  const shotAt = t => { let k = 0; while (k < shots.length - 1 && t >= shots[k + 1].t0) k++; return shots[k]; };
  const paint = (cnv, s, t) => {
    const g = cnv.getContext('2d'); g.reset(); g.fillStyle = cfg.background || '#000'; g.fillRect(0, 0, W, H);
    s.draw(g, t - s.t0, t, s); return cnv;
  };
  const shockScale = (s, t) => {
    if (!s.enter || !s.enter.shock) return 1;
    const q = U.clamp((t - s.t0) / 0.33); return 1 + 0.03 * (1 - MO.smooth(q));
  };
  window.render = (t) => {
    t = Math.max(0, Math.min(t, window.DUR - 1e-6));
    const s = shotAt(t), prev = shots[s.i - 1], en = s.enter, td = en ? en.dur || 0.5 : 0;
    ctx.reset();
    const k = shockScale(s, t);
    if (k !== 1) { ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-W / 2, -H / 2); }
    if (prev && en && t < s.t0 + td) {
      const p = U.clamp((t - s.t0) / td);
      paint(A, prev, t); paint(B, s, t);
      const fn = window.TRANSITIONS[en.type];
      if (!fn) throw new Error(`unknown transition "${en.type}" (see lib/transitions.js)`);
      fn(ctx, A, B, p, { ...en, W, H, t, lt: t - s.t0, id: s.id, tmp: TMP, IMG });
    } else {
      ctx.fillStyle = cfg.background || '#000'; ctx.fillRect(0, 0, W, H);
      s.draw(ctx, t - s.t0, t, s);
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (cfg.overlay) cfg.overlay(ctx, t);
  };
  window.TEXTS = (t) => {
    const s = shotAt(t), out = [];
    if (s.texts) for (const x of s.texts(t - s.t0) || []) out.push({ ...x, id: `${s.id}:${x.id}` });
    if (cfg.texts) for (const x of cfg.texts(t) || []) out.push(x);
    return out;
  };
  (async () => {
    try {
      await Promise.all((cfg.images || []).map(src => new Promise((res, rej) => { const im = new Image(); im.onload = () => { IMG[src] = im; res(); }; im.onerror = () => rej(new Error('image failed: ' + src)); im.src = src; })));
      window.FONT_FACES = (window.FONT_FACES || []).concat(cfg.fonts || []);
      for (const f of (cfg.fonts || [])) { const ff = new FontFace(f.family, `url(${f.url})`, f.desc || {}); await ff.load(); document.fonts.add(ff); }
      await document.fonts.ready;
      for (const s of shots) if (s.init) await s.init(IMG);
      window.render(0);
      window.READY = true;
    } catch (e) { console.error('film boot failed: ' + (e && e.message || e)); throw e; }
  })();
  return { shots, W, H };
};

// Preview helper for a normal browser: scrub bar + play button (hidden when ?render is in the URL).
SH.preview = () => {
  if (/render/.test(location.search) || navigator.webdriver) return;
  const ui = document.createElement('div');
  ui.style.cssText = 'position:fixed;left:8px;bottom:8px;color:#ddd;font:12px monospace;z-index:9';
  ui.innerHTML = '<input type="range" min="0" step="0.0417" value="0" style="width:600px"> <span></span> <button>play</button>';
  document.body.appendChild(ui);
  const [r, sp, b] = ui.children; let playing = false, t0 = 0, s0 = 0;
  const show = t => { r.max = window.DUR; r.value = t; sp.textContent = t.toFixed(2) + 's'; window.render(t); };
  r.oninput = () => show(+r.value);
  b.onclick = () => { playing = !playing; t0 = performance.now(); s0 = +r.value; b.textContent = playing ? 'pause' : 'play'; };
  const loop = () => { if (playing) { let t = s0 + (performance.now() - t0) / 1000; if (t >= window.DUR) { t = 0; t0 = performance.now(); s0 = 0; } show(t); } requestAnimationFrame(loop); };
  const wait = () => window.READY ? (show(0), loop()) : setTimeout(wait, 50); wait();
};
})();
