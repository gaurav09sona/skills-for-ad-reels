// ---- cover composition (appended) ----
function cover(out) {
  const SC = 2, OUT = createCanvas(W * SC, H * SC), o = OUT.getContext('2d');
  const t = 12.42; NOW = 99;
  const portrait = H > W;
  const cxm = W / 2, my = portrait ? H * 0.37 : H * 0.37;
  const R0 = portrait ? 470 : 380, mr = portrait ? 150 : 120;
  const x = sx; x.setTransform(1, 0, 0, 1, 0, 0);
  bg(x, INK);
  // radial glow
  const rg = x.createRadialGradient(cxm, my, 0, cxm, my, R0 * 1.4);
  rg.addColorStop(0, 'rgba(38,38,230,0.45)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  grid(x, 60, BLUE, 0.12);
  // polar guides
  x.save(); x.strokeStyle = LAV; x.globalAlpha = 0.1; x.lineWidth = 1;
  for (let i = 1; i <= 9; i++) { x.beginPath(); x.arc(cxm, my, i * 70, 0, 7); x.stroke(); }
  for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283; x.beginPath(); x.moveTo(cxm, my); x.lineTo(cxm + Math.cos(a) * 900, my + Math.sin(a) * 900); x.stroke(); }
  x.restore();
  // glowing rosette
  const layers = [[BLUE, R0, 0.2, 2.4], [LAV, R0 * 0.84, -0.5, 1.5], [WHITE, R0 * 0.68, 0.9, 1.1]];
  gx.setTransform(1, 0, 0, 1, 0, 0); gx.fillStyle = '#000'; gx.fillRect(0, 0, G.width, G.height);
  for (const [c, s, rot, lw] of layers) rosette(gx, cxm / 2, my / 2, 11, 4, 7, s / 2, rot, 1, c, lw, 1);
  x.save(); x.globalCompositeOperation = 'lighter'; x.filter = 'blur(16px)'; x.drawImage(G, 0, 0, W, H); x.filter = 'none'; x.restore();
  for (const [c, s, rot, lw] of layers) rosette(x, cxm, my, 11, 4, 7, s, rot, 1, c, lw, 1);
  spiroRig(x, cxm, my, 11, 4, 7, R0 * 0.68, 0.9, 0.37, WHITE, 0.85);
  // plexus
  const pts = Array.from({ length: 120 }, (_, i) => { const r = R0 * 0.5 + hash(i) * R0 * 1.1, a = hash(i + 50) * 6.283; return [cxm + Math.cos(a) * r, my + Math.sin(a) * r * 0.92]; });
  plexus(x, pts, 110, LAV, 0.45); x.fillStyle = WHITE; for (const q of pts) x.fillRect(q[0] - 1.5, q[1] - 1.5, 3, 3);
  ticks(x, cxm, my, mr + 40, 90, 6, 0.3, WHITE, 0.75);
  dashedRing(x, cxm, my, mr + 75, 0.5, LAV, 0.7, 1.5, 36, 0.4);
  ticks(x, cxm, my, R0 + 30, 180, 6, 0, LAV, 0.4);
  mark(x, cxm, my, mr, 2.1, WHITE, 1, { disc: INK });
  // title
  const ty = portrait ? H * 0.70 : H * 0.735, ts = portrait ? 250 : 185;
  extrude(x, 'KIRO', cxm, ty, U(900, ts), ts, 20, Math.PI * 0.3, WHITE, DEEP, 12, 1);
  const { total } = layout(x, 'KIRO', U(900, ts), 12);
  brackets(x, cxm - total / 2 - 30, ty - ts * 0.55, total + 60, ts * 1.1, 22, LAV, 0.9, 2);
  measure(x, cxm - total / 2, cxm + total / 2, ty - ts * 0.62 - 6, LAV, `${total.toFixed(0)}px  /  UNBOUNDED 900`, 0.8);
  label(x, 'VISUAL  SIGNAL  —  2026', cxm, ty + ts * 0.62 + 34, 1, WHITE, portrait ? 24 : 20, 'center');
  label(x, '118.6 BPM  ::  16.6 SEC  ::  13 SCENES', cxm, ty + ts * 0.62 + 66, 1, LAV, 14, 'center');
  // callouts
  label(x, 'HYPOTROCHOID  R11 r4 d7', cxm + R0 * 0.62, my - R0 * 0.78, 1, LAV, 13);
  x.save(); x.strokeStyle = LAV; x.lineWidth = 1; x.beginPath(); x.moveTo(cxm + R0 * 0.62 - 6, my - R0 * 0.78 + 4); x.lineTo(cxm + R0 * 0.45, my - R0 * 0.55); x.stroke(); x.restore();
  label(x, 'SEAL  Ø' + mr * 2 + '  /  8 PETALS', cxm - R0 * 0.75, my + R0 * 0.35, 1, LAV, 13, 'right');
  tech(x, t, WHITE, { x: cxm, y: my, r: mr + 30 }, 'COVER — KIRO', true);
  // post: chroma + grain + vignette at 2x
  const d = 1.6;
  t1.globalCompositeOperation = 'source-over'; t1.drawImage(S, 0, 0); t1.globalCompositeOperation = 'multiply'; t1.fillStyle = '#ff0000'; t1.fillRect(0, 0, W, H);
  t2.globalCompositeOperation = 'source-over'; t2.drawImage(S, 0, 0); t2.globalCompositeOperation = 'multiply'; t2.fillStyle = '#00ffff'; t2.fillRect(0, 0, W, H);
  o.fillStyle = '#000'; o.fillRect(0, 0, W * SC, H * SC);
  o.drawImage(T2, -d * SC, 0, W * SC, H * SC); o.globalCompositeOperation = 'lighter'; o.drawImage(T1, d * SC, 0, W * SC, H * SC); o.globalCompositeOperation = 'source-over';
  o.globalCompositeOperation = 'overlay'; o.globalAlpha = 0.07; o.drawImage(grains[1], 0, 0, W * SC, H * SC); o.globalAlpha = 1; o.globalCompositeOperation = 'source-over';
  const vg = o.createRadialGradient(W, H, Math.min(W, H) * 0.9, W, H, Math.max(W, H) * 1.25);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.4)'); o.fillStyle = vg; o.fillRect(0, 0, W * SC, H * SC);
  fs.writeFileSync(out, OUT.toBuffer('image/png'));
}
cover(process.argv[2]);
