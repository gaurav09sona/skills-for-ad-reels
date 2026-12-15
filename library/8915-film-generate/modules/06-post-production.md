# 06 — Post-Production: Editing, Color, Sound & Delivery

Modul ini menangani fase pasca-produksi setelah visual dan audio aset dibuat. Fokus: perakitan, grading, suara, musik, dan entregables akhir.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Batch G — Post-Production Details](#batch-g-post-production-details)
- [Color Grading](#color-grading)
- [Sound Design](#sound-design)
- [Music Cues](#music-cues)
- [Voice Casting Final](#voice-casting-final)
- [Lip Sync & Animation Mouth](#lip-sync-animation-mouth)
- [Delivery Specs per Platform](#delivery-specs-per-platform)
- [Final Delivery Package](#final-delivery-package)
- [Mini Example — "Hujan di Desa Nenske"](#mini-example-hujan-di-desa-nenske)
- [Final Approval](#final-approval)
- [Revision Workflow](#revision-workflow)
- [Safety Gate Final](#safety-gate-final)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini setelah user approve Production Package. AI akan membuat:
- Edit decision list (EDL) / urutan shot
- Color grading directions
- Sound design cues
- Music cues
- Voice casting final (jika dialog)
- Delivery specs per platform

---

## Batch G — Post-Production Details

### G1 — Edit Decision List (EDL)

EDL adalah daftar urutan shot akhir yang akan dirakit.

```markdown
## EDIT DECISION LIST — [Judul Film]

| # | Shot ID | In | Out | Durasi | Transition | Notes |
|---|---------|----|-----|--------|------------|-------|
| 1 | SC01_SH01 | 00:00:00 | 00:00:04 | 4s | Fade in | Establishing desa |
| 2 | SC01_SH02 | 00:00:04 | 00:00:08 | 4s | Cut | Nenske di jendela |
| 3 | SC01_SH03 | 00:00:08 | 00:00:12 | 4s | Cut | CU wajah khawatir |
```

### G2 — Pacing Guide

| Efek | Cara | Contoh Penggunaan |
|------|------|-------------------|
| **Fast pace** | Cut pendek, banyak shot, musik cepat | Aksi, thriller, komedi |
| **Slow pace** | Cut panjang, shot tahan lama, musik lambat | Drama, reflektif, misteri |
| **Breathing room** | Cut medium, ruang di antara dialog | Dialog emosional |
| **Staccato** | Cut cepat bertenaga, irama keras | Pertarungan, kekacauan |
| **Montage** | Urutan shot tanpa dialog, dengan musik | Perjalanan, transformasi |

### G3 — Transitions

| Transisi | Efek | Gunakan Untuk |
|----------|------|---------------|
| **Cut** | Bersih, langsung | Dialog, aksi |
| **Fade in/out** | Lembut, waktu berlalu | Awal/akhir scene atau film |
| **Dissolve** | Transisi halus antar scene | Perubahan waktu/lokasi |
| **Match cut** | Objek/shape yang sama di scene berbeda | Transisi artistik |
| **Wipe** | Transisi grafis | Komedi, gaya lama, transisi berani |
| **Smash cut** | Cut tiba-tiba dari scene tenang ke keras | Shock, humor hitam |
| **L-cut / J-cut** | Audio mendahului atau mengikuti video | Dialog yang terasa natural |

---

## Color Grading

### Color Grade Directions

| Style | Karakteristik | Prompt / Direction |
|-------|---------------|--------------------|
| **Natural / Neutral** | Warna realistis, tidak berlebihan | "natural color grade, slight contrast boost" |
| **Teal & Orange** | Bayangan teal, highlight orange | "teal and orange color grade, blockbuster look" |
| **Bleach Bypass** | Warna muted, kontras tinggi, grain | "bleach bypass film look, muted colors" |
| **Vintage / Retro** | Warna warm, faded, film grain | "vintage 35mm film look, warm faded colors" |
| **Noir** | Hitam putih, kontras ekstrem | "black and white noir, high contrast" |
| **Pastel / Soft** | Warna lembut, saturasi rendah | "soft pastel color grade, dreamy" |
| **Vivid / Saturated** | Warna bold, kontras tinggi | "vivid saturated colors, high contrast" |
| **Cinestill / Analog** | Film emulation, halation, grain | "Cinestill 800T film look, halation, grain" |
| **Kodak Portra** | Warm, natural skin tones | "Kodak Portra 400 film look, warm skin tones" |
| **Fujifilm** | Cool, crisp, slightly green | "Fujifilm Eterna look, cool shadows" |

### Color Grading Prompt Template

```
[footage/scene], [color grade style], [additional notes],
cinematic color grade, filmic, consistent across all shots,
--ar [ratio]
```

**Contoh:**
```
Rainy village scene, teal and orange color grade, muted shadows,
warm skin tones, slight film grain, cinematic color grade,
consistent across all shots, --ar 21:9
```

---

## Sound Design

### Sound Layers

1. **Dialogue** — Suara karakter berbicara
2. **Foley** — Suara yang diproduksi ulang (langkah kaki, pakaian, gerakan)
3. **Ambient** — Suara lingkungan (hujan, angin, keramaian)
4. **SFX** — Sound effects khusus (ledakan, magic, teknologi)
5. **Music** — Score / soundtrack
6. **Silence** — Tidak ada suara untuk efek dramatis

### Sound Design Prompt Template

```markdown
### Scene [X] — Sound Notes

**Dialogue:**
- [Karakter]: [nada, emosi, posisi mikrofon]

**Foley:**
- [Suara]: [detail gerakan]

**Ambient:**
- [Lingkungan]: [intensitas]

**SFX:**
- [Efek suara]: [timing]

**Music Cue:**
- [Jenis musik]: [instrumen, mood, intensitas]
```

---

## Music Cues

| Mood | Instrumen | Tempo | Gunakan Untuk |
|------|-----------|-------|---------------|
| **Tegang** | Strings, synth, percussion | Lambat-tengah | Thriller, ketegangan |
| **Bahagia** | Piano, glockenspiel, strings | Medium-cepat | Komedi, kemenangan |
| **Sedih** | Solo piano, cello, strings lambat | Lambat | Drama, kehilangan |
| **Romantis** | Piano, strings, gitar akustik | Lambat-tengah | Momen romantis |
| **Epic** | Orchestra full, choir, percussion | Medium-cepat | Klimaks, aksi besar |
| **Misterius** | Synth pad, piano minor, strings | Lambat | Misteri, suspensi |
| **Enerjik** | Drum, bass, synth, brass | Cepat | Aksi, montase |
| **Melankolis** | Akustik, strings, pad | Lambat | Refleksi, ending terbuka |

### Music Generation Prompt

```
[genre] instrumental music, [mood], [tempo], [instrumentasi],
no vocals, [reference style], cinematic, --ar [ratio]
```

**Contoh:**
```
Melancholic Indonesian folk instrumental, slow tempo, solo bamboo flute
and soft strings, no vocals, minimal, cinematic, rain atmosphere,
--ar 21:9
```

---

## Voice Casting Final

Integrasikan dengan `modules/02-character-design.md` bagian Voice Casting.

Untuk setiap karakter dengan dialog:

```markdown
### [Nama Karakter]
- Voice type: [high/medium/low]
- Age vocal: [anak/remaja/dewasa/lansia]
- Accent/dialect: [aksen]
- Emotion baseline: [emosi dasar]
- Sample line: "[dialog representatif]"
- AI voice generator prompt: [prompt untuk AI voice tool]
```

---

## Lip Sync & Animation Mouth

Untuk film dialog-driven atau animasi:

- Gunakan viseme chart untuk sinkronisasi bibir
- AI video generator: tambahkan parameter `lip-sync reference: [dialog line]`
- Animasi 2D/3D: buat phoneme mouth chart untuk karakter utama

---

## Delivery Specs per Platform

| Platform | Resolusi | Ratio | Format | Durasi | Notes |
|----------|----------|-------|--------|--------|-------|
| **YouTube** | 1920×1080 / 4K | 16:9 | MP4 H.264 | Bebas | Thumbnail 1280×720 |
| **Instagram Feed** | 1080×1080 / 1080×1350 | 1:1 / 4:5 | MP4 | 15–60s | Caption safe area |
| **Instagram Reels** | 1080×1920 | 9:16 | MP4 | 15–90s | Sound on |
| **TikTok** | 1080×1920 | 9:16 | MP4 | 15–180s | Hook di 3 detik pertama |
| **Cinema / Festival** | 4K DCI / 2K DCI | 1.85:1 / 2.39:1 | ProRes / DCP | Sesuai regulasi | Color space DCI-P3 |
| **Streaming** | 1920×1080 / 4K | 16:9 | MP4 H.265 | Bebas | Loudness standard |

---

## Final Delivery Package

```markdown
# DELIVERY PACKAGE — [Judul Film]

## Video
- [ ] Master file: [Film_Master_4K_ProRes.mov]
- [ ] Web file: [Film_Web_1080p.mp4]
- [ ] Social cuts: [Film_Instagram_9x16.mp4], [Film_Teaser_16x9.mp4]
- [ ] Subtitles: [Film_EN.srt], [Film_ID.srt]

## Audio
- [ ] Final mix: [Film_Mix_Stereo.wav]
- [ ] Dialogue stems
- [ ] Music stems
- [ ] SFX stems

## Documents
- [ ] Production Bible
- [ ] Final screenplay
- [ ] Master shot list
- [ ] Edit decision list
- [ ] Color grade reference
- [ ] Voice casting sheet

## Assets
- [ ] Character sheets
- [ ] Style guide
- [ ] Prompt bank
```

## Mini Example — "Hujan di Desa Nenske"

Lanjutan dari Production Package. Mengasumsikan SC01_SH03 di-approve.

### Edit Decision List (EDL)

| # | Shot ID | In | Out | Transition | Notes |
|---|---------|----|-----|------------|-------|
| 1 | SC01_SH01 | 00:00 | 00:04 | Fade in | Establish desa hujan |
| 2 | SC01_SH02 | 00:04 | 00:08 | Cut | Nenske di dapur |
| 3 | SC01_SH03 | 00:08 | 00:12 | Cut | CU wajah khawatir |
| 4 | SC01_SH04 | 00:12 | 00:16 | Cut | Bocah di tikar |
| 5 | SC02_SH01 | 00:16 | 00:22 | Dissolve | Nenske keluar rumah |

### Color Grading Direction

```
Muted teal and orange, vintage film grain, soft shadows,
warm skin tones, slight halation, cinematic color grade,
consistent across all shots, --ar 16:9
```

### Sound Design

| Layer | Element | Details |
|-------|---------|---------|
| Dialogue | Nenske | Lembut, khawatir |
| Foley | Langkah kaki | Di tanah becek |
| Ambient | Hujan | Konsisten di luar |
| SFX | Pintu berderit | Saat Nenske keluar |
| Music | Piano solo | Minor key, melankolis |

### Delivery Specs

- **Platform**: YouTube
- **Resolusi**: 1920×1080
- **Format**: MP4 H.264
- **Aspect ratio**: 16:9
- **Audio**: Stereo 48kHz

---

### Mini Example 2 — "Kafe Koma" (Rom-Com Webtoon)

Lanjutan dari Production Package untuk SC02_SH02.

### Edit Decision List (EDL)

| # | Shot ID | In | Out | Transition | Notes |
|---|---------|----|-----|------------|-------|
| 1 | SC02_SH01 | 00:00 | 00:02 | Cut | Raka tersandung |
| 2 | SC02_SH02 | 00:02 | 00:05 | Slow-mo cut | Kopi tumpah |
| 3 | SC02_SH03 | 00:05 | 00:08 | Cut | Maya menahan tawa |
| 4 | SC02_SH04 | 00:08 | 00:11 | Cut | Raka panik |
| 5 | SC02_SH05 | 00:11 | 00:14 | Dissolve | Maya senyum tipis |

### Color Grading Direction

```
Warm browns and creams, soft highlights, slightly desaturated,
cozy cafe atmosphere, webtoon color style, consistent across shots,
--ar 16:9
```

### Sound Design

| Layer | Element | Details |
|-------|---------|---------|
| Dialogue | Raka | Gugup, cepat |
| Dialogue | Maya | Santai, sedikit tawa |
| Foley | Cangkir jatuh | Keramik ringan |
| SFX | Tumpahan kopi | Cairan tumpah |
| Ambient | Cafe noise | Pelan |
| Music | Ukulele/glockenspiel | Ceria, ringan |

### Delivery Specs

- **Platform**: Webtoon / Instagram Reels
- **Resolusi**: 1080×1920
- **Format**: MP4 H.264
- **Aspect ratio**: 9:16
- **Audio**: Stereo 48kHz

---

## Final Approval

Setelah Post-Production Package selesai:

```
Film Anda sudah siap untuk diproduksi atau di-render.
Apakah Anda ingin saya generate final prompts, atau ada revisi?
```

---

## Revision Workflow

Jika user minta revisi, ikuti aturan:
1. Identifikasi apakah revisi di level **story**, **script**, **shot**, atau **grade**.
2. Jika story/script → kembalikan ke modul 01/04.
3. Jika shot/visual → kembalikan ke modul 05.
4. Jika grade/audio → ubah di modul 06.
5. Selalu perbarui EDL, shot list, dan delivery docs setelah revisi.

---

## Safety Gate Final

Sebelum final output, periksa ulang:
- [ ] Tidak ada konten NSFW, gore, atau kekerasan berlebihan
- [ ] Tidak ada pelanggaran hak cipta (musik, footage, karakter)
- [ ] Tidak ada impersonasi tokoh nyata tanpa izin
- [ ] Semua representasi budaya akurat dan menghormati
- [ ] Rating sesuai target (PG/ PG-13/ R)
- [ ] Hak cipta dan kredit jelas
