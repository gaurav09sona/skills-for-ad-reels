
/* ------------------------------------------------------------- pemutar + UI */
let WAKTU = 0, MAIN = false, MULAI_PERF = 0, MULAI_T = 0, AC_PRATINJAU = null, SUMBER = null, BISU = false;
const $ = id => document.getElementById(id);
function tampilkan(teks) { const p = $('panel'); p.innerHTML = '<span class="tutup" onclick="this.parentNode.style.display=\'none\'">✕</span>' + teks; p.style.display = 'block'; }
function unduh(url, nama) { const a = document.createElement('a'); a.href = url; a.download = nama; document.body.appendChild(a); a.click(); a.remove(); }
const namaFile = ext => (K.judul || 'motion-ui-produk').replace(/[\\/:*?"<>|]+/g, '').trim() + ext;
function pasUkuran() {
  if (MODE_RENDER) { KANVAS.style.width = W + 'px'; KANVAS.style.height = H + 'px'; return; }
  const box = $('panggung').getBoundingClientRect(), s = Math.min((box.width - 20) / W, (box.height - 20) / H);
  KANVAS.style.width = Math.floor(W * s) + 'px'; KANVAS.style.height = Math.floor(H * s) + 'px';
}
function perbaruiUI() { $('waktu').textContent = WAKTU.toFixed(2) + ' / ' + DURASI.toFixed(2); $('geser').value = DURASI ? WAKTU / DURASI : 0; $('main').textContent = MAIN ? '❚❚' : '▶'; }
function tandaAdegan() { $('tanda').innerHTML = A.map(a => `<i title="${a.id} · ${a.masuk}" style="position:absolute;left:${a.mulai / DURASI * 100}%;width:2px;height:6px;background:${a.masuk === 'potong' ? '#ff5a5a' : '#4f7bff'}"></i>`).join(''); }
async function putar() {
  if (WAKTU >= DURASI - .02) WAKTU = 0;
  MAIN = true; MULAI_PERF = performance.now(); MULAI_T = WAKTU; perbaruiUI();
  if (!BISU) {
    try {
      AC_PRATINJAU = AC_PRATINJAU || new AudioContext(); await AC_PRATINJAU.resume();
      const buf = await audioPratinjau(); if (!MAIN) return;
      SUMBER = AC_PRATINJAU.createBufferSource(); SUMBER.buffer = buf; SUMBER.connect(AC_PRATINJAU.destination);
      const t0 = AC_PRATINJAU.currentTime + .05; SUMBER.start(t0, WAKTU); MULAI_PERF = performance.now() + 50; MULAI_T = WAKTU;
    } catch (e) { console.warn(e); }
  }
  requestAnimationFrame(langkah);
}
function jeda() { MAIN = false; try { SUMBER && SUMBER.stop(); } catch (e) {} SUMBER = null; hentikanKlip(); perbaruiUI(); }
function langkah() {
  if (!MAIN) return;
  WAKTU = Math.min(DURASI, MULAI_T + (performance.now() - MULAI_PERF) / 1000);
  seek(WAKTU); perbaruiUI();
  if (WAKTU >= DURASI) { jeda(); return; }
  requestAnimationFrame(langkah);
}
async function eksporTombol(hijau) {
  jeda(); const btn = $(hijau ? 'hijau' : 'ekspor'), label = btn.textContent; btn.disabled = true;
  try { const blob = await eksporMP4({ hijau, progres: (p, s) => { btn.textContent = Math.round(p * 100) + '%'; tampilkan('Mengekspor… ' + s); } });
    const nama = namaFile((hijau ? ' - hijau' : '') + (blob.type.includes('webm') ? '.webm' : '.mp4'));
    unduh(URL.createObjectURL(blob), nama); tampilkan(`Selesai: ${nama} (${(blob.size / 1e6).toFixed(1)} MB). Cek folder Unduhan.` + (hijau ? '\nDi CapCut: taruh di atas video Anda → Hapus latar → Chroma key → pilih hijau.' : '')); }
  catch (e) { console.error(e); tampilkan('<b>Ekspor gagal</b>\n' + e.message); }
  btn.disabled = false; btn.textContent = label;
}
function pasangUI() {
  $('main').onclick = () => (MAIN ? jeda() : putar());
  $('geser').oninput = e => { jeda(); WAKTU = +e.target.value * DURASI; siapkanBingkai(WAKTU).then(() => { seek(WAKTU); perbaruiUI(); }); };
  $('hd').onclick = () => { aturSkala(SK === 1 ? .5 : 1); $('hd').textContent = SK === 1 ? 'HD' : 'Cepat'; seek(WAKTU); };
  $('bisu').onclick = () => { BISU = !BISU; $('bisu').textContent = BISU ? '🔇' : '🔊'; if (MAIN) { jeda(); putar(); } };
  $('cek').onclick = async () => { jeda(); tampilkan('Mengecek…'); const r = await hasilCek(); const ru = r.ringkas || {};
    const ring = [`${ru.adegan} adegan`, `${ru.elemen} elemen`, `${ru.bunyi} bunyi`, `diam ${ru.persenDiam}%`, ru.narasiMulai !== undefined ? `narasi mulai ${ru.narasiMulai} dtk` : '', r.audio ? `${r.audio.lufs} LUFS` : ''].filter(Boolean).join(' · ');
    tampilkan(`<b>${r.beres ? 'BERES' : 'ADA MASALAH'}</b> · durasi ${r.durasi.toFixed(2)} dtk\n${ring}\n\n` + (r.salah.length ? '<b>SALAH</b>\n' + r.salah.join('\n') + '\n\n' : '') + (r.saran.length ? '<b>SARAN</b>\n' + r.saran.join('\n') : 'Tidak ada saran.')); };
  $('kontak').onclick = async () => { jeda(); unduh(await lembarKontak(), namaFile(' - kontak.jpg')); };
  $('thumb').onclick = async () => { jeda(); unduh(await thumbnail(), namaFile(' - thumbnail.png')); };
  $('muat').onchange = async e => {
    const files = [...e.target.files]; if (!files.length) return; jeda();
    const ac = new OfflineAudioContext(2, 1, 48000);
    for (const f of files) {
      if (f.type.startsWith('video/')) { await pasangKlip('muat', URL.createObjectURL(f)); continue; }
      const buf = await ac.decodeAudioData(await f.arrayBuffer()), stem = f.name.replace(/\.[^.]+$/, '').toLowerCase();
      if (/musik|music|bgm|backsound/.test(stem)) { BUFFER_MUSIK = buf; MUSIK_FILE = { vol: .35 }; continue; }
      BUFFER_NARASI = buf;
    }
    CACHE_AUDIO = null; await muatUlang(); tampilkan('Dimuat.');
  };
  $('ekspor').onclick = () => eksporTombol(false);
  $('hijau').onclick = () => eksporTombol(true);
  window.addEventListener('keydown', e => {
    if (e.target.tagName === 'INPUT') return;
    if (e.code === 'Space') { e.preventDefault(); MAIN ? jeda() : putar(); }
    if (e.code === 'ArrowRight' || e.code === 'ArrowLeft') { jeda(); WAKTU = jepit(WAKTU + (e.code === 'ArrowRight' ? 1 : -1) * (e.shiftKey ? 1 : 1 / FPS), 0, DURASI); siapkanBingkai(WAKTU).then(() => { seek(WAKTU); perbaruiUI(); }); }
  });
  window.addEventListener('resize', pasUkuran);
}
async function muatUlang() { await siapkanSuara(); susunAdegan(); tandaAdegan(); CACHE_AUDIO = null; await siapkanBingkai(WAKTU); seek(WAKTU); perbaruiUI(); }

/* ------------------------------------------------------------- mulai */
(async () => {
  if (MODE_RENDER) document.body.classList.add('render');
  aturSkala(SK); pasUkuran(); pasangUI();
  // kanvas tidak memicu pemuatan huruf: semua wajah huruf dimuat dulu supaya bingkai pertama pun memakai huruf yang benar
  try { await Promise.all([...document.fonts].map(f => f.load().catch(() => null))); await document.fonts.ready; } catch (e) {}
  await muatKlip(); await muatGambar();
  await muatUlang();
  WAKTU = jepit(parseFloat(Q.get('t')) || 0, 0, DURASI); await siapkanBingkai(WAKTU); seek(WAKTU); perbaruiUI();
  if (!MODE_RENDER) $('hd').textContent = SK === 1 ? 'HD' : 'Cepat';
  SIAP = true; window.SIAP = true;
  if (catatan.length) tampilkan('<b>Catatan</b>\n' + catatan.join('\n'));
  if (Q.has('cek')) $('cek').click();
})();
// untuk otomatisasi: seek(t), siapkanBingkai(t) (async), DURATION, FPS, hasilCek(), cekAudio(), lembarKontak(), thumbnail(), eksporMP4({hijau, blur})
Object.defineProperty(window, 'DURATION', { get: () => DURASI });
Object.assign(window, { seek, siapkanBingkai, hasilCek, cekAudio, lembarKontak, thumbnail, eksporMP4, FPS, gambarBingkaiEkspor });
