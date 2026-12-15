# Contoh teruji

| Berkas | Isi | Hasil uji (PC, 2 Des 2026) |
|---|---|---|
| `showreel.konfig.js` | showreel 16:9, 16 dtk, 120 BPM (32 ketukan): teks kinetik → banjir dari titik → composer AI diketik + kursor → dasbor angka/grafik miring ke 3D → zoom menembus (drop) → satu bentuk 4 keadaan → diagram → judul akhir. Peta ketukan di komentar berkas | cek BERES tanpa saran, diam 3 %, −14,1 LUFS, 15 bunyi otomatis; ekspor `--blur 3` 53 dtk → 7,7 MB. MP4 + HTML: `D:\automation\Skill-Video-Editing-Rizky\Hasil Video\motion-ui-produk\_contoh\` |
| `katalog-elemen.konfig.js` | rujukan cara menulis hampir semua elemen + perpindahan (8 adegan, 31 elemen, 23 dtk). Bukan contoh gaya | tergambar semua; ekspor `--blur 1` 70 dtk → 11,4 MB |
| `edit-video.konfig.js` | mode edit: video mentah → `potong` → klip 9:16 + caption kata + judul berlatar + pil di kata pemicu | video uji berjeda 16,7 dtk → 8,75 dtk (5 segmen); cek BERES |

Rakit contoh: `jalankan.py rakit assets/contoh/showreel.konfig.js <folder>/film.html`, lalu `cek`, `kontak --ketukan`, `ekspor --blur 3`.
