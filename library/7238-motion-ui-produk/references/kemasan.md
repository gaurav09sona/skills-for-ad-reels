# Paket unggah (Tahap 5)

Semua ditulis ke `info YouTube.md` di folder video; `youtube.json` dibuat skill `unggah-youtube`. Isi yang perlu disalin juga ditulis di laporan.

## 1. Judul (tulis 3, terkuat dipakai)
- 4–8 kata; produk/fitur: manfaat konkret ("Rencana Makan Seminggu dalam 10 Detik"); explainer: pertanyaan/hasil; showreel: nama + satu kata rasa.
- Tanpa huruf kapital semua, tanpa umpan klik palsu.

## 2. Deskripsi (pendek)
1. Satu kalimat inti.
2. Satu pertanyaan ke penonton.
3. Satu baris ajakan follow (nama akun bila ada) atau tautan produk saya.
4. `Sumber:` maks. 2 baris bila ada angka bersumber.
5. 2–3 hashtag spesifik (+ `#shorts` untuk 9:16).
**Jangan ditulis**: alat atau cara video dibuat (HTML, kode, AI, Claude, prompt-motion, ElevenLabs). `synthetic: false` (grafis, bukan konten realistis); tetap `false` bila berisi rekaman saya.

## 3. Thumbnail (wajib, tanpa bertanya)
- Bingkai bersih: `jalankan.py thumbnail _kerja/film.html "<folder video>/_kerja/thumbnail/bingkai/bingkai-1.png"` (bawaan 35 % durasi; atur `KONFIG.thumbnail.t` ke shot tanda tangan). Buat 2–3 bingkai dari momen terkuat.
- `<py> <repo>/_thumbnail/otomatis.py "<folder video>" --teks "<2–5 kata, satu *kata*, beda dari judul>" --judul "<judul terpilih>" --gaya motion-ui-produk --subjek-desk "<subjek, bahasa Inggris>" --latar-desk "<latar, bahasa Inggris>"` → `thumbnail.png` (16:9) + `thumbnail_short.png` (9:16) + `prompt-thumbnail.md`.
- Lihat keduanya di ±160 px. Laporan menyertakan judul terpilih + 2 cadangan dan prompt A dari `prompt-thumbnail.md`.

## 4. Lainnya
- Komentar sematan: pertanyaan + ajakan follow.
- Tag 10–15.
- Kategori ikut topik (`references/topik/<kategori>.md`); umumnya `28` (Sains & Teknologi) untuk produk/teknologi, `27` (Pendidikan) untuk explainer, `24` (Hiburan) untuk showreel/kutipan.

## 5. Unggah
Semua berkas akhir di folder **`D:\automation\Skill-Video-Editing-Rizky\Hasil Video\motion-ui-produk\<tanggal> <Judul>\`** (cloud: `Hasil Video/motion-ui-produk/<tanggal> <Judul>/` di akar repo; `Hasil Video/` tidak di-commit): `<Judul>.mp4` + `thumbnail.png` + `thumbnail_short.png` + `youtube.json` + `info YouTube.md` + `<Judul>.html` (salinan `film.html`; bila klip tertanam membuat HTML > 40 MB, simpan HTML tanpa klip dan sebutkan di laporan). Channel = pilihan di dialog persetujuan Tahap 2. `_kerja\` dibuang setelah terunggah (kecuali mau revisi). Unggah hanya bila dipilih, lewat skill `unggah-youtube` (skill itu menyalin berkas ke foldernya sendiri di `Video AI\Hasil Video`).
**Kiriman file ke saya**: MP4 final + file HTML (+ MP4 hijau bila diminta). Laporan satu pesan: link/jadwal tayang, judul + 2 cadangan, deskripsi, komentar sematan, angka cek (durasi, LUFS, BERES).
