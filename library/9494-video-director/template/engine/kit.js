// kit.js — smooth, studio-render props ("looks like a clean Blender render"): bevelled edges,
// physical materials, real reflections. Nothing here has a hard 90 degree corner, because hard
// corners are what make code-built 3D look cheap. Use with new Stage({ env: 0.7, bloom: 0.25 }).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng } from './core.js';

export const pmat = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.5, metalness: 0, ...o });
export const glow = color => new THREE.MeshBasicMaterial({ color, toneMapped: false });   // emissive: blooms

// Rounded box (all edges bevelled by r).
export function rbox(w, h, d, r, color, o = {}) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 5, Math.min(r, w / 2, h / 2, d / 2)), color?.isMaterial ? color : pmat(color, o));
  m.castShadow = true; m.receiveShadow = true; return m;
}
function roundedShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2; r = Math.min(r, w / 2, h / 2);
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2);
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); return s;
}
// Slab: a rounded-rectangle outline (big corner radius) with a small edge bevel. Phones, tablets,
// desk tops, mats, routers. Lies in the XY plane, thickness along Z, centred.
export function slab(w, h, d, corner, color, o = {}) {
  const bevel = Math.min(o.bevel ?? d * 0.3, d * 0.49);
  const geo = new THREE.ExtrudeGeometry(roundedShape(w - bevel * 2, h - bevel * 2, Math.max(0.001, corner - bevel)), { depth: d - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 5, curveSegments: 20 });
  geo.translate(0, 0, -(d - bevel * 2) / 2);
  const { bevel: _b, ...mo } = o;
  const m = new THREE.Mesh(geo, color?.isMaterial ? color : pmat(color, mo)); m.castShadow = true; m.receiveShadow = true; return m;
}
// Flat rounded screen that shows a canvas. .parameters lets Stage.rectOf() measure it.
function screenMesh(w, h, corner) {
  const geo = new THREE.ShapeGeometry(roundedShape(w, h, corner), 20), p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + 0.5, p.getY(i) / h + 0.5);
  geo.parameters = { width: w, height: h };
  const tex = new THREE.Texture(); tex.colorSpace = THREE.SRGBColorSpace; tex.minFilter = THREE.LinearFilter; tex.generateMipmaps = false; tex.anisotropy = 8;
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  m.show = canvas => { tex.image = canvas; tex.needsUpdate = true; };
  return m;
}

// Phone, standing in XY facing +Z. .screen (for rectOf / dive portals), .show(canvas). Screen is 9:19.5.
export function phone({ h = 1.5, color = 0x202228 } = {}) {
  const g = new THREE.Group(), w = h * 0.487, d = h * 0.055;
  const body = slab(w, h, d, w * 0.17, color, { roughness: 0.28, metalness: 0.85, clearcoat: 0.6 });
  const glass = slab(w * 0.985, h * 0.992, d * 0.2, w * 0.165, 0x050506, { roughness: 0.08, metalness: 0.2, clearcoat: 1, bevel: d * 0.05 }); glass.position.z = d * 0.42;
  const sw = w * 0.935, sh = sw * 19.5 / 9, screen = screenMesh(sw, Math.min(sh, h * 0.972), w * 0.13); screen.position.z = d * 0.525;
  const cam = rbox(w * 0.3, w * 0.3, d * 0.4, d * 0.15, color, { roughness: 0.3, metalness: 0.85 }); cam.position.set(-w * 0.27, h * 0.36, -d * 0.6);
  g.add(body, glass, screen, cam); g.screen = screen; g.show = screen.show; return g;
}

// Wi-Fi router lying flat. .blink(t) animates the LEDs.
export function router({ w = 1.0, color = 0xf2f2f0 } = {}) {
  const g = new THREE.Group();
  const body = rbox(w, w * 0.13, w * 0.6, w * 0.05, color, { roughness: 0.42, clearcoat: 0.3 }); body.position.y = w * 0.075;
  const vent = rbox(w * 0.82, w * 0.008, w * 0.42, w * 0.004, 0xd9d9d6, { roughness: 0.7 }); vent.position.y = w * 0.142;
  g.add(body, vent);
  for (const x of [-0.38, 0, 0.38]) {
    const a = new THREE.Mesh(new THREE.CapsuleGeometry(w * 0.022, w * 0.42, 6, 16), pmat(0x1c1d21, { roughness: 0.4 })); a.castShadow = true;
    a.position.set(x * w, w * 0.34, -w * 0.27); a.rotation.z = -x * 0.35; a.rotation.x = -0.12; g.add(a);
  }
  const leds = [];
  for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(w * 0.012, 12, 10), glow(0x45ff8a)); l.position.set(-w * 0.34 + i * w * 0.06, w * 0.075, w * 0.302); g.add(l); leds.push(l); }
  g.blink = (t, burst = 0) => leds.forEach((l, i) => { const on = i === 0 || Math.sin(t * (9 + i * 5.3) + i * 2.1) > 0.2 - burst; l.material.color.setHex(on ? (i === 5 ? 0x4aa8ff : 0x45ff8a) : 0x123322); });
  return g;
}

// A cable following points [[x,y,z],...]. Returns mesh with .curve; add pulses(mesh.curve) to it.
export function cable(points, { r = 0.02, color = 0x1a1b20, o = {} } = {}) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), false, 'catmullrom', 0.4);
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(64, points.length * 24), r, 14, false), pmat(color, { roughness: 0.5, ...o }));
  m.castShadow = true; m.receiveShadow = true; m.curve = curve; return m;
}
// Light pulses racing along a curve. .run(u0, u1, phase): pulses occupy the stretch u0..u1 of the
// curve, phase 0..1 slides them forward. Hide with .run(0,0,0).
export function pulses(curve, { n = 14, size = 0.035, color = 0x4aa8ff } = {}) {
  const m = new THREE.InstancedMesh(new THREE.SphereGeometry(size, 12, 10), glow(color), n), d = new THREE.Object3D();
  m.frustumCulled = false;
  m.run = (u0, u1, phase = 0) => {
    for (let i = 0; i < n; i++) {
      const f = ((i + phase * n) % n) / n, u = u0 + (u1 - u0) * f, vis = u1 > u0 && u >= 0 && u <= 1;
      if (vis) { d.position.copy(curve.getPointAt(u)); d.scale.setScalar(0.6 + 0.8 * Math.sin(f * Math.PI)); } else d.scale.setScalar(0);
      d.updateMatrix(); m.setMatrixAt(i, d.matrix);
    }
    m.instanceMatrix.needsUpdate = true;
  };
  m.run(0, 0, 0); return m;
}

// A swarm of small rounded blocks you position yourself each frame: sw.each((i, obj) => {...}).
export function swarm(n, { size = 0.06, color = 0x3b82ff, o = {} } = {}) {
  const m = new THREE.InstancedMesh(new RoundedBoxGeometry(size * 1.6, size, size * 0.5, 3, size * 0.14), pmat(color, { roughness: 0.3, clearcoat: 0.6, emissive: color, emissiveIntensity: 0.35, ...o }), n);
  m.castShadow = true; m.frustumCulled = false; const d = new THREE.Object3D();
  m.each = fn => { for (let i = 0; i < n; i++) { d.position.set(0, 0, 0); d.rotation.set(0, 0, 0); d.scale.setScalar(1); fn(i, d); d.updateMatrix(); m.setMatrixAt(i, d.matrix); } m.instanceMatrix.needsUpdate = true; };
  m.each((i, o2) => o2.scale.setScalar(0)); return m;
}

// Two facing rows of server racks along -Z with thousands of blinking LEDs. .tick(t) animates.
export function serverAisle({ n = 9, spacing = 1.02, gap = 2.6, height = 2.5, seed = 5 } = {}) {
  const g = new THREE.Group(), body = pmat(0x14161b, { roughness: 0.35, metalness: 0.7 }), face = pmat(0x0b0c10, { roughness: 0.55, metalness: 0.4 });
  const rows = 22, cols = 5, count = n * 2 * rows * cols;
  const leds = new THREE.InstancedMesh(new THREE.BoxGeometry(0.035, 0.018, 0.01), glow(0xffffff), count), d = new THREE.Object3D(); leds.frustumCulled = false;
  const meta = []; let k = 0; const r = rng(seed);
  for (let s = 0; s < 2; s++) for (let i = 0; i < n; i++) {
    const x = (s ? 1 : -1) * gap / 2, z = -i * spacing, dir = s ? -1 : 1;
    const rack = rbox(1.0, height, 0.94, 0.025, body); rack.position.set(x + dir * -0.5, height / 2, z); g.add(rack);
    const door = rbox(0.02, height * 0.94, 0.84, 0.008, face); door.position.set(x + dir * 0.005, height / 2, z); g.add(door);
    for (let a = 0; a < rows; a++) for (let b = 0; b < cols; b++) {
      d.position.set(x + dir * 0.02, 0.2 + a * (height - 0.35) / rows, z - 0.3 + b * 0.075 + (r() < 0.3 ? 0.3 : 0)); d.rotation.y = Math.PI / 2; d.updateMatrix(); leds.setMatrixAt(k, d.matrix);
      meta.push([r(), r(), r()]); k++;
    }
  }
  const c = new THREE.Color();
  leds.tick = (t, surge = 0) => {
    for (let i = 0; i < count; i++) {
      const [a, b, hue] = meta[i], on = Math.sin(t * (3 + a * 22) + b * 40) > 0.1 - surge * 1.2 - a * 0.6;
      c.setHex(!on ? 0x06140c : hue < 0.62 ? 0x35ff7a : hue < 0.85 ? 0x4aa8ff : 0xffb23d); leds.setColorAt(i, c);
    }
    leds.instanceColor.needsUpdate = true;
  };
  leds.tick(0); g.add(leds); g.leds = leds;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(gap + 6, n * spacing + 30), pmat(0x0c0e12, { roughness: 0.16, metalness: 0.5 })); floor.rotation.x = -Math.PI / 2; floor.position.z = -n * spacing / 2; floor.receiveShadow = true; g.add(floor);
  for (let i = 0; i < n + 3; i++) { const strip = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.02, 0.07), glow(0xcfe4ff)); strip.position.set(0, height + 0.5, 1 - i * spacing); g.add(strip); }
  return g;
}

// Soft rolling ground (sea bed, dunes). Smooth normals, no visible polygons.
export function terrain({ w = 40, d = 70, color = 0x16314a, amp = 0.35, seed = 2 } = {}) {
  const geo = new THREE.PlaneGeometry(w, d, 140, 220); geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position, s = seed * 1.7;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, amp * (Math.sin(x * 0.55 + s) * Math.cos(z * 0.32 + s * 2) + 0.5 * Math.sin(x * 1.3 + z * 0.9 + s) + 0.18 * Math.sin(x * 4.1 + s) * Math.sin(z * 3.7))); }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, pmat(color, { roughness: 0.95 })); m.receiveShadow = true;
  m.heightAt = (x, z) => amp * (Math.sin(x * 0.55 + s) * Math.cos(z * 0.32 + s * 2) + 0.5 * Math.sin(x * 1.3 + z * 0.9 + s) + 0.18 * Math.sin(x * 4.1 + s) * Math.sin(z * 3.7));
  return m;
}
// Smooth organic rock.
export function rock(size = 1, color = 0x1c3550, seed = 1) {
  const geo = new THREE.IcosahedronGeometry(size, 5), p = geo.attributes.position, s = seed * 3.1;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + 0.16 * Math.sin(x * 2.3 / size + s) * Math.cos(y * 2.9 / size + s) + 0.1 * Math.sin(z * 4.1 / size + s * 2); p.setXYZ(i, x * k, y * k * 0.7, z * k); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, pmat(color, { roughness: 0.9 })); m.castShadow = true; m.receiveShadow = true; return m;
}
// Seamless studio backdrop: floor that curves up into a wall, so there is no horizon line.
export function cyclorama({ color = 0xe9e6e1, size = 30 } = {}) {
  const geo = new THREE.PlaneGeometry(size, size, 1, 80); geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position, back = -size * 0.22, R = size * 0.2;
  for (let i = 0; i < p.count; i++) { const z = p.getZ(i); if (z < back) { const a = Math.min((back - z) / R, Math.PI / 2); p.setZ(i, back - Math.sin(a) * R); p.setY(i, (1 - Math.cos(a)) * R + Math.max(0, (back - z) - R * Math.PI / 2)); } }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, pmat(color, { roughness: 0.9 })); m.receiveShadow = true; return m;
}
// Soft studio lighting: big key with soft shadow, fill, rim. For dark worlds pass low intensities.
export function studioLight(scene, { key = 3.2, keyColor = 0xffffff, pos = [3, 6, 4], target = [0, 0, 0], fill = 0.5, rim = 1.0, rimColor = 0xbfd4ff, area = 6 } = {}) {
  const k = new THREE.DirectionalLight(keyColor, key); k.position.set(...pos); k.target.position.set(...target); k.castShadow = true;
  k.shadow.mapSize.set(4096, 4096); k.shadow.bias = -0.0003; k.shadow.normalBias = 0.02; k.shadow.radius = 9; k.shadow.blurSamples = 20;
  Object.assign(k.shadow.camera, { left: -area, right: area, top: area, bottom: -area, near: 0.5, far: 40 });
  const f = new THREE.HemisphereLight(0xffffff, 0x8a8a90, fill);
  const r = new THREE.DirectionalLight(rimColor, rim); r.position.set(-pos[0], pos[1] * 0.6, -pos[2]);
  scene.add(k, k.target, f, r); return { key: k, fill: f, rim: r };
}
