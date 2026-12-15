/* ------------------------------------------------------------- suara + waktu */
let MUSIK_FILE = null, MULAI_NARASI = 0.05, SUARA = null, KATA = [], BUFFER_SUARA = {}, BUFFER_MUSIK = null, BUFFER_NARASI = null, BUFFER_SFX = {}, A = [], DURASI = 1, SIAP = false;
function bacaSuara() {
  let s = null;
  try { s = JSON.parse(document.getElementById('data-suara').textContent || 'null'); } catch (e) { s = null; }
  return s ? Object.assign({}, K.suara || {}, s) : (K.suara || null); // musik/SFX tertanam + kata dari KONFIG.suara bergabung
}
/** satu ketukan (detik) dan awal kisi ketukan */
const KETUK = 60 / (K.bpm || 120), KETUK0 = K.mulaiKetukan || 0;
/** waktu film dari angka atau rujukan, ditambah '+0.4' / '-0.2':
    angka = detik relatif ke `dasar` (awal adegan bila di dalam adegan) · 'b12' / 'b12.5' = ketukan ke-12 dari awal (K.bpm) ·
    'bar3' = birama ke-3 (4 ketukan) · 'L03', 'L03.akhir', 'L03.w2' = baris/kata narasi · 'A2', 'A2.akhir' = adegan · 'akhir' = akhir film */
function w(v, dasar = 0) {
  if (v === undefined || v === null) return undefined;
  if (typeof v === 'number') return v + dasar;
  const s = String(v).replace(/\s+/g, '');
  const kb = s.match(/^(b|bar)(\d+(?:\.\d+)?)([+-][\d.]+)?$/);
  if (kb) return KETUK0 + parseFloat(kb[2]) * KETUK * (kb[1] === 'bar' ? 4 : 1) + (kb[3] ? parseFloat(kb[3]) : 0);
  if (/^akhir([+-][\d.]+)?$/.test(s)) return DURASI + (parseFloat(s.slice(5)) || 0);
  const m = s.match(/^([A-Za-z_][\w-]*?)(?:\.(akhir|w\d+))?([+-][\d.]+)?$/);
  if (!m) { const n = parseFloat(v); return isNaN(n) ? undefined : n + dasar; }
  const [, id, bag, geser] = m, g = geser ? parseFloat(geser) : 0;
  const b = SUARA && (SUARA.baris || []).find(x => x.id === id);
  if (b) {
    if (!bag) return b.mulai + g;
    if (bag === 'akhir') return b.mulai + b.durasi + g;
    const n = parseInt(bag.slice(1), 10), ks = KATA.filter(k => k[0] >= b.mulai - .05 && k[0] < b.mulai + b.durasi + .05);
    return (ks.length ? (ks[n - 1] || ks[ks.length - 1])[0] : b.mulai) + g;
  }
  const a = A.find(x => x.id === id);
  if (a) return (bag === 'akhir' ? a.akhir : a.mulai) + g;
  console.warn('rujukan waktu tidak dikenal:', v);
  return undefined;
}
const kataDari = teks => teks.replace(/\s+/g, ' ').trim().split(' ').filter(Boolean);
function bagiKata(teks, a, b) { // bagi waktu kata menurut panjang huruf + jeda tanda baca
  const ks = kataDari(teks), bobot = ks.map(k => k.replace(/[*]/g, '').length + 2 + (/[,.!?;:…]$/.test(k) ? 3 : 0)), tot = bobot.reduce((x, y) => x + y, 0) || 1;
  let t = a; return ks.map((k, i) => { const d = (b - a) * bobot[i] / tot; const r = [t, t + d * .92, k]; t += d; return r; });
}
async function siapkanSuara() {
  SUARA = bacaSuara();
  const ac = new OfflineAudioContext(2, 1, 48000);
  const dekode = async (src) => {
    if (!src) return null;
    if (src instanceof AudioBuffer) return src;
    try { const r = await fetch(src); if (!r.ok) throw 0; return await ac.decodeAudioData(await r.arrayBuffer()); }
    catch (e) { catatan.push('Suara tidak terbaca: ' + String(src).slice(0, 60) + ' (pakai "Muat suara" atau tanam base64)'); return null; }
  };
  // musik dari berkas: blok data-suara {"musik": {src, vol}} atau KONFIG.musik {src, vol}
  MUSIK_FILE = (SUARA && SUARA.musik) || (K.musik && !Array.isArray(K.musik) && K.musik.src ? K.musik : null) || (BUFFER_MUSIK ? MUSIK_FILE || { vol: .35 } : null);
  if (MUSIK_FILE && MUSIK_FILE.src && !BUFFER_MUSIK) BUFFER_MUSIK = await dekode(MUSIK_FILE.src);
  if (SUARA && SUARA.narasi && SUARA.narasi.src && !BUFFER_NARASI) BUFFER_NARASI = await dekode(SUARA.narasi.src);
  // SFX dari berkas (tawa, angin, pasar …): {"sfxBerkas": {"tawa": "data:audio/…"}} → sfx {jenis: 'berkas', berkas: 'tawa'}
  if (SUARA && SUARA.sfxBerkas) for (const [nama, src] of Object.entries(SUARA.sfxBerkas)) if (!BUFFER_SFX[nama]) BUFFER_SFX[nama] = await dekode(src);
  KATA = []; MULAI_NARASI = (SUARA && SUARA.narasi && SUARA.narasi.mulai !== undefined ? SUARA.narasi.mulai : SUARA && SUARA.mulai) ?? 0.05;
  // waktu kata asli dari TTS (ElevenLabs with-timestamps / Edge): relatif ke awal berkas narasi
  let kataNarasi = SUARA && SUARA.kata && SUARA.kata.length ? SUARA.kata.map(k => k.slice()) : null;
  // olah narasi sekali: (1) tempo dipercepat tanpa mengubah nada (WSOLA) bila TTS terlalu lambat, (2) narasi rapat:
  // hening awal/akhir dibuang, jeda > batas dipendekkan (rumus: mulai ≤ 0,1 dtk, jeda ≤ 0,5 dtk)
  if (BUFFER_NARASI && !BUFFER_NARASI._olah) {
    const laju = (SUARA && SUARA.laju) ?? K.lajuNarasi ?? 1; let b = BUFFER_NARASI, peta = t => t;
    if (Math.abs(laju - 1) > .01) b = percepatSuara(b, laju);
    if (SUARA.rapatkan !== false && K.rapatkan !== false) { const r = rapatkanNarasi(b, SUARA.rapatkan ?? K.rapatkan ?? 0.4); b = r.buf; peta = r.peta; }
    b._olah = true; b._laju = laju; b._peta = peta; BUFFER_NARASI = b;
  }
  if (kataNarasi && BUFFER_NARASI && BUFFER_NARASI._olah) { const lj = BUFFER_NARASI._laju || 1, pt = BUFFER_NARASI._peta; kataNarasi = kataNarasi.map(([a, b, s]) => [pt(a / lj), pt(b / lj), s]); }
  if (kataNarasi && SUARA.kataRelatif !== false) kataNarasi = kataNarasi.map(([a, b, s]) => [a + MULAI_NARASI, b + MULAI_NARASI, s]);
  // satu file narasi untuk semua baris: waktu baris dari waktu kata (bila jumlah kata cocok), selain itu potong di jeda hening
  if (BUFFER_NARASI && SUARA && SUARA.baris && SUARA.baris.length && SUARA.baris.every(b => !b.src)) {
    const jumlah = SUARA.baris.map(b => kataDari(b.teks || '').length), total = jumlah.reduce((x, y) => x + y, 0);
    if (kataNarasi && kataNarasi.length === total) {
      let i = 0; SUARA.baris.forEach((b, j) => { const ks = kataNarasi.slice(i, i + jumlah[j]); i += jumlah[j]; b.mulai = ks[0][0]; b.durasi = Math.max(0.2, ks[ks.length - 1][1] - ks[0][0]); b._potong = true; });
      // teks kata dari naskah (dengan *aksen*), waktu dari TTS
      const semua = SUARA.baris.flatMap(b => kataDari(b.teks || '')); kataNarasi.forEach((k, j) => (k[2] = semua[j]));
    } else {
      if (kataNarasi) catatan.push(`Jumlah kata TTS (${kataNarasi.length}) ≠ naskah (${total}); baris dipotong di jeda hening.`);
      const seg = potongNarasi(BUFFER_NARASI, SUARA.baris.map(b => sukuKata(b.teks || '')));
      SUARA.baris.forEach((b, i) => { b.mulai = MULAI_NARASI + seg[i][0]; b.durasi = Math.max(0.2, seg[i][1] - seg[i][0]); b._potong = true; });
      kataNarasi = null;
    }
  }
  if (SUARA && SUARA.baris) {
    let t = SUARA.mulai ?? 0.05;
    for (const b of SUARA.baris) {
      if (b._potong) { t = b.mulai + b.durasi; continue; }
      if (b.src && !BUFFER_SUARA[b.id]) BUFFER_SUARA[b.id] = await dekode(b.src);
      const buf = BUFFER_SUARA[b.id];
      if (b.mulai === undefined || b._otomatis) { b.mulai = t + (b === SUARA.baris[0] ? 0 : (b.jeda ?? 0.35)); b._otomatis = true; }
      if (buf) b.durasi = buf.duration; else if (b.durasi === undefined || b._durOto) { b.durasi = Math.max(0.6, kataDari(b.teks || '').length / 2.5 + 0.2); b._durOto = true; }
      t = b.mulai + b.durasi;
    }
    if (kataNarasi) KATA = kataNarasi;
    else if (SUARA.kata && SUARA.kata.length && !BUFFER_NARASI) KATA = SUARA.kata.map(k => k.slice());
    else for (const b of SUARA.baris) KATA.push(...bagiKata(b.teks || '', b.mulai, b.mulai + b.durasi));
  } else if (K.teks) {
    for (const s of K.teks) KATA.push(...bagiKata(s.teks, s.mulai, s.akhir));
  }
}
/* bagi satu rekaman narasi jadi N baris: cari semua jeda hening, lalu pilih N−1 jeda yang membuat panjang
   suara tiap baris paling sebanding dengan jumlah suku kata (vokal) teksnya (pemrograman dinamis, optimal global) */
function potongNarasi(buf, bobot) {
  const N = bobot.length, L = buf.getChannelData(0), R = buf.numberOfChannels > 1 ? buf.getChannelData(1) : L, fr = Math.round(buf.sampleRate * 0.01), n = Math.floor(L.length / fr), e = new Float32Array(n);
  let maks = 0; for (let i = 0; i < n; i++) { let s = 0; for (let j = i * fr; j < (i + 1) * fr; j++) { const v = (L[j] + R[j]) / 2; s += v * v; } e[i] = Math.sqrt(s / fr); if (e[i] > maks) maks = e[i]; }
  const ada = Array.from(e, v => v > maks * 0.06), a = ada.indexOf(true), z = ada.lastIndexOf(true);
  const W = bobot.reduce((p, q) => p + q, 0) || 1;
  const bagiRata = (x0, x1) => { let c = 0; return bobot.map(k => { const s0 = x0 + (x1 - x0) * c / W; c += k; return [s0, x0 + (x1 - x0) * c / W]; }); };
  if (a < 0) return bagiRata(0, buf.duration);
  if (N <= 1) return [[a * 0.01, (z + 1) * 0.01]];
  const jeda = []; for (let i = a; i <= z;) { if (!ada[i]) { let j = i; while (j <= z && !ada[j]) j++; if (j - i >= 10) jeda.push([i, j]); i = j; } else i++; }
  const M = jeda.length; if (M < N - 1) return bagiRata(a * 0.01, (z + 1) * 0.01);
  const pre = new Int32Array(n + 1); for (let i = 0; i < n; i++) pre[i + 1] = pre[i] + (ada[i] ? 1 : 0);
  const total = pre[z + 1] - pre[a], harap = bobot.map(b => total * b / W);
  const biaya = (k, x0, x1) => { const v = pre[x1] - pre[x0], h = harap[k]; return (v - h) * (v - h) / Math.max(h, 10); };
  const bonus = g => (jeda[g][1] - jeda[g][0]) * 0.3;
  let C = new Float64Array(M).fill(Infinity); const asal = [];
  for (let g = 0; g < M; g++) C[g] = biaya(0, a, jeda[g][0]) - bonus(g);
  for (let k = 1; k < N - 1; k++) {
    const D = new Float64Array(M).fill(Infinity), dari = new Int32Array(M).fill(-1);
    for (let g = k; g < M; g++) for (let h = k - 1; h < g; h++) { if (C[h] === Infinity) continue; const c = C[h] + biaya(k, jeda[h][1], jeda[g][0]) - bonus(g); if (c < D[g]) { D[g] = c; dari[g] = h; } }
    asal.push(dari); C = D;
  }
  let terbaik = -1, min = Infinity; for (let g = N - 2; g < M; g++) { if (C[g] === Infinity) continue; const c = C[g] + biaya(N - 1, jeda[g][1], z + 1); if (c < min) { min = c; terbaik = g; } }
  if (terbaik < 0) return bagiRata(a * 0.01, (z + 1) * 0.01);
  const pilih = [terbaik]; for (let k = N - 3; k >= 0; k--) pilih.unshift(asal[k][pilih[0]]);
  const out = []; let m = a; pilih.forEach(g => { out.push([m * 0.01, jeda[g][0] * 0.01]); m = jeda[g][1]; }); out.push([m * 0.01, (z + 1) * 0.01]);
  return out;
}
const sukuKata = teks => (String(teks).toLowerCase().match(/[aiueo]/g) || []).length || 1;
/* energi suara per 10 ms → larik "ada suara" (ambang 5% dari puncak RMS) */
function energiSuara(buf) {
  if (buf._energi) return buf._energi;
  const L = buf.getChannelData(0), R = buf.numberOfChannels > 1 ? buf.getChannelData(1) : L, fr = Math.round(buf.sampleRate * 0.01), n = Math.floor(L.length / fr), e = new Float32Array(n);
  let maks = 0; for (let i = 0; i < n; i++) { let s = 0; for (let j = i * fr; j < (i + 1) * fr; j++) { const v = (L[j] + R[j]) / 2; s += v * v; } e[i] = Math.sqrt(s / fr); if (e[i] > maks) maks = e[i]; }
  const ada = Array.from(e, v => v > Math.max(maks * 0.05, 0.002));
  return (buf._energi = { ada, fr, n });
}
/* rapatkan narasi: hening di awal tinggal 0,02 dtk, di akhir 0,08 dtk, jeda di tengah > maksJeda dipendekkan jadi maksJeda.
   Mengembalikan buffer baru + peta(t lama) → t baru (untuk menggeser waktu kata). Deterministik. */
function rapatkanNarasi(buf, maksJeda = 0.4) {
  const { ada, n } = energiSuara(buf), sr = buf.sampleRate, dt = 0.01, a = ada.indexOf(true), z = ada.lastIndexOf(true);
  if (a < 0) return { buf, peta: t => t };
  const simpan = []; // [mulaiLama, akhirLama] detik
  let m = Math.max(0, (a - 2) * dt);
  for (let i = a; i <= z;) {
    if (ada[i]) { i++; continue; }
    let j = i; while (j <= z && !ada[j]) j++;
    const lama = (j - i) * dt;
    if (maksJeda && lama > maksJeda) { simpan.push([m, i * dt + maksJeda / 2]); m = j * dt - maksJeda / 2; }
    i = j;
  }
  simpan.push([m, Math.min(buf.duration, (z + 1) * dt + 0.08)]);
  const total = simpan.reduce((s, [x, y]) => s + Math.round((y - x) * sr), 0);
  const out = new AudioBuffer({ length: Math.max(1, total), numberOfChannels: buf.numberOfChannels, sampleRate: sr }), ped = Math.round(sr * 0.004);
  for (let ch = 0; ch < buf.numberOfChannels; ch++) {
    const src = buf.getChannelData(ch), dst = out.getChannelData(ch); let p = 0;
    for (const [x, y] of simpan) {
      const s0 = Math.round(x * sr), len = Math.round((y - x) * sr);
      dst.set(src.subarray(s0, s0 + len), p);
      for (let k = 0; k < ped && k < len; k++) { const f = k / ped; dst[p + k] *= f; dst[p + len - 1 - k] *= f; }
      p += len;
    }
  }
  const awalBaru = []; let acc = 0; for (const [x, y] of simpan) { awalBaru.push(acc); acc += y - x; }
  const peta = t => { for (let i = 0; i < simpan.length; i++) { const [x, y] = simpan[i]; if (t < x) return awalBaru[i]; if (t <= y) return awalBaru[i] + (t - x); } return acc; };
  return { buf: out, peta };
}
/* percepat tempo narasi tanpa mengubah nada (WSOLA: bingkai 30 ms, tumpang-tindih 50%, cari sambungan paling mirip ±8 ms).
   Dipakai bila TTS bahasa Indonesia terlalu lambat untuk 55–65 dtk (KONFIG.lajuNarasi / rakit --laju-narasi; wajar 1,05–1,3). */
function percepatSuara(buf, laju) {
  const sr = buf.sampleRate, nc = buf.numberOfChannels, L = buf.length, N = Math.round(sr * .03) & ~1, Hs = N / 2, Ha = Math.round(Hs * laju), tol = Math.round(sr * .008), D = 4;
  const src = Array.from({ length: nc }, (_, i) => buf.getChannelData(i)), mono = new Float32Array(Math.ceil(L / D));
  for (let i = 0; i < mono.length; i++) { let s = 0; for (const x of src) s += x[i * D] || 0; mono[i] = s / nc; }
  const nFrame = Math.max(1, Math.floor((L - N - tol) / Ha)), outLen = nFrame * Hs + N, out = src.map(() => new Float32Array(outLen)), wsum = new Float32Array(outLen), win = new Float32Array(N);
  for (let i = 0; i < N; i++) win[i] = .5 - .5 * Math.cos(2 * Math.PI * i / (N - 1));
  const nD = Math.floor(N / D), tD = Math.ceil(tol / D); let prev = 0;
  for (let k = 0; k < nFrame; k++) {
    let pos = k * Ha;
    if (k > 0) {
      const nat = Math.floor((prev + Hs) / D), dasar = Math.floor(k * Ha / D); let best = -Infinity, bd = 0;
      for (let d = -tD; d <= tD; d++) { const cd = dasar + d; if (cd < 0 || cd + nD >= mono.length || nat + nD >= mono.length) continue; let s = 0; for (let i = 0; i < nD; i += 2) s += mono[nat + i] * mono[cd + i]; if (s > best) { best = s; bd = d; } }
      pos = Math.max(0, Math.min(L - N, k * Ha + bd * D));
    }
    const o = k * Hs;
    for (let c2 = 0; c2 < nc; c2++) { const s = src[c2], dst = out[c2]; for (let i = 0; i < N; i++) dst[o + i] += s[pos + i] * win[i]; }
    for (let i = 0; i < N; i++) wsum[o + i] += win[i];
    prev = pos;
  }
  const res = new AudioBuffer({ length: outLen, numberOfChannels: nc, sampleRate: sr });
  out.forEach((d, c2) => { for (let i = 0; i < d.length; i++) d[i] = wsum[i] > 1e-3 ? d[i] / wsum[i] : 0; res.copyToChannel(d, c2); });
  return res;
}
/* segmen suara narasi di waktu film [[mulai, akhir], …] — dasar cek mulai/jeda/ekor (diukur dari audio, bukan dari jumlah kata) */
function aktivitasSuara() {
  const seg = [];
  const dari = (buf, t0) => { const { ada } = energiSuara(buf); let i = 0; while (i < ada.length) { if (!ada[i]) { i++; continue; } let j = i; while (j < ada.length && ada[j]) j++; seg.push([t0 + i * 0.01, t0 + j * 0.01]); i = j; } };
  if (BUFFER_NARASI) dari(BUFFER_NARASI, MULAI_NARASI);
  if (SUARA && SUARA.baris) for (const b of SUARA.baris) if (BUFFER_SUARA[b.id]) dari(BUFFER_SUARA[b.id], b.mulai);
  seg.sort((x, y) => x[0] - y[0]);
  const gabung = []; for (const s of seg) { const z = gabung[gabung.length - 1]; if (z && s[0] <= z[1] + 0.001) z[1] = Math.max(z[1], s[1]); else gabung.push(s.slice()); }
  return gabung;
}
