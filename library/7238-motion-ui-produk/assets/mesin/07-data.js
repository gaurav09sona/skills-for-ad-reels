
/* ============================================================= DATA (angka, grafik, diagram) */
/* Aturan: hanya angka yang ada di sumber/diberikan pengguna (cek menolak tanpa KONFIG.sumber bila ada elemen data).
   Angka berganti dengan digit lebar tetap (tidak bergoyang), grafik menggambar diri, diagram tersambung bergiliran. */
function formatAngka(v, P) { const s = ribuan(v, P.desimal || 0); return (P.awalan || '') + s + (P.akhiran || ''); }
/** gambar string angka dengan lebar digit tetap supaya hitungan tidak bergoyang */
function teksDigit(c, s, x, y, uk, berat, hurufN, wt, rata = 'center') {
  const f = hurufN === 'mono' ? { mono: true, berat } : hurufN === 'serif' ? { serif: true } : { keluarga: keluarga(hurufN), berat };
  const css = hurufCSS(f, uk), tr = (hurufN === 'mono' ? 0 : G.tracking) * uk; c.font = css; c.letterSpacing = '0px'; c.textBaseline = 'middle'; c.textAlign = 'center'; c.fillStyle = wt;
  const sel = ukurPotong(c, '0', css, 0) + tr, ws = [...s].map(ch => (/\d/.test(ch) ? sel : ukurPotong(c, ch, css, 0) + tr)), tot = ws.reduce((a, b) => a + b, 0);
  let cx = rata === 'center' ? x - tot / 2 : rata === 'left' ? x : x - tot;
  [...s].forEach((ch, i) => { c.fillText(ch, cx + ws[i] / 2, y); cx += ws[i]; });
  return tot;
}
JENIS.angka = {
  masuk: 'naik', lebar: P => (P.ukuran || 160) * .62 * (formatAngka(P.ke ?? 0, P).length + .5), tinggi: P => (P.ukuran || 160) * (P.label ? 1.6 : 1.1),
  gambar(c, el, P, lt) {
    const lama = P.lama || 1.4, tunda = (typeof el.masuk === 'object' && el.masuk.tunda) || 0, p = E.outExpo(jepit((lt - tunda) / lama));
    const v = lerp(P.dari ?? 0, P.ke ?? 0, p), uk = ux(P.ukuran || 160), wt = warna(P.warna, 'teks');
    const yA = P.label ? -uk * .25 : 0;
    teksDigit(c, formatAngka(v, P), 0, yA, uk, P.berat || G.berat.tampil, P.huruf || 'tampil', wt);
    if (P.label) teksSatu(c, teksPolos(P.label), 0, yA + uk * .78, { uk: (P.ukuran || 160) * .2, berat: 500, warna: 'redup', rata: 'center' });
    if (REG.aktif) catatKotakTeks(c, formatAngka(P.ke ?? 0, P), P._w, uk, (P.ukuran || 160), wt, el._latarDi || G.latar);
  },
  peristiwa(el) { const tunda = (typeof el.masuk === 'object' && el.masuk.tunda) || 0; peristiwa(el._dari + tunda, 'hitung', .5, { lama: el.lama || 1.4 }); }
};
JENIS.batang = {
  masuk: 'tidak', lebar: () => 820, tinggi: () => 520,
  gambar(c, el, P, lt) {
    const d = P.data || [], n = d.length || 1, datar = P.arah === 'datar', w0 = P._w, h0 = P._h, maks = P.maks || Math.max(...d.map(x => x.nilai), 1);
    const ukL = P.ukuranLabel || 24, ruangL = ux(ukL * 2.2), sela = P.sela ?? .34;
    const panjang = datar ? w0 - ux(ukL * 7) : h0 - ruangL * 1.6, slot = (datar ? h0 : w0) / n, tebal = slot * (1 - sela);
    c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('garis'); c.beginPath();
    if (datar) { c.moveTo(-w0 / 2 + ux(ukL * 6), -h0 / 2); c.lineTo(-w0 / 2 + ux(ukL * 6), h0 / 2); } else { c.moveTo(-w0 / 2, h0 / 2 - ruangL); c.lineTo(w0 / 2, h0 / 2 - ruangL); } c.stroke();
    d.forEach((b, i) => {
      const t = (P.tunda || 0) + i * (P.stagger ?? .09), x = lt - t; if (x < 0) return;
      const k = pegas(x, 'halus'), val = b.nilai * k, L = panjang * (b.nilai / maks) * k;
      const sorot = P.sorot === undefined || P.sorot === i, wb = warna(b.warna || (sorot ? (P.warna || 'aksen') : 'garis'));
      c.fillStyle = wb;
      if (datar) {
        const y = -h0 / 2 + slot * i + (slot - tebal) / 2, x0 = -w0 / 2 + ux(ukL * 6);
        kotakBulat(c, x0, y, Math.max(1, L), tebal, Math.min(ux(10), tebal / 2)); c.fill();
        teksSatu(c, b.label || '', x0 - ux(14), y + tebal / 2, { uk: ukL, berat: 500, warna: 'redup', rata: 'right' });
        if (P.tampilNilai !== false) teksDigit(c, formatAngka(val, Object.assign({}, P, b)), x0 + L + ux(14), y + tebal / 2, ux(ukL * 1.15), 600, 'mono', warna('teks'), 'left');
      } else {
        const x0 = -w0 / 2 + slot * i + (slot - tebal) / 2, yb = h0 / 2 - ruangL;
        kotakBulat(c, x0, yb - L, tebal, Math.max(1, L), Math.min(ux(10), tebal / 2)); c.fill();
        teksSatu(c, b.label || '', x0 + tebal / 2, yb + ruangL * .5, { uk: ukL, berat: 500, warna: 'redup', rata: 'center' });
        if (P.tampilNilai !== false) teksDigit(c, formatAngka(val, Object.assign({}, P, b)), x0 + tebal / 2, yb - L - ux(ukL * .9), ux(ukL * 1.15), 600, 'mono', warna('teks'), 'center');
      }
    });
  },
  peristiwa(el) { (el.data || []).forEach((b, i) => peristiwa(el._dari + (el.tunda || 0) + i * (el.stagger ?? .09), 'tik', .35)); }
};
/** grafik garis: data [angka…], menggambar diri dari kiri dengan titik kepala; area tipis di bawah */
JENIS.grafik = {
  masuk: 'tidak', lebar: () => 900, tinggi: () => 480,
  gambar(c, el, P, lt) {
    const d = P.data || [0, 1], w0 = P._w, h0 = P._h, mn = P.rentang ? P.rentang[0] : Math.min(...d), mx = P.rentang ? P.rentang[1] : Math.max(...d);
    const tunda = P.tunda || 0, p = E.inOutCubic(jepit((lt - tunda) / (P.lama || 1.4))), wa = warna(P.warna, 'aksen');
    const pts = d.map((v, i) => [-w0 / 2 + w0 * i / Math.max(1, d.length - 1), h0 / 2 - h0 * ((v - mn) / Math.max(1e-9, mx - mn)) * .9 - h0 * .05]);
    if (P.garisDasar !== false) { c.strokeStyle = warna('garis'); c.lineWidth = Math.max(1, ux(1)); for (let g = 0; g <= 3; g++) { const y = -h0 / 2 + h0 * g / 3; c.beginPath(); c.setLineDash([ux(4), ux(8)]); c.moveTo(-w0 / 2, y); c.lineTo(w0 / 2, y); c.stroke(); } c.setLineDash([]); }
    const halus = (P.halus !== false), path = new Path2D();
    const sampel = []; const N = 160;
    for (let s = 0; s <= N; s++) { const u = s / N * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(u)), f = u - i; const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
      if (!halus || pts.length < 3) sampel.push([lerp(p1[0], p2[0], f), lerp(p1[1], p2[1], f)]);
      else { const f2 = f * f, f3 = f2 * f; sampel.push([.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * f + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * f2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * f3), .5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * f + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * f2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * f3)]); } }
    const nTampak = Math.max(1, Math.round(N * p)); sampel.slice(0, nTampak + 1).forEach((q, i) => (i ? path.lineTo(q[0], q[1]) : path.moveTo(q[0], q[1])));
    const kepala = sampel[nTampak];
    if (P.area !== false && nTampak > 1) { const ar = new Path2D(path); ar.lineTo(kepala[0], h0 / 2); ar.lineTo(sampel[0][0], h0 / 2); ar.closePath(); const g = c.createLinearGradient(0, -h0 / 2, 0, h0 / 2); g.addColorStop(0, alfa(wa, .18)); g.addColorStop(1, alfa(wa, 0)); c.fillStyle = g; c.fill(ar); }
    c.lineWidth = ux(P.tebal || 5); c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = wa; c.stroke(path);
    if (P.titik !== false && lt >= tunda) { c.beginPath(); c.arc(kepala[0], kepala[1], ux(18), 0, 6.2832); c.fillStyle = alfa(wa, .18); c.fill(); c.beginPath(); c.arc(kepala[0], kepala[1], ux(8), 0, 6.2832); c.fillStyle = wa; c.fill(); }
    if (P.labelAkhir && p >= 1) { const k = pegas(lt - tunda - (P.lama || 1.4), 'pegas'); c.save(); c.globalAlpha *= jepit(k * 2); c.translate(kepala[0], kepala[1] - ux(56) * k); const s = teksPolos(P.labelAkhir), bw = ux(lebarTeks(s, 26, 'mono', 600) + 36); kotakBulat(c, -bw / 2, -ux(24), bw, ux(48), ux(24)); c.fillStyle = wa; c.fill(); teksSatu(c, s, 0, 0, { uk: 26, berat: 600, huruf: 'mono', warna: kontras(wa, '#ffffff') >= 3 ? '#ffffff' : '#111111', rata: 'center' }); c.restore(); }
  },
  peristiwa(el) { if (el.labelAkhir) peristiwa(el._dari + (el.tunda || 0) + (el.lama || 1.4), 'pop', .5); }
};
JENIS.donat = {
  masuk: 'pegas', lebar: P => P.ukuran || 440, tinggi: P => P.ukuran || 440,
  gambar(c, el, P, lt) {
    const d = P.data || [], tot = d.reduce((a, b) => a + b.nilai, 0) || 1, r = P._w / 2, tb = r * (P.tebal || .24), lama = P.lama || 1.3;
    const p = E.inOutCubic(jepit((lt - (P.tunda || 0)) / lama)); let a0 = -Math.PI / 2;
    c.lineWidth = tb; c.lineCap = 'butt'; c.beginPath(); c.arc(0, 0, r - tb / 2, 0, 6.2832); c.strokeStyle = warna('garis'); c.stroke();
    d.forEach((s, i) => { const span = s.nilai / tot * Math.PI * 2, tampak = Math.max(0, Math.min(span, Math.PI * 2 * p - (a0 + Math.PI / 2))); if (tampak <= 0) { a0 += span; return; } c.beginPath(); c.arc(0, 0, r - tb / 2, a0, a0 + tampak); c.strokeStyle = warna(s.warna || (i === 0 ? 'aksen' : i === 1 ? 'teks' : 'redup')); c.stroke(); a0 += span; });
    if (P.tengah) teksDigit(c, teksPolos(P.tengah), 0, 0, r * .42, G.berat.tampil, 'tampil', warna('teks'));
  }
};
/** diagram alur: simpul [{id, teks, x, y, t?, ikon?}] (x,y pecahan kotak), sambung [{dari, ke, t?}] menggambar diri + titik mengalir */
JENIS.alur = {
  masuk: 'tidak', lebar: () => 920, tinggi: () => 760,
  gambar(c, el, P, lt) {
    const w0 = P._w, h0 = P._h, uk = P.ukuran || 28, sim = {};
    (P.simpul || []).forEach((s, i) => { sim[s.id] = { x: -w0 / 2 + w0 * s.x, y: -h0 / 2 + h0 * s.y, t: s.t !== undefined ? waktuLokal(el, s.t) : i * .3, s }; });
    (P.sambung || []).forEach((sb, i) => {
      const a = sim[sb.dari], b = sim[sb.ke]; if (!a || !b) return;
      const t = sb.t !== undefined ? waktuLokal(el, sb.t) : Math.max(a.t, b.t) + .15, p = E.inOutCubic(jepit((lt - t) / .55)); if (p <= 0) return;
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, dx = b.x - a.x, dy = b.y - a.y, lk = sb.lengkung ?? .0, k1 = [mx - dy * lk, my + dx * lk];
      const pt = u => bezier([a.x, a.y], k1, k1, [b.x, b.y], u), N = 40, path = new Path2D(); for (let s = 0; s <= N * p; s++) { const q = pt(s / N); s ? path.lineTo(q[0], q[1]) : path.moveTo(q[0], q[1]); }
      c.lineWidth = ux(3); c.strokeStyle = warna(sb.warna, 'redup'); c.lineCap = 'round'; c.stroke(path);
      if (p >= 1 && P.aliran !== false) { const u = ((lt - t - .55) * .7 + i * .37) % 1, q = pt(u); c.beginPath(); c.arc(q[0], q[1], ux(7), 0, 6.2832); c.fillStyle = warna('aksen'); c.fill(); }
    });
    Object.values(sim).forEach(({ x, y, t, s }) => {
      if (lt < t) return; const k = pegas(lt - t, 'pegas'), lw = ux(lebarTeks(teksPolos(s.teks), uk, 'ui', 600) + (s.ikon ? 96 : 56)), lh = ux(uk * 2.4);
      c.save(); c.translate(x, y); c.scale(.85 + .15 * k, .85 + .15 * k); c.globalAlpha *= jepit((lt - t) / .12);
      bayangan(c, 1, () => kotakBulat(c, -lw / 2, -lh / 2, lw, lh, ux(s.radius ?? 18)));
      kotakBulat(c, -lw / 2, -lh / 2, lw, lh, ux(s.radius ?? 18)); const sorot = s.sorot; c.fillStyle = sorot ? warna('aksen') : warna('kartu'); c.fill(); if (!sorot) { c.lineWidth = Math.max(1, ux(1)); c.strokeStyle = warna('kartuGaris'); c.stroke(); }
      const tw = sorot ? (kontras(warna('aksen'), '#ffffff') >= 3 ? '#ffffff' : '#111111') : warna('teks');
      if (s.ikon) { gambarIkon(c, s.ikon, -lw / 2 + ux(36), 0, ux(uk * 1.1), sorot ? tw : warna('aksen'), 2.2); teksSatu(c, teksPolos(s.teks), -lw / 2 + ux(62), ux(1), { uk, berat: 600, warna: tw, rata: 'left' }); }
      else teksSatu(c, teksPolos(s.teks), 0, ux(1), { uk, berat: 600, warna: tw, rata: 'center' });
      c.restore();
    });
  },
  peristiwa(el) { (el.simpul || []).forEach((s, i) => peristiwa(el._dari + (s.t !== undefined ? waktuLokal(el, s.t) : i * .3), 'pop', .4)); }
};
/** linimasa: item [{label, teks, t?}], garis menggambar diri, titik muncul */
JENIS.waktu = {
  masuk: 'tidak', lebar: () => 940, tinggi: P => P.arah === 'tegak' ? 900 : 300,
  gambar(c, el, P, lt) {
    const it = P.item || [], n = it.length, tegak = P.arah === 'tegak', w0 = P._w, h0 = P._h, L = tegak ? h0 : w0;
    const lama = P.lama || Math.max(1, n * .45), p = E.inOutCubic(jepit((lt - (P.tunda || 0)) / lama)), wa = warna(P.warna, 'aksen');
    c.lineWidth = ux(3); c.strokeStyle = warna('garis'); c.beginPath(); if (tegak) { c.moveTo(-w0 / 2 + ux(40), -h0 / 2); c.lineTo(-w0 / 2 + ux(40), h0 / 2); } else { c.moveTo(-w0 / 2, 0); c.lineTo(w0 / 2, 0); } c.stroke();
    c.strokeStyle = wa; c.beginPath(); if (tegak) { c.moveTo(-w0 / 2 + ux(40), -h0 / 2); c.lineTo(-w0 / 2 + ux(40), -h0 / 2 + L * p); } else { c.moveTo(-w0 / 2, 0); c.lineTo(-w0 / 2 + L * p, 0); } c.stroke();
    it.forEach((o, i) => {
      const f = (i + .5) / n, t = o.t !== undefined ? waktuLokal(el, o.t) : (P.tunda || 0) + lama * f; if (lt < t) return;
      const k = pegas(lt - t, 'pegas'), x = tegak ? -w0 / 2 + ux(40) : -w0 / 2 + L * f, y = tegak ? -h0 / 2 + L * f : 0;
      c.beginPath(); c.arc(x, y, ux(12) * k, 0, 6.2832); c.fillStyle = wa; c.fill();
      c.save(); c.globalAlpha *= jepit((lt - t) / .15); c.translate(0, (1 - k) * ux(24));
      if (tegak) { teksSatu(c, teksPolos(o.label), x + ux(36), y - ux(18), { uk: 22, berat: 600, huruf: 'mono', warna: 'aksen', rata: 'left' }); teksSatu(c, teksPolos(o.teks || ''), x + ux(36), y + ux(18), { uk: 28, berat: 550, warna: 'teks', rata: 'left' }); }
      else { const atas = i % 2 === 0; teksSatu(c, teksPolos(o.label), x, atas ? -ux(70) : ux(56), { uk: 22, berat: 600, huruf: 'mono', warna: 'aksen', rata: 'center' }); teksSatu(c, teksPolos(o.teks || ''), x, atas ? -ux(36) : ux(92), { uk: 26, berat: 550, warna: 'teks', rata: 'center' }); }
      c.restore();
    });
  },
  peristiwa(el) { const n = (el.item || []).length, lama = el.lama || Math.max(1, n * .45); (el.item || []).forEach((o, i) => peristiwa(el._dari + (o.t !== undefined ? waktuLokal(el, o.t) : (el.tunda || 0) + lama * (i + .5) / n), 'tik', .4)); }
};
