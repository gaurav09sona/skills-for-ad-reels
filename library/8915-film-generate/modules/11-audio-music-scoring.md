# 11 — Audio Design & Music Scoring

> **Scope**: Modul `06-post-production.md` memberikan gambaran umum audio, musik, dan delivery. Modul ini adalah **deep-dive dedicated** untuk sound design, music scoring, voice/dialogue, dan audio post-production. Fokus: membuat soundscape yang kuat untuk mendukung cerita visual.

Modul ini menangani seluruh aspek audio dalam film: sound design, dialogue/voice, music scoring, dan audio post-production.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Batch I — Audio & Music Design](#batch-i-audio-music-design)
- [Audio Prompt Template](#audio-prompt-template)
- [Output Batch I — Audio/Music Package](#output-batch-i-audiomusic-package)
- [Mixing & Mastering Notes](#mixing-mastering-notes)
- [Safety & Legal Notes](#safety-legal-notes)
- [Mini Example — "Hujan di Desa Nenske"](#mini-example-hujan-di-desa-nenske)
- [Next Gate](#next-gate)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini saat film membutuhkan:
- Sound design detail untuk setiap scene
- Background score / soundtrack original
- Voice acting atau voice over
- Audio mixing dan mastering final
- Integrasi AI audio tools seperti Suno, Udio, ElevenLabs, Stable Audio

Modul ini berjalan paralel atau setelah **Batch F — Production** dan diintegrasikan ke **Batch G — Post-Production**.

---

## Batch I — Audio & Music Design

### I1 — Sound Layers

Setiap scene memiliki beberapa lapisan suara:

| Layer | Fungsi | Contoh | Prioritas Mix |
|-------|--------|--------|---------------|
| **Dialogue** | Informasi cerita utama | Percakapan karakter | Paling depan |
| **Voice Over** | Narasi, eksposisi | Pembukaan film, inner thought | Paling depan |
| **Foley** | Suara gerakan dan interaksi | Langkah kaki, pakaian, pintu | Medium |
| **Ambient** | Suasana lingkungan | Hujan, angin, keramaian kota | Low-medium |
| **SFX** | Efek suara khusus | Ledakan, magic, teknologi | Medium-high |
| **Music (Score)** | Emosi dan pacing | Orchestra, synth, solo piano | Low (ducking saat dialog) |
| **Stingers / Hits** | Aksen musik/suara untuk momen penting | Bass drop, string stab | Medium |
| **Silence** | Tidak ada suara untuk efek dramatis | Momen tegang sebelum klimaks | Sangat efektif |

### I2 — Spotting Session & Cue Sheet

**Spotting Session** adalah proses menentukan di mana musik dan suara besar harus muncul dalam film.

**Cue Sheet Template:**

```markdown
# CUE SHEET — [Judul Film]

| # | Timecode | Scene/Shot | Type | Description | Mood | Music/SFX |
|---|----------|------------|------|-------------|------|-----------|
| 1 | 00:00:04 | SC01_SH01 | Music | Opening theme | Melankolis | Solo piano + strings |
| 2 | 00:00:18 | SC01_SH03 | SFX | Pintu berderit | Tegang | Door creak + reverb |
| 3 | 00:00:32 | SC02_SH01 | Music | Hujan underscore | Sedih | Bamboo flute + rain |
| 4 | 00:01:15 | SC03_SH02 | SFX | Petir | Dramatis | Thunder + low rumble |
| 5 | 00:02:08 | SC04_SH04 | Music | Climax cue | Epic | Full orchestra + percussion |
```

### I3 — Music Scoring Guide

**Elemen Score:**

| Elemen | Fungsi | Contoh |
|--------|--------|--------|
| **Theme / Leitmotif** | Melodi yang diasosiasikan dengan karakter/lokasi | Darth Vader theme, LOTR Shire theme |
| **Underscore** | Musik background yang mengikuti adegan | Tensi saat chase scene |
| **Source Music** | Musik yang berasal dari dalam dunia film | Radio, band di kafe |
| **Stinger** | Hit musik untuk momen kejutan | Jump scare, reveal |
| **End Credit** | Musik penutup film | Full version theme song |

**Genre & Mood Mapping:**

| Mood Film | Genre Musik | Instrumen | Tempo |
|-----------|-------------|-----------|-------|
| Sedih/melankolis | Dramatic, indie folk | Piano, cello, strings | Slow |
| Tegang/suspense | Thriller, noir | Synth pad, pizzicato strings | Slow-medium |
| Bahagia/romantis | Rom-com, acoustic | Ukulele, glockenspiel, gitar | Medium-fast |
| Aksi/epic | Orchestral, hybrid | Strings, brass, percussion | Fast |
| Misterius | Ambient, electronic | Synth, piano minor, pads | Slow |
| Komedi | Light, bouncy | Bass, brass, woodwinds | Medium |
| Horor | Dark ambient, drone | Dissonant strings, low drone | Very slow |

### I4 — Voice & Dialogue Pipeline

**Voice Casting per Karakter:**

```markdown
### [Nama Karakter]
- Voice actor / AI voice: [nama / tool]
- Voice type: [high / medium / low]
- Vocal age: [child / teen / adult / elderly]
- Accent / dialect: [neutral / regional / foreign]
- Emotion baseline: [calm / anxious / angry / warm]
- Technical settings:
  - Stability: [0.0–1.0]
  - Similarity: [0.0–1.0]
  - Style: [0.0–1.0]
  - Speaker boost: [on/off]
- Sample line: "[dialog representatif]"
```

**Dialogue Recording Checklist:**
- [ ] Levels konsisten antar karakter
- [ ] Noise minimal (room tone direkam untuk editing)
- [ ] Lip sync reference untuk animasi
- [ ] ADR list untuk dialog yang perlu direkam ulang
- [ ] Subtitle / caption file (.srt)

### I5 — AI Audio Tools

| Tool | Kegunaan | Catatan |
|------|----------|---------|
| **ElevenLabs** | TTS, voice cloning, voice acting | Multi-lingual, natural |
| **Suno** | Generate music dengan lyrics | Hindari nama artis, periksa lisensi |
| **Udio** | Generate music dengan lyrics | Alternatif Suno |
| **Stable Audio** | Generate music & SFX | Open model, fleksibel |
| **Epidemic Sound AI** | Royalty-free music & SFX | Aman untuk komersial |
| **Adobe Podcast** | Enhance voice, noise reduction | Mudah digunakan |
| **AIVA** | Royalty-free instrumental score | Lisensi jelas |
| **Boomy** | Generate music cepat | Untuk draft |
| **AudioSFX / ElevenLabs SFX** | Generate sound effects | Cocok untuk Foley dan ambient |

---

## Audio Prompt Template

### Music Generation Prompt

```
[mood] [genre] instrumental music, [tempo], [instrumentation],
[additional descriptors], cinematic film score, no vocals,
[solo instrument if any], [reference style], --ar [ratio]
```

**Contoh untuk Suno/Udio:**
```
Melancholic Indonesian folk instrumental, slow tempo, solo bamboo
flute and soft strings, rain atmosphere, cinematic film score,
no vocals, minimal, emotional, --ar 16:9
```

### SFX Generation Prompt

```
[sound description], [environment context], [technical quality],
recorded close/medium/distant, [duration], no music
```

**Contoh:**
```
Heavy monsoon rain on muddy village road, puddle splashes, distant
thunder, recorded in wide stereo, 10 seconds, no music
```

### Voice Generation Prompt (ElevenLabs)

```
Voice: [age], [gender], [tone], [accent], [emotion baseline]

Line: "[dialog]"

Settings:
- Stability: [0.0–1.0]
- Similarity: [0.0–1.0]
- Style: [0.0–1.0]
- Speaker boost: [on/off]
```

---

## Output Batch I — Audio/Music Package

```markdown
# AUDIO/MUSIC PACKAGE — [Judul Film]

## Cue Sheet
[Daftar semua cue music dan SFX]

## Music Tracks
- [ ] Opening theme
- [ ] Underscore scenes
- [ ] Climax cue
- [ ] End credit

## SFX Library per Scene
- [ ] Ambiences
- [ ] Foley
- [ ] Special effects
- [ ] Stingers/hits

## Voice Assets
- [ ] Dialogue stems per karakter
- [ ] Voice over
- [ ] ADR list

## Mix Stems
- [ ] Dialogue stem
- [ ] Music stem
- [ ] SFX stem
- [ ] Foley stem
- [ ] Ambience stem

## Master Files
- [ ] Stereo mix
- [ ] 5.1 surround mix (jika diperlukan)
- [ ] M&E mix (music & effects only, untuk dubbing)
- [ ] Subtitles/captions
```

---

## Mixing & Mastering Notes

**Loudness Target per Platform:**

| Platform | Loudness | Peak | Catatan |
|----------|----------|------|---------|
| **YouTube / Streaming** | -14 LUFS | -1 dBTP | Stereo 48kHz |
| **Cinema** | -23 LUFS (dialoque) | -1 dBTP | 5.1 surround |
| **Broadcast TV** | -23 LUFS | -1 dBTP | Sesuai regulasi regional |
| **Podcast / Voice** | -16 LUFS | -1 dBTP | Dialog jelas |

**Mixing Prioritas:**
1. Dialogue paling keras dan jelas.
2. Music ducking saat dialog berlangsung.
3. SFX mendukung tanpa menutupi dialog.
4. Ambience menyatu sebagai lapisan bawah.
5. Foley menambah realisme tanpa mencolok.

---

## Safety & Legal Notes

- Jangan generate musik dengan nama artis atau lagu berhak cipta.
- Periksa lisensi setiap aset audio yang digunakan, terutama dari AI generators.
- Voice cloning hanya untuk karakter fiksi atau dengan izin eksplisit.
- Pastikan semua dialog aman dan sesuai rating target.
- Dokumentasikan semua prompt AI audio untuk tracking.

---

## Mini Example — "Hujan di Desa Nenske"

### Cue Sheet (Extract)

| Timecode | Scene | Type | Description |
|----------|-------|------|-------------|
| 00:00:00 | Opening | Music | Solo piano minor, slow |
| 00:00:08 | SC01_SH03 | SFX | Pintu berderit kayu |
| 00:00:15 | SC02_SH01 | Ambience | Hujan lebat + angin |
| 00:00:22 | SC02_SH02 | Foley | Langkah kaki di tanah becek |
| 00:01:05 | Climax | Music | Strings building, minor key |
| 00:02:00 | Ending | Music | Solo bamboo flute, fade out |

### Music Prompt untuk Suno/Udio

```
Melancholic Indonesian folk instrumental, slow tempo, solo bamboo
flute and soft strings, rain atmosphere, cinematic film score,
no vocals, emotional, minimal, --ar 16:9
```

### Voice Casting

```
Nenske — elderly Indonesian woman, warm, slightly hoarse,
calm under pressure, mid-range pitch, neutral Javanese accent.
Settings: stability 0.65, similarity 0.80, style 0.30, speaker boost on.
```

---

## Next Gate

Setelah Audio/Music Package selesai:

```
Apakah audio design dan music score ini sudah sesuai? Ketik "Approve" untuk melanjutkan ke final mix, atau beri revisi.
```
