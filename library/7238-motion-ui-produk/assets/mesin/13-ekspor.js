/* ------------------------------------------------------------- penyusun MP4 (ISO BMFF) mandiri */
const MP4 = (() => {
  const te = new TextEncoder();
  const cat = arr => { let n = 0; for (const a of arr) n += a.length; const o = new Uint8Array(n); let p = 0; for (const a of arr) { o.set(a, p); p += a.length; } return o; };
  const u8 = v => Uint8Array.of(v & 255), u16 = v => Uint8Array.of((v >> 8) & 255, v & 255), u24 = v => Uint8Array.of((v >> 16) & 255, (v >> 8) & 255, v & 255);
  const u32 = v => Uint8Array.of((v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255), s4 = s => te.encode(s);
  const box = (tipe, ...isi) => { const b = cat(isi.flat(Infinity)); return cat([u32(b.length + 8), s4(tipe), b]); };
  const fbox = (tipe, v, fl, ...isi) => box(tipe, u8(v), u24(fl), ...isi);
  const MATRIKS = [0x00010000, 0, 0, 0, 0x00010000, 0, 0, 0, 0x40000000].map(u32);
  const runs = arr => { const r = []; for (const v of arr) { if (r.length && r[r.length - 1][1] === v) r[r.length - 1][0]++; else r.push([1, v]); } return r; };
  const desk = (tag, isi) => { const b = cat(isi.flat(Infinity)), n = b.length; return cat([u8(tag), Uint8Array.of(0x80 | ((n >> 21) & 127), 0x80 | ((n >> 14) & 127), 0x80 | ((n >> 7) & 127), n & 127), b]); };
  function stbl(tr, offsets) {
    const st = runs(tr.sampel.map(s => s.dur));
    const isi = [
      fbox('stsd', 0, 0, u32(1), tr.entri),
      fbox('stts', 0, 0, u32(st.length), st.map(([n, d]) => [u32(n), u32(d)])),
    ];
    if (tr.video) { const key = tr.sampel.map((s, i) => (s.key ? i + 1 : 0)).filter(Boolean); if (key.length < tr.sampel.length) isi.push(fbox('stss', 0, 0, u32(key.length), key.map(u32))); }
    if (tr.video && tr.sampel.some(s => s.cto)) { const ct = runs(tr.sampel.map(s => s.cto || 0)); isi.push(fbox('ctts', 0, 0, u32(ct.length), ct.map(([n, o]) => [u32(n), u32(o)]))); }
    isi.push(fbox('stsc', 0, 0, u32(1), u32(1), u32(1), u32(1)));
    isi.push(fbox('stsz', 0, 0, u32(0), u32(tr.sampel.length), tr.sampel.map(s => u32(s.data.length))));
    isi.push(fbox('stco', 0, 0, u32(offsets.length), offsets.map(u32)));
    return box('stbl', ...isi);
  }
  function trak(tr, id, offsets) {
    const durMedia = tr.sampel.reduce((n, s) => n + s.dur, 0), durFilm = Math.round(durMedia / tr.ts * 1000);
    tr._durFilm = durFilm;
    return box('trak',
      fbox('tkhd', 0, 3, u32(0), u32(0), u32(id), u32(0), u32(durFilm), u32(0), u32(0), u16(0), u16(0), u16(tr.video ? 0 : 0x0100), u16(0), MATRIKS, u32(tr.video ? tr.w * 65536 : 0), u32(tr.video ? tr.h * 65536 : 0)),
      box('mdia',
        fbox('mdhd', 0, 0, u32(0), u32(0), u32(tr.ts), u32(durMedia), u16(0x55C4), u16(0)),
        fbox('hdlr', 0, 0, u32(0), s4(tr.video ? 'vide' : 'soun'), u32(0), u32(0), u32(0), s4(tr.video ? 'VideoHandler' : 'SoundHandler'), u8(0)),
        box('minf', tr.video ? fbox('vmhd', 0, 1, u16(0), u16(0), u16(0), u16(0)) : fbox('smhd', 0, 0, u16(0), u16(0)),
          box('dinf', fbox('dref', 0, 0, u32(1), fbox('url ', 0, 1))), stbl(tr, offsets))));
  }
  function entriAvc(w, h, avcC) { return box('avc1', new Uint8Array(6), u16(1), u16(0), u16(0), u32(0), u32(0), u32(0), u16(w), u16(h), u32(0x00480000), u32(0x00480000), u32(0), u16(1), new Uint8Array(32), u16(0x0018), u16(0xffff), box('avcC', avcC)); }
  function entriAac(sr, ch, asc, bitrate) {
    return box('mp4a', new Uint8Array(6), u16(1), u32(0), u32(0), u16(ch), u16(16), u16(0), u16(0), u32(sr * 65536),
      fbox('esds', 0, 0, desk(3, [u16(1), u8(0), desk(4, [u8(0x40), u8(0x15), u24(0), u32(bitrate), u32(bitrate), desk(5, [asc])]), desk(6, [u8(2)])])));
  }
  function entriOpus(sr, ch, preskip) { return box('Opus', new Uint8Array(6), u16(1), u32(0), u32(0), u16(ch), u16(16), u16(0), u16(0), u32(48000 * 65536), box('dOps', u8(0), u8(ch), u16(preskip), u32(sr), u16(0), u8(0))); }
  /** trek: [{video:true, w, h, ts, entri, sampel:[{data, dur, key, cto}]}, {ts, entri, sampel}] → Blob MP4 (moov di depan) */
  function susun(trek) {
    const ftyp = box('ftyp', s4('isom'), u32(512), s4('isom'), s4('iso2'), s4('avc1'), s4('mp41'));
    const buatMoov = offs => {
      const traks = trek.map((tr, i) => trak(tr, i + 1, offs[i]));
      const dur = Math.max(...trek.map(tr => tr._durFilm || 0));
      return box('moov', fbox('mvhd', 0, 0, u32(0), u32(0), u32(1000), u32(dur), u32(0x00010000), u16(0x0100), u16(0), u32(0), u32(0), MATRIKS, new Uint8Array(24), u32(trek.length + 1)), ...traks);
    };
    const nol = trek.map(tr => tr.sampel.map(() => 0));
    const pjgMoov = buatMoov(nol).length;
    let pos = ftyp.length + pjgMoov + 8; const offs = trek.map(tr => tr.sampel.map(s => { const o = pos; pos += s.data.length; return o; }));
    const moov = buatMoov(offs), ukMdat = pos - (ftyp.length + pjgMoov);
    const bagian = [ftyp, moov, u32(ukMdat), s4('mdat')]; trek.forEach(tr => tr.sampel.forEach(s => bagian.push(s.data)));
    return new Blob(bagian, { type: 'video/mp4' });
  }
  return { susun, entriAvc, entriAac, entriOpus };
})();

/* ------------------------------------------------------------- ekspor MP4 (WebCodecs, bingkai demi bingkai) */
async function pilihKodekVideo(fps, bitrate) {
  const daftar = fps > 30 ? ['avc1.64002A', 'avc1.640033', 'avc1.4D002A', 'avc1.42002A'] : ['avc1.640028', 'avc1.640032', 'avc1.4D0028', 'avc1.42E028', 'avc1.42001F'];
  for (const codec of daftar) for (const hw of (K.encoderPerangkatKeras ? ['prefer-hardware', 'no-preference', 'prefer-software'] : ['prefer-software'])) { // encoder perangkat keras H.264 membuat Chrome crash di PC ini (AMD, Des 2026)
    const cfg = { codec, width: W, height: H, bitrate, framerate: fps, avc: { format: 'avc' }, hardwareAcceleration: hw, latencyMode: 'quality' };
    try { const r = await VideoEncoder.isConfigSupported(cfg); if (r.supported) return r.config; } catch (e) {}
  }
  return null;
}
async function pilihKodekAudio(sr) {
  for (const c of [{ codec: 'mp4a.40.2', sampleRate: sr, numberOfChannels: 2, bitrate: 192000 }, { codec: 'opus', sampleRate: 48000, numberOfChannels: 2, bitrate: 160000 }]) {
    try { const r = await AudioEncoder.isConfigSupported(c); if (r.supported) return r.config; } catch (e) {}
  }
  return null;
}
/* blur gerak dari subbingkai: n sampel tersebar di rana 180° (setengah interval bingkai), dirata-rata; benda diam tetap tajam */
const AKUM = document.createElement('canvas');
async function gambarBingkaiEkspor(t, fps, n) {
  n = Math.max(1, Math.round(n));
  if (n <= 1) { await siapkanBingkai(t); seek(t); return; }
  if (AKUM.width !== KANVAS.width || AKUM.height !== KANVAS.height) { AKUM.width = KANVAS.width; AKUM.height = KANVAS.height; }
  const ak = AKUM.getContext('2d'), rana = (K.rana ?? .5) / fps;
  for (let k = 0; k < n; k++) {
    const ts = jepit(t + (k / (n - 1) - .5) * rana, 0, DURASI);
    await siapkanBingkai(ts); seek(ts);
    ak.globalAlpha = 1 / (k + 1); ak.drawImage(KANVAS, 0, 0);
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.drawImage(AKUM, 0, 0);
}
async function eksporMP4Inti(opsi = {}) {
  // bitrate: KONFIG.bitrate (Mbps) atau otomatis 7–9 Mbps, dibatasi supaya file ≤ ±46 MB (batas unggah 50 MB)
  const fps = opsi.fps || FPS, progres = opsi.progres || (() => {});
  const bitrate = opsi.bitrate || (K.bitrate ? K.bitrate * 1e6 : Math.round(Math.max(2.5e6, Math.min(fps > 30 ? 9e6 : 7e6, 46 * 8e6 / Math.max(1, DURASI) - 220000))));
  if (!('VideoEncoder' in window)) return rekamRealtime(progres);
  const cfgV = await pilihKodekVideo(fps, bitrate); if (!cfgV) return rekamRealtime(progres);
  const skalaLama = SK; aturSkala(1);
  const sampelV = []; let avcC = null, galat = null;
  const enc = new VideoEncoder({ output: (ch, meta) => { if (meta && meta.decoderConfig && meta.decoderConfig.description && !avcC) avcC = new Uint8Array(meta.decoderConfig.description instanceof ArrayBuffer ? meta.decoderConfig.description : meta.decoderConfig.description.buffer.slice(meta.decoderConfig.description.byteOffset, meta.decoderConfig.description.byteOffset + meta.decoderConfig.description.byteLength)); const d = new Uint8Array(ch.byteLength); ch.copyTo(d); sampelV.push({ data: d, key: ch.type === 'key', ts: ch.timestamp }); }, error: e => (galat = e) });
  enc.configure(cfgV);
  const n = Math.round(DURASI * fps), dt = 1e6 / fps;
  for (let i = 0; i < n; i++) {
    if (galat) break;
    await gambarBingkaiEkspor(i / fps, fps, opsi.blur ?? K.blur ?? 1);
    const fr = new VideoFrame(KANVAS, { timestamp: Math.round(i * dt), duration: Math.round(dt) });
    enc.encode(fr, { keyFrame: i % (fps * 2) === 0 }); fr.close();
    if (enc.encodeQueueSize > 4) await new Promise(r => { const f = () => { if (enc.encodeQueueSize <= 2) r(); else setTimeout(f, 2); }; f(); });
    if (i % 6 === 0) { progres(i / n * .9, `Video ${i}/${n}`); await new Promise(r => setTimeout(r, 0)); }
  }
  await enc.flush(); enc.close();
  if (galat) { aturSkala(skalaLama); throw galat; }
  const tsV = 90000, durV = Math.round(tsV / fps);
  sampelV.sort((a, b) => 0); // urutan keluaran = urutan dekode
  const trek = [{ video: true, w: W, h: H, ts: tsV, entri: MP4.entriAvc(W, H, avcC), sampel: sampelV.map((s, i) => ({ data: s.data, dur: durV, key: s.key, cto: Math.max(0, Math.round(s.ts * tsV / 1e6) - i * durV) })) }];
  // audio
  progres(.92, 'Audio…');
  if ('AudioEncoder' in window && opsi.bisu !== true) {
    try {
      const sr = 48000, buf = await renderAudio(sr), cfgA = await pilihKodekAudio(sr);
      if (cfgA) {
        const sampelA = []; let desc = null;
        const ae = new AudioEncoder({ output: (ch, meta) => { if (meta && meta.decoderConfig && meta.decoderConfig.description && !desc) { const d0 = meta.decoderConfig.description; desc = new Uint8Array(d0 instanceof ArrayBuffer ? d0 : d0.buffer.slice(d0.byteOffset, d0.byteOffset + d0.byteLength)); } const d = new Uint8Array(ch.byteLength); ch.copyTo(d); sampelA.push({ data: d, durUs: ch.duration }); }, error: e => (galat = e) });
        ae.configure(cfgA);
        const L = buf.getChannelData(0), R = buf.getChannelData(1), blok = 4800;
        for (let i = 0; i < L.length; i += blok) {
          const m = Math.min(blok, L.length - i), data = new Float32Array(m * 2); data.set(L.subarray(i, i + m), 0); data.set(R.subarray(i, i + m), m);
          const ad = new AudioData({ format: 'f32-planar', sampleRate: sr, numberOfFrames: m, numberOfChannels: 2, timestamp: Math.round(i / sr * 1e6), data }); ae.encode(ad); ad.close();
        }
        await ae.flush(); ae.close();
        const aac = cfgA.codec.startsWith('mp4a'), frame = aac ? 1024 : 960;
        let entri;
        if (aac) { const asc = desc && desc.length ? desc : Uint8Array.of(0x11, 0x90); entri = MP4.entriAac(sr, 2, asc, 192000); }
        else { const pre = desc && desc.length >= 12 ? desc[10] | (desc[11] << 8) : 312; entri = MP4.entriOpus(48000, 2, pre); }
        trek.push({ ts: sr, entri, sampel: sampelA.map(s => ({ data: s.data, dur: s.durUs ? Math.round(s.durUs * sr / 1e6) : frame })) });
      }
    } catch (e) { console.warn('Audio gagal, video tanpa suara:', e); catatan.push('Audio gagal dikodekan: ' + e.message); }
  }
  const blob = MP4.susun(trek);
  aturSkala(skalaLama); seek(WAKTU);
  progres(1, 'Selesai'); return blob;
}
/* cadangan: rekam waktu nyata (MediaRecorder) bila WebCodecs tidak ada */
async function rekamRealtime(progres) {
  const tipe = ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm'].find(t => window.MediaRecorder && MediaRecorder.isTypeSupported(t));
  if (!tipe) throw new Error('Browser ini tidak bisa mengekspor video. Pakai Chrome atau Edge terbaru.');
  const skalaLama = SK; aturSkala(1);
  const ac = new AudioContext(), tujuan = ac.createMediaStreamDestination(), buf = await renderAudio(ac.sampleRate);
  const aliran = KANVAS.captureStream(FPS); tujuan.stream.getAudioTracks().forEach(t => aliran.addTrack(t));
  const rek = new MediaRecorder(aliran, { mimeType: tipe, videoBitsPerSecond: 12e6 }), potong = [];
  rek.ondataavailable = e => e.data.size && potong.push(e.data);
  const selesai = new Promise(r => (rek.onstop = r));
  const src = ac.createBufferSource(); src.buffer = buf; src.connect(tujuan);
  rek.start(); const t0 = ac.currentTime + .1; src.start(t0);
  await new Promise(r => { const f = () => { const t = ac.currentTime - t0; if (t >= DURASI) return r(); seek(Math.max(0, t)); progres(t / DURASI, 'Merekam waktu nyata ' + t.toFixed(1) + ' dtk'); requestAnimationFrame(f); }; f(); });
  rek.stop(); await selesai; ac.close(); aturSkala(skalaLama); seek(WAKTU);
  return new Blob(potong, { type: tipe.split(';')[0] });
}

/* ------------------------------------------------------------- ekspor: biasa atau latar hijau (untuk ditumpuk di CapCut) */
async function eksporMP4(opsi = {}) {
  HIJAU = !!opsi.hijau;
  try { return await eksporMP4Inti(opsi); }
  finally { HIJAU = false; seek(WAKTU); }
}
