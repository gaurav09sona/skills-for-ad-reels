
/* ============================================================= UI PRODUK (kartu, jendela, HP, kursor, isian, chat, …) */
/* Angka dari bedah: kartu radius 28 + garis rambut 1 px; HP 430×932 bezel 11 px status 9:41; kursor mengecil 15 % saat
   ditekan (3 bingkai), cincin aksen saat klik, mengunci ke posisi elemen yang dituju (live); ketik ±18 huruf/dtk dengan
   jeda alami, caret tegas tanpa kedip; pegas kotak overshoot ±2,5 %; toggle/tab dengan dua tepi berpegas (tampak cair). */
const MC = document.createElement('canvas').getContext('2d');
const lebarTeks = (s, uk, huruf = 'ui', berat = 500) => { const f = huruf === 'mono' ? { mono: true, berat } : { keluarga: keluarga(huruf), berat }; return ukurPotong(MC, s, hurufCSS(f, ux(uk)), (huruf === 'mono' ? .02 : -.01) * ux(uk)) / U; };
/** kedalaman tekan 0..1 dari daftar waktu tekan (turun 0,1 dtk, kembali berpegas) */
function tekanan(lt, daftar) { let d = 0; for (const t of daftar || []) { const x = lt - t; if (x < 0) continue; d = Math.max(d, x < .1 ? x / .1 : 1 - pegas(x - .1, 'pegas')); } return jepit(d); }
const waktuLokal = (el, v) => (typeof v === 'number' ? v : (w(v) ?? 0) - el._dari);
function kotakIsi(c, el, P, T, r) { if (!el.isi) return; c.save(); kotakBulat(c, -P._w / 2, -P._h / 2, P._w, P._h, r); c.clip(); gambarIsi(c, el, P, T); c.restore(); }

JENIS.kartu = {
  wadah: true, isiSendiri: true, masuk: 'pegas', lebar: () => 360, tinggi: () => 220,
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 28);
    bayangan(c, P.bayangan ?? G.bayangan, () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.fillStyle = warna(P.warna, 'kartu'); c.fill();
    if (P.garis !== false) { c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna(typeof P.garis === 'string' ? P.garis : 'kartuGaris'); c.stroke(); }
    kotakIsi(c, el, P, T, r);
  }
};
JENIS.jendela = {
  wadah: true, isiSendiri: true, masuk: 'pegas', lebar: () => 900, tinggi: () => 600,
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 22), bar = ux(52);
    bayangan(c, P.bayangan ?? Math.max(2, G.bayangan), () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.fillStyle = warna(P.warna, 'kartu'); c.fill();
    c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke();
    c.save(); kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.clip();
    c.fillStyle = campur(warna(P.warna, 'kartu'), LATAR_TERANG ? '#000000' : '#ffffff', .035); c.fillRect(-w0 / 2, -h0 / 2, w0, bar);
    c.fillStyle = warna('kartuGaris'); c.fillRect(-w0 / 2, -h0 / 2 + bar - 1, w0, Math.max(1, ux(1)));
    ['#ff5f57', '#febc2e', '#28c840'].forEach((wa, i) => { c.beginPath(); c.arc(-w0 / 2 + ux(26 + i * 22), -h0 / 2 + bar / 2, ux(7), 0, 6.2832); c.fillStyle = P.gaya === 'polos' ? warna('garis') : wa; c.fill(); });
    if (P.judul) teksSatu(c, P.judul, 0, -h0 / 2 + bar / 2, { uk: 22, berat: 500, warna: 'redup', rata: 'center' });
    if (el.isi) { c.save(); c.beginPath(); c.rect(-w0 / 2, -h0 / 2 + bar, w0, h0 - bar); c.clip(); gambarIsi(c, el, P, T, { x: -w0 / 2, y: -h0 / 2 + bar, w: w0, h: h0 - bar }); c.restore(); }
    c.restore();
  }
};
JENIS.peramban = {
  wadah: true, isiSendiri: true, masuk: 'pegas', lebar: () => 1000, tinggi: () => 640,
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 20), bar = ux(64);
    bayangan(c, P.bayangan ?? Math.max(2, G.bayangan), () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.fillStyle = warna(P.warna, 'kartu'); c.fill(); c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke();
    c.save(); kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.clip();
    c.fillStyle = campur(warna(P.warna, 'kartu'), LATAR_TERANG ? '#000000' : '#ffffff', .04); c.fillRect(-w0 / 2, -h0 / 2, w0, bar);
    ['#ff5f57', '#febc2e', '#28c840'].forEach((wa, i) => { c.beginPath(); c.arc(-w0 / 2 + ux(28 + i * 22), -h0 / 2 + bar / 2, ux(7), 0, 6.2832); c.fillStyle = wa; c.fill(); });
    const uw = Math.min(w0 * .5, ux(520)); kotakBulat(c, -uw / 2, -h0 / 2 + ux(14), uw, bar - ux(28), ux(18)); c.fillStyle = warna(P.warna, 'kartu'); c.fill(); c.strokeStyle = warna('kartuGaris'); c.stroke();
    if (P.url) teksSatu(c, P.url, 0, -h0 / 2 + bar / 2, { uk: 20, berat: 500, warna: 'redup', rata: 'center' });
    if (el.isi) { c.save(); c.beginPath(); c.rect(-w0 / 2, -h0 / 2 + bar, w0, h0 - bar); c.clip(); c.translate(0, -ux(nilai(el, 'gulir', lt, 0))); gambarIsi(c, el, P, T, { x: -w0 / 2, y: -h0 / 2 + bar, w: w0, h: h0 - bar }); c.restore(); }
    c.restore();
  }
};
JENIS.hp = {
  wadah: true, isiSendiri: true, masuk: 'pegas', lebar: () => 430, tinggi: (P, w0) => w0 * 2.167,
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, r = w0 * .16, bz = ux(P.bezel ?? 11), rl = r - bz;
    bayangan(c, P.bayangan ?? 3, () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.fillStyle = warna(P.bingkai, '#0b0b0c'); c.fill();
    const sx = -w0 / 2 + bz, sy = -h0 / 2 + bz, sw = w0 - bz * 2, sh = h0 - bz * 2;
    c.save(); kotakBulat(c, sx, sy, sw, sh, rl); c.clip();
    c.fillStyle = warna(P.layar, LATAR_TERANG ? '#ffffff' : '#000000'); c.fillRect(sx, sy, sw, sh);
    const gulir = ux(nilai(el, 'gulir', lt, 0));
    if (el.isi) { c.save(); c.translate(0, -gulir); gambarIsi(c, el, P, T, { x: sx, y: sy, w: sw, h: sh }); c.restore(); }
    if (P.status !== false) { // status bar 9:41 + pulau
      const gelapLayar = luma(warna(P.layar, LATAR_TERANG ? '#ffffff' : '#000000')) < .4, tw = gelapLayar ? '#ffffff' : '#000000';
      teksSatu(c, P.jam || '9:41', sx + sw * .16, sy + ux(30), { uk: 19, berat: 600, warna: tw, rata: 'center' });
      c.fillStyle = tw; for (let i = 0; i < 4; i++) c.fillRect(sx + sw * .74 + ux(i * 5.5), sy + ux(34) - ux(4 + i * 2.5), ux(3.5), ux(4 + i * 2.5));
      kotakBulat(c, sx + sw * .84, sy + ux(23), ux(26), ux(13), ux(4)); c.lineWidth = ux(1.4); c.strokeStyle = tw; c.stroke(); c.fillRect(sx + sw * .84 + ux(2.5), sy + ux(25.5), ux(18), ux(8));
    }
    if (P.pulau !== false) { const pw = ux(nilai(el, 'lebarPulau', lt, 118)), ph = ux(nilai(el, 'tinggiPulau', lt, 34)); kotakBulat(c, -pw / 2, sy + ux(12), pw, ph, Math.min(ph / 2, ux(22))); c.fillStyle = '#000000'; c.fill(); }
    c.restore();
  }
};
JENIS.pil = {
  masuk: 'pegas',
  lebar: P => (P.ikon ? (P.teks ? 64 : 0) + 40 : 0) + (P.teks ? lebarTeks(teksPolos(P.teks), P.ukuran || 28, 'ui', P.berat || 600) + 64 : 64),
  tinggi: P => (P.ukuran || 28) * 2.3,
  gambar(c, el, P, lt) {
    const d = tekanan(lt, (el.tekan || []).map(v => waktuLokal(el, v))); if (d) c.scale(1 - d * .06, 1 - d * .06);
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 999), penuh = P.gaya !== 'garis', wl = warna(P.warna, 'gelap');
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r);
    if (penuh) { c.fillStyle = wl; c.fill(); } else { c.lineWidth = ux(P.tebal || 2); c.strokeStyle = wl; c.stroke(); }
    const tw = P.warnaTeks ? warna(P.warnaTeks) : penuh ? (kontras(wl, '#ffffff') >= kontras(wl, '#111111') ? '#ffffff' : '#111111') : wl;
    let x = 0; const uk = P.ukuran || 28;
    if (P.ikon && P.teks) { const tl = lebarTeks(teksPolos(P.teks), uk, 'ui', P.berat || 600); x = -tl / 2 * U - ux(20); gambarIkon(c, P.ikon, x, 0, ux(uk * 1.1), tw, 2.2); x += ux(28); teksSatu(c, teksPolos(P.teks), x, ux(1), { uk, berat: P.berat || 600, warna: tw, rata: 'left' }); }
    else if (P.ikon) gambarIkon(c, P.ikon, 0, 0, ux(uk * 1.2), tw, 2.2);
    else if (P.teks) teksSatu(c, teksPolos(P.teks), 0, ux(1), { uk, berat: P.berat || 600, warna: tw, rata: 'center' });
    if (P.teks && REG.aktif) catatKotakTeks(c, teksPolos(P.teks), lebarTeks(teksPolos(P.teks), uk, 'ui', P.berat || 600) * U, ux(uk * 1.2), uk, tw, penuh ? wl : (el._latarDi || G.latar)); // kotak teksnya saja, bukan pil
  },
  peristiwa(el) { (el.tekan || []).forEach(v => peristiwa(el._dari + waktuLokal(el, v), 'klik', .7)); }
};
JENIS.tombol = JENIS.pil;
function catatKotakTeks(c, s, w0, h0, uk, wt, latar) {
  const m = c.getTransform(), a = m.transformPoint(new DOMPoint(-w0 / 2, -h0 / 2)), b = m.transformPoint(new DOMPoint(w0 / 2, h0 / 2));
  REG.teks.push({ s: s.slice(0, 40), x0: Math.min(a.x, b.x) / SK, x1: Math.max(a.x, b.x) / SK, y0: Math.min(a.y, b.y) / SK, y1: Math.max(a.y, b.y) / SK, uk: uk * Math.hypot(m.a, m.b) / SK, warna: wt, latar, alfa: c.globalAlpha, zona: true });
}
/** kursor: jalur [[t, x, y] | [t, 'idElemen']], klik [t…], tahan [[t0, t1]] (seret), gaya 'mac' | 'titik' */
JENIS.kursor = {
  masuk: 'tidak',
  gambar(c, el, P, lt) {
    const titik = (el.jalur || [[0, .5, .5]]).map(j => { const t = waktuLokal(el, j[0]); if (typeof j[1] === 'string') { const r = REG.pos[j[1]]; if (!r) return [t, 0, 0]; const inv = c.getTransform().inverse(), q = inv.transformPoint(new DOMPoint((r.x + (j[2] || 0) * r.w) * SK, (r.y + (j[3] || 0) * r.h) * SK)); return [t, q.x, q.y, true]; } return [t, posisi(j[1], P._bw) - P._bw / 2 - (P.x !== undefined ? posisi(P.x, P._bw) - P._bw / 2 : 0), posisi(j[2], P._bh) - P._bh / 2 - (P.y !== undefined ? posisi(P.y, P._bh) - P._bh / 2 : 0)]; });
    let x = titik[0][1], y = titik[0][2], arah = 0;
    for (let i = 1; i < titik.length; i++) {
      const [t0, x0, y0] = titik[i - 1], [t1, x1, y1] = titik[i], lama = Math.max(.25, Math.min(.9, Math.hypot(x1 - x0, y1 - y0) / ux(1400) + .35));
      if (lt >= t1 - lama) {
        const k = E.inOutCubic(jepit((lt - (t1 - lama)) / lama)), nx = -(y1 - y0) * .08, ny = (x1 - x0) * .08, s = Math.sin(k * Math.PI);
        x = lerp(x0, x1, k) + nx * s; y = lerp(y0, y1, k) + ny * s; if (k > 0 && k < 1) arah = jepit((x1 - x0) / ux(900), -1, 1) * 8;
      }
    }
    const klik = (el.klik || []).map(v => waktuLokal(el, v)), d = tekanan(lt, klik), sk = ux(P.ukuran || 1) * (1 - d * .15);
    for (const t of klik) { const q = lt - t; if (q >= 0 && q < .45) { c.beginPath(); c.arc(x, y, ux(10 + 46 * E.outExpo(q / .45)), 0, 6.2832); c.lineWidth = ux(3); c.strokeStyle = alfa(warna(P.warna, 'aksen'), .85 * (1 - q / .45)); c.stroke(); } }
    c.save(); c.translate(x, y); c.rotate(arah * Math.PI / 180); c.scale(sk, sk);
    if (P.gaya === 'titik') { c.beginPath(); c.arc(0, 0, 14, 0, 6.2832); c.fillStyle = alfa(warna(P.warna, 'aksen'), .25); c.fill(); c.beginPath(); c.arc(0, 0, 7, 0, 6.2832); c.fillStyle = warna(P.warna, 'aksen'); c.fill(); }
    else {
      const p = new Path2D('M0 0 L0 33 L8 25.5 L13.5 38 L19 35.6 L13.6 23.4 L24 23.4 Z');
      c.shadowColor = 'rgba(0,0,0,.25)'; c.shadowBlur = 8 * SK * U; c.shadowOffsetY = 2 * SK * U;
      c.fillStyle = '#ffffff'; c.fill(p); c.shadowColor = 'transparent'; c.lineWidth = 2.2; c.lineJoin = 'round'; c.strokeStyle = '#111111'; c.stroke(p);
    }
    c.restore();
  },
  peristiwa(el) { (el.klik || []).forEach(v => peristiwa(el._dari + waktuLokal(el, v), 'klik', .8)); }
};
/** isian / composer: teks diketik, placeholder, tombol kirim, pendar AI (satu-satunya glow bawaan) */
JENIS.isian = {
  masuk: 'pegas', lebar: () => 760, tinggi: () => 132,
  gambar(c, el, P, lt, sisa, T) {
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 30);
    if (P.pendar) { // conic gradient berputar yang diblur di belakang kotak
      c.save(); const g = c.createConicGradient(lt * 1.6, 0, 0); ['#ff6ad5', '#ff9a3c', '#c6ff4f', '#4fe3ff', '#8b6bff', '#ff6ad5'].forEach((wa, i) => g.addColorStop(i / 5, wa));
      c.filter = `blur(${ux(22) * SK}px)`; c.globalAlpha *= .85 * jepit(lt / .4); kotakBulat(c, -w0 / 2 - ux(6), -h0 / 2 - ux(6), w0 + ux(12), h0 + ux(12), r + ux(6)); c.fillStyle = g; c.fill(); c.restore();
    }
    bayangan(c, P.bayangan ?? G.bayangan, () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.fillStyle = warna(P.warna, 'kartu'); c.fill(); c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke();
    const pad = ux(30), uk = P.ukuran || 30;
    if (!el._teksEl) el._teksEl = { jenis: 'teks', teks: el.teks || '', huruf: 'ui', rata: 'kiri', masuk: { jenis: 'ketik', tunda: (el.ketik && el.ketik.tunda) || .2, cps: (el.ketik && el.ketik.cps) || 18 }, caret: true };
    const te = el._teksEl; te._dari = el._dari; te._sampai = el._sampai;
    if (!el.teks || hurufTerketik(te, lt, null) === 0) { if (P.placeholder) teksSatu(c, P.placeholder, -w0 / 2 + pad, -h0 / 2 + pad + ux(uk * .55), { uk, berat: 400, warna: 'redup', rata: 'left' }); }
    if (el.teks) { c.save(); c.translate(-w0 / 2 + pad, -h0 / 2 + pad + ux(uk * .6)); gambarTeks(c, te, { teks: el.teks, ukuran: uk, berat: 450, warna: P.warnaTeks || 'teks', _w: w0 - pad * 2 - ux(80), _bw: w0 }, lt, sisa); c.restore(); }
    if (P.tombol !== false) {
      const kirim = el.kirim !== undefined ? [waktuLokal(el, el.kirim)] : [], d = tekanan(lt, kirim), br = ux(26);
      c.save(); c.translate(w0 / 2 - pad - br, h0 / 2 - pad * .7 - br); c.scale(1 - d * .12, 1 - d * .12);
      c.beginPath(); c.arc(0, 0, br, 0, 6.2832); c.fillStyle = warna(P.warnaTombol, 'aksen'); c.fill(); gambarIkon(c, 'panah-atas', 0, 0, br * 1.1, '#ffffff', 2.6); c.restore();
    }
  },
  peristiwa(el) { if (el.teks) { const k = el.ketik || {}; peristiwa(el._dari + (k.tunda || .2), 'ketik', .5, { lama: teksPolos(el.teks).length / (k.cps || 18) }); } if (el.kirim !== undefined) peristiwa(el._dari + waktuLokal(el, el.kirim), 'pop', .8); }
};
/** chat: pesan [{dari:'saya'|'dia', teks, t}], bubble naik berpegas, pesan lama terdorong ke atas */
JENIS.chat = {
  masuk: 'tidak', lebar: () => 720, tinggi: () => 900,
  gambar(c, el, P, lt) {
    const w0 = P._w, h0 = P._h, uk = P.ukuran || 30, maksW = w0 * .74, pad = ux(22), jarak = ux(16);
    const ps = (el.pesan || []).map(p => { const t = waktuLokal(el, p.t ?? 0); if (!p._kata) p._kata = susunSederhana(teksPolos(p.teks), uk, maksW / U - 44); return Object.assign({ tl: t }, p); });
    const tinggiBub = ps.map(p => ux(p._kata.length * uk * 1.3) + pad * 1.4);
    // susun dari bawah: pesan terbaru di bawah, pesan lama terdorong naik sebanding pegas pesan yang lebih baru
    let bawah = h0 / 2;
    for (let i = ps.length - 1; i >= 0; i--) {
      const p = ps[i], hB = tinggiBub[i]; if (lt < p.tl) continue;
      const k = pegas(lt - p.tl, 'sedang'), saya = p.dari !== 'dia';
      const lebarB = Math.min(maksW, Math.max(...p._kata.map(s => lebarTeks(s, uk, 'ui', 450))) * U + pad * 2);
      const x0 = saya ? w0 / 2 - lebarB : -w0 / 2, y0 = bawah - hB;
      c.save(); c.globalAlpha *= jepit((lt - p.tl) / .12); c.translate(0, (1 - k) * ux(40));
      kotakBulat(c, x0, y0, lebarB, hB, ux(26)); c.fillStyle = saya ? warna(P.warnaSaya, 'aksen') : warna(P.warnaDia, 'kartu'); c.fill();
      if (!saya) { c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke(); }
      const tw = saya ? (kontras(warna(P.warnaSaya, 'aksen'), '#ffffff') >= 3 ? '#ffffff' : '#111111') : warna('teks');
      p._kata.forEach((s, j) => teksSatu(c, s, x0 + pad, y0 + pad * .7 + ux(uk * (.65 + j * 1.3)), { uk, berat: 450, warna: tw, rata: 'left' }));
      c.restore();
      bawah -= (hB + jarak) * k;
    }
  },
  peristiwa(el) { (el.pesan || []).forEach(p => peristiwa(el._dari + waktuLokal(el, p.t ?? 0), p.dari === 'dia' ? 'notif' : 'pop', .55)); }
};
/** bungkus sederhana untuk bubble/daftar (tanpa markah) */
function susunSederhana(s, uk, maks) { const out = []; let br = ''; for (const k of String(s).split(/\s+/)) { const coba = br ? br + ' ' + k : k; if (br && lebarTeks(coba, uk, 'ui', 450) > maks) { out.push(br); br = k; } else br = coba; } if (br) out.push(br); return out.length ? out : ['']; }
/** notifikasi / toast: turun dari atas berpegas */
JENIS.notif = {
  masuk: 'turun', lebar: () => 760, tinggi: () => 150,
  gambar(c, el, P) {
    const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 30);
    bayangan(c, 2, () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, r); c.fillStyle = warna(P.warna, 'kartu'); c.fill(); c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke();
    const ik = ux(68); kotakBulat(c, -w0 / 2 + ux(26), -ik / 2, ik, ik, ux(16)); c.fillStyle = warna(P.warnaIkon, 'aksen'); c.fill(); gambarIkon(c, P.ikon || 'lonceng', -w0 / 2 + ux(26) + ik / 2, 0, ik * .55, '#ffffff', 2.2);
    const x = -w0 / 2 + ux(26) + ik + ux(22);
    // jarak baris ikut tinggi kartu (kartu boleh diubah lebih pendek tanpa label menumpuk)
    if (P.app) teksSatu(c, P.app.toUpperCase(), x, -h0 * .3, { uk: 17, berat: 600, huruf: 'mono', warna: 'redup', rata: 'left' });
    teksSatu(c, teksPolos(P.judul || ''), x, P.app ? -h0 * .015 : -h0 * .12, { uk: 28, berat: 650, warna: 'teks', rata: 'left' });
    if (P.teks) teksSatu(c, teksPolos(P.teks), x, P.app ? h0 * .27 : h0 * .17, { uk: 24, berat: 450, warna: 'redup', rata: 'left' });
    if (REG.aktif) catatKotakTeks(c, teksPolos(P.judul || ''), w0, h0, 28, warna('teks'), warna(P.warna, 'kartu'));
  },
  peristiwa(el) { peristiwa(el._dari, 'notif', .6); }
};
/** toggle: nyala [[t, true/false]] — dua tepi knob berpegas beda (meregang cair) */
JENIS.toggle = {
  masuk: 'pegas', lebar: () => 128, tinggi: () => 76,
  gambar(c, el, P, lt) {
    const w0 = P._w, h0 = P._h, pad = h0 * .09, kn = h0 - pad * 2, jalur = w0 - pad * 2 - kn;
    let kiri = el.awal ? 1 : 0, kanan = kiri, sas = kiri;
    for (const [tv, v] of el.nyala || []) { // tepi depan cepat, tepi belakang menyusul → knob meregang lalu kembali bulat
      const t = waktuLokal(el, tv), x = lt - t, s = v ? 1 : 0; if (x < 0 || s === sas) continue;
      const kanan_ = s > sas; kiri += (s - sas) * pegas(x, kanan_ ? 'pegas' : 'cepat'); kanan += (s - sas) * pegas(x, kanan_ ? 'cepat' : 'pegas'); sas = s;
    }
    const tm = (kiri + kanan) / 2;
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, h0 / 2); c.fillStyle = campur(warna('garis'), warna(P.warna, 'aksen'), jepit(tm)); c.fill();
    const x0 = -w0 / 2 + pad + jalur * Math.min(kiri, kanan), x1 = -w0 / 2 + pad + jalur * Math.max(kiri, kanan) + kn;
    kotakBulat(c, x0, -kn / 2, x1 - x0, kn, kn / 2); c.shadowColor = 'rgba(0,0,0,.2)'; c.shadowBlur = ux(6) * SK; c.shadowOffsetY = ux(2) * SK; c.fillStyle = '#ffffff'; c.fill(); c.shadowColor = 'transparent';
  },
  peristiwa(el) { (el.nyala || []).forEach(([t]) => peristiwa(el._dari + waktuLokal(el, t), 'klik', .6)); }
};
/** slider: nilai [[t, 0–100]] + gelembung angka yang menempel di knob */
JENIS.slider = {
  masuk: 'pegas', lebar: () => 620, tinggi: () => 90,
  gambar(c, el, P, lt) {
    const w0 = P._w, tb = ux(10), kn = ux(40);
    let v = el.awal ?? 0, sas = v; for (const [tv, n] of el.nilai || []) { const t = waktuLokal(el, tv); if (lt < t) continue; v += (n - sas) * pegas(lt - t, 'halus'); sas = n; }
    const p = jepit(v / 100), x = -w0 / 2 + w0 * p;
    kotakBulat(c, -w0 / 2, -tb / 2, w0, tb, tb / 2); c.fillStyle = warna('garis'); c.fill();
    kotakBulat(c, -w0 / 2, -tb / 2, w0 * p, tb, tb / 2); c.fillStyle = warna(P.warna, 'aksen'); c.fill();
    c.beginPath(); c.arc(x, 0, kn / 2, 0, 6.2832); c.shadowColor = 'rgba(0,0,0,.22)'; c.shadowBlur = ux(8) * SK; c.shadowOffsetY = ux(2) * SK; c.fillStyle = '#ffffff'; c.fill(); c.shadowColor = 'transparent';
    if (P.gelembung !== false) { const s = Math.round(v) + (P.satuan || ''), bw = ux(lebarTeks(s, 24, 'mono', 600) + 30); kotakBulat(c, x - bw / 2, -ux(78), bw, ux(44), ux(22)); c.fillStyle = warna('gelap'); c.fill(); teksSatu(c, s, x, -ux(56), { uk: 24, berat: 600, huruf: 'mono', warna: '#ffffff', rata: 'center' }); }
  }
};
/** tab: item ['A','B'], aktif [[t, i]] — indikator pil dengan dua tepi berpegas */
JENIS.tab = {
  masuk: 'pegas', lebar: P => (P.item || []).reduce((a, s) => a + lebarTeks(s, P.ukuran || 26, 'ui', 600) + 56, 16), tinggi: P => (P.ukuran || 26) * 2.6,
  gambar(c, el, P, lt) {
    const w0 = P._w, h0 = P._h, uk = P.ukuran || 26, item = P.item || [], pad = ux(8);
    const lebar = item.map(s => ux(lebarTeks(s, uk, 'ui', 600) + 56)), kiriX = []; let acc = -w0 / 2 + pad; lebar.forEach(lw => { kiriX.push(acc); acc += lw; });
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, h0 / 2); c.fillStyle = campur(warna('kartu'), LATAR_TERANG ? '#000000' : '#ffffff', .05); c.fill(); c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke();
    let i0 = el.awal || 0, L = kiriX[i0] ?? 0, R = L + (lebar[i0] ?? 0), sasL = L, sasR = R;
    for (const [tv, i] of el.aktif || []) { const t = waktuLokal(el, tv), x = lt - t; if (x < 0) continue; const nL = kiriX[i], nR = nL + lebar[i], kanan = nL > sasL; L += (nL - sasL) * pegas(x, kanan ? 'pegas' : 'cepat'); R += (nR - sasR) * pegas(x, kanan ? 'cepat' : 'pegas'); sasL = nL; sasR = nR; }
    kotakBulat(c, L, -h0 / 2 + pad, R - L, h0 - pad * 2, (h0 - pad * 2) / 2); c.fillStyle = warna(P.warna, 'gelap'); c.fill();
    item.forEach((s, i) => { const cx = kiriX[i] + lebar[i] / 2, aktif = cx > L && cx < R; teksSatu(c, s, cx, ux(1), { uk, berat: 600, warna: aktif ? (kontras(warna(P.warna, 'gelap'), '#ffffff') > 3 ? '#ffffff' : '#111111') : 'redup', rata: 'center' }); });
  },
  peristiwa(el) { (el.aktif || []).forEach(([t]) => peristiwa(el._dari + waktuLokal(el, t), 'klik', .5)); }
};
/** pemuat: spinner yang berubah jadi centang di `selesai` */
JENIS.pemuat = {
  masuk: 'pegas', lebar: P => P.ukuran || 72, tinggi: P => P.ukuran || 72,
  gambar(c, el, P, lt) {
    const r = P._w / 2 - ux(3), sel = el.selesai !== undefined ? waktuLokal(el, el.selesai) : 1e9, wa = warna(P.warna, 'aksen');
    c.lineWidth = ux(5); c.lineCap = 'round';
    if (lt < sel) { const a = lt * 7; c.beginPath(); c.arc(0, 0, r, a, a + 4.2); c.strokeStyle = wa; c.stroke(); }
    else { const k = pegas(lt - sel, 'pegas'); c.beginPath(); c.arc(0, 0, r * (0.85 + .15 * k), 0, 6.2832); c.fillStyle = wa; c.fill(); const p = E.outExpo(jepit((lt - sel - .05) / .35)); gambarCentang(c, r * 1.1, '#ffffff', p, ux(6)); }
  },
  peristiwa(el) { if (el.selesai !== undefined) peristiwa(el._dari + waktuLokal(el, el.selesai), 'benar', .6); }
};
function gambarCentang(c, uk, wa, p, tebal) { const a = [-.42 * uk, .02 * uk], b = [-.12 * uk, .3 * uk], d = [.45 * uk, -.3 * uk], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(d[0] - b[0], d[1] - b[1]), L = (l1 + l2) * p; c.beginPath(); c.moveTo(...a); if (L <= l1) c.lineTo(a[0] + (b[0] - a[0]) * L / l1, a[1] + (b[1] - a[1]) * L / l1); else { c.lineTo(...b); const q = (L - l1) / l2; c.lineTo(b[0] + (d[0] - b[0]) * q, b[1] + (d[1] - b[1]) * q); } c.lineWidth = tebal; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = wa; c.stroke(); }
/** daftar: item (teks atau {teks, sub, ikon, t, centang}) muncul bergiliran; centang menggambar diri */
JENIS.daftar = {
  masuk: 'tidak', lebar: () => 760, tinggi: P => (P.item || []).length * ((P.ukuran || 32) * 2.4),
  gambar(c, el, P, lt) {
    const w0 = P._w, uk = P.ukuran || 32, tb = ux(uk * 2.4), item = P.item || [], y0 = -P._h / 2;
    item.forEach((it, i) => {
      const o = typeof it === 'string' ? { teks: it } : it, t = o.t !== undefined ? waktuLokal(el, o.t) : i * (el.stagger ?? .12);
      if (lt < t) return; const k = pegas(lt - t, 'sedang'), y = y0 + tb * i + tb / 2;
      c.save(); c.globalAlpha *= jepit((lt - t) / .14); c.translate(0, (1 - k) * ux(36));
      let x = -w0 / 2;
      if (P.gaya === 'kartu') { kotakBulat(c, -w0 / 2, y - tb * .42, w0, tb * .84, ux(20)); c.fillStyle = warna('kartu'); c.fill(); c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke(); x += ux(24); }
      const ct = o.centang !== undefined ? waktuLokal(el, o.centang) : (P.centang ? t + .25 : null);
      if (o.ikon || ct !== null) {
        const r = ux(uk * .62); c.beginPath(); c.arc(x + r, y, r, 0, 6.2832);
        if (ct !== null && lt >= ct) { c.fillStyle = warna(P.warna, 'aksen'); c.fill(); gambarCentang(c, r * 1.15, '#ffffff', E.outExpo(jepit((lt - ct) / .3)), ux(4)); }
        else if (o.ikon) { c.fillStyle = alfa(warna(P.warna, 'aksen'), .12); c.fill(); gambarIkon(c, o.ikon, x + r, y, r * 1.1, warna(P.warna, 'aksen'), 2); }
        else { c.lineWidth = ux(2.5); c.strokeStyle = warna('garis'); c.stroke(); }
        x += r * 2 + ux(22);
      }
      teksSatu(c, teksPolos(o.teks), x, o.sub ? y - ux(uk * .35) : y, { uk, berat: 550, warna: 'teks', rata: 'left' });
      if (o.sub) teksSatu(c, teksPolos(o.sub), x, y + ux(uk * .55), { uk: uk * .72, berat: 450, warna: 'redup', rata: 'left' });
      c.restore();
    });
  },
  peristiwa(el) { (el.item || []).forEach((it, i) => { const o = typeof it === 'string' ? {} : it, t = o.t !== undefined ? waktuLokal(el, o.t) : i * (el.stagger ?? .12); peristiwa(el._dari + t, 'tik', .4); if (o.centang !== undefined || el.centang) peristiwa(el._dari + (o.centang !== undefined ? waktuLokal(el, o.centang) : t + .25), 'klik', .4); }); }
};
/** putar: daftar berputar cepat (tak untuk dibaca) lalu mendarat pelan di satu item (slot machine) */
JENIS.putar = {
  masuk: 'pegas', lebar: () => 700, tinggi: P => (P.ukuran || 44) * 4.2,
  gambar(c, el, P, lt) {
    const item = P.item || [], uk = P.ukuran || 44, tb = ux(uk * 1.4), n = item.length, stop = P.berhenti ?? n - 1, lama = P.lama || 1.8;
    const putaran = (P.putaran ?? 2) * n + stop, posisiP = putaran * E.outQuart(jepit(lt / lama));
    c.save(); c.beginPath(); c.rect(-P._w / 2, -P._h / 2, P._w, P._h); c.clip();
    for (let d = -3; d <= 3; d++) {
      const idx = Math.floor(posisiP) + d, frak = posisiP - Math.floor(posisiP), y = (d - frak) * tb, jauh = Math.abs(y) / (P._h / 2);
      const s = item[((idx % n) + n) % n]; c.globalAlpha = jepit(1 - jauh * 1.1);
      teksSatu(c, teksPolos(s), 0, y, { uk, berat: 650, warna: Math.abs(y) < tb * .5 && lt >= lama ? 'aksen' : 'teks', rata: 'center', huruf: 'tampil' });
    }
    c.restore();
  },
  peristiwa(el) { peristiwa(el._dari, 'ketik', .35, { lama: (el.lama || 1.8) * .7 }); peristiwa(el._dari + (el.lama || 1.8), 'klik', .7); }
};
/** papan ketik: tombol menyala sesuai huruf yang sedang diketik oleh isian `ikut` */
JENIS.papanKetik = {
  masuk: 'naik', lebar: () => 760, tinggi: () => 300,
  gambar(c, el, P, lt, sisa, T) {
    const baris = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'], w0 = P._w, h0 = P._h, kw = w0 / 10.6, kh = h0 / 4.4;
    let aktif = ''; const sumber = ELEMEN_ID[el.ikut];
    if (sumber && sumber._teksEl) { const te = sumber._teksEl, n = hurufTerketik(te, T - sumber._dari, null), s = teksPolos(sumber.teks).replace(/\s+/g, ''); if (n > 0 && T - sumber._dari - te._ketik[n - 1] < .12) aktif = s[n - 1].toLowerCase(); }
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, ux(18)); c.fillStyle = LATAR_TERANG ? '#d6d8de' : '#2a2a2e'; c.fill();
    baris.forEach((b, j) => { const off = (10 - b.length) * kw / 2; [...b].forEach((ch, i) => { const x = -w0 / 2 + kw * .3 + off + i * kw * 1.0, y = -h0 / 2 + kh * .35 + j * kh * 1.08, on = ch === aktif; kotakBulat(c, x, y, kw * .88, kh * .9, ux(8)); c.fillStyle = on ? warna('aksen') : (LATAR_TERANG ? '#ffffff' : '#4a4a50'); c.fill(); teksSatu(c, ch, x + kw * .44, y + kh * .45, { uk: 26, berat: 500, warna: on ? '#ffffff' : (LATAR_TERANG ? '#111111' : '#ffffff'), rata: 'center' }); }); });
    kotakBulat(c, -w0 * .25, -h0 / 2 + kh * 3.6, w0 * .5, kh * .7, ux(8)); c.fillStyle = LATAR_TERANG ? '#ffffff' : '#4a4a50'; c.fill();
  }
};
