# 09 — AI Platform Guide

Panduan ini membantu user memilih dan mengintegrasikan berbagai platform AI dalam pipeline film. Setiap platform memiliki kekuatan, limitasi, dan sintaks prompt yang berbeda.

> **Scope**: Modul `08-film-prompt-engineering.md` menangani *teori* dan *struktur* prompt film secara umum. Modul ini fokus pada *platform-specific syntax*, *kebijakan*, dan *workflow integration* untuk tool AI yang umum digunakan.

---

## Table of Contents

<!-- TOC_START -->

- [Prinsip Pemilihan Platform](#prinsip-pemilihan-platform)
- [AI Teks / Chat](#ai-teks-chat)
- [AI Gambar](#ai-gambar)
- [AI Video](#ai-video)
- [AI Audio](#ai-audio)
- [Prompting per Platform](#prompting-per-platform)
- [Manajemen Context Limit](#manajemen-context-limit)
- [Strategi Fallback](#strategi-fallback)
- [Estimasi Biaya](#estimasi-biaya)
- [Workflow Rekomendasi](#workflow-rekomendasi)
- [One-line Command](#one-line-command)
- [Contoh Prompt Platform-Specific](#contoh-prompt-platform-specific)
- [Catatan Penting](#catatan-penting)

<!-- TOC_END -->
---

## Prinsip Pemilihan Platform

| Kriteria | Pertanyaan Kunci |
|----------|------------------|
| **Output utama** | Butuh teks, gambar, video, atau audio? |
| **Kualitas vs. biaya** | Apakah output butuh production-grade atau draft saja? |
| **Kontrol detail** | Seberapa presis user ingin mengatur komposisi, kamera, lighting? |
| **Format output** | Butuh MP4, ProRes, WAV, PNG, atau PSD? |
| **Kebijakan konten** | Apakah platform mengizinkan tema dewas / kekerasan mild / politis? |
| **Integrasi workflow** | Apakah platform punya API untuk automation? |

**Aturan emas:** Jangan mengandalkan satu platform. Gunakan AI teks sebagai director, AI gambar/video sebagai kamera, dan AI audio sebagai sound department.

---

## AI Teks / Chat

Gunakan untuk: story intake, screenplay, shot list, prompt engineering, quality control.

### Claude (Anthropic)
- **Kelebihan**: Context window besar (200K token), sangat baik untuk mengikuti instruksi panjang, konsisten untuk screenplay.
- **Limitasi**: Tidak menghasilkan media visual/audio.
- **Best practice**: Upload modul skill sebagai attachment; minta Claude mengikuti workflow A→G secara eksplisit.
- **Prompt khas**: "Ikuti workflow Complex Film Director. Kita masuk Batch B. Tunggu jawabanku sebelum generate character bible."

### ChatGPT / GPT-4o (OpenAI)
- **Kelebihan**: Fleksibel, Custom GPT bisa di-load dengan skill ini, vision mode bisa menganalisis storyboard.
- **Limitasi**: Context limit lebih kecil dari Claude untuk model tertentu.
- **Best practice**: Gunakan Custom GPT untuk membatasi behavior AI sesuai skill.
- **Prompt khas**: "Act as AI Film Director berdasarkan dokumen yang diupload. Mulai Batch A."

### Gemini (Google)
- **Kelebihan**: Context window sangat besar, multimodal native, integrasi dengan Google Drive/YouTube.
- **Limitasi**: Kadang kurang konsisten untuk struktur screenplay Hollywood standard.
- **Best practice**: Upload file modul sebagai Google Docs atau langsung attachment.
- **Prompt khas**: "Baca file modul ini dan jalankan sebagai film director assistant."

### Cursor / Copilot
- **Kelebihan**: Integrasi langsung ke coding workflow; bagus untuk membuat generator prompt otomatis.
- **Limitasi**: Bukan untuk generasi media.
- **Best practice**: Gunakan untuk membuat script Python yang mengubah Production Bible menjadi batch prompt untuk Midjourney/Runway.

### Grok (xAI)
- **Kelebihan**: Akses real-time ke X/Twitter; berguna untuk riset tren visual.
- **Limitasi**: Kurang teliti untuk instruksi panjang.
- **Best practice**: Gunakan hanya untuk research trend, bukan untuk pipeline utama.

---

## AI Gambar

Gunakan untuk: concept art, character design, model sheet, mood board, individual frames.

### Midjourney v6/v7
- **Kelebihan**: Kualitas artistik tinggi, pemahaman komposisi dan gaya kuat.
- **Sintaks prompt**: `[subject], [environment], [lighting], [camera], [style], --ar [ratio] --style raw --s [value]`
- **Parameter kunci**:
  - `--ar 16:9` — aspect ratio
  - `--style raw` — lebih photorealistic / less stylization
  - `--s 50-250` — stylization
  - `--seed [number]` — konsistensi seed
  - `--cref [url]` — character reference
  - `--sref [url]` — style reference
- **Best practice**:
  - Gunakan `cref` dan `sref` untuk konsistensi karakter.
  - Tulis prompt dalam bahasa Inggris, strukturkan dari subjek ke detail visual.
  - Untuk model sheet: gunakan `--ar 16:9` dan promptkan "character turnaround, front view, side view, back view, T-pose, orthographic".

### DALL-E 3 (ChatGPT / Microsoft Designer)
- **Kelebihan**: Mengikuti instruksi tekstual dengan sangat baik.
- **Limitasi**: Kurang konsisten untuk seri karakter; tidak punya seed control.
- **Best practice**: Gunakan untuk single-scene illustration atau storyboard kasar.

### Stable Diffusion (SDXL / SD3 / Flux)
- **Kelebihan**: Open-source, bisa dijalankan lokal, kontrol maksimal via ControlNet, LoRA, IP-Adapter.
- **Limitasi**: Butuh hardware kuat (GPU) untuk local run.
- **Best practice**:
  - Gunakan ControlNet untuk pose dan komposisi konsisten.
  - LoRA untuk style transfer per project.
  - IP-Adapter untuk face consistency.

### Adobe Firefly
- **Kelebihan**: Aman untuk komersial, integrasi Photoshop.
- **Limitasi**: Kurang kreatif untuk gaya non-mainstream.
- **Best practice**: Gunakan untuk produksi komersial yang memerlukan indemnifikasi.

### Ideogram
- **Kelebihan**: Teks dalam gambar yang readable.
- **Best practice**: Gunakan untuk poster, title card, dan props dengan tulisan.

---

## AI Video

Gunakan untuk: generating clips, animasi still image, camera movement, B-roll.

### Sora (OpenAI)
- **Kelebihan**: Kualitas video terbaik saat ini, pemahaman fisika dan kamera kuat.
- **Limitasi**: Akses terbatas, tidak selalu bisa diandalkan untuk kontrol karakter.
- **Prompt khas**: "Cinematic wide shot of an elderly woman carrying a child through a rainy village road. 35mm lens, teal-orange grade, slow motion, --ar 16:9"

### Runway Gen-3 Alpha
- **Kelebihan**: Motion brush, camera control, generasi video dari gambar.
- **Limitasi**: Durasi clip pendek (max ~10 detik).
- **Best practice**:
  - Gunakan image-to-video dengan still frame yang sudah di-approve.
  - Motion brush untuk menggerakkan objek spesifik.

### Pika Labs
- **Kelebihan**: Mudah digunakan, banyak preset gaya.
- **Limitasi**: Kualitas kadang kurang realistis.
- **Best practice**: Cocok untuk animasi stylized dan kompilasi cepat.

### Luma Dream Machine / Haiper / Kling
- **Kelebihan**: Akses lebih terbuka, motion natural.
- **Limitasi**: Masih dalam pengembangan aktif.
- **Best practice**: Gunakan untuk eksplorasi cepat sebelum finalisasi di platform lain.

### Strategi Konsistensi Video
1. Generate still keyframe di Midjourney / SD dengan seed tetap.
2. Gunakan image-to-video di Runway / Sora untuk menghasilkan clip.
3. Repeat untuk setiap shot dengan prompt yang sama dan seed yang terdokumentasi.
4. Gunakan prompt engineering modul `08-film-prompt-engineering.md`.

---

## AI Audio

Gunakan untuk: dialog, voice over, sound effect, music score.

### ElevenLabs
- **Kelebihan**: TTS terbaik untuk voice acting, cloning, multi-lingual.
- **Limitasi**: Kebijakan konten untuk voice cloning ketat.
- **Best practice**:
  - Buat voice bank per karakter di modul skill.
  - Simpan setting voice (stability, similarity, style) di Production Bible.

### Suno / Udio
- **Kelebihan**: Generate music dengan lyrics dan gaya.
- **Limitasi**: Hak cipta musik masih berkembang; jangan pakai nama artis.
- **Best practice**: Gunakan untuk draft atau track instrumental.

### AIVA / Boomy
- **Kelebihan**: Lebih aman untuk komersial, kontrol lebih banyak.
- **Best practice**: Gunakan untuk background score yang butuh lisensi jelas.

### AI Sound Effects (ElevenLabs / Stable Audio / Epidemic Sound AI)
- **Best practice**: Generate SFX per scene, catat layer: ambience, foley, music, dialog.

---

## Prompting per Platform

| Platform | Gaya Prompt Terbaik | Hal yang Diharapkan |
|----------|--------------------|---------------------|
| Claude / ChatGPT / Gemini | Instruksi terstruktur, role-based | Markdown table, numbered list, gate approval |
| Midjourney | Descriptive English, comma-separated tags | `--ar`, `--cref`, `--sref`, `--seed` |
| DALL-E 3 | Natural language, very detailed | Single image, high detail |
| Stable Diffusion | Token-weighted, parentheses | `(masterpiece:1.2), 35mm, cinematic` |
| Sora / Runway | Cinematic description + camera + motion | Wide shot, dolly in, slow motion |
| ElevenLabs | SSML + emotion tags | `<break time="500ms"/>`, emphasis |
| Suno / Udio | Genre + mood + instrumentation | `[Verse]`, `[Chorus]` lyrics |

---

## Manajemen Context Limit

| AI Host | Context Window | Rekomendasi |
|---------|----------------|-------------|
| Claude 3.5 Sonnet | 200K token | Muat semua modul untuk film pendek |
| GPT-4o | 128K token | Muat modul aktif + SKILL + 99-module-map |
| Gemini 1.5 Pro | 1–2M token | Muat seluruh repo sekaligus |
| ChatGPT free / GPT-3.5 | 4K–16K token | Gunakan modul satu per satu |

**Tips context management:**
- Jangan upload semua modul 07 (prompt bank) sekaligus.
- Gunakan `modules/99-module-map.md` untuk menavigasi modul.
- Setelah gate approval, summarize Production Bible sebelum lanjut.

---

## Strategi Fallback

Jika platform utama gagal atau tidak tersedia:

| Jika gagal... | Ganti ke... | Catatan |
|---------------|-------------|---------|
| Midjourney | Stable Diffusion + LoRA | Butuh setup lokal atau API |
| Sora | Runway Gen-3 + image-to-video | Kualitas mendekati |
| Runway | Pika / Luma / Haiper | Eksplorasi cepat |
| ElevenLabs | Google Cloud TTS / Azure TTS | Voice acting kurang natural |
| Claude | ChatGPT / Gemini | Workflow masih bisa diikuti |
| ChatGPT vision | Gemini multimodal | Analisis gambar tetap mungkin |

---

## Estimasi Biaya

| Platform | Model biaya | Catatan |
|----------|-------------|---------|
| Midjourney | $10–30/bulan | Unlimited relax mode |
| Runway | $15–95/bulan | Credit-based |
| Sora | Subscription / credit | Belum umum |
| ElevenLabs | $5–330/bulan | Berdasarkan karakter |
| Suno / Udio | Free tier / subscription | Untuk musik |
| Claude / ChatGPT / Gemini | Free tier tersedia | API berbayar per token |
| Stable Diffusion | Free (self-host) / API berbayar | GPU lokal paling murah |

---

## Workflow Rekomendasi

1. **Pre-Production**: Claude / ChatGPT / Gemini untuk screenplay dan shot list.
2. **Concept Art**: Midjourney atau Stable Diffusion untuk karakter & environment.
3. **Character Consistency**: Midjourney `cref` + Stable Diffusion IP-Adapter.
4. **Video Generation**: Sora untuk shot utama, Runway untuk B-roll dan motion.
5. **Voice & Dialogue**: ElevenLabs untuk voice acting.
6. **Music**: Suno / Udio untuk draft, AIVA untuk lisensi komersial.
7. **Post & Delivery**: Claude untuk EDL, color notes, dan delivery package.

---

## One-line Command

```
Generate a production-ready [still image / video clip / voice line / music cue] for [shot ID] using [platform]. Reference Production Bible section [X] and ensure consistency with [character/environment].
```

---

## Contoh Prompt Platform-Specific

### Sora / Runway — Video Clip

```text
Cinematic wide shot, low angle, elderly Indonesian woman carrying
a sick child through heavy monsoon rain on a muddy village path,
determined expression, natural storm light, flying debris, handheld
camera, 5 seconds, anamorphic bokeh, teal-orange grade,
--ar 16:9 --motion medium --safe
```

**Runway Motion Brush**: Brush pada payung untuk membuatnya bergoyang karena angin.

### ElevenLabs — Voice Line

```text
Voice: elderly Indonesian woman, warm, slightly hoarse, calm
under pressure, mid-range pitch.

Line: "Kita harus pergi sekarang, sayang."

Settings: stability 0.65, similarity 0.80, style exaggeration 0.30,
speaker boost on.
```

---

## Catatan Penting

- Selalu simpan **seed, prompt, dan reference URL** untuk setiap aset.
- Dokumentasikan **fallback platform** di Production Bible.
- Review output setiap AI sebelum digunakan untuk delivery final.
- Hormati kebijakan konten dan hak cipta masing-masing platform.
