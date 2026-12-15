// anim.js - acting helpers on top of rig.js. A performance = preset (the look) + pose (body/face params)
// + a face track (expression changes over time) + a groove (beat-locked body motion). All pure functions of t.

// ---------- a starter preset (replace per film; keep the shape language: chunky, rounded, head ~40% of height) ----------
const HERO = {
  hairStyle: 'neat', hairCol: '#4A3326',
  top: '#E0765A', topDk: '#B04A33', topLt: '#F4A88C', pants: '#3B4F82', pantsDk: '#2A3963', shoes: '#5A3A30',
  blush: true, brows: 'flat', mouth: 'smile', eyes: 'open',
  armR: [1.38, 1.5], armL: [Math.PI - 1.38, Math.PI - 1.5]
};

// ---------- faceTrack: expressions never snap. Each change: a 2-frame squint, a squash "take", the new face (+ emote) ----------
// keys = [[t, {eyes, brows, mouth, emote}], ...]. Returns face params plus a squash `sq` for the take.
function faceTrack(t, keys) {
  let cur = keys[0][1], k0 = -1e9;
  for (const [tk, f] of keys) if (t >= tk) { cur = f; k0 = tk; }
  const a = t - k0, out = { ...cur };
  if (a >= 0 && a < .08) { out.eyes = 'half'; }                         // squint (2 frames)
  out.sq = (out.sq || 0) + .12 * Math.exp(-a * 10) * Math.sin(Math.min(a, .6) * 26);   // take: squash, then settle
  if (cur.emote === 'sweat') out.sweat = a > .1;
  if (cur.emote === 'sparkle') { out.sparkle = true; out.sparkleK = overshoot(span(a, .05, .35)); }
  if (cur.emote === 'bulb') out.bulb = a > .1;
  return out;
}

// ---------- groove: beat-locked body motion. style = 'idle' | 'bob' | 'bounce' | 'sway' | 'pump' ----------
// Where a sound lands, use snapped motion (hold, fast ease-out within a sixteenth, hold) rather than sine loops.
function groove(style, t, seed = 0) {
  const p = beatPos(t) + seed * .5, n = Math.floor(p), f = p - n, hit = Math.exp(-f * 7);
  const side = n % 2 ? 1 : -1, stp = easeOut(clamp(f * 4));
  switch (style) {
    case 'bob':    return { sq: .06 * hit, dy: 0 };
    case 'bounce': return { sq: .1 * hit - .05 * Math.sin(f * Math.PI), dx: 0, dyHop: -Math.sin(f * Math.PI) * .45 };
    case 'sway':   return { rot: side * .06 * stp + -side * .06 * (1 - stp), dx: side * .3 * stp };
    case 'pump':   return { sq: .08 * hit, armR: [lerp(-1.2, -1.5, hit), lerp(-1.6, -2.4, hit)] };
    default:       return { breath: Math.sin(t * TAU / 3) * .5 + .5 };
  }
}
// draw a character with preset, pose, face track and groove merged (later wins): guyAt(x, y, s, preset, pose, t, faceKeys, grooveStyle)
function guyAt(x, y, s, preset, pose, t, moodKeys = null, moveStyle = 'idle') {
  const m = groove(moveStyle, t), md = moodKeys ? faceTrack(t, moodKeys) : {};
  const o = { ...preset, ...pose, ...md, ...m, sq: (md.sq || 0) + (m.sq || 0) + (pose.sq || 0) };
  return guy(x + (m.dx || 0) * s, y + (m.dyHop || 0) * s, s, o);
}
