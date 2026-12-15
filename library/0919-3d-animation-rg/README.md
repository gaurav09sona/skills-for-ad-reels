# 3d-animation-rg

Skill Claude untuk merencanakan dan memproduksi **serial komedi-misteri animasi 3D bergaya figur mainan blok**:
tokoh 3D kotak membulat dengan wajah 2D, set Indonesia, garis tinta tipis, subtitle kapital 2–3 kata dengan label
pembicara, dan narasi "gue" orang pertama. Semua dirender dengan **three.js di dalam Remotion** di PC sendiri, tanpa
AI video generator.

| Hasil look test (9:16) | |
|---|---|
| ![shot lebar](templates/toy-short/look_shotA.jpg) | ![close-up](templates/toy-short/look_shotB.jpg) |

Terinspirasi dari [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) dan metodenya:
**ukur referensi per frame, jangan beropini**, tulis aturan dari angka, lalu bangun dan bandingkan sampai cocok.

## Yang dikerjakan skill ini
- **Rencana cerita berbulan-bulan**: pilihan dunia cerita, bible tokoh dan set, logline per episode, dan buku
  catatan kesinambungan cerita.
- **Gaya dan palet**: opsi gaya tokoh/set dan palet warna (atau dari gambar referensi Anda), lalu jadwal pembuatan aset.
- **Sistem konten Part → Episode → Volume**:
  - 3 **Part** per hari untuk TikTok (9:16, 65–95 detik)
  - 1 **Episode** per hari untuk YouTube (Part 1–3 digabung, bagian berulang dibuang)
  - 1 **Volume** per pekan untuk YouTube (7 episode, dirender ulang **16:9**)
  - Sebulan: 84 part + 28 episode + 4 volume = 116 publikasi
- **Antrean render malam otomatis**: render → tempel audio → QA → gabung episode → versi 16:9, lewat Task Scheduler
  Windows, sambil Anda tidur.
- **Alat ukur referensi**: ukur channel referensi Anda sendiri per frame (cut, gerak kamera, warna) untuk target angka.

## Isi repo
| Path | Isi |
|---|---|
| `SKILL.md` | Alur lengkap 0–12, titik masuk, aturan, nilai visual yang lolos uji |
| `references/STYLE_BIBLE.md` | Ringkasan satu halaman: target naskah, visual, audio |
| `references/naskah_formula.md` | Formula cerita 8 beat, teknik humor, ukuran kalimat |
| `references/produksi_distribusi.md` | Part/Episode/Volume, nama file, jadwal harian, otomasi |
| `references/template_serial.md` | Template `BIBLE.md`, `RENCANA.md`, `STORY_LEDGER.md` |
| `references/reports/` | Angka terukur (20 video, 66.177 frame) dan catatan gaya visual |
| `scripts/` | `measure.py` + `aggregate.py` (ukur per frame), `sbs_sheet.py` (berdampingan), `short_qa.py` (QA) |
| `templates/toy-short/` | Proyek Remotion siap salin: tokoh blok, set dapur, tinta, blur, grade, subtitle, 9:16 + 16:9, antrean render, penggabung episode |

Video, frame, dan analisa cerita channel referensi **tidak** disertakan. Ukur referensi Anda sendiri dengan langkah 0
di `SKILL.md` dan simpan hasilnya di luar repo.

## Instalasi
1. Clone ke folder skill Claude:
   ```bash
   git clone https://github.com/rahardiansurya78/3d-animation-rg.git ~/.claude/skills/3d-animation-rg
   ```
2. Yang dibutuhkan:
   - Node.js + Google Chrome (Remotion merender lewat Chrome)
   - Python 3 dengan `numpy` dan `opencv-python` (untuk alat ukur)
   - ffmpeg
   - Proyek Remotion dari `templates/toy-short/` (`npm install` di sana: Remotion 4.0.242, `@remotion/three`,
     three 0.169)
3. Di Claude Code, ketik `/3d-animation-rg` atau minta: *"bikin serial animasi figur mainan 3D"*.

## Catatan
- Kecepatan render di PC uji: ±1,5 detik per frame (9:16) dan ±1,3 detik per frame (16:9). Part 80 detik ≈ 1 jam.
- Setiap render Remotion menyalin folder `public/` ke folder temp; set `REMOTION_TMP` ke disk yang besar.
- Status: look test, versi 16:9, antrean render, dan penggabung episode sudah diuji. Adegan malam, tokoh berjalan,
  layar HP, audio, dan render semalam penuh belum diuji (lihat bagian Status di `SKILL.md`).
- Cerita, tokoh, suara, dan logo selalu milik Anda sendiri. Pakai referensi hanya untuk gaya dan formula, bukan isi.

## Lisensi
Kode dan dokumen: MIT (lihat `LICENSE`). `ink.ts`, `lensblur.ts`, `grade.ts`, `sbs_sheet.py`, dan `short_qa.py`
berasal dari [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) © 2026 Mr omi (MIT).
