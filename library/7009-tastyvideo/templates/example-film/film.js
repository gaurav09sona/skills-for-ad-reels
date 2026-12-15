// Example film: two shots on a 96 BPM grid, an iris transition with a beat accent, an outline-rig character,
// a slow camera push and two small loops per shot (design one frame, then make it live).
const NAVY = '#14213d', GOLD = '#fca311', CREAM = '#f5ebe0', INK = '#111111';

// Shared world: drawn in world coordinates, viewed through CAM so pushes stay crisp.
function room(c, t, sky) {
  c.fillStyle = NAVY; c.fillRect(0, 0, 1920, 1080);
  c.fillStyle = sky; c.fillRect(1180, 220, 420, 360);                    // window
  c.strokeStyle = INK; c.lineWidth = 10; c.strokeRect(1180, 220, 420, 360);
  const r = U.rng(3); c.fillStyle = 'rgba(255,255,255,.85)';             // loop 1: twinkling stars (seeded, deterministic)
  for (let i = 0; i < 14; i++) { const x = 1200 + r() * 380, y = 240 + r() * 200, k = 0.5 + 0.5 * Math.sin(t * 3 + i);
    c.globalAlpha = 0.3 + 0.7 * k; c.beginPath(); c.arc(x, y, 3, 0, U.TAU); c.fill(); }
  c.globalAlpha = 1;
  c.fillStyle = '#0b132b'; c.fillRect(0, 900, 1920, 180);                // floor
}

SHOTS.film({
  width: 1920, height: 1080, bpm: 96,
  shots: [
    { id: 'wake', beats: 2,                                              // 1.25 s
      events: [{ at: 0.1, type: 'hum' }],
      draw(c, lt, t) {
        const cam = { x: 960, y: 560, z: U.lerp(1, 1.08, MO.smooth(lt / 1.25)) };   // main action: slow push in
        CAM.with(c, cam, () => {
          room(c, t, '#1b263b');
          const breathe = Math.sin(t * 2 * Math.PI / 1.25) * 0.04;               // loop 2: breathing (whole cycles per shot)
          const P = ORIG.pose({ lean: 0.25 + breathe, tilt: 0.2, armNear: [0.9, 0.8], armFar: [0.8, 0.9], legNear: [0.9, 1.4], legFar: [0.8, 1.4] });
          ORIG.draw(c, ORIG.skeleton(P, { x: 760, y: 900, s: 1.1, face: 1 }), { fill: CREAM, line: INK, lw: 6, blink: lt > 1.0 ? 1 : 0 });
        });
      },
      texts: () => [] },
    { id: 'walk', beats: 1.2,                                             // 0.75 s
      enter: { type: 'iris', dur: 0.45, cx: 1390, cy: 400, shock: true },
      events: [{ at: 0, type: 'hit' }],
      draw(c, lt, t) {
        room(c, t, GOLD);
        const ph = lt / 0.75;                                              // exactly one walk cycle in the shot
        const S = ORIG.skeleton(ORIG.walk(ph), { x: 700 + lt * 220, y: 900, s: 1.1, face: 1 });
        ORIG.draw(c, S, { fill: CREAM, line: INK, lw: 6 });
        c.font = '700 72px sans-serif'; c.fillStyle = CREAM; c.textAlign = 'center';
        c.globalAlpha = MO.smooth(lt / 0.3); c.fillText('DAY 1.', 960, 160); c.globalAlpha = 1;
      },
      texts: () => [{ id: 'title', text: 'DAY 1.', x0: 820, y0: 100, x1: 1100, y1: 180 }] },
  ],
});
SHOTS.preview();
