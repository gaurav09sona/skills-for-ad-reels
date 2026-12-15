# 01 — Story Intake & Universe Building

Modul ini menangani fase pertama (Batch A) dari workflow **Complex Film Director**: menggali cerita, dunia, dan visi artistik sebelum karakter atau aset visual dibuat.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Batch A: Story & Universe Intake](#batch-a-story-universe-intake)
- [Output Batch A — Story Brief](#output-batch-a-story-brief)
- [Archetype Story Roles](#archetype-story-roles)
- [Safety & Storytelling Guidelines](#safety-storytelling-guidelines)
- [Next Gate](#next-gate)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini ketika user memulai dengan perintah `/film` atau `bikin film kompleks`. AI harus menjalankan intake bertahap, maksimal 7 pertanyaan per pesan.

---

## Batch A: Story & Universe Intake

### A1 — Identitas Proyek

Tanyakan ke user (maks 7 pertanyaan):

1. **Judul film** (bisa sementara): ...
2. **Genre utama**: Drama / Komedi / Aksi / Fantasi / Sci-Fi / Horor / Romantis / Dokumenter / Lainnya
3. **Sub-genre atau tone campuran**: Misal: "dark comedy", "sci-fi noir", "magical realism"
4. **Durasi target**: Short film (1–15 menit) / Medium (15–45 menit) / Feature (60+ menit) / Tidak tahu
5. **Target platform**: YouTube / TikTok/Reels / Festival / Streaming / Cinema / Iklan / Internal
6. **Mode visual utama**: Realistic / Cartoon / Anime / Mixed media / Stop-motion / 3D CGI / Tidak tahu
7. **Rating target**: PG / PG-13 / R / All-ages

### A2 — Premis & Logline

Setelah identitas proyek dikumpulkan, minta user membuat premis:

**Template Premis:**
```
[Protagonis] yang [kondisi awal], harus [tujuan/kebutuhan]
sementara [konflik/hambatan], yang memaksa mereka [perubahan/transformasi].
```

**Template Logline:**
```
[Siapa] harus [apa] sebelum [deadline/stakes], atau [konsekuensi buruk].
```

Contoh logline:
> Seorang nenek penjual jamu harus mengantar cucunya yang sakit ke rumah sakit sebelum hujan badai tiba, tetapi kendaraannya hilang di tengah malam.

### A3 — Struktur Tiga Babak

Bantu user membangun struktur cerita:

| Bab | Persen Durasi | Fungsi | Pertanyaan Bantu |
|-----|--------------|--------|------------------|
| **Akt I — Setup** | 20–25% | Perkenalan dunia, karakter, status quo, inciting incident | Dunia seperti apa? Siapa karakter utama? Apa yang membuatnya keluar dari zona nyaman? |
| **Akt II — Konfrontasi** | 50–55% | Konflik meningkat, midpoint, karakter berubah | Apa hambatan utama? Apa yang ditemukan di tengah cerita? Karakter kehilangan apa? |
| **Akt III — Resolusi** | 20–25% | Klimaks, fallout, akhir cerita | Bagaimana pertarungan terakhir? Apa yang berubah setelahnya? Akhir bahagia, sedih, atau terbuka? |

### A4 — Tema & Pesan

Tanyakan:
- Tema utama: cinta, kehilangan, persahabatan, korupsi, identitas, dll
- Pesan yang ingin disampaikan kepada audiens
- Emotional takeaway: perasaan apa yang harus tertinggal setelah film selesai?

### A5 — Dunia & Aturan Internal

Untuk film fiksi/non-realistis:
- Tahun / era / timeline
- Lokasi geografis / dunia fiksi
- Aturan dunia: sihir, teknologi, hukum fisika, politik, agama
- Mood visual & warna dominan dunia

### A6 — Referensi & Inspirasi

Minta user memberikan:
- 2–3 film referensi
- 2–3 referensi visual (pinterest, seniman, gaya warna)
- Soundtrack / musik referensi

---

## Output Batch A — Story Brief

Setelah Batch A selesai, generate dokumen berikut:

```markdown
# STORY BRIEF: [Judul Film]

## Identitas
- Judul: [judul]
- Genre: [genre]
- Tone: [tone]
- Durasi target: [durasi]
- Platform: [platform]
- Rating target: [rating]

## Logline
[logline 1–2 kalimat]

## Premis
[premis 2–3 kalimat]

## Three-Act Structure
### Akt I — Setup
[ringkasan setup & inciting incident]

### Akt II — Konfrontasi
[ringkasan konflik utama & midpoint]

### Akt III — Resolusi
[ringkasan klimaks & ending]

## Tema & Pesan
- Tema: [tema]
- Pesan: [pesan]
- Emotional takeaway: [perasaan]

## Dunia & Aturan
[Era, lokasi, aturan internal, mood visual]

## Referensi
- Film: [film]
- Visual: [referensi visual]
- Musik: [referensi musik]

## Catatan Produksi
[hal-hal khusus seperti anggaran rendah, lokasi unik, atau pembatasan]
```

---

## Archetype Story Roles

Setelah Story Brief selesai, tentukan peran karakter dalam cerita:

| Peran | Fungsi | Pertanyaan Intake |
|-------|--------|-------------------|
| **Protagonis** | Tokoh utama yang mengalami perubahan | Siapa yang punya kebutuhan paling kuat? |
| **Antagonis** | Hambatan utama (bisa orang, diri sendiri, sistem, alam) | Siapa/apa yang menghalangi tujuan protagonis? |
| **Mentor** | Membimbing protagonis | Siapa yang memberi pengetahuan/kekuatan? |
| **Ally** | Teman atau pendukung | Siapa yang membantu protagonis? |
| **Herald** | Memicu peristiwa penting | Siapa yang membawa berita/panggilan? |
| **Trickster** | Mengganggu rencana, kadang lucu | Siapa yang membuat kekacauan? |
| **Love Interest** | Minat romantis | Jika ada, siapa dan apa dinamikanya? |

---

## Safety & Storytelling Guidelines

- Jangan buat cerita yang memuliakan kekerasan, diskriminasi, atau stereotip berbahaya.
- Hindari deepfake atau impersonasi tokoh nyata tanpa izin.
- Untuk cerita anak-anak: tema harus jelas, antagonis tidak terlalu menakutkan, dan resolusi memberi harapan.
- Semua film tetap PG-friendly kecuali user eksplisit meminta rating lebih tinggi (dan tetap aman).

---

## Next Gate

Setelah Story Brief selesai, minta persetujuan user sebelum melanjutkan ke **Batch B — Character Roster** (`modules/02-character-design.md`).

```
Apakah Story Brief ini sudah sesuai dengan visi Anda? Ketik "Approve" untuk melanjutkan ke casting karakter, atau beri revisi.
```
