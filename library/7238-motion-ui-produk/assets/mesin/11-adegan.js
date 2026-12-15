
/* ============================================================= ADEGAN, KAMERA, PERPINDAHAN, CAPTION, seek(t) */
/* KONFIG.adegan: [{ id, mulai, lama | akhir, latar, kamera, masuk, opsiMasuk, lapis: [...] }]
   KONFIG.lapis: elemen dunia (waktu film) yang hidup lintas adegan, digambar di atas adegan — tempat "tombol jadi halaman".
   Kamera: satu gerak ber-easing per adegan; keyframe [[t, zoom, x, y]] dengan zoom diinterpolasi di ruang log.
   Perpindahan (masuk adegan berikut): potong · kilat · larut (potong di puncak blur) · banjir (lingkaran aksen dari satu
   titik sampai sudut terjauh ±0,35 dtk lalu menyusut ke titik lain) · sapu · dorong · zoom (menembus) · iris · whip. */
const ELEMEN_ID = {};
const LAMA_PINDAH = { potong: [0, 0], kilat: [0, .14], larut: [.16, .22], banjir: [.36, .4], sapu: [.28, .3], dorong: [0, .6], zoom: [.3, .42], iris: [0, .55], whip: [.14, .22] };
function lamaPindah(a) { const d = LAMA_PINDAH[a.masuk] || [0, 0], o = a.opsiMasuk || {}; return o.lama ? [d[0] ? o.lama * d[0] / (d[0] + d[1]) : 0, o.lama * d[1] / (d[0] + d[1])] : d; }
function susunAdegan() {
  A.length = 0; REG.peristiwa.length = 0; SEMUA_KLIP.length = 0; for (const k in ELEMEN_ID) delete ELEMEN_ID[k];
  const daftar = K.adegan && K.adegan.length ? K.adegan : [{ id: 'A1', lama: K.durasi || 5, lapis: [] }];
  daftar.forEach((a, i) => { a.id = a.id || 'A' + (i + 1); a.masuk = a.masuk || (i ? (K.masukBawaan || 'potong') : 'potong'); A.push(a); });
  // nilai tulisan asli disimpan sekali (susunAdegan dipanggil ulang saat suara dimuat); mulai eksplisit menang, celah diisi berurutan
  A.forEach(a => { if (!a._asli) a._asli = { mulai: a.mulai, akhir: a.akhir, lama: a.lama }; a._m = a._asli.mulai !== undefined ? w(a._asli.mulai) : undefined; });
  let t = 0;
  A.forEach((a, i) => {
    const nb = A[i + 1];
    a.mulai = a._m ?? t;
    if (nb && nb._m !== undefined) a.akhir = nb._m;
    else if (a._asli.akhir !== undefined) a.akhir = w(a._asli.akhir);
    else if (a._asli.lama !== undefined) a.akhir = a.mulai + w(a._asli.lama);
    else a.akhir = a.mulai + 3;
    if (!(a.akhir > a.mulai)) { catatan.push(`adegan ${a.id}: akhir ≤ mulai`); a.akhir = a.mulai + .5; }
    t = a.akhir;
  });
  let akhir = A[A.length - 1].akhir;
  if (K.durasi) akhir = K.durasi;
  const akt = typeof aktivitasSuara === 'function' ? aktivitasSuara() : [];
  if (akt.length && akhir < akt[akt.length - 1][1] + .4) akhir = akt[akt.length - 1][1] + (K.ekor ?? .5);
  A[A.length - 1].akhir = akhir; DURASI = akhir;
  const daftarkan = el => { if (el.id) ELEMEN_ID[el.id] = el; (el.isi || []).forEach(daftarkan); };
  A.forEach(a => (a.lapis || []).forEach(el => { siapkanElemen(el, a.mulai, a.akhir, null); daftarkan(el); }));
  (K.lapis || []).forEach(el => { siapkanElemen(el, 0, DURASI, null); daftarkan(el); });
  // bunyi perpindahan
  A.forEach((a, i) => {
    if (!i) return; const [pre] = lamaPindah(a), t0 = a.mulai;
    if (a.masuk === 'banjir') { peristiwa(t0 - pre, 'whoosh', .55, { lama: pre + .05 }); peristiwa(t0, 'dum', .55); }
    else if (a.masuk === 'sapu' || a.masuk === 'dorong' || a.masuk === 'whip') peristiwa(t0 - pre, 'swish', .55);
    else if (a.masuk === 'zoom') peristiwa(t0 - pre, 'whoosh', .5, { lama: .5 });
    else if (a.masuk === 'iris') peristiwa(t0, 'swish', .4);
    else if (a.masuk === 'kilat') peristiwa(t0, 'dum', .5);
  });
}
function adeganDi(T) { for (let i = A.length - 1; i >= 0; i--) if (T >= A[i].mulai) return i; return 0; }

/* ------------------------------------------------------------- kamera */
const KAM_DASAR = { z: 1, x: .5, y: .5, r: 0 };
function kameraDari(kf, T, dasar = 0) {
  if (!kf || !kf.length) return Object.assign({}, KAM_DASAR);
  const tt = kf.map(k => [typeof k[0] === 'number' ? k[0] + dasar : w(k[0]), k[1] ?? 1, k[2] ?? .5, k[3] ?? .5, k[4] || 'inOutCubic']);
  if (T <= tt[0][0]) return { z: tt[0][1], x: tt[0][2], y: tt[0][3], r: 0 };
  for (let i = 1; i < tt.length; i++) if (T < tt[i][0]) {
    const [t0, z0, x0, y0] = tt[i - 1], [t1, z1, x1, y1, e] = tt[i], k = fe(e)((T - t0) / (t1 - t0));
    const z = Math.exp(lerp(Math.log(z0), Math.log(z1), k)), // zoom di ruang log: kecepatan zoom terasa rata
      // fokus disesuaikan supaya titik yang dituju bergerak lurus di layar walau zoom berubah
      fx = z1 === z0 ? lerp(x0, x1, k) : x0 + (x1 - x0) * (1 / z0 - 1 / z) / (1 / z0 - 1 / z1),
      fy = z1 === z0 ? lerp(y0, y1, k) : y0 + (y1 - y0) * (1 / z0 - 1 / z) / (1 / z0 - 1 / z1);
    return { z, x: fx, y: fy, r: 0 };
  }
  const z = tt[tt.length - 1]; return { z: z[1], x: z[2], y: z[3], r: 0 };
}
function kameraAdegan(a, T) {
  if (K.kamera && Array.isArray(K.kamera)) return kameraDari(K.kamera, T, 0);
  const km = a.kamera ?? (K.kameraBawaan || 'diam'), dur = Math.max(.1, a.akhir - a.mulai), u = E.inOutSine(jepit((T - a.mulai) / dur));
  if (Array.isArray(km)) return kameraDari(km, T, a.mulai);
  const o = typeof km === 'string' ? { gerak: km } : km, k = o.kuat ?? .06;
  switch (o.gerak) {
    case 'dorong': return { z: 1 + k * u, x: o.x ?? .5, y: o.y ?? .5, r: 0 };
    case 'tarik': return { z: 1 + k * (1 - u), x: o.x ?? .5, y: o.y ?? .5, r: 0 };
    case 'geser-kiri': return { z: 1 + k * .5, x: .5 + k * .5 - k * u, y: .5, r: 0 };
    case 'geser-kanan': return { z: 1 + k * .5, x: .5 - k * .5 + k * u, y: .5, r: 0 };
    case 'naik': return { z: 1 + k * .5, x: .5, y: .5 + k * .5 - k * u, r: 0 };
    case 'turun': return { z: 1 + k * .5, x: .5, y: .5 - k * .5 + k * u, r: 0 };
    case 'fokus': { // dorong ke satu elemen/titik, satu gerak ber-easing
      const tg = typeof o.ke === 'string' ? ELEMEN_ID[o.ke] : null, p0 = a.mulai + (o.tunda || 0), q = E.inOutCubic(jepit((T - p0) / (o.lama || 1.1)));
      let fx = .5, fy = .5; if (Array.isArray(o.ke)) [fx, fy] = o.ke; else if (tg) { fx = (tg.x ?? .5) <= 2 ? tg.x ?? .5 : (tg.x * U) / W; fy = (tg.y ?? .5) <= 2 ? tg.y ?? .5 : (tg.y * U) / H; }
      const z1 = o.zoom || 1.6, z = Math.exp(lerp(0, Math.log(z1), q)); return { z, x: .5 + (fx - .5) * (1 - 1 / z) / (1 - 1 / z1), y: .5 + (fy - .5) * (1 - 1 / z) / (1 - 1 / z1), r: 0 };
    }
    case 'tidak': return Object.assign({}, KAM_DASAR);
    default: return { z: 1 + (o.kuat ?? .03) * u, x: .5, y: .5, r: 0 }; // 'diam': merambat pelan supaya tidak ada bingkai mati
  }
}
function terapkanKamera(c, km) { c.translate(CX, CY); if (km.r) c.rotate(km.r * Math.PI / 180); c.scale(km.z, km.z); c.translate(-km.x * W, -km.y * H); }

/* ------------------------------------------------------------- gambar satu adegan */
const KOTAK_LAYAR = { x: 0, y: 0, w: W, h: H };
function gambarAdegan(c, i, T) {
  const a = A[i]; if (!a) return;
  c.save(); terapkanKamera(c, kameraAdegan(a, T));
  gambarLatar(c, Object.assign({}, K.latar || {}, a.latar || {}), T);
  const urut = (a.lapis || []).slice().sort((p, q) => (p.jenis === 'kursor') - (q.jenis === 'kursor') || (p.z || 0) - (q.z || 0));
  for (const el of urut) { el._latarDi = warna((a.latar && a.latar.warna) || (K.latar && K.latar.warna), 'latar'); gambarElemen(c, el, T, KOTAK_LAYAR); }
  c.restore();
}
/** elemen dunia; bawah = true hanya yang `bawahLensa` (digambar sebelum lensa, ikut dikaburkan), false = sisanya (tetap tajam) */
function gambarDunia(c, T, i, bawah = false) {
  if (!K.lapis || !K.lapis.length) return;
  const km = kameraAdegan(A[i], T), urut = K.lapis.filter(el => !!el.bawahLensa === bawah).sort((p, q) => (p.jenis === 'kursor') - (q.jenis === 'kursor') || (p.z || 0) - (q.z || 0));
  for (const el of urut) { c.save(); if (!el.layar) terapkanKamera(c, km); el._latarDi = G.latar; gambarElemen(c, el, T, KOTAK_LAYAR); c.restore(); }
}
/* ------------------------------------------------------------- penyangga perpindahan */
const BUF = [];
function penyangga(n) { const cv = BUF[n] || (BUF[n] = document.createElement('canvas')); if (cv.width !== KANVAS.width || cv.height !== KANVAS.height) { cv.width = KANVAS.width; cv.height = KANVAS.height; } const o = cv.getContext('2d'); o.setTransform(SK, 0, 0, SK, 0, 0); o.globalAlpha = 1; o.filter = 'none'; return [cv, o]; }
function keAdegan(n, i, T) { const [cv, o] = penyangga(n); o.fillStyle = G.latar; o.fillRect(0, 0, W, H); gambarAdegan(o, i, T); return cv; }
function tempel(c, cv, { alfa: a = 1, blur = 0, dx = 0, dy = 0, s = 1, ox = CX, oy = CY } = {}) {
  c.save(); c.globalAlpha = a; if (blur > .3) c.filter = `blur(${blur * U * SK}px)`;
  c.translate(ox + dx, oy + dy); c.scale(s, s); c.translate(-ox, -oy); c.drawImage(cv, 0, 0, W, H); c.restore();
}
function jariJauh(x, y) { return Math.max(Math.hypot(x, y), Math.hypot(W - x, y), Math.hypot(x, H - y), Math.hypot(W - x, H - y)) * 1.02; }
function titikPindah(o, kunci_, cad) { const v = o[kunci_]; if (typeof v === 'string' && REG.pos[v]) return [REG.pos[v].x, REG.pos[v].y]; if (Array.isArray(v)) return [px(v[0], 'x'), px(v[1], 'y')]; return cad; }
function gambarPindah(c, T, i) {
  const a = A[i], b = A[i + 1];
  let ke = null, dari = null;
  if (b && b.masuk !== 'potong') { const [pre] = lamaPindah(b); if (pre && T >= b.mulai - pre) { dari = i; ke = i + 1; } }
  if (ke === null && i > 0 && a.masuk !== 'potong') { const [, post] = lamaPindah(a); if (post && T < a.mulai + post) { dari = i - 1; ke = i; } }
  if (ke === null) { gambarAdegan(c, i, T); return; }
  const B = A[ke], Ad = A[dari], [pre, post] = lamaPindah(B), t0 = B.mulai, o = B.opsiMasuk || {}, tLama = Math.min(T, Ad.akhir - 1e-4), tBaru = Math.max(T, B.mulai);
  const sebelum = T < t0, uPre = pre ? jepit((T - (t0 - pre)) / pre) : 1, uPost = post ? jepit((T - t0) / post) : 1, wa = warna(o.warna, 'aksen');
  const arah = o.arah || 'kiri', sx = arah === 'kiri' ? -1 : arah === 'kanan' ? 1 : 0, sy = arah === 'atas' ? -1 : arah === 'bawah' ? 1 : 0;
  switch (B.masuk) {
    case 'kilat': gambarAdegan(c, ke, tBaru); c.save(); c.globalAlpha = (1 - E.outCubic(uPost)) * .85; c.fillStyle = o.warna ? wa : '#ffffff'; c.fillRect(0, 0, W, H); c.restore(); break;
    case 'larut': if (sebelum) tempel(c, keAdegan(0, dari, tLama), { blur: 18 * E.inCubic(uPre) }); else tempel(c, keAdegan(0, ke, tBaru), { blur: 18 * (1 - E.outCubic(uPost)) }); break;
    case 'banjir': {
      if (sebelum) { gambarAdegan(c, dari, tLama); const [x, y] = titikPindah(o, 'dari', [CX, CY]); c.beginPath(); c.arc(x, y, jariJauh(x, y) * E.inOutCubic(uPre), 0, 6.2832); c.fillStyle = wa; c.fill(); }
      else { gambarAdegan(c, ke, tBaru); const [x, y] = titikPindah(o, 'ke', titikPindah(o, 'dari', [CX, CY])); c.beginPath(); c.arc(x, y, jariJauh(x, y) * (1 - E.inOutCubic(uPost)), 0, 6.2832); c.fillStyle = wa; c.fill(); }
      break;
    }
    case 'sapu': {
      const L = sx ? W : H;
      if (sebelum) { gambarAdegan(c, dari, tLama); const p = E.inOutCubic(uPre) * L * 1.05; c.fillStyle = wa; if (sx) c.fillRect(sx < 0 ? W - p : 0, 0, p, H); else c.fillRect(0, sy < 0 ? H - p : 0, W, p); }
      else { gambarAdegan(c, ke, tBaru); const p = (1 - E.inOutCubic(uPost)) * L * 1.05; c.fillStyle = wa; if (sx) c.fillRect(sx < 0 ? 0 : W - p, 0, p, H); else c.fillRect(0, sy < 0 ? 0 : H - p, W, p); }
      break;
    }
    case 'dorong': case 'whip': {
      const e = B.masuk === 'whip' ? E.inOutQuart(uPost) : E.inOutCubic(uPost), cvA = keAdegan(0, dari, tLama), cvB = keAdegan(1, ke, tBaru), bl = B.masuk === 'whip' ? Math.sin(uPost * Math.PI) * 22 : 0;
      tempel(c, cvA, { dx: sx * W * e, dy: sy * H * e, blur: bl }); tempel(c, cvB, { dx: -sx * W * (1 - e), dy: -sy * H * (1 - e), blur: bl }); break;
    }
    case 'zoom': {
      const [x, y] = titikPindah(o, 'dari', [CX, CY]);
      if (sebelum) tempel(c, keAdegan(0, dari, tLama), { s: 1 + 5 * E.inCubic(uPre), ox: x, oy: y, blur: 14 * E.inCubic(uPre) });
      else tempel(c, keAdegan(0, ke, tBaru), { s: 1 + .35 * (1 - E.outCubic(uPost)), blur: 12 * (1 - E.outCubic(uPost)) });
      break;
    }
    case 'iris': {
      gambarAdegan(c, dari, tLama); const cvB = keAdegan(1, ke, tBaru), [x, y] = titikPindah(o, 'dari', [CX, CY]), r = jariJauh(x, y) * E.inOutCubic(uPost);
      c.save(); c.beginPath(); if (o.bentuk === 'kotak') kotakBulat(c, x - r * .8, y - r * .8, r * 1.6, r * 1.6, r * .25); else c.arc(x, y, r, 0, 6.2832); c.clip(); c.drawImage(cvB, 0, 0, W, H); c.restore(); break;
    }
    default: gambarAdegan(c, i, T);
  }
}

/* ------------------------------------------------------------- lensa: kedalaman bidang tilt-shift */
/* adegan.lensa (atau KONFIG.lensa untuk semua adegan; adegan.lensa: false = mati):
   { fokus: .55 | [[t, v, ease], …], lebar: .16, transisi: .26, blur: 14, kuat: 1 | [[t, v, ease], …], kabut: 0 }
   fokus/lebar/transisi = pecahan tinggi layar (pita tajam di tengah fokus, kabur penuh sejauh `transisi` dari tepi pita);
   blur = px desain; kuat 0 → tajam semua (pakai keyframe untuk masuk/keluar); kabut = kabut warna latar di atas pita (0–1),
   untuk bidang miring yang ujung jauhnya menghilang ke latar. t keyframe = detik relatif adegan (atau rujukan 'b12').
   Adegan digambar dulu, lalu salinan kabur menutup bingkai dan salinan tajam bertopeng gradien ditempel di atasnya.
   Elemen dunia (KONFIG.lapis) digambar sesudah lensa, jadi tetap tajam: tempat kartu yang "terangkat" dari halaman. */
function nilaiLensa(v, a, lt, cad) {
  if (v === undefined || v === null) return cad;
  if (!Array.isArray(v)) return v;
  return kunci(lt, v.map(k => [typeof k[0] === 'number' ? k[0] : (w(k[0]) ?? a.mulai) - a.mulai, k[1], fe(k[2] || 'inOutCubic')])) ?? cad;
}
function gambarLensa(T, i) {
  const a = A[i]; if (!a) return;
  const L = a.lensa === undefined ? K.lensa : a.lensa; if (!L) return;
  const lt = T - a.mulai, kuat = jepit(nilaiLensa(L.kuat, a, lt, 1)); if (kuat <= .01) return;
  const f = nilaiLensa(L.fokus, a, lt, .55), lb = nilaiLensa(L.lebar, a, lt, .16), tr = Math.max(.02, nilaiLensa(L.transisi, a, lt, .26));
  const blur = ux(nilaiLensa(L.blur, a, lt, 14)) * SK * kuat, kabut = jepit(nilaiLensa(L.kabut, a, lt, 0)) * kuat, cw = KANVAS.width, ch = KANVAS.height;
  const [cvS, oS] = penyangga(8), [cvM, oM] = penyangga(9);
  oS.setTransform(1, 0, 0, 1, 0, 0); oS.globalCompositeOperation = 'copy'; oS.drawImage(KANVAS, 0, 0); oS.globalCompositeOperation = 'source-over';
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = G.latar; ctx.fillRect(0, 0, cw, ch);
  if (blur > .3) ctx.filter = `blur(${blur}px)`; ctx.drawImage(cvS, 0, 0); ctx.filter = 'none';
  // topeng: tajam penuh di pita, turun mulus (sinus) ke 1 − kuat di luar
  const luar = 1 - kuat, g = oM.createLinearGradient(0, 0, 0, ch), stop = [];
  const tambah = (y, al) => stop.push([jepit(y), jepit(al)]);
  for (let s = 0; s <= 6; s++) { const u = s / 6, al = luar + (1 - luar) * E.inOutSine(u); tambah(f - lb / 2 - tr * (1 - u), al); }
  for (let s = 0; s <= 6; s++) { const u = s / 6, al = 1 - (1 - luar) * E.inOutSine(u); tambah(f + lb / 2 + tr * u, al); }
  stop.sort((p, q) => p[0] - q[0]).forEach(([y, al]) => g.addColorStop(y, `rgba(0,0,0,${al})`));
  oM.setTransform(1, 0, 0, 1, 0, 0); oM.globalCompositeOperation = 'copy'; oM.drawImage(cvS, 0, 0);
  oM.globalCompositeOperation = 'destination-in'; oM.fillStyle = g; oM.fillRect(0, 0, cw, ch); oM.globalCompositeOperation = 'source-over';
  ctx.drawImage(cvM, 0, 0);
  if (kabut > .01) { const y1 = jepit(f - lb / 2) * ch, gk = ctx.createLinearGradient(0, 0, 0, y1); gk.addColorStop(0, alfa(G.latar, kabut)); gk.addColorStop(1, alfa(G.latar, 0)); ctx.fillStyle = gk; ctx.fillRect(0, 0, cw, y1); }
  ctx.restore();
}

/* ------------------------------------------------------------- caption narasi */
function gambarCaption(c, T) {
  const cp = K.caption === undefined ? (SUARA && KATA.length ? { gaya: 'baris' } : null) : typeof K.caption === 'string' ? { gaya: K.caption } : K.caption;
  if (!cp || cp.gaya === 'tidak' || !KATA.length) return;
  const b = (SUARA.baris || []).find(x => T >= x.mulai - .05 && T < x.mulai + x.durasi + .25); if (!b) return;
  const ks = KATA.filter(k => k[0] >= b.mulai - .05 && k[0] < b.mulai + b.durasi + .05); if (!ks.length) return;
  const y = px(cp.y ?? (POTRET ? .7 : .86), 'y'), uk = ux(cp.ukuran || (cp.gaya === 'kata' ? 78 : 40));
  if (cp.gaya === 'kata') { // 1–3 kata besar, kata aktif beraksen
    let aktif = 0; ks.forEach((k, j) => { if (T >= k[0] - .03) aktif = j; }); const g0 = Math.floor(aktif / (cp.maks || 3)) * (cp.maks || 3), grup = ks.slice(g0, g0 + (cp.maks || 3)).filter(k => T >= k[0] - .03);
    const css = `800 ${uk}px ${keluarga('tampil')}`; c.font = css; c.letterSpacing = (-.02 * uk) + 'px'; c.textBaseline = 'middle'; c.textAlign = 'left';
    const kata = grup.map(k => teksPolos(k[2]).toUpperCase()), lebar = kata.map(s => c.measureText(s).width), sp = uk * .28, tot = lebar.reduce((p, q) => p + q, 0) + sp * Math.max(0, kata.length - 1);
    let x = CX - tot / 2; kata.forEach((s, j) => { const k = grup[j], kk = pegas(T - k[0], 'pegas'); c.save(); c.translate(x + lebar[j] / 2, y); c.scale(.85 + .15 * kk, .85 + .15 * kk); c.lineWidth = uk * .14; c.lineJoin = 'round'; c.strokeStyle = 'rgba(0,0,0,.85)'; c.strokeText(s, -lebar[j] / 2, 0); c.fillStyle = g0 + j === aktif ? warna(cp.warna, 'aksen') : '#ffffff'; c.fillText(s, -lebar[j] / 2, 0); c.restore(); x += lebar[j] + sp; });
    return;
  }
  const kata = ks.map(k => teksPolos(k[2])), css = `600 ${uk}px ${keluarga('ui')}`; c.font = css; c.letterSpacing = (-.01 * uk) + 'px'; c.textBaseline = 'middle'; c.textAlign = 'left';
  const sp = c.measureText(' ').width, maks = W * .82, barisK = [[]]; let lw = 0;
  kata.forEach((s, j) => { const wd = c.measureText(s).width; if (lw + wd > maks && barisK[barisK.length - 1].length) { barisK.push([]); lw = 0; } barisK[barisK.length - 1].push(j); lw += wd + sp; });
  const tb = uk * 1.3, h0 = tb * barisK.length + uk * .7, lebarB = Math.min(maks, Math.max(...barisK.map(r => r.reduce((p, j) => p + c.measureText(kata[j]).width + sp, -sp)))) + uk * 1.2;
  if (cp.latar !== false) { kotakBulat(c, CX - lebarB / 2, y - h0 / 2, lebarB, h0, uk * .5); c.fillStyle = cp.latar ? warna(cp.latar) : alfa(LATAR_TERANG ? '#ffffff' : '#000000', .78); c.fill(); }
  barisK.forEach((r, bi) => { const wr = r.reduce((p, j) => p + c.measureText(kata[j]).width + sp, -sp); let x = CX - wr / 2; const yy = y - (barisK.length - 1) * tb / 2 + bi * tb; r.forEach(j => { c.fillStyle = T >= ks[j][0] - .03 ? warna('teks') : warna('redup'); c.fillText(kata[j], x, yy); x += c.measureText(kata[j]).width + sp; }); });
}

/* ------------------------------------------------------------- kanvas keluaran + seek */
const KANVAS = document.getElementById('kanvas');
let SK = MODE_RENDER ? 1 : (Q.get('hd') === '0' ? 0.5 : 1), ctx = KANVAS.getContext('2d', { alpha: false });
function aturSkala(s) { SK = s; KANVAS.width = Math.round(W * SK); KANVAS.height = Math.round(H * SK); ctx = KANVAS.getContext('2d', { alpha: false }); }
let BINGKAI = 0;
function seek(T) {
  T = jepit(T, 0, DURASI); BINGKAI = Math.round(T * FPS); REG.teks.length = 0; for (const k in REG.pos) delete REG.pos[k];
  if (!A.length) return;
  try {
    sinkronKlipPratinjau(T);
    ctx.setTransform(SK, 0, 0, SK, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
    ctx.fillStyle = HIJAU ? (K.warnaHijau || '#00ff00') : G.latar; ctx.fillRect(0, 0, W, H);
    const i = adeganDi(T);
    gambarPindah(ctx, T, i);
    gambarDunia(ctx, T, i, true);
    ctx.setTransform(SK, 0, 0, SK, 0, 0);
    gambarLensa(T, i);
    ctx.setTransform(SK, 0, 0, SK, 0, 0);
    gambarDunia(ctx, T, i);
    ctx.setTransform(SK, 0, 0, SK, 0, 0);
    gambarCaption(ctx, T);
    gambarPermukaan(ctx, T);
    if (K.pudar) { const p0 = w(K.pudar[0]), p1 = w(K.pudar[1]); if (p0 !== undefined && T > p0) { ctx.fillStyle = `rgba(0,0,0,${E.inCubic(jepit((T - p0) / Math.max(.1, p1 - p0)))})`; ctx.fillRect(0, 0, W, H); } }
    if (Q.has('draf') || K.draf) { ctx.save(); ctx.globalAlpha = .5; teksSatu(ctx, 'DRAF', W - ux(40), ux(50), { uk: 28, berat: 700, huruf: 'mono', warna: '#ff3b30', rata: 'right' }); ctx.restore(); }
  } catch (e) { if (!seek.galat) { seek.galat = 1; console.error(e); catatan.push('Galat mesin di ' + T.toFixed(2) + ' dtk: ' + e.message); } }
}
