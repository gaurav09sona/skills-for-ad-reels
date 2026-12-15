/* Mesin Edit Motion: menggambar satu bingkai video sebagai fungsi murni waktu.
 * Data dari _data.js (dibuat render.py): EDIT (edit.json), KATA (kata.json), POT (potongan.json).
 * Tidak ada timer, transisi CSS, atau Math.random: render(t) selalu sama untuk t yang sama.
 * Pegas = respons tangga bentuk tertutup; nilai yang berganti target = jumlah satu pegas per perubahan.
 */
'use strict';
const E = window.EDIT;
const KATA = (window.KATA && window.KATA.kata) || [];
const POT = window.POT || { potongan: [], durasi: 0 };
const W = E.format.w, H = E.format.h, FPS = E.format.fps;
const DUR_FOOT = POT.durasi || 0;
const DUR = +(DUR_FOOT + (E.tambah || 0)).toFixed(4);
const SKALA = window.SKALA || 1;

/* ---------- gaya ---------- */
const GAYA_DASAR = {
  punchy: { latar: '#0d0d0f', teks: '#ffffff', aksen: '#ffd60a', aksen2: '#ff453a', gelap: '#0d0d0f',
    tampil: 'Inter', berat: 900, miring: true, besar: true, caption: 'kata', maks_kata: 3, ukuran_caption: 0.083,
    zoom_potong: [1.0, 1.13], tekan_zoom: 0.06, napas: 0.0, aksen_judul: 'kotak', sfx: 1.0, vinyet: 0.35, kartu: 'penuh' },
  minimal: { latar: '#f3f2ee', teks: '#ffffff', aksen: '#ff5a1f', aksen2: '#111111', gelap: '#111111',
    tampil: 'Inter', berat: 800, miring: false, besar: false, caption: 'baris', maks_kata: 6, ukuran_caption: 0.056,
    zoom_potong: [1.0, 1.0], tekan_zoom: 0.0, napas: 0.035, aksen_judul: 'serif', sfx: 0.55, vinyet: 0.0, kartu: 'penuh' },
  keynote: { latar: '#f5f5f7', teks: '#1d1d1f', aksen: '#0071e3', aksen2: '#34c759', gelap: '#1d1d1f',
    tampil: 'Inter', berat: 800, miring: false, besar: false, caption: 'baris', maks_kata: 6, ukuran_caption: 0.054,
    zoom_potong: [1.0, 1.0], tekan_zoom: 0.0, napas: 0.03, aksen_judul: 'serif', sfx: 0.6, vinyet: 0.0, kartu: 'kartu' },
  poster: { latar: '#0a0a0a', teks: '#f5f5f5', aksen: '#ff2bd6', aksen2: '#b8ff00', gelap: '#0a0a0a',
    tampil: 'BigShoulders', berat: 700, miring: false, besar: true, caption: 'kata', maks_kata: 2, ukuran_caption: 0.12,
    zoom_potong: [1.0, 1.1], tekan_zoom: 0.08, napas: 0.0, aksen_judul: 'warna', sfx: 1.0, vinyet: 0.45, kartu: 'penuh',
    geser_warna: true },
  montase: { latar: '#000000', teks: '#ffffff', aksen: '#00e5ff', aksen2: '#ff3d71', gelap: '#000000',
    tampil: 'Bricolage', berat: 700, miring: false, besar: true, caption: 'karaoke', maks_kata: 5, ukuran_caption: 0.05,
    zoom_potong: [1.0, 1.08, 1.16], tekan_zoom: 0.05, napas: 0.02, aksen_judul: 'warna', sfx: 0.9, vinyet: 0.3, kartu: 'penuh' },
};
const G = Object.assign({}, GAYA_DASAR[E.gaya || 'punchy'] || GAYA_DASAR.punchy, E.warna || {}, E.gaya_ubah || {});
const CAP = Object.assign({ gaya: G.caption, posisi: G.kartu === 'kartu' ? 0.86 : 0.70, maks_kata: G.maks_kata,
  ukuran: G.ukuran_caption, huruf_besar: G.besar }, E.caption || {});
const FUT = Object.assign({ tata: G.kartu, fokus_x: 0.5, fokus_y: 0.42 }, E.footage || {});
const HURUF = { teks: 'Inter', tampil: G.tampil, serif: 'InstrumentSerif', mono: 'GeistMono' };
Object.assign(HURUF, E.huruf || {});
const UK = Math.min(W, H); // ukuran acuan: sisi pendek

/* ---------- matematika ---------- */
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const eOut3 = k => 1 - Math.pow(1 - clamp(k), 3);
const eOut5 = k => 1 - Math.pow(1 - clamp(k), 5);
const eIn3 = k => Math.pow(clamp(k), 3);
const eIO = k => { k = clamp(k); return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
function pegas(t, w = 16, z = 0.72) {
  if (t <= 0) return 0;
  if (z >= 1) return 1 - Math.exp(-w * t) * (1 + w * t);
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t));
}
// nilai yang berganti target berkali-kali: jumlah satu pegas per perubahan
function pegasKe(t, daftar, awal, w = 10, z = 0.9) {
  let v = awal, sebelum = awal;
  for (const [tt, target] of daftar) { v += (target - sebelum) * pegas(t - tt, w, z); sebelum = target; }
  return v;
}
function hash(n) { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
function kf(t, tabel, ease = eIO) {
  if (t <= tabel[0][0]) return tabel[0][1];
  for (let i = 1; i < tabel.length; i++) if (t <= tabel[i][0]) {
    const [t0, v0] = tabel[i - 1], [t1, v1] = tabel[i];
    return lerp(v0, v1, ease((t - t0) / (t1 - t0)));
  }
  return tabel[tabel.length - 1][1];
}
// masuk/keluar standar untuk elemen bertempo [t, sampai]
function hidup(t, g, masuk = 0.35, keluar = 0.22) {
  const a = g.t, b = g.sampai ?? DUR;
  if (t < a || t > b) return null;
  return { k: t - a, sisa: b - t, masuk: clamp((t - a) / masuk), keluar: clamp((b - t) / keluar) };
}
const bersih = w => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

/* ---------- kanvas ---------- */
const cv = document.getElementById('cv');
cv.width = Math.round(W * SKALA); cv.height = Math.round(H * SKALA);
const ctx = cv.getContext('2d');
const acc = document.createElement('canvas'); acc.width = cv.width; acc.height = cv.height;
const actx = acc.getContext('2d');
function font(uk, kel = 'teks', berat = 800, miring = false) {
  return `${miring ? 'italic ' : ''}${berat} ${Math.round(uk)}px "${HURUF[kel] || kel}"`;
}
function rrect(x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2);
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

/* ---------- teks: *aksen* + bungkus baris ---------- */
function urai(teks, besar) {
  const kata = []; let aksen = false;
  String(teks).split('*').forEach((bag, i) => {
    if (i > 0) aksen = !aksen;
    bag.split(/\s+/).filter(Boolean).forEach(w => kata.push({ w: besar ? w.toUpperCase() : w, aksen }));
  });
  return kata;
}
function tata(kata, maxW, f, fAksen) {
  const baris = [[]]; let lebar = 0;
  ctx.font = f; const spasi = ctx.measureText(' ').width;
  for (const k of kata) {
    ctx.font = k.aksen && fAksen ? fAksen : f;
    k.lebar = ctx.measureText(k.w).width;
    const tambah = (baris[baris.length - 1].length ? spasi : 0) + k.lebar;
    if (baris[baris.length - 1].length && lebar + tambah > maxW) { baris.push([]); lebar = 0; }
    const b = baris[baris.length - 1];
    k.x = lebar + (b.length ? spasi : 0); lebar = k.x + k.lebar; b.push(k);
  }
  return baris.map(b => ({ kata: b, lebar: b.length ? b[b.length - 1].x + b[b.length - 1].lebar : 0 }));
}

/* ---------- bingkai footage ---------- */
const CACHE = new Map();
const pad6 = i => String(i).padStart(6, '0');
function muat(src) {
  if (CACHE.has(src)) return CACHE.get(src).p;
  const img = new Image(); const ent = { img, ok: false };
  ent.p = new Promise(res => { img.onload = () => { ent.ok = true; img.decode().catch(() => 0).then(res); }; img.onerror = () => res(); });
  img.src = src; CACHE.set(src, ent); return ent.p;
}
const gambar = src => { const e = CACHE.get(src); return e && e.ok ? e.img : null; };
const NUTAMA = POT.potongan.reduce((s, p) => s + p.n, 0);
function srcUtama(t) { return NUTAMA ? `bingkai/utama/${pad6(clamp(Math.floor(t * FPS + 1e-4), 0, NUTAMA - 1))}.jpg` : null; }
const GRAFIS = (E.grafis || []).map((g, i) => Object.assign({ id: g.id || `g${i}` }, g));
function srcBroll(g, t) {
  const n = Math.round((g.sampai - g.t) * FPS) + 1;
  return `bingkai/${g.id}/${pad6(clamp(Math.floor((t - g.t) * FPS + 1e-4), 0, n - 1))}.jpg`;
}
function sumberPada(t) {
  const s = [srcUtama(t)];
  for (const g of GRAFIS) {
    if (g.jenis === 'broll' && t >= g.t - 0.05 && t <= g.sampai + 0.05) s.push(srcBroll(g, t));
    if ((g.jenis === 'gambar' || g.gambar) && t >= g.t - 0.5 && t <= (g.sampai ?? DUR)) s.push(g.file || g.gambar);
  }
  return s.filter(Boolean);
}
function gambarCover(img, bx, by, bw, bh, z = 1, fx = 0.5, fy = 0.5, geserX = 0, geserY = 0) {
  if (!img) return;
  const s = Math.max(bw / img.naturalWidth, bh / img.naturalHeight) * z;
  const dw = img.naturalWidth * s, dh = img.naturalHeight * s;
  let dx = bx + fx * (bw - dw) + geserX, dy = by + fy * (bh - dh) + geserY;
  if (!geserX) dx = clamp(dx, bx + bw - dw, bx);
  if (!geserY) dy = clamp(dy, by + bh - dh, by);
  ctx.drawImage(img, dx, dy, dw, dh);
}

/* ---------- garis waktu: potongan, kata, tekanan ---------- */
const TEKAN = new Set((E.tekan || []).map(bersih));
KATA.forEach((k, i) => { k.i = i; k.tekan = TEKAN.has(bersih(k.w)); });
const BATAS = POT.potongan.map(p => p.keluar).filter(x => x > 0.01); // waktu potong
function indeksPotongan(t) { let i = 0; for (const b of BATAS) if (t >= b) i++; return i; }
const TRANSISI = (E.transisi || []).map(x => Object.assign({ lama: 0.24 }, x));

// potongan caption
const CHUNK = [];
(function () {
  if (CAP.gaya === 'tidak' || !KATA.length) return;
  let cur = [];
  const tutup = () => { if (cur.length) CHUNK.push({ kata: cur, a: cur[0].a }); cur = []; };
  KATA.forEach((k, i) => {
    const prev = KATA[i - 1];
    if (cur.length && (cur.length >= CAP.maks_kata || k.a - prev.b > 0.32 || BATAS.some(b => prev.b <= b + 0.01 && k.a >= b - 0.01 && CAP.gaya === 'kata'))) tutup();
    if (cur.length && /[.,!?;:]$/.test(prev.w) && cur.length >= Math.min(2, CAP.maks_kata)) tutup();
    cur.push(k);
  });
  tutup();
  CHUNK.forEach((c, i) => {
    const akhir = c.kata[c.kata.length - 1].b + 0.25;
    c.b = i + 1 < CHUNK.length ? Math.min(CHUNK[i + 1].a, akhir) : akhir;
  });
})();

/* ---------- kamera ---------- */
const KAMERA = (E.kamera || []).slice().sort((a, b) => a.t - b.t);
function kamera(t) {
  const ip = indeksPotongan(t);
  const lv = G.zoom_potong;
  let z = lv[ip % lv.length];
  if (E.zoom_potong === false) z = 1;
  const pot = POT.potongan[Math.min(ip, POT.potongan.length - 1)];
  if (G.napas && pot) z *= 1 + G.napas * clamp((t - pot.keluar) / Math.max(1, pot.n / FPS));
  // dorong masuk pada kata yang ditekan, dilepas di potongan berikutnya
  if (G.tekan_zoom) {
    const mulaiP = ip ? BATAS[ip - 1] : 0;
    for (const k of KATA) if (k.tekan && k.a >= mulaiP && k.a <= t) z *= 1 + G.tekan_zoom * pegas(t - k.a, 14, 0.8);
  }
  let fx = FUT.fokus_x, fy = FUT.fokus_y, zm = 1;
  if (KAMERA.length) {
    zm = pegasKe(t, KAMERA.map(k => [k.t, k.zoom ?? 1]), 1, 9, 0.92);
    fx = pegasKe(t, KAMERA.map(k => [k.t, k.fx ?? FUT.fokus_x]), FUT.fokus_x, 9, 0.92);
    fy = pegasKe(t, KAMERA.map(k => [k.t, k.fy ?? FUT.fokus_y]), FUT.fokus_y, 9, 0.92);
  }
  return { z: z * zm * (FUT.zoom || 1), fx, fy };
}
function kotakFootage() {
  if (FUT.kotak) { const [x, y, w, h] = FUT.kotak; return [x * W, y * H, w * W, h * H, UK * 0.04]; }
  if (FUT.tata === 'kartu') {
    if (H > W) { const m = W * 0.06; return [m, H * 0.08, W - 2 * m, H * 0.66, UK * 0.05]; }
    const w = W * 0.78, h = w * H / W; return [(W - w) / 2, H * 0.06, w, h, UK * 0.04];
  }
  return [0, 0, W, H, 0];
}

/* ---------- lapisan ---------- */
function lapisFootage(t) {
  const img = gambar(srcUtama(Math.min(t, DUR_FOOT - 1e-3)));
  const cam = kamera(t);
  let gx = 0, zx = 1, kilat = 0;
  for (const tr of TRANSISI) {
    const d = t - tr.t, L = tr.lama / 2;
    if (Math.abs(d) > L) continue;
    if (tr.jenis === 'whip') gx = d < 0 ? -W * 0.55 * eIn3((d + L) / L) : W * 0.55 * (1 - eOut3(d / L));
    if (tr.jenis === 'zoom') zx = 1 + 0.35 * (1 - Math.abs(d) / L);
    if (tr.jenis === 'kilat') kilat = 1 - Math.abs(d) / L;
  }
  const [bx, by, bw, bh, r] = kotakFootage();
  ctx.save();
  if (r) {
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,0.22)'; ctx.shadowBlur = UK * 0.05; ctx.shadowOffsetY = UK * 0.015;
    rrect(bx, by, bw, bh, r); ctx.fillStyle = '#000'; ctx.fill(); ctx.restore();
    rrect(bx, by, bw, bh, r); ctx.clip();
  }
  if (gx) { // jejak gerak cambuk
    for (let i = 0; i < 6; i++) { ctx.globalAlpha = i ? 0.22 : 1; gambarCover(img, bx, by, bw, bh, cam.z * zx, cam.fx, cam.fy, gx - i * Math.sign(gx) * W * 0.035, 0); }
    ctx.globalAlpha = 1;
  } else if (zx > 1.001) {
    for (let i = 0; i < 5; i++) { ctx.globalAlpha = i ? 0.2 : 1; gambarCover(img, bx, by, bw, bh, cam.z * zx * (1 + i * 0.025), cam.fx, cam.fy); }
    ctx.globalAlpha = 1;
  } else gambarCover(img, bx, by, bw, bh, cam.z, cam.fx, cam.fy);
  if (G.vinyet && !r) {
    const gr = ctx.createRadialGradient(W / 2, H / 2, UK * 0.35, W / 2, H / 2, Math.hypot(W, H) * 0.6);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${G.vinyet})`);
    ctx.fillStyle = gr; ctx.fillRect(0, 0, W, H);
  }
  ctx.restore();
  if (kilat) { ctx.fillStyle = `rgba(255,255,255,${kilat * 0.85})`; ctx.fillRect(0, 0, W, H); }
}

function lapisBroll(t, g) {
  const h = hidup(t, g, 0.3, 0.18); if (!h) return;
  const img = gambar(srcBroll(g, t));
  const tata = g.tata || 'penuh';
  ctx.save();
  if (tata === 'penuh') {
    const sk = lerp(1.12, 1, eOut5(h.masuk)) * (1 + 0.04 * clamp(h.k / Math.max(1, g.sampai - g.t)));
    const masukX = (1 - eOut5(h.masuk)) * W * 0.25;
    ctx.globalAlpha = Math.min(1, h.masuk * 3, h.keluar * 1.5);
    gambarCover(img, 0, 0, W, H, sk, g.fokus_x ?? 0.5, 0.5, masukX || 0, 0);
  } else if (tata === 'pip' || tata === 'kartu') {
    const bw = (g.lebar || 0.42) * W, bh = bw * (g.rasio || (H > W ? 1.25 : 0.5625));
    const cx = (g.x ?? 0.72) * W, cy = (g.y ?? 0.3) * H;
    const s = pegas(h.k, 14, 0.7) * eOut3(h.keluar);
    ctx.translate(cx, cy); ctx.scale(s, s); ctx.rotate((g.sudut || 0) * Math.PI / 180);
    ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = UK * 0.04;
    rrect(-bw / 2, -bh / 2, bw, bh, UK * 0.035); ctx.fillStyle = '#fff'; ctx.fill(); ctx.shadowBlur = 0;
    rrect(-bw / 2 + 6, -bh / 2 + 6, bw - 12, bh - 12, UK * 0.03); ctx.clip();
    gambarCover(img, -bw / 2, -bh / 2, bw, bh, 1);
  } else if (tata === 'atas' || tata === 'bawah') {
    const y0 = tata === 'atas' ? 0 : H / 2;
    const geser = (1 - eOut5(h.masuk)) * H * 0.5 * (tata === 'atas' ? -1 : 1);
    ctx.beginPath(); ctx.rect(0, y0 + geser, W, H / 2); ctx.clip();
    gambarCover(img, 0, y0 + geser, W, H / 2, 1);
  }
  ctx.restore();
}

function lapisKartu(t, g, penutup = false) {
  const a = g.t, b = penutup ? DUR + 1 : (g.sampai ?? a + 2);
  if (t < a || t > b) return;
  const R = Math.hypot(W, H) * 1.05;
  const ox = (g.x ?? 0.5) * W, oy = (g.y ?? 0.5) * H;
  const masuk = eIO((t - a) / 0.36), keluar = penutup ? 1 : eIO((b - t) / 0.32);
  const r = R * Math.min(masuk, keluar);
  const warna = g.warna || (g.aksen ? G.aksen : (penutup ? G.latar : G.gelap));
  ctx.save();
  ctx.beginPath(); ctx.arc(ox, oy, Math.max(0, r), 0, Math.PI * 2); ctx.fillStyle = warna; ctx.fill(); ctx.clip();
  const terang = kecerahan(warna) > 0.6;
  const warnaTeks = g.warna_teks || (terang ? '#111111' : '#ffffff');
  const k = t - a - 0.16;
  if (g.gambar) {
    const img = gambar(g.gambar);
    if (img) {
      const lw = (g.lebar_gambar || 0.28) * W, lh = lw * img.naturalHeight / img.naturalWidth, s = pegas(k, 13, 0.7);
      ctx.save(); ctx.translate(W / 2, H * 0.36); ctx.scale(s, s); ctx.drawImage(img, -lw / 2, -lh / 2, lw, lh); ctx.restore();
    }
  }
  if (g.teks) teksBlok(g.teks, k, { y: g.gambar ? 0.55 : 0.46, uk: g.ukuran || (H > W ? 0.12 : 0.09), warna: warnaTeks, aksen: g.aksen ? warnaTeks : G.aksen, rata: 'tengah', keluar: keluar < 1 ? keluar : 1 });
  if (g.sub) {
    const s = eOut3((k - 0.35) / 0.4);
    ctx.globalAlpha = s; ctx.font = font(UK * 0.042, g.sub_huruf || 'teks', 700); ctx.fillStyle = warnaTeks;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(g.sub, W / 2, H * (g.gambar ? 0.72 : 0.62) + (1 - s) * UK * 0.03); ctx.globalAlpha = 1; ctx.textAlign = 'left';
  }
  ctx.restore();
}
function kecerahan(hex) {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex || ''); if (!m) return 0;
  const n = parseInt(m[1], 16); return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255;
}

// blok teks kinetik: kata naik dari garis masker, bergiliran
function teksBlok(teks, k, o) {
  const uk = UK * o.uk, besar = o.besar ?? G.besar;
  const f = font(uk, 'tampil', G.berat, G.miring && G.tampil === 'Inter');
  const fA = G.aksen_judul === 'serif' ? font(uk * 1.08, 'serif', 400, true) : f;
  const kata = urai(teks, besar && G.aksen_judul !== 'serif' ? true : besar);
  const baris = tata(kata, W * (o.lebar || 0.86), f, fA);
  const lh = uk * (G.tampil === 'BigShoulders' ? 0.98 : 1.12);
  const total = baris.length * lh;
  let y0 = o.y * H - total / 2;
  if (o.latar) { // panel gelap seukuran blok teks
    const lb = Math.max(...baris.map(b => b.lebar)), pd = uk * 0.45;
    const xl = o.rata === 'kiri' ? W * 0.07 - pd : (W - lb) / 2 - pd;
    ctx.save(); ctx.globalAlpha = o.latar; ctx.fillStyle = G.gelap;
    rrect(xl, y0 - pd * 0.6, lb + pd * 2, total + pd * 1.2, uk * 0.3); ctx.fill(); ctx.restore();
  }
  let idx = 0;
  ctx.textBaseline = 'alphabetic';
  baris.forEach((b, bi) => {
    const x0 = o.rata === 'kiri' ? W * 0.07 : (W - b.lebar) / 2;
    const yb = y0 + bi * lh + lh * 0.8;
    ctx.save();
    ctx.beginPath(); ctx.rect(0, y0 + bi * lh - lh * 0.15, W, lh * 1.25); ctx.clip();
    for (const w of b.kata) {
      const kk = k - idx * 0.055; idx++;
      const p = pegas(kk, 15, 0.82);
      if (kk <= 0) continue;
      const dy = (1 - p) * lh * 1.0 + (1 - (o.keluar ?? 1)) * lh;
      const x = x0 + w.x;
      ctx.font = w.aksen ? fA : f;
      if (w.aksen && G.aksen_judul === 'kotak') {
        const pk = eOut5((kk - 0.12) / 0.3);
        ctx.fillStyle = G.aksen; ctx.fillRect(x - uk * 0.08, yb - uk * 0.86 + dy, (w.lebar + uk * 0.16) * pk, uk * 1.04);
        ctx.fillStyle = G.gelap;
      } else ctx.fillStyle = w.aksen ? (o.aksen || G.aksen) : o.warna;
      if (o.garis && G.contur !== false) { ctx.lineWidth = uk * 0.14; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.strokeText(w.w, x, yb + dy); }
      if (G.geser_warna && w.aksen && kk < 0.4) {
        const g2 = (0.4 - kk) / 0.4 * uk * 0.05; const f0 = ctx.fillStyle;
        ctx.globalAlpha = 0.5; ctx.fillStyle = G.aksen2; ctx.fillText(w.w, x + g2, yb + dy - g2 * 0.5); ctx.globalAlpha = 1; ctx.fillStyle = f0;
      }
      ctx.fillText(w.w, x, yb + dy);
    }
    ctx.restore();
  });
  return { tinggi: total, y0 };
}

function lapisJudul(t, g) {
  const h = hidup(t, g, 0.4, 0.25); if (!h) return;
  const y = { atas: 0.15, tengah: 0.45, bawah: 0.78 }[g.posisi || 'atas'] ?? g.y ?? 0.15;
  const uk = g.ukuran || (H > W ? 0.1 : 0.075);
  const pakaiLatar = g.latar ?? (FUT.tata === 'kartu');
  teksBlok(g.teks, h.k, { y, uk, latar: pakaiLatar ? 0.88 * eOut3(h.masuk) * eOut3(h.keluar) : 0, warna: g.warna || (pakaiLatar ? '#ffffff' : G.teks), rata: g.rata === 'kiri' ? 'kiri' : 'tengah', garis: !pakaiLatar, keluar: eOut3(h.keluar) });
}

function pil(teks, cx, cy, s, o = {}) {
  const uk = UK * (o.uk || 0.04);
  ctx.font = font(uk, o.huruf || 'teks', 800);
  const tw = ctx.measureText(teks).width, pw = tw + uk * 1.3, ph = uk * 1.75;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate((o.sudut || 0) * Math.PI / 180); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(0,0,0,0.3)'; ctx.shadowBlur = uk * 0.6; ctx.shadowOffsetY = uk * 0.15;
  rrect(-pw / 2, -ph / 2, pw, ph, o.kotak ? uk * 0.3 : ph / 2); ctx.fillStyle = o.latar || G.gelap; ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.fillStyle = o.warna || '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(teks, 0, uk * 0.04); ctx.restore(); ctx.textAlign = 'left';
  return { pw, ph };
}

function lapisLabel(t, g) {
  const h = hidup(t, g, 0.3, 0.2); if (!h) return;
  const s = pegas(h.k, 16, 0.62) * eOut3(h.keluar);
  const cx = (g.x ?? 0.5) * W, cy = (g.y ?? 0.25) * H;
  if (g.panah) {
    const [px, py] = [g.panah[0] * W, g.panah[1] * H], d = eOut3((h.k - 0.15) / 0.35) * h.keluar;
    ctx.save(); ctx.strokeStyle = G.aksen; ctx.lineWidth = UK * 0.006; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(lerp(cx, px, d), lerp(cy, py, d)); ctx.stroke();
    if (d > 0.95) { ctx.fillStyle = G.aksen; ctx.beginPath(); ctx.arc(px, py, UK * 0.012 * (1 + 0.15 * Math.sin(h.k * 8)), 0, 7); ctx.fill(); }
    ctx.restore();
  }
  pil(g.teks, cx, cy, s, { uk: g.ukuran || 0.04, latar: g.aksen ? G.aksen : G.gelap, warna: g.aksen ? G.gelap : '#fff' });
}

function lapisStiker(t, g) {
  const h = hidup(t, g, 0.3, 0.18); if (!h) return;
  const s = pegas(h.k, 18, 0.42) * eOut3(h.keluar);
  const goyang = Math.sin(h.k * 9) * Math.exp(-h.k * 3) * 6;
  pil(g.teks, (g.x ?? 0.5) * W, (g.y ?? 0.3) * H, s, { uk: g.ukuran || 0.06, huruf: 'tampil', kotak: true,
    latar: g.latar || G.aksen, warna: g.warna || G.gelap, sudut: (g.sudut ?? -6) + goyang });
}

function lapisAngka(t, g) {
  const h = hidup(t, g, 0.35, 0.22); if (!h) return;
  const lama = g.lama || 1.0, k = eOut3((h.k - 0.1) / lama);
  const v = lerp(g.dari ?? 0, g.ke, k);
  const des = g.desimal ?? (Number.isInteger(g.ke) ? 0 : 1);
  const teks = `${g.awalan || ''}${v.toLocaleString('id-ID', { minimumFractionDigits: des, maximumFractionDigits: des })}${g.akhiran || ''}`;
  const cx = (g.x ?? 0.5) * W, cy = (g.y ?? 0.4) * H, s = pegas(h.k, 15, 0.7) * eOut3(h.keluar);
  const uk = UK * (g.ukuran || 0.2);
  ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s);
  ctx.font = font(uk, 'tampil', G.berat); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  if (g.latar !== false) {
    const tw = Math.max(ctx.measureText(teks).width, uk * 2.2);
    ctx.fillStyle = 'rgba(0,0,0,0.55)'; rrect(-tw / 2 - uk * 0.3, -uk * 0.95, tw + uk * 0.6, uk * (g.label ? 1.75 : 1.25), uk * 0.18); ctx.fill();
  }
  ctx.lineWidth = uk * 0.06; ctx.strokeStyle = 'rgba(0,0,0,0.6)'; ctx.strokeText(teks, 0, 0);
  ctx.fillStyle = G.aksen; ctx.fillText(teks, 0, 0);
  if (g.label) { ctx.font = font(uk * 0.22, 'teks', 800); ctx.fillStyle = '#fff'; ctx.fillText(G.besar ? g.label.toUpperCase() : g.label, 0, uk * 0.42); }
  ctx.restore(); ctx.textAlign = 'left';
}

function lapisDaftar(t, g) {
  const h = hidup(t, g, 0.3, 0.22); if (!h) return;
  const isi = g.isi || [], waktu = g.waktu || isi.map((_, i) => g.t + 0.25 + i * (g.jeda || 0.7));
  const uk = UK * (g.ukuran || 0.048), lh = uk * 1.75;
  const x0 = (g.x ?? 0.08) * W, y0 = (g.y ?? 0.3) * H, lebar = (g.lebar ?? 0.84) * W;
  ctx.save(); ctx.globalAlpha = eOut3(h.masuk) * eOut3(h.keluar);
  ctx.fillStyle = 'rgba(10,10,12,0.78)'; rrect(x0, y0, lebar, lh * isi.length + uk * 1.1, uk * 0.5); ctx.fill();
  if (g.judul) { ctx.font = font(uk * 0.7, 'mono', 700); ctx.fillStyle = G.aksen; ctx.fillText(g.judul.toUpperCase(), x0 + uk * 0.6, y0 - uk * 0.45); }
  isi.forEach((it, i) => {
    const k = t - waktu[i]; if (k < 0) return;
    const p = pegas(k, 16, 0.75), y = y0 + uk * 0.55 + i * lh + lh / 2;
    const cx = x0 + uk * 1.2;
    ctx.save(); ctx.globalAlpha *= clamp(k / 0.12);
    ctx.fillStyle = G.aksen; ctx.beginPath(); ctx.arc(cx, y, uk * 0.5 * p, 0, 7); ctx.fill();
    const c = eOut3((k - 0.08) / 0.2);
    ctx.strokeStyle = G.gelap; ctx.lineWidth = uk * 0.13; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(cx - uk * 0.22, y); ctx.lineTo(cx - uk * 0.22 + uk * 0.15 * clamp(c * 2), y + uk * 0.15 * clamp(c * 2));
    if (c > 0.5) ctx.lineTo(cx - uk * 0.07 + uk * 0.3 * clamp(c * 2 - 1), y + uk * 0.15 - uk * 0.32 * clamp(c * 2 - 1)); ctx.stroke();
    ctx.font = font(uk, 'teks', 800); ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle';
    ctx.fillText(it, cx + uk * 0.9 + (1 - p) * uk, y + uk * 0.04);
    ctx.restore();
  });
  ctx.restore();
}

function lapisGambar(t, g) {
  const h = hidup(t, g, 0.35, 0.2); if (!h) return;
  const img = gambar(g.file); if (!img) return;
  const lw = (g.lebar || 0.4) * W, lh = lw * img.naturalHeight / img.naturalWidth;
  const s = pegas(h.k, 14, 0.75) * eOut3(h.keluar);
  // opsional "goyang": derajat ayunan pelan + napas (skala ±1,2%), fungsi murni waktu
  const ay = g.goyang ? Math.sin(h.k * 2.1) * g.goyang : 0;
  const np = g.goyang ? 1 + 0.012 * Math.sin(h.k * 3.3) : 1;
  ctx.save(); ctx.translate((g.x ?? 0.5) * W, (g.y ?? 0.35) * H); ctx.scale(s, s * np); ctx.rotate(((g.sudut || 0) + ay) * Math.PI / 180);
  if (g.bayangan !== false) { ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = UK * 0.04; ctx.shadowOffsetY = UK * 0.01; }
  if (g.sudut_bulat) { rrect(-lw / 2, -lh / 2, lw, lh, UK * g.sudut_bulat); ctx.fillStyle = '#fff'; ctx.fill(); ctx.shadowColor = 'transparent'; ctx.clip(); }
  ctx.drawImage(img, -lw / 2, -lh / 2, lw, lh); ctx.restore();
}

function lapisSorot(t, g) {
  const h = hidup(t, g, 0.3, 0.2); if (!h) return;
  const r = (g.r || 0.12) * UK * lerp(1.5, 1, eOut5(h.masuk)) * (1 + 0.04 * Math.sin(h.k * 6));
  ctx.save(); ctx.globalAlpha = eOut3(h.masuk) * eOut3(h.keluar);
  ctx.strokeStyle = G.aksen; ctx.lineWidth = UK * 0.008;
  ctx.beginPath(); ctx.arc((g.x ?? 0.5) * W, (g.y ?? 0.4) * H, r, 0, 7); ctx.stroke(); ctx.restore();
}

/* ---------- caption ---------- */
function captionTertutup(t) {
  return GRAFIS.some(g => (g.jenis === 'kartu' && t >= g.t && t <= g.sampai) || (g.jenis === 'penutup' && t >= g.t + 0.2) ||
    (g.sembunyikan_caption && t >= g.t && t <= (g.sampai ?? DUR)));
}
// kata yang sedang diucapkan = kata terakhir yang sudah mulai (hanya satu)
function kataAktif(c, t) {
  let akt = null;
  for (const k of c.kata) if (t >= k.a - 0.02) akt = k;
  return akt && t < akt.b + 0.15 ? akt : null;
}
function lapisCaption(t) {
  if (CAP.gaya === 'tidak' || captionTertutup(t)) return;
  const c = CHUNK.find(c => t >= c.a - 0.04 && t < c.b); if (!c) return;
  const kata = c.kata.map(k => ({ w: CAP.huruf_besar ? k.w.toUpperCase() : k.w, aksen: k.tekan, src: k }));
  const y = CAP.posisi * H;
  if (CAP.gaya === 'kata') {
    const uk = UK * CAP.ukuran, f = font(uk, 'tampil', G.berat, G.miring && G.tampil === 'Inter');
    const baris = tata(kata, W * 0.84, f), lh = uk * 1.08;
    baris.forEach((b, bi) => {
      const x0 = (W - b.lebar) / 2, yb = y + (bi - (baris.length - 1) / 2) * lh + uk * 0.35;
      for (const w of b.kata) {
        const k = t - w.src.a + 0.04; if (k < 0) continue;
        const p = pegas(k, 22, 0.55), s = 0.72 + 0.28 * p;
        const aktif = w.src === kataAktif(c, t);
        ctx.save(); ctx.translate(x0 + w.x + w.lebar / 2, yb - uk * 0.35); ctx.scale(s, s);
        ctx.font = f; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        if (G.contur !== false) {
          ctx.lineWidth = uk * 0.17; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.9)';
          ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = uk * 0.25; ctx.shadowOffsetY = uk * 0.06;
          ctx.strokeText(w.w, 0, 0); ctx.shadowColor = 'transparent';
        }
        ctx.fillStyle = w.aksen ? G.aksen2 : (aktif ? G.aksen : (G.teks_caption || '#ffffff'));
        ctx.fillText(w.w, 0, 0); ctx.restore();
      }
    });
  } else {
    const uk = UK * CAP.ukuran, f = font(uk, 'teks', 700);
    const baris = tata(kata, W * 0.86, f), lh = uk * 1.3;
    const naik = eOut5((t - c.a + 0.04) / 0.22);
    const total = baris.length * lh;
    const latarPil = CAP.gaya === 'karaoke' || G.kartu === 'kartu';
    const gelapTeks = G.kartu === 'kartu' && kecerahan(G.latar) > 0.6;
    if (latarPil) {
      const lb = Math.max(...baris.map(b => b.lebar));
      ctx.save(); ctx.globalAlpha = naik * (gelapTeks ? 0.0 : 0.62); ctx.fillStyle = '#000';
      rrect((W - lb) / 2 - uk * 0.6, y - total / 2 - uk * 0.35, lb + uk * 1.2, total + uk * 0.5, uk * 0.5); ctx.fill(); ctx.restore();
    }
    baris.forEach((b, bi) => {
      const x0 = (W - b.lebar) / 2, yb = y - total / 2 + bi * lh + uk * 1.0;
      ctx.save(); ctx.beginPath(); ctx.rect(0, yb - uk * 1.15, W, lh * 1.05); ctx.clip();
      for (const w of b.kata) {
        const sudah = t >= w.src.a - 0.02, aktif = w.src === kataAktif(c, t);
        ctx.font = f; const dy = (1 - naik) * lh;
        if (CAP.gaya === 'karaoke' && aktif) {
          ctx.fillStyle = G.aksen; rrect(x0 + w.x - uk * 0.15, yb - uk * 0.92 + dy, w.lebar + uk * 0.3, uk * 1.18, uk * 0.2); ctx.fill();
        }
        ctx.globalAlpha = sudah ? 1 : 0.42;
        if (!gelapTeks) { ctx.shadowColor = 'rgba(0,0,0,0.65)'; ctx.shadowBlur = uk * 0.3; ctx.shadowOffsetY = uk * 0.05; }
        ctx.fillStyle = gelapTeks ? (w.aksen ? G.aksen : G.teks) : (CAP.gaya === 'karaoke' && aktif ? G.gelap : (w.aksen ? G.aksen : '#ffffff'));
        ctx.fillText(w.w, x0 + w.x, yb + dy); ctx.shadowColor = 'transparent'; ctx.globalAlpha = 1;
      }
      ctx.restore();
    });
  }
}

function lapisProgres(t) {
  if (!E.progres) return;
  ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(0, 0, W, UK * 0.006);
  ctx.fillStyle = G.aksen; ctx.fillRect(0, 0, W * clamp(t / DUR), UK * 0.006);
}

/* ---------- render ---------- */
const LAPIS = { broll: lapisBroll, judul: lapisJudul, label: lapisLabel, stiker: lapisStiker, angka: lapisAngka,
  daftar: lapisDaftar, gambar: lapisGambar, sorot: lapisSorot };
function render(t) {
  ctx.setTransform(SKALA, 0, 0, SKALA, 0, 0);
  ctx.globalAlpha = 1; ctx.fillStyle = G.latar; ctx.fillRect(0, 0, W, H);
  lapisFootage(t);
  for (const g of GRAFIS) if (g.jenis === 'broll') lapisBroll(t, g);
  for (const g of GRAFIS) if (g.jenis === 'kartu') lapisKartu(t, g);
  for (const g of GRAFIS) if (LAPIS[g.jenis] && g.jenis !== 'broll') LAPIS[g.jenis](t, g);
  lapisCaption(t);
  for (const g of GRAFIS) if (g.jenis === 'penutup') lapisKartu(t, Object.assign({ warna: G.latar === '#000000' ? G.aksen : G.latar }, g), true);
  lapisProgres(t);
}

/* ---------- kejadian suara (untuk mix.py) ---------- */
function kejadian() {
  const out = [], tambah = (t, jenis, gain = 1) => { if (t >= 0 && t < DUR) out.push({ t: +t.toFixed(3), jenis, gain: +(gain * G.sfx).toFixed(2) }); };
  if (E.sfx === false) return [];
  for (const g of GRAFIS) {
    if (g.sfx === false) continue;
    const j = g.jenis;
    if (j === 'judul') tambah(g.t, 'whoosh', 0.8);
    if (j === 'label' || j === 'gambar' || j === 'sorot') tambah(g.t, 'pop', 0.7);
    if (j === 'stiker') tambah(g.t, 'pop', 1.0);
    if (j === 'broll' && (g.tata || 'penuh') === 'penuh') tambah(g.t, 'whoosh', 0.7);
    if (j === 'broll' && g.tata && g.tata !== 'penuh') tambah(g.t, 'pop', 0.7);
    if (j === 'kartu') { tambah(g.t, 'whoosh', 0.9); tambah(g.t + 0.3, 'hit', 0.6); tambah(g.sampai - 0.3, 'whoosh', 0.6); }
    if (j === 'penutup') { tambah(g.t, 'whoosh', 0.9); tambah(g.t + 0.32, 'hit', 0.9); }
    if (j === 'angka') { const n = 8, lama = g.lama || 1; for (let i = 0; i < n; i++) tambah(g.t + 0.1 + eOut3(i / n) * lama * 0.9, 'tik', 0.35); tambah(g.t + 0.1 + lama, 'ding', 0.6); }
    if (j === 'daftar') (g.waktu || (g.isi || []).map((_, i) => g.t + 0.25 + i * (g.jeda || 0.7))).forEach(w => tambah(w, 'klik', 0.8));
  }
  for (const tr of TRANSISI) tambah(tr.t - (tr.jenis === 'kilat' ? 0 : 0.08), tr.jenis === 'kilat' ? 'hit' : 'whoosh', 0.8);
  if (G.tekan_zoom || E.sfx_tekan) for (const k of KATA) if (k.tekan) tambah(k.a, 'pop', 0.45);
  for (const s of E.sfx_tambahan || []) out.push(s);
  return out.sort((a, b) => a.t - b.t);
}

/* ---------- API untuk render.py ---------- */
async function siapkan(ts) { await Promise.all([...new Set(ts.flatMap(sumberPada))].map(muat)); }
function bersihkanCache(t) {
  const batas = Math.floor(t * FPS) - 3;
  for (const [k] of CACHE) { const m = /bingkai\/[^/]+\/(\d+)\.jpg$/.exec(k); if (m && +m[1] < batas && k.includes('/utama/')) CACHE.delete(k); }
  if (CACHE.size > 400) for (const [k] of CACHE) { if (/bingkai\//.test(k)) CACHE.delete(k); if (CACHE.size < 200) break; }
}
window.renderBatch = async (t0, dt, n, sub = 1, rana = 0.5, q = 0.92, png = false) => {
  const ts = [];
  for (let i = 0; i < n; i++) for (let s = 0; s < sub; s++) {
    const t = Math.min(t0 + i * dt, DUR - 1e-4);
    ts.push(sub > 1 ? clamp(t + (s / (sub - 1) - 0.5) * rana * dt, 0, DUR - 1e-4) : t);
  }
  await siapkan(ts);
  const out = [];
  for (let i = 0; i < n; i++) {
    let kanvas = cv;
    if (sub > 1) {
      actx.globalAlpha = 1; actx.clearRect(0, 0, acc.width, acc.height);
      for (let s = 0; s < sub; s++) { render(ts[i * sub + s]); actx.globalAlpha = 1 / (s + 1); actx.drawImage(cv, 0, 0); }
      kanvas = acc;
    } else render(ts[i]);
    out.push(png ? kanvas.toDataURL('image/png').slice(22) : kanvas.toDataURL('image/jpeg', q).slice(23));
  }
  bersihkanCache(t0 + n * dt);
  return out;
};
window.MESIN = { DUR, W, H, FPS, kejadian, render, chunk: () => CHUNK.length };
window.siap = (async () => {
  const keluarga = [['Inter', 700], ['Inter', 800], ['Inter', 900, true], ['BigShoulders', 700], ['Bricolage', 700],
    ['Outfit', 700], ['InstrumentSerif', 400, true], ['GeistMono', 700]];
  await Promise.all(keluarga.map(([f, w, i]) => document.fonts.load(`${i ? 'italic ' : ''}${w} 40px "${f}"`).catch(() => 0)));
  return true;
})();
