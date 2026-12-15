// Studio: real 3D lit like a product shoot. Every frame is the average of many renders, and between them the light
// moves across its own area, the camera across its lens, and time across the shutter. Soft shadows, dark contacts,
// depth of field and motion blur then come from one mechanism. Read references/light.md before setting lights.
//
// <Studio make={(kit) => stage} view={(t) => view} />   t is a frame number and may be fractional.
// Render with --gl=angle-egl (or the backend that works on the machine) and a generous --timeout.
import { useFrame, useThree } from '@react-three/fiber';
import { ThreeCanvas } from '@remotion/three';
import { useLayoutEffect, useMemo } from 'react';
import { random, useCurrentFrame, useVideoConfig } from 'remotion';
import { ACESFilmicToneMapping, AdditiveBlending, CanvasTexture, Color, DirectionalLight, FloatType, HalfFloatType, LinearFilter, Mesh, MeshBasicMaterial, MeshPhysicalMaterial, OrthographicCamera, PCFShadowMap, PerspectiveCamera, PlaneGeometry, PMREMGenerator, PointLight, RepeatWrapping, SRGBColorSpace, Scene, ShaderMaterial, Vector3, WebGLRenderTarget, type Texture, type WebGLRenderer } from 'three';

export type Sample = { /** 0 to 1, spread evenly */ u: number; v: number; i: number; n: number };
export type Stage = { scene: Scene; /** pose everything for time t; called once per sample */ update: (t: number, s: Sample) => void };
export type View = { from: [number, number, number]; at: [number, number, number]; /** degrees; 15 to 30 looks like a product lens */ fov: number; /** distance in focus; default is `at` */ focus?: number; /** lens opening in scene units; 0 is all sharp */ aperture?: number };
type Surface = 'matte' | 'stone' | 'clay' | 'plaster' | 'metal' | 'gloss' | 'wood';

const halton = (i: number, b: number) => { let f = 1; let r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export const onDisc = (u: number, v: number): [number, number] => { const r = Math.sqrt(u); return [r * Math.cos(v * Math.PI * 2), r * Math.sin(v * Math.PI * 2)]; };

// Grey surface maps drawn once from seeded noise. Perfect surfaces are what makes 3D look like a default.
const surfaceMap = (kind: Surface, seed: string) => {
  const N = 512; const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d')!;
  const im = x.createImageData(N, N);
  const cells = (size: number) => { const g = Math.max(1, Math.round(N / size)); const t = Array.from({ length: g * g }, (_, i) => random(`${seed}${size}${i}`)); return (px: number, py: number) => { const fx = (px / N) * g; const fy = (py / N) * g; const ix = Math.floor(fx); const iy = Math.floor(fy); const sx = fx - ix; const sy = fy - iy; const s = (a: number) => a * a * (3 - 2 * a); const at = (a: number, b: number) => t[((b + g) % g) * g + ((a + g) % g)]; const u = s(sx); const w = s(sy); return (at(ix, iy) * (1 - u) + at(ix + 1, iy) * u) * (1 - w) + (at(ix, iy + 1) * (1 - u) + at(ix + 1, iy + 1) * u) * w; }; };
  const big = cells(128); const mid = cells(32); const small = cells(8); const tiny = cells(2);
  for (let py = 0; py < N; py++) for (let px = 0; px < N; px++) {
    let v = 0.5;
    if (kind === 'metal') v = 0.5 + (cells2(seed, py) - 0.5) * 0.22 + (tiny(px, py) - 0.5) * 0.06;
    else if (kind === 'wood') v = 0.5 + 0.28 * Math.sin((px / N * 22 + mid(px, py >> 2) * 2.2 + big(px, py >> 3) * 5) * 2) + (tiny(px, py >> 4) - 0.5) * 0.35;
    else if (kind === 'stone') { v = 0.62 + (big(px, py) - 0.5) * 0.3 + (mid(px, py) - 0.5) * 0.25 + (tiny(px, py) - 0.5) * 0.14; if (small(px, py) > 0.8) v -= (small(px, py) - 0.8) * 2.2; }
    else if (kind === 'plaster') v = 0.5 + (big(px, py) - 0.5) * 0.5 + (mid(px, py) - 0.5) * 0.4 + (small(px, py) - 0.5) * 0.15 + (tiny(px, py) - 0.5) * 0.06;
    else v = 0.5 + (small(px, py) - 0.5) * 0.25 + (tiny(px, py) - 0.5) * 0.35;
    const b = Math.max(0, Math.min(255, v * 255)); im.data.set([b, b, b, 255], (py * N + px) * 4);
  }
  x.putImageData(im, 0, 0);
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 8; return t;
};
const cells2 = (seed: string, y: number) => random(`${seed}line${y}`);

const makeKit = (gl: WebGLRenderer) => ({
  /** A material with believable roughness and fine relief. `scale` repeats the pattern: higher is finer. */
  surface(kind: Surface, color: string, { scale = 2, relief = 1, tint = 0 }: { scale?: number; relief?: number; /** 0 to 1: let the pattern darken the colour */ tint?: number } = {}) {
    const map = surfaceMap(kind, `${kind}${color}`); map.repeat.set(scale, scale);
    const p = { matte: [0.7, 0, 0.2], stone: [0.78, 0, 0.9], clay: [0.85, 0, 0.5], plaster: [0.95, 0, 1.4], metal: [0.42, 1, 0.06], gloss: [0.32, 0, 0.04], wood: [0.5, 0, 0.35] }[kind];
    let colorMap: Texture | null = null;
    if (tint > 0) { const src = map.image as HTMLCanvasElement; const c = document.createElement('canvas'); c.width = c.height = src.width; const x = c.getContext('2d')!; x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.globalAlpha = tint; x.drawImage(src, 0, 0); colorMap = new CanvasTexture(c); colorMap.colorSpace = SRGBColorSpace; colorMap.wrapS = colorMap.wrapT = RepeatWrapping; colorMap.repeat.copy(map.repeat); colorMap.anisotropy = 8; }
    return new MeshPhysicalMaterial({ color, map: colorMap, roughness: p[0], metalness: p[1], roughnessMap: map, bumpMap: map, bumpScale: p[2] * relief, clearcoat: kind === 'gloss' ? 1 : 0, clearcoatRoughness: 0.08 });
  },
  /** What shiny things reflect. Each card: position, width, height, power, tint. Keep the room dark and the cards few. */
  reflections(cards: { at: [number, number, number]; w: number; h: number; power: number; tint?: string }[], room = 0.02) {
    const s = new Scene(); s.background = new Color(room, room, room);
    for (const k of cards) { const m = new Mesh(new PlaneGeometry(k.w, k.h), new MeshBasicMaterial({ color: new Color(k.tint ?? '#fff').multiplyScalar(k.power), side: 2 })); m.position.set(...k.at); m.lookAt(0, 0, 0); s.add(m); }
    return new PMREMGenerator(gl).fromScene(s, 0.01).texture;
  },
  /** Main light with a size. `place(sample)` moves it across its area: larger size, softer shadow. */
  key({ color = '#ffffff', power = 3, from, size = 1, reach = 5 }: { color?: string; power?: number; from: [number, number, number]; size?: number; reach?: number }) {
    const light = new DirectionalLight(color, power); light.castShadow = true; light.shadow.mapSize.set(2048, 2048); light.shadow.bias = -0.0002; light.shadow.normalBias = 0.004;
    Object.assign(light.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 0.1, far: 40 });
    return { light, place: (s: Sample) => { const [a, b] = onDisc(s.u, s.v); light.position.set(from[0] + a * size, from[1], from[2] + b * size); } };
  },
  /** Soft light from everywhere above. It is what makes corners and contacts go dark. */
  sky({ color = '#dfe8ff', power = 0.8, reach = 6 }: { color?: string; power?: number; reach?: number } = {}) {
    const light = new DirectionalLight(color, power); light.castShadow = true; light.shadow.mapSize.set(1024, 1024); light.shadow.bias = -0.0004; light.shadow.normalBias = 0.008;
    Object.assign(light.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 0.1, far: 40 });
    return { light, place: (s: Sample) => { const [a, b] = onDisc((s.u + 0.37) % 1, (s.v * 7) % 1); light.position.set(a * 14, Math.sqrt(Math.max(0.05, 1 - a * a - b * b)) * 14, b * 14); } };
  },
  /** A light that sits in the scene, for things that glow. Move it to a new point of the glowing shape for every sample. */
  lamp({ color = '#ffffff', power = 10 }: { color?: string; power?: number }) {
    const light = new PointLight(color, power, 0, 2); light.castShadow = true; light.shadow.mapSize.set(512, 512); light.shadow.bias = -0.002; light.shadow.normalBias = 0.01; light.shadow.camera.near = 0.02; light.shadow.camera.far = 30; light.shadow.radius = 1;
    return light;
  },
  /** Words as a surface in the set, so the scene's own light reveals them. Returns a mesh `height` units tall. */
  words(text: string, { font, weight = 600, color = '#ffffff', height = 1, track = -0.03, roughness = 0.8 }: { font: string; weight?: number; color?: string; height?: number; track?: number; roughness?: number }) {
    const px = 512; const c = document.createElement('canvas'); const x = c.getContext('2d')!; const set = () => { x.font = `${weight} ${px * 0.72}px ${font}`; x.letterSpacing = `${track}em`; x.textBaseline = 'middle'; };
    set(); const w = Math.ceil(x.measureText(text).width + px * 0.2); c.width = w; c.height = px; set(); x.fillStyle = '#000'; x.fillRect(0, 0, w, px); x.fillStyle = '#fff'; x.fillText(text, px * 0.1, px * 0.52);
    const t = new CanvasTexture(c); t.anisotropy = 8;
    const m = new Mesh(new PlaneGeometry((w / px) * height, height), new MeshPhysicalMaterial({ color, roughness, alphaMap: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.receiveShadow = true; return m;
  },
});
export type Kit = ReturnType<typeof makeKit>;

const VERT = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const pass = (frag: string, uniforms: Record<string, { value: unknown }>, extra = {}) => { const s = new Scene(); const m = new ShaderMaterial({ uniforms, vertexShader: VERT, fragmentShader: frag, depthTest: false, depthWrite: false, ...extra }); s.add(new Mesh(new PlaneGeometry(2, 2), m)); return { s, m }; };
const LEVELS = 6;

const engine = (gl: WebGLRenderer, W: number, H: number, samples: number) => {
  const one = new WebGLRenderTarget(W, H, { type: HalfFloatType }); const sum = new WebGLRenderTarget(W, H, { type: FloatType });
  const add = pass('uniform sampler2D t;uniform float w;varying vec2 u;void main(){gl_FragColor=vec4(min(texture2D(t,u).rgb,vec3(60.))*w,1.);}', { t: { value: one.texture }, w: { value: 1 / samples } }, { blending: AdditiveBlending });
  const down = pass('uniform sampler2D t;uniform vec2 p;varying vec2 u;void main(){vec3 c=texture2D(t,u).rgb*.25;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,mod(float(i),2.)<.5?-1.:1.);c+=texture2D(t,u+o*p).rgb*.1875;}gl_FragColor=vec4(c,1.);}', { t: { value: null }, p: { value: [0, 0] } });
  const up = pass('uniform sampler2D t;uniform vec2 p;varying vec2 u;void main(){vec3 c=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)c+=texture2D(t,u+vec2(x,y)*p).rgb*(x==0?2.:1.)*(y==0?2.:1.)/16.;gl_FragColor=vec4(c,1.);}', { t: { value: null }, p: { value: [0, 0] } }, { blending: AdditiveBlending });
  const chain = Array.from({ length: LEVELS }, (_, i) => new WebGLRenderTarget(Math.max(2, W >> (i + 1)), Math.max(2, H >> (i + 1)), { type: HalfFloatType, minFilter: LinearFilter, magFilter: LinearFilter }));
  const out = pass(`uniform sampler2D t;uniform sampler2D b;uniform float glow;uniform float vig;uniform float grain;uniform float seed;varying vec2 u;
    float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031+seed*.013);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    void main(){vec3 c=mix(texture2D(t,u).rgb,texture2D(b,u).rgb/${LEVELS}.,glow);vec2 d=u-.5;c*=1.-dot(d,d)*vig;gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    float n=h(gl_FragCoord.xy)+h(gl_FragCoord.xy+71.7)-1.;gl_FragColor.rgb+=n*grain*(1.-.5*dot(gl_FragColor.rgb,vec3(.33)));}`, { t: { value: sum.texture }, b: { value: chain[0].texture }, glow: { value: 0 }, vig: { value: 0 }, grain: { value: 0 }, seed: { value: 0 } });
  return { one, sum, add, down, up, chain, out, flat: new OrthographicCamera(-1, 1, 1, -1, 0, 1) };
};

type Props = { make: (kit: Kit) => Stage; view: (t: number) => View; /** 16 to check, 48 to 96 to deliver */ samples?: number; exposure?: number; /** 0 to 0.2 */ glow?: number; vignette?: number; grain?: number; /** degrees; 180 is the film norm */ shutter?: number };
const Draw = ({ make, view, samples = 48, exposure = 1, glow = 0.06, vignette = 0.5, grain = 0.02, shutter = 180, f, W, H }: Props & { f: number; W: number; H: number }) => {
  const gl = useThree((s) => s.gl);
  useFrame(() => {}, 1); // this component draws; the default draw is off
  const stage = useMemo(() => make(makeKit(gl)), [gl, make]);
  const e = useMemo(() => engine(gl, W, H, samples), [gl, W, H, samples]);
  const cam = useMemo(() => new PerspectiveCamera(25, W / H, 0.02, 200), [W, H]);
  useLayoutEffect(() => {
    gl.autoClear = false; gl.shadowMap.enabled = true; gl.shadowMap.type = PCFShadowMap; gl.toneMapping = ACESFilmicToneMapping; gl.toneMappingExposure = exposure; gl.setClearColor(0, 1);
    const to = (t: WebGLRenderTarget | null, s: Scene, clear = true) => { gl.setRenderTarget(t); if (clear) gl.clear(); gl.render(s, e.flat); };
    gl.setRenderTarget(e.sum); gl.clear();
    for (let i = 0; i < samples; i++) {
      const t = Math.max(0, f + ((i + 0.5) / samples - 0.5) * (shutter / 360));
      stage.update(t, { u: halton(i + 1, 2), v: halton(i + 1, 3), i, n: samples });
      const v = view(t); const from = new Vector3(...v.from); const at = new Vector3(...v.at); const dir = at.clone().sub(from);
      const aim = from.clone().add(dir.clone().normalize().multiplyScalar(v.focus ?? dir.length()));
      cam.fov = v.fov; cam.position.copy(from); cam.up.set(0, 1, 0); cam.lookAt(aim); cam.updateProjectionMatrix();
      if (v.aperture) { const [a, b] = onDisc(halton(i + 1, 5), halton(i + 1, 7)); cam.position.add(new Vector3(a * v.aperture, b * v.aperture, 0).applyQuaternion(cam.quaternion)); cam.lookAt(aim); }
      cam.setViewOffset(W, H, halton(i + 1, 11) - 0.5, halton(i + 1, 13) - 0.5, W, H); cam.updateMatrixWorld();
      gl.setRenderTarget(e.one); gl.clear(); gl.render(stage.scene, cam);
      to(e.sum, e.add.s, false);
    }
    // glow: the picture blurred at several sizes and mixed back, as light spreads inside a lens
    let src = e.sum; for (const c of e.chain) { e.down.m.uniforms.t.value = src.texture; e.down.m.uniforms.p.value = [1 / src.width, 1 / src.height]; to(c, e.down.s); src = c; }
    for (let i = LEVELS - 1; i > 0; i--) { e.up.m.uniforms.t.value = e.chain[i].texture; e.up.m.uniforms.p.value = [1 / e.chain[i].width, 1 / e.chain[i].height]; to(e.chain[i - 1], e.up.s, false); }
    const q = e.out.m.uniforms; q.glow.value = glow; q.vig.value = vignette; q.grain.value = grain; q.seed.value = f; to(null, e.out.s);
  }, [f, gl, stage, e, cam, view, samples, exposure, glow, vignette, grain, shutter, W, H]);
  return null;
};

export const Studio = (p: Props) => {
  const f = useCurrentFrame(); const { width: W, height: H } = useVideoConfig();
  return <ThreeCanvas width={W} height={H} gl={{ antialias: false, preserveDrawingBuffer: true }}><Draw {...p} f={f} W={W} H={H} /></ThreeCanvas>;
};
