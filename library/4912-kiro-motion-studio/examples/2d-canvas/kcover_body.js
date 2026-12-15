// ---- Kimi cover ----
function kcover(out) {
  const SC = 2, OUT = createCanvas(W * SC, H * SC), o = OUT.getContext('2d');
  const t = B(10) + 0.05; NOW = 99;
  const P = H > W, x = sx; x.setTransform(1, 0, 0, 1, 0, 0);
  bg(x, INK);
  const cyT = P ? H * 0.47 : H * 0.42;
  x.save(); x.translate(0, cyT - H / 2); rays(x, 0.6, 0.42); x.restore();
  grid(x, 60, BLUE, 0.14);
  x.save(); x.strokeStyle = WHITE; x.lineWidth = 2; x.globalAlpha = 0.25;
  for (let i = 0; i < 110; i++) { const a = hash(i * 3.3) * 6.283, r1 = 250 + hash(i) * 700; x.beginPath(); x.moveTo(W / 2 + Math.cos(a) * r1, cyT + Math.sin(a) * r1); x.lineTo(W / 2 + Math.cos(a) * (r1 + 120), cyT + Math.sin(a) * (r1 + 120)); x.stroke(); }
  x.restore();
  for (const [r, c, lw, al] of [[380, WHITE, 6, 0.5], [560, LAV, 3, 0.4], [760, BLUE, 2, 0.5]]) { x.strokeStyle = c; x.globalAlpha = al; x.lineWidth = lw; x.beginPath(); x.arc(W / 2, cyT, r, 0, 7); x.stroke(); } x.globalAlpha = 1;
  ticks(x, W / 2, cyT, 470, 180, 7, 0.2, LAV, 0.5);
  for (const s of SHARDS.slice(0, 60)) { const d = 330 + s.sp * 0.22; x.save(); x.globalAlpha = 0.85; x.translate(W / 2 + Math.cos(s.a) * d, cyT + Math.sin(s.a) * d * 0.85); x.rotate(s.a + s.rs); x.fillStyle = s.c; x.beginPath(); x.moveTo(0, -s.sz * 0.7); x.lineTo(s.sz * 0.22, s.sz * 0.42); x.lineTo(-s.sz * 0.18, s.sz * 0.14); x.closePath(); x.fill(); x.restore(); }
  chip(x, W / 2 - 120, P ? H * 0.12 : H * 0.1, '抖音热搜 · HOT', 1, WHITE, BLUE, true, 28);
  word(x, 'Kimi', W / 2, P ? H * 0.27 : H * 0.235, U(200, P ? 96 : 84), 84, { col: LAV, track: 30 });
  if (P) {
    extrude(x, 'K3.1', W / 2, H * 0.39, U(900, 290), 290, 22, Math.PI * 0.3, WHITE, DEEP, 8, 1);
    extrude(x, 'Pro', W / 2, H * 0.55, U(900, 290), 290, 22, Math.PI * 0.3, WHITE, DEEP, 8, 1);
  } else extrude(x, 'K3.1 Pro', W / 2, H * 0.42, U(900, 200), 200, 20, Math.PI * 0.3, WHITE, DEEP, 8, 1);
  const ly = P ? H * 0.69 : H * 0.6, bs = P ? 1.15 : 1;
  x.save(); x.translate(W / 2, ly); x.scale(bs, bs); x.fillStyle = BLUE; x.fillRect(-170, -76, 340, 152); x.font = ZH(900, 118); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('来了', 0, 42); x.restore();
  zlabel(x, '1 分钟看懂，强在哪', W / 2, P ? H * 0.79 : H * 0.725, 1, WHITE, P ? 48 : 40, 900, 'center');
  const tags = ['3T 级开源', '1M 上下文', '编程逼近第一梯队', '降价 33%'], fs_ = P ? 26 : 24;
  x.font = ZH(700, fs_); const ws = tags.map(s => x.measureText(s).width + fs_ * 1.4), tot = ws.reduce((a, b) => a + b, 0) + 14 * 3;
  let px = W / 2 - tot / 2; tags.forEach((s, i) => { chip(x, px, P ? H * 0.835 : H * 0.79, s, 1, i === 3 ? WHITE : LAV, INK, i === 3, fs_); px += ws[i] + 14; });
  tech(x, t, WHITE, { x: W / 2, y: P ? H * 0.47 : H * 0.42, r: P ? 380 : 470 }, 'KIRO — AI NEWS FLASH', true);
  x.save(); mark(x, W - 70, 70, 26, 2.1, WHITE, 1); x.font = U(900, 28); x.fillStyle = WHITE; x.textAlign = 'right'; x.fillText('KIRO', W - 108, 80); x.restore();
  const d = 1.6;
  t1.globalCompositeOperation = 'source-over'; t1.drawImage(S, 0, 0); t1.globalCompositeOperation = 'multiply'; t1.fillStyle = '#ff0000'; t1.fillRect(0, 0, W, H);
  t2.globalCompositeOperation = 'source-over'; t2.drawImage(S, 0, 0); t2.globalCompositeOperation = 'multiply'; t2.fillStyle = '#00ffff'; t2.fillRect(0, 0, W, H);
  o.fillStyle = '#000'; o.fillRect(0, 0, W * SC, H * SC);
  o.drawImage(T2, -d * SC, 0, W * SC, H * SC); o.globalCompositeOperation = 'lighter'; o.drawImage(T1, d * SC, 0, W * SC, H * SC); o.globalCompositeOperation = 'source-over';
  o.globalCompositeOperation = 'overlay'; o.globalAlpha = 0.07; o.drawImage(grains[1], 0, 0, W * SC, H * SC); o.globalAlpha = 1; o.globalCompositeOperation = 'source-over';
  const vg = o.createRadialGradient(W, H, Math.min(W, H) * 0.9, W, H, Math.max(W, H) * 1.25); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.4)'); o.fillStyle = vg; o.fillRect(0, 0, W * SC, H * SC);
  fs.writeFileSync(out, OUT.toBuffer('image/png'));
}
kcover(process.argv[2]);
