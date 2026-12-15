// film.js — the whole video, top to bottom. Every time below comes from the voiceover's word
// clock (assets/words.json), so re-recording the VO retimes the film without touching the shots.
import { Film, loadWords, loadFont, ease, prog, lerp, drift, row, widthOf, tr, ui, apps, Stage, THREE, camPath, box, device, bookshelf, voxels, lightRig } from './engine/index.js';

await loadFont('Anton', './assets/fonts/Anton-Regular.ttf');   // the loud voice (SIL Open Font License)
const W = await loadWords('./assets/words.json');
const ACCENT = '#ff5a4d', PAPER = '#f6efe6';

const film = new Film({ width: 1920, height: 1080, fps: 30, duration: 12.0, look: { vignette: 0.42, grain: 0.055 } });
export default film;

// ---- the beats (all from spoken words) ----
const NO1 = W.t('no', 0), NO2 = W.t('no', 1), NO3 = W.t('no', 2);
const CUT_CODE = W.t('just') - 0.09;      // "Just a script..."
const CUT_CORAL = W.t('so') - 0.08;       // "So don't edit it."
const DIRECT = W.t('direct');

// Frozen frames of this film, used as thumbnails inside the film (filled in film.prepare).
let stills = [];
film.prepare = () => { stills = [film.still('desk', 1.3), film.still('desk', NO2 + 0.6), film.still('desk', NO3 + 0.5), film.still('coral', 11.2)]; };

// The editing app runs on the big monitor in scene 1 and on a card in scene 3.
const editorScr = apps.screen(1280, 720);
const runEditor = T => apps.timeline(editorScr.g, { w: 1280, h: 720, t: T, accent: ACCENT, preview: stills[0] });

// =====================================================================================
// SCENE 1 — the desk. One continuous camera move with four beats: drift, punch in, whip to the
// monitor (where the editing software is busy), push into its keyframe graph, then swing to the
// laptop and dive into it. No cuts inside this scene; the camera does the editing.
// =====================================================================================
const desk = new Stage({ fov: 32, bg: 0x0d0806, fog: [0x0d0806, 5, 11], exposure: 1.15, dof: { aperture: 0.009, maxblur: 0.012 } });
{
  const top = box(6, 0.1, 2.4, 0x6e4326, { roughness: 0.6 }); top.position.set(0, -0.05, -0.2);
  const shelf = bookshelf({ w: 9, h: 3.6, rows: 5, seed: 11 }); shelf.position.set(0, -0.9, -2.6);
  const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.08, 0.2, 24), new THREE.MeshStandardMaterial({ color: 0xe0503f, roughness: 0.5 }));
  mug.position.set(0.98, 0.1, 0.35); mug.castShadow = true;
  const notebook = box(0.5, 0.03, 0.7, 0x1d2430); notebook.position.set(-0.95, 0.015, 0.55); notebook.rotation.y = 0.3;
  desk.add(top, shelf, mug, notebook);
  const lamp = new THREE.Group();
  const lbase = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.15, 0.03, 24), new THREE.MeshStandardMaterial({ color: 0x18181c, roughness: 0.4, metalness: 0.6 })); lbase.position.y = 0.015;
  const arm = box(0.025, 0.75, 0.025, 0x18181c, { metalness: 0.6, roughness: 0.4 }); arm.position.set(0, 0.38, 0); arm.rotation.z = 0.22;
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.2, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0x18181c, side: THREE.DoubleSide, roughness: 0.5 })); head.position.set(-0.13, 0.78, 0.05); head.rotation.z = -0.5;
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffd9a0 })); bulb.position.set(-0.11, 0.74, 0.05);
  const lampLight = new THREE.PointLight(0xffb866, 2.2, 3.5, 1.6); lampLight.position.copy(bulb.position);
  lamp.add(lbase, arm, head, bulb, lampLight); lamp.position.set(1.3, 0, -0.55); lamp.scale.setScalar(1.35); desk.add(lamp);
  lightRig(desk.scene, { keyPos: [0.5, 3.4, 1.4], target: [0, 0.2, -0.3], intensity: 85, fill: 0.3 });
  const glow = new THREE.PointLight(0xffb070, 9, 7, 1.8); glow.position.set(0, 2.3, -1.6); desk.add(glow);
}
const laptop = device({ kind: 'laptop', w: 1.35 }); laptop.position.set(0.25, 0, -0.1); desk.add(laptop);
const monitor = device({ kind: 'monitor', w: 1.9 }); monitor.position.set(-1.75, 0, -1.0); monitor.rotation.y = 0.32; desk.add(monitor);
monitor.show(editorScr);

// camera marks, measured from the props so the framing survives moving the furniture
const scr = new THREE.Vector3(), mon = new THREE.Vector3();
laptop.updateWorldMatrix(true, true); laptop.screen.getWorldPosition(scr);
monitor.updateWorldMatrix(true, true); monitor.screen.getWorldPosition(mon);
const mq = monitor.getWorldQuaternion(new THREE.Quaternion());
const N = new THREE.Vector3(0, 0, 1).applyQuaternion(mq), RV = new THREE.Vector3(1, 0, 0).applyQuaternion(mq);
const onMon = (u, v, d = 0) => [mon.x + RV.x * u + N.x * d, mon.y + v + N.y * d, mon.z + RV.z * u + N.z * d];  // point on/in front of the monitor
const deskCam = [
  { t: 0, pos: [-0.1, 1.2, 4.1], look: [-0.5, 0.6, -0.5] },                                             // wide, drifting right
  { t: NO1 - 0.04, pos: [0.55, 1.0, 3.5], look: [-0.4, 0.58, -0.5], ease: 'inOutCubic' },
  { t: NO1 + 0.24, pos: [0.42, 0.86, 2.85], look: [-0.35, 0.55, -0.5], ease: 'outCubic' },               // punch in on "No camera"
  { t: NO2 - 0.2, pos: [0.4, 0.85, 2.76], look: [-0.35, 0.55, -0.5], ease: 'linear' },                   // creep
  { t: NO2 + 0.2, pos: onMon(0.05, -0.2, 1.42), look: onMon(0, -0.27), ease: 'inOutCubic' },             // whip to the timeline tracks
  { t: NO3 - 0.12, pos: onMon(0.05, -0.2, 1.33), look: onMon(0, -0.27), ease: 'linear' },
  { t: NO3 + 0.24, pos: onMon(0.42, 0.1, 0.98), look: onMon(0.4, 0.1), ease: 'inOutCubic' },             // slide up into the keyframe graph
  { t: CUT_CODE - 0.72, pos: onMon(0.42, 0.1, 0.93), look: onMon(0.4, 0.1), ease: 'linear' },
  { t: CUT_CODE - 0.2, pos: [0.3, 0.8, 1.75], look: [scr.x, scr.y + 0.02, scr.z], ease: 'inCubic' },     // swing to the laptop, accelerating
  { t: CUT_CODE + 0.3, pos: [scr.x, scr.y + 0.14, 0.78], look: [scr.x, scr.y, scr.z], ease: 'linear' },  // ...and straight into the screen
];
const FAST = [[NO1 - 0.04, NO1 + 0.24], [NO2 - 0.2, NO2 + 0.2], [NO3 - 0.12, NO3 + 0.24], [CUT_CODE - 0.72, 99]];

film.scene({
  id: 'desk', start: 0,
  draw(g, t, env) {
    runEditor(env.T); monitor.show(editorScr);
    laptop.show(film.buffer('code', env.T));                     // next scene, live, on the laptop
    const look = camPath(desk.camera, deskCam, t);
    desk.camera.position.x += drift(t, 1, 0.6) * 0.012; desk.camera.position.y += drift(t, 2, 0.5) * 0.008;   // handheld life
    desk.focus = desk.camera.position.distanceTo(look);
    desk.render(g, env);
    ui.dust(g, env.W, env.H, t, { n: 34, seed: 4, size: 5, alpha: 0.35 });                                    // dust in the lamp light
    if (t < 0.3) { g.fillStyle = `rgba(0,0,0,${0.5 * (1 - ease.outCubic(prog(t, 0, 0.3)))})`; g.fillRect(0, 0, env.W, env.H); }
  },
  blur: t => (FAST.some(([a, b]) => t >= a && t <= b) ? 7 : 1),  // real motion blur whenever the camera is travelling
  portal: env => desk.rectOf(laptop.screen, env),
  captions: [
    ...row(film, { x: 640, y: 200, size: 80, out: NO1 - 0.12 }, [
      { text: 'You', t: W.t('you') }, { text: "didn't", t: W.t("didn't") }, { text: 'film', t: W.t('film') }]),
    { text: 'this.', t: W.t('this'), out: NO1 - 0.1, x: 1010, y: 360, size: 170, color: ACCENT, anim: 'pop', sfx: 'pop', gain: 0.5 },
    { text: 'NO CAMERA.', font: 'key', t: NO1, strike: NO2 - 0.3, out: NO2 - 0.12, x: 130, y: 930, size: 190, rot: -3, sfx: 'impact', gain: 0.4, strikeColor: ACCENT },
    { text: 'NO TIMELINE.', font: 'key', t: NO2 + 0.06, strike: NO3 - 0.3, out: NO3 - 0.1, x: 120, y: 330, size: 200, rot: 2, sfx: 'impact', gain: 0.4, strikeColor: ACCENT },
    { text: 'NO KEYFRAMES.', font: 'key', t: NO3 + 0.06, strike: W.end('keyframes') + 0.02, out: CUT_CODE - 0.42, x: 150, y: 960, size: 200, rot: -2, sfx: 'impact', gain: 0.4, strikeColor: ACCENT },
  ],
});
film.sfx(NO2 - 0.22, 'whoosh', 0.55); film.sfx(NO3 - 0.14, 'swish', 0.6);

// =====================================================================================
// SCENE 2 — inside the laptop: a working code editor. It fills the frame as we arrive, then
// slides down to make room for the line. Everything in it is running: code types, the log
// streams, the progress bar and preview follow the real frame number.
// =====================================================================================
const LINES = [
  'import { Film, tr } from "./engine"',
  'const film = new Film({ fps: 30 })',
  '',
  'film.scene({ id: "desk", start: 0,',
  '  draw(g, t) {',
  '    camera.push(t)          // every frame',
  '    type.rise("NO KEYFRAMES")',
  '  },',
  '})',
  'film.transition("code", tr.dive())',
];
const LOGS = [
  { t: 0.3, text: '$ node tools/render.mjs --out final.mp4' },
  { t: 1.4, text: 'film.js loaded: 3 scenes, 2 transitions' },
  { t: 2.6, text: 'voice clock: 26 words, 11.04 s', color: '#a8d88c' },
  { t: 3.8, text: 'rendering 1920x1080 @ 30 fps ...' },
  { t: 7.0, text: 'motion blur: 18 samples on cut 2', color: '#82b1ff' },
];
film.scene({
  id: 'code', start: CUT_CODE,
  draw(g, t, env) {
    const { W: w, H: h, T } = env;
    ui.bg(g, w, h, '#232432', '#0b0b11', 0.35, 0.3, 0.85);
    const dock = ease.inOutCubic(prog(t, 0.1, 0.7));             // full frame on arrival -> docked window
    const push = ease.outCubic(prog(t, 0.8, 4));                 // then a slow push so it never stops
    g.translate(w / 2, h * 0.7); g.scale(1 + push * 0.035, 1 + push * 0.035); g.translate(-w / 2, -h * 0.7);
    const fr = Math.max(0, Math.round(T * env.fps));
    apps.ide(g, {
      x: lerp(0, 110, dock), y: lerp(0, 468, dock), w: lerp(w, 1700, dock), h: lerp(h, 590, dock), radius: 16 * dock, s: env.s,
      T, typeT: T + 3.4, cps: 24, codeSize: 30, lines: LINES, highlight: T >= W.t('one') ? 5 : -1, accent: ACCENT, logs: LOGS,
      progress: T / film.duration, frameText: `frame ${String(fr).padStart(4, '0')} / ${String(Math.round(film.duration * env.fps)).padStart(4, '0')}`,
      preview: stills.length ? stills[Math.floor(T * 2.5) % stills.length] : null,
      strip: stills.map((img, i) => ({ img, t: W.t('per') + i * 0.11 })),
    });
  },
  captions: [
    ...row(film, { x: 190, y: 200, size: 68, t: 0 }, [
      { text: 'Just', t: W.t('just') + 0.1 }, { text: 'a', t: W.t('a') + 0.1 }, { text: 'script,', t: W.t('script') }, { text: 'and', t: W.t('and') }]),
    { text: 'ONE LINE OF CODE', font: 'key', t: W.t('one'), stagger: 0.04, x: 180, y: 420, size: 200, color: ACCENT, sfx: 'impact', gain: 0.38 },
    { text: 'per frame.', t: W.t('per'), x: 180 + widthOf(film, { text: 'ONE LINE OF CODE', font: 'key', size: 200 }) + 40, y: 420, size: 68, sfx: 'tick', gain: 0.6 },
  ],
});
film.transition('code', tr.dive({ dur: 0.62, lead: 0.62, radius: 10 }));
film.sfx(CUT_CODE - 1.9, 'riser', 0.3);

// =====================================================================================
// SCENE 3 — the payoff. The frame is pinched and stretched like a rubber sheet into flat
// colour (mesh warp). The editing app comes back as a small picture-in-picture card, gets
// struck out with the word, and is flicked away as the play button assembles in its place.
// =====================================================================================
const stageC = new Stage({ fov: 30, bg: null, exposure: 1.1 });
const cells = []; for (let y = -5; y <= 5; y++) for (let x = 0; x <= 5 - Math.abs(y); x++) for (let z = 0; z < 2; z++) cells.push([x - 2.5, y, z - 0.5]);
const play = voxels(cells, { size: 0.21, color: 0xfbf3e8, seed: 5, spread: 9 });
const playG = new THREE.Group(); playG.add(play); playG.position.set(2.75, 0.05, 0); stageC.add(playG);
{
  const d = new THREE.DirectionalLight(0xffffff, 2.6); d.position.set(-2.5, 3.5, 4); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); d.shadow.bias = -0.0005;
  Object.assign(d.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 20 });
  stageC.add(d, new THREE.HemisphereLight(0xffe9df, 0x7a2c20, 1.1));
  stageC.camera.position.set(0, 0, 9); stageC.camera.lookAt(0, 0, 0);
}
const STRIKE3 = W.end('it', 0) + 0.12;
film.scene({
  id: 'coral', start: CUT_CORAL,
  draw(g, t, env) {
    const { W: w, H: h, T } = env;
    const settle = ease.outCubic(prog(t, -0.2, 2.6));            // background keeps easing in after the warp
    g.save(); g.translate(w / 2, h / 2); g.scale(1.12 - settle * 0.12, 1.12 - settle * 0.12); g.translate(-w / 2, -h / 2);
    ui.bg(g, w, h, '#f08a6f', '#c24a37', 0.62 + drift(t, 2, 0.3) * 0.03, 0.48, 0.75);
    g.restore();
    ui.dust(g, w, h, t, { n: 22, seed: 12, size: 7, alpha: 0.28, color: '255,240,225', speed: 0.8 });
    // picture-in-picture: the editing app, alive, on a tilted card
    const inU = prog(T, CUT_CORAL - 0.12, 0.5), outU = ease.inCubic(prog(T, DIRECT - 0.12, 0.34));
    if (inU > 0 && outU < 1) {
      runEditor(T);
      const k = ease.outBack(inU), dim = ease.outCubic(prog(T, STRIKE3, 0.25));
      const cx = 1090 + drift(t, 7, 0.7) * 10 + outU * 1100, cy = 215 + (1 - k) * 90 + drift(t, 8, 0.6) * 8 - outU * 420;
      ui.card(g, { x: cx, y: cy, w: 700, h: 410, rot: 5 + drift(t, 9, 0.5) * 0.8 + outU * 28, radius: 20, fill: '#0f1014', scale: 0.55 + 0.45 * k, shadow: 0.5, s: env.s }, (g2, cw, ch) => {
        g2.drawImage(editorScr, 8, 8, cw - 16, ch - 16);
        if (dim > 0) { g2.fillStyle = `rgba(30,10,20,${0.55 * dim})`; g2.fillRect(0, 0, cw, ch); g2.strokeStyle = '#2b1430'; g2.lineWidth = 16; g2.lineCap = 'round'; g2.beginPath(); g2.moveTo(40, ch - 50); g2.lineTo(40 + (cw - 80) * dim, ch - 50 - (ch - 100) * dim); g2.stroke(); }
      });
    }
    play.assemble(prog(T, DIRECT - 0.3, 1.15));
    playG.rotation.y = lerp(-1.2, -0.42, ease.outCubic(prog(T, DIRECT - 0.3, 2.4))) + drift(t, 4, 0.5) * 0.03;
    playG.rotation.x = 0.16 + drift(t, 5, 0.4) * 0.02;
    playG.scale.setScalar(0.94 + 0.06 * ease.outBack(prog(T, DIRECT, 0.35)));
    stageC.render(g, env);
  },
  captions: [
    ...row(film, { x: 200, y: 330, size: 64, out: DIRECT - 0.04 }, [{ text: 'So', t: W.t('so') + 0.12 }, { text: "don't", t: W.t("don't") }]),
    { text: 'EDIT IT.', font: 'key', t: W.t('edit'), strike: STRIKE3, out: DIRECT - 0.02, x: 195, y: 560, size: 200, color: PAPER, strikeColor: '#2b1430', strikeDim: 0.4, sfx: 'impact', gain: 0.36 },
    { text: 'DIRECT IT.', font: 'key', t: DIRECT, stagger: 0.035, x: 190, y: 640, size: 250, color: PAPER, sfx: 'sub', gain: 0.7 },
    { text: `film.js  /  ${Math.round(12.0 * 30)} frames  /  0 keyframes`, font: 'mono', t: DIRECT + 0.4, cps: 48, x: 200, y: 745, size: 44, color: 'rgba(255,248,238,0.85)', shadow: false, sfx: 'tick', gain: 0.5 },
  ],
});
film.transition('coral', tr.meshWarp({ dur: 0.66, lead: 0.55 }));
film.sfx(DIRECT - 0.14, 'whoosh', 0.5);
