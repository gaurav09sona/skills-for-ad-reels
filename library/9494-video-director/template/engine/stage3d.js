// stage3d.js — real 3D scenes (Three.js) with depth of field, drawn into the film's 2D frame.
// One shared WebGL renderer; each Stage owns a scene + camera (+ optional DOF composer).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

// Light shafts: every pixel gathers the bright (HDR) parts of the picture along the line toward the
// light's place on screen. Objects between the light and the lens cut real shadows into the beams,
// which is what makes a light read as a volume in air instead of a sticker.
// Stage({ rays: { strength, decay, density, thresh } }); set stage.raysAt = { x, y } (frame pixels) each frame.
const RaysShader = {
  uniforms: { tDiffuse: { value: null }, c: { value: new THREE.Vector2(0.5, 0.5) }, strength: { value: 0.8 }, decay: { value: 0.965 }, density: { value: 0.85 }, thresh: { value: 1.0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform vec2 c; uniform float strength, decay, density, thresh; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 col = texture2D(tDiffuse, vUv).rgb; vec2 d = (vUv - c) * density / 56.0; vec2 uv = vUv - d * hash(vUv * 931.0); float w = 1.0; vec3 acc = vec3(0.0);
      for (int i = 0; i < 56; i++) { uv -= d; vec3 sm = texture2D(tDiffuse, clamp(uv, 0.0, 1.0)).rgb; float l = max(max(sm.r, sm.g), sm.b); acc += min(sm, vec3(6.0)) * smoothstep(thresh, thresh + 0.8, l) * w; w *= decay; }
      gl_FragColor = vec4(col + acc * strength / 56.0, 1.0);
    }`,
};
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

// Real lighting and real surfaces. loadHDR: an equirectangular .hdr (e.g. from Poly Haven, CC0) to
// pass as Stage({ hdr }) for reflections and ambient light, and with { sky: 0.6 } as the visible sky.
// loadTex: a colour / normal / roughness map; pass { srgb: true } for colour maps.
export async function loadHDR(url) { const t = await new RGBELoader().loadAsync(url); t.mapping = THREE.EquirectangularReflectionMapping; return t; }
export async function loadTex(url, { repeat = [1, 1], srgb = false } = {}) {
  const t = await new THREE.TextureLoader().loadAsync(url); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
}
// One call for a full PBR set: await loadPBR('./assets/tex/wood', [2, 2]) -> { map, normalMap, roughnessMap }
export async function loadPBR(base, repeat = [1, 1]) {
  const [map, normalMap, roughnessMap] = await Promise.all([loadTex(base + '_diff.jpg', { repeat, srgb: true }), loadTex(base + '_nor.jpg', { repeat }), loadTex(base + '_rough.jpg', { repeat })]);
  return { map, normalMap, roughnessMap };
}
import { clamp, ease, rng } from './core.js';
export { THREE };

let R = null;
function renderer() {
  if (!R) {
    R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    R.setPixelRatio(1);
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.VSMShadowMap;   // soft, blurred shadows (light.shadow.radius)
    R.toneMapping = THREE.ACESFilmicToneMapping; R.outputColorSpace = THREE.SRGBColorSpace;
  }
  return R;
}

// Shared renderer, sized to the current frame. Used by Stage and by the shader transitions.
export function glRenderer(env) {
  const r = renderer(), w = Math.round(env.W * env.s), h = Math.round(env.H * env.s);
  if (r._w !== w || r._h !== h) { r.setSize(w, h, false); r._w = w; r._h = h; }
  return r;
}

export class Stage {
  // o: { fov, bg (hex) | null for transparent, fog:[color,near,far], exposure,
  //      dof:{ aperture, maxblur }  -> set stage.focus (world distance) every frame
  //      env: 0.7     studio environment reflections + soft ambient light (the 'clean render' look)
  //      bloom: 0.3   glow on bright / emissive things (screens, LEDs)
  //      ao: true     ambient occlusion: soft contact darkening where objects meet }
  constructor(o = {}) {
    this.o = o; this.scene = new THREE.Scene();
    if (o.bg != null) this.scene.background = new THREE.Color(o.bg);
    if (o.fog) this.scene.fog = new THREE.Fog(o.fog[0], o.fog[1], o.fog[2]);
    this.camera = new THREE.PerspectiveCamera(o.fov || 35, 16 / 9, 0.05, 200);
    this.focus = 3;
  }
  add(...objs) { this.scene.add(...objs); return this; }
  render(g, env) {
    const r = renderer(), w = Math.round(env.W * env.s), h = Math.round(env.H * env.s);
    if (r._w !== w || r._h !== h) { r.setSize(w, h, false); r._w = w; r._h = h; }
    this.camera.aspect = env.W / env.H; this.camera.updateProjectionMatrix();
    r.toneMappingExposure = this.o.exposure ?? 1;
    // tone: THREE.NeutralToneMapping keeps brand colours exact (ACES, the default, is filmic but shifts saturated hues)
    r.toneMapping = this.o.tone ?? THREE.ACESFilmicToneMapping;
    r.setClearColor(0x000000, 0);
    if (this.o.hdr && !this.scene.environment) {
      const pm = new THREE.PMREMGenerator(r); this.scene.environment = pm.fromEquirectangular(this.o.hdr).texture;
      this.scene.environmentIntensity = this.o.env === true || this.o.env == null ? 0.8 : this.o.env;
      if (this.o.hdrRot) { this.scene.environmentRotation.y = this.o.hdrRot; this.scene.backgroundRotation.y = this.o.hdrRot; }
      if (this.o.sky) { this.scene.background = this.o.hdr; this.scene.backgroundIntensity = this.o.sky; }
    }
    if (this.o.env && !this.scene.environment) {
      const pm = new THREE.PMREMGenerator(r); this.scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
      this.scene.environmentIntensity = this.o.env === true ? 0.7 : this.o.env;
    }
    const post = this.o.bg != null && (this.o.dof || this.o.bloom || this.o.ao || this.o.env || this.o.hdr || this.o.rays);
    if (post) {
      if (!this.composer) {
        this.composer = new EffectComposer(r, new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 }));   // 4x MSAA: clean edges
        this.composer.addPass(new RenderPass(this.scene, this.camera));
        if (this.o.ao) { this.gtao = new GTAOPass(this.scene, this.camera, w, h); this.gtao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.2, thickness: 1.2, scale: 1.1, samples: 16 }); this.composer.addPass(this.gtao); }
        if (this.o.dof) { this.bokeh = new BokehPass(this.scene, this.camera, { focus: 3, aperture: 0.004, maxblur: 0.008 }); this.composer.addPass(this.bokeh); }
        if (this.o.bloom) { this.bloom = new UnrealBloomPass(new THREE.Vector2(w, h), this.o.bloom === true ? 0.3 : this.o.bloom, 0.7, this.o.bloomThreshold ?? 0.85); this.composer.addPass(this.bloom); }
        if (this.o.rays) { this.raysPass = new ShaderPass(RaysShader); Object.entries(this.o.rays).forEach(([k, v]) => { if (this.raysPass.uniforms[k]) this.raysPass.uniforms[k].value = v; }); this.composer.addPass(this.raysPass); }
        this.composer.addPass(new OutputPass());
      }
      if (this._w !== w || this._h !== h) { this.composer.setSize(w, h); this._w = w; this._h = h; }
      if (this.bokeh) {
        this.bokeh.uniforms.focus.value = this.focus;
        this.bokeh.uniforms.aperture.value = this.o.dof.aperture ?? 0.004;
        this.bokeh.uniforms.maxblur.value = this.o.dof.maxblur ?? 0.008;
      }
      if (this.raysPass) { const a = this.raysAt || { x: env.W / 2, y: env.H / 2 }; this.raysPass.uniforms.c.value.set(a.x / env.W, 1 - a.y / env.H); this.raysPass.uniforms.strength.value = (this.o.rays.strength ?? 0.8) * (this.raysGain ?? 1); }
      this.composer.render();
    } else r.render(this.scene, this.camera);
    g.drawImage(r.domElement, 0, 0, env.W, env.H);
  }
  // Frame-pixel position of a world point: { x, y, r } (r = on-screen size of `size` world units
  // at that depth). Feed it to a morph transition as the scene's subject.
  pointOf(v, env, size = 0.3) {
    this.camera.updateMatrixWorld();
    const p = (v.isVector3 ? v.clone() : new THREE.Vector3(...v)), dist = this.camera.position.distanceTo(p); p.project(this.camera);
    const r = size / (2 * dist * Math.tan(this.camera.fov * Math.PI / 360)) * env.H;
    return { x: (p.x * 0.5 + 0.5) * env.W, y: (-p.y * 0.5 + 0.5) * env.H, r };
  }
  // Frame-pixel bounding box of a flat mesh (a screen, a card). Feed it to a dive transition.
  rectOf(mesh, env) {
    this.camera.updateMatrixWorld(); mesh.updateWorldMatrix(true, false);
    const p = mesh.geometry.parameters, hw = p.width / 2, hh = p.height / 2;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const [x, y] of [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]]) {
      const v = new THREE.Vector3(x, y, 0).applyMatrix4(mesh.matrixWorld).project(this.camera);
      const px = (v.x * 0.5 + 0.5) * env.W, py = (-v.y * 0.5 + 0.5) * env.H;
      x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);
    }
    return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
  }
}

// Camera on rails. keys: [{ t, pos:[x,y,z], look:[x,y,z], fov?, ease? }] (ease applies arriving at that key).
// Returns the look target so you can set stage.focus = camera.position.distanceTo(look).
// One continuous curve through every key (monotone cubic per axis, the graph editor's "auto" tangents):
// with { curve: true } the camera keeps its speed through a key. The default instead eases out of each
// framing and eases in to the next (ease.glide). { linear: true } gives the raw per-key eases.
function monoSlopes(xs, ys) {
  const n = xs.length, d = [], m = new Array(n).fill(0);
  for (let k = 0; k < n - 1; k++) d.push((ys[k + 1] - ys[k]) / Math.max(1e-6, xs[k + 1] - xs[k]));
  if (n < 2) return m;
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let k = 1; k < n - 1; k++) {
    if (d[k - 1] * d[k] <= 0) { m[k] = 0; continue; }
    const h0 = xs[k] - xs[k - 1], h1 = xs[k + 1] - xs[k], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0;
    m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k]);
  }
  return m;
}
function monoEval(xs, ys, m, t) {
  const n = xs.length; if (t <= xs[0]) return ys[0]; if (t >= xs[n - 1]) return ys[n - 1];
  let k = 0; while (k < n - 2 && t >= xs[k + 1]) k++;
  const h = xs[k + 1] - xs[k], s = (t - xs[k]) / h, s2 = s * s, s3 = s2 * s;
  return (2 * s3 - 3 * s2 + 1) * ys[k] + (s3 - 2 * s2 + s) * h * m[k] + (-2 * s3 + 3 * s2) * ys[k + 1] + (s3 - s2) * h * m[k + 1];
}
// A hold (two keys with the same framing) becomes a slow creep toward the next framing: the shot
// stays readable but the camera never parks dead still, so the next move starts already in motion.
function creep(keys, amt = 0.07) {
  const same = (p, q) => p.every((v, j) => Math.abs(v - q[j]) < 1e-4);
  return keys.map((k, i) => { const a = keys[i - 1], n = keys[i + 1];
    if (!a || !n || !same(a.pos, k.pos) || !same(a.look, k.look)) return k;
    const mix = (p, q) => p.map((v, j) => v + (q[j] - v) * amt);
    return { ...k, pos: mix(k.pos, n.pos), look: mix(k.look, n.look) }; });
}
export function camPath(cam, keys, t, o = {}) {
  if (!o.curve && !o.linear && keys.length > 1) {   // default: every move eases out of one framing and eases in to the next
    if (!o.still) keys = creep(keys);
    let i = 0; while (i < keys.length - 2 && t >= keys[i + 1].t) i++;
    const a = keys[i], b = keys[i + 1], keep = { inCubic: 1, outCubic: 1 };
    const u = (keep[b.ease] ? ease[b.ease] : ease.glide)(clamp((t - a.t) / Math.max(1e-6, b.t - a.t)));
    const L = (p, q) => p.map((v, j) => v + (q[j] - v) * u), pos = L(a.pos, b.pos), look = L(a.look, b.look);
    cam.position.set(...pos); cam.lookAt(...look);
    if (a.fov || b.fov) cam.fov = (a.fov || cam.fov) + ((b.fov || cam.fov) - (a.fov || cam.fov)) * u;
    return new THREE.Vector3(...look);
  }
  if (o.curve && keys.length > 1) {   // one continuous curve through every key: never slows at a key
    if (!o.still) keys = creep(keys);
    const xs = keys.map(k => k.t), ax = (field, j) => { const ys = keys.map(k => k[field][j]); return monoEval(xs, ys, monoSlopes(xs, ys), t); };
    const pos = [0, 1, 2].map(j => ax('pos', j)), look = [0, 1, 2].map(j => ax('look', j));
    cam.position.set(...pos); cam.lookAt(...look);
    if (keys.some(k => k.fov)) { const ys = keys.map(k => k.fov || cam.fov); cam.fov = monoEval(xs, ys, monoSlopes(xs, ys), t); }
    return new THREE.Vector3(...look);
  }

  let i = 0; while (i < keys.length - 2 && t >= keys[i + 1].t) i++;
  const a = keys[i], b = keys[i + 1] || a;
  let u = b === a ? 0 : clamp((t - a.t) / (b.t - a.t));
  u = ease[b.ease || 'inOutCubic'](u);
  const L = (p, q) => p.map((v, j) => v + (q[j] - v) * u);
  const pos = L(a.pos, b.pos), look = L(a.look, b.look);
  cam.position.set(...pos); cam.lookAt(...look);
  if (a.fov || b.fov) cam.fov = (a.fov || cam.fov) + ((b.fov || cam.fov) - (a.fov || cam.fov)) * u;
  return new THREE.Vector3(...look);
}

// ---------- props (low-poly, block-built: reads as "designed", renders fast) ----------
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0, ...o });
export function box(w, h, d, color, o = {}) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), color?.isMaterial ? color : mat(color, o));
  m.castShadow = true; m.receiveShadow = true; return m;
}

// A screen that shows a canvas (any 2D drawing, or another scene's live buffer).
// Returns a group with .screen (the plane mesh, for rectOf) and .show(canvas).
export function device({ kind = 'laptop', w = 1.0, color = 0x2a2a30 } = {}) {
  const g = new THREE.Group(), sw = w * 0.94, sh = sw * 9 / 16;
  const tex = new THREE.Texture(); tex.colorSpace = THREE.SRGBColorSpace; tex.minFilter = THREE.LinearFilter; tex.generateMipmaps = false;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(sw, sh), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  const lid = new THREE.Group();
  const back = box(w, sh + w * 0.06, w * 0.025, color, { roughness: 0.4, metalness: 0.5 });
  back.position.set(0, (sh + w * 0.06) / 2, 0); screen.position.set(0, (sh + w * 0.06) / 2, w * 0.014);
  lid.add(back, screen);
  if (kind === 'laptop') {
    const base = box(w, w * 0.035, w * 0.66, 0xb9a48c, { roughness: 0.45, metalness: 0.6 }); base.position.y = w * 0.0175;
    const keys = box(w * 0.86, w * 0.004, w * 0.32, 0x1c1c20); keys.position.set(0, w * 0.037, -w * 0.06);
    lid.position.set(0, w * 0.035, -w * 0.33); lid.rotation.x = -0.2;
    g.add(base, keys, lid);
  } else { // monitor on a stand
    const stand = box(w * 0.06, w * 0.28, w * 0.04, 0xbdbdc2, { metalness: 0.7, roughness: 0.3 }); stand.position.y = w * 0.14;
    const foot = box(w * 0.34, w * 0.02, w * 0.2, 0xbdbdc2, { metalness: 0.7, roughness: 0.3 }); foot.position.y = w * 0.01;
    lid.position.y = w * 0.2; g.add(stand, foot, lid);
  }
  g.screen = screen;
  g.show = canvas => { tex.image = canvas; tex.needsUpdate = true; };
  return g;
}

export function bookshelf({ w = 6, h = 3, rows = 4, depth = 0.35, seed = 7, wood = 0x3a2416,
  palette = [0x8a3b2e, 0xc9a66b, 0x2f4a5a, 0x6b7a52, 0xd8d2c4, 0x40342c, 0xa85a3c, 0x1f2a36] } = {}) {
  const g = new THREE.Group(), r = rng(seed), rh = h / rows;
  const backing = box(w, h, 0.04, 0x21140c); backing.position.set(0, h / 2, -depth / 2); g.add(backing);
  for (let i = 0; i <= rows; i++) { const s = box(w, 0.05, depth, wood); s.position.set(0, i * rh, 0); g.add(s); }
  for (let i = 0; i < rows; i++) {
    let x = -w / 2 + 0.08;
    while (x < w / 2 - 0.12) {
      if (r() < 0.12) { x += 0.1 + r() * 0.25; continue; }      // gaps make it look lived-in
      const bw = 0.035 + r() * 0.05, bh = rh * (0.55 + r() * 0.32);
      const b = box(bw, bh, depth * 0.7, palette[Math.floor(r() * palette.length)]);
      b.position.set(x + bw / 2, i * rh + 0.025 + bh / 2, 0); b.rotation.z = r() < 0.08 ? -0.18 : 0;
      g.add(b); x += bw + 0.004;
    }
  }
  return g;
}

// Blocks that fly in and assemble into a shape. cells: [[x,y,z], ...] grid coordinates.
// Call .assemble(u) with u = 0..1 (drive it with time). Deterministic scatter from `seed`.
export function voxels(cells, { size = 0.12, color = 0xf2ede4, seed = 3, spread = 4 } = {}) {
  const geo = new THREE.BoxGeometry(size * 0.94, size * 0.94, size * 0.94);
  const mesh = new THREE.InstancedMesh(geo, mat(color, { roughness: 0.55 }), cells.length);
  mesh.castShadow = true; mesh.receiveShadow = true;
  const r = rng(seed), d = new THREE.Object3D();
  const from = cells.map(() => [(r() - 0.5) * spread, (r() - 0.5) * spread, (r() - 0.5) * spread, r() * 6, r() * 6, r()]);
  mesh.assemble = u => {
    cells.forEach((c, i) => {
      const f = from[i], e = ease.outCubic(clamp((u - f[5] * 0.55) / 0.45));
      d.position.set(f[0] + (c[0] * size - f[0]) * e, f[1] + (c[1] * size - f[1]) * e, f[2] + (c[2] * size - f[2]) * e);
      d.rotation.set(f[3] * (1 - e), f[4] * (1 - e), 0); d.scale.setScalar(0.2 + 0.8 * e);
      d.updateMatrix(); mesh.setMatrixAt(i, d.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  mesh.assemble(1);
  return mesh;
}

// Warm practical key (a cone from above), soft fill, cool rim. The look of the reference desks.
export function lightRig(scene, { key = 0xffc890, keyPos = [0.4, 3.2, 1.6], target = [0, 0.3, 0], intensity = 60, fill = 0.35, rim = 0x5a7cff } = {}) {
  const spot = new THREE.SpotLight(key, intensity, 14, 0.62, 0.85, 1.6);
  spot.position.set(...keyPos); spot.target.position.set(...target); spot.castShadow = true;
  spot.shadow.mapSize.set(2048, 2048); spot.shadow.bias = -0.0004; spot.shadow.radius = 6;
  const hemi = new THREE.HemisphereLight(0xffe2c4, 0x1a1210, fill);
  const rimL = new THREE.DirectionalLight(rim, 0.5); rimL.position.set(-3, 2, -2);
  scene.add(spot, spot.target, hemi, rimL);
  return { spot, hemi, rimL };
}
