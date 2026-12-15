
/* ============================================================= ELEMEN (dasar semua lapis) */
/* Setiap elemen: { jenis, id?, dari, sampai, x, y, jangkar, lebar, tinggi, skala, putar, alfa, masuk, keluar, ubah, kf, isi, z }
   - x, y: pecahan bingkai/induk (0–1) atau px desain (> 2). Di dalam wadah (kartu, jendela, hp, kelompok) relatif ke kotak wadah.
   - dari/sampai: angka = detik relatif ke awal adegan (elemen dunia KONFIG.lapis: detik film); teks = rujukan ('b8', 'L03.w2', 'A2').
   - ubah: [[t, {x, lebar, radius, warna, teks, …}, 'pegas'], …] — perubahan berpegas (jumlah satu pegas per perubahan),
     inilah cara "tombol jadi halaman", "satu bentuk melewati banyak keadaan", "kartu terbang ke slotnya".
   - kf: { x: [[t, nilai, ease], …] } keyframe biasa (t lokal). */
const JENIS = {};
const REG = { aktif: false, teks: [], pos: {}, peristiwa: [] };
const posisi = (v, ukuran) => (v === undefined ? undefined : Math.abs(v) <= 2 ? v * ukuran : v * U);
const NAMA_MASUK = { teks: 'naik', judul: 'naik' };
function jenisMasuk(el, cad) { const m = el.masuk; return m === undefined ? cad : typeof m === 'string' ? m : (m && m.jenis) || cad; }
function jenisKeluar(el) { const k = el.keluar; return k === undefined ? null : typeof k === 'string' ? k : (k && k.jenis) || null; }
/** nilai properti pada waktu lokal lt: dasar → ubah (pegas bertumpuk) → kf */
/** nilai awal properti yang tidak ditulis tapi diubah lewat `ubah` (lebar bawaan jenis, skala 1, miring {x:0,y:0}, …) */
function dasarNilai(el, nama, contoh) {
  const J = JENIS[el.jenis] || {};
  if (nama === 'lebar' && J.lebar) return J.lebar(el);
  if (nama === 'tinggi' && J.tinggi) return J.tinggi(el, el.lebar && Math.abs(el.lebar) > 2 ? el.lebar : J.lebar ? J.lebar(el) : 0);
  if (nama === 'radius') return el.jenis === 'pil' || el.jenis === 'tombol' ? 999 : el.jenis === 'kartu' ? 28 : 0;
  const tetap = { skala: 1, alfa: 1, putar: 0, x: .5, y: .5, blurLensa: 0 };
  if (nama in tetap) return tetap[nama];
  if (contoh && typeof contoh === 'object' && !Array.isArray(contoh)) return Object.fromEntries(Object.keys(contoh).map(k => [k, 0]));
  return undefined;
}
function nilai(el, nama, lt, cad) {
  let v = el[nama] !== undefined ? el[nama] : cad;
  if (v === undefined && el.ubah) { const u0 = el.ubah.find(u => nama in u[1]); if (u0) v = dasarNilai(el, nama, u0[1][nama]); }
  if (el.ubah) {
    let sasaran = v;
    for (const u of el.ubah) {
      const t = u._t, b = u[1]; if (!(nama in b) || lt < t) continue;
      const k = pegas(lt - t, u[2] || el.pegas || 'sedang');
      if (typeof b[nama] === 'number' && typeof sasaran === 'number' && typeof v === 'number') { v += (b[nama] - sasaran) * k; sasaran = b[nama]; }
      else { v = campurNilai(v, b[nama], typeof b[nama] === 'string' && b[nama][0] !== '#' ? (k > .5 ? 1 : 0) : jepit(k)); sasaran = b[nama]; }
    }
  }
  if (el.kf && el.kf[nama]) { const r = kunci(lt, el.kf[nama]); if (r !== undefined) v = r; }
  return v;
}
/** semua properti umum sekaligus */
function sifat(el, lt, induk) {
  const P = {}, ks = new Set(['x', 'y', 'lebar', 'tinggi', 'skala', 'putar', 'alfa', 'radius', 'warna', 'teks', 'ukuran', 'nilai', 'miring', 'blurLensa']);
  if (el.ubah) el.ubah.forEach(u => Object.keys(u[1]).forEach(q => ks.add(q)));
  if (el.kf) Object.keys(el.kf).forEach(q => ks.add(q));
  for (const q of Object.keys(el)) if (!(q in P)) P[q] = el[q];
  for (const q of ks) P[q] = nilai(el, q, lt, el[q]);
  P._lebarInduk = induk ? induk.w * (P.lebar && Math.abs(P.lebar) <= 2 ? P.lebar : .9) : undefined;
  return P;
}
/** efek masuk/keluar umum (selain teks yang punya mode per kata) */
function efekGerak(el, lt, sisa) {
  const o = { a: 1, dx: 0, dy: 0, s: 1, klip: null, p: 1 };
  const m = jenisMasuk(el, JENIS[el.jenis] && JENIS[el.jenis].masuk || 'pegas'), mo = typeof el.masuk === 'object' ? el.masuk : {};
  const tunda = mo.tunda || 0, lama = mo.lama || (m === 'pegas' ? lamaPegas('sedang') : .6), x = lt - tunda;
  if (m !== 'tidak' && JENIS[el.jenis] && !JENIS[el.jenis].masukSendiri) {
    if (x < 0) { o.a = 0; return o; }
    const pe = jepit(x / lama), ex = 1 - Math.exp(-x / .2); // τ ≈ 0,2 dtk: shot masuk sudah bergerak
    o.p = m === 'pegas' || m === 'pop' ? pegas(x, m === 'pop' ? 'lentur' : (mo.pegas || 'sedang')) : Math.min(1, ex / .993);
    if (m === 'pegas') { o.s = .9 + .1 * o.p; o.a = jepit(x / .14); }
    else if (m === 'pop') { o.s = o.p; o.a = jepit(x / .08); }
    else if (m === 'pudar') o.a = E.outCubic(pe);
    else if (m === 'naik' || m === 'turun') { o.dy = (1 - o.p) * ux(mo.jarak || 70) * (m === 'naik' ? 1 : -1); o.a = jepit(x / .12); }
    else if (m.startsWith('geser')) { const arah = m.split('-')[1] || 'kiri', d = ux(mo.jarak || 160) * (1 - o.p); o.dx = arah === 'kiri' ? d : arah === 'kanan' ? -d : 0; o.dy = arah === 'atas' ? d : arah === 'bawah' ? -d : 0; o.a = jepit(x / .12); }
    else if (m === 'buka' || m === 'tumbuh' || m === 'tulis') { o.klip = m; o.p = E.outExpo(pe); }
    else if (m === 'fokus') { o.a = E.outCubic(pe); o.blur = (1 - E.outCubic(pe)) * 16; }
  }
  const k = jenisKeluar(el), ko = typeof el.keluar === 'object' ? el.keluar : {}, lk = ko.lama || .32;
  if (k && sisa < lk) {
    const q = E.inExpo(1 - sisa / lk);
    if (k === 'pudar') o.a *= 1 - q;
    else if (k === 'kecil') { o.s *= 1 - q * .15; o.a *= 1 - q; }
    else if (k === 'turun' || k === 'naik') { o.dy += q * ux(ko.jarak || 80) * (k === 'turun' ? 1 : -1); o.a *= 1 - E.inCubic(1 - sisa / lk); }
    else if (k.startsWith('geser')) { const arah = k.split('-')[1] || 'kiri', d = ux(ko.jarak || 200) * q; o.dx += arah === 'kiri' ? -d : arah === 'kanan' ? d : 0; o.dy += arah === 'atas' ? -d : arah === 'bawah' ? d : 0; o.a *= 1 - q * .6; }
    else if (k === 'tutup') o.klip = 'tutup', o.p = 1 - q;
  }
  return o;
}
/** siapkan elemen (waktu absolut, anak) sekali saat menyusun adegan */
function siapkanElemen(el, mulaiAdegan, akhirAdegan, induk) {
  el._dari = w(el.dari ?? 0, mulaiAdegan) ?? mulaiAdegan;
  el._sampai = el.sampai === undefined ? (induk ? induk._sampai : akhirAdegan) : (w(el.sampai, mulaiAdegan) ?? akhirAdegan);
  // angka di dalam elemen (ubah, kf, tekan, klik, …) = detik sejak elemen muncul; teks = rujukan waktu film
  if (el.ubah) el.ubah.forEach(u => (u._t = typeof u[0] === 'number' ? u[0] : (w(u[0]) ?? el._dari) - el._dari));
  if (el.kf) { el._kfAsli = el._kfAsli || el.kf; el.kf = {}; for (const q in el._kfAsli) el.kf[q] = el._kfAsli[q].map(k => [typeof k[0] === 'number' ? k[0] : (w(k[0]) ?? 0) - el._dari, k[1], k[2]]); }
  delete el._susun; delete el._waktuKata; delete el._ketik;
  const J = JENIS[el.jenis]; if (!J) { catatan.push(`jenis elemen tidak dikenal: "${el.jenis}"`); el._rusak = true; }
  if (J && J.siapkan) J.siapkan(el);
  (el.isi || []).forEach(a => siapkanElemen(a, el._dari, el._sampai, el));
  if (J && J.peristiwa) J.peristiwa(el);
}
/** gambar satu elemen dalam kotak induk {x, y, w, h} (px layar, sistem koordinat c saat ini) */
function gambarElemen(c, el, T, induk) {
  if (el._rusak || T < el._dari || T >= el._sampai) return;
  const lt = T - el._dari, sisa = el._sampai - T, J = JENIS[el.jenis];
  const P = sifat(el, lt, induk), g = efekGerak(el, lt, sisa);
  const alfaEl = jepit(P.alfa ?? 1); // pegas bisa sedikit lewat ke bawah 0: nilai negatif diabaikan kanvas (tampil penuh), jadi dijepit
  if (g.a <= .001 || alfaEl <= .001) return;
  const bw = induk.w, bh = induk.h;
  const w0 = P.lebar !== undefined ? posisi(P.lebar, bw) : J.lebar ? ux(J.lebar(P)) : 0;
  const h0 = P.tinggi !== undefined ? posisi(P.tinggi, bh) : J.tinggi ? ux(J.tinggi(P, w0 / U)) : 0;
  P._w = w0; P._h = h0; P._bw = bw; P._bh = bh;
  let x = induk.x + (P.x !== undefined ? posisi(P.x, bw) : bw / 2), y = induk.y + (P.y !== undefined ? posisi(P.y, bh) : bh / 2);
  const jg = P.jangkar || 'tengah';
  if (!J.tanpaJangkar) { if (jg.includes('kiri')) x += w0 / 2; if (jg.includes('kanan')) x -= w0 / 2; if (jg.includes('atas')) y += h0 / 2; if (jg.includes('bawah')) y -= h0 / 2; }
  c.save();
  c.translate(x + g.dx, y + g.dy);
  if (P.putar) c.rotate(P.putar * Math.PI / 180);
  const s = (P.skala ?? 1) * g.s; if (s !== 1) c.scale(s, s);
  c.globalAlpha *= alfaEl * jepit(g.a);
  if (g.blur > .3 || P.blurLensa > .3) c.filter = `blur(${(g.blur || 0) + (P.blurLensa || 0)}px)`;
  if (g.klip === 'buka') { c.beginPath(); c.rect(-w0 / 2 - 2, -h0 / 2 - 2, (w0 + 4) * g.p, h0 + 4); c.clip(); }
  if (g.klip === 'tutup') { c.beginPath(); c.rect(-w0 / 2 - 2, -h0 / 2 - 2, (w0 + 4) * g.p, h0 + 4); c.clip(); }
  P._g = g;
  if (el.id) { const m = c.getTransform(), p = m.transformPoint(new DOMPoint(0, 0)); REG.pos[el.id] = { x: p.x / SK, y: p.y / SK, w: w0 * Math.hypot(m.a, m.b) / SK, h: h0 * Math.hypot(m.c, m.d) / SK, sk: Math.hypot(m.a, m.b) / SK }; }
  // cekTeks: false = isi UI besar (halaman web, dasbor) yang bukan teks layar: teksnya tidak ikut cek terpotong/zona/ukuran
  const cekLama = REG.aktif; if (el.cekTeks === false) REG.aktif = false;
  if (P.miring && (P.miring.x || P.miring.y) && J.wadah) gambarMiring(c, el, P, lt, sisa, T);
  else { J.gambar(c, el, P, lt, sisa, T); if (el.isi && !J.isiSendiri) gambarIsi(c, el, P, T); }
  REG.aktif = cekLama;
  c.restore();
}
/** anak digambar dengan titik asal di pojok kiri-atas kotak elemen; kursor selalu terakhir */
function gambarIsi(c, el, P, T, kotak) {
  const k = kotak || { x: -P._w / 2, y: -P._h / 2, w: P._w, h: P._h };
  const latar = el.jenis === 'kartu' || el.jenis === 'jendela' ? warna(P.warna, 'kartu') : el.jenis === 'bentuk' && P.warna ? warna(P.warna) : el._latarDi;
  const anak = el.isi.slice().sort((a, b) => (a.jenis === 'kursor') - (b.jenis === 'kursor') || (a.z || 0) - (b.z || 0));
  for (const a of anak) { a._latarDi = latar; gambarElemen(c, a, T, k); }
}

/* ------------------------------------------------------------- bantuan menggambar */
function kotakBulat(c, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2)); c.beginPath();
  if (c.roundRect) { c.roundRect(x, y, w, h, r); return; }
  c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
}
/** bayangan lembut berlapis (0 = tanpa, 1 = tipis, 2 = sedang, 3 = melayang) — digambar di bawah bentuk */
function bayangan(c, tingkat, fnBentuk) {
  if (!tingkat) return;
  const gelap = LATAR_TERANG ? 1 : 2.2, lapis = [[2, 6, .05], [10, 30, .07], [24, 70, .08]].slice(0, tingkat + (tingkat >= 2 ? 0 : 0));
  // bentuk penghasil bayangan digambar jauh di luar layar (geser 1e4 px), hanya bayangannya yang dikembalikan ke tempatnya:
  // kalau bentuk hitamnya ikut terlihat, kartu yang sedang transparan (muncul/memudar) tampak abu-abu
  const m = c.getTransform(), inv = m.inverse(), OFF = 1e4, dx = inv.a * -OFF, dy = inv.b * -OFF;
  for (const [oy, b, a] of lapis) { c.save(); c.translate(dx, dy); c.shadowColor = `rgba(0,0,0,${Math.min(.5, a * gelap)})`; c.shadowBlur = b * U * SK; c.shadowOffsetX = OFF; c.shadowOffsetY = oy * U * SK; c.fillStyle = 'rgba(0,0,0,1)'; c.globalCompositeOperation = 'source-over'; fnBentuk(); c.fill(); c.restore(); }
}
function teksSatu(c, s, x, y, { uk = 28, berat = 500, huruf = 'ui', warna: wt, rata = 'left', dasar = 'middle', tracking } = {}) {
  const f = huruf === 'mono' ? { mono: true, berat } : huruf === 'serif' ? { serif: true } : { keluarga: keluarga(huruf), berat };
  const css = hurufCSS(f, ux(uk)); c.font = css; c.letterSpacing = ((tracking ?? (huruf === 'mono' ? .02 : uk > 50 ? G.tracking : -.01)) * ux(uk)) + 'px';
  c.textAlign = rata; c.textBaseline = dasar; c.fillStyle = warna(wt, 'teks'); c.fillText(s, x, y);
  return ukurPotong(c, s, css, (tracking ?? (huruf === 'mono' ? .02 : uk > 50 ? G.tracking : -.01)) * ux(uk));
}
/** jadwalkan bunyi dari peristiwa elemen (dipakai audio): {t (detik film), jenis, vol, lama} */
function peristiwa(t, jenis, vol = 1, lain = {}) { if (t !== undefined && isFinite(t)) REG.peristiwa.push(Object.assign({ t, jenis, vol, otomatis: true }, lain)); }

/* ------------------------------------------------------------- wadah dasar */
JENIS.kelompok = { wadah: true, masuk: 'tidak', gambar() {} };
JENIS.teks = {
  masukSendiri: true, masuk: 'naik', tanpaJangkar: true,
  lebar: P => 0, tinggi: P => 0,
  gambar(c, el, P, lt, sisa) { gambarTeks(c, el, P, lt, sisa); },
  peristiwa(el) { const m = jenisMasuk(el, 'naik'); if (m === 'ketik') { const n = teksPolos(el.teks).length, cps = (el.masuk && el.masuk.cps) || el.cps || 18; peristiwa(el._dari + ((el.masuk && el.masuk.tunda) || 0), 'ketik', .55, { lama: n / cps }); } }
};
