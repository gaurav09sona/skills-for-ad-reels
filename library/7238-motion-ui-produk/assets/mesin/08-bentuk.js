
/* ============================================================= BENTUK, GARIS, POLA, PARTIKEL, MASKOT, IKON */
/* Satu bentuk banyak keadaan: ubah lebar/tinggi/radius/warna (lingkaran ↔ kotak ↔ pil) atau ubah {bentuk:'bintang'} (morph titik).
   Partikel dan glow bawaannya mati; dipakai hanya bila bermotivasi (membentuk teks/logo, data, sebab bunyi). */
const keLokal = (P, x, y) => [posisi(x, P._bw) - posisi(P.x ?? .5, P._bw), posisi(y, P._bh) - posisi(P.y ?? .5, P._bh)];
/** titik keliling bentuk (n titik, searah jarum jam mulai atas) untuk morph */
function titikBentuk(b, w0, h0, r, n = 120, sisi = 5) {
  const out = [];
  if (b === 'lingkaran' || b === 'cincin') { for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + i / n * Math.PI * 2; out.push([Math.cos(a) * w0 / 2, Math.sin(a) * h0 / 2]); } return out; }
  if (b === 'bintang' || b === 'poligon' || b === 'segitiga') {
    const k = b === 'segitiga' ? 3 : sisi, v = [];
    for (let i = 0; i < (b === 'bintang' ? k * 2 : k); i++) { const a = -Math.PI / 2 + i / (b === 'bintang' ? k * 2 : k) * Math.PI * 2, rr = b === 'bintang' && i % 2 ? .45 : 1; v.push([Math.cos(a) * w0 / 2 * rr, Math.sin(a) * h0 / 2 * rr]); }
    return sampelPoligon(v, n);
  }
  if (b === 'plus') { const t = .17; return sampelPoligon([[-t, -.5], [t, -.5], [t, -t], [.5, -t], [.5, t], [t, t], [t, .5], [-t, .5], [-t, t], [-.5, t], [-.5, -t], [-t, -t]].map(([x, y]) => [x * w0, y * h0]), n); }
  // kotak / pil dengan radius
  const rr = b === 'pil' ? Math.min(w0, h0) / 2 : Math.min(r, w0 / 2, h0 / 2), seg = [];
  const busur = (cx, cy, a0) => { for (let i = 0; i <= 8; i++) { const a = a0 + i / 8 * Math.PI / 2; seg.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } };
  busur(w0 / 2 - rr, -h0 / 2 + rr, -Math.PI / 2); busur(w0 / 2 - rr, h0 / 2 - rr, 0); busur(-w0 / 2 + rr, h0 / 2 - rr, Math.PI / 2); busur(-w0 / 2 + rr, -h0 / 2 + rr, Math.PI);
  const mulai = seg.findIndex(p => p[0] >= 0 && p[1] < 0); return sampelPoligon(seg.slice(mulai).concat(seg.slice(0, mulai)), n);
}
function sampelPoligon(v, n) {
  const L = [0]; for (let i = 1; i <= v.length; i++) L.push(L[i - 1] + Math.hypot(v[i % v.length][0] - v[i - 1][0], v[i % v.length][1] - v[i - 1][1]));
  const tot = L[v.length], out = []; let j = 0;
  for (let i = 0; i < n; i++) { const d = i / n * tot; while (L[j + 1] < d) j++; const f = (d - L[j]) / Math.max(1e-9, L[j + 1] - L[j]), a = v[j], b = v[(j + 1) % v.length]; out.push([lerp(a[0], b[0], f), lerp(a[1], b[1], f)]); }
  return out;
}
JENIS.bentuk = {
  wadah: true, isiSendiri: true, masuk: 'pegas', lebar: () => 240, tinggi: P => P.lebar && Math.abs(P.lebar) > 2 ? P.lebar : 240,
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 0), isi = P.warna === null ? null : warna(P.warna, 'aksen');
    // keadaan bentuk berurutan dari ubah {bentuk}
    let bA = el.bentuk || 'lingkaran', bB = bA, k = 1;
    for (const u of el.ubah || []) if ('bentuk' in u[1] && lt >= u._t) { bA = bB; bB = u[1].bentuk; k = jepit(pegas(lt - u._t, u[2] || 'sedang')); }
    const dasar = b => ['lingkaran', 'kotak', 'pil'].includes(b);
    let jalur;
    if (k >= 1 && dasar(bB) || bA === bB && dasar(bA)) { jalur = new Path2D(); const rr = bB === 'lingkaran' || bB === 'pil' ? Math.min(w0, h0) / 2 : r; if (bB === 'lingkaran' && P.elips) jalur.ellipse(0, 0, w0 / 2, h0 / 2, 0, 0, 6.2832); else if (jalur.roundRect) jalur.roundRect(-w0 / 2, -h0 / 2, w0, h0, Math.min(rr, w0 / 2, h0 / 2)); else jalur.rect(-w0 / 2, -h0 / 2, w0, h0); }
    else { const A = titikBentuk(bA, w0, h0, r, 120, P.sisi), B = titikBentuk(bB, w0, h0, r, 120, P.sisi); jalur = new Path2D(); A.forEach((p, i) => { const q = [lerp(p[0], B[i][0], k), lerp(p[1], B[i][1], k)]; i ? jalur.lineTo(...q) : jalur.moveTo(...q); }); jalur.closePath(); }
    if (P.bayangan) { c.save(); c.shadowColor = 'rgba(0,0,0,.18)'; c.shadowBlur = ux(30) * SK; c.shadowOffsetY = ux(12) * SK; c.fillStyle = isi || 'rgba(0,0,0,0)'; c.fill(jalur); c.restore(); }
    if (bB === 'cincin') { c.lineWidth = ux(P.tebal || 16); c.strokeStyle = isi || warna('aksen'); c.stroke(jalur); }
    else { if (isi) { c.fillStyle = isi; c.fill(jalur); } if (P.garis) { c.lineWidth = ux(P.tebal || 3); c.strokeStyle = warna(P.garis); c.stroke(jalur); } }
    if (el.isi) { c.save(); c.clip(jalur); gambarIsi(c, el, P, T); c.restore(); }
  }
};
/** garis: titik [[x,y]…] di ruang induk, lengkung halus, menggambar diri (masuk 'tulis'), panah di ujung */
JENIS.garis = {
  masuk: 'tidak', tanpaJangkar: true, masukSendiri: true,
  gambar(c, el, P, lt) {
    const pts = (P.titik || [[.2, .5], [.8, .5]]).map(([x, y]) => keLokal(P, x, y)), tunda = (typeof el.masuk === 'object' && el.masuk.tunda) || 0;
    const tulis = jenisMasuk(el, 'tulis') === 'tulis', p = tulis ? E.inOutCubic(jepit((lt - tunda) / ((typeof el.masuk === 'object' && el.masuk.lama) || .7))) : 1; if (p <= 0) return;
    const samp = []; const N = 80 * Math.max(1, pts.length - 1);
    for (let s = 0; s <= N; s++) { const u = s / N * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(u)), f = u - i, p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)], f2 = f * f, f3 = f2 * f;
      samp.push(P.lengkung === false || pts.length < 3 ? [lerp(p1[0], p2[0], f), lerp(p1[1], p2[1], f)] : [.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * f + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * f2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * f3), .5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * f + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * f2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * f3)]); }
    const n = Math.max(1, Math.round(N * p)), path = new Path2D(); samp.slice(0, n + 1).forEach((q, i) => (i ? path.lineTo(...q) : path.moveTo(...q)));
    c.lineWidth = ux(P.tebal || 4); c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = warna(P.warna, 'aksen'); if (P.putus) c.setLineDash([ux(10), ux(10)]); c.stroke(path); c.setLineDash([]);
    if (P.panah && n >= 2) { const a = samp[n], b = samp[Math.max(0, n - 3)], ang = Math.atan2(a[1] - b[1], a[0] - b[0]), s = ux((P.tebal || 4) * 4); c.beginPath(); c.moveTo(a[0] + Math.cos(ang) * s * .3, a[1] + Math.sin(ang) * s * .3); c.lineTo(a[0] - Math.cos(ang - .5) * s, a[1] - Math.sin(ang - .5) * s); c.lineTo(a[0] - Math.cos(ang + .5) * s, a[1] - Math.sin(ang + .5) * s); c.closePath(); c.fillStyle = warna(P.warna, 'aksen'); c.fill(); }
  }
};
/** pola titik (halftone) yang bereaksi pada satu titik dan bisa tumbuh memenuhi bingkai (perpindahan) */
JENIS.pola = {
  masuk: 'pudar', tanpaJangkar: true,
  gambar(c, el, P, lt) {
    const bw = P._bw, bh = P._bh, s = ux(P.rapat || 30), r0 = ux(P.besar || 2.2), wa = warna(P.warna, 'redup'), re = P.reaksi;
    const penuh = el.penuh !== undefined ? E.inOutCubic(jepit((lt - waktuLokal(el, el.penuh)) / (P.lamaPenuh || .6))) : 0;
    const [ox, oy] = keLokal(P, 0, 0); c.fillStyle = wa;
    const rx = re ? keLokal(P, re.x ?? .5, re.y ?? .5) : null, rr = re ? ux(re.r || 260) : 0;
    for (let y = oy; y <= oy + bh + s; y += s) for (let x = ox; x <= ox + bw + s; x += s) {
      let r = r0; if (rx) { const d = Math.hypot(x - rx[0], y - rx[1]); r += Math.max(0, 1 - d / rr) ** 2 * s * .45 * (re.kuat || 1); }
      if (penuh) r = lerp(r, s * .75, penuh);
      c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fill();
    }
  }
};
/** partikel yang membentuk teks/bentuk (bermotivasi), lalu mengendap; deterministik berbenih */
JENIS.partikel = {
  masuk: 'tidak', tanpaJangkar: false, lebar: () => 900, tinggi: () => 400,
  siapkan(el) { delete el._sasaran; },
  gambar(c, el, P, lt) {
    if (!el._sasaran) {
      const n = P.jumlah || 500, cv = document.createElement('canvas'), w0 = Math.round(P._w), h0 = Math.round(P._h); cv.width = Math.max(4, w0); cv.height = Math.max(4, h0); const o = cv.getContext('2d', { willReadFrequently: true });
      o.fillStyle = '#fff'; o.textAlign = 'center'; o.textBaseline = 'middle';
      if ((P.bentuk || 'teks') === 'teks') { o.font = `${G.berat.tampil + 100} ${Math.round(ux(P.ukuran || 200))}px ${keluarga('tampil')}`; o.fillText(teksPolos(P.teks || 'HALO'), w0 / 2, h0 / 2); }
      else if (P.bentuk === 'cincin') { o.lineWidth = Math.min(w0, h0) * .12; o.strokeStyle = '#fff'; o.beginPath(); o.arc(w0 / 2, h0 / 2, Math.min(w0, h0) * .4, 0, 6.2832); o.stroke(); }
      else { o.beginPath(); o.arc(w0 / 2, h0 / 2, Math.min(w0, h0) * .45, 0, 6.2832); o.fill(); }
      const d = o.getImageData(0, 0, cv.width, cv.height).data, isi = [], lang = Math.max(2, Math.round(3 * U));
      for (let y = 0; y < cv.height; y += lang) for (let x = 0; x < cv.width; x += lang) if (d[(y * cv.width + x) * 4 + 3] > 128) isi.push([x - w0 / 2, y - h0 / 2]);
      const rnd = benih(P.benih || 7); for (let i = isi.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [isi[i], isi[j]] = [isi[j], isi[i]]; }
      el._sasaran = isi.slice(0, n).map(q => { const a = rnd() * 6.2832, jarak = Math.max(W, H) * (.4 + rnd() * .5); const dari = P.dari === 'pusat' ? [0, 0] : P.dari === 'bawah' ? [(rnd() - .5) * W, H * .7] : [Math.cos(a) * jarak, Math.sin(a) * jarak]; return { q, dari, tunda: rnd() * (P.sebar ?? .6), r: (P.besar || 3.2) * (.7 + rnd() * .6) }; });
    }
    const lama = P.lama || 1.4, wa = warna(P.warna, 'aksen'), a0 = c.globalAlpha, ember = Array.from({ length: 6 }, () => new Path2D());
    for (const pt of el._sasaran) { // dikelompokkan per tingkat alfa → 6 kali fill, bukan satu per partikel
      const x = lt - pt.tunda; const k = x <= 0 ? 0 : E.outExpo(jepit(x / lama)), dx = derau(lt * .6 + pt.r * 9) * ux(2) * k, dy = derau(lt * .6 + pt.r * 17) * ux(2) * k;
      const px_ = lerp(pt.dari[0], pt.q[0], k) + dx, py = lerp(pt.dari[1], pt.q[1], k) + dy, r = ux(pt.r), e = ember[Math.min(5, Math.floor(jepit(.15 + k) * 5.99))];
      e.moveTo(px_ + r, py); e.arc(px_, py, r, 0, 6.2832);
    }
    c.fillStyle = wa; ember.forEach((e, i) => { c.globalAlpha = a0 * (i + .5) / 6 * (P.alfa ?? 1); c.fill(e); }); c.globalAlpha = a0;
  }
};
/** maskot geometris berwajah: ekspresi [[t, nama]], kedip otomatis, mulut ikut narasi (bicara), lompat [t…] */
JENIS.maskot = {
  masuk: 'pegas', lebar: P => P.ukuran || 280, tinggi: P => (P.ukuran || 280) * (P.bentuk === 'pil' ? 1.25 : 1),
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, wa = warna(P.warna, 'aksen');
    let ek = el.ekspresi && typeof el.ekspresi === 'string' ? el.ekspresi : 'senang'; for (const [tv, nm] of Array.isArray(el.ekspresi) ? el.ekspresi : []) if (lt >= waktuLokal(el, tv)) ek = nm;
    let sy = 1, dy = Math.sin(lt * 2.2) * ux(4);
    for (const tv of el.lompat || []) { const x = lt - waktuLokal(el, tv); if (x < 0 || x > .8) continue; const naik = Math.sin(jepit(x / .55) * Math.PI); dy -= naik * h0 * .28; sy *= x < .08 ? 1 - .12 * (x / .08) : x < .55 ? 1 + .08 * naik : 1 - .1 * Math.sin(jepit((x - .55) / .25) * Math.PI); }
    c.save(); c.translate(0, dy + h0 / 2); c.scale(1 / Math.sqrt(sy), sy); c.translate(0, -h0 / 2);
    c.beginPath(); c.ellipse(0, h0 / 2 + ux(10) - dy * 0, w0 * .38, ux(10), 0, 0, 6.2832); c.fillStyle = 'rgba(0,0,0,.08)'; c.fill();
    const rr = P.bentuk === 'kotak' ? w0 * .2 : Math.min(w0, h0) / 2; kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, rr); c.fillStyle = wa; c.fill();
    const gelap = luma(wa) > .45 ? '#111111' : '#ffffff', mataY = -h0 * .08, jx = w0 * .19;
    let kedip = 0; const siklus = (lt + (P.benih || 0) * 1.3) % 3.4; if (P.kedip !== false && siklus > 3.25) kedip = Math.sin((siklus - 3.25) / .15 * Math.PI);
    const lihat = (() => { let v = [0, 0]; for (const [tv, x, y] of el.lihat || []) if (lt >= waktuLokal(el, tv)) v = [x, y]; return v; })();
    c.fillStyle = gelap;
    for (const s of [-1, 1]) { const ex = s * jx + lihat[0] * w0 * .05, ey = mataY + lihat[1] * h0 * .05, rw = w0 * .055, rh = w0 * .085 * (1 - kedip * .9) * (ek === 'kaget' ? 1.25 : 1);
      if (ek === 'senang' && P.mataSenyum) { c.beginPath(); c.arc(ex, ey + rh * .3, rw * 1.2, Math.PI * 1.1, Math.PI * 1.9); c.lineWidth = rw * .6; c.strokeStyle = gelap; c.stroke(); }
      else { c.beginPath(); c.ellipse(ex, ey, rw, Math.max(ux(1.5), rh), 0, 0, 6.2832); c.fill(); }
      if (ek === 'yakin' || ek === 'marah') { c.beginPath(); c.moveTo(ex - rw * 2, ey - rh * 1.6 + s * rw * (ek === 'marah' ? -1 : .4)); c.lineTo(ex + rw * 2, ey - rh * 1.6 - s * rw * (ek === 'marah' ? -1 : .4)); c.lineWidth = rw * .7; c.strokeStyle = gelap; c.stroke(); } }
    // mulut: ekspresi + gerak bicara dari energi narasi
    let buka = 0; if (el.bicara && BUFFER_NARASI) { const en = energiSuara(BUFFER_NARASI), i = Math.floor((T - MULAI_NARASI) / .01); const b = el.bicara === true ? null : (SUARA.baris || []).find(x => x.id === el.bicara); if (en.ada[i] && (!b || (T >= b.mulai && T < b.mulai + b.durasi))) buka = .4 + .6 * Math.abs(Math.sin(T * 23)); }
    const my = h0 * .16, mw = w0 * .16; c.lineWidth = w0 * .035; c.lineCap = 'round'; c.strokeStyle = gelap; c.fillStyle = gelap;
    if (buka > 0 || ek === 'kaget') { c.beginPath(); c.ellipse(0, my, mw * (ek === 'kaget' ? .55 : .7), mw * (ek === 'kaget' ? .7 : .25 + buka * .45), 0, 0, 6.2832); c.fill(); }
    else if (ek === 'sedih') { c.beginPath(); c.arc(0, my + mw * .9, mw, Math.PI * 1.2, Math.PI * 1.8); c.stroke(); }
    else if (ek === 'datar' || ek === 'yakin' || ek === 'marah') { c.beginPath(); c.moveTo(-mw * .7, my); c.lineTo(mw * .7, my); c.stroke(); }
    else if (ek === 'bingung') { c.beginPath(); c.moveTo(-mw * .7, my + mw * .15); c.quadraticCurveTo(0, my - mw * .3, mw * .7, my + mw * .1); c.stroke(); }
    else { c.beginPath(); c.arc(0, my - mw * .55, mw, Math.PI * .2, Math.PI * .8); c.stroke(); }
    c.restore();
  },
  peristiwa(el) { (el.lompat || []).forEach(tv => peristiwa(el._dari + waktuLokal(el, tv), 'pop', .5)); }
};

/* ------------------------------------------------------------- ikon garis (24×24, digambar sendiri) */
const IKON = {
  centang: 'M5 12.5l4.5 4.5L19 7.5', silang: 'M6 6l12 12M18 6L6 18', plus: 'M12 5v14M5 12h14', minus: 'M5 12h14',
  'panah-kanan': 'M5 12h14M13 6l6 6-6 6', 'panah-kiri': 'M19 12H5M11 6l-6 6 6 6', 'panah-atas': 'M12 19V5M6 11l6-6 6 6', 'panah-bawah': 'M12 5v14M6 13l6 6 6-6',
  bintang: 'M12 3.5l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 17l-5.3 2.9 1.2-6L3.4 9.8l6-.7z', hati: 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z',
  petir: 'M13 3L5 13.5h6L10 21l8-10.5h-6z', gembok: 'M6.5 11h11v9h-11zM9 11V8a3 3 0 0 1 6 0v3', cari: 'M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13zM15.5 15.5L20 20',
  rumah: 'M4 11l8-7 8 7M6 9.5V20h12V9.5', pengguna: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.5 20a7.5 7.5 0 0 1 15 0', grafik: 'M4 20h16M7 16v-4M12 16V8M17 16v-7',
  jam: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3.5 2', lonceng: 'M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0', kirim: 'M4 12L20 4l-6 16-2.5-6.5z',
  uang: 'M3 7h18v10H3zM12 14.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z', dompet: 'M4 7h14a2 2 0 0 1 2 2v9H4zM4 7l11-3v3M16 13h2', keranjang: 'M4 6h2l2 10h10l2-7H7M10 20a1 1 0 1 0 0-2 1 1 0 0 0 0 2zM17 20a1 1 0 1 0 0-2 1 1 0 0 0 0 2z',
  surat: 'M3 6h18v12H3zM3 6l9 7 9-7', hp: 'M8 3h8a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM11 18h2', kamera: 'M4 8h4l2-2h4l2 2h4v11H4zM12 16.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
  mikrofon: 'M12 14a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v5a3 3 0 0 0 3 3zM6 11a6 6 0 0 0 12 0M12 17v4', play: 'M8 5l11 7-11 7z', pause: 'M8 5v14M16 5v14',
  file: 'M6 3h8l4 4v14H6zM14 3v4h4', folder: 'M3 6h6l2 2h10v11H3z', awan: 'M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z',
  tautan: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1', mata: 'M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
  api: 'M12 21c-3.9 0-6.5-2.6-6.5-6 0-4 4-6 4-10 2.5 1.5 4 3.5 4 6 1-1 1.5-2 1.5-3 2 1.5 3.5 4 3.5 7 0 3.4-2.6 6-6.5 6z', daun: 'M5 19C5 10 11 5 20 4c-1 9-6 15-15 15zM5 19l7-7',
  globe: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3 12h18M12 3c2.5 2.5 3.5 5.5 3.5 9s-1 6.5-3.5 9c-2.5-2.5-3.5-5.5-3.5-9s1-6.5 3.5-9z', chat: 'M4 5h16v11H9l-5 4z',
  kalender: 'M4 6h16v14H4zM4 10h16M8 3v5M16 3v5', lokasi: 'M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.8 12 21 12 21zM12 12a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z',
  kilau: 'M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z', kode: 'M8 7l-5 5 5 5M16 7l5 5-5 5', terminal: 'M4 5h16v14H4zM7 9l3 3-3 3M12 15h5',
  naik: 'M3 17l6-6 4 4 8-8M15 7h6v6', turun: 'M3 7l6 6 4-4 8 8M15 17h6v-6', tas: 'M5 8h14l-1 12H6zM9 8V6a3 3 0 0 1 6 0v2',
  target: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', pengaturan: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1'
};
const IKON_ISI = new Set(['play', 'bintang', 'petir', 'hati', 'kilau']);
const CACHE_IKON = {};
function gambarIkon(c, nama, x, y, uk, wa, tebal = 2, isi) {
  const d = IKON[nama]; if (!d) return;
  const p = CACHE_IKON[nama] || (CACHE_IKON[nama] = new Path2D(d)), s = uk / 24;
  c.save(); c.translate(x - uk / 2, y - uk / 2); c.scale(s, s); c.lineWidth = tebal; c.lineCap = 'round'; c.lineJoin = 'round';
  if (isi ?? IKON_ISI.has(nama)) { c.fillStyle = wa; c.fill(p); } c.strokeStyle = wa; c.stroke(p); c.restore();
}
JENIS.ikon = {
  masuk: 'pegas', lebar: P => P.ukuran || 64, tinggi: P => P.ukuran || 64,
  gambar(c, el, P) {
    const uk = P._w;
    if (P.latar) { c.beginPath(); if (P.latar === 'kotak') kotakBulat(c, -uk * .8, -uk * .8, uk * 1.6, uk * 1.6, uk * .4); else c.arc(0, 0, uk * .8, 0, 6.2832); c.fillStyle = warna(P.latar === true || P.latar === 'kotak' ? 'aksen' : P.latar); c.fill(); }
    gambarIkon(c, P.nama, 0, 0, uk, warna(P.warna, P.latar ? '#ffffff' : 'teks'), P.tebal || 2, P.isi);
  }
};
