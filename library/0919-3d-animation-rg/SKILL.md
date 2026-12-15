---
name: 3d-animation-rg
description: Rencanakan dan produksi serial komedi-misteri animasi 3D bergaya "figur mainan blok" — karakter 3D kotak membulat dengan wajah 2D, set Indonesia, garis tinta tipis, subtitle kapital 2–3 kata dengan label pembicara, narasi "gue" orang pertama — dirender dengan three.js di dalam Remotion, tanpa AI video generator. Mencakup rencana cerita berbulan-bulan, pilihan gaya tokoh/set dan palet, jadwal aset, naskah 3 part per hari (TikTok 9:16, 65–95 dtk), Episode gabungan (YouTube 9:16), Volume mingguan 16:9 yang dirender ulang horizontal, antrean render malam otomatis, dan penamaan file. Termasuk alat untuk mengukur channel referensi Anda sendiri per frame. Gunakan saat pengguna minta "animasi kotak/blok/mainan 3D", "serial figur mainan 3D", rencana konten Part/Episode/Volume, cerita bersambung Bagian 1/2/3, jadwal render malam, atau "pakai 3d-animation-rg" — walaupun tidak menyebut nama skill.
---

# 3d-animation-rg — serial animasi 3D figur mainan blok (three.js + Remotion)

Metodenya: **ukur referensi per frame, jangan beropini**, tulis aturan dari angka, bangun dengan kode, bandingkan
berdampingan dengan referensi sampai angkanya cocok. Angka target di `references/` diukur dari 20 Shorts teratas
sebuah channel animasi cerita Indonesia bergaya figur mainan (66.177 frame). Video, frame, dan analisa cerita channel
itu sengaja **tidak** disertakan; ukur sendiri referensi Anda di langkah 0.

## Aturan tetap
- **Referensi hanya bahan studi pribadi.** Video channel referensi (disimpan lokal di `<REF_DIR>`) dan frame/sheet hasil
  ukurnya tidak boleh diunggah, dikirim, atau dipakai sebagai potongan video.
- **Semua milik pengguna sendiri:** cerita, dunia, tokoh, nama, desain, suara, logo, handle. Jangan pernah memakai
  tokoh, nama, merek fiktif, logo, atau handle channel referensi, dan jangan menyebut nama channel itu di video,
  judul, atau deskripsi.
- Ambil **gaya dan formula** (ukuran, ritme, struktur), bukan isi. Premis atau dunia yang mirip channel referensi → ganti.
- Bahasa Indonesia gaul Jakarta untuk narasi ("gue/lo"), logat daerah untuk tokoh tua/daerah.
- Claude **tidak mengunggah atau mempublikasikan** video. Unggah dan jam tayang dijadwalkan pengguna.
- Mengubah pengaturan sistem (Task Scheduler, daya, Windows Update) dan menghapus file render lama: hanya dengan
  persetujuan pengguna.
- Simpan setiap selesai satu langkah. Path yang berisi spasi selalu dikutip.

## Sistem konten (detail: `references/produksi_distribusi.md`)
**Part** (TikTok, 9:16, 65–95 dtk) ×3 per hari → **Episode** (YouTube, 9:16, Part 1+2+3 tanpa 4 bagian berulang,
±3–4,5 menit) → 7 episode → **Volume** (YouTube, 16:9 dirender ulang horizontal, ±25 menit) per pekan. Sebulan =
84 part + 28 episode + 4 volume. Nama file `<SERI>-V01-E02-P1` (episode mulai ulang tiap volume). Produksi satu hari
di depan, render setiap malam 23.00 lewat antrean otomatis.

## Titik masuk
| Pengguna datang dengan | Mulai dari |
|---|---|
| Belum punya dunia cerita | Langkah 1 |
| Bible sendiri (`BIBLE.md`, lihat `references/template_serial.md`) | Langkah 2 |
| Bible + gambar referensi tokoh dan set | Langkah 3 (referensi diterjemahkan ke kode di langkah 8 dan dicek di langkah 9) |
| Bible + gambar referensi, palet juga diambil dari referensi | Langkah 4 (palet = angka yang diukur dari gambar referensi) |
| Serial sudah berjalan, minta episode/pekan berikutnya | Langkah 5 |
| Minta tambah bulan atau ubah arc | Langkah 1 (revisi `RENCANA.md` setelah membaca `STORY_LEDGER.md`) |

## Bahan (baca sebelum menulis atau membangun)
| File | Isi |
|---|---|
| `references/STYLE_BIBLE.md` | Ringkasan satu halaman: formula naskah + target visual + target audio |
| `references/naskah_formula.md` | Formula cerita 8 beat, teknik humor, ukuran kalimat, pola premis yang ramai |
| `references/produksi_distribusi.md` | Part/Episode/Volume, bagian yang dibuang, 16:9, nama file, jadwal, otomasi |
| `references/template_serial.md` | Template `BIBLE.md`, `RENCANA.md`, `STORY_LEDGER.md` |
| `references/reports/motion_grade.md` | Angka terukur: cut, panjang shot, gerak kamera, kecerahan, kontras, saturasi |
| `references/reports/visual_style.md` | Karakter, set, tinta, cahaya, UI, teks overlay (pengamatan) |

## Alur kerja

### 0. Siapkan referensi sendiri (opsional, sekali lalu tiap ±2 minggu)
1. Daftar video channel referensi: `yt-dlp --flat-playlist --print "%(id)s|%(title)s" <URL channel>/shorts`.
2. Download ke `<REF_DIR>` (di background, `--no-overwrites --ignore-errors`), mis.
   `-o "<REF_DIR>/%(upload_date)s_%(title)s_%(id)s.%(ext)s" --write-info-json`. Download yang belum ada saja.
3. Ukur 20 video teratas per frame: `python scripts/measure.py <video> <REF_DIR>/ukur --sheets`, lalu
   `python scripts/aggregate.py <REF_DIR>/ukur references/reports/motion_grade.md` (menimpa angka bawaan).
4. Ambil beberapa frame penuh untuk side-by-side di langkah 9; simpan di luar repo.

### 1. Rencana cerita N bulan (sekali per serial, bisa dikembangkan)
- Tanya berapa bulan. Kalau belum ada dunia cerita: beri **3–5 pilihan dunia** (tabel: narator, mesin premis, set
  inti, contoh hook) + saran. Kriteria: mesin premis yang tidak habis untuk 28 episode/bulan, 3–5 set inti yang dipakai
  ulang, narator dengan taruhan pribadi, orisinal (bukan tiruan dunia channel referensi).
- Tulis di folder serial (template `references/template_serial.md`): `BIBLE.md` (dunia, tokoh, set, brand, kode
  seri), `RENCANA.md` (arc per bulan, tema per volume, **logline per episode dengan tokoh dan set**), dan
  `STORY_LEDGER.md` kosong. Naskah penuh belum ditulis di sini.
- Pengguna membaca dan menyetujui. Revisi/tambah bulan kapan pun: baca `STORY_LEDGER.md` dulu supaya tetap nyambung.

### 2. Gaya karakter dan set
- **Claude memberi opsi:** render gambar diam lineup tokoh + satu set dalam 2–3 variasi (mis. blok gempal ±2,3
  kepala · lebih ramping ±3 kepala · lebih bulat ala vinyl; mata lukis vs mata titik; set sederhana vs penuh
  properti), **atau pengguna memberi gambar referensi** → Claude menerjemahkan ke kode, merender berdampingan dengan
  referensi, lalu mendiskusikan bagian yang belum cocok.
- Batasan jujur: mesin ini membuat bentuk dari balok dan primitif membulat; kain berlipat, rambut helai, atau wajah
  realistis tidak bisa ditiru persis — hasilnya selalu versi "mainan" dari referensi.
- Simpan pilihan dan spesifikasi kode tiap tokoh di `BIBLE.md`.

### 3. Palet warna dan cahaya
- Render 3 gambar diam **dengan tokoh dan set dari langkah 2**: A seperti referensi (hangat krem, hitam terangkat) ·
  B jenuh dan cerah (langit biru kuat, sore keemasan ungu-biru) · C palet khusus dunia itu. Pengguna memilih.
- Kalau palet diambil dari gambar referensi pengguna: ukur luma, kontras, saturasi, p5, p95, dan nada dari gambar itu.
- Simpan preset `GRADE_<SERI>` + cahaya siang/malam dan **target angka** di `BIBLE.md`. Target ini menggantikan angka
  warna referensi di langkah 9; ritme cut dan gerak kamera tetap memakai `motion_grade.md`.

### 4. Jadwal pembuatan aset
- Hitung dari `RENCANA.md` aset mana yang muncul di banyak episode (inti) dan mana yang sekali-dua kali.
- Tampilkan pembagiannya, lalu tanya: **per hari** · **per pekan (= per volume)** · **per bulan** · **semua sekaligus**.
  Saran default: **inti di awal** (tokoh utama + set yang sering muncul), **sisanya per pekan** dari 7 logline pekan itu.
- Aset tersimpan sebagai kode dan dipakai ulang identik di semua episode (tokoh di `src/toy/cast.ts`, set di
  `src/toy/sets/`). Kunci desain sebelum serial diunggah; perbaikan desain di tengah jalan sebaiknya di pergantian musim.

### 5. Naskah (per batch pekan)
- Mulai pekan: tampilkan 7 logline dari `RENCANA.md`, pengguna boleh menukar, lalu tulis naskah penuh
  `naskah/V01/<SERI>-V01-E01.md` … `E07.md`. Pengguna menyetujui sekali untuk sepekan; setelah itu kerjakan sampai
  selesai.
- Isi tiap naskah: premis, tersangka, petunjuk yang ditanam, twist; naskah **Part 1/2/3 (65–95 dtk masing-masing)**;
  penanda `[BUANG DI EPISODE]` pada kartu BERSAMBUNG akhir Part 1–2 dan hook ulang awal Part 2–3; judul tiap part
  (TikTok, "<anomali konkret> (Bagian n/3)"), judul episode (YouTube), caption, teks kartu judul 2 baris.
- Formula di `references/naskah_formula.md`: ±123 kata/menit, kalimat median ±5 kata, cold open di tengah anomali →
  bukti + angka/jam → alibi lucu → taruhan + tenggat → tersangka dicoret satu-satu → reveal palsu satu kata di akhir
  Part 1 → twist asli di Part 2–3 → haru + tag komedi (+ benih berikutnya).
- Lucu dari kalimat narasi yang menempel di alur, jadi tetap utuh di Episode. Part 2–3 lanjut dengan **anomali baru**
  setelah hook ulang, bukan rekap; kalimat sesudah hook ulang harus nyambung langsung dengan akhir part sebelumnya.
- Setelah episode selesai, perbarui `STORY_LEDGER.md` (benih, gag, perubahan tokoh, frasa yang sudah dipakai).

### 6. Suara
- ElevenLabs (atau rekaman sendiri): narator + suara terpisah tiap tokoh; `voice_id` di `BIBLE.md`. Narasi mulai di
  detik 0, ±80% durasi.
- `voice.wav` + `words.json` per part (speech-to-text lalu rapikan; tandai pembicara tiap kata). Semua timing
  (cut, gerak mulut, subtitle, SFX, bagian yang dibuang) mengikuti `words.json`.

### 7. Rencana shot
- Cut median ±2,5 dtk (21 cut/menit, rentang 18–27; hanya 3% shot > 6 dtk). Hook terang dengan wajah; jangan buka
  dengan malam gelap atau benda tanpa wajah. CU untuk reaksi, MS dialog, wide set, insert benda bertulisan, UI HP.
- Kamera hampir selalu push-in pelan (0,08–0,11 %/frame); gerak cepat hanya di momen kaget.
- Setiap shot punya **bingkai 16:9** juga (untuk komposisi `-W`), dan bagian `[BUANG DI EPISODE]` berupa shot utuh.
- Setiap anomali punya properti bertulisan yang terbaca tanpa suara.

### 8. Bangun (three.js + Remotion)
Salin `templates/toy-short/` ke folder proyek baru, jalankan `npm install`, dan taruh font condensed bold di
`public/fonts/bahnschrift.ttf` (template memakai Bahnschrift bawaan Windows, `C:\Windows\Fonts\bahnschrift.ttf`).
| File template | Isi |
|---|---|
| `src/toy/toy.ts` | `makeToy(spec)` figur blok + `face(expr, mouth, blink)`, `idle()`, `blinkAt()` |
| `src/toy/set.ts` | `makeKitchen()` — pola set: tekstur Canvas2D, jendela + matahari berbayang, properti bertulisan |
| `src/toy/Look.tsx` | look test 5 dtk: timeline (CUES, TITLE, SPEAK/lip-flap), `pose()`, `camera(cam, f, wide)`, rantai post, `GRADE_TOY`; ukuran kanvas dari `useVideoConfig` (9:16 dan 16:9) |
| `src/toy/overlay.tsx` | subtitle, label pembicara + `SPEAKER_COLOR`, logo, handle, kartu judul; `wide` untuk 16:9 |
| `src/toy/ink.ts`, `lensblur.ts`, `grade.ts` | garis tinta, blur lensa, grade (dari claude-animated-shorts, MIT); nilai tinta toy ada di `Look.tsx` |
| `scripts/stills.mjs` | `COMP=<id> REMOTION_TMP=<disk besar>/remotion-tmp node scripts/stills.mjs out/x_ 10,60 0.5` (`PROPS='{"post":{"inkDebug":1}}'` = mask tinta) |
| `scripts/render_queue.mjs`, `queue/CONTOH.json` | antrean render malam (langkah 11) |
| `scripts/merge_episode.py`, `queue/CONTOH.episode.json` | gabung Part 1–3 jadi Episode 9:16 (langkah 12) |
- **Rapikan pustaka di proyek pertama:** pindahkan spesifikasi tokoh dari `Look.tsx` ke `src/toy/cast.ts` dan set ke
  `src/toy/sets/<kode>.ts`; setiap episode cukup memanggil nama tokoh dan `makeKitchen()`, dst.
- Komposisi per part (`<SERI>-V01-E02-P1`, 1080×1920) dan satu `-W` per episode (1920×1080, tanpa bagian yang dibuang).
- **Karakter:** grup three.js dari `RoundedBoxGeometry`, ±2,4 kepala, tangan mitten, wajah `CanvasTexture` di layer
  NOINK, kedip 4 frame tiap 2–5 dtk, napas/goyang kecil. Yang belum ada (tambah saat dibutuhkan): rambut panjang/
  kuncir/botak, kemeja/seragam/jaket/sarung, celana panjang/rok/sepatu, jilbab/peci/topi/kacamata/kumis, hewan.
- **Set:** ruangan dari box, tekstur Canvas2D, perabot primitif atau Kenney CC0 (diwarnai ulang), dibangun **lebih
  lebar dari bingkai 9:16**.
- **Post:** InkPass `{ color "#2b2420", widthNear 3.6, widthFar 2.6, distNear 1, distFar 10, depthLo .004, depthHi
  .015, angleLo 32, angleHi 48 }` (nilai default proyek asal nyaris tak terlihat pada skala ruangan), karakter ikut
  bergaris → DOF (wide cInf 2, CU 11) → bloom → NEUTRAL → grade palet. Cahaya look test: sun 5.2 hangat lewat jendela
  + hemisphere 2.0 + fill dari arah kamera; langit-langit diberi emissive supaya tidak coklat.
- **Overlay:** subtitle 2–3 kata kapital condensed bold di ±70% tinggi (16:9: dekat bawah, ±0,7×), label pembicara
  berwarna, logo dua warna milik pengguna, handle berpindah, kartu judul hanya Part 1, kartu BERSAMBUNG, UI HP.

### 9. Cek tampilan
1. Still skala 0.5 (`scripts/stills.mjs`); side-by-side `python scripts/sbs_sheet.py out.jpg --ours a.jpg --ref r.jpg`
   dengan frame referensi Anda (langkah 0) atau gambar referensi pengguna.
2. Ukur dengan `scripts/measure.py`: warna dibandingkan dengan **target palet di `BIBLE.md`**, cut dan gerak kamera
   dengan `motion_grade.md`. Perbaiki sampai masuk rentang.
3. Perbaikan besar: satu agen per topik, setiap agen punya salinan proyek dan file sendiri, lalu merge per file.
   Pengguna boleh ikut menilai.

### 10. SFX dan musik
- Mix **−14 LUFS**, narasi dominan; backsound ±21 dB di bawah suara saat bicara, +4 dB di jeda, ada ±80% durasi,
  ±117 BPM, marimba/glockenspiel/xylophone/pizzicato, tanpa EDM. SFX diegetik pelan; tanpa whoosh/riser editing.
- Buat mix per part dan mix `-W` (tanpa bagian yang dibuang) dari stem yang sama.

### 11. Render: antrean malam otomatis
- **Siang:** setelah episode besok lolos langkah 9–10, tulis `queue/<YYYY-MM-DD>.json` (tanggal malam render dimulai)
  berisi 5 job: 3 part 9:16 (`qa: true`) → job `episode` (gabung, langkah 12) → `-W` episode itu. Sabtu malam
  tambahkan job `concat` Volume (7 file `-W` berurutan). Contoh: `templates/toy-short/queue/CONTOH.json`.
- **23.00 (otomatis):** `node scripts/render_queue.mjs` → render → mux audio → QA per job, log di
  `out/queue/<tanggal>.log` + `.status.json`, PC dijaga tetap bangun. Job gagal dicatat, antrean lanjut. Part 80 dtk:
  ±5,8 jam, selesai ±04.47 (95 dtk: ±06.00) pada PC uji (9:16 ±1,5 dtk/frame, 16:9 ±1,3 dtk/frame); ukur ulang di PC
  Anda.
- **Pagi:** baca log; jalankan ulang file antrean yang sama untuk mengulang hanya yang gagal (yang sudah jadi dilewati).
- **Pasang Task Scheduler sekali**, dengan persetujuan pengguna:
  ```powershell
  $a = New-ScheduledTaskAction -Execute "node" -Argument "scripts\render_queue.mjs" -WorkingDirectory "<folder proyek>"
  $t = New-ScheduledTaskTrigger -Daily -At 23:00
  $s = New-ScheduledTaskSettingsSet -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 10) -StartWhenAvailable
  Register-ScheduledTask -TaskName "Render Malam <proyek>" -Action $a -Trigger $t -Settings $s
  ```
  Cek bersama pengguna: Sleep "Never" saat tercolok, Active hours Windows Update mencakup 23.00–06.00, sisa disk
  folder temp Remotion (±1 GB per render).
- Render manual (tanpa antrean): `npx remotion render src/index.ts <Comp> out/x.mp4 --codec h264 --crf 18
  --browser-executable "C:/Program Files/Google/Chrome/Application/chrome.exe" --gl angle --timeout 180000
  --concurrency 2` (tanpa `--timeout`/`--concurrency 2` gagal timeout 30 dtk). Set `TEMP`/`TMP`/`REMOTION_TMP` ke
  folder di disk besar.

### 12. Gabung dan serahkan
- **Episode 9:16:** `python scripts/merge_episode.py out/V01/<SERI>-V01-E02.episode.json` (atau job `episode` di
  antrean). Spesifikasinya ditulis siang hari dari `words.json`/daftar shot: per part, rentang detik yang dibuang
  (4 bagian `[BUANG DI EPISODE]`, `null` = sampai akhir part), sebaiknya tepat di batas shot. Skrip menolak rentang
  di luar durasi atau tumpang tindih, membulatkan ke frame, memberi fade audio 40 ms di tiap sambungan, dan
  memeriksa durasi hasil. Contoh: `templates/toy-short/queue/CONTOH.episode.json`. Uji cepat: `--selftest`.
- **Volume:** job `concat` Sabtu malam → `<SERI>-V01.mp4`; Minggu pagi cek, buat daftar bab YouTube dari durasi
  tiap `-W`.
- Serahkan ke pengguna: file per part/episode/volume + judul, caption, bab, dan saran jam tayang (Part 18.00/19.00/
  20.00 TikTok, Episode 21.00, Volume Minggu 12.00 atau 21.30).

## Status (8 Des 2026)
- **Lolos:** look test 5 dtk (luma .54, kontras .18, sat .35, p5 .19, push-in .107 %/f), versi 16:9 (`LookTestWide`),
  antrean render (render + mux + QA + job gagal + concat + ulang-jalan), penggabung episode (3 part 5 dtk, buang
  4 dtk → 11,00 dtk, urutan audio tiap part dicek tepat di sambungan).
- **Belum dibuat:** `cast.ts`/`sets/` sebagai pustaka; render opsi gaya (langkah 2) dan palet (langkah 3) sebagai alat
  siap pakai.
- **Belum diuji:** malam, banyak tokoh, gerak jalan, layar HP, kartu BERSAMBUNG, audio, Task Scheduler sungguhan,
  render semalam penuh. Gap visual vs referensi: tokoh referensi lebih "dipahat", wajah punya kelopak mata, set lebih
  detail.

## Jebakan
- Path dengan spasi: perintah shell tanpa kutip membuat folder nyasar. Selalu kutip.
- ID komposisi Remotion hanya huruf, angka, dan `-` (garis bawah ditolak). Pakai tanda hubung di semua nama.
- Di Windows `npx.cmd` tidak bisa di-spawn tanpa shell; antrean memanggil `node node_modules/@remotion/cli/remotion-cli.js`.
- Ukuran cut: detektor histogram biasa melewatkan cut di ruangan yang sama; `measure.py` memakai lonjakan perbedaan
  satu frame dibanding 6 frame di kiri-kanannya. Optical flow ikut menangkap gerak karakter: pan < 1 px/f belum
  tentu gerak kamera.
- Setiap render Remotion menyalin `public/` ke folder temp dan tidak menghapusnya; arahkan temp ke disk besar dan
  tanya pengguna sebelum menghapus bundle lama.
