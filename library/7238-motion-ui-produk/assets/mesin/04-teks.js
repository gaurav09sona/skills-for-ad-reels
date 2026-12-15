
/* ============================================================= TEKS (tipografi kinetik) */
/* Markah di teks: *aksen* (warna aksen) · _ekor_ (serif miring, "ekor" judul) · [stabilo] (sapuan stabilo aksen) ·
   ~redup~ (warna redup) · | (pindah baris). Teks layar tanpa titik di akhir kecuali kalimat panjang. */
const UKUR = new Map();
function hurufCSS(f, uk) {
  if (f.serif) return `italic 400 ${uk * 1.06}px ${KELUARGA.Serif}`;
  if (f.mono) return `${f.berat || 500} ${uk * .9}px ${KELUARGA.Mono}`;
  return `${f.berat || 600} ${uk}px ${f.keluarga}`;
}
function ukurPotong(c, s, css, tr) {
  const k = css + '|' + tr + '|' + s; let v = UKUR.get(k);
  if (v === undefined) { c.save(); c.font = css; c.letterSpacing = tr + 'px'; v = c.measureText(s).width; c.restore(); if (UKUR.size > 20000) UKUR.clear(); UKUR.set(k, v); }
  return v;
}
/** teks bermarkah → kata: [{potong: [{s, f}]}], baris baru = {pisah: true} */
function tokenTeks(teks) {
  const kata = []; let f = {}, cur = null, buf = '';
  const tutupPotong = () => { if (buf) { (cur = cur || { potong: [] }).potong.push({ s: buf, f: Object.assign({}, f) }); buf = ''; } };
  const tutupKata = () => { tutupPotong(); if (cur && cur.potong.length) kata.push(cur); cur = null; };
  let lepas = false; // "\_" "\*" "\|" … = tanda itu sendiri, bukan markah (mis. nama berkas Q3\_Scale)
  for (const ch of String(teks ?? '')) {
    if (lepas) { buf += ch; lepas = false; continue; }
    if (ch === '\\') { lepas = true; continue; }
    if (ch === '*') { tutupPotong(); f.aksen = !f.aksen; continue; }
    if (ch === '_') { tutupPotong(); f.serif = !f.serif; continue; }
    if (ch === '[') { tutupPotong(); f.stabilo = true; continue; }
    if (ch === ']') { tutupPotong(); f.stabilo = false; continue; }
    if (ch === '~') { tutupPotong(); f.redup = !f.redup; continue; }
    if (ch === '|' || ch === '\n') { tutupKata(); kata.push({ pisah: true }); continue; }
    if (ch === ' ') { tutupKata(); continue; }
    buf += ch;
  }
  tutupKata();
  return kata;
}
/** isi CanvasGradient dari daftar warna: ['#fff', '#f80'] (jarak rata) atau [[0, '#fff'], [.58, '#f80'], …] (posisi 0–1) */
function isiGradien(g, daftar) {
  (daftar || []).forEach((d, i, a) => { const [pos, w] = Array.isArray(d) ? d : [i / Math.max(1, a.length - 1), d]; g.addColorStop(jepit(pos), warna(w)); });
  return g;
}
const teksPolos = s => String(s ?? '').replace(/\\(.)|[*_\[\]~|]/g, (m, c) => (c !== undefined ? c : m === '|' ? ' ' : ''));
/** tata letak teks: membungkus ke lebar maksimum; kembalikan baris + ukuran kotak (px layar) */
function susunTeks(c, el, P) {
  const uk = ux(P.ukuran || 64), tr = (P.tracking ?? (el.huruf === 'mono' ? .02 : G.tracking)) * uk;
  const kel = el.huruf === 'serif' ? null : keluarga(el.huruf === 'mono' ? 'mono' : el.huruf || (uk >= ux(54) ? 'tampil' : 'ui'));
  const berat = P.berat || (el.huruf === 'mono' ? 500 : uk >= ux(54) ? G.berat.tampil : G.berat.ui);
  const dasar = { keluarga: kel, berat, mono: el.huruf === 'mono', serif: el.huruf === 'serif' };
  const maks = P._w > 0 ? P._w : (P._bw || W) * .88;
  const kunciS = [P.teks, uk, maks, berat, P.beratAksen, tr, el.huruf].join('¦');
  if (el._susun && el._susunKunci === kunciS) return el._susun;
  const spasi = ukurPotong(c, ' ', hurufCSS(dasar, uk), tr);
  const baris = []; let br = { kata: [], w: 0 };
  for (const k of tokenTeks(P.teks)) {
    if (k.pisah) { baris.push(br); br = { kata: [], w: 0 }; continue; }
    const potong = k.potong.map(p => { const f = Object.assign({}, dasar, p.f); if (p.f.serif) f.mono = false; if (p.f.aksen && P.beratAksen) f.berat = P.beratAksen; const css = hurufCSS(f, uk); return { s: p.s, f, css, w: ukurPotong(c, p.s, css, f.serif ? 0 : tr) }; });
    const kw = potong.reduce((a, p) => a + p.w, 0);
    if (br.kata.length && br.w + spasi + kw > maks) { baris.push(br); br = { kata: [], w: 0 }; }
    if (br.kata.length) br.w += spasi;
    br.kata.push({ potong, x: br.w, w: kw }); br.w += kw;
  }
  baris.push(br);
  const tb = uk * (P.jarakBaris ?? (uk >= ux(80) ? 1.02 : 1.18));
  const lebar = Math.max(...baris.map(b => b.w), 1), tinggi = tb * baris.length;
  let i = 0; baris.forEach((b, j) => { b.y = j * tb; b.kata.forEach(k => (k.i = i++)); });
  el._susun = { baris, lebar, tinggi, uk, tb, tr, spasi, jumlah: i, maks }; el._susunKunci = kunciS;
  return el._susun;
}
/** waktu muncul tiap kata (detik lokal): ikut narasi ('L03') atau stagger */
function waktuKata(el, S) {
  if (el._waktuKata && el._waktuKata.n === S.jumlah) return el._waktuKata.t;
  const t = [], st = el.stagger ?? (S.jumlah > 8 ? .04 : .06), tunda = (el.masuk && el.masuk.tunda) || 0;
  if (el.ikut && SUARA) {
    const b = (SUARA.baris || []).find(x => x.id === el.ikut);
    const ks = b ? KATA.filter(k => k[0] >= b.mulai - .05 && k[0] < b.mulai + b.durasi + .05) : [];
    for (let i = 0; i < S.jumlah; i++) t.push(ks[i] ? ks[i][0] - el._dari - .04 : (t[i - 1] ?? 0) + st);
  } else for (let i = 0; i < S.jumlah; i++) t.push(tunda + i * st);
  el._waktuKata = { n: S.jumlah, t }; return t;
}
/** gambar teks di (0,0) = titik jangkar; rata 'tengah' | 'kiri' | 'kanan' */
function gambarTeks(c, el, P, lt, sisa) {
  const S = susunTeks(c, el, P), rata = P.rata || el.rata || 'tengah', masuk = jenisMasuk(el, 'naik'), keluar = jenisKeluar(el);
  const wk = waktuKata(el, S), lamaM = (el.masuk && el.masuk.lama) || .62, oy = -S.tinggi / 2;
  const warnaDasar = warna(P.warna, 'teks');
  if (P.latar) { // kotak di belakang teks (mis. judul di atas video): muncul bersama kata pertama
    const pad = S.uk * .38, x0 = (rata === 'kiri' ? 0 : rata === 'kanan' ? -S.lebar : -S.lebar / 2) - pad, k0 = jepit((lt - (wk[0] || 0)) / .25);
    c.save(); c.globalAlpha *= E.outCubic(k0); kotakBulat(c, x0, oy - pad * .55, S.lebar + pad * 2, S.tinggi + pad * 1.1, S.uk * .32); c.fillStyle = warna(P.latar === true ? 'gelap' : P.latar); c.fill(); c.restore();
    el._latarDi = warna(P.latar === true ? 'gelap' : P.latar);
  }
  const lamaK = (el.keluar && el.keluar.lama) || .35, kel = keluar && sisa < lamaK ? 1 - sisa / lamaK : 0;
  // ketik: huruf demi huruf dengan jeda alami + caret tegas
  let nKetik = Infinity, posCaret = null;
  if (masuk === 'ketik') nKetik = hurufTerketik(el, lt, S);
  let hitung = 0;
  for (const b of S.baris) {
    const bx = rata === 'kiri' ? 0 : rata === 'kanan' ? -b.w : -b.w / 2, by = oy + b.y;
    // gradienAksen: kata *aksen* di satu baris diisi satu gradien mendatar (seperti background-clip: text di web)
    let gA = null;
    if (el.gradienAksen) {
      let a0 = Infinity, a1 = -Infinity;
      for (const k of b.kata) if (k.potong.some(p => p.f.aksen)) { a0 = Math.min(a0, bx + k.x); a1 = Math.max(a1, bx + k.x + k.w); }
      if (a1 > a0) { gA = c.createLinearGradient(a0, 0, a1, 0); isiGradien(gA, el.gradienAksen); }
    }
    for (const k of b.kata) {
      const t0 = wk[k.i]; let p = 1, dy = 0, a = 1, sk = 1, blur = 0;
      if (masuk === 'naik' || masuk === 'kata' || masuk === 'huruf') {
        p = jepit((lt - t0) / lamaM); const e = 1 - Math.exp(-p * 7.5) * (1 - p * .2); // ease-out eksponensial (sudah bergerak saat masuk)
        if (masuk === 'naik') dy = (1 - Math.min(1, e)) * S.tb * 1.05;
        else if (masuk === 'kata') { a = jepit(p * 4); sk = .86 + .14 * pegas((lt - t0), 'pegas'); }
      } else if (masuk === 'pudar') a = jepit((lt - t0) / .4);
      else if (masuk === 'blur') { p = jepit((lt - t0) / .5); a = p; blur = (1 - E.outCubic(p)) * 14; }
      else if (masuk === 'lebar') { p = E.outExpo(jepit((lt - (wk[0] || 0)) / .9)); a = jepit(p * 2); }
      if (lt < t0 && masuk !== 'ketik' && masuk !== 'tidak' && masuk !== 'acak' && masuk !== 'lebar') continue;
      if (kel > 0) { if (keluar === 'turun') dy += E.inExpo(kel) * S.tb * 1.05; else if (keluar === 'naik') dy -= E.inExpo(kel) * S.tb * 1.05; else a *= 1 - kel; }
      c.save();
      if (masuk === 'naik' || keluar === 'turun' || keluar === 'naik') { c.beginPath(); c.rect(bx + k.x - S.uk * .1, by - S.uk * .05, k.w + S.uk * .3, S.tb * 1.02); c.clip(); }
      c.globalAlpha *= a; if (blur > .3) c.filter = `blur(${blur * U}px)`;
      let x = bx + k.x;
      if (masuk === 'lebar') x = bx + k.x + (k.x + k.w / 2 - b.w / 2) * (1 - p) * .35;
      const ty = by + dy + S.tb * .5;
      if (sk !== 1) { c.translate(x + k.w / 2, ty); c.scale(sk, sk); c.translate(-(x + k.w / 2), -ty); }
      for (const pt of k.potong) {
        let s = pt.s;
        if (masuk === 'ketik') { const sisaH = nKetik - hitung; if (sisaH <= 0) { s = ''; } else if (sisaH < s.length) s = s.slice(0, sisaH); hitung += pt.s.length; }
        if (masuk === 'acak') s = hurufAcak(s, lt, k.i, el);
        const tr = pt.f.serif ? 0 : S.tr, w = s === pt.s ? pt.w : ukurPotong(c, s, pt.css, tr);
        if (pt.f.stabilo && s) { // sapuan stabilo dari kiri ke kanan sesudah kata muncul
          const ps = E.outExpo(jepit((lt - t0 - .12) / .45)); c.fillStyle = warna(el.stabilo, 'aksen');
          c.fillRect(x - S.uk * .06, ty - S.uk * .52, (pt.w + S.uk * .12) * ps, S.uk * 1.0);
        }
        c.font = pt.css; c.letterSpacing = tr + 'px'; c.textBaseline = 'middle'; c.textAlign = 'left';
        let wt = warnaDasar; if (pt.f.aksen) wt = gA || warna(el.warnaAksen, 'aksen'); if (pt.f.redup) wt = warna('redup'); if (pt.f.stabilo) wt = kontras(warna(el.stabilo, 'aksen'), warnaDasar) >= 3 ? warnaDasar : (LATAR_TERANG ? '#ffffff' : G.gelap);
        c.fillStyle = wt;
        if (s) c.fillText(s, x, ty + (pt.f.serif ? S.uk * .02 : 0));
        if (masuk === 'ketik' && s) posCaret = [x + w + S.uk * .04, ty]; // caret di ujung huruf terakhir yang tampak
        x += pt.w;
      }
      c.restore();
    }
  }
  if (masuk === 'ketik' && el.caret !== false && lt < (el._sampai - el._dari) - .05) {
    const [cx, cy] = posCaret || [rata === 'kiri' ? 0 : -S.baris[0].w / 2, oy + S.tb * .5];
    c.fillStyle = warna(el.warnaCaret, 'aksen'); c.fillRect(cx, cy - S.uk * .5, Math.max(2 * U, S.uk * .07), S.uk);
  }
  catatTeks(c, el, P, S, rata, oy, warnaDasar);
}
/** jumlah huruf yang sudah terketik pada lt: ±cps huruf/dtk, jeda kecil tiap 2–3 huruf, jeda panjang sesudah tanda baca */
function hurufTerketik(el, lt, S) {
  if (!el._ketik) {
    const teks = teksPolos(el.teks).replace(/\s+/g, ''), cps = (el.masuk && el.masuk.cps) || el.cps || 18, tunda = (el.masuk && el.masuk.tunda) || 0;
    const t = []; let w0 = tunda, polos = teksPolos(el.teks);
    let j = 0; for (let i = 0; i < polos.length; i++) { const ch = polos[i]; if (ch === ' ') { w0 += 1.4 / cps; continue; } w0 += (1 / cps) * (.75 + acak(i * 7 + 3) * .5); if (/[,.!?:;…]/.test(ch)) w0 += 5 / cps; t[j++] = w0; }
    el._ketik = t; el._ketikSelesai = w0; void teks;
  }
  let n = 0; while (n < el._ketik.length && el._ketik[n] <= lt) n++;
  return n;
}
const SET_ACAK = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&@$';
function hurufAcak(s, lt, i, el) {
  const t0 = ((el.masuk && el.masuk.tunda) || 0) + i * .05, langkah = Math.floor(lt * 24);
  return [...s].map((ch, j) => { const kunci = t0 + .22 + j * .035; if (lt >= kunci) return ch; if (lt < t0) return ''; return SET_ACAK[Math.floor(acak(langkah * 31 + j * 7 + i * 13) * SET_ACAK.length)]; }).join('');
}
/** catat kotak teks (ruang layar) untuk cek: terpotong, zona aman, ukuran, kontras */
function catatTeks(c, el, P, S, rata, oy, wt) {
  if (!REG.aktif) return;
  const m = c.getTransform(), x0 = rata === 'kiri' ? 0 : rata === 'kanan' ? -S.lebar : -S.lebar / 2;
  const sudut = [[x0, oy], [x0 + S.lebar, oy], [x0, oy + S.tinggi], [x0 + S.lebar, oy + S.tinggi]].map(([x, y]) => m.transformPoint(new DOMPoint(x, y)));
  const xs = sudut.map(p => p.x / SK), ys = sudut.map(p => p.y / SK), skala = Math.hypot(m.a, m.b) / SK;
  REG.teks.push({ id: el.id || el.jenis, s: teksPolos(P.teks).slice(0, 40), x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys), uk: S.uk * skala / U, warna: wt, latar: el._latarDi || G.latar, alfa: c.globalAlpha, zona: el.bebasZona !== true });
}
