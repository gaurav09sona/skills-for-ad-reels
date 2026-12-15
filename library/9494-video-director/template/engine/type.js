// type.js — kinetic captions. The house style, taken from the reference reels:
//   thin  = quiet filler words (small, medium weight, soft blur-in)
//   key   = ONE loud keyword per thought (huge condensed caps, letters punch up one by one)
//   mono  = code / terminal voice (types on with a cursor)
// A caption is a plain object:
//   { text, t, out, x, y, size, font:'thin'|'key'|'mono', color, anim, align, rot,
//     strike: time, strikeColor, sfx:'impact', pinned... }
// x,y are in 1920x1080 film pixels (y = baseline). Times are absolute film seconds.
import { clamp, prog, ease, lerp } from './core.js';
import gsap from 'gsap';
import { CustomEase } from 'gsap/CustomEase.js';
gsap.registerPlugin(CustomEase);
// "slam": each letter is a GSAP tween (drop, squash, overshoot, settle) on a paused timeline that is
// seeked to the frame's time, so it stays deterministic. Options on the caption: stagger, from
// ('start' | 'center' | 'end' | 'edges'), slamEase (any GSAP ease string, or a CustomEase path).
CustomEase.create('slamIn', 'M0,0 C0.12,0 0.2,1.32 0.42,1.08 0.6,0.9 0.72,1.02 1,1');
function slamTimeline(c, size) {
  if (c._tl) return c._tl;
  const L = [...c.text].map(() => ({ y: size * 0.95, sy: 0.25, sx: 1.3, rot: 7, a: 0, blur: 12 }));
  const st = { each: c.stagger ?? 0.032, from: c.from || 'start' }, tl = gsap.timeline({ paused: true });
  tl.to(L, { y: 0, sy: 1, sx: 1, rot: 0, duration: 0.55, ease: c.slamEase || 'slamIn', stagger: st }, 0)
    .to(L, { a: 1, blur: 0, duration: 0.16, ease: 'power2.out', stagger: st }, 0);
  c._L = L; return (c._tl = tl);
}

let mctx = null;
const measurer = () => (mctx ||= document.createElement('canvas').getContext('2d'));

// Load a font file BEFORE any caption is laid out (await it at the top of film.js): text is
// measured when the film is defined, so a font that arrives later would shift every word.
export async function loadFont(family, url, desc = {}) {
  const f = new FontFace(family, `url(${url})`, desc); await f.load(); document.fonts.add(f); return f;
}

export function fontOf(film, c) {
  const f = film.fonts[c.font || 'thin'];
  return f ? f(c.size || 48) : c.font.replace('{s}', c.size || 48);
}

export function widthOf(film, c) { const m = measurer(); m.font = fontOf(film, c); return m.measureText(c.text).width; }

// Lay words out left-to-right on one baseline, each with its own time. Returns caption objects.
// row(film, {x,y,size,font,color,gap,out}, [{text,t, ...overrides}, ...])
export function row(film, base, items) {
  let x = base.x; const out = [];
  for (const it of items) {
    const c = { ...base, ...it, x };
    out.push(c);
    x += widthOf(film, c) + (base.gap ?? (c.size || 48) * 0.28);
  }
  return out;
}

export function drawCaption(g, c, T, env) {
  if (T < c.t) return;
  const out = c.out ?? Infinity;
  if (T >= out) return;
  const { film, s } = env;
  const size = c.size || 48, font = c.font || 'thin';
  const anim = c.anim || (font === 'key' ? 'slam' : font === 'mono' ? 'type' : 'rise');
  const exitD = c.exitDur ?? 0.16;
  const o = prog(T, out - exitD, exitD);          // 0..1 exit
  g.save();
  g.font = fontOf(film, c);
  g.textBaseline = 'alphabetic';
  const full = g.measureText(c.text).width;
  let x0 = c.x; if (c.align === 'center') x0 -= full / 2; else if (c.align === 'right') x0 -= full;
  g.translate(x0, c.y);
  if (c.rot) g.rotate(c.rot * Math.PI / 180);
  const grow = c.grow ?? (font === 'key' ? 0.05 : 0);   // loud words keep creeping larger: nothing sits dead still
  if (grow) { const k = 1 + grow * Math.min((T - c.t) / 2.5, 1); g.translate(full * 0.5, -size * 0.35); g.scale(k, k); g.translate(-full * 0.5, size * 0.35); }
  let alpha = (c.opacity ?? 1) * (1 - o);
  let blur = o * 14;
  g.translate(-o * 36, 0);                         // exits drift with the flow, never just vanish
  const strikeP = c.strike != null ? ease.outCubic(prog(T, c.strike, 0.2)) : 0;
  if (strikeP > 0) alpha *= lerp(1, c.strikeDim ?? 0.55, strikeP);
  if (c.plate) {   // a tight card behind the text only: legible over a busy picture without fogging the whole frame
    const pl = c.plate, px = pl.padX ?? size * 0.32, py = pl.padY ?? size * 0.22, pin = clamp(prog(T, c.t, 0.18) * (1 - o));
    g.save(); g.globalAlpha = (pl.alpha ?? 0.92) * pin; g.fillStyle = pl.color || '#F6F0E1';
    g.beginPath(); g.roundRect(-px, -size * 0.82 - py, full + px * 2, size * 1.08 + py * 2, pl.radius ?? size * 0.3); g.fill(); g.restore();
  }
  if (c.shadow !== false) { g.shadowColor = `rgba(0,0,0,${c.shadowAlpha ?? 0.45})`; g.shadowBlur = size * 0.35 * s; g.shadowOffsetY = size * 0.06 * s; }
  g.fillStyle = c.color || '#fff';
  const setBlur = px => { g.filter = px > 0.4 ? `blur(${(px * s).toFixed(2)}px)` : 'none'; };

  if (anim === 'slam') {
    const tl = slamTimeline(c, size); tl.seek(Math.max(0, T - c.t), true);
    [...c.text].forEach((ch, i) => {
      if (ch === ' ') return; const l = c._L[i]; if (l.a <= 0.001) return;
      const x = g.measureText(c.text.slice(0, i)).width, cw = g.measureText(ch).width;
      g.save(); g.globalAlpha = alpha * l.a; setBlur(blur + l.blur);
      g.translate(x + cw / 2, l.y); g.rotate(l.rot * Math.PI / 180); g.scale(l.sx, l.sy); g.fillText(ch, -cw / 2, 0); g.restore();
    });
  } else if (anim === 'letters') {
    const stag = c.stagger ?? 0.028;
    for (let i = 0; i < c.text.length; i++) {
      const ch = c.text[i]; if (ch === ' ') continue;
      const u = prog(T, c.t + i * stag, 0.3); if (u <= 0) continue;
      const a = ease.outBack(u), x = g.measureText(c.text.slice(0, i)).width;
      g.save(); g.globalAlpha = alpha * clamp(u * 3); setBlur(blur + (1 - clamp(u * 2)) * 6);
      g.translate(x, (1 - a) * size * 0.42); g.scale(1, lerp(0.55, 1, a));
      g.fillText(ch, 0, 0); g.restore();
    }
  } else if (anim === 'type') {
    const n = Math.floor((T - c.t) * (c.cps || 30));
    const shown = c.text.slice(0, n);
    g.globalAlpha = alpha; setBlur(blur); g.fillText(shown, 0, 0);
    if (n < c.text.length + 12 && Math.floor(T * 4) % 2 === 0) g.fillRect(g.measureText(shown).width + size * 0.08, -size * 0.8, size * 0.5, size * 0.95);
  } else if (anim === 'pop') {
    const u = prog(T, c.t, 0.3), a = ease.outBack(u);
    g.globalAlpha = alpha * clamp(u * 3); setBlur(blur);
    g.translate(full / 2, -size * 0.35); g.scale(lerp(0.6, 1, a), lerp(0.6, 1, a)); g.translate(-full / 2, size * 0.35);
    g.fillText(c.text, 0, 0);
  } else { // 'rise': soft blur-in from slightly below
    const u = prog(T, c.t, c.inDur ?? 0.26), a = ease.outCubic(u);
    g.globalAlpha = alpha * a; setBlur(blur + (1 - a) * 10);
    g.fillText(c.text, 0, (1 - a) * size * 0.4);
  }

  if (strikeP > 0) { // accent strike-through, drawn like a marker swipe
    g.filter = 'none'; g.shadowColor = 'transparent'; g.globalAlpha = (1 - o);
    g.fillStyle = c.strikeColor || '#ff3b5c';
    const th = size * 0.085, yy = -size * 0.36;
    g.save(); g.rotate(-0.025); g.fillRect(-size * 0.12, yy - th / 2, (full + size * 0.24) * strikeP, th); g.restore();
  }
  g.restore();
}
