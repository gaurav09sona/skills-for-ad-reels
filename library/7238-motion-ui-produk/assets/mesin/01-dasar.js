/* =====================================================================
   MESIN Motion Desain 1.0 (skill motion-ui-produk). Jangan disunting per video.
   Motion design bersih ala studio dari satu file HTML: teks kinetik, UI produk, layar HP, kursor, grafik,
   diagram, bentuk yang berubah, partikel, maskot, foto/logo/klip milik pengguna, kode/terminal, ruang 3D
   (lapisan UI dipisah dalam perspektif), perpindahan bermotivasi (elemen sama berubah jadi adegan berikut),
   kamera, musik + bunyi di setiap kejadian, narasi + caption, cek kualitas, lembar kontak, ekspor MP4.
   Semua bingkai dihitung dari waktu t lewat seek(t): tanpa animasi CSS, tanpa timer, tanpa keadaan yang
   dibawa antar-bingkai. Jadi pratinjau, gambar diam, dan ekspor selalu sama.
   Bagian suara, audio, penyusun MP4, dan ekspor WebCodecs diturunkan dari mesin motion-teks-kinetik.
   ===================================================================== */
'use strict';
const K = (typeof KONFIG !== 'undefined' && KONFIG) || {};
const Q = new URLSearchParams(location.search);
const MODE_RENDER = Q.has('render');
const UKURAN = { '9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080], '4:5': [1080, 1350] };
const [W, H] = UKURAN[K.rasio] || UKURAN['9:16'];
const POTRET = H > W, CX = W / 2, CY = H / 2;
/** satuan desain: semua ukuran (px) ditulis untuk sisi pendek 1080 */
const U = Math.min(W, H) / 1080;
const FPS = K.fps || 30;
// zona aman: 9:16 = bawah 24% dan kanan 13% tertutup UI Shorts/Reels/TikTok
const ZONA = POTRET ? { atas: .07 * H, bawah: .76 * H, kiri: .05 * W, kanan: .87 * W }
  : W === H ? { atas: .05 * H, bawah: .9 * H, kiri: .05 * W, kanan: .95 * W }
  : H / W > 1.1 ? { atas: .06 * H, bawah: .82 * H, kiri: .05 * W, kanan: .9 * W }
  : { atas: .06 * H, bawah: .9 * H, kiri: .04 * W, kanan: .96 * W };

/* ------------------------------------------------------------- utilitas */
const jepit = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, k) => a + (b - a) * k;
const E = {
  linear: x => x, inQuad: x => x * x, outQuad: x => 1 - (1 - x) * (1 - x), inOutQuad: x => (x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2),
  inCubic: x => x ** 3, outCubic: x => 1 - (1 - x) ** 3, inOutCubic: x => (x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2),
  inQuart: x => x ** 4, outQuart: x => 1 - (1 - x) ** 4, inOutQuart: x => (x < .5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2),
  outQuint: x => 1 - (1 - x) ** 5, inOutQuint: x => (x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2), inOutSine: x => -(Math.cos(Math.PI * x) - 1) / 2,
  inExpo: x => (x <= 0 ? 0 : 2 ** (10 * x - 10)), outExpo: x => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)),
  inOutExpo: x => (x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? 2 ** (20 * x - 10) / 2 : (2 - 2 ** (-20 * x + 10)) / 2),
  outBack: x => { const c1 = 1.2, c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2; },
  inBack: x => 2.2 * x ** 3 - 1.2 * x * x
};
/* pegas tertutup (fungsi waktu murni, tanpa keadaan): w = kekakuan (rad/dtk), z = redaman (1 = tanpa lewat sasaran) */
const PEGAS = { halus: { w: 11, z: 1 }, sedang: { w: 14, z: .82 }, pegas: { w: 15, z: .68 }, lentur: { w: 17, z: .48 }, cepat: { w: 22, z: .92 }, lambat: { w: 7, z: 1 } };
function pegas(t, p = 'sedang') {
  if (t <= 0) return 0;
  const { w: w0, z } = typeof p === 'object' ? p : (PEGAS[p] || PEGAS.sedang);
  if (z >= 1) return 1 - Math.exp(-w0 * t) * (1 + w0 * t);
  const wd = w0 * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + (z * w0 / wd) * Math.sin(wd * t));
}
/** lama efektif pegas sampai diam (±0,5%) */
function lamaPegas(p = 'sedang') { const { w: w0, z } = typeof p === 'object' ? p : (PEGAS[p] || PEGAS.sedang); return Math.min(2.5, 5.3 / (Math.min(1, z) * w0)); }
/** easing dari nama: 'outExpo', 'pegas', 'pegas:lentur', fungsi */
function fe(e) {
  if (typeof e === 'function') return e;
  if (typeof e === 'string' && e.startsWith('pegas')) { const p = e.split(':')[1] || 'sedang', L = lamaPegas(p); return x => (x >= 1 ? 1 : pegas(x * L, p)); }
  return E[e] || E.outExpo;
}
/** kemajuan 0..1 dengan easing: maju(t, mulai, lama, 'outExpo') */
function maju(t, mulai = 0, lama = 1, ease = 'outExpo') { return fe(ease)(jepit((t - mulai) / Math.max(1e-6, lama))); }
function antara(t, a, b, f = 0.25) { return Math.min(maju(t, a, f, 'outCubic'), 1 - maju(t, b - f, f, 'inCubic')); }
function acak(n) { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
function derau(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(acak(i), acak(i + 1), u) * 2 - 1; }
/** pembangkit acak berbenih (mulberry32) untuk partikel/pola: deterministik */
function benih(s) { let a = (typeof s === 'string' ? [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, 7) : s) >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function rgb(h) { if (Array.isArray(h)) return h; const m = String(h).match(/rgba?\(([^)]+)\)/); if (m) return m[1].split(',').slice(0, 3).map(v => parseFloat(v)); h = String(h).replace('#', ''); if (h.length === 3) h = h.split('').map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); }
function campur(a, b, k) { const A = rgb(a), B = rgb(b); return 'rgb(' + A.map((v, i) => Math.round(lerp(v, B[i], jepit(k)))).join(',') + ')'; }
function alfa(c, a) { const [r, g, b] = rgb(c); return `rgba(${r},${g},${b},${jepit(a)})`; }
/** kecerahan relatif (WCAG) dan rasio kontras dua warna */
function luma(c) { const v = rgb(c).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }
function kontras(a, b) { const x = luma(a), y = luma(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }
function ribuan(n, des = 0) { const s = Math.abs(Number(n)).toFixed(des).split('.'); s[0] = s[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.'); return (n < 0 ? '−' : '') + s.join(','); }
/** keyframe: kunci(t, [[0, 10], [1, 50, 'outExpo'], [2, [1,2]]]) — angka, larik angka, warna '#hex', atau objek */
function kunci(t, kf) {
  if (!kf || !kf.length) return undefined;
  if (t <= kf[0][0]) return kf[0][1];
  for (let i = 1; i < kf.length; i++) {
    if (t < kf[i][0]) {
      const [t0, a] = kf[i - 1], [t1, b, e] = kf[i], k = fe(e || 'inOutCubic')((t - t0) / (t1 - t0));
      return campurNilai(a, b, k);
    }
  }
  return kf[kf.length - 1][1];
}
function campurNilai(a, b, k) {
  if (typeof a === 'number' && typeof b === 'number') return lerp(a, b, k);
  if (typeof a === 'string' && a[0] === '#' && typeof b === 'string') return campur(a, b, k);
  if (Array.isArray(a) && Array.isArray(b)) return a.map((v, j) => campurNilai(v, b[j] ?? v, k));
  if (a && b && typeof a === 'object') { const o = {}; for (const q in Object.assign({}, a, b)) o[q] = campurNilai(a[q] ?? b[q], b[q] ?? a[q], k); return o; }
  return k < .5 ? a : b;
}
/** titik di kurva Bézier kubik */
function bezier(p0, p1, p2, p3, k) { const m = 1 - k; return [m * m * m * p0[0] + 3 * m * m * k * p1[0] + 3 * m * k * k * p2[0] + k * k * k * p3[0], m * m * m * p0[1] + 3 * m * m * k * p1[1] + 3 * m * k * k * p2[1] + k * k * k * p3[1]]; }
/** posisi: pecahan layar (0–1) → px; px desain → px layar */
const px = (v, sumbu) => (v === undefined ? undefined : Math.abs(v) <= 2 ? v * (sumbu === 'y' ? H : W) : v * U);
const ux = v => (v === undefined ? undefined : v * U);
/** catatan galat untuk cek + panel; HIJAU = sedang ekspor latar hijau (chroma key di CapCut) */
const catatan = [];
let HIJAU = false;
