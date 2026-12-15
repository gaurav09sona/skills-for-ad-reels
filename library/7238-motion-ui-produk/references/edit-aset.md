# Mode edit aset saya

> **Video mentah sebagai isi utama** (talking head, vlog, rekaman layar/HP, kumpulan klip, durasi berapa pun)? Pakai jalur edit (`references/edit/PANDUAN.md`, dulu skill `motion-edit-video`): render dari bingkai di disk, suara asli, tidak dibatasi ukuran HTML. Bagian 1 di bawah dipakai untuk klip **pendek** yang menjadi bahan adegan di dalam film motion design; bagian 2 (gambar) dan 3 (privasi) berlaku untuk keduanya.

Dua jenis aset: **video mentah** (talking head, vlog, rekaman HP/layar) dan **gambar** (logo, foto produk, tangkapan layar, desain). Keduanya bisa digabung dengan elemen motion dari nol.

## 1. Video mentah
1. Taruh video di `_kerja\klip\`. Jalankan:
   ```
   jalankan.py potong _kerja/klip/mentah.mp4 _kerja/audio/klip [--jeda 0.4] [--sisa 0.12] [--buang 12.3-15.8,40-42.5] [--urut 3,0,1,2]
   ```
   Whisper lokal (model `small`) mentranskrip per kata, lalu: jeda > `--jeda` dipotong (disisakan `--sisa`), kata ragu (`eh, ehm, em, hmm, anu, …`) dibuang, rentang `--buang` (detik video mentah: salah ucap, take yang diulang — ambil take terakhir yang utuh) dibuang. Hasil: `potong.mp4`, `narasi.mp3`, `kata.json`, `naskah.txt` (satu baris per segmen), `segmen.json` (titik potong di video hasil) + daftar segmen bernomor di layar.
2. **Hook di depan**: baca daftar segmen; bila kalimat terkuat (klaim, angka, pertanyaan, konflik) ada di tengah, jalankan ulang dengan `--urut <segmen terkuat>,0,1,…`. Basa-basi pembuka ("halo guys, jadi hari ini…") dibuang kecuali saya mau.
3. Tempo target Shorts 2,5–3,5 kata/dtk; `--jeda 0.25` untuk tempo cepat, `0.6–0.8` untuk santai.
4. Rakit:
   ```
   jalankan.py rakit _kerja/konfig.js _kerja/film.html --klip utama=_kerja/audio/klip/potong.mp4 --naskah _kerja/audio/klip/naskah.txt --narasi _kerja/audio/klip/narasi.mp3 --kata _kerja/audio/klip/kata.json --potong _kerja/audio/klip/segmen.json --rapatkan 0 --mulai 0
   ```
   KONFIG: satu adegan dengan `klip { sumber: 'utama', lebar: 1, tinggi: 1, ikutNarasi: true, fokus: [fx, fy] }` (zoom otomatis berganti 1 ↔ 1,12 di tiap titik potong supaya jump cut terasa disengaja), `caption: 'kata'` (talking head) atau `'baris'`, `kameraBawaan: 'tidak'`.
5. **Grafis menempel pada kata**: waktu grafis = kata pemicunya (`dari: 'L04.w3'`, kurangi 0,05 dtk bila perlu). Satu grafis baru paling banyak tiap 1,5–2 dtk; grafis menegaskan kata yang diucapkan, tidak menambah informasi baru. Pilihan: judul hook di 1,5 dtk pertama (`teks` atas, `dari: 0`), `pil` label, `angka` (hanya angka yang diucapkan), `daftar` (butir dicentang saat diucapkan), `ikon`, kartu layar penuh untuk momen besar (adegan sisipan `masuk: 'banjir'` lalu kembali ke klip), B-roll (klip kedua `--klip b=…` di adegan sisipan atau kartu PiP).
6. **Jaga wajah**: grafis dan caption tidak menutupi mata/mulut; lihat `kontak` dan geser `y`/`caption.y`. 9:16 dari video landscape: `klip.fokus` ke wajah.
7. Penutup: kalimat penutup asli + kartu akhir (adegan sesudah narasi) bila diminta; jangan menambah kalimat yang tidak saya ucapkan.
8. Audio: suara asli sudah di `narasi.mp3`; musik Epidemic/saya `--musik` dengan `redamMusik` (.3) supaya turun saat bicara; bunyi otomatis grafis tetap pelan.

## 2. Gambar: logo, foto, tangkapan layar, desain
- Tanam: `rakit --gambar logo=_kerja/aset/logo.png --gambar produk=_kerja/aset/foto.jpg …` (gambar > 2400 px diperkecil otomatis; PNG transparan tetap transparan; SVG boleh).
- **Logo selalu berkas asli** (`logo`), tidak digambar ulang, tidak di dalam kotak; ukuran cukup besar di kartu akhir.
- **Foto**: `foto` dengan Ken Burns (`geser`), topeng, polaroid, label/coretan di atasnya (`isi`).
- **Tangkapan layar aplikasi/situs**: jangan ditempel mentah sebagai satu gambar. Bangun ulang bagian yang perlu bergerak dengan elemen UI mesin (kartu, teks, tombol, angka, chat) memakai teks/warna/huruf persis dari tangkapan itu; tangkapan asli boleh jadi latar redup atau isi `peramban`/`hp` (`foto` di dalamnya) untuk konteks.
- **Desain Figma/gambar desain**: dipakai persis (tata letak, warna, teks); mesin hanya menambah gerak.
- **Warna merek**: petakan ke `KONFIG.warna` (latar, teks, aksen, kartu); huruf merek → pilih yang paling dekat dari 5 huruf tertanam (laporkan bila huruf asli tidak tersedia).

## 3. Privasi dan kejujuran
- Chat, email, nama, nomor, wajah orang lain di aset saya: buat tabel semua teks yang akan tampil di layar beserta asalnya di pesan Tahap 2; samarkan yang pribadi kecuali saya bilang boleh.
- Kutipan, ulasan, angka, dan tagline dari aset saya ditampilkan **verbatim** (boleh dipotong, tidak diparafrasa).
- Sampai saya menyetujui, pratinjau boleh diberi stempel `KONFIG.draf: true`.
- Tidak menambah fitur, angka, atau hasil yang tidak ada di aset/sumber.
