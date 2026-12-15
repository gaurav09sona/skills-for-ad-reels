
/* ------------------------------------------------------------- cek kualitas, lembar kontak, thumbnail */
/* SALAH (wajib beres): teks terpotong tepi atau masuk area keterangan aplikasi (9:16 bawah 24%) > 0,4 dtk, tahan mati
   > 1 dtk (bingkai tak berubah, kecuali poster akhir), angka/grafik tanpa KONFIG.sumber, loop tidak menyambung,
   LUFS di luar −14 ±1, klip/gambar hilang, galat mesin, durasi di luar target.
   SARAN: pop satu bingkai, teks kecil/kontras rendah/bertumpuk, waktu baca kurang, celah tanpa kejadian > 2,2 dtk,
   kamera berbalik arah, kolom tombol kanan, narasi terlambat, partikel tanpa alasan. */
function ambilKecil(o, w0, h0) { o.drawImage(KANVAS, 0, 0, w0, h0); return o.getImageData(0, 0, w0, h0).data; }
function bedaBingkai(a, b) { let s = 0; for (let i = 0; i < a.length; i += 4) s += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]); return s / (a.length / 4 * 3); }
/** jumlah piksel yang berubah nyata (> 6/255) — dasar deteksi tahan mati */
function pikselBerubah(a, b) { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 18) n++; return n; }
function semuaElemen() { const out = []; const jalan = (el, a) => { out.push([el, a]); (el.isi || []).forEach(x => jalan(x, a)); }; A.forEach(a => (a.lapis || []).forEach(el => jalan(el, a))); (K.lapis || []).forEach(el => jalan(el, null)); return out; }
async function hasilCek(langkah) {
  try { await cekAudio(); } catch (e) { CEK_AUDIO = null; console.warn('cek audio gagal', e); }
  const salah = [], saran = [], skalaLama = SK; aturSkala(.25); REG.aktif = true;
  const catat = (arr, pesan) => { if (!arr.includes(pesan)) arr.push(pesan); };
  const jejak = new Map(), catatW = (arr, t, pesan) => { const k = (arr === salah ? 'S' : 'R') + pesan; if (!jejak.has(k)) jejak.set(k, { arr, pesan, t: [] }); jejak.get(k).t.push(t); };
  const dt = langkah || Math.max(1 / 15, Math.min(1 / 6, DURASI / 400)), kc = document.createElement('canvas'), kw = POTRET ? 180 : 320, kh = POTRET ? 320 : 180; kc.width = kw; kc.height = kh; const ko = kc.getContext('2d', { willReadFrequently: true });
  const beda = []; let lalu = null, lalu2 = null, awal = null;
  const potongT = new Set(A.slice(1).map(a => Math.round(a.mulai / dt)));
  for (let t = 0; t <= DURASI + 1e-6; t += dt) {
    await siapkanBingkai(t); seek(t);
    const d = ambilKecil(ko, kw, kh); if (!awal) awal = d.slice();
    if (lalu) beda.push([t, bedaBingkai(d, lalu), pikselBerubah(d, lalu), lalu2 ? bedaBingkai(d, lalu2) : 99]);
    lalu2 = lalu; lalu = d.slice();
    const tampak = REG.teks.filter(x => x.alfa > .55);
    for (const x of tampak) {
      const luas = Math.max(1, (x.x1 - x.x0) * (x.y1 - x.y0)), dalam = Math.max(0, Math.min(x.x1, W) - Math.max(x.x0, 0)) * Math.max(0, Math.min(x.y1, H) - Math.max(x.y0, 0)) / luas;
      if (dalam < .96 && dalam > 0) catatW(salah, t, `teks terpotong tepi layar: "${x.s}"`);
      else if (x.zona && x.y1 > ZONA.bawah + 2 && x.uk > 20) catatW(salah, t, POTRET ? `teks masuk area keterangan aplikasi (bawah 24%): "${x.s}"` : `teks masuk area kontrol pemutar video (bawah ${Math.round((1 - ZONA.bawah / H) * 100)}%): "${x.s}"`);
      else if (x.zona && POTRET && x.x1 > ZONA.kanan && x.y1 > H * .45) catatW(saran, t, `teks menyentuh kolom tombol kanan aplikasi: "${x.s}"`);
      if (x.uk < 24 && x.uk > 1) catatW(saran, t, `teks kecil (${Math.round(x.uk)} px): "${x.s}"`);
      if (x.warna && x.latar && kontras(x.warna, x.latar) < 3) catatW(saran, t, `kontras teks rendah (${kontras(x.warna, x.latar).toFixed(1)}:1): "${x.s}"`);
    }
    const dlmPindah = A.some((a, k) => k > 0 && a.masuk !== 'potong' && t >= a.mulai - lamaPindah(a)[0] - .02 && t < a.mulai + lamaPindah(a)[1] + .02);
    if (!dlmPindah) for (let i = 0; i < tampak.length; i++) for (let j = i + 1; j < tampak.length; j++) { const p = tampak[i], q = tampak[j], ox = Math.min(p.x1, q.x1) - Math.max(p.x0, q.x0), oy = Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0); if (ox > 8 && oy > 8 && ox * oy > .25 * Math.min((p.x1 - p.x0) * (p.y1 - p.y0), (q.x1 - q.x0) * (q.y1 - q.y0))) catatW(saran, t, `teks bertumpuk: "${p.s}" × "${q.s}"`); }
  }
  REG.aktif = false;
  // ringkas jejak: SALAH zona/potong hanya bila bertahan > 0,4 dtk (masuk/keluar sesaat dimaafkan)
  jejak.forEach(({ arr, pesan, t: ts }) => {
    const r = []; ts.forEach(t => { const z = r[r.length - 1]; if (z && t - z[1] <= dt * 1.6) z[1] = t; else r.push([t, t]); });
    const lama = arr === salah ? r.filter(([a, b]) => b - a + dt > .4) : r; if (!lama.length) return;
    arr.push(lama.map(([a, b]) => (a === b ? a.toFixed(2) : a.toFixed(2) + '–' + b.toFixed(2))).slice(0, 4).join(', ') + (lama.length > 4 ? ' …' : '') + ' dtk: ' + pesan);
  });
  // tahan mati: bingkai tak berubah nyata (< 4 piksel di 320 px) > 1,2 dtk = SALAH, 0,7–1,2 dtk = saran; poster akhir dimaafkan
  const posterMulai = DURASI - (K.posterAkhir ?? 1.5), diam = [];
  let diamMulai = null;
  const tutupDiam = t => { if (diamMulai !== null && t - diamMulai > .7 && diamMulai < posterMulai) diam.push([diamMulai, Math.min(t, DURASI)]); diamMulai = null; };
  beda.forEach(([t, , n]) => { if (n < 4) { if (diamMulai === null) diamMulai = t - dt; } else tutupDiam(t); });
  tutupDiam(DURASI);
  diam.forEach(([a, b]) => catat(b - a > 1.2 ? salah : saran, `${a.toFixed(2)}–${b.toFixed(2)} dtk tahan mati (${(b - a).toFixed(1)} dtk tanpa gerak): beri gerak kamera/elemen atau potong lebih awal`));
  // pop satu bingkai: berubah besar lalu kembali (bingkai sebelum ≈ sesudah)
  for (let i = 1; i < beda.length; i++) { const [t, d] = beda[i - 1], [, d2, , d02] = beda[i]; if (d > 5 && d2 > 5 && d02 < .35 * Math.min(d, d2)) catat(saran, `${t.toFixed(2)} dtk: pop satu bingkai — elemen muncul lalu hilang sekejap`); }
  const persenDiam = beda.filter(([, , n]) => n < 4).length / Math.max(1, beda.length);
  // kejadian: celah > 2,2 dtk tanpa elemen baru/perubahan/potong
  // kejadian: elemen muncul (termasuk tunda masuk), perubahan `ubah`, titik jalur kursor, pesan chat, adegan, bunyi
  const kej = []; semuaElemen().forEach(([el]) => { kej.push(el._dari + ((typeof el.masuk === 'object' && el.masuk.tunda) || 0)); (el.ubah || []).forEach(u => kej.push(el._dari + u._t));
    (el.jalur || []).forEach(j => kej.push(el._dari + (typeof j[0] === 'number' ? j[0] : (w(j[0]) ?? 0) - el._dari))); (el.pesan || []).forEach(m => kej.push(el._dari + (typeof m.t === 'number' ? m.t : 0))); }); A.forEach(a => kej.push(a.mulai)); REG.peristiwa.forEach(e => kej.push(e.t));
  kej.sort((p, q) => p - q); for (let i = 1; i < kej.length; i++) if (kej[i] - kej[i - 1] > 2.2 && kej[i - 1] < DURASI - 1.5) catat(saran, `${kej[i - 1].toFixed(1)}–${kej[i].toFixed(1)} dtk tanpa kejadian baru (> 2,2 dtk): tambah satu beat`);
  // waktu baca teks: kata/3 + 0,5 dtk
  semuaElemen().forEach(([el]) => { if (el.jenis !== 'teks') return; const n = teksPolos(el.teks).split(/\s+/).filter(Boolean).length, tampil = el._sampai - el._dari; if (n >= 3 && tampil < n / 3 + .5) catat(saran, `teks "${teksPolos(el.teks).slice(0, 30)}" tampil ${tampil.toFixed(1)} dtk (< ${(n / 3 + .5).toFixed(1)} dtk untuk ${n} kata)`); });
  // data wajib bersumber
  const data = semuaElemen().filter(([el]) => ['angka', 'batang', 'grafik', 'donat'].includes(el.jenis));
  if (data.length && !K.sumber && K.dataContoh !== true) catat(salah, `ada ${data.length} elemen angka/grafik tanpa KONFIG.sumber (angka wajib dari sumber atau dari pengguna; nilai ilustrasi → KONFIG.dataContoh: true)`);
  if (semuaElemen().some(([el]) => el.jenis === 'partikel' && !el.alasan)) catat(saran, 'partikel tanpa `alasan` (partikel hanya bila bermotivasi: membentuk teks/logo, data, sebab bunyi)');
  // kamera berbalik arah dalam satu adegan
  A.forEach(a => { if (!Array.isArray(a.kamera) || a.kamera.length < 3) return; const z = a.kamera.map(k => k[1] ?? 1); for (let i = 2; i < z.length; i++) if ((z[i] - z[i - 1]) * (z[i - 1] - z[i - 2]) < 0) { catat(saran, `adegan ${a.id}: zoom kamera berbalik arah (masuk lalu keluar) — satu gerak per adegan`); break; } });
  // loop
  if (K.loop) { await siapkanBingkai(Math.max(0, DURASI - 1 / FPS)); seek(Math.max(0, DURASI - 1 / FPS)); const z = ambilKecil(ko, kw, kh), d = bedaBingkai(z, awal); if (d > 2) catat(salah, `loop tidak menyambung: bingkai akhir berbeda ${d.toFixed(1)} dari bingkai pertama`); }
  // narasi
  const akt = aktivitasSuara(), r = { durasi: +DURASI.toFixed(2), adegan: A.length, elemen: semuaElemen().length, bunyi: semuaSfx().length, persenDiam: Math.round(persenDiam * 100) };
  if (akt.length) { const mulai = akt[0][0]; r.narasiMulai = +mulai.toFixed(2); r.kataPerMenit = Math.round(KATA.length / Math.max(.1, (akt[akt.length - 1][1] - mulai) / 60)); if (mulai > .6) catat(saran, `narasi baru mulai di ${mulai.toFixed(2)} dtk (hook sebaiknya ≤ 0,5 dtk)`); }
  if (K.durasiTarget) { const [d0, d1] = K.durasiTarget; if (DURASI < d0 - .01 || DURASI > d1 + .01) catat(salah, `durasi ${DURASI.toFixed(2)} dtk di luar ${d0}–${d1} dtk`); }
  if (CEK_AUDIO && isFinite(CEK_AUDIO.lufs)) { const target = K.lufs ?? -14; if (Math.abs(CEK_AUDIO.lufs - target) > 1) catat(salah, `kekerasan suara ${CEK_AUDIO.lufs} LUFS (target ${target} ±1)`); if (CEK_AUDIO.puncakDb > -.5) catat(saran, `puncak audio ${CEK_AUDIO.puncakDb} dBFS (sebaiknya ≤ −1)`); }
  else if (!CEK_AUDIO || !isFinite(CEK_AUDIO.lufs)) catat(saran, 'video tanpa audio (musik + bunyi di tiap kejadian dianjurkan)');
  if (!semuaSfx().length) catat(saran, 'belum ada bunyi kejadian (SFX)');
  semuaElemen().forEach(([el]) => { if (el.jenis === 'klip' && !KLIP[el.sumber]) catat(salah, `klip "${el.sumber}" tidak ada (rakit --klip ${el.sumber}=<video>)`); if ((el.jenis === 'foto' || el.jenis === 'logo') && !GAMBAR[el.sumber]) catat(salah, `gambar "${el.sumber}" tidak ada (rakit --gambar ${el.sumber}=<berkas>)`); });
  catatan.forEach(cn => catat(salah, cn));
  aturSkala(skalaLama); await siapkanBingkai(WAKTU); seek(WAKTU);
  return { beres: !salah.length, salah, saran, durasi: DURASI, ringkas: r, audio: CEK_AUDIO, adegan: A.map(a => [a.id, +a.mulai.toFixed(2), +a.akhir.toFixed(2), a.masuk]) };
}
async function lembarKontak(n = 12, waktu) {
  const ts = waktu || Array.from({ length: n }, (_, i) => DURASI * (i + .5) / n), kol = POTRET ? 6 : 4, tw = POTRET ? 270 : 384, th = Math.round(tw * H / W), baris = Math.ceil(ts.length / kol);
  const out = document.createElement('canvas'); out.width = kol * tw; out.height = baris * (th + 34); const o = out.getContext('2d'); o.fillStyle = '#111'; o.fillRect(0, 0, out.width, out.height);
  const skalaLama = SK; aturSkala(.5);
  for (let i = 0; i < ts.length; i++) { const t = ts[i]; await siapkanBingkai(t); seek(t); const x = (i % kol) * tw, y = Math.floor(i / kol) * (th + 34); o.drawImage(KANVAS, x, y + 34, tw, th); o.fillStyle = '#ddd'; o.font = '600 18px sans-serif'; o.fillText(`${t.toFixed(2)}s · ${A[adeganDi(t)].id}`, x + 8, y + 24); }
  aturSkala(skalaLama); seek(WAKTU); return out.toDataURL('image/jpeg', .88);
}
async function thumbnail() {
  const th = K.thumbnail || {}, t = w(th.t) ?? DURASI * .35, skalaLama = SK; aturSkala(1);
  await siapkanBingkai(t); seek(t);
  let url;
  if (POTRET || W === H) url = KANVAS.toDataURL('image/png');
  else { const o = document.createElement('canvas'); o.width = 1280; o.height = 720; o.getContext('2d').drawImage(KANVAS, 0, 0, 1280, 720); url = o.toDataURL('image/png'); }
  aturSkala(skalaLama); seek(WAKTU); return url;
}
