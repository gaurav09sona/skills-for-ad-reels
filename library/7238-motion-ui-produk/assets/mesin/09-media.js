
/* ============================================================= MEDIA MILIK PENGGUNA (foto, logo, klip) + KODE */
/* Aset pengguna ditanam lewat `rakit --gambar nama=berkas` dan `--klip nama=video.mp4`. Logo selalu berkas asli
   (tidak digambar ulang); tangkapan layar sebaiknya dipotong jadi komponen. Klip punya jam sendiri, jadi setiap bingkai
   ekspor menunggu video mencari ke waktunya (siapkanBingkai). */
const GAMBAR = {}, KLIP = {}, SEMUA_KLIP = [];
async function muatGambar() {
  let d = null; try { d = JSON.parse(document.getElementById('data-gambar').textContent || 'null'); } catch (e) { d = null; }
  for (const [nama, src] of Object.entries(Object.assign({}, d || {}, K.sumberGambar || {}))) {
    try { const im = new Image(); im.src = src; await im.decode(); GAMBAR[nama] = im; } catch (e) { catatan.push(`gambar "${nama}" tidak terbaca`); }
  }
}
async function muatKlip() {
  let d = null; try { d = JSON.parse(document.getElementById('data-klip').textContent || 'null'); } catch (e) { d = null; }
  for (const [nama, src] of Object.entries(Object.assign({}, d || {}, K.sumberKlip || {}))) await pasangKlip(nama, src);
}
/* dekoder video kadang belum siap saat halaman baru dibuka (terlihat di PC AMD ini: gagal acak lalu berhasil bila diulang),
   jadi pemuatan diulang sampai 5 kali dengan elemen video baru */
async function pasangKlip(nama, src) {
  let url = src;
  try { if (String(src).startsWith('data:')) url = URL.createObjectURL(await (await fetch(src)).blob()); } catch (e) { catatan.push(`klip "${nama}" rusak: ${e.message}`); return; }
  for (let coba = 0; coba < 5; coba++) {
    const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = url;
    // elemen video di luar halaman tidak didekode Chrome (penghematan media latar): tempel tersembunyi ke halaman
    v.style.cssText = 'position:fixed;left:0;top:0;width:4px;height:4px;opacity:.01;pointer-events:none;z-index:-1'; document.body.appendChild(v);
    const hasil = await new Promise(ok => { v.addEventListener('loadeddata', () => ok('ok'), { once: true }); v.addEventListener('error', () => ok('galat'), { once: true }); setTimeout(() => ok('habis'), 15000); });
    if (hasil !== 'galat') { KLIP[nama] = { v }; return; }
    v.removeAttribute('src'); v.load(); v.remove(); await new Promise(r => setTimeout(r, 300 * (coba + 1)));
  }
  catatan.push(`klip "${nama}" tidak bisa diputar di browser ini (pakai Chrome/Edge; cloud: rakit --webm)`);
}
/** posisi dalam video untuk elemen klip pada waktu film T */
function waktuKlip(el, T) {
  const kl = KLIP[el.sumber]; if (!kl) return null;
  const wkt = (el.ikutNarasi ? T - MULAI_NARASI : T - el._dari) * (el.laju || 1) + (el.mulai || 0);
  return jepit(wkt, 0, Math.max(0, kl.v.duration - .05));
}
async function siapkanBingkai(T) {
  for (const el of SEMUA_KLIP) {
    if (T < el._dari || T >= el._sampai || !KLIP[el.sumber]) continue;
    const v = KLIP[el.sumber].v, wkt = waktuKlip(el, T); if (!v.paused) v.pause();
    if (Math.abs(v.currentTime - wkt) > .5 / FPS || v.readyState < 2) await new Promise(ok => { v.addEventListener('seeked', () => ok(), { once: true }); v.currentTime = wkt; setTimeout(ok, 5000); });
    if (v.readyState < 2) await new Promise(ok => { // bingkai belum didekode: tunggu bingkai siap (maks. 3 dtk)
      const sel = () => ok(); v.addEventListener('loadeddata', sel, { once: true }); v.addEventListener('canplay', sel, { once: true });
      if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(sel); setTimeout(ok, 3000); });
  }
}
function sinkronKlipPratinjau(T) {
  for (const el of SEMUA_KLIP) {
    if (T < el._dari || T >= el._sampai || !KLIP[el.sumber]) continue;
    const v = KLIP[el.sumber].v, wkt = waktuKlip(el, T);
    if (MAIN) { if (v.paused) { v.currentTime = wkt; v.play().catch(() => {}); } else if (Math.abs(v.currentTime - wkt) > .25) v.currentTime = wkt; }
    else if (!v.seeking && Math.abs(v.currentTime - wkt) > .5 / FPS) { v.pause(); v.currentTime = wkt; }
  }
}
function hentikanKlip() { Object.values(KLIP).forEach(k => k.v.pause()); }
/** gambar sumber (img/video) menutupi atau memuat kotak, dengan zoom z dan titik fokus fx, fy */
function gambarSumber(c, src, sw, sh, x, y, w0, h0, { muat = false, z = 1, fx = .5, fy = .5 } = {}) {
  if (!sw || !sh) return;
  const s = (muat ? Math.min(w0 / sw, h0 / sh) : Math.max(w0 / sw, h0 / sh)) * z, dw = sw * s, dh = sh * s;
  const dx = x + (w0 - dw) * (muat ? .5 : fx), dy = y + (h0 - dh) * (muat ? .5 : fy);
  c.drawImage(src, dx, dy, dw, dh);
}
function bingkaiMedia(c, el, P, fnIsi, T) {
  const w0 = P._w, h0 = P._h, r = ux(P.radius ?? 24), jalur = () => { if (P.topeng === 'lingkaran') { c.beginPath(); c.ellipse(0, 0, w0 / 2, h0 / 2, 0, 0, 6.2832); } else kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, P.topeng === 'pil' ? Math.min(w0, h0) / 2 : r); };
  if (P.bingkai === 'polaroid') { const m = ux(22); bayangan(c, 2, () => kotakBulat(c, -w0 / 2 - m, -h0 / 2 - m, w0 + m * 2, h0 + m * 4, ux(6))); kotakBulat(c, -w0 / 2 - m, -h0 / 2 - m, w0 + m * 2, h0 + m * 4, ux(6)); c.fillStyle = '#fbfaf7'; c.fill(); }
  else if (P.bayangan ?? G.bayangan) bayangan(c, P.bayangan ?? G.bayangan, jalur);
  c.save(); jalur(); c.clip(); fnIsi(); if (el.isi) gambarIsi(c, el, P, T); c.restore();
  if (P.garis) { jalur(); c.lineWidth = Math.max(1, ux(P.tebal || 1)); c.strokeStyle = warna(P.garis === true ? 'kartuGaris' : P.garis); c.stroke(); }
}
JENIS.foto = {
  wadah: true, isiSendiri: true, masuk: 'pegas', lebar: () => 620, tinggi: () => 760,
  gambar(c, el, P, lt, sisa, T) {
    const im = GAMBAR[P.sumber], umur = el._sampai - el._dari, gs = P.geser || {}, k = E.inOutSine(jepit(lt / Math.max(.1, umur)));
    const a = gs.dari || [1.0, .5, .5], b = gs.ke || (gs.dari ? a : [1.06, .5, .5]), z = lerp(a[0], b[0], k), fx = lerp(a[1], b[1], k), fy = lerp(a[2], b[2], k);
    bingkaiMedia(c, el, P, () => { if (im) gambarSumber(c, im, im.naturalWidth, im.naturalHeight, -P._w / 2, -P._h / 2, P._w, P._h, { muat: P.isiMode === 'muat', z, fx, fy }); else { c.fillStyle = warna('garis'); c.fillRect(-P._w / 2, -P._h / 2, P._w, P._h); teksSatu(c, `gambar "${P.sumber}"?`, 0, 0, { uk: 24, warna: 'redup', rata: 'center' }); } }, T);
  }
};
JENIS.logo = {
  masuk: 'pegas', lebar: () => 360, tinggi: P => { const im = GAMBAR[P.sumber]; return im ? (P.lebar && Math.abs(P.lebar) > 2 ? P.lebar : 360) * im.naturalHeight / im.naturalWidth : 160; },
  gambar(c, el, P) {
    const im = GAMBAR[P.sumber]; if (!im) return;
    if (P.gradien) gambarLogoGradien(c, im, P); // logo asli diwarnai gradien tegak lewat alfanya (seperti mask-image di web)
    else gambarSumber(c, im, im.naturalWidth, im.naturalHeight, -P._w / 2, -P._h / 2, P._w, P._h, { muat: true });
  }
};
const KANVAS_TINT = {};
function gambarLogoGradien(c, im, P) {
  const m = c.getTransform(), sk = Math.hypot(m.a, m.b) || 1, bulat = v => Math.max(8, Math.ceil(v / 16) * 16);
  const w0 = bulat(P._w * sk), h0 = Math.max(4, Math.round(w0 * P._h / Math.max(1, P._w)));
  const kunci_ = P.sumber + '|' + w0 + '|' + JSON.stringify(P.gradien);
  let cv = KANVAS_TINT[kunci_];
  if (!cv) {
    if (Object.keys(KANVAS_TINT).length > 24) for (const k in KANVAS_TINT) delete KANVAS_TINT[k];
    cv = KANVAS_TINT[kunci_] = document.createElement('canvas'); cv.width = w0; cv.height = h0; const o = cv.getContext('2d');
    gambarSumber(o, im, im.naturalWidth, im.naturalHeight, 0, 0, w0, h0, { muat: true });
    o.globalCompositeOperation = 'source-in'; o.fillStyle = isiGradien(o.createLinearGradient(0, 0, 0, h0), P.gradien); o.fillRect(0, 0, w0, h0);
  }
  c.drawImage(cv, -P._w / 2, -P._h / 2, P._w, P._h);
}
/** klip video milik pengguna: penuh / kartu / di HP; zoomPotong = tingkat zoom berganti di tiap titik potong (jump cut terasa disengaja) */
JENIS.klip = {
  wadah: true, isiSendiri: true, masuk: 'tidak', lebar: () => 1, tinggi: () => 1,
  siapkan(el) { if (!SEMUA_KLIP.includes(el)) SEMUA_KLIP.push(el); },
  gambar(c, el, P, lt, sisa, T) {
    const kl = KLIP[P.sumber]; let z = P.zoom || 1;
    if (P.zoomPotong !== false && SUARA && SUARA.potong && SUARA.potong.length) { const i = SUARA.potong.filter(t => t <= T + 1e-4).length; z *= i % 2 ? (P.zoomDekat || 1.12) : 1; const tp = SUARA.potong.filter(t => t <= T + 1e-4).pop(); if (tp !== undefined) z *= 1 + .015 * jepit((T - tp) / 2); }
    const f = P.fokus || [.5, .42];
    bingkaiMedia(c, el, Object.assign({}, P, { radius: P.radius ?? (P._w >= W * .98 ? 0 : 24), bayangan: P.bayangan ?? (P._w >= W * .98 ? 0 : 2) }), () => { if (kl && kl.v.readyState >= 2) gambarSumber(c, kl.v, kl.v.videoWidth, kl.v.videoHeight, -P._w / 2, -P._h / 2, P._w, P._h, { muat: P.isiMode === 'muat', z, fx: f[0], fy: f[1] }); else { c.fillStyle = '#000'; c.fillRect(-P._w / 2, -P._h / 2, P._w, P._h); } }, T);
  }
};
/** galeri: beberapa gambar muncul bergiliran (kisi / kipas) */
JENIS.galeri = {
  masuk: 'tidak', lebar: () => 900, tinggi: () => 900,
  gambar(c, el, P, lt) {
    const src = P.sumber || [], n = src.length, kol = P.kolom || Math.ceil(Math.sqrt(n)), bar = Math.ceil(n / kol), w0 = P._w, h0 = P._h, sela = ux(P.sela ?? 16);
    src.forEach((nama, i) => {
      const t = (P.tunda || 0) + i * (P.stagger ?? .1); if (lt < t) return; const k = pegas(lt - t, 'pegas'), im = GAMBAR[nama];
      let x, y, cw, ch, rot = 0;
      if (P.tata === 'kipas') { cw = w0 * .55; ch = h0 * .7; const f = n > 1 ? i / (n - 1) - .5 : 0; x = f * w0 * .55; y = Math.abs(f) * h0 * .08; rot = f * 18; }
      else { cw = (w0 - sela * (kol - 1)) / kol; ch = (h0 - sela * (bar - 1)) / bar; x = -w0 / 2 + (i % kol) * (cw + sela) + cw / 2; y = -h0 / 2 + Math.floor(i / kol) * (ch + sela) + ch / 2; }
      c.save(); c.translate(x, y + (1 - k) * ux(60)); c.rotate(rot * Math.PI / 180 * k); c.scale(.9 + .1 * k, .9 + .1 * k); c.globalAlpha *= jepit((lt - t) / .12);
      bayangan(c, 1, () => kotakBulat(c, -cw / 2, -ch / 2, cw, ch, ux(P.radius ?? 18)));
      c.save(); kotakBulat(c, -cw / 2, -ch / 2, cw, ch, ux(P.radius ?? 18)); c.clip(); if (im) gambarSumber(c, im, im.naturalWidth, im.naturalHeight, -cw / 2, -ch / 2, cw, ch); else { c.fillStyle = warna('garis'); c.fillRect(-cw / 2, -ch / 2, cw, ch); } c.restore(); c.restore();
    });
  },
  peristiwa(el) { (el.sumber || []).forEach((_, i) => peristiwa(el._dari + (el.tunda || 0) + i * (el.stagger ?? .1), 'tik', .3)); }
};
/* ------------------------------------------------------------- kode + terminal */
const KATA_KUNCI = /\b(const|let|var|function|return|if|else|for|while|import|from|export|default|class|new|await|async|def|print|in|not|and|or|True|False|None|true|false|null|undefined|self|this|try|catch|except|with|as|yield|lambda)\b/;
function tokenKode(baris) {
  const out = [], re = /(\/\/.*|#.*|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`|\b\d+(?:\.\d+)?\b|\b[A-Za-z_]\w*(?=\()|\b[A-Za-z_]\w*\b|\s+|.)/g;
  let m; while ((m = re.exec(baris))) { const s = m[0]; let j = 'biasa'; if (/^(\/\/|#)/.test(s)) j = 'komen'; else if (/^["'`]/.test(s)) j = 'teks'; else if (/^\d/.test(s)) j = 'angka'; else if (KATA_KUNCI.test(s) && s.match(KATA_KUNCI)[0] === s) j = 'kunci'; else if (/^[A-Za-z_]\w*$/.test(s) && baris[m.index + s.length] === '(') j = 'fungsi'; out.push([s, j]); }
  return out;
}
const WARNA_KODE = { biasa: '#e6e6e6', komen: '#6b7280', teks: '#a5e075', angka: '#f5b85b', kunci: '#c792ea', fungsi: '#7cc4ff' };
JENIS.kode = {
  masuk: 'pegas', lebar: () => 900, tinggi: () => 560,
  gambar(c, el, P, lt) {
    const w0 = P._w, h0 = P._h, uk = P.ukuran || 26, tb = ux(uk * 1.6), bar = ux(52), pad = ux(28), baris = String(P.teks || '').split('\n');
    bayangan(c, 2, () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, ux(20)));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, ux(20)); c.fillStyle = P.warna ? warna(P.warna) : '#16171c'; c.fill();
    ['#ff5f57', '#febc2e', '#28c840'].forEach((wa, i) => { c.beginPath(); c.arc(-w0 / 2 + ux(26 + i * 22), -h0 / 2 + bar / 2, ux(7), 0, 6.2832); c.fillStyle = wa; c.fill(); });
    if (P.judul) teksSatu(c, P.judul, 0, -h0 / 2 + bar / 2, { uk: 20, huruf: 'mono', warna: '#8a8f98', rata: 'center' });
    const kt = el.ketik || null, cps = (kt && kt.cps) || 30, t0 = (kt && kt.tunda) || 0, nTampak = kt ? Math.floor(Math.max(0, lt - t0) * cps) : Infinity;
    c.save(); c.beginPath(); c.rect(-w0 / 2, -h0 / 2 + bar, w0, h0 - bar); c.clip();
    let hitung = 0, caret = null;
    baris.forEach((b, i) => {
      const y = -h0 / 2 + bar + pad * .6 + tb * (i + .5); let x = -w0 / 2 + pad + (P.nomor !== false ? ux(uk * 2.2) : 0);
      const sorot = (el.sorot || []).some(([tv, j]) => j === i + 1 && lt >= waktuLokal(el, tv)); if (sorot) { c.fillStyle = alfa(warna('aksen'), .18); c.fillRect(-w0 / 2, y - tb / 2, w0, tb); }
      if (P.nomor !== false) teksSatu(c, String(i + 1), -w0 / 2 + pad + ux(uk * 1.2), y, { uk, huruf: 'mono', warna: '#4b5059', rata: 'right' });
      for (const [s, j] of tokenKode(b)) { if (hitung >= nTampak) break; const tampak = s.slice(0, Math.max(0, nTampak - hitung)); hitung += s.length; const lw = teksSatu(c, tampak, x, y, { uk, huruf: 'mono', berat: j === 'kunci' ? 600 : 400, warna: WARNA_KODE[j], rata: 'left', tracking: 0 }); x += lw; if (hitung >= nTampak) caret = [x, y]; }
      hitung += 1; if (hitung === nTampak && !caret) caret = [-w0 / 2 + pad + (P.nomor !== false ? ux(uk * 2.2) : 0), y + tb];
    });
    if (kt && caret && hitung <= nTampak + 1) { c.fillStyle = warna('aksen'); c.fillRect(caret[0] + ux(2), caret[1] - ux(uk * .55), ux(3), ux(uk * 1.1)); }
    c.restore();
  },
  peristiwa(el) { if (el.ketik) peristiwa(el._dari + (el.ketik.tunda || 0), 'ketik', .45, { lama: String(el.teks || '').length / (el.ketik.cps || 30) }); }
};
JENIS.terminal = {
  masuk: 'pegas', lebar: () => 900, tinggi: () => 520,
  gambar(c, el, P, lt) {
    const w0 = P._w, h0 = P._h, uk = P.ukuran || 26, tb = ux(uk * 1.65), bar = ux(52), pad = ux(28), cps = P.cps || 26;
    bayangan(c, 2, () => kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, ux(20)));
    kotakBulat(c, -w0 / 2, -h0 / 2, w0, h0, ux(20)); c.fillStyle = '#0d0e11'; c.fill();
    ['#ff5f57', '#febc2e', '#28c840'].forEach((wa, i) => { c.beginPath(); c.arc(-w0 / 2 + ux(26 + i * 22), -h0 / 2 + bar / 2, ux(7), 0, 6.2832); c.fillStyle = wa; c.fill(); });
    teksSatu(c, P.judul || 'terminal', 0, -h0 / 2 + bar / 2, { uk: 20, huruf: 'mono', warna: '#6b7280', rata: 'center' });
    const tampil = (P.baris || []).map((b, i) => ({ b, t: b.t !== undefined ? waktuLokal(el, b.t) : i * .9 })).filter(o => lt >= o.t);
    const maksBaris = Math.floor((h0 - bar - pad) / tb), awal = Math.max(0, tampil.length - maksBaris);
    tampil.slice(awal).forEach(({ b, t }, j) => {
      const y = -h0 / 2 + bar + pad * .5 + tb * (j + .5), x = -w0 / 2 + pad, perintah = (b.jenis || 'perintah') === 'perintah';
      let s = b.teks || ''; if (perintah) s = s.slice(0, Math.floor((lt - t) * cps));
      const lw = perintah ? teksSatu(c, '$ ', x, y, { uk, huruf: 'mono', warna: warna('aksen'), rata: 'left', tracking: 0 }) : 0;
      const lw2 = teksSatu(c, s, x + lw, y, { uk, huruf: 'mono', warna: b.jenis === 'sukses' ? '#4ade80' : b.jenis === 'galat' ? '#f87171' : perintah ? '#f3f4f6' : '#9ca3af', rata: 'left', tracking: 0 });
      if (perintah && s.length < (b.teks || '').length) { c.fillStyle = '#f3f4f6'; c.fillRect(x + lw + lw2 + ux(2), y - ux(uk * .55), ux(uk * .55), ux(uk * 1.1)); }
    });
  },
  peristiwa(el) { (el.baris || []).forEach((b, i) => { const t = el._dari + (b.t !== undefined ? waktuLokal(el, b.t) : i * .9); if ((b.jenis || 'perintah') === 'perintah') peristiwa(t, 'ketik', .4, { lama: (b.teks || '').length / (el.cps || 26) }); }); }
};
