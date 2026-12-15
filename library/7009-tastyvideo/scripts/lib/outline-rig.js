// outline-rig.js: code-drawn characters whose line art never breaks at the joints.
//
// Why: a character cut into separate parts (or a hand drawing cut into puppet pieces) shows gaps and seams
// at shoulders, elbows, hips and knees as soon as it moves. Instead, build the figure from a skeleton and draw
// every limb of a layer as a thick round-joined polyline in TWO passes: first the outline colour at
// (width + 2*lineWidth), then the fill colour at (width). The union of the strokes is one continuous silhouette,
// so lines stay connected in every pose. This is the "offset path, round joins, fill then stroke" rule.
//
//   const P = ORIG.pose({ lean: 0.05, armNear: [0.4, -0.6], armFar: [-0.3, -0.4], legNear: [0.2, 0.3], legFar: [-0.2, 0.1] });
//   const S = ORIG.skeleton(P, { x: 960, y: 900, s: 1, face: 1 });
//   ORIG.draw(c, S, { fill: '#f4d35e', line: '#1d1d1d', lw: 6 });
//
// Angles are radians; 0 = hanging straight down, positive swings toward the facing direction.
// Pairs are [upper, lower] (shoulder + elbow, hip + knee). Blend poses with ORIG.mix and an easing; never switch poses in an if.
(() => {
const R = window.ORIG = {};
const { clamp, lerp } = U;

// Two-bone IK: shoulder S, target T, bone lengths a and b. bend = +1 / -1 picks the elbow side. Returns the elbow point.
R.ik2 = (S, T, a, b, bend = 1) => {
  let dx = T[0] - S[0], dy = T[1] - S[1], d = Math.hypot(dx, dy) || 1e-6;
  d = Math.min(d, a + b - 0.01);
  const ang = Math.atan2(dy, dx), cosA = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1);
  const e = ang - bend * Math.acos(cosA);
  return [S[0] + Math.cos(e) * a, S[1] + Math.sin(e) * a];
};

// Default proportions (units at s = 1; about 400 px tall). Override any of them in opts.dims.
R.DIMS = { torso: 130, neck: 18, head: 52, upperArm: 70, foreArm: 64, thigh: 82, shin: 78, foot: 26, shoulderW: 10, hipW: 8,
  limbW: 26, torsoW: 66, headR: 52 };

R.pose = (p = {}) => ({ lean: 0, tilt: 0, bob: 0, armNear: [0, 0], armFar: [0, 0], legNear: [0, 0], legFar: [0, 0], ...p });
R.mix = (A, B, k) => {
  const o = {};
  for (const key of Object.keys(A)) o[key] = Array.isArray(A[key]) ? A[key].map((v, i) => lerp(v, B[key][i], k)) : lerp(A[key], B[key], k);
  return o;
};
// A readable walk cycle. phase in cycles (use a whole number of cycles per loop for a seamless loop).
R.walk = (phase, amt = 1) => {
  const a = phase * Math.PI * 2, sw = 0.45 * amt;
  return R.pose({ bob: -Math.abs(Math.sin(a)) * 8 * amt, lean: 0.04 * amt,
    legNear: [sw * Math.sin(a), Math.max(0, -Math.cos(a)) * 0.9 * amt], legFar: [-sw * Math.sin(a), Math.max(0, Math.cos(a)) * 0.9 * amt],
    armNear: [-0.5 * sw * Math.sin(a), -0.35 * amt], armFar: [0.5 * sw * Math.sin(a), -0.35 * amt] });
};

// Forward kinematics -> joint points in screen space.
R.skeleton = (P, { x = 960, y = 900, s = 1, face = 1, dims = {} } = {}) => {
  const D = { ...R.DIMS, ...dims }, f = face;
  const dir = ang => [Math.sin(ang) * f, Math.cos(ang)];
  const add = (p, ang, L) => { const d = dir(ang); return [p[0] + d[0] * L * s, p[1] + d[1] * L * s]; };
  const hip = [x, y - (D.thigh + D.shin) * s + P.bob * s];
  const up = Math.PI + P.lean;
  const neck = add(hip, up, D.torso), head = add(neck, up + P.tilt, D.neck + D.headR);
  const sh = add(neck, up, -8);
  const limb = (root, [u, l], L1, L2, foot) => {
    const j1 = add(root, u, L1), j2 = add(j1, u + (foot ? -l : l), L2);
    const pts = [root, j1, j2]; if (foot) pts.push(add(j2, Math.PI / 2, foot)); return pts;
  };
  const off = (p, k) => [p[0] + k * s * f, p[1]];
  return { s, f, D, hip, neck, head, headR: D.headR * s,
    torso: [hip, neck],
    armNear: limb(off(sh, D.shoulderW), P.armNear, D.upperArm, D.foreArm),
    armFar: limb(off(sh, -D.shoulderW), P.armFar, D.upperArm, D.foreArm),
    legNear: limb(off(hip, D.hipW), P.legNear, D.thigh, D.shin, D.foot),
    legFar: limb(off(hip, -D.hipW), P.legFar, D.thigh, D.shin, D.foot) };
};

const poly = (c, pts) => { c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); };

// Draw one layer (a list of part names) as a single silhouette: outline pass, then fill pass.
R.layer = (c, S, parts, st) => {
  const lw = st.lw ?? 6, wl = (st.limbW ?? S.D.limbW) * S.s, wt = (st.torsoW ?? S.D.torsoW) * S.s;
  c.save(); c.lineJoin = 'round'; c.lineCap = 'round';
  for (const pass of [0, 1]) {
    const col = pass ? (st.fills?.[parts[0]] || st.fill) : st.line, grow = pass ? 0 : 2 * lw;
    c.strokeStyle = col; c.fillStyle = col;
    for (const name of parts) {
      if (pass && st.fills?.[name]) { c.strokeStyle = c.fillStyle = st.fills[name]; }
      if (name === 'head') { c.beginPath(); c.arc(S.head[0], S.head[1], S.headR + grow / 2, 0, Math.PI * 2); c.fill(); continue; }
      const pts = S[name]; if (!pts) continue;
      c.lineWidth = (name === 'torso' ? wt : wl) + grow; poly(c, pts); c.stroke();
    }
  }
  c.restore();
};

// Default depth order: far limbs, then body + near leg, then near arm (its own outline reads over the torso).
R.LAYERS = [['legFar', 'armFar'], ['legNear', 'torso', 'head'], ['armNear']];
R.draw = (c, S, st = {}) => {
  for (const L of st.layers || R.LAYERS) R.layer(c, S, L, { fill: '#ffffff', line: '#111111', ...st });
  if (st.face !== false) R.face(c, S, st);
};
// Minimal face: two dot eyes toward the facing side, with an optional blink (0..1).
R.face = (c, S, { line = '#111111', blink = 0, eyeR } = {}) => {
  const r = (eyeR ?? 5) * S.s, [hx, hy] = S.head, dx = S.f * S.headR * 0.35;
  c.save(); c.fillStyle = line; c.strokeStyle = line; c.lineWidth = 3 * S.s; c.lineCap = 'round';
  for (const k of [0, 1]) {
    const ex = hx + dx + (k ? 0.42 : 0) * S.headR * S.f - 0.2 * S.headR * S.f, ey = hy - 0.08 * S.headR;
    if (blink > 0.5) { c.beginPath(); c.moveTo(ex - r, ey); c.lineTo(ex + r, ey); c.stroke(); }
    else { c.beginPath(); c.ellipse(ex, ey, r, r * (1 - blink), 0, 0, Math.PI * 2); c.fill(); }
  }
  c.restore();
};
})();
