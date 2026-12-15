// =====================================================================
//  templates/film.js: a 10 s sample in the 80s cel look. Copy next to index.html and replace the shots.
//    A 0-4.2   side tracking: courier on her bike, three plates sliding at three speeds, rain, neon, slow push-in
//    B 4.2-7.2 extreme close-up: the eyes, city reflected in the irises, light bands sweeping a held cel, a blink on threes
//    C 7.2-10  title over the drifting skyline: chrome italic with a light sweep
//  Cuts: white flash + tracking noise (tape artefacts as punctuation). No dissolves.
// =====================================================================
const DUR = 10.0;

// A. tracking shot. The camera never rests: slow push + sway; plates, rain, wheels, ribbons all move.
shot(0, 4.2, (lt, t) => {
  farPlate(t * 70); midPlate(t * 420);
  signs(t * 420, t);
  roadPlate(t * 1100, 772); signSpill(t * 420, 780);
  ripples(t, 800, 1060);
  courierRide(930 + Math.sin(t * 1.3) * 10, 872, 0.86, t);
  // out-of-focus lamps whipping past in the foreground = speed
  for (let i = 0; i < 3; i++) glow(mod(1900 - t * (1500 + i * 400) + i * 700, 2600) - 340, 960 + i * 20, 170 + i * 40, i % 2 ? 'rgba(255,46,147,0.7)' : 'rgba(50,230,255,0.6)', 0.55);
  rain(t);
}, (t) => [960 + Math.sin(t * 0.9) * 14, 540 + Math.cos(t * 1.1) * 8, lerp(1.03, 1.12, EZ.io(seg(t, 0, 4.2)))]);

// B. close-up on the eyes
shot(4.2, 7.2, (lt, t) => {
  courierEyes(960, 520, 1.5 + lt * 0.06, t);
  rain(t, 70, 0.16);
}, (t) => [960 + Math.sin(t * 1.7) * 6, 540, 1.0]);

// C. title
const tc = document.createElement('canvas'); tc.width = 1900; tc.height = 340;
shot(7.2, DUR, (lt, t) => {
  farPlate(t * 120, -20); midPlate(t * 260, -20);
  ctx.fillStyle = 'rgba(8,4,30,0.55)'; ctx.fillRect(0, 0, W, H);
  signs(t * 260, t, 0);
  roadPlate(t * 500, 740);
  rain(t, 120, 0.25);
  // title painted on its own layer so the sweep can use source-atop
  const k = tc.getContext('2d'); k.clearRect(0, 0, 1900, 340); k.save(); k.translate(950, 170); k.transform(1, 0, -0.2, 1, 0, 0);
  k.font = `160px ${FONT}`; k.textAlign = 'center'; k.textBaseline = 'middle'; k.lineJoin = 'round';
  const flick = lt < 0.6 ? (Math.floor(lt * 12) % 3 !== 1 ? 1 : 0.15) : 1;
  k.globalAlpha = flick;
  k.lineWidth = 30; k.strokeStyle = '#1a0a3e'; k.strokeText('NIGHT COURIER', 0, 0);
  k.shadowColor = PAL.magenta; k.shadowBlur = 36; k.lineWidth = 12; k.strokeStyle = PAL.magenta; k.strokeText('NIGHT COURIER', 0, 0); k.shadowBlur = 0;
  const g = k.createLinearGradient(0, -80, 0, 80); [[0, '#7fd8ff'], [0.46, '#ffffff'], [0.5, '#3a2a9a'], [0.72, '#ff5fb0'], [1, '#ffd27a']].forEach(([o, col]) => g.addColorStop(o, col));
  k.fillStyle = g; k.fillText('NIGHT COURIER', 0, 0);
  k.restore();
  k.globalCompositeOperation = 'source-atop'; const sx = mod(lt * 900, 3000) - 500, sg = k.createLinearGradient(sx - 90, 0, sx + 90, 0);
  sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,255,255,0.95)'); sg.addColorStop(1, 'rgba(255,255,255,0)'); k.fillStyle = sg; k.fillRect(0, 0, 1900, 340); k.globalCompositeOperation = 'source-over';
  const z = lerp(0.94, 1.02, EZ.o2(seg(lt, 0, 2.8)));
  ctx.save(); ctx.translate(W / 2, 470 + Math.sin(lt * 1.6) * 6); ctx.scale(z, z); ctx.drawImage(tc, -950, -170); ctx.restore();
  fitText('A TAPE BEFORE DAWN', W / 2, 690, { size: 56, maxW: 1200, fill: PAL.cream, stroke: '#150a2e', sw: 12 });
  glow(1540 + Math.sin(lt * 2) * 30, 330, 120 + 30 * Math.sin(lt * 9), 'rgba(255,255,255,1)', 0.5);   // star glint
}, (t) => [960, 540, 1.0]);

flash(4.2, 0.16); glitch(4.2, 0.3); flash(7.2, 0.12); glitch(7.2, 0.22);
sub(0.6, 3.9, 'Forty minutes to dawn. One tape.');
sub(4.9, 7.0, 'Don’t be late.');

mountFilm(DUR);
