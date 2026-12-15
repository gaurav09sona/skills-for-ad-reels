# Jalur edit video mentah (`motion-ui-produk/edit/`)

> Bagian dari skill `motion-ui-produk` (mode "Edit video mentah"); dulu skill sendiri `motion-edit-video` / `video-edit-motion`, digabung 3 Des 2026 karena tujuannya sama (video bergaya prompt-motion.com, potong dari transkrip, caption kinetik, grafis di kata). Jalur ini mempertahankan mesin lamanya utuh: render dari bingkai di disk, suara asli, tidak dibatasi ukuran HTML. Di bawah, `<skill>` = folder skill `motion-ui-produk`.

Jalur ini menyunting **video mentah pengguna** dengan teknik dari prompt-motion.com: satu ide per layar, gerak berpegas yang dihitung dari waktu, potongan dan bunyi yang jatuh tepat di kejadian, dan pemeriksaan bingkai sebelum render penuh. Mesinnya kanvas HTML (`assets/edit/mesin-edit.js`): footage diekstrak jadi JPEG per bingkai, lalu setiap bingkai digambar sebagai fungsi murni waktu `render(t)` dan dialirkan ke ffmpeg. Karena deterministik, gambar diam, pratinjau, dan final selalu sama.

Folder:
- Video mentah: `D:\automation\Prompt Motion\Video Mentah\` tempat pengguna menaruh video (boleh juga path lain).
- Proyek: `D:\automation\Skill-Video-Editing-Rizky\Hasil Video\motion-ui-produk\<tanggal> <nama>\` satu folder per video (dibuat `mulai.py`, sejak 3 Des 2026; dulu `Prompt Motion\Proyek\EDIT-<nama>\`). Hasil akhir di `final\<judul>.mp4` di dalamnya. `Hasil Video/` tidak di-commit.
- Rujukan gaya: `D:\automation\Prompt Motion\prompt-motion-ringkasan.md`.
- Skrip: `<skill>/scripts/edit/` (jalankan dengan `python`, path absolut). Butuh ffmpeg, Playwright + Chrome/Edge, faster-whisper (model `small` sudah ada di cache), numpy.

Baca sebelum menyusun edit: `references/edit/gaya-edit.md` (gaya, aturan penyuntingan, larangan) dan `references/edit/data-edit.md` (format `edit.json`, semua jenis grafis).

## Alur (dua klik)

### 1. Terima dan pahami video
1. Cari video: path yang diberikan pengguna, atau file terbaru di `Prompt Motion\Video Mentah\`. Banyak file = satu video utama (a) + B-roll (b, c, …), atau beberapa bagian yang disambung.
2. Jalankan:
   ```
   python <skill>/scripts/edit/mulai.py "<video1>" ["<video2>" ...] --nama "<judul-singkat>" [--bahasa id]
   ```
   Bahasa bawaan `id`; ganti kalau videonya bahasa lain. Transkrip ±1 menit per 2–3 menit video.
3. Baca `transkrip.txt` (cap waktu per kalimat, jeda panjang, kata ragu bertanda `(?)`) dan **lihat** `kontak_<id>.jpg` (letak wajah, isi gambar, orientasi).
4. Susun rencana di kepala: hook terkuat, bagian yang dibuang (ulang take, salah ucap, basa-basi), momen untuk grafis, perkiraan durasi hasil.

### 2. Klik 1: setup (satu dialog, ≤ 4 pertanyaan)
Sebelum dialog, tulis ringkas di chat: isi video (1–2 kalimat), durasi mentah → perkiraan hasil, hook yang dipilih, yang akan dibuang. Lalu `AskUserQuestion` sekaligus:
1. **Format**: 9:16 Shorts/Reels (bawaan untuk talking head), 16:9 YouTube, 1:1, atau ikut rasio asli.
2. **Gaya**: `punchy`, `minimal`, `keynote`, `poster`, `montase`; rekomendasi (berdasarkan isi) di urutan pertama dengan alasan singkat.
3. **Musik**: file sendiri (taruh di `<proyek>\musik\`), cari di Epidemic Sound (konektor; tunjukkan pilihan dan tanya sebelum mengunduh), atau tanpa musik.
4. **Akhir**: simpan saja, atau unggah ke YouTube lewat skill `unggah-youtube`.
Kalau pengguna sudah menjawab sebagian di pesannya, jangan tanyakan lagi. Warna/nama akun/logo merek pakai yang diberikan; kalau tidak ada, pakai palet gaya dan kosongkan nama akun.

### 3. Susun dan uji
1. Tulis `edit.json` (lihat `references/edit/data-edit.md`). Mulai dari `potong`, cek dengan `python potong.py PROYEK --rencana`, perbaiki sampai potongan pas, lalu `python potong.py PROYEK`.
2. Ambil waktu kata di video hasil: `python waktu.py PROYEK` dan `python waktu.py PROYEK "frasa"`. Pasang `judul`, grafis, `tekan`, `transisi` tepat di kata pemicunya (aturan di `gaya-edit.md` §2).
3. Musik: `python ketukan.py musik/<lagu> --keluar musik/ketukan.json` → isi `drop_lagu` dari `drop`, `drop_di` = momen terbesar di video.
4. Gambar diam di 6–10 momen penting:
   ```
   python <skill>/scripts/edit/render.py PROYEK --still 0.5,2.4,5.1,...
   ```
   Lihat `still/kontak.jpg` sendiri dan perbaiki dulu semua masalah (teks terpotong, tumpang tindih, menutupi wajah, grafis terlalu cepat/lambat). Ulangi sampai bersih.
5. Pratinjau: `python render.py PROYEK --pratinjau` (540p 15 fps bersuara, ±1 dtk render per 1 dtk video).

### 4. Klik 2: setujui
Kirim `still/kontak.jpg` dan `pratinjau.mp4` (SendUserFile), lalu ringkas: durasi hasil, apa yang dibuang, daftar grafis, musik. Tanya satu hal: **Setujui** atau **Revisi**. Revisi = ubah `edit.json` (jalankan ulang `potong.py` hanya kalau `potong`, `format`, `footage.fokus_*`, atau B-roll berubah), lalu ulangi langkah 3.4–3.5.

### 5. Final dan serah terima
1. `python render.py PROYEK` → `final/<judul>.mp4` (1080p, `blur` dari edit.json; ±5 dtk render per 1 dtk video dengan blur 2). Video > 1 menit: jalankan di latar belakang.
2. `python cek.py PROYEK` harus `BERES`. Kalau ada masalah, perbaiki dan render ulang; lihat `cek/kontak.jpg`.
3. Thumbnail: `render.py PROYEK --still <detik terbaik>` → salin gambarnya jadi `final/thumbnail.jpg` (pilih bingkai dengan judul/wajah jelas).
4. Kirim MP4 final (SendUserFile) dengan ringkasan singkat.
5. Kalau pengguna memilih unggah: lanjutkan dengan skill `unggah-youtube` (kategori folder `Edit Motion`), tanpa bertanya lagi.
6. Folder `bingkai\` besar (±1 MB per bingkai 9:16); tawarkan menghapusnya sesudah final diterima (bisa dibuat ulang dengan `potong.py`).

## Catatan teknis
- Waktu `potong` = detik video mentah; waktu grafis/kamera/transisi = detik video hasil. Jangan tertukar.
- Setiap perubahan `potong` menggeser waktu kata: jalankan `waktu.py` lagi dan sesuaikan grafis.
- Mesin tidak memakai timer, transisi CSS, atau `Math.random`; kalau menambah fitur ke `mesin-edit.js`, pertahankan aturan itu (nilai dari pegas bentuk tertutup, `kf`, `hash`).
- Huruf yang tersedia (OFL, di `assets/edit/fonts/`): Inter 700/800/900 miring, BigShoulders, Bricolage Grotesque, Outfit, Instrument Serif miring, Geist Mono. Emoji tidak tampil di kanvas.
- Galat "Chrome/Edge tidak ditemukan": pasang Chrome atau jalankan `python -m playwright install chromium`.
- Teruji 12 Nov 2026 pada video uji 33,7 dtk landscape → 9:16: potong otomatis jadi 17,2 dtk, 10 grafis + 2 transisi + musik, final 18,4 dtk dirender 93 dtk, `cek.py` BERES.
