# 00 — Quick Start Guide

## Table of Contents

<!-- TOC_START -->

- [Apa yang Anda Butuhkan](#apa-yang-anda-butuhkan)
- [Langkah 1: Upload File](#langkah-1-upload-file)
- [Langkah 2: Mulai Workflow](#langkah-2-mulai-workflow)
- [Langkah 3: Jawab Pertanyaan Intake](#langkah-3-jawab-pertanyaan-intake)
- [Langkah 4: Approve Production Bible](#langkah-4-approve-production-bible)
- [Langkah 5: Ikuti Pre-Production, Production, Post-Production](#langkah-5-ikuti-pre-production-production-post-production)
- [Perintah Cepat](#perintah-cepat)
- [Contoh Hasil Akhir](#contoh-hasil-akhir)
- [Tips untuk Hasil Terbaik](#tips-untuk-hasil-terbaik)
- [Troubleshooting Cepat](#troubleshooting-cepat)
- [Selanjutnya](#selanjutnya)

<!-- TOC_END -->


Panduan 5 menit untuk membuat film pertama dengan **Complex Film Director**.

---

## Apa yang Anda Butuhkan

1. Akses ke AI seperti ChatGPT, Claude, Gemini, Cursor, Grok, atau Copilot.
2. File skill ini dan modul-modulnya di folder `modules/`.

---

## Langkah 1: Upload File

Upload file-file berikut ke AI chat Anda:

- `SKILL.md`
- `modules/00-quickstart.md` (ini)
- `modules/99-module-map.md`
- `modules/01-story-intake.md`

> **Catatan**: Jika AI Anda punya context limit ketat, cukup upload `SKILL.md` + `modules/01-story-intake.md` + `modules/99-module-map.md` terlebih dahulu. Muat `modules/02-character-design.md` dan `modules/07-prompt-bank.md` hanya saat dibutuhkan karena keduanya sangat besar.

---

## Langkah 2: Mulai Workflow

Ketik salah satu perintah berikut:

```
/film
```

atau

```
bikin film kompleks
```

AI akan memulai **Batch A: Story & Universe Intake**.

---

## Langkah 3: Jawab Pertanyaan Intake

AI akan bertanya maksimal 7 pertanyaan per pesan. Contoh jawaban:

| Pertanyaan | Contoh Jawaban |
|------------|------------------|
| Judul film | *Hujan di Desa Nenske* |
| Genre | Drama slice-of-life |
| Durasi | Short film 5 menit |
| Platform | YouTube |
| Mode visual | Realistic cinematic |
| Rating | PG |
| Logline | Seorang nenek penjual jamu harus mengantar cucunya ke rumah sakit sebelum badai tiba. |

---

## Langkah 4: Approve Production Bible

Setelah Batch A, B, dan C selesai, AI akan menampilkan **Production Bible**.

Ketik:

```
Approve
```

untuk melanjutkan ke pre-production.

---

## Langkah 5: Ikuti Pre-Production, Production, Post-Production

AI akan memandu Anda secara bertahap:

```
Batch D → Screenplay
Batch E → Master Shot List
Batch F → Visual Prompts
Batch G → Color, Sound, Delivery
Batch H → VFX & Animation (opsional)
Batch I → Audio & Music Scoring (opsional)
Batch J → Budget, Legal & Distribution (opsional)
Batch K → Episodic & Series (opsional)
```

Setiap batch membutuhkan persetujuan Anda sebelum melanjutkan.

> **Catatan**: Batch H, I, J, dan K adalah modul opsional untuk film yang membutuhkan deep-dive VFX, audio/music, planning bisnis/distribusi, atau workflow serial.

---

## Perintah Cepat

| Perintah | Fungsi |
|----------|--------|
| `/film` | Mulai workflow lengkap |
| `/story` | Mulai dari story intake |
| `/cast` | Mulai dari desain karakter |
| `/script` | Mulai dari screenplay |
| `/shoot` | Mulai dari visual prompts |
| `/edit` | Mulai dari post-production |
| `/vfx` | Mulai dari VFX & animation (Batch H) |
| `/audio` | Mulai dari audio & music scoring (Batch I) |
| `/budget` | Mulai dari budget, legal & distribution (Batch J) |
| `/series` | Mulai dari episodic & series (Batch K) |
| `/bible` | Tampilkan templat Production Bible |
| `/help` | Tampilkan daftar perintah |

---

## Contoh Hasil Akhir

Setelah workflow selesai, Anda akan mendapatkan:

```text
[Judul Film] Production/
├── 00_Production_Bible.md
├── 01_Story_Brief.md
├── 02_Character_Bibles/
├── 03_Environment_Designs/
├── 04_Screenplay.md
├── 05_Master_Shot_List.md
├── 06_Storyboards/
├── 07_Visual_Prompts/
├── 08_Voice_Casting.md
├── 09_Sound_Music_Cues.md
├── 10_Edit_Decision_List.md
├── 11_Color_Grading_Reference.md
└── 12_Delivery_Package.md
```

---

## Tips untuk Hasil Terbaik

- **Jangan lewati gate approval**: AI harus mendapat persetujuan eksplisit sebelum melanjutkan.
- **Upload modul sesuai batch**: Jangan memuat semua file sekaligus jika AI terasa lambat.
- **Gunakan `/help`**: Jika AI bingung, tanyakan ulang perintah utama.
- **Referensi visual**: Berikan film atau seniman referensi untuk hasil yang lebih akurat.

---

## Troubleshooting Cepat

| Masalah | Solusi |
|---------|--------|
| AI langsung generate tanpa bertanya | Upload ulang `SKILL.md` dan ingatkan AI untuk mengikuti workflow |
| AI bertanya terlalu banyak sekaligus | Ingatkan: "Maksimal 7 pertanyaan per pesan" |
| AI lupa gate approval | Tanyakan: "Apakah ini sudah di-approve?" |
| Output tidak konsisten | Lampirkan model sheet dan deskripsi visual inti di setiap prompt |

---

## Selanjutnya

Setelah terbiasa dengan quick start, muat modul-modul lain sesuai kebutuhan:

- Karakter: `modules/02-character-design.md`
- Sinematografi: `modules/05-production.md`
- Bank prompt: `modules/07-prompt-bank.md`
- VFX & Animasi: `modules/10-vfx-animation.md`
- Audio & Musik: `modules/11-audio-music-scoring.md`
- Budget & Distribusi: `modules/12-budget-legal-distribution.md`
- Episodic & Series: `modules/13-episodic-series.md`
- Templat Production Bible: `templates/production-bible-template.md`
- Contoh Production Bible: `examples/hujan-di-desa-nenske-production-bible.md`

Selamat membuat film! 🎬