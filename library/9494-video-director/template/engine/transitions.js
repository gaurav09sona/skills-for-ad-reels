// transitions.js — "motion flow" cuts. Each one is a MOVE, not a fade:
//   1. it has a direction that the outgoing scene's camera was already travelling in,
//   2. it accelerates out of scene A and decelerates into scene B (speed peaks at the seam),
//   3. the Film samples it many times per frame, so the seam is buried in real motion blur.
// draw(g, a, b, p, env, A, B): a/b are the rendered scene canvases, p is 0..1. Must cover the frame.
import { ease, lerp, smooth, clamp } from './core.js';
import { THREE, glRenderer } from './stage3d.js';

const DIRS = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };

// Whip pan / tilt: both scenes sit side by side on one long canvas and the camera whips across.
// dir = the way the PICTURE travels ('up' = camera tilts down onto the next scene).
export const whip = (o = {}) => ({
  dur: 0.7, lead: 0.5, samples: 16, shutter: 1.4, sfx: 'whoosh', curve: ease.snap, ...o,
  draw(g, a, b, p, { W, H }) {
    const d = DIRS[o.dir || 'left'], e = this.curve(p);
    g.drawImage(a, d[0] * e * W, d[1] * e * H, W, H);
    g.drawImage(b, d[0] * (e - 1) * W, d[1] * (e - 1) * H, W, H);
  },
});

// Dive: push INTO a region of scene A (a laptop screen, a megaphone mouth, a photo) until it
// fills the frame; scene B lives inside that region the whole time. Give scene A a
// `portal(env)` returning {x,y,w,h} in frame pixels, or pass o.rect. shape:'circle' for round portals.
export const dive = (o = {}) => ({
  dur: 0.8, lead: 0.6, samples: 18, shutter: 1.5, sfx: 'whoosh_in', curve: ease.flow, ...o,
  draw(g, a, b, p, env, A) {
    const { W, H } = env;
    let r = typeof o.rect === 'function' ? o.rect(env) : o.rect;
    if (!r && A.portal) r = A.portal(env);
    if (!r) r = { x: W * 0.42, y: H * 0.42, w: W * 0.16, h: H * 0.16 };
    const cx = r.x + r.w / 2, cy = r.y + r.h / 2, w0 = Math.max(r.w, r.h * W / H);
    const e = this.curve(p);
    const k = Math.pow(W / w0, e);                    // geometric zoom reads as constant speed
    const pcx = lerp(cx, W / 2, e), pcy = lerp(cy, H / 2, e);
    const rot = (o.spin || 0) * Math.sin(Math.PI * e);
    g.save(); g.translate(pcx, pcy); g.rotate(rot); g.scale(k, k); g.translate(-cx, -cy);
    g.drawImage(a, 0, 0, W, H); g.restore();
    const bw = w0 * k, bh = bw * H / W;
    g.save(); g.translate(pcx, pcy); g.rotate(rot);
    g.globalAlpha = smooth(o.fadeFrom ?? 0, o.fadeTo ?? 0.4, p);
    g.beginPath();
    if (o.shape === 'circle') g.arc(0, 0, (bh / 2) * (1 + e * e * 2.4), 0, Math.PI * 2);
    else g.roundRect(-bw / 2, -bh / 2, bw, bh, (o.radius || 0) * k * (1 - e));
    g.clip(); g.drawImage(b, -bw / 2, -bh / 2, bw, bh); g.restore();
  },
});

// Slide-off: scene A is thrown out of frame (accelerating), smearing as it goes, and reveals B
// already waiting underneath. Use when B opens on a flat colour or calm background.
export const slideOff = (o = {}) => ({
  dur: 0.42, lead: 0.85, samples: 18, shutter: 1.8, sfx: 'whoosh', ...o,
  draw(g, a, b, p, { W, H }) {
    const d = DIRS[o.dir || 'left'], e = ease.inCubic(p);
    g.drawImage(b, 0, 0, W, H);
    g.drawImage(a, d[0] * e * W * 1.04, d[1] * e * H * 1.04, W, H);
  },
});

// Flash punch: A lunges toward camera, one beat of pure accent colour, B lands and settles.
// For hard emphasis cuts ("Wrong question."). Use sparingly: once or twice per video.
export const flash = (o = {}) => ({
  dur: 0.36, lead: 0.5, samples: 12, shutter: 1.6, sfx: 'impact', ...o,
  draw(g, a, b, p, { W, H }) {
    const col = o.color || '#ff5a3c';
    g.fillStyle = col; g.fillRect(0, 0, W, H);
    const z = (img, k, al) => { g.save(); g.globalAlpha = al; g.translate(W / 2, H / 2); g.scale(k, k); g.drawImage(img, -W / 2, -H / 2, W, H); g.restore(); };
    if (p < 0.5) { const e = ease.inCubic(p * 2); z(a, 1 + e * 0.45, 1 - smooth(0.6, 1, e)); }
    else { const e = ease.outCubic((p - 0.5) * 2); z(b, lerp(0.82, 1, e), smooth(0, 0.35, e)); }
  },
});

// ---------------------------------------------------------------------------------------------
// flow: the classic "seamless transition" built properly, on the GPU. The whole picture is
// treated as a rubber sheet: it zooms / rotates / slides as ONE continuous move from scene A
// into scene B, the edges are mirror-tiled so no black ever shows, the sheet bulges like a lens
// at peak speed, and colour channels split slightly. The swap happens at mid-move, under blur.
//   zoom   total scale travelled (2.4 = push in, 0.4 = pull out)
//   rot    total rotation in radians
//   shift  [x, y] total slide in frame widths/heights
//   lens   bulge (+) or pinch (-) at the peak            } these three are the "mesh warp"
//   stretch [x, y] squash-and-stretch of the sheet at the peak
//   liquid wobble of the sheet at the peak
//   rgb    colour split at the peak
// ---------------------------------------------------------------------------------------------
let FL = null;
function flowPass(g, a, b, env, U) {
  const r = glRenderer(env);
  if (!FL) {
    const mk = () => { const t = new THREE.Texture(); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; };
    FL = { tA: mk(), tB: mk(), scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), key: '' };
    FL.mat = new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false,
      uniforms: { tA: { value: FL.tA }, tB: { value: FL.tB }, e: { value: 0 }, zoom: { value: 1 }, rot: { value: 0 }, lens: { value: 0 }, liquid: { value: 0 }, rgb: { value: 0 }, aspect: { value: 16 / 9 }, shift: { value: new THREE.Vector2() }, stretch: { value: new THREE.Vector2() } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `
        precision highp float; varying vec2 vUv;
        uniform sampler2D tA, tB; uniform float e, zoom, rot, lens, liquid, rgb, aspect; uniform vec2 shift, stretch;
        vec2 mirror(vec2 u){ vec2 m = mod(u, 2.0); return mix(m, 2.0 - m, step(1.0, m)); }
        vec2 warp(vec2 uv, float k, float peak, float chroma){
          vec2 c = uv - 0.5; c.x *= aspect;
          c += liquid * peak * 0.05 * vec2(sin(c.y * 7.0 + e * 9.0), cos(c.x * 6.0 - e * 8.0));
          c *= 1.0 + (lens * peak + chroma) * dot(c, c);
          c /= (1.0 + stretch * peak);
          float an = rot * k, cs = cos(an), sn = sin(an); c = mat2(cs, -sn, sn, cs) * c;
          c /= pow(zoom, k);
          c.x /= aspect; return mirror(c + 0.5 - shift * k);
        }
        vec3 pick(float which, float k, float peak){
          float ch = rgb * peak * 8.0; vec2 u0 = warp(vUv, k, peak, -ch), u1 = warp(vUv, k, peak, 0.0), u2 = warp(vUv, k, peak, ch);
          return which < 0.5 ? vec3(texture2D(tA, u0).r, texture2D(tA, u1).g, texture2D(tA, u2).b)
                             : vec3(texture2D(tB, u0).r, texture2D(tB, u1).g, texture2D(tB, u2).b);
        }
        void main(){
          float peak = sin(3.14159265 * e);
          vec3 ca = pick(0.0, e, peak), cb = pick(1.0, e - 1.0, peak);
          gl_FragColor = vec4(mix(ca, cb, smoothstep(0.44, 0.56, e)), 1.0);
        }`,
    });
    FL.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), FL.mat));
  }
  const key = env.T + '|' + env.s;
  if (FL.key !== key) { FL.key = key; FL.tA.image = a; FL.tA.needsUpdate = true; FL.tB.image = b; FL.tB.needsUpdate = true; }
  const u = FL.mat.uniforms;
  u.e.value = U.e; u.zoom.value = U.zoom; u.rot.value = U.rot; u.lens.value = U.lens; u.liquid.value = U.liquid; u.rgb.value = U.rgb;
  u.aspect.value = env.W / env.H; u.shift.value.set(U.shift[0], -U.shift[1]); u.stretch.value.set(U.stretch[0], U.stretch[1]);
  r.setRenderTarget(null); r.render(FL.scene, FL.cam);
  g.drawImage(r.domElement, 0, 0, env.W, env.H);
}
export const flow = (o = {}) => ({
  dur: 0.85, lead: 0.5, samples: 18, shutter: 1.6, sfx: 'whoosh', curve: ease.flow, ...o,
  draw(g, a, b, p, env) {
    flowPass(g, a, b, env, { e: this.curve(p), zoom: o.zoom ?? 1, rot: o.rot ?? 0, shift: o.shift || [0, 0], lens: o.lens ?? 0, stretch: o.stretch || [0, 0], liquid: o.liquid ?? 0, rgb: o.rgb ?? 0.004 });
  },
});
// Presets. Mix your own with flow({...}); keep the move's direction equal to scene A's camera direction.
export const meshWarp = (o = {}) => flow({ zoom: 1.7, lens: -1.5, stretch: [0.55, -0.25], liquid: 1, rgb: 0.006, dur: 0.66, ...o }); // rubber-sheet pinch and stretch
export const zoomWarp = (o = {}) => flow({ zoom: 3.2, lens: 1.4, rgb: 0.006, sfx: 'whoosh_in', ...o });   // punch through with lens bulge
export const spin = (o = {}) => flow({ rot: Math.PI * 0.75, zoom: 1.5, lens: 0.8, ...o });                 // rotate through
export const glide = (o = {}) => flow({ shift: o.dir === 'up' ? [0, -1] : o.dir === 'down' ? [0, 1] : o.dir === 'right' ? [1, 0] : [-1, 0], stretch: o.dir === 'up' || o.dir === 'down' ? [-0.15, 0.6] : [0.6, -0.15], lens: -0.6, ...o }); // slide with stretch

// pip: scene A shrinks into a tilted picture-in-picture card while scene B is revealed behind it.
// exit:'drop' (default) flicks the card away at the end; exit:'hold' leaves it at `rect` so scene B
// can keep drawing it there (use film.still(A, cutTime) in film.prepare and ui.card).
export const pip = (o = {}) => ({
  dur: 0.75, lead: 0.45, samples: 14, shutter: 1.3, sfx: 'whoosh', ...o,
  draw(g, a, b, p, env) {
    const { W, H } = env, r = o.rect || { x: W * 0.6, y: H * 0.12, w: W * 0.33 }, rh = r.w * H / W;
    const kb = lerp(1.1, 1, ease.outCubic(p));
    g.save(); g.translate(W / 2, H / 2); g.scale(kb, kb); g.drawImage(b, -W / 2, -H / 2, W, H); g.restore();
    const e = ease.inOutCubic(clamp(p / (o.exit === 'hold' ? 1 : 0.62)));
    const w = lerp(W, r.w, e), h = lerp(H, rh, e); let cx = lerp(W / 2, r.x + r.w / 2, e), cy = lerp(H / 2, r.y + rh / 2, e), rot = (o.tilt ?? -5) * e;
    if (o.exit !== 'hold') { const x = ease.inCubic(clamp((p - 0.66) / 0.34)), d = o.exitDir || [1, -0.35]; cx += d[0] * x * W * 0.7; cy += d[1] * x * H * 0.7; rot += x * 22; }
    g.save(); g.translate(cx, cy); g.rotate(rot * Math.PI / 180);
    g.shadowColor = `rgba(0,0,0,${0.5 * e})`; g.shadowBlur = 60 * env.s; g.shadowOffsetY = 24 * env.s * e;
    g.fillStyle = '#000'; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 26 * e); g.fill(); g.shadowColor = 'transparent';
    g.clip(); g.drawImage(a, -w / 2, -h / 2, w, h); g.restore();
  },
});

// emerge: the reverse of dive. Scene A turns out to be a picture on a screen inside scene B and
// the camera pulls back from it. Scene B needs portal(env) (or pass o.rect). Pair it with a scene B
// camera that keeps pulling back, decelerating.
export const emerge = (o = {}) => ({
  dur: 0.8, lead: 0.45, samples: 18, shutter: 1.5, sfx: 'whoosh', curve: ease.flow, ...o,
  draw(g, a, b, p, env, A, B) {
    const { W, H } = env;
    let r = typeof o.rect === 'function' ? o.rect(env) : o.rect;
    if (!r && B.portal) r = B.portal(env);
    if (!r) r = { x: W * 0.4, y: H * 0.4, w: W * 0.2, h: H * 0.2 };
    const cx = r.x + r.w / 2, cy = r.y + r.h / 2, w0 = Math.max(r.w, r.h * W / H);
    const e = 1 - this.curve(p);                  // 1 -> 0: starts filling the frame, ends as the screen
    const k = Math.pow(W / w0, e), pcx = lerp(cx, W / 2, e), pcy = lerp(cy, H / 2, e);
    g.save(); g.translate(pcx, pcy); g.scale(k, k); g.translate(-cx, -cy); g.drawImage(b, 0, 0, W, H); g.restore();
    const bw = w0 * k, bh = bw * H / W;
    g.save(); g.translate(pcx, pcy); g.globalAlpha = 1 - smooth(o.fadeFrom ?? 0.6, o.fadeTo ?? 1, p);
    g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, (o.radius || 0) * k * (1 - e)); g.clip(); g.drawImage(a, -bw / 2, -bh / 2, bw, bh); g.restore();
  },
});

// ---------------------------------------------------------------------------------------------
// morph: subject-to-subject mesh warp (the "hard to do by hand" transition). The bright subject of
// scene A swells, is pulled out into spikes like stretched rubber and flares white; under that
// flare the world swaps; the spikes relax into the subject of scene B, which sits at the same
// place in frame, and a ripple settles through the picture. The whole frame also slides and scales
// so subject A lands exactly on subject B (a match cut done by the engine).
// Give both scenes subject(env) -> { x, y, r } in frame pixels (centre and rough radius), or pass
// from / to. Works best when both subjects are the brightest thing in their shot.
//   amp    how far the spikes are pulled     hot    strength of the flare
//   twist  swirl of the warp (radians)        puddle after-ripple amount
// ---------------------------------------------------------------------------------------------
let MP = null;
export const morph = (o = {}) => ({
  dur: 0.8, lead: 0.5, samples: 14, shutter: 1.2, sfx: 'whoosh_in', curve: ease.flow, ...o,
  draw(g, a, b, p, env, A, B) {
    const { W, H } = env, r = glRenderer(env);
    const get = (v, sc) => (typeof v === 'function' ? v(env) : v) || (sc.subject && sc.subject(env)) || { x: W / 2, y: H / 2, r: H * 0.12 };
    const sa = get(o.from, A), sb = get(o.to, B);
    if (!MP) {
      const mk = () => { const t = new THREE.Texture(); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; };
      MP = { tA: mk(), tB: mk(), scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), key: '' };
      MP.mat = new THREE.ShaderMaterial({
        depthTest: false, depthWrite: false,
        uniforms: { tA: { value: MP.tA }, tB: { value: MP.tB }, e: { value: 0 }, aspect: { value: 16 / 9 }, rA: { value: 0.1 }, rB: { value: 0.1 }, amp: { value: 2 }, hot: { value: 1 }, twist: { value: 0.5 }, puddle: { value: 0.03 }, seed: { value: 1 }, cA: { value: new THREE.Vector2() }, cB: { value: new THREE.Vector2() } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
        fragmentShader: `
          precision highp float; varying vec2 vUv;
          uniform sampler2D tA, tB; uniform float e, aspect, rA, rB, amp, hot, twist, puddle, seed; uniform vec2 cA, cB;
          vec2 mirror(vec2 u){ vec2 m = mod(u, 2.0); return mix(m, 2.0 - m, step(1.0, m)); }
          void main(){
            float peak = sin(3.14159265 * e);
            vec2 c = mix(cA, cB, e); float r = rA * pow(rB / rA, e);
            vec2 q = vUv - c; q.x *= aspect;
            float d = length(q), ang = atan(q.y, q.x);
            float fall = exp(-pow(d / (r * 2.6), 2.0));
            float sp = pow(0.5 + 0.5 * sin(ang * 5.0 + seed) * sin(ang * 9.0 - seed * 1.7), 2.6);   // few, thin, uneven spikes
            float sp2 = 0.35 + 0.65 * abs(sin(ang * 3.5 + seed * 2.3 + e * 2.0));
            float k = 1.0 + peak * amp * (0.35 + 1.65 * sp * sp2) * fall;          // sample nearer the centre = pull the subject outward
            float tw = twist * peak * fall, cs = cos(tw), sn = sin(tw);
            vec2 qq = mat2(cs, -sn, sn, cs) * q / k;
            qq *= 1.0 + puddle * sin(d * 38.0 - e * 26.0) * exp(-d * 2.5) * smoothstep(0.45, 0.62, e) * (1.0 - e) * 4.0;
            vec2 ua = cA + vec2(qq.x / aspect, qq.y) * (rA / r), ub = cB + vec2(qq.x / aspect, qq.y) * (rB / r);
            vec3 col = mix(texture2D(tA, mirror(ua)).rgb, texture2D(tB, mirror(ub)).rgb, smoothstep(0.42, 0.58, e));
            float flare = peak * peak * hot * exp(-pow(d / (r * (0.9 + 1.3 * peak + 2.4 * peak * sp)), 2.0)) * (0.5 + 1.2 * sp * sp2);
            col = col * (1.0 + peak * 0.25 * fall) + vec3(0.92, 0.96, 1.0) * flare * (1.0 - 0.6 * smoothstep(0.6, 1.0, dot(col, vec3(0.333))));
            gl_FragColor = vec4(col, 1.0);
          }`,
      });
      MP.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), MP.mat));
    }
    const key = env.T + '|' + env.s;
    if (MP.key !== key) { MP.key = key; MP.tA.image = a; MP.tA.needsUpdate = true; MP.tB.image = b; MP.tB.needsUpdate = true; }
    const u = MP.mat.uniforms;
    u.e.value = this.curve(p); u.aspect.value = W / H; u.rA.value = Math.max(0.01, sa.r / H); u.rB.value = Math.max(0.01, sb.r / H);
    u.cA.value.set(sa.x / W, 1 - sa.y / H); u.cB.value.set(sb.x / W, 1 - sb.y / H);
    u.amp.value = o.amp ?? 2.2; u.hot.value = o.hot ?? 1.2; u.twist.value = o.twist ?? 0.6; u.puddle.value = o.puddle ?? 0.03; u.seed.value = o.seed ?? 1.3;
    r.setRenderTarget(null); r.render(MP.scene, MP.cam);
    g.drawImage(r.domElement, 0, 0, W, H);
  },
});

// ---------------------------------------------------------------------------------------------
// FLOW transitions (the "flow edit" family). What they share, taken from frame-by-frame study of
// flow edits: the picture never stops and never swaps as a whole. A PART of scene A (its light,
// its centre, its dust) turns into scene B first, and the rest follows; both scenes keep moving in
// the same direction the whole time; the speed graph is a steep S (see ease.flow in core.js).
//   light  light bridge: the brightest parts of A bloom, and B is born out of the glare, hot,
//          then cools. Aim it at the light source with scene A's subject(env) or o.from.
//   ink    liquid bleed: B spreads through A from a point like ink in water, with a refracting edge.
//   dust   A breaks into grains that blow away in `dir`; B is underneath, dim, and comes up.
//   eclipse a dark soft shape crosses the lens in `dir` (a shoulder, a pillar); B is behind it.
// Common options: push (how far A keeps pushing in), tint [r,g,b], amt, seed, from {x,y}.
// ---------------------------------------------------------------------------------------------
let FX = null;
function fxPass(g, a, b, env, U) {
  const r = glRenderer(env);
  if (!FX) {
    const mk = () => { const t = new THREE.Texture(); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; };
    FX = { tA: mk(), tB: mk(), scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), key: '' };
    FX.mat = new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false,
      uniforms: { tA: { value: FX.tA }, tB: { value: FX.tB }, e: { value: 0 }, mode: { value: 0 }, aspect: { value: 1 }, seed: { value: 1 }, amt: { value: 1 }, push: { value: 0.3 }, c: { value: new THREE.Vector2(0.5, 0.5) }, dir: { value: new THREE.Vector2(0, 1) }, tint: { value: new THREE.Vector3(1, 1, 1) } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `
        precision highp float; varying vec2 vUv;
        uniform sampler2D tA, tB; uniform float e, mode, aspect, seed, amt, push; uniform vec2 c, dir; uniform vec3 tint;
        vec2 mirror(vec2 u){ vec2 m = mod(u, 2.0); return mix(m, 2.0 - m, step(1.0, m)); }
        float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)) + seed * 17.0) * 43758.5453); }
        float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }
        float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.03 + 7.1; a *= 0.5; } return v; }
        vec2 zoomAt(vec2 uv, float k){ return c + (uv - c) / k; }
        void main(){
          vec2 q = vUv - c; q.x *= aspect; float d = length(q);
          float far = length(vec2(max(c.x, 1.0 - c.x) * aspect, max(c.y, 1.0 - c.y)));
          float kA = 1.0 + push * e, kB = 1.0 - 0.18 * (1.0 - e) * min(1.0, push * 3.0);
          vec2 ua = zoomAt(vUv, kA), ub = zoomAt(vUv, kB); vec3 col;
          if (mode < 0.5) {                      // light bridge
            vec3 A = texture2D(tA, mirror(ua)).rgb, B = texture2D(tB, mirror(ub)).rgb;
            float lum = dot(A, vec3(0.3, 0.59, 0.11));
            float m = lum * 0.5 + (1.0 - d / far) * 0.8 + (fbm(q * 3.0 + seed) - 0.5) * 0.3;
            float th = mix(1.45, -0.2, e);
            float rv = smoothstep(th - 0.12, th + 0.12, m);
            float band = smoothstep(th - 0.4, th, m) * (1.0 - rv);
            col = mix(A * (1.0 + 1.4 * e * e), B, rv);
            col += tint * amt * (band * 1.5 + rv * (1.0 - e) * (1.0 - e) * 1.1);
          } else if (mode < 1.5) {               // ink bleed
            float m = (1.0 - d / far) + (fbm(q * 2.6 + seed) - 0.5) * 0.75 * amt;
            float th = mix(1.42, -0.42, e);
            float rv = smoothstep(th - 0.025, th + 0.025, m);
            float edge = smoothstep(th - 0.2, th, m) * (1.0 - smoothstep(th, th + 0.2, m));
            vec2 off = normalize(q + 1e-5) * edge * 0.05 * vec2(1.0 / aspect, 1.0);
            vec3 A = texture2D(tA, mirror(ua - off)).rgb, B = texture2D(tB, mirror(ub + off * (1.0 - e))).rgb;
            col = mix(A, B, rv); col += tint * edge * 0.22;
          } else if (mode > 2.5) {               // eclipse: a dark shape crosses the lens, B is behind it
            float w = dot(vUv - 0.5, dir) + 0.5 + (fbm(vUv * 3.0 + seed) - 0.5) * 0.16 * amt;
            float lead = mix(-0.1, 1.75, e), trail = lead - 0.6;
            vec2 sh = dir * 0.07 * push * 3.0;
            vec3 A = texture2D(tA, mirror(vUv - sh * e)).rgb, B = texture2D(tB, mirror(vUv + sh * (1.0 - e))).rgb;
            float inA = smoothstep(lead - 0.09, lead + 0.03, w), inB = 1.0 - smoothstep(trail - 0.03, trail + 0.09, w);
            col = A * inA + B * inB + tint * 0.02 * (1.0 - inA) * (1.0 - inB);
          } else {                               // dust
            float w = dot(vUv - 0.5, dir) + 0.5;
            vec2 g2 = mat2(0.86, -0.5, 0.5, 0.86) * vec2(vUv.x * aspect, vUv.y) * 230.0 + (vec2(noise(vUv * 9.0), noise(vUv * 9.0 + 4.0)) - 0.5) * 3.0, id = floor(g2), f = fract(g2) - 0.5;
            float h = hash(id), h2 = hash(id + 31.7); f += (vec2(h, h2) - 0.5) * 0.5;
            float lp = clamp(e * 1.95 - (1.0 - w) * 0.6 - h * 0.35, 0.0, 1.0);
            vec2 fly = dir * lp * lp * (0.25 + 0.5 * h2) + (vec2(noise(id * 0.21), noise(id * 0.21 + 9.0)) - 0.5) * lp * 0.3;
            vec3 A = texture2D(tA, mirror(zoomAt(vUv - fly * vec2(1.0 / aspect, 1.0), kA))).rgb;
            float rad = mix(0.8, 0.16, smoothstep(0.0, 0.7, lp));
            float aA = (1.0 - smoothstep(rad - 0.12, rad, length(f))) * (1.0 - smoothstep(0.35, 1.0, lp)) * step(lp * 0.85, h2 + 0.12);
            aA = mix(1.0, aA, smoothstep(0.0, 0.08, lp));
            vec3 B = texture2D(tB, mirror(ub)).rgb * mix(0.22, 1.0, smoothstep(0.25, 1.0, e));
            col = mix(B, A * (1.0 + 1.6 * lp) + tint * lp * 0.5 * amt, aA);
          }
          gl_FragColor = vec4(col, 1.0);
        }`,
    });
    FX.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), FX.mat));
  }
  const key = env.T + '|' + env.s;
  if (FX.key !== key) { FX.key = key; FX.tA.image = a; FX.tA.needsUpdate = true; FX.tB.image = b; FX.tB.needsUpdate = true; }
  const u = FX.mat.uniforms;
  u.e.value = U.e; u.mode.value = U.mode; u.aspect.value = env.W / env.H; u.seed.value = U.seed; u.amt.value = U.amt; u.push.value = U.push;
  u.c.value.set(U.c[0], U.c[1]); u.dir.value.set(U.dir[0], U.dir[1]); u.tint.value.set(...U.tint);
  r.setRenderTarget(null); r.render(FX.scene, FX.cam);
  g.drawImage(r.domElement, 0, 0, env.W, env.H);
}
const fx = (mode, def) => (o = {}) => ({
  lead: 0.5, shutter: 1.2, curve: ease.flow, sfx: 'whoosh', ...def, ...o,
  draw(g, a, b, p, env, A) {
    const { W, H } = env, v = typeof o.from === 'function' ? o.from(env) : o.from;
    const s = v || (A.subject && A.subject(env)) || { x: W / 2, y: H / 2 };
    const d = DIRS[this.dir || 'up'];
    fxPass(g, a, b, env, { e: this.curve(p), mode, c: [s.x / W, 1 - s.y / H], dir: [d[0], -d[1]], seed: this.seed ?? 1.3, amt: this.amt ?? 1, push: this.push ?? 0.3, tint: this.tint || [1, 1, 1] });
  },
});
export const light = fx(0, { dur: 0.9, push: 0.55, tint: [1, 0.93, 0.8], sfx: 'whoosh_in' });
export const ink = fx(1, { dur: 1.0, push: 0.22, curve: ease.glide });
export const dust = fx(2, { dur: 1.1, push: 0.12, curve: ease.glide, dir: 'up' });
export const eclipse = fx(3, { dur: 0.8, push: 0.3, curve: ease.glide, dir: 'left', tint: [0.4, 0.5, 0.6] });
