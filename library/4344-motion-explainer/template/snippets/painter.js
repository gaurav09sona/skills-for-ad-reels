// snippet: painter (the U object) + timeline boot
// What: one paused GSAP timeline drives a registry of painters. A painter is a pure function of local time,
//       called on every seek, in any order (scrubbing backwards too). Procedural motion, canvases, per-letter
//       font axes and velocity blur all live in painters, so the composition needs almost no GSAP tweens.
// Use: paste the JS block once, before any snippet JS. Then:
//        const U = msPainter(1920, 1080);                 // or 1080, 1920 for a vertical reel
//        const tl = msTimeline(U, END);                   // paused master timeline; onUpdate renders the painters
//        U.win(2.0, 6.0);                                 // optional: the scene window the next painters live in
//        ms_whip(tl, 2.2, 1.2, U, "s03a", { word: "FAST" });   // snippets register painters
//        U.win(null);
//        msBoot(tl, U, "main");                           // registers window.__timelines["main"], seeks 0
// Windows: a painter registered inside U.win(a, b) is called whenever the film time is inside [a, b], with its
//        local time clamped to [0, D]. Any seek inside the scene (a render worker jumping around, a snapshot, a
//        scrub) then lands on the right pose, and before its start it shows its first pose.
// Shared: U.shared is a scratch object painters can publish measured layout to (a headline publishes its box so
//        a strike painter registered after it can slash exactly through it). Painters run in registration order.
// Rules: never Math.random, Date or performance.now. Seeded noise only (U.rng, U.hash, U.nz). Recompute everything
//        from local time inside a painter; build geometry once, outside it. One element, one driver (GSAP or a
//        painter, never both). A painter that throws is logged once and skipped; the others keep painting.
// @@JS START
function msPainter(W, H) {
  const painters = [];
  const hold = {};
  const shared = {};
  let WIN = null;
  // mulberry32: seeded, call order fixed at build time (never call a build-time rng inside a painter)
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, p) => a + (b - a) * p;
  // 0..1 progress of t across [a, b], clamped: the workhorse of every painter
  const seg = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
  const cache = {};
  const ease = (name) => cache[name] || (cache[name] = gsap.parseEase(name));
  // stateless integer hash (scramble glyphs, jitter): same inputs, same output, any seek order
  function hash(a, b) { let h = (a * 374761393 + b * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return (h ^ (h >>> 16)) >>> 0; }
  // seeded noise in [-1, 1), stepped at fps: jitter that never settles (12 fps reads as nervous, 30 as buzz)
  function nz(t, seed, fps) { return hash(Math.floor(t * fps + 1e-6), seed) / 2147483648 - 1; }
  // cubic Hermite through [t, v] keys, zero tangents at the ends
  function track(keys) {
    const n = keys.length;
    const m = keys.map(function (k, j) { return (j === 0 || j === n - 1) ? 0 : (keys[j + 1][1] - keys[j - 1][1]) / (keys[j + 1][0] - keys[j - 1][0]); });
    return function (t) {
      if (t <= keys[0][0]) return keys[0][1];
      if (t >= keys[n - 1][0]) return keys[n - 1][1];
      let i = 0;
      while (t > keys[i + 1][0]) i++;
      const h = keys[i + 1][0] - keys[i][0], s = (t - keys[i][0]) / h, s2 = s * s, s3 = s2 * s;
      return (2 * s3 - 3 * s2 + 1) * keys[i][1] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * keys[i + 1][1] + (s3 - s2) * h * m[i + 1];
    };
  }
  // velocity (units per second) of any pure function of time, central difference
  function vel(fn, t, h) { h = h || 1 / 120; return (fn(t + h) - fn(t - h)) / (2 * h); }
  function win(a, b) { WIN = a === null || a === undefined ? null : [a, b]; }
  function paint(T, D, fn) { painters.push({ T: T, D: D, fn: fn, w: WIN, err: false }); }
  // hold[T.toFixed(3)] = seconds keeps a painter frozen on its last pose past T + D (a lockup hold)
  function render(t) {
    for (const p of painters) {
      let lt;
      if (p.w) {
        if (t < p.w[0] - 1e-6 || t > p.w[1] + 1e-6) continue;
        lt = clamp(t - p.T, 0, p.D);
      } else {
        lt = t - p.T;
        const extra = hold[p.T.toFixed(3)] || 0;
        if (lt < 0 || lt > p.D + extra) continue;
        lt = Math.min(lt, p.D);
      }
      try { p.fn(lt); } catch (e) { if (!p.err) { p.err = true; console.error("painter failed at t=" + t.toFixed(3), e); } }
    }
  }
  return { rng: rng, clamp: clamp, lerp: lerp, seg: seg, ease: ease, hash: hash, nz: nz, track: track, vel: vel, win: win, paint: paint,
    render: render, hold: hold, shared: shared, W: W, H: H };
}
function msTimeline(U, END) {
  const tl = gsap.timeline({ paused: true, onUpdate: function () { U.render(tl.time()); } });
  // a zero-effect tween the full length, so the timeline always spans END and onUpdate fires on every seek
  tl.to({ p: 0 }, { p: 1, duration: END, ease: "none" }, 0);
  return tl;
}
function msBoot(tl, U, id) {
  window.__timelines = window.__timelines || {};
  window.__timelines[id] = tl;
  tl.seek(0);
  U.render(0);
}
// @@JS END
