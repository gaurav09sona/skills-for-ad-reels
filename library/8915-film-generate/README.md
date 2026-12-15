# Complex Film Director — Universal Modular `SKILL.md` v1.0

[![Version](https://img.shields.io/badge/version-v1.0-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Open Source](https://img.shields.io/badge/Open%20Source-Yes-brightgreen.svg)](CONTRIBUTING.md)

Portable skill open-source untuk **Claude, ChatGPT, Gemini, Cursor, Grok, Copilot, dan AI lain**.
> Untuk versi bahasa Inggris, lihat [README.en.md](README.en.md).

Saat di-upload, AI akan menjalankan **intake multi-fase**, membangun **Production Bible**, mendapatkan persetujuan user, lalu menghasilkan materi film multi-shot — mulai dari story intake, desain karakter, screenplay, shot list, visual prompts, hingga post-production dan delivery.

---

## Table of Contents

<!-- TOC_START -->

- [Tentang Repo Ini](#tentang-repo-ini)
- [Daftar File](#daftar-file)
- [Cara Menggunakan](#cara-menggunakan)
- [Yang Didapatkan](#yang-didapatkan)
- [Tujuan Desain](#tujuan-desain)
- [Alur Kerja A → G](#alur-kerja-a-g)
- [Batas Konteks & Strategi Upload AI](#batas-konteks-strategi-upload-ai)
- [Penanganan Masalah](#penanganan-masalah)
- [Keamanan](#keamanan)
- [Cara Berkontribusi](#cara-berkontribusi)
- [Versi](#versi)
- [Lisensi](#lisensi)

<!-- TOC_END -->
---

## Tentang Repo Ini

**Complex Film Director** adalah skill AI modular open-source yang dirancang untuk membantu filmmaker, creator, dan developer membangun film — mulai dari ide hingga delivery — dengan bantuan AI generatif.

Repo ini menggabungkan praktik terbaik dari screenwriting, production design, sinematografi, prompt engineering, post-production, dan distribusi film menjadi satu workflow terstruktur. Setiap modul dapat di-upload secara bertahap ke AI chat favorit Anda, sehingga tetap efisien meskipun model yang digunakan memiliki context limit rendah.

Prinsip utama repo ini:

- **Open by default**: siap dipakai, difork, dan dikembangkan bersama.
- **Platform agnostic**: bekerja di Claude, ChatGPT, Gemini, Cursor, Grok, Copilot, maupun AI model lokal.
- **Human-in-the-loop**: setiap fase butuh persetujuan user sebelum melanjutkan.
- **Safety first**: konten yang dihasilkan harus aman, menghormati budaya, dan bebas dari stereotip negatif.

## Daftar File

| File | Fungsi |
|------|--------|
| `SKILL.md` | Entry point utama — workflow, perintah, safety, dan modul map |
| `modules/01-story-intake.md` | Penggalian cerita, logline, struktur tiga babak (Batch A) |
| `modules/02-character-design.md` | Desain karakter lengkap: fundamen, model sheet, arc, expressions, demographics (Batch B) |
| `modules/03-environment-world.md` | Latar, lokasi, environment matching (Batch C) |
| `modules/04-pre-production.md` | Screenplay, storyboard, master shot list (Batch D–E) |
| `modules/05-production.md` | Sinematografi, kamera, lensa, lighting (Batch F) |
| `modules/06-post-production.md` | Editing, color grading, sound, music, delivery (Batch G) |
| `modules/07-prompt-bank.md` | Bank prompt siap pakai: budaya, adaptasi, depth, produksi, audio, QC (Batch Any) |
| `modules/08-film-prompt-engineering.md` | Teknik prompt engineering untuk film (image/video, seed, negative prompts) |
| `modules/09-ai-platform-guide.md` | Panduan platform AI: Claude, ChatGPT, Gemini, Midjourney, Sora, Runway, dll. |
| `modules/10-vfx-animation.md` | VFX dan animation pipeline: particles, simulation, CGI, motion graphics |
| `modules/11-audio-music-scoring.md` | Audio design, music scoring, sound effects, voice/dialogue pipeline |
| `modules/12-budget-legal-distribution.md` | Budgeting, legal clearance, contracts, distribution & festival strategy |
| `modules/13-episodic-series.md` | Workflow film serial, web series, anthology, multi-episode arcs |
| `modules/99-module-map.md` | Peta modul lengkap untuk referensi cepat |
| `templates/production-bible-template.md` | Templat Production Bible + screenplay + shot list siap pakai |
| `examples/hujan-di-desa-nenske-production-bible.md` | Contoh Production Bible lengkap siap pakai |
| `README.en.md` | Versi bahasa Inggris dari README ini |
| `CONTRIBUTING.en.md` | Versi bahasa Inggris dari CONTRIBUTING.md |
| `PUBLISHING.md` | Checklist publikasi repo ke GitHub |
| `RELEASE_NOTES.md` | Catatan rilis v1.0 untuk GitHub Releases |
| `SKILL.all-in-one.md` | Versi satu file dari SKILL.md + semua modul untuk upload sekali ke AI |
| `assets/banner.svg` | Banner vektor untuk social preview GitHub |
| `assets/banner.png` | Banner PNG siap pakai (1280×640) untuk social preview GitHub |
| `assets/README.md` | Instruksi mengekspor banner ke PNG |
| `references/` | Konten ensiklopedik: country database, cultural encyclopedia, depth systems, body design, specialized reference — muat hanya saat butuh referensi mendalam |
| `docs/` | Landing page GitHub Pages — dokumentasi online |

## Cara Menggunakan

### Pilihan 1: Satu File Upload Sekali (Paling Mudah)

Untuk pengalaman **satu klik upload**, gunakan file yang sudah digabungkan:

1. Buka file **`SKILL.all-in-one.md`** di repo ini.
2. Copy seluruh isinya (atau download file itu saja).
3. Paste ke chat AI (Gemini, Claude, atau ChatGPT).
4. Ketik `/film` atau `bikin film kompleks`.

> **Cocok untuk**: Gemini 1.5 Pro/Flash, Claude 3.5 Sonnet, atau model lain dengan context window besar.
>
> **Catatan penting**: File ini sangat besar dan berisi banyak contoh. Pastikan AI membaca **SYSTEM INSTRUCTION** di awal file — AI harus mulai dengan pertanyaan intake dan TIDAK boleh membuat video/demo sebelum user menyelesaikan intake. Kalau AI langsung generate, pakai **Pilihan 2** (upload modular) di bawah.
>
> **Catatan**: Link internal di `SKILL.all-in-one.md` ditampilkan sebagai teks biasa (bukan link klik) karena file ini berdiri sendiri. AI tetap bisa membaca referensi tersebut.

Jika AI Anda punya context limit ketat, muat modul sesuai kebutuhan:

1. Clone atau download repo ini (atau unduh ZIP).
2. Baca `modules/00-quickstart.md` untuk panduan 5 menit.
3. Upload file-file di tabel di atas ke AI chat Anda secara bertahap.
4. Ketik salah satu perintah:
   - `/film` atau `bikin film kompleks` — mulai workflow lengkap
   - `/story`, `/cast`, `/location`, `/script`, `/shoot`, `/edit`, `/prompts`
   - `/vfx`, `/audio`, `/budget`, `/series` — mulai modul opsional
   - `/bible` — tampilkan templat Production Bible
5. Ikuti intake Batch A → G.
6. Approve Production Bible dan setiap gate.
7. Ambil materi film final.

### Cara Download Semua File Sekaligus

**Menggunakan git:**

```bash
git clone https://github.com/wahyuibnu/Film-Generate.git
```

**Menggunakan ZIP:**

1. Buka repo di GitHub.
2. Klik tombol hijau **Code** → **Download ZIP**.
3. Ekstrak ZIP di komputer Anda.
4. Semua file modul sudah ada di folder `modules/`.

### Dokumentasi Online (GitHub Pages)

Repo ini memiliki landing page dokumentasi online di `docs/index.html`.

**Untuk mengaktifkan GitHub Pages:**

1. Buka repo di GitHub → tab **Settings** → sidebar **Pages**.
2. Pada **Source**, pilih **Deploy from a branch**.
3. **Branch**: `main`, **folder**: `/docs`.
4. Klik **Save**.
5. Setelah beberapa menit, halaman akan live di:
   `https://wahyuibnu.github.io/Film-Generate/`

> **Catatan**: Halaman ini statis (HTML/CSS murni). Tidak perlu build tools atau framework.

## Yang Didapatkan

- **Production Bible** (story, characters, world, departments)
- **Sequence breakdown & screenplay**
- **Master shot list dengan continuity locks**
- **Visual / video prompts per shot**
- **Edit decision list, color grade, sound/music cues**
- **Delivery package per platform**

## Tujuan Desain

- **Cross-platform** — tidak terikat ke satu vendor AI
- **Modular** — muat di context limit berbagai model AI
- **Complete pipeline** — dari story intake hingga delivery
- **Safe & inclusive** — filter safety dan representasi budaya terintegrasi
- **Confirm before generate** — setiap fase butuh persetujuan user

## Alur Kerja A → G

```
[BATCH A] Story & Universe
        ↓
[BATCH B] Character Roster & Design
        ↓
[BATCH C] Environment & World
        ↓
   [GATE 1] Production Bible Approval
        ↓
[BATCH D] Sequence & Screenplay
        ↓
[BATCH E] Master Shot List & Storyboard
        ↓
   [GATE 2] Pre-Production Approval
        ↓
[BATCH F] Production & Visual Prompts
        ↓
   [GATE 3] Visual Approval
        ↓
[BATCH G] Post-Production & Delivery
        ↓
[OPTIONAL] Batch H — VFX & Animation
[OPTIONAL] Batch I — Audio & Music Scoring
[OPTIONAL] Batch J — Budget, Legal & Distribution
[OPTIONAL] Batch K — Episodic & Series
        ↓
   [FINAL] Delivery Package
```

> **Catatan**: Batch H, I, J, dan K adalah modul opsional untuk film yang membutuhkan deep-dive VFX, audio/music, planning bisnis/distribusi, atau workflow serial. Modul-modul ini dapat dijalankan paralel atau setelah Batch G.

## Batas Konteks & Strategi Upload AI

Repo ini memiliki modul besar yang cocok untuk AI modern, tetapi masih bisa di-upload bertahap untuk AI dengan context limit ketat.

### Perkiraan Token per File

| File | Baris | Perkiraan Token | Catatan |
|------|-------|----------------|-------|
| `SKILL.md` | 400 | ~3.200 | Always load |
| `modules/01-story-intake.md` | 172 | ~1.400 | Batch A |
| `modules/02-character-design.md` | 3.457 | ~27.700 | Batch B (largest module) |
| `modules/03-environment-world.md` | 87 | ~700 | Batch C |
| `modules/04-pre-production.md` | 327 | ~2.600 | Batch D–E |
| `modules/05-production.md` | 271 | ~2.200 | Batch F |
| `modules/06-post-production.md` | 362 | ~2.900 | Batch G |
| `modules/07-prompt-bank.md` | 1.973 | ~15.800 | Reference (open anytime) |
| `modules/08-film-prompt-engineering.md` | 326 | ~2.600 | Reference |
| `modules/09-ai-platform-guide.md` | 293 | ~2.300 | Reference |
| `modules/10-vfx-animation.md` | 289 | ~2.300 | Reference (VFX/animation) |
| `modules/11-audio-music-scoring.md` | 291 | ~2.300 | Reference (audio/music) |
| `modules/12-budget-legal-distribution.md` | 337 | ~2.700 | Reference (business/legal) |
| `modules/13-episodic-series.md` | 302 | ~2.400 | Reference (series) |
| `modules/99-module-map.md` | 102 | ~800 | Always load |
| `templates/production-bible-template.md` | 242 | ~1.900 | Template |
| `examples/hujan-di-desa-nenske-production-bible.md` | 312 | ~2.500 | Example |
| `references/02-countries.md` | 226 | ~1.800 | Database karakter per 80+ negara |
| `references/02-prompts.md` | 327 | ~2.600 | 500+ prompt karakter siap pakai |
| `references/07-culture.md` | 368 | ~2.900 | Ensiklopedia budaya global |
| `references/07-depth.md` | 95 | ~800 | Sistem kedalaman karakter |
| `references/07-body-design.md` | 76 | ~600 | Desain tubuh: rambut, tangan, mata, kulit |
| `references/07-specialized.md` | 51 | ~400 | Referensi spesialis (historical, fantasy, dll.) |

> **Catatan**: Token counts di tabel di atas adalah perkiraan kasar; penggunaan token aktual tergantung pada tokenizer model AI yang digunakan. Gambar, attachment, atau formatting rich-text dapat menambah penggunaan token.

### Rekomendasi Berdasarkan Model AI

| Model | Context Window | Strategy |
|-------|----------------|----------|
| **Gemini 1.5 Pro/Flash** | 1M+ tokens | Upload semua file sekaligus |
| **Claude 3.5 Sonnet** | 200K tokens | Upload semua untuk film pendek; muat aktif saja untuk film kompleks |
| **Claude 3 Haiku** | 200K tokens | Upload semua *jika* AI cukup kuat; prefer muat aktif saja |
| **GPT-4o** | 128K tokens | Muat modul aktif + `SKILL.md` + `99-module-map.md`; hindari upload semua |
| **GPT-4 / model lokal** | 8K–32K tokens | Upload hanya modul yang sedang aktif |

### Untuk AI dengan Context Limit Terbatas

**Jangan upload semua file sekaligus jika AI Anda punya context limit ketat.** Muat modul secara bertahap sesuai batch:

1. Mulai dengan `SKILL.md` + `modules/01-story-intake.md` + `modules/99-module-map.md`.
2. Saat Batch B: muat `modules/02-character-design.md`.
3. Muat `modules/03-environment-world.md` saat Batch C.
4. Muat `modules/04-pre-production.md` saat Batch D–E.
5. Muat `modules/05-production.md` saat Batch F.
6. Muat `modules/06-post-production.md` saat Batch G.
7. `modules/07-prompt-bank.md` dapat dibuka kapan saja sebagai referensi.
8. `modules/99-module-map.md` sebaiknya dimuat bersama `SKILL.md` untuk referensi cepat.

> **Catatan untuk Claude 3.5 Sonnet (200K)**: Untuk film kompleks dengan banyak karakter atau prompt sangat detail, muat modul aktif saja meskipun context window 200K cukup besar. Ini menjaga ruang untuk output AI yang panjang.

> Untuk panduan upload selengkapnya, lihat `modules/99-module-map.md`.

## Penanganan Masalah

| Masalah | Penyebab | Solusi |
|---------|----------|--------|
| AI langsung generate film tanpa intake | AI tidak memuat SKILL.md atau modul tidak lengkap | Upload ulang `SKILL.md` dan minta AI baca instruksi workflow |
| AI melupakan gate approval | Context overload atau file terlalu panjang | Muat hanya modul yang sedang aktif; remind AI untuk minta approve |
| AI menghasilkan konten tidak aman | Prompt user mengandung hal berbahaya | AI harus menolak sopan; referensi ke safety di `SKILL.md` |
| Output tidak konsisten antar shot | AI tidak melihat model sheet atau character bible | Lampirkan model sheet dan deskripsi visual inti di setiap prompt |
| AI mengira ini hanya skill karakter | File film pipeline belum dimuat | Upload `modules/04-`, `05-`, `06-` dan jelaskan ini adalah film pipeline |

## Keamanan

- Tidak ada konten NSFW atau kekerasan berlebihan
- Tidak ada deepfake tanpa izin
- Tidak ada pelanggaran hak cipta
- Tidak ada impersonasi tanpa persetujuan
- Hormati budaya dan hindari stereotip negatif

Lihat [SECURITY.md](SECURITY.md) untuk kebijakan keamanan lengkap.

## Cara Berkontribusi

Kami terbuka untuk kontribusi! Lihat [CONTRIBUTING.md](CONTRIBUTING.md) untuk panduan lengkap dan [SECURITY.md](SECURITY.md) untuk kebijakan keamanan.



Beberapa cara Anda bisa membantu:
- Laporkan bug atau typo melalui issue.
- Tambahkan contoh Production Bible untuk film lain di folder `examples/`.
- Perbaiki terjemahan atau klarifikasi.
- Uji skill ini dengan platform AI favorit Anda dan laporkan hasilnya.

## Versi

- **v1.0** — Stable open-source release: modular film director pipeline lengkap (A–K), Production Bible template & example, VFX/audio/budget/series modules, prompt engineering, dan dokumentasi open-source.
- **v0.9-beta** — Pre-release internal: episodic series, advanced prompt engineering, sample Production Bible.
- **v0.8-beta** — Pre-release internal: VFX/animation, audio/music scoring, budget/legal/distribution, Production Bible template.
- **v0.7-beta** — Pre-release internal: structure simplification, merged modules, context limit docs.
- **v0.1-beta** — Original single-file character encyclopedia.

## Lisensi

[MIT](LICENSE) — use, fork, remix.

---

**Disclaimer**: Repo ini adalah alat bantu AI untuk filmmakers dan creator. Pengguna tetap bertanggung jawab penuh atas konten yang mereka hasilkan. Pastikan semua output mematuhi hukum, etika, dan kebijakan platform AI yang Anda gunakan.
