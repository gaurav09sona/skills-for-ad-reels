# Trailer örneği — README demosunun arkasındaki proje

**[Türkçe](#türkçe) · [English](#english)**

## Türkçe

32 saniyelik tanıtımı %100 prosedürel olarak yeniden üret: her sahne Canvas'ta çizilir, headless Chrome ile kare kare yakalanır ve FFmpeg ile MP4'e basılır. Klip kurgusu yok, timeline programı yok.

### Olduğu gibi render et (İngilizce sürüm)

Depo kökünden:

```bash
node scripts/render_video.js trailer examples/trailer
# -> examples/trailer/out/trailer_1080p.mp4
```

Gereksinimler: Node 18+, `PATH`'te `ffmpeg`, Chrome/Chromium (otomatik bulunur; `CHROME_PATH` ile değiştirilir).

### Klasörde ne var

| dosya | ne işe yarar |
| --- | --- |
| `trailer_animation.html` | 32 sn'lik zaman çizelgesinin tamamı — her sahne canvas'ta çizilir |
| `clawd_assistant.js` | prosedürel asistan karakter rig'i |
| `trailer_audio_mix.wav` | müzik + SFX master'ı (ses adımı üretir) |
| `trailer_envelope.json` | fps / totalFrames / RMS zarfı — render döngüsünü sürer |
| `trailer_vo_en.txt` · `trailer_vo_tr.txt` | zamanlı seslendirme senaryoları (EN / TR) |
| `trailer_vo_tr_duz.txt` | ElevenLabs için düz metin — zaman damgası yok, olduğu gibi yapıştır |
| `mix_trailer_vo.py` | kaydını müziğin üstüne yerleştirir (otomatik ducking + tempoya sığdırma) |
| `make_trailer_tr.js` | Türkçe varyantı üreten sayımlı değişim script'i |
| `trailer_tr_animation.html` | Türkçe varyant — aynı zaman çizelgesi, Türkçe ekran metinleri |
| `assets/` | fontlar (SIL OFL), arka planlar ve kullanılan iki karakter pozu |

### Seslendirmeyi değiştir (kendi dilin, kendi sesin)

1. Senaryonu yaz — `trailer_vo_tr_duz.txt` içindeki beş sahne bloğunu referans al (sahne başına bir paragraf). ElevenLabs'te (veya kendi kaydınla) seslendir ve `vo/seg1.wav` … `vo/seg5.wav` olarak böl (paragraf başına bir dosya). Tek dosya da olur — sessizlik boşluklarından böl.
2. Müziğin üstüne miksle (müzik, sesin altında otomatik kısılır; uzun kayıtlar pencereye sığdırılır):
   ```bash
   cd examples/trailer
   python mix_trailer_vo.py --vo-dir vo --bed trailer_audio_mix.wav --out trailer_tr_audio_mix.wav
   ```
   (Python 3 + numpy gerekir; çözme için `ffmpeg` kullanır)
3. Türkçe varyantı render et:
   ```bash
   node ../../scripts/render_video.js trailer_tr .
   # -> out/trailer_tr_1080p.mp4
   ```

Başka bir dil için: `trailer_animation.html`'i kopyala, ekran metinlerini sayımlı bir değişim tablosuyla değiştir (desen için `make_trailer_tr.js`'e bak — herhangi bir sayı tutmazsa script dosyayı yazmayı reddeder), sonra aynı iki komutu kendi ön ekiyle çalıştır.

### Lisans

Motor: MIT (depo kökündeki `LICENSE`).
Fontlar: SIL OFL — bkz. `resources/fonts/LICENSES.md`.

---

## English

**[Türkçe](#türkçe) · English**

Re-render the 32-second trailer 100% procedurally: every scene is drawn on a
Canvas, captured frame-by-frame with headless Chrome and muxed to MP4 by
FFmpeg. No clip editing, no timeline software.

### Render it as-is (English version)

From the repository root:

```bash
node scripts/render_video.js trailer examples/trailer
# -> examples/trailer/out/trailer_1080p.mp4
```

Requirements: Node 18+, `ffmpeg` on PATH, Chrome/Chromium installed
(auto-detected; override with the `CHROME_PATH` env var).

### What is in here

| file | purpose |
| --- | --- |
| `trailer_animation.html` | the whole 32 s timeline — every scene is canvas-drawn |
| `clawd_assistant.js` | the procedural assistant character rig |
| `trailer_audio_mix.wav` | music + SFX master (built by the audio step) |
| `trailer_envelope.json` | fps / totalFrames / RMS envelope — drives the render loop |
| `trailer_vo_en.txt` · `trailer_vo_tr.txt` | timed voiceover scripts (EN / TR) |
| `trailer_vo_tr_duz.txt` | plain text for ElevenLabs — no timestamps, paste as-is |
| `mix_trailer_vo.py` | places your recording over the music (auto-ducking + tempo-fit) |
| `make_trailer_tr.js` | the asserted string-swap used to build the Turkish variant |
| `trailer_tr_animation.html` | Turkish variant — same timeline, Turkish on-screen text |
| `assets/` | fonts (SIL OFL), backgrounds and the two character poses used |

### Change the voiceover (your language, your voice)

1. Write your script — keep the five scene blocks in `trailer_vo_tr_duz.txt`
   as the reference (one paragraph per scene). Generate the read in ElevenLabs
   (or record yourself) and split it into `vo/seg1.wav` … `vo/seg5.wav`, one per
   paragraph. A single file also works — split it at the silence gaps.
2. Mix it over the music (music auto-ducks under the voice; long takes are
   tempo-fit into their scene window):
   ```bash
   cd examples/trailer
   python mix_trailer_vo.py --vo-dir vo --bed trailer_audio_mix.wav --out trailer_tr_audio_mix.wav
   ```
   (needs Python 3 + numpy; the script uses `ffmpeg` for decoding)
3. Render the Turkish variant:
   ```bash
   node ../../scripts/render_video.js trailer_tr .
   # -> out/trailer_tr_1080p.mp4
   ```

For another language: copy `trailer_animation.html`, replace the on-screen
strings with a counted replacement table (see `make_trailer_tr.js` for the
pattern — it refuses to write if any replacement count mismatches), then run
the same two commands with your prefix.

### License

Engine: MIT (see the repository root `LICENSE`).
Fonts: SIL OFL — see `resources/fonts/LICENSES.md`.
