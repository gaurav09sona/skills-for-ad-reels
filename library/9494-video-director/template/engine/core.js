// core.js — timeline, easing, deterministic helpers, and the Film compositor.
// Rule of the engine: every pixel depends only on time T. No timers, no Math.random, no state
// carried between frames. That is what makes a preview frame identical to the final frame.
import { drawCaption } from './type.js';

export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const prog = (t, t0, d) => clamp((t - t0) / d);
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

export const ease = {
  linear: t => t,
  inQuad: t => t * t,
  outQuad: t => 1 - (1 - t) * (1 - t),
  inCubic: t => t * t * t,
  outCubic: t => 1 - Math.pow(1 - t, 3),
  inOutCubic: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  inQuint: t => t ** 5,
  outQuint: t => 1 - (1 - t) ** 5,
  inOutQuint: t => (t < 0.5 ? 16 * t ** 5 : 1 - (-2 * t + 2) ** 5 / 2),
  inExpo: t => (t <= 0 ? 0 : 2 ** (10 * t - 10)),
  outExpo: t => (t >= 1 ? 1 : 1 - 2 ** (-10 * t)),
  outBack: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2; },
};
// Graph-editor curves. bezier(x1, y1, x2, y2) is the same curve as an After Effects / CSS speed
// graph: x1 = how long the move hesitates before leaving ("outgoing influence"), 1 - x2 = how long
// it takes to settle ("incoming influence").
ease.bezier = (x1, y1, x2, y2) => t => {
  if (t <= 0) return 0; if (t >= 1) return 1;
  const f = (a, b, u) => 3 * a * u * (1 - u) * (1 - u) + 3 * b * u * u * (1 - u) + u * u * u;
  let lo = 0, hi = 1, u = t;
  for (let i = 0; i < 22; i++) { const x = f(x1, x2, u); if (x < t) lo = u; else hi = u; u = (lo + hi) / 2; }
  return f(y1, y2, u);
};
// flow: the speed graph of a "flow edit". Almost still at both ends, a steep spike in the middle:
// the move hides inside the tails of both shots and the swap happens at top speed, under blur.
ease.flow = ease.bezier(0.78, 0, 0.14, 1);
ease.snap = ease.bezier(0.9, 0, 0.06, 1);      // harder: for whips
ease.glide = ease.bezier(0.55, 0, 0.2, 1);     // softer: for reveals that are themselves the motion
ease.settle = ease.bezier(0.08, 0.82, 0.17, 1); // arrives fast, takes a long time to come to rest

// Seeded random (mulberry32). Use this instead of Math.random, always.
export function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Smooth -1..1 wobble for "handheld" life on cameras and floating cards.
export function drift(t, seed = 0, speed = 1) {
  return (Math.sin(t * speed * 1.3 + seed * 12.9) + Math.sin(t * speed * 2.1 + seed * 78.2) * 0.5 +
    Math.sin(t * speed * 0.7 + seed * 3.3) * 0.8) / 2.3;
}

// Voiceover word clock. words.json comes from tools/words.py.
export async function loadWords(url) {
  let data = { duration: 0, words: [] };
  try { const r = await fetch(url); if (r.ok) data = await r.json(); } catch (e) { /* no VO yet */ }
  const norm = s => s.toLowerCase().replace(/[^a-z0-9']/g, '');
  const find = (w, n = 0) => data.words.filter(x => norm(x.w) === norm(w))[n];
  const miss = (w, n, fb) => {
    if (fb !== undefined) return fb;
    throw new Error(`word "${w}" #${n} not in words.json. Have: ${data.words.map(x => x.w).join(' ')}`);
  };
  return {
    duration: data.duration, all: data.words,
    t: (w, n = 0, fb) => { const x = find(w, n); return x ? x.t0 : miss(w, n, fb); },   // word start
    end: (w, n = 0, fb) => { const x = find(w, n); return x ? x.t1 : miss(w, n, fb); }, // word end
  };
}

function makeCanvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

export class Film {
  constructor(o = {}) {
    this.W = o.width || 1920; this.H = o.height || 1080; this.fps = o.fps || 30;
    this.duration = o.duration || 10;
    this.look = Object.assign({ vignette: 0.4, grain: 0.05 }, o.look);
    this.fonts = Object.assign({
      thin: s => `600 ${s}px "Segoe UI", "Inter", system-ui, sans-serif`,
      key: s => `${s}px "Anton", Impact, "Arial Narrow Bold", sans-serif`,
      mono: s => `${s}px "Cascadia Mono", Consolas, monospace`,
    }, o.fonts);
    this.scenes = []; this.trs = {}; this.pinned = []; this.cues = [];
    this.s = 0; this.setScale(o.scale || 1);
  }

  // scene: { id, start, draw(g, t, env), captions?:[], portal?(env), blur?(t) }
  scene(def) { this.scenes.push(def); this.scenes.sort((a, b) => a.start - b.start); return this; }
  // transition INTO scene `toId` (window is placed around that scene's start time)
  transition(toId, tr) { this.trs[toId] = Object.assign({ dur: 0.5, lead: 0.5, samples: 14, shutter: 1.2 }, tr); return this; }
  // caption that lives above scenes and survives cuts (an "anchor" across a transition)
  pin(c) { this.pinned.push(c); return this; }
  sfx(t, name, gain = 1) { this.cues.push({ t, name, gain }); return this; }

  allCues() {
    const out = [...this.cues];
    for (const sc of this.scenes) {
      const tr = this.trs[sc.id];
      if (tr && tr.sfx) out.push({ t: Math.max(0, sc.start - tr.dur * tr.lead - 0.05), name: tr.sfx, gain: tr.gain ?? 0.9 });
      for (const c of sc.captions || []) {
        if (c.sfx) out.push({ t: c.t, name: c.sfx, gain: c.gain ?? 0.8 });
        if (c.strike != null && c.strikeSfx !== false) out.push({ t: c.strike, name: 'swish', gain: 0.6 });
      }
    }
    for (const c of this.pinned) if (c.sfx) out.push({ t: c.t, name: c.sfx, gain: c.gain ?? 0.8 });
    return out.filter(c => c.t < this.duration).sort((a, b) => a.t - b.t);
  }

  setScale(s) {
    if (s === this.s) return;
    this.s = s; this.pw = Math.round(this.W * s); this.ph = Math.round(this.H * s);
    this.final = makeCanvas(this.pw, this.ph); this.fg = this.final.getContext('2d');
    this.tmp = makeCanvas(this.pw, this.ph); this.tg = this.tmp.getContext('2d');
    for (const sc of this.scenes) { sc._buf = null; sc._T = null; }
    this._grain = null;
  }

  env(T) { return { film: this, W: this.W, H: this.H, s: this.s, T, fps: this.fps }; }

  _drawScene(sc, g, T) {
    const env = this.env(T);
    g.setTransform(this.s, 0, 0, this.s, 0, 0);
    g.globalAlpha = 1; g.filter = 'none'; g.globalCompositeOperation = 'source-over';
    g.clearRect(0, 0, this.W, this.H);
    g.save(); sc.draw(g, T - sc.start, env); g.restore();
    for (const c of sc.captions || []) drawCaption(g, c, T, env);
  }

  // Rendered canvas of a scene at absolute time T. Scenes may call this on OTHER scenes
  // (e.g. to show the next scene live on a monitor before diving into it).
  buffer(id, T) {
    const sc = typeof id === 'string' ? this.scenes.find(x => x.id === id) : id;
    if (!sc) throw new Error('no scene ' + id);
    if (!sc._buf) { sc._buf = makeCanvas(this.pw, this.ph); sc._g = sc._buf.getContext('2d'); sc._T = null; }
    if (sc._T === T) return sc._buf;
    sc._T = T;
    const n = sc.blur ? Math.round(sc.blur(T - sc.start)) : 1;
    if (n > 1) { // in-scene camera motion blur: average n sub-frames across the shutter
      if (!sc._sub) { sc._sub = makeCanvas(this.pw, this.ph); sc._sg = sc._sub.getContext('2d'); }
      if (sc._sub.width !== this.pw) { sc._sub.width = this.pw; sc._sub.height = this.ph; }
      const g = sc._g; const sh = (sc.shutter ?? 0.7) / this.fps;
      for (let i = 0; i < n; i++) {
        this._drawScene(sc, sc._sg, T + (i / (n - 1) - 0.5) * sh);
        g.setTransform(1, 0, 0, 1, 0, 0); g.filter = 'none'; g.globalAlpha = 1 / (i + 1);
        if (i === 0) g.clearRect(0, 0, this.pw, this.ph);
        g.drawImage(sc._sub, 0, 0);
      }
      g.globalAlpha = 1;
    } else this._drawScene(sc, sc._g, T);
    return sc._buf;
  }

  activeTransition(T) {
    for (let j = 1; j < this.scenes.length; j++) {
      const B = this.scenes[j], tr = this.trs[B.id];
      if (!tr) continue;
      const t0 = B.start - tr.dur * tr.lead;
      if (T >= t0 && T < t0 + tr.dur) return { A: this.scenes[j - 1], B, tr, p: (T - t0) / tr.dur };
    }
    return null;
  }

  // A frozen copy of a scene at time T (e.g. thumbnails of the film inside the film).
  // Only call from film.prepare: calling it inside a scene's draw would redraw scenes mid-frame.
  still(id, T, w = 640) {
    const c = makeCanvas(w, Math.round(w * this.H / this.W));
    c.getContext('2d').drawImage(this.buffer(id, T), 0, 0, c.width, c.height);
    return c;
  }

  render(T) {
    if (!this._prepared) {
      this._prepared = true; if (this.prepare) this.prepare();
      // Continuity guard: a film made with this engine has no hard cuts. Every change of scene
      // must be a move. If you really want a hard cut, mark the scene { cut: true }.
      for (const sc of this.scenes.slice(1)) if (!this.trs[sc.id] && !sc.cut) console.error(`CONTINUITY: scene "${sc.id}" starts with a hard cut. Add film.transition("${sc.id}", tr....) or merge it into the previous scene as a camera move.`);
    }
    const { fg, tg, W, H, s } = this; const env = this.env(T);
    fg.setTransform(1, 0, 0, 1, 0, 0); fg.globalAlpha = 1; fg.filter = 'none'; fg.globalCompositeOperation = 'source-over';
    const x = this.activeTransition(T);
    if (x) {
      // Motion flow: both scenes are rendered once, then the transition's MOVE is sampled many
      // times across the shutter and averaged. The blur you get is real, velocity-proportional
      // motion blur, which is what hides the seam.
      const a = this.buffer(x.A, T), b = this.buffer(x.B, T);
      // Sub-frame count follows the speed graph: few samples in the slow tails, many at the spike,
      // so the blur never breaks into visible steps (stepping is what reads as "not smooth").
      const dp = (1 / this.fps) / x.tr.dur * x.tr.shutter, cv = x.tr.curve;
      const travel = cv ? Math.abs(cv(clamp(x.p + dp / 2)) - cv(clamp(x.p - dp / 2))) : 0;
      const N = cv ? Math.max(4, Math.min(x.tr.maxSamples || 48, Math.round(6 + travel * (x.tr.density || 150)))) : x.tr.samples;
      for (let i = 0; i < N; i++) {
        const p = clamp(x.p + (i / (N - 1) - 0.5) * dp);
        tg.setTransform(s, 0, 0, s, 0, 0); tg.globalAlpha = 1; tg.filter = 'none';
        tg.fillStyle = '#000'; tg.fillRect(0, 0, W, H);
        tg.save(); x.tr.draw(tg, a, b, p, env, x.A, x.B); tg.restore();
        fg.globalAlpha = 1 / (i + 1); fg.drawImage(this.tmp, 0, 0);
      }
      fg.globalAlpha = 1;
    } else {
      let k = 0; for (let j = 0; j < this.scenes.length; j++) if (this.scenes[j].start <= T) k = j;
      fg.fillStyle = '#000'; fg.fillRect(0, 0, this.pw, this.ph);
      fg.drawImage(this.buffer(this.scenes[k], T), 0, 0);
    }
    fg.setTransform(s, 0, 0, s, 0, 0);
    for (const c of this.pinned) drawCaption(fg, c, T, env);
    if (this.overlay) { fg.save(); this.overlay(fg, T, env); fg.restore(); }   // HUD that survives every cut (a counter, a progress line)
    this._post(T);
    return this.final;
  }

  _post(T) {
    const { fg, W, H } = this, L = this.look;
    // Cinematic finish, in the order a colourist works: diffusion (a mist filter: highlights bleed
    // softly), contrast, then a split tone (cool shadows, warm highlights).
    if (L.diffusion > 0 || L.contrast > 0 || L.split > 0) {
      fg.save(); fg.setTransform(1, 0, 0, 1, 0, 0);
      if (L.diffusion > 0) { const tg = this.tg; tg.save(); tg.setTransform(1, 0, 0, 1, 0, 0); tg.globalAlpha = 1; tg.filter = `blur(${(L.diffusionSize || 22) * this.s}px)`; tg.drawImage(this.final, 0, 0); tg.restore(); tg.filter = 'none';
        fg.globalCompositeOperation = 'screen'; fg.globalAlpha = L.diffusion; fg.drawImage(this.tmp, 0, 0); }
      if (L.contrast > 0) { fg.globalCompositeOperation = 'soft-light'; fg.globalAlpha = L.contrast; fg.drawImage(this.final, 0, 0); }
      if (L.split > 0) { fg.globalCompositeOperation = 'soft-light'; fg.globalAlpha = L.split; fg.fillStyle = L.shadowTint || '#0b3a4a'; fg.fillRect(0, 0, this.pw, this.ph);
        fg.globalCompositeOperation = 'overlay'; fg.globalAlpha = L.split * 0.45; fg.fillStyle = L.highTint || '#ffcf9a'; fg.fillRect(0, 0, this.pw, this.ph); }
      fg.restore();
    }
    if (this.look.vignette > 0) {
      const gr = fg.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05);
      gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${this.look.vignette})`);
      fg.fillStyle = gr; fg.fillRect(0, 0, W, H);
    }
    if (this.look.grain > 0) {
      if (!this._grain) { // three seeded noise tiles, cycled per frame
        this._grain = [1, 2, 3].map(seed => {
          const c = makeCanvas(256, 256), g = c.getContext('2d'), im = g.createImageData(256, 256), r = rng(seed * 977);
          for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (r() - 0.5) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
          g.putImageData(im, 0, 0); return c;
        });
      }
      const tile = this._grain[Math.round(T * this.fps) % 3];
      fg.save(); fg.globalAlpha = this.look.grain; fg.globalCompositeOperation = 'overlay';
      fg.fillStyle = fg.createPattern(tile, 'repeat'); fg.fillRect(0, 0, W, H); fg.restore();
    }
  }
}
