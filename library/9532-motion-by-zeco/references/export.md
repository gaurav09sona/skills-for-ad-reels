# Produksi MOV transparan

Jalankan dari direktori skill atau panggil skrip dengan path absolut dari proyek. Gunakan folder keluaran baru yang dapat ditulis di proyek. Contoh memakai `work` sebagai folder kerja. Skrip membutuhkan Python 3 dengan Pillow, FFmpeg dengan encoder prores_ks dan decoder ProRes, serta FFprobe. Pencarian executable mengikuti PATH atau folder lokal Remotion Windows x64 dari proyek. Gunakan `--bin "folder"` untuk memilih instalasi. Blender diperlukan untuk contoh 3D.

## Tiga contoh yang dapat diubah

Gunakan skrip sesuai kebutuhan. Salin skrip ke proyek sebelum membuat varian yang mengubah kode. Untuk brief lain, buat sumber baru dan terus gunakan eksportir yang sama.

### Penghargaan 3D

Gunakan Blender dalam proses baru. Skrip menginisialisasi scene kosong. Opsi preview merender empat pose untuk inspeksi. Opsi save menyimpan scene berkamera dan keyframe. Untuk memindahkan scene, perbarui lokasi output frame di Blender.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/award.py -- work/poses --size 480 --preview
blender -b --factory-startup --python-exit-code 1 --python scripts/award.py -- work/award --size 1080 --fps 30 --seconds 3 --samples 6 --save
```

### Cincin teknologi dan ornamen acara

Scanner berputar mulus. Bloom muncul, mekar lalu mundur. Ubah tiga warna hex dengan `--palette`. Urutan warna scanner adalah cahaya, garis biru dan sorot. Urutan bloom adalah kelopak, daun dan logam. Atur `--aa 3` untuk detail tipis bila diperlukan.

```sh
python scripts/overlay.py scanner work/scanner --seconds 3 --fps 30 --size 1080 --palette 34E8FF 2766FF E6FFFF
python scripts/overlay.py bloom work/bloom --seconds 3 --fps 30 --size 1080 --palette EF5076 127566 E8A231
```

### Ekspor tanpa suara

Sediakan satu folder berisi hanya PNG RGBA dengan nama berurutan seperti `000001.png` atau `logo_0000.png`. Tentukan jumlah dan fps dari timeline. Pakai nama keluaran baru. Untuk dua contoh lain ganti kata award di setiap argumen dengan scanner atau bloom. Pertahankan `--clear-ends` untuk animasi masuk dan keluar yang harus berawal dan berakhir sepenuhnya transparan. Hilangkan opsi ini untuk scanner dan loop lain yang selalu tampak. Gunakan opsi preview untuk klip pendek.

```sh
python scripts/export_alpha.py work/award work/award.mov --fps 30 --frames 90 --preview --clear-ends
```

- Secara default ekspor master dan semua pratinjau tanpa trek audio. Gunakan -an untuk video dan periksa dengan ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 nama_file. Hasil harus kosong dengan kode keluar 0. Jangan buat WAV atau lampirkan audio. Hanya bila pengguna secara eksplisit meminta SFX, gunakan scripts/cues.py dan NumPy sebagai opsi terpisah.
- Gambar `.proof.png` menunjukkan lima waktu dari hasil decode pada dua latar. GIF `.preview.gif` memakai latar gelap dan kecepatan gambar lebih rendah hanya untuk pratinjau. Untuk keputusan timing lihat MOV pada fps aslinya.
- Laporan `.alpha.json` mencatat metadata, frame kosong, frame dengan lubang transparan, alpha lembut dan selisih maksimum alpha dibanding PNG pada skala 8 bit. Periksa jumlah frame kosong terhadap desain. Periksa apakah perubahan warna atau fringe terlihat pada bagian yang bergerak, termasuk pada frame yang tidak muncul dalam lembar bukti.
- Ekspor diblokir bila data tidak utuh, semua frame datar tanpa kombinasi piksel transparan dan visual, atau alpha berbeda lebih dari 3/255. Pemeriksaan tepi menghitung alpha di atas 8/255. Bila menyentuh tepi, periksa ulang framing dan blur. Untuk sapuan atau elemen yang sengaja melampaui bingkai, tinjau cakupan lalu gunakan `--allow-edges`.
- Untuk putaran mulus, periksa sambungan akhir ke awal dengan kecepatan normal dan perlahan. Untuk aset berlubang periksa alpha di titik penempatan konten. Jangan mengklaim transparansi hanya dari nama codec.
