"""Alat bantu Claude untuk skill motion-ui-produk.

Videonya sendiri SATU file HTML mandiri: mesin (assets/mesin/*.js), huruf OFL (assets/huruf/), cek kualitas, dan encoder
MP4 (WebCodecs) ada di dalam HTML, jadi pengguna cukup membukanya di Chrome/Edge lalu menekan "Ekspor MP4". Skrip ini
merakit file itu, membuat narasi, memotong jeda video mentah, mengukur ketukan lagu, dan "menekan tombolnya" di
browser tanpa layar (Playwright) supaya Claude bisa melihat bingkai dan mengekspor.

  rakit     <konfig.js> <keluar.html> [--naskah naskah.txt --narasi narasi.mp3 --kata kata.json] [--potong segmen.json]
            [--klip nama=video.mp4 ...] [--gambar nama=berkas ...] [--musik musik.mp3 --vol-musik 0.35 --musik-sekali]
            [--sfx DIR] [--rapatkan 0.4] [--laju-narasi 1.1] [--mulai 0.05] [--webm]
  suara     <naskah.txt> <folder_audio> [--edge] [--suara ID] [--laju +8%] [--perkiraan]   → narasi.mp3 + kata.json
  kata      <naskah.txt> <rekaman> <kata.json> [--model small] [--bahasa id]             → waktu kata rekaman sendiri
  transkrip <video_atau_audio> <folder> [--model small] [--bahasa id]                     → narasi.mp3 + kata.json + naskah.txt
  potong    <video> <folder> [--jeda 0.4] [--sisa 0.12] [--buang-kata eh,ehm,em] [--buang 12.3-15.8,...] [--urut 2,0,1]
            → video mentah dipotong otomatis (jeda, kata ragu, take buang): potong.mp4 + narasi.mp3 + kata.json +
              naskah.txt + segmen.json (titik potong di video hasil untuk zoom berganti tiap potongan)
  ketukan   <lagu.mp3> [--keluar ketukan.json] [--bpm 120]                               → BPM, ketukan, bar, drop
  cek       <film.html>                                  cek kualitas (JSON), kode keluar 0 = BERES
  kontak    <film.html> <keluar.jpg> [--n 24 | --t 1,2.5,4 | --ketukan]   (--ketukan: satu bingkai per ketukan KONFIG.bpm)
  bingkai   <film.html> <detik> <keluar.png>
  thumbnail <film.html> <keluar.png>
  ekspor    <film.html> <keluar.mp4> [--fps 30] [--blur 3] [--hijau]   (--blur: subbingkai blur gerak; 1 = mati, cepat)

Di PC Windows ini panggil dengan Python312 (alias "python" rusak):
  C:\\Users\\ASUS\\AppData\\Local\\Programs\\Python\\Python312\\python.exe -X utf8 scripts\\jalankan.py …
"""
import argparse, base64, io, json, mimetypes, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
TEMPLAT = AKAR / 'assets' / 'templat.html'
MESIN = AKAR / 'assets' / 'mesin'
HURUF = AKAR / 'assets' / 'huruf'
KUNCI_FILE = Path(r'D:\automation\Video AI\_elevenlabs\api_key.txt')
SUARA_BAWAAN = 'nPczCjzI2devNBz1zQrb'   # Brian (suara bawaan ElevenLabs; teruji bahasa Indonesia dengan eleven_v3)
EDGE_BAWAAN = 'id-ID-ArdiNeural'
# keluarga CSS → (berkas, gaya, berat)
DAFTAR_HURUF = [('MDInter', 'Inter.ttf', 'normal', '100 900'), ('MDSerif', 'InstrumentSerif-Regular.ttf', 'normal', '400'),
                ('MDSerif', 'InstrumentSerif-Italic.ttf', 'italic', '400'), ('MDMono', 'GeistMono-Regular.ttf', 'normal', '100 500'),
                ('MDMono', 'GeistMono-Bold.ttf', 'normal', '600 900'), ('MDKondensasi', 'BigShoulders-Bold.ttf', 'normal', '100 900'),
                ('MDBricolage', 'BricolageGrotesque-Bold.ttf', 'normal', '100 900')]


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


def data_uri(berkas, tipe=None):
    p = Path(berkas)
    tipe = tipe or mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
    return f'data:{tipe};base64,' + base64.b64encode(p.read_bytes()).decode('ascii')


def baca_naskah(berkas):
    baris = []
    for s in [x.strip() for x in Path(berkas).read_text(encoding='utf-8').splitlines()]:
        if not s or s.startswith('#'):
            continue
        m = re.match(r'^\s*([A-Za-z]{1,4}\d{1,3})\s*[|:]\s*(.+)$', s)
        baris.append({'id': m.group(1), 'teks': m.group(2).strip()} if m else {'id': f'L{len(baris) + 1:02d}', 'teks': s})
    return baris


def teks_ucap(baris):
    return ' '.join(re.sub(r'[*_\[\]~]', '', b['teks']).replace('|', ' ') for b in baris)


# ---------------------------------------------------------------- suara
def huruf_ke_kata(teks, mulai, akhir):
    kata, cur, a, z = [], '', None, None
    for ch, s, e in zip(teks, mulai, akhir):
        if ch.isspace():
            if cur:
                kata.append([round(a, 3), round(z, 3), cur]); cur = ''
            continue
        if not cur:
            a = s
        cur += ch; z = e
    if cur:
        kata.append([round(a, 3), round(z, 3), cur])
    return kata


def ringkas_tempo(kata, label):
    if not kata:
        print(f'{label}: tanpa waktu kata'); return
    dur = kata[-1][1] - kata[0][0]
    print(f'{label}: {len(kata)} kata, suara {kata[0][0]:.2f}–{kata[-1][1]:.2f} dtk ({dur:.1f} dtk), {len(kata) / max(.1, dur / 60):.0f} kata/menit')


def suara_eleven(a, baris, keluar):
    teks = teks_ucap(baris)
    if a.perkiraan:
        print(f'perkiraan kredit ElevenLabs: ±{len(teks)} karakter ({len(baris)} baris, {len(teks.split())} kata)'); return
    kunci = os.environ.get('ELEVENLABS_API_KEY') or (KUNCI_FILE.read_text(encoding='utf-8').strip() if KUNCI_FILE.exists() else '')
    if not kunci:
        sys.exit(f'kunci ElevenLabs tidak ada ({KUNCI_FILE} atau ELEVENLABS_API_KEY)')
    url = f'https://api.elevenlabs.io/v1/text-to-speech/{a.suara or SUARA_BAWAAN}/with-timestamps?output_format=mp3_44100_128'
    badan = {'text': teks, 'model_id': a.model, 'language_code': 'id', 'voice_settings': {'stability': a.stabil, 'similarity_boost': .8}}
    req = urllib.request.Request(url, data=json.dumps(badan).encode(), headers={'xi-api-key': kunci, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'ElevenLabs menolak: {e.code} {e.read()[:400]!r}')
    (keluar / 'narasi.mp3').write_bytes(base64.b64decode(d['audio_base64']))
    al = d.get('alignment') or d.get('normalized_alignment') or {}
    kata = huruf_ke_kata(al.get('characters', []), al.get('character_start_times_seconds', []), al.get('character_end_times_seconds', []))
    (keluar / 'kata.json').write_text(json.dumps(kata, ensure_ascii=False), encoding='utf-8')
    print(f'ok {keluar / "narasi.mp3"} · {len(teks)} karakter · model {a.model}')
    ringkas_tempo(kata, 'ElevenLabs')


def samakan_kata(kata, naskah):
    norm = lambda s: re.sub(r'[^0-9a-zà-ÿ]', '', s.lower())
    hasil, j = [], 0
    for k in naskah:
        sasaran, a, z, isi = norm(k), None, None, ''
        while j < len(kata) and (not sasaran or len(isi) < len(sasaran)):
            if a is None:
                a = kata[j][0]
            isi += norm(kata[j][2]); z = kata[j][1]; j += 1
            if not sasaran:
                break
        if a is None:
            a = z = hasil[-1][1] if hasil else 0
        hasil.append([a, z, k])
    return hasil


def suara_edge(a, baris, keluar):
    import asyncio
    import edge_tts
    teks = teks_ucap(baris)

    async def jalan():
        kom = edge_tts.Communicate(teks, a.suara or EDGE_BAWAAN, rate=a.laju, boundary='WordBoundary')
        audio, kata = bytearray(), []
        async for ch in kom.stream():
            if ch['type'] == 'audio':
                audio.extend(ch['data'])
            elif ch['type'] == 'WordBoundary':
                m = ch['offset'] / 1e7
                kata.append([round(m, 3), round(m + ch['duration'] / 1e7, 3), ch['text']])
        return bytes(audio), kata
    audio, kata = asyncio.run(jalan())
    (keluar / 'narasi.mp3').write_bytes(audio)
    kn = teks.split()
    if len(kata) != len(kn):
        kata = samakan_kata(kata, kn)
    (keluar / 'kata.json').write_text(json.dumps(kata, ensure_ascii=False), encoding='utf-8')
    print(f'ok {keluar / "narasi.mp3"} · Edge {a.suara or EDGE_BAWAAN} · laju {a.laju}')
    ringkas_tempo(kata, 'Edge TTS')


def suara(a):
    baris = baca_naskah(a.naskah)
    keluar = Path(a.folder); keluar.mkdir(parents=True, exist_ok=True)
    (suara_edge if a.edge else suara_eleven)(a, baris, keluar)


def whisper_kata(sumber, model_nama, bahasa, petunjuk=None):
    import wave
    import numpy as np
    from faster_whisper import WhisperModel
    wav = Path(sumber).with_suffix('.16k.tmp.wav')
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', str(sumber), '-vn', '-ac', '1', '-ar', '16000', str(wav)], check=True)
    with wave.open(str(wav)) as wf:
        audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    wav.unlink()
    try:
        model = WhisperModel(model_nama, device='cpu', compute_type='int8', local_files_only=True)
    except Exception:
        model = WhisperModel(model_nama, device='cpu', compute_type='int8')
    seg, _ = model.transcribe(audio, language=bahasa, word_timestamps=True, vad_filter=False, beam_size=5, initial_prompt=petunjuk)
    return [s for s in seg]


def kata_dari_rekaman(a):
    import difflib
    seg = whisper_kata(a.rekaman, a.model, a.bahasa)
    hyp = [(w.word.strip(), float(w.start), float(w.end)) for s in seg for w in s.words if w.word.strip()]
    if not hyp:
        sys.exit('Whisper tidak menemukan suara di rekaman itu.')
    naskah = teks_ucap(baca_naskah(a.naskah)).split()
    norm = lambda s: re.sub(r'[^0-9a-zà-ÿ]', '', s.lower())
    sm = difflib.SequenceMatcher(None, [norm(w) for w in naskah], [norm(h[0]) for h in hyp], autojunk=False)
    waktu = [None] * len(naskah)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for d in range(i2 - i1):
                waktu[i1 + d] = (hyp[j1 + d][1], hyp[j1 + d][2])
        elif tag == 'replace':
            a0, a1 = hyp[j1][1], hyp[j2 - 1][2]
            for k, i in enumerate(range(i1, i2)):
                waktu[i] = (a0 + (a1 - a0) * k / (i2 - i1), a0 + (a1 - a0) * (k + 1) / (i2 - i1))
    akhir, kata = 0.0, []
    for i, w in enumerate(naskah):
        if waktu[i] is None:
            nxt = next((waktu[j][0] for j in range(i + 1, len(naskah)) if waktu[j]), akhir + .3)
            waktu[i] = (akhir, max(akhir + .04, min(nxt, akhir + .3)))
        s, e = waktu[i]; s = max(s, akhir); e = max(e, s + .04); kata.append([round(s, 3), round(e, 3), w]); akhir = e
    Path(a.keluar).write_text(json.dumps(kata, ensure_ascii=False), encoding='utf-8')
    print(f'ok {a.keluar} · {len(kata)} kata naskah, {len(hyp)} kata terdengar')
    ringkas_tempo(kata, 'Rekaman')


def transkrip(a):
    keluar = Path(a.folder); keluar.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', str(a.sumber), '-vn', '-ac', '2', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '192k', str(keluar / 'narasi.mp3')], check=True)
    seg = whisper_kata(a.sumber, a.model, a.bahasa)
    kata, baris = [], []
    for s in seg:
        ws = [w for w in s.words if w.word.strip()]
        if ws:
            kata += [[round(float(w.start), 3), round(float(w.end), 3), w.word.strip()] for w in ws]
            baris.append(' '.join(w.word.strip() for w in ws))
    if not kata:
        sys.exit('Whisper tidak menemukan ucapan di berkas itu.')
    (keluar / 'kata.json').write_text(json.dumps(kata, ensure_ascii=False), encoding='utf-8')
    (keluar / 'naskah.txt').write_text('# transkrip otomatis dari ' + Path(a.sumber).name + ' — jangan ubah kata\n' + '\n'.join(f'L{i + 1:02d} | {b}' for i, b in enumerate(baris)) + '\n', encoding='utf-8')
    print(f'ok {keluar} · {len(kata)} kata, {len(baris)} baris')
    ringkas_tempo(kata, 'Transkrip')


# ---------------------------------------------------------------- potong video mentah (mode edit)
def potong(a):
    """Buang jeda > --jeda (sisakan --sisa), kata ragu (--buang-kata), dan rentang --buang; --urut menyusun ulang segmen
    (hook di depan). Hasil satu video + audio hasil potong, waktu kata digeser, titik potong untuk zoom berganti."""
    keluar = Path(a.folder); keluar.mkdir(parents=True, exist_ok=True)
    seg = whisper_kata(a.video, a.model, a.bahasa)
    ragu = {k.strip().lower() for k in a.buang_kata.split(',') if k.strip()}
    buang = [tuple(float(x) for x in r.split('-')) for r in a.buang.split(',')] if a.buang else []
    kata = [(float(w.start), float(w.end), w.word.strip()) for s in seg for w in s.words if w.word.strip()]
    kata = [k for k in kata if re.sub(r'[^\w]', '', k[2].lower()) not in ragu and not any(b0 <= (k[0] + k[1]) / 2 <= b1 for b0, b1 in buang)]
    if not kata:
        sys.exit('Tidak ada kata yang tersisa.')
    # kelompokkan kata jadi segmen: jeda antar-kata > jeda → potong
    segmen = [[max(0, kata[0][0] - a.sisa), kata[0][1], [kata[0]]]]
    for k in kata[1:]:
        z = segmen[-1]
        if k[0] - z[1] > a.jeda:
            z[1] += a.sisa; segmen.append([k[0] - a.sisa, k[1], [k]])
        else:
            z[1] = k[1]; z[2].append(k)
    segmen[-1][1] += a.sisa + .15
    if a.urut:
        idx = [int(x) for x in a.urut.split(',')]
        segmen = [segmen[i] for i in idx if 0 <= i < len(segmen)]
    # susun filter ffmpeg: trim/atrim tiap segmen + fade audio 8 ms di sambungan, lalu concat
    f, label = [], []
    for i, (s0, s1, _) in enumerate(segmen):
        d = s1 - s0
        f.append(f'[0:v]trim=start={s0:.3f}:end={s1:.3f},setpts=PTS-STARTPTS[v{i}]')
        f.append(f'[0:a]atrim=start={s0:.3f}:end={s1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, d - .008):.3f}:d=0.008[a{i}]')
        label.append(f'[v{i}][a{i}]')
    f.append(''.join(label) + f'concat=n={len(segmen)}:v=1:a=1[v][a]')
    berkas_f = keluar / '_filter.txt'; berkas_f.write_text(';\n'.join(f), encoding='utf-8')
    hasil = keluar / 'potong.mp4'
    cmd = [ffmpeg(), '-y', '-loglevel', 'error', '-i', str(a.video), '-/filter_complex', str(berkas_f), '-map', '[v]', '-map', '[a]',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(hasil)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:  # ffmpeg lama: -filter_complex_script
        cmd[cmd.index('-/filter_complex')] = '-filter_complex_script'
        subprocess.run(cmd, check=True)
    berkas_f.unlink(missing_ok=True)
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', str(hasil), '-vn', '-ac', '2', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '192k', str(keluar / 'narasi.mp3')], check=True)
    # geser waktu kata ke video hasil
    t, kata_baru, potong_t, baris = 0.0, [], [], []
    for i, (s0, s1, ks) in enumerate(segmen):
        if i:
            potong_t.append(round(t, 3))
        kata_baru += [[round(t + k[0] - s0, 3), round(t + k[1] - s0, 3), k[2]] for k in ks]
        baris.append(' '.join(k[2] for k in ks)); t += s1 - s0
    (keluar / 'kata.json').write_text(json.dumps(kata_baru, ensure_ascii=False), encoding='utf-8')
    (keluar / 'naskah.txt').write_text('# dari potong ' + Path(a.video).name + ' — satu baris per segmen, jangan ubah kata\n' + '\n'.join(f'L{i + 1:02d} | {b}' for i, b in enumerate(baris)) + '\n', encoding='utf-8')
    (keluar / 'segmen.json').write_text(json.dumps({'segmen': [[round(s0, 3), round(s1, 3)] for s0, s1, _ in segmen], 'potong': potong_t, 'durasi': round(t, 3)}, indent=1), encoding='utf-8')
    asli = sum(1 for _ in kata)
    print(f'ok {hasil} · {len(segmen)} segmen, {round(t, 1)} dtk (dari video {segmen and round(seg[-1].end, 1)} dtk), {asli} kata')
    for i, (s0, s1, ks) in enumerate(segmen):
        print(f'  [{i}] {s0:7.2f}–{s1:7.2f}  {" ".join(k[2] for k in ks)[:90]}')


# ---------------------------------------------------------------- ketukan lagu
def ketukan(a):
    import numpy as np
    SR, HOP = 22050, 512
    raw = subprocess.run([ffmpeg(), '-loglevel', 'error', '-i', str(a.lagu), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    win = np.hanning(2048).astype(np.float32); n = 1 + (len(x) - 2048) // HOP
    fr = np.lib.stride_tricks.as_strided(x, (n, 2048), (x.strides[0] * HOP, x.strides[0]))
    S = np.log1p(np.abs(np.fft.rfft(fr * win, axis=1)) * 10)
    norm = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    env = np.concatenate([[0], norm(np.maximum(0, np.diff(S, axis=0)).sum(axis=1))]); kick = np.concatenate([[0], norm(np.maximum(0, np.diff(S[:, 1:12], axis=0)).sum(axis=1))])
    fps = SR / HOP
    if a.bpm:
        bpm = a.bpm
    else:
        ac = np.correlate(env, env, mode='full')[len(env) - 1:]; lag = np.arange(len(ac)); bpms = 60 * fps / np.maximum(lag, 1)
        ok = (bpms >= 70) & (bpms <= 180); bobot = ac * np.exp(-0.5 * (np.log2(np.maximum(bpms, 1) / 118)) ** 2)
        bpm = float(bpms[ok][np.argmax(bobot[ok])])
    idx = np.arange(len(kick)); kuat = np.maximum(kick, 0) + .5 * np.maximum(env, 0); terbaik = (-1e9, bpm, 0.0)
    for b in (np.arange(bpm - 4, bpm + 4.001, .05) if not a.bpm else [bpm]):
        per = 60 / b * fps
        for f in np.linspace(0, per, 40, endpoint=False):
            s = np.interp(np.arange(f, len(kick) - 1, per), idx, kuat).mean()
            if s > terbaik[0]:
                terbaik = (s, b, f)
    _, bpm, fase = terbaik; periode = 60 / bpm * fps
    tk = np.arange(fase, len(env), periode) / fps + 1024 / SR
    kk = np.round(tk * fps).astype(int).clip(0, len(kick) - 1); off = int(np.argmax([kick[kk[o::4]].sum() for o in range(4)])); bar = tk[off::4]
    edb = 20 * np.log10(np.array([np.sqrt(np.mean(x[int(b * SR): int((b + 60 / bpm * 4) * SR)] ** 2) + 1e-12) for b in bar]) + 1e-9)
    loncat = np.diff(edb, prepend=edb[0]); drop = float(bar[int(np.argmax(loncat[1:]) + 1)]) if len(bar) > 2 else 0.0
    hasil = {'bpm': round(bpm, 2), 'ketukan': [round(float(t), 3) for t in tk], 'bar': [round(float(t), 3) for t in bar], 'drop': round(drop, 3), 'energi_bar': [round(float(e), 1) for e in edb], 'durasi': round(len(x) / SR, 2)}
    print(f'BPM {hasil["bpm"]}, ketukan pertama {tk[0]:.3f} dtk, {len(bar)} bar, drop di {drop:.2f} dtk (bar pertama {bar[0]:.3f})')
    print(f'  KONFIG: bpm: {hasil["bpm"]}, musikDrop: {{ lagu: {drop:.3f}, di: \'b<ketukan drop film>\' }}')
    if a.keluar:
        Path(a.keluar).write_text(json.dumps(hasil, indent=1), encoding='utf-8')


# ---------------------------------------------------------------- rakit
def siapkan_klip(nama, sumber, webm, tmp):
    tmp.mkdir(parents=True, exist_ok=True)
    skala = "scale='if(gt(iw,ih),-2,min(1080,iw))':'if(gt(iw,ih),min(1080,ih),-2)'"
    if webm:
        out = tmp / f'{nama}.webm'
        cmd = [ffmpeg(), '-y', '-loglevel', 'error', '-i', str(sumber), '-an', '-vf', skala + ',fps=30', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '34', '-deadline', 'realtime', '-cpu-used', '8', '-row-mt', '1', str(out)]
    else:
        out = tmp / f'{nama}.mp4'
        cmd = [ffmpeg(), '-y', '-loglevel', 'error', '-i', str(sumber), '-an', '-vf', skala + ',fps=30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-g', '15', str(out)]
    subprocess.run(cmd, check=True)
    print(f'  klip {nama}: {out.stat().st_size / 1e6:.1f} MB')
    return out


def gambar_uri(berkas):
    """gambar besar diperkecil (sisi panjang ≤ 2400 px) supaya HTML tetap ringan; PNG transparan tetap PNG"""
    p = Path(berkas)
    try:
        from PIL import Image
        im = Image.open(p)
        if max(im.size) > 2400 or p.stat().st_size > 1.5e6:
            im.thumbnail((2400, 2400))
            buf = io.BytesIO()
            if im.mode in ('RGBA', 'LA', 'P'):
                im.save(buf, 'PNG', optimize=True); tipe = 'image/png'
            else:
                im.convert('RGB').save(buf, 'JPEG', quality=88); tipe = 'image/jpeg'
            return f'data:{tipe};base64,' + base64.b64encode(buf.getvalue()).decode('ascii')
    except Exception:
        pass
    return data_uri(p, 'image/svg+xml' if p.suffix.lower() == '.svg' else None)


def tanam_json(html, id_, isi):
    blok = json.dumps(isi, ensure_ascii=False).replace('</', '<\\/')
    return re.sub(rf'<script id="{id_}" type="application/json">.*?</script>', lambda _: f'<script id="{id_}" type="application/json">{blok}</script>', html, count=1, flags=re.S)


def rakit(a):
    tpl = TEMPLAT.read_text(encoding='utf-8')
    konfig = Path(a.konfig).read_text(encoding='utf-8')
    if '</script' in konfig.lower():
        sys.exit('konfig tidak boleh berisi </script>')
    awal = tpl.index('\n<script id="konfig">') + len('\n<script id="konfig">')
    akhir = tpl.index('</script>', awal)
    html = tpl[:awal] + '\n' + konfig.strip() + '\n' + tpl[akhir:]
    mesin = '\n'.join(f.read_text(encoding='utf-8') for f in sorted(MESIN.glob('*.js')))
    if '</script' in mesin.lower():
        sys.exit('mesin tidak boleh berisi </script>')
    html = html.replace('<script id="mesin">/*MESIN*/</script>', '<script id="mesin">\n' + mesin + '\n</script>', 1)
    css = '\n'.join(f'@font-face {{ font-family: "{k}"; src: url({data_uri(HURUF / b, "font/ttf")}) format("truetype"); font-style: {g}; font-weight: {w}; font-display: block; }}' for k, b, g, w in DAFTAR_HURUF)
    html = html.replace('<style id="huruf">/*HURUF*/</style>', '<style id="huruf">\n' + css + '\n</style>', 1)
    suara_ = None
    if a.naskah:
        suara_ = {'mulai': a.mulai, 'baris': baca_naskah(a.naskah)}
        if a.narasi:
            suara_['narasi'] = {'src': data_uri(a.narasi, 'audio/mpeg'), 'mulai': a.mulai}
        if a.kata:
            suara_['kata'] = json.loads(Path(a.kata).read_text(encoding='utf-8')); suara_['kataRelatif'] = True
        if a.rapatkan is not None:
            suara_['rapatkan'] = a.rapatkan if a.rapatkan > 0 else False
        if a.laju_narasi:
            suara_['laju'] = a.laju_narasi
    if a.potong:
        suara_ = suara_ or {}
        suara_['potong'] = [t + (a.mulai if a.naskah else 0) for t in json.loads(Path(a.potong).read_text(encoding='utf-8')).get('potong', [])]
    if a.musik:
        suara_ = suara_ or {}
        suara_['musik'] = {'src': data_uri(a.musik, 'audio/mpeg'), 'vol': a.vol_musik}
        if a.musik_sekali:
            suara_['musik']['ulang'] = False
    if a.sfx:
        suara_ = suara_ or {}
        suara_['sfxBerkas'] = {f.stem: data_uri(f) for f in sorted(Path(a.sfx).iterdir()) if f.suffix.lower() in ('.mp3', '.wav', '.ogg', '.m4a')}
    if suara_ is not None:
        html = tanam_json(html, 'data-suara', suara_)
    if a.gambar:
        g = {}
        for x in a.gambar:
            if '=' not in x:
                sys.exit(f'--gambar harus nama=berkas, bukan "{x}"')
            nama, berkas = x.split('=', 1); g[nama.strip()] = gambar_uri(berkas)
        html = tanam_json(html, 'data-gambar', g)
    if a.klip:
        webm = a.webm or sys.platform.startswith('linux')
        tmp = Path(a.keluar).resolve().parent / '_klip'
        k = {}
        for x in a.klip:
            if '=' not in x:
                sys.exit(f'--klip harus nama=berkas, bukan "{x}"')
            nama, berkas = x.split('=', 1)
            k[nama.strip()] = data_uri(siapkan_klip(nama.strip(), berkas, webm, tmp), 'video/webm' if webm else 'video/mp4')
        html = tanam_json(html, 'data-klip', k)
    judul = re.search(r"judul:\s*'([^']+)'", konfig)
    if judul:
        html = re.sub(r'<title>.*?</title>', lambda _: f'<title>{judul.group(1)}</title>', html, count=1)
    Path(a.keluar).write_text(html, encoding='utf-8')
    print(f'ok {a.keluar} ({len(html) / 1e6:.1f} MB)')


# ---------------------------------------------------------------- browser tanpa layar
def buka(html, lebar=900, tinggi=900):
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    br = None
    for opsi in ({'channel': 'chrome'}, {}, {'channel': 'msedge'}, {'executable_path': '/opt/pw-browsers/chromium'}):
        try:
            br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--disable-background-media-suspend', '--disable-renderer-backgrounding', '--disable-accelerated-video-decode'], **opsi)
            break
        except Exception:
            continue
    if br is None:
        sys.exit('Browser tidak ditemukan. Buka file HTML-nya di Chrome/Edge lalu tekan tombol di bawah video.')
    pg = br.new_page(viewport={'width': lebar, 'height': tinggi})
    pg.set_default_timeout(0)
    log = []
    pg.on('console', lambda m: m.type in ('error', 'warning') and log.append(f'[{m.type}] {m.text}'))
    pg.on('pageerror', lambda e: log.append(f'[galat] {e}'))
    pg.goto(Path(html).resolve().as_uri() + '?render')
    try:
        pg.wait_for_function('window.SIAP === true', timeout=120000)
    except Exception:
        print('\n'.join(log) or 'Halaman tidak siap (cek galat JavaScript di blok konfig).')
        raise
    return pw, br, pg, log


def tutup(pw, br, log):
    if log:
        print('\n'.join(log[:20]))
    br.close(); pw.stop()


def ambil_kanvas(pg, t):
    d = pg.evaluate("async t => { await siapkanBingkai(t); seek(t); return document.getElementById('kanvas').toDataURL('image/png') }", t)
    from PIL import Image
    return Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB')


def cek(a):
    pw, br, pg, log = buka(a.html)
    r = pg.evaluate('hasilCek()')
    print(json.dumps(r, ensure_ascii=False, indent=1))
    print('BERES' if r['beres'] else 'BELUM BERES')
    tutup(pw, br, log)
    sys.exit(0 if r['beres'] else 1)


def kontak(a):
    from PIL import Image, ImageDraw
    pw, br, pg, log = buka(a.html)
    dur = pg.evaluate('DURATION')
    if a.t:
        waktu = [float(x) for x in a.t.split(',')]
    elif a.ketukan:
        ket = pg.evaluate('60 / (KONFIG.bpm || 120)'); waktu = [i * ket + ket * .5 for i in range(int(dur / ket))]
    else:
        waktu = [dur * (i + .5) / a.n for i in range(a.n)]
    ubin = []
    for t in waktu:
        im = ambil_kanvas(pg, t)
        lb = 300 if im.height > im.width else 480
        im = im.resize((lb, round(im.height * lb / im.width)))
        ImageDraw.Draw(im).rectangle((0, 0, 70, 20), fill=(0, 0, 0)); ImageDraw.Draw(im).text((6, 4), f'{t:.2f}s', fill=(255, 220, 0))
        ubin.append(im)
    w, h = ubin[0].size
    kol = min(6 if h > w else 4, len(ubin)); bar = (len(ubin) + kol - 1) // kol
    L = Image.new('RGB', (w * kol, h * bar), (17, 17, 17))
    for i, im in enumerate(ubin):
        L.paste(im, ((i % kol) * w, (i // kol) * h))
    L.save(a.keluar, quality=86)
    print('ok', a.keluar, f'durasi {dur:.2f} dtk, {len(waktu)} bingkai')
    tutup(pw, br, log)


def bingkai(a):
    pw, br, pg, log = buka(a.html)
    ambil_kanvas(pg, float(a.detik)).save(a.keluar)
    print('ok', a.keluar)
    tutup(pw, br, log)


def thumbnail(a):
    pw, br, pg, log = buka(a.html)
    d = pg.evaluate('thumbnail()')
    Path(a.keluar).write_bytes(base64.b64decode(d.split(',')[1]))
    print('ok', a.keluar)
    tutup(pw, br, log)


def ekspor(a):
    pw, br, pg, log = buka(a.html)
    t0 = time.time()
    tipe, isi = pg.evaluate("""async ([fps, hijau, blur]) => {
      const blob = await eksporMP4({ fps: fps || undefined, hijau, blur: blur || undefined });
      const buf = new Uint8Array(await blob.arrayBuffer()); let s = '';
      for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
      return [blob.type, btoa(s)];
    }""", [a.fps, a.hijau, a.blur])
    keluar = Path(a.keluar); keluar.parent.mkdir(parents=True, exist_ok=True)
    if 'webm' in tipe:
        keluar = keluar.with_suffix('.webm')
    keluar.write_bytes(base64.b64decode(isi))
    print(f'ok {keluar} ({keluar.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} dtk, {tipe})')
    tutup(pw, br, log)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='perintah', required=True)
    p = sub.add_parser('rakit'); p.add_argument('konfig'); p.add_argument('keluar')
    p.add_argument('--klip', action='append'); p.add_argument('--webm', action='store_true'); p.add_argument('--gambar', action='append')
    p.add_argument('--naskah'); p.add_argument('--narasi'); p.add_argument('--kata'); p.add_argument('--potong'); p.add_argument('--mulai', type=float, default=0.05)
    p.add_argument('--rapatkan', type=float); p.add_argument('--laju-narasi', type=float); p.add_argument('--sfx')
    p.add_argument('--musik'); p.add_argument('--vol-musik', type=float, default=0.35); p.add_argument('--musik-sekali', action='store_true'); p.set_defaults(f=rakit)
    p = sub.add_parser('suara'); p.add_argument('naskah'); p.add_argument('folder'); p.add_argument('--edge', action='store_true'); p.add_argument('--suara')
    p.add_argument('--model', default='eleven_v3'); p.add_argument('--stabil', type=float, default=0.5); p.add_argument('--laju', default='+8%'); p.add_argument('--perkiraan', action='store_true'); p.set_defaults(f=suara)
    p = sub.add_parser('kata'); p.add_argument('naskah'); p.add_argument('rekaman'); p.add_argument('keluar'); p.add_argument('--model', default='small'); p.add_argument('--bahasa', default='id'); p.set_defaults(f=kata_dari_rekaman)
    p = sub.add_parser('transkrip'); p.add_argument('sumber'); p.add_argument('folder'); p.add_argument('--model', default='small'); p.add_argument('--bahasa', default='id'); p.set_defaults(f=transkrip)
    p = sub.add_parser('potong'); p.add_argument('video'); p.add_argument('folder'); p.add_argument('--jeda', type=float, default=0.4); p.add_argument('--sisa', type=float, default=0.12)
    p.add_argument('--buang-kata', default='eh,ehm,em,emm,hmm,anu,eee,uh,um'); p.add_argument('--buang'); p.add_argument('--urut'); p.add_argument('--model', default='small'); p.add_argument('--bahasa', default='id'); p.set_defaults(f=potong)
    p = sub.add_parser('ketukan'); p.add_argument('lagu'); p.add_argument('--keluar'); p.add_argument('--bpm', type=float); p.set_defaults(f=ketukan)
    p = sub.add_parser('cek'); p.add_argument('html'); p.set_defaults(f=cek)
    p = sub.add_parser('kontak'); p.add_argument('html'); p.add_argument('keluar'); p.add_argument('--n', type=int, default=24); p.add_argument('--t'); p.add_argument('--ketukan', action='store_true'); p.set_defaults(f=kontak)
    p = sub.add_parser('bingkai'); p.add_argument('html'); p.add_argument('detik'); p.add_argument('keluar'); p.set_defaults(f=bingkai)
    p = sub.add_parser('thumbnail'); p.add_argument('html'); p.add_argument('keluar'); p.set_defaults(f=thumbnail)
    p = sub.add_parser('ekspor'); p.add_argument('html'); p.add_argument('keluar'); p.add_argument('--fps', type=int, default=0); p.add_argument('--blur', type=int, default=0); p.add_argument('--hijau', action='store_true'); p.set_defaults(f=ekspor)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
