
/* ============================================================= GAYA (palet + huruf + latar) */
/* Resep dari bedah prompt-motion: sedikit warna, satu aksen yang tugasnya terbatas (tombol, stabilo, halo kursor,
   banjir), latar putih hangat atau hampir hitam (bukan putih/hitam murni), tiga peran huruf (tampil, UI, mono)
   + serif miring sebagai "ekor" judul. KONFIG.gaya memilih resep; KONFIG.warna / KONFIG.huruf menimpa sebagian. */
const RESEP = {
  terang: { // peluncuran produk minimal: kanvas putih hangat, UI hitam, satu aksen biru
    latar: '#f5f5f2', latar2: '#ecece7', teks: '#0e0e10', redup: '#8a8a86', garis: '#e3e3de', kartu: '#ffffff', kartuGaris: '#e6e6e1',
    aksen: '#2f6bff', aksen2: '#ff6a2a', gelap: '#0e0e10', pola: 'titik', bayangan: 1,
    huruf: { tampil: 'Inter', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 650, ui: 500 }, tracking: -0.035
  },
  gelap: { // reel studio: hampir hitam + grid titik samar, teks putih tajam, aksen oranye
    latar: '#0b0b0d', latar2: '#141418', teks: '#f3f3f1', redup: '#7d7d84', garis: '#26262c', kartu: '#151519', kartuGaris: '#2a2a31',
    aksen: '#ff5a1f', aksen2: '#4f8cff', gelap: '#000000', pola: 'titik', bayangan: 2,
    huruf: { tampil: 'Inter', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 650, ui: 500 }, tracking: -0.035
  },
  poster: { // tipografi raksasa: kondensasi tebal, warna penuh, potong di ketukan
    latar: '#ece6da', latar2: '#e2dbcd', teks: '#111111', redup: '#6f6a60', garis: '#cfc8b9', kartu: '#f7f3ea', kartuGaris: '#d8d1c2',
    aksen: '#e8342a', aksen2: '#111111', gelap: '#111111', pola: 'polos', bayangan: 0,
    huruf: { tampil: 'Kondensasi', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 700, ui: 600 }, tracking: -0.01
  },
  editorial: { // krem + serif kontras: kalimat besar, aksen bata
    latar: '#f3efe7', latar2: '#e9e3d7', teks: '#1a1a1a', redup: '#857f74', garis: '#d9d2c4', kartu: '#fbf9f4', kartuGaris: '#ddd6c8',
    aksen: '#c2410c', aksen2: '#1f3a5f', gelap: '#1a1a1a', pola: 'kertas', bayangan: 1,
    huruf: { tampil: 'Serif', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 400, ui: 500 }, tracking: -0.02
  },
  navy: { // dasbor premium: navy dalam, emas = keadaan aktif, hijau/merah hanya bermakna
    latar: '#0c0f1a', latar2: '#131722', teks: '#e8eaf2', redup: '#8b93b5', garis: '#232a3d', kartu: '#151a28', kartuGaris: '#262e44',
    aksen: '#e8b84b', aksen2: '#34d399', gelap: '#070910', pola: 'garis', bayangan: 2,
    huruf: { tampil: 'Inter', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 600, ui: 500 }, tracking: -0.03
  },
  asam: { // bumper identitas: hitam + magenta + hijau asam, tanpa gradien
    latar: '#0a0a0a', latar2: '#111111', teks: '#f5f5f5', redup: '#777777', garis: '#222222', kartu: '#121212', kartuGaris: '#262626',
    aksen: '#b8ff00', aksen2: '#ff2bd6', gelap: '#000000', pola: 'polos', bayangan: 0,
    huruf: { tampil: 'Bricolage', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 700, ui: 600 }, tracking: -0.04
  },
  studio: { // lantai studio terang untuk UI/halaman melayang
    latar: '#f9fbfb', latar2: '#eef0f4', teks: '#101114', redup: '#8c919c', garis: '#e2e5ea', kartu: '#ffffff', kartuGaris: '#e4e7ec',
    aksen: '#5b5bf0', aksen2: '#ff7a45', gelap: '#101114', pola: 'lantai', bayangan: 2,
    huruf: { tampil: 'Inter', ui: 'Inter', serif: 'Serif', mono: 'Mono' }, berat: { tampil: 650, ui: 500 }, tracking: -0.035
  }
};
const G = Object.assign({}, RESEP[K.gaya] || RESEP.terang);
Object.assign(G, K.warna || {});
G.huruf = Object.assign({}, (RESEP[K.gaya] || RESEP.terang).huruf, K.huruf || {});
G.berat = Object.assign({}, (RESEP[K.gaya] || RESEP.terang).berat, K.berat || {});
if (K.tracking !== undefined) G.tracking = K.tracking;
/** keluarga huruf CSS dari nama peran/nama huruf */
const KELUARGA = { Inter: 'MDInter', Serif: 'MDSerif', Mono: 'MDMono', Kondensasi: 'MDKondensasi', Bricolage: 'MDBricolage' };
function keluarga(nama) { const n = G.huruf[nama] || nama || G.huruf.ui; return KELUARGA[n] || KELUARGA[G.huruf[n]] || n; }
/** warna dari nama peran ('aksen', 'teks', …) atau hex */
function warna(v, cad) { if (v === undefined || v === null || v === true) return cad !== undefined ? warna(cad) : G.teks; return G[v] !== undefined && typeof G[v] === 'string' ? G[v] : v; }
const LATAR_TERANG = luma(G.latar) > .4;

/* ------------------------------------------------------------- latar */
let TEKSTUR_BUTIR = null;
function teksturButir() {
  if (TEKSTUR_BUTIR) return TEKSTUR_BUTIR;
  const c = document.createElement('canvas'); c.width = c.height = 256; const o = c.getContext('2d'), d = o.createImageData(256, 256), r = benih(99);
  for (let i = 0; i < d.data.length; i += 4) { const v = Math.round(r() * 255); d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  o.putImageData(d, 0, 0); return (TEKSTUR_BUTIR = c);
}
/** pola grid titik: satu ubin digambar sekali (resolusi layar), lalu diulang lewat createPattern — jauh lebih cepat */
const CACHE_POLA = {};
function polaTitik(c, s, wt) {
  const sk = SK, k = s + '|' + sk + '|' + (wt || ''); let e = CACHE_POLA[k];
  if (!e) {
    const n = Math.max(2, Math.round(s * sk)), cv = document.createElement('canvas'); cv.width = cv.height = n; const o = cv.getContext('2d');
    o.fillStyle = wt ? warna(wt) : alfa(LATAR_TERANG ? '#000000' : '#ffffff', LATAR_TERANG ? .09 : .1); o.beginPath(); o.arc(n / 2, n / 2, Math.max(.8, 1.6 * U * sk), 0, 6.2832); o.fill();
    e = CACHE_POLA[k] = { cv, n };
  }
  const p = c.createPattern(e.cv, 'repeat'); p.setTransform(new DOMMatrix().scale(s / e.n, s / e.n)); return p;
}
/** latar adegan: {jenis: polos|gradien|titik|garis|lantai|kertas|hud, warna, warna2, rapat} — digambar di ruang kamera */
function gambarLatar(c, lt, T) {
  lt = lt || {};
  if (HIJAU) { c.fillStyle = K.warnaHijau || '#00ff00'; c.fillRect(-W * 1.5, -H * 1.5, W * 4, H * 4); return; }
  const jenis = lt.jenis || G.pola || 'polos', w1 = warna(lt.warna, G.latar), w2 = warna(lt.warna2, G.latar2);
  const L = -W * 1.5, Tt = -H * 1.5, LW = W * 4, LH = H * 4; // area lebar supaya zoom keluar tidak memperlihatkan tepi
  c.fillStyle = w1; c.fillRect(L, Tt, LW, LH);
  if (jenis === 'gradien' || jenis === 'lantai') {
    const g = c.createRadialGradient(CX, CY * (jenis === 'lantai' ? .8 : 1), 0, CX, CY, Math.hypot(W, H) * .65);
    g.addColorStop(0, jenis === 'lantai' ? campur(w1, '#ffffff', .5) : w1); g.addColorStop(1, w2); c.fillStyle = g; c.fillRect(L, Tt, LW, LH);
  }
  if (jenis === 'titik' || jenis === 'hud') { c.fillStyle = polaTitik(c, ux(lt.rapat || 36), lt.warnaTitik); c.fillRect(L, Tt, LW, LH); }
  if (jenis === 'garis') {
    const s = ux(lt.rapat || 90); c.strokeStyle = alfa(LATAR_TERANG ? '#000000' : '#ffffff', .06); c.lineWidth = ux(1);
    c.beginPath(); for (let x = L - (L % s); x < L + LW; x += s) { c.moveTo(x, Tt); c.lineTo(x, Tt + LH); } for (let y = Tt - (Tt % s); y < Tt + LH; y += s) { c.moveTo(L, y); c.lineTo(L + LW, y); } c.stroke();
  }
  if (jenis === 'kertas') { c.save(); c.globalAlpha = .05; c.globalCompositeOperation = LATAR_TERANG ? 'multiply' : 'screen'; c.fillStyle = c.createPattern(teksturButir(), 'repeat'); c.fillRect(L, Tt, LW, LH); c.restore(); }
}
/** lapis akhir di ruang layar: butir film tipis + vinyet tertahan + bingkai HUD (opsional) */
function gambarPermukaan(c, T) {
  if (HIJAU) return;
  const butir = K.butir ?? (G.pola === 'kertas' ? .05 : .025);
  if (butir > 0) {
    c.save(); c.globalAlpha = butir; c.globalCompositeOperation = 'overlay';
    const p = c.createPattern(teksturButir(), 'repeat'), f = BINGKAI % 8; p.setTransform(new DOMMatrix().translate(f * 37 % 256, f * 91 % 256).scale(U * 1.4));
    c.fillStyle = p; c.fillRect(0, 0, W, H); c.restore();
  }
  const vin = K.vinyet ?? (LATAR_TERANG ? .06 : .22);
  if (vin > 0) { const g = c.createRadialGradient(CX, CY, Math.min(W, H) * .35, CX, CY, Math.hypot(W, H) * .62); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${vin})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
}
