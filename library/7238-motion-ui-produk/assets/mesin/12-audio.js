/* ------------------------------------------------------------- audio: SFX + musik disintesis, suara dari file */
function bufDerau(ac) { if (ac._derau) return ac._derau; const n = ac.sampleRate * 2, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let s = 12345; for (let i = 0; i < n; i++) { s = (s * 1103515245 + 12345) & 0x7fffffff; d[i] = s / 0x3fffffff - 1; } return (ac._derau = b); }
function nada(ac, out, { t, f = 440, f2, d = .3, v = .2, tipe = 'sine', a = .005, lp, pan = 0, tahan = 0 }) {
  const o = ac.createOscillator(), g = ac.createGain(); o.type = tipe; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(Math.max(1, f2), t + d);
  g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(.0002, v), t + a); if (tahan) g.gain.setValueAtTime(Math.max(.0002, v), t + Math.max(a, d * tahan)); g.gain.exponentialRampToValueAtTime(.0001, t + d);
  let n = o; if (lp) { const fl = ac.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = lp; o.connect(fl); n = fl; }
  let akhir = g; if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; g.connect(p); akhir = p; }
  n.connect(g); akhir.connect(out); o.start(t); o.stop(t + d + .05);
}
function desis(ac, out, { t, d = .2, v = .2, f = 1000, f2, tipe = 'bandpass', q = 1, pan = 0, pan2 }) {
  const s = ac.createBufferSource(); s.buffer = bufDerau(ac);
  const fl = ac.createBiquadFilter(); fl.type = tipe; fl.frequency.setValueAtTime(f, t); if (f2) fl.frequency.exponentialRampToValueAtTime(f2, t + d); fl.Q.value = q;
  const g = ac.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(.0002, v), t + Math.min(.02 + d * .35, d * .5)); g.gain.exponentialRampToValueAtTime(.0001, t + d);
  let akhir = g; if (ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.setValueAtTime(pan, t); if (pan2 !== undefined) p.pan.linearRampToValueAtTime(pan2, t + d); g.connect(p); akhir = p; }
  s.connect(fl); fl.connect(g); akhir.connect(out); s.start(t, (t * 7.3) % 1.5); s.stop(t + d + .05);
}
const SFX = {
  whoosh:  (ac, o, t, v, e) => desis(ac, o, { t, d: e.lama || .5, v: .32 * v, f: 280, f2: 3600, q: .9, pan: -.6, pan2: .6 }),
  swish:   (ac, o, t, v) => desis(ac, o, { t, d: .28, v: .24 * v, f: 3200, f2: 700, q: 1.3, pan: .5, pan2: -.5 }),
  pop:     (ac, o, t, v) => nada(ac, o, { t, f: 480, f2: 980, d: .1, v: .22 * v }),
  klik:    (ac, o, t, v) => { desis(ac, o, { t, d: .035, v: .3 * v, f: 3500 }); nada(ac, o, { t, f: 1800, d: .03, v: .08 * v }); },
  tik:     (ac, o, t, v) => desis(ac, o, { t, d: .03, v: .14 * v, f: 5200, tipe: 'highpass' }),
  ketik:   (ac, o, t, v, e) => { const n = Math.round((e.lama || 1) * 14); for (let i = 0; i < n; i++) desis(ac, o, { t: t + i / 14 + (acak(i) - .5) * .02, d: .025, v: (.1 + acak(i + 3) * .08) * v, f: 3000 + acak(i) * 3000 }); },
  impact:  (ac, o, t, v) => { nada(ac, o, { t, f: 90, f2: 32, d: 1.0, v: .75 * v }); desis(ac, o, { t, d: .45, v: .35 * v, f: 500, f2: 70, tipe: 'lowpass' }); },
  boom:    (ac, o, t, v) => { nada(ac, o, { t, f: 70, f2: 28, d: 1.6, v: .8 * v }); desis(ac, o, { t, d: 1.0, v: .3 * v, f: 900, f2: 60, tipe: 'lowpass' }); nada(ac, o, { t, f: 140, f2: 50, d: .4, v: .25 * v, tipe: 'triangle' }); },
  riser:   (ac, o, t, v, e) => { const d = e.lama || 1.2; desis(ac, o, { t, d, v: .26 * v, f: 200, f2: 6000, q: 1.6 }); nada(ac, o, { t, f: 110, f2: 880, d, v: .06 * v, tipe: 'sawtooth', lp: 3000, a: d * .9 }); },
  ding:    (ac, o, t, v, e) => { const f = e.nada || 1320; nada(ac, o, { t, f, d: 1.3, v: .26 * v }); nada(ac, o, { t, f: f * 2.01, d: .9, v: .09 * v }); nada(ac, o, { t, f: f * 3.02, d: .5, v: .05 * v }); },
  benar:   (ac, o, t, v) => { nada(ac, o, { t, f: 784, d: .18, v: .2 * v }); nada(ac, o, { t: t + .11, f: 1175, d: .45, v: .2 * v }); },
  salah:   (ac, o, t, v) => { nada(ac, o, { t, f: 180, d: .22, v: .16 * v, tipe: 'square', lp: 900 }); nada(ac, o, { t: t + .2, f: 140, d: .36, v: .16 * v, tipe: 'square', lp: 900 }); },
  kaching: (ac, o, t, v) => { nada(ac, o, { t, f: 2093, d: .5, v: .16 * v }); nada(ac, o, { t: t + .08, f: 2637, d: .9, v: .16 * v }); desis(ac, o, { t, d: .1, v: .2 * v, f: 7000, tipe: 'highpass' }); },
  koin:    (ac, o, t, v, e) => { const p = e.nada || 1; nada(ac, o, { t, f: 988 * p, d: .08, v: .07 * v, tipe: 'square', lp: 4000 }); nada(ac, o, { t: t + .07, f: 1319 * p, d: .3, v: .07 * v, tipe: 'square', lp: 4000 }); },
  notif:   (ac, o, t, v) => { nada(ac, o, { t, f: 1318, d: .22, v: .24 * v }); nada(ac, o, { t: t + .12, f: 1760, d: .38, v: .2 * v }); },
  glitch:  (ac, o, t, v) => { desis(ac, o, { t, d: .22, v: .32 * v, f: 2200, q: .5 }); nada(ac, o, { t, f: 60, d: .14, v: .12 * v, tipe: 'square' }); nada(ac, o, { t: t + .05, f: 900, f2: 200, d: .1, v: .07 * v, tipe: 'sawtooth' }); },
  dum:     (ac, o, t, v) => nada(ac, o, { t, f: 150, f2: 45, d: .28, v: .7 * v }),
  jantung: (ac, o, t, v) => { nada(ac, o, { t, f: 64, f2: 42, d: .14, v: .6 * v }); nada(ac, o, { t: t + .17, f: 56, f2: 38, d: .16, v: .45 * v }); },
  kamera:  (ac, o, t, v) => { desis(ac, o, { t, d: .05, v: .35 * v, f: 2500 }); desis(ac, o, { t: t + .09, d: .07, v: .3 * v, f: 1800 }); },
  sub:     (ac, o, t, v) => nada(ac, o, { t, f: 58, f2: 30, d: 1.4, v: .7 * v, a: .08 }),
  // hitungan angka: tik yang melambat mengikuti easing angka, lalu nada selesai
  hitung:  (ac, o, t, v, e) => { const L = e.lama || 1.4, n = Math.max(5, Math.min(26, Math.round(L * 14))); for (let i = 1; i <= n; i++) { const p = i / n * .985, x = -L * Math.log2(1 - p) / 10; desis(ac, o, { t: t + x, d: .025, v: .13 * v, f: 4200 + i * 60, tipe: 'highpass' }); } nada(ac, o, { t: t + L * .62, f: 1568, d: .7, v: .12 * v }); nada(ac, o, { t: t + L * .62, f: 2349, d: .45, v: .05 * v }); },
  geser:   (ac, o, t, v) => desis(ac, o, { t, d: .18, v: .16 * v, f: 1600, f2: 600, q: 1.2 })
};
/** semua bunyi: peristiwa otomatis dari elemen + perpindahan (KONFIG.sfxOtomatis), ditambah KONFIG.sfx tulisan sendiri.
    KONFIG.sfxPeta {klik: 'berkasKlik', whoosh: false} mengganti bunyi otomatis dengan berkas tertanam (rakit --sfx) atau mematikannya. */
function semuaSfx() {
  const out = [], peta = K.sfxPeta || {};
  if (K.sfxOtomatis !== false) for (const e of REG.peristiwa) { const b = peta[e.jenis]; if (b === false) continue; if (b && BUFFER_SFX[b]) out.push(Object.assign({}, e, { berkas: b, vol: (e.vol ?? 1) * (K.volumeBerkas ?? .8) })); else if (SFX[e.jenis]) out.push(e); }
  for (const s of K.sfx || []) { const t = w(s.t); if (t === undefined) continue; const e = Object.assign({}, s, { t }); if (e.berkas && !BUFFER_SFX[e.berkas]) { if (!semuaSfx.lapor) catatan.push(`SFX berkas "${e.berkas}" tidak tertanam (rakit --sfx DIR)`); continue; } if (!e.berkas && !SFX[e.jenis]) continue; out.push(e); }
  semuaSfx.lapor = true;
  out.sort((a, b) => a.t - b.t); const hasil = [], terakhir = {};
  for (const e of out) { const k = e.berkas || e.jenis; if (terakhir[k] !== undefined && e.t - terakhir[k] < .06) continue; terakhir[k] = e.t; hasil.push(e); }
  return hasil;
}
function jadwalMusik(ac, out, mus, durasi) {
  const bpm = mus.bpm || 100, beat = 60 / bpm, vol = mus.vol ?? .5, t0 = w(mus.mulai) || 0, t1 = Math.min(durasi, w(mus.akhir) ?? durasi);
  const akar = mus.kunci || 110, prog = mus.akord || [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]], f = n => akar * 2 ** (n / 12);
  const bus = ac.createGain(); bus.gain.value = vol; bus.connect(out);
  // redam saat ada suara
  if (SUARA && SUARA.baris) for (const b of SUARA.baris) { if (!BUFFER_SUARA[b.id] && !BUFFER_NARASI) continue; bus.gain.setTargetAtTime(vol * .32, Math.max(0, b.mulai - .12), .06); bus.gain.setTargetAtTime(vol, b.mulai + b.durasi + .15, .25); }
  const jenis = mus.sintesis, drop = w(mus.drop);
  if (drop !== undefined) { SFX.riser(ac, bus, Math.max(0, drop - beat * 4), .9, { lama: beat * 4 }); SFX.boom(ac, bus, drop, .8); }
  for (let bar = 0, t = t0; t < t1; bar++, t += beat * 4) {
    const ak = prog[bar % prog.length];
    if (jenis === 'denyut' || jenis === 'lembut') { // studio minimal: sesuatu terjadi tiap ketukan; birama sebelum drop kick berhenti (napas)
      const napas = drop !== undefined && t >= drop - beat * 4 - 1e-3 && t < drop - 1e-3, sesudahDrop = drop === undefined || t >= drop - 1e-3, lembut = jenis === 'lembut';
      const lama = Math.min(beat * 4, t1 - t) + .3;
      ak.forEach((n, i) => nada(ac, bus, { t, f: f(n), d: lama, v: (lembut ? .04 : .022) / (1 + i * .3), tipe: 'triangle', a: Math.min(.5, lama * .3), lp: lembut ? 1400 : 1100, pan: (i - 1) * .4, tahan: .7 }));
      for (let bt = 0; bt < 4; bt++) {
        const tb = t + bt * beat; if (tb >= t1) break;
        if (!napas && !lembut) nada(ac, bus, { t: tb, f: 150, f2: 45, d: .22, v: .6 });
        if (lembut && bt % 2 === 0) nada(ac, bus, { t: tb, f: 120, f2: 50, d: .18, v: .22 });
        desis(ac, bus, { t: tb + beat / 2, d: .035, v: lembut ? .05 : .09, f: 9000, tipe: 'highpass' });
        if (sesudahDrop && !lembut) desis(ac, bus, { t: tb + beat / 4 * 3, d: .025, v: .05, f: 10000, tipe: 'highpass' });
        if (!lembut && bt % 2 === 1 && !napas) desis(ac, bus, { t: tb, d: .14, v: .16, f: 1900, q: .8 });
        if (!napas) nada(ac, bus, { t: tb + beat / 2, f: f(ak[0]) / 2, d: beat * .42, v: lembut ? .08 : .15, tipe: 'triangle', lp: 520 });
      }
      continue;
    }
    if (jenis === 'jenaka') { // musik cerita ringan: bas pizzicato + petikan marimba, tanpa kick (narasi tetap di depan)
      for (let bt = 0; bt < 4; bt++) { const tb = t + bt * beat; if (tb >= t1) break;
        nada(ac, bus, { t: tb, f: f(ak[0]) / (bt % 2 ? 1.5 : 2), d: beat * .5, v: .2, tipe: 'triangle', lp: 700 });
        for (let q = 0; q < 2; q++) { const tq = tb + q * beat / 2, nn = ak[(bt * 2 + q + bar) % ak.length] + (q ? 12 : 0); nada(ac, bus, { t: tq, f: f(nn) * 2, d: .22, v: .07, tipe: 'sine', a: .004 }); nada(ac, bus, { t: tq, f: f(nn) * 4.01, d: .08, v: .02, tipe: 'sine', a: .002 }); }
        if (bt === 3) desis(ac, bus, { t: tb + beat * .5, d: .05, v: .05, f: 6000, tipe: 'highpass' }); }
      continue;
    }
    if (jenis === 'pad' || jenis === 'tegang' || jenis === 'pulsa' || jenis === 'ceria') {
      const lama = Math.min(beat * 4, t1 - t) + .3;
      ak.forEach((n, i) => nada(ac, bus, { t, f: f(n) * (jenis === 'tegang' ? .5 : 1), d: lama, v: (jenis === 'pulsa' ? .028 : .045) / (1 + i * .3), tipe: jenis === 'tegang' ? 'sawtooth' : 'triangle', a: Math.min(.6, lama * .3), lp: jenis === 'tegang' ? 380 : 1600, pan: (i - 1) * .4, tahan: .72 }));
    }
    for (let bt = 0; bt < 4; bt++) {
      const tb = t + bt * beat; if (tb >= t1) break;
      if (jenis === 'pulsa' || jenis === 'ceria') {
        nada(ac, bus, { t: tb, f: 150, f2: 45, d: .25, v: .55 });
        desis(ac, bus, { t: tb + beat / 2, d: .04, v: .12, f: 8000, tipe: 'highpass' });
        nada(ac, bus, { t: tb + beat / 2, f: f(ak[0]) / 2, d: beat * .45, v: .18, tipe: 'triangle', lp: 600 });
        if (bt % 2 === 1) desis(ac, bus, { t: tb, d: .16, v: .18, f: 1800, q: .8 });
        if (jenis === 'ceria') nada(ac, bus, { t: tb + beat * .25, f: f(ak[(bt) % 3]) * 4, d: .18, v: .05, tipe: 'square', lp: 3000 });
      } else if (jenis === 'tegang' && bt % 2 === 0) { nada(ac, bus, { t: tb, f: 64, f2: 42, d: .14, v: .35 }); nada(ac, bus, { t: tb + .17, f: 56, f2: 38, d: .16, v: .26 }); }
    }
  }
}
/* SFX dari berkas tertanam: {berkas:'tawa', t, vol, lama, ulang} — lama = potong/ulang sampai lama itu dengan pudar 0,3 dtk */
function mainkanBerkas(ac, out, e) {
  const buf = BUFFER_SFX[e.berkas]; if (!buf) return;
  const t = Math.max(0, e.t), lama = typeof e.lama === 'string' ? Math.max(.1, (w(e.lama) ?? t + 4) - t) : (e.lama ?? (e.ulang ? 4 : buf.duration)), v = e.vol ?? 1;
  const s = ac.createBufferSource(), g = ac.createGain();
  s.buffer = buf; s.loop = !!e.ulang; g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + Math.min(.3, (e.masuk ?? .02)));
  g.gain.setValueAtTime(v, Math.max(t + .02, t + lama - .3)); g.gain.linearRampToValueAtTime(.0001, t + lama);
  s.connect(g); g.connect(out); s.start(t, e.dari || 0); s.stop(t + lama + .05);
}
async function renderAudio(sr = 48000) {
  const ac = new OfflineAudioContext(2, Math.ceil((DURASI + .05) * sr), sr);
  const komp = ac.createDynamicsCompressor(); komp.threshold.value = -10; komp.ratio.value = 8; komp.attack.value = .003; komp.release.value = .2;
  const master = ac.createGain(); master.gain.value = K.volume ?? .9; master.connect(komp); komp.connect(ac.destination);
  const sfxBus = ac.createGain(); sfxBus.gain.value = K.volumeSfx ?? 1; sfxBus.connect(master);
  for (const e of semuaSfx()) { if (e.berkas) mainkanBerkas(ac, sfxBus, e); else SFX[e.jenis](ac, sfxBus, Math.max(0, e.t), e.vol ?? 1, e); }
  [].concat(K.musik || []).forEach(m => m && m.sintesis && jadwalMusik(ac, master, m, DURASI)); // satu objek atau daftar segmen {sintesis, mulai, akhir, ...}
  if (BUFFER_MUSIK) { const mo = MUSIK_FILE || {}, vol = mo.vol ?? .35, s = ac.createBufferSource(), g = ac.createGain(); s.buffer = BUFFER_MUSIK; s.loop = mo.ulang !== false; g.gain.value = vol;
    if (SUARA && SUARA.baris && (BUFFER_NARASI || Object.keys(BUFFER_SUARA).length)) for (const b of SUARA.baris) { g.gain.setTargetAtTime(vol * (K.redamMusik ?? .3), Math.max(0, b.mulai - .12), .06); g.gain.setTargetAtTime(vol, b.mulai + b.durasi + .15, .25); }
    g.gain.setTargetAtTime(0.0001, Math.max(0, DURASI - 1.2), .35); s.connect(g); g.connect(master);
    // drop lagu (detik di lagu, dari `ketukan`) mendarat di momen terbesar film: KONFIG.musikDrop {lagu: 42.1, di: 'b16'}
    const md = K.musikDrop, off = mo.offset ?? (md ? Math.max(0, md.lagu - (w(md.di) ?? 0)) : 0); s.start(w(mo.mulai) || 0, off); }
  const vo = ac.createGain(); vo.gain.value = K.volumeSuara ?? 1.1; vo.connect(master);
  if (SUARA && SUARA.baris) for (const b of SUARA.baris) { const buf = BUFFER_SUARA[b.id]; if (!buf) continue; const s = ac.createBufferSource(); s.buffer = buf; s.connect(vo); s.start(Math.max(0, b.mulai)); }
  if (BUFFER_NARASI) { const s = ac.createBufferSource(); s.buffer = BUFFER_NARASI; s.connect(vo); s.start(Math.max(0, MULAI_NARASI)); }
  const buf = await ac.startRendering();
  // samakan kekerasan suara ke LUFS target (bawaan −14, standar YouTube/Shorts) + pembatas lembut supaya tidak pecah
  if (K.normalisasi !== false) {
    const ch = [buf.getChannelData(0), buf.getChannelData(1)], asli = ch.map(d => d.slice()), target = K.lufs ?? -14;
    const terapkan = gain => { for (let c2 = 0; c2 < 2; c2++) { const d = ch[c2], s = asli[c2]; for (let i = 0; i < d.length; i++) { let y = s[i] * gain; const a = Math.abs(y); if (a > .7) y = Math.sign(y) * (.7 + .19 * Math.tanh((a - .7) / .19)); d[i] = y; } } };
    let L0 = lufs(buf);
    if (isFinite(L0)) {
      let gain = Math.min(8, Math.pow(10, (target - L0) / 20)); terapkan(gain);
      for (let i = 0; i < 5; i++) { const L1 = lufs(buf); if (!isFinite(L1) || Math.abs(L1 - target) < .25) break; gain = Math.min(16, gain * Math.pow(10, (target - L1) / 20)); terapkan(gain); }
    }
  }
  return buf;
}
/* kekerasan terintegrasi (ITU-R BS.1770: filter-K + gerbang −70 LUFS absolut dan −10 LU relatif) */
function lufs(buf) {
  const sr = buf.sampleRate, n = buf.length, nc = Math.min(2, buf.numberOfChannels);
  // koefisien filter-K diturunkan untuk sample rate apa pun (rumus pyloudnorm)
  const bq = (b, a, x) => { const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < x.length; i++) { const v = b[0] * x[i] + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; } return y; };
  const shelf = (() => { const G = 3.99984385397, Q = .7071752369554193, fc = 1681.974450955533, A = Math.pow(10, G / 40), w0 = 2 * Math.PI * fc / sr, al = Math.sin(w0) / (2 * Q), cs = Math.cos(w0);
    const b0 = A * ((A + 1) + (A - 1) * cs + 2 * Math.sqrt(A) * al), b1 = -2 * A * ((A - 1) + (A + 1) * cs), b2 = A * ((A + 1) + (A - 1) * cs - 2 * Math.sqrt(A) * al), a0 = (A + 1) - (A - 1) * cs + 2 * Math.sqrt(A) * al, a1 = 2 * ((A - 1) - (A + 1) * cs), a2 = (A + 1) - (A - 1) * cs - 2 * Math.sqrt(A) * al;
    return [[b0 / a0, b1 / a0, b2 / a0], [1, a1 / a0, a2 / a0]]; })();
  const hp = (() => { const Q = .5003270373238773, fc = 38.13547087602444, w0 = 2 * Math.PI * fc / sr, al = Math.sin(w0) / (2 * Q), cs = Math.cos(w0), a0 = 1 + al;
    return [[(1 + cs) / 2 / a0, -(1 + cs) / a0, (1 + cs) / 2 / a0], [1, -2 * cs / a0, (1 - al) / a0]]; })();
  const kw = []; for (let c2 = 0; c2 < nc; c2++) kw.push(bq(hp[0], hp[1], bq(shelf[0], shelf[1], buf.getChannelData(c2))));
  const blok = Math.round(.4 * sr), hop = Math.round(.1 * sr), z = [];
  const pre = kw.map(x => { const p = new Float64Array(x.length + 1); for (let i = 0; i < x.length; i++) p[i + 1] = p[i] + x[i] * x[i]; return p; });
  for (let s0 = 0; s0 + blok <= n; s0 += hop) { let sum = 0; for (const p of pre) sum += (p[s0 + blok] - p[s0]) / blok; z.push(sum); }
  const ke = v => -0.691 + 10 * Math.log10(Math.max(1e-12, v)), abs = z.filter(v => ke(v) > -70); if (!abs.length) return -Infinity;
  const rel = ke(abs.reduce((a, b) => a + b, 0) / abs.length) - 10, g = abs.filter(v => ke(v) > rel);
  return ke(g.reduce((a, b) => a + b, 0) / Math.max(1, g.length));
}
let CEK_AUDIO = null;
async function cekAudio() { const b = await audioPratinjau(); let pk = 0; for (let c2 = 0; c2 < b.numberOfChannels; c2++) { const d = b.getChannelData(c2); for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > pk) pk = a; } } CEK_AUDIO = { lufs: +lufs(b).toFixed(1), puncakDb: +(20 * Math.log10(Math.max(1e-6, pk))).toFixed(1) }; return CEK_AUDIO; }
let CACHE_AUDIO = null;
async function audioPratinjau() { if (!CACHE_AUDIO) CACHE_AUDIO = renderAudio(48000); return CACHE_AUDIO; }
