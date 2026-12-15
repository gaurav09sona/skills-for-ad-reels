# 04 — Pre-Production: Screenplay, Storyboard & Shotlist

Modul ini menangani fase pra-produksi setelah story brief dan karakter selesai. Output utama: **screenplay**, **sequence breakdown**, dan **master shot list**.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Batch D — Sequence & Script Breakdown](#batch-d-sequence-script-breakdown)
- [Batch E — Master Shot List](#batch-e-master-shot-list)
- [Continuity Lock](#continuity-lock)
- [Output Batch D–E — Pre-Production Package](#output-batch-de-pre-production-package)
- [Mini Example — "Hujan di Desa Nenske"](#mini-example-hujan-di-desa-nenske)
- [Next Gate](#next-gate)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini setelah user approve Story Brief (Batch A) dan Character Bible (Batch B). Fokus: mengubah cerita menjadi blueprint visual yang bisa diproduksi.

---

## Batch D — Sequence & Script Breakdown

### D1 — Scene List dari Tiga Babak

Dari Three-Act Structure, pecahkan menjadi daftar scene:

```markdown
## SCENE LIST

### Akt I
1. SCENE 1 — [Slugline] — [Deskripsi singkat] — [Durasi est]
2. SCENE 2 — [Slugline] — [Deskripsi singkat] — [Durasi est]
...

### Akt II
...

### Akt III
...
```

**Format Slugline:**
```
INT./EXT. LOKASI — WAKTU
```

Contoh:
```
INT. RUMAH NENKE — PAGI
EXT. DESA HUJAN — SIANG
INT. RUMAH SAKIT — MALAM
```

### D2 — Screenplay Format

Setiap scene harus mengikuti format standar:

```markdown
### SCENE [nomor]
**Slugline:** INT./EXT. LOKASI — WAKTU

**Durasi estimasi:** [MM:SS]

**Deskripsi scene:**
[1–2 paragraf tentang apa yang terjadi]

**Karakter dalam scene:**
- [Nama karakter]
- [Nama karakter]

**Action:**
[narasi visual pergerakan & peristiwa]

**Dialogue:**
KARAKTER A
Dialog pertama.

KARAKTER B
Respons dialog.

**Sound / SFX:**
[deskripsi suara yang didengar]

**Transisi ke scene berikutnya:**
[cara scene berakhir / cut ke scene berikutnya]
```

### D3 — Sequence Breakdown

Gabungkan scene-scene menjadi **sequence** logis (biasanya 3–7 scene per sequence). Setiap sequence punya mini-goal.

```markdown
## SEQUENCE [nomor]: [Nama Sequence]

**Tujuan sequence:** [apa yang harus tercapai di akhir sequence]
**Emosi dominan:** [emosi utama]
**Lokasi utama:** [lokasi]
**Karakter fokus:** [karakter utama sequence]

### Scenes in Sequence
1. SCENE X — [slugline] — [tujuan scene]
2. SCENE Y — [slugline] — [tujuan scene]
3. SCENE Z — [slugline] — [tujuan scene]

### Arc Sequence
- Awal: [status quo sequence]
- Tengah: [konflik/turning point]
- Akhir: [hasil/output sequence]
```

---

## Batch E — Master Shot List

### E1 — Definisi Shot

Untuk setiap scene, buat daftar shot. Satu shot = satu pengambilan gambar kamera dari sudut tertentu.

**Elemen wajib setiap shot:**
1. **Shot ID**: `SC01_SH01` (Scene 01, Shot 01)
2. **Ukuran shot**: ELS, LS, FS, MS, MCU, CU, ECU
3. **Sudut kamera**: Eye-level, Low angle, High angle, Bird's eye, Dutch angle
4. **Gerakan kamera**: Static, Pan, Tilt, Dolly, Truck, Crane, Handheld, Gimbal, Drone
5. **Lensa**: 24mm, 35mm, 50mm, 85mm, 135mm, dll
6. **Pencahayaan setup**: Key light, Fill light, Back light, ambient
7. **Aktor & blocking**: Siapa ada di frame, di mana posisinya
8. **Action / Performance**: Apa yang terjadi dalam shot
9. **Dialogue / Audio**: Dialog atau suara yang didengar
10. **Continuity notes**: Hubungan dengan shot sebelum/berikutnya

### E2 — Shot Size Legend

| Kode | Nama | Deskripsi | Penggunaan |
|------|------|-----------|------------|
| ELS | Extreme Long Shot | Pemandangan sangat luas | Establishing environment |
| LS | Long Shot / Wide Shot | Full body + lingkungan | Konteks, gerakan |
| FS | Full Shot | Full body karakter | Intro karakter |
| MS | Medium Shot | Pinggang ke atas | Dialog, interaksi |
| MCU | Medium Close Up | Dada ke atas | Emosi, dialog intim |
| CU | Close Up | Bahu ke atas | Ekspresi, detail penting |
| ECU | Extreme Close Up | Bagian kecil wajah/objek | Detail emosional |
| OTS | Over The Shoulder | Dari belakang bahu karakter | Dialog dua orang |
| POV | Point of View | Dari sudut pandang karakter | Imersi |

### E3 — Template Master Shot List

```markdown
# MASTER SHOT LIST — [Judul Film]

## SCENE 01 — [Nama Scene]

| Shot ID | Size | Angle | Movement | Lens | Light | Subject | Action | Audio | Continuity |
|---------|------|-------|----------|------|-------|---------|--------|-------|------------|
| SC01_SH01 | ELS | Eye-level | Static | 24mm | Golden hour | Desa kosong | Establish desa hujan | Hujan lebat, angin | — |
| SC01_SH02 | MS | Eye-level | Dolly in | 35mm | Natural window | NENSKE | Nenske melihat luar | Suara hujan | Match cut dari SH01 |
| SC01_SH03 | CU | Slightly low | Static | 85mm | Soft key | NENKE | Wajah khawatir | Hujan | Reaksi terhadap berita |
```

### E4 — Storyboard Prompts

Untuk setiap shot, buat prompt siap generate image storyboard:

```markdown
### Storyboard Prompt for SC01_SH01
```
[shot size], [camera angle], [subject], [action], [lighting], [environment],
[color palette], [mood], cinematic storyboard panel, rough sketch style,
hand-drawn composition notes, --ar [ratio]
```
```

**Contoh:**
```
Extreme long shot, eye-level, empty village street during heavy rain,
warm lights from windows, wet cobblestones reflecting lanterns,
cinematic storyboard panel, rough pencil sketch with composition notes,
dramatic blue-orange color palette, --ar 21:9
```

---

## Continuity Lock

Untuk menjaga konsistensi antar shot:

- **180-Degree Rule**: Jaga axis kamera tetap di satu sisi garis imajiner antar karakter.
- **Eyeline Match**: Jika karakter A melihat ke kanan di shot CU, karakter B harus ditempatkan seolah di kanan frame di shot berikutnya.
- **Prop Continuity**: Posisi prop, pakaian, dan aksesoris harus sama di semua shot dalam satu scene.
- **Lighting Consistency**: Arah cahaya dan warna tidak boleh berubah drastis tanpa alasan cerita.
- **Time Continuity**: Perubahan waktu harus ditandai dengan cut atau transisi yang jelas.

---

## Output Batch D–E — Pre-Production Package

```markdown
# PRE-PRODUCTION PACKAGE — [Judul Film]

## 1. Scene List
[daftar scene per akt]

## 2. Sequence Breakdown
[sequence dengan tujuan dan scene list]

## 3. Screenplay (Complete)
[semua scene lengkap dengan slugline, action, dialog]

## 4. Master Shot List
[tabel shot per scene]

## 5. Storyboard Prompts
[prompt per shot utama]

## 6. Continuity Notes
[catatan penting untuk menjaga konsistensi]
```

---

## Mini Example — "Hujan di Desa Nenske"

**Story**: Seorang nenek penjual jamu harus mengantar cucunya yang sakit ke rumah sakit sebelum hujan badai tiba.

### Scene List

| Akt | Scene | Slugline | Tujuan |
|-----|-------|----------|--------|
| I | 1 | INT. RUMAH NENSKE — PAGI | Perkenalkan khawatir Nenske |
| I | 2 | EXT. JALAN DESA — SIANG | Perjuangan di tengah hujan |
| II | 3 | EXT. JEMBATAN KECIL — SIANG | Konflik: jembatan hampir putus |
| III | 4 | EXT. RUMAH SAKIT — SORE | Resolusi: mereka sampai |

### Screenplay Excerpt — SCENE 1

```
INT. RUMAH NENSKE — PAGI

Cahaya pagi lemas masuk dari jendela bambu. NENSKE (65),
pakaian batik kusam, membasahi kain di dapur. Ia melirik
cucunya, BOCAH (7), terbaring lemah di tikar.

NENSKE
(suara lembut tapi tegas)
Kita harus pergi sekarang, sayang.

Bocah membuka mata perlahan. Hujan mulai turun di luar.
```

### Master Shot List — SCENE 1

| Shot ID | Size | Angle | Movement | Lens | Subject |
|---------|------|-------|----------|------|---------|
| SC01_SH01 | ELS | High | Static | 24mm | Desa hujan dari jauh |
| SC01_SH02 | MS | Eye-level | Dolly in | 35mm | Nenske di dapur |
| SC01_SH03 | CU | Slightly low | Static | 85mm | Wajah khawatir Nenske |
| SC01_SH04 | MCU | Eye-level | Static | 50mm | Bocak di tikar |

### Storyboard Prompt for SC01_SH03

```
Close up, slightly low angle, elderly Indonesian woman with
worried expression, soft natural window light, 85mm lens,
shallow depth of field, cinematic storyboard panel,
blue-orange color palette, --ar 16:9
```

---

### Mini Example 2 — "Kafe Koma" (Rom-Com Webtoon)

**Story**: Seorang barista pemalu secara tidak sengaja menuangkan kopi ke pelanggan yang ternyata kritikus kopi terkenal.

### Scene List

| Akt | Scene | Slugline | Tujuan |
|-----|-------|----------|--------|
| I | 1 | INT. KAFE KOMA — PAGI | Perkenalkan Raka yang gugup |
| I | 2 | INT. KAFE KOMA — PAGI | Insiden tumpahan kopi |
| II | 3 | INT. KAFE KOMA — PAGI | Maya menguji kopi buatan Raka |
| III | 4 | INT. KAFE KOMA — MALAM | Resolusi manis |

### Screenplay Excerpt — SCENE 2

```
INT. KAFE KOMA — PAGI

RAKA (22), barista dengan kacamata, baju kaos band, sedang membuat
latte art. MAYA (25), stylish dengan tas kanvas, menunggu di kasir.

Raka tersandung kabel, cangkir terbang. Kopi hitam tumpah ke kemeja
putih Maya. Waktu seolah berhenti.

RAKA
(pucat)
A-aku sangat minta maaf! Maaf! Maaf!

Maya melihat noda kopi, lalu melihat Raka yang panik. Bibirnya bergerak,
seolah menahan tawa.

MAYA
(santai)
Sudah lama aku ingin ganti warna kemeja.
```

### Master Shot List — SCENE 2

| Shot ID | Size | Angle | Movement | Lens | Subject |
|---------|------|-------|----------|------|---------|
| SC02_SH01 | MS | Eye-level | Static | 35mm | Raka tersandung |
| SC02_SH02 | CU | Eye-level | Slow-mo | 85mm | Kopi tumpah ke kemeja |
| SC02_SH03 | MCU | Slightly high | Static | 50mm | Maya menahan tawa |
| SC02_SH04 | CU | Slightly low | Static | 85mm | Raka panik |

---

## Next Gate

Setelah Pre-Production Package selesai, minta persetujuan user sebelum melanjutkan ke **Batch F — Production & Visual Prompt Generation**.

```
Apakah screenplay dan shot list ini sudah sesuai? Ketik "Approve" untuk masuk ke fase produksi visual.
```
