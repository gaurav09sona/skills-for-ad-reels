# Gaya edit dan aturan penyuntingan

Diturunkan dari 233 prompt di prompt-motion.com (ringkasan lengkap: `D:\automation\Prompt Motion\prompt-motion-ringkasan.md`). Intinya: **satu ide per shot, setiap gerak punya alasan, setiap bunyi jatuh di kejadian, tidak ada yang terlihat seperti template.**

## 1. Lima gaya

| gaya | cocok untuk | ciri |
|---|---|---|
| `punchy` | talking head edukasi/opini, tips, Reels/Shorts/TikTok | caption 1–3 kata kapital tebal bertepi hitam, kata aktif kuning, zoom ganti tiap potongan, dorongan zoom di kata tekan, judul dengan kotak aksen, bunyi di setiap kejadian, vinyet |
| `minimal` | brand, founder, cerita personal, produk premium | caption satu baris kalimat, aksen serif miring, dorongan kamera pelan per potongan (tanpa lompatan zoom), bunyi lebih sedikit dan pelan. Gaya "high-end minimal" @twoclipping |
| `keynote` | demo produk/aplikasi, presentasi, rekaman layar + wajah | footage di kartu bersudut bulat di atas latar terang, caption di bawah kartu, judul berpanel, aksen biru. Rasa peluncuran Apple |
| `poster` | hype, pengumuman, kutipan keras, musik | huruf kondensasi raksasa (BigShoulders), magenta + hijau asam, geser warna (misregistration) saat kata aksen masuk, caption 1–2 kata. Gaya bumper @techhalla |
| `montase` | kumpulan klip, vlog, recap acara, edit lagu | caption karaoke di pil, zoom tiga level, potongan di ketukan musik |

Pilih satu gaya per video dan jangan dicampur. Warna merek pengguna menimpa palet (`warna`).

## 2. Aturan penyuntingan (urutan prioritas)

1. **Hook di 1,5 detik pertama.** Buka dengan kalimat terkuat: klaim, angka, pertanyaan, konflik. Kalau kalimat terkuat ada di tengah, pindahkan segmennya ke depan (`potong.segmen` boleh tidak urut). Pasang `judul` yang menegaskan hook sejak bingkai 0.
2. **Buang semua yang mati**: jeda, "eh/ehm", salah ucap, kalimat yang diulang (ambil take terakhir yang utuh), basa-basi pembuka ("halo guys, jadi hari ini…") kecuali pengguna mau. Target tempo: 2,5–3,5 kata per detik untuk Shorts.
3. **Satu ide per layar.** Grafis menegaskan kata yang sedang diucapkan, bukan menambah informasi baru. Paling banyak satu grafis baru tiap ±1,5–2 detik; beri ruang bernapas sesudah kartu besar.
4. **Grafis menempel pada kata.** `t` grafis = waktu kata pemicunya (`waktu.py PROYEK "frasa"`), dikurangi 0,05–0,1 dtk supaya muncul tepat saat terdengar.
5. **Tidak ada angka atau klaim karangan.** `angka`, `daftar`, dan teks hanya memakai apa yang diucapkan di video atau diberikan pengguna.
6. **Transisi bermotivasi.** Jump cut + ganti zoom sudah cukup untuk kebanyakan potongan. `whip`/`zoom`/`kilat` hanya di pergantian bagian (mis. "Aturan kedua"), maksimal satu tiap ±4 dtk. `kartu` flood untuk momen besar (judul bagian, angka kunci), 1–3 kali per menit.
7. **Bunyi jatuh di kejadian, musik di bawah suara.** Musik turun ~10 dB saat bicara. Kalau ada lagu, taruh drop-nya (`drop_lagu`/`drop_di`) di momen terbesar (kartu pertama atau pengungkapan).
8. **Penutup bersih.** Ajakan singkat (follow/part 2/link) di `penutup` + `tambah` 1–1,5 dtk; jangan menambah kalimat yang tidak diucapkan pengguna kecuali diminta.
9. **Jaga wajah.** Caption dan grafis tidak menutupi mata/mulut. Lihat `kontak_<id>.jpg` dan gambar diam; geser `caption.posisi` atau `y` grafis.

## 3. Daftar larangan (dari prompt-prompt terbaik)

Crossfade di mana-mana, easing memantul berlebihan (pegas cukup overshoot kecil; hanya stiker yang boleh meletup), ledakan partikel, cincin kejut, lens flare, guncangan kamera, glow neon, gradien di elemen UI, glassmorphism di semua tempat, teks kecil di pojok yang khas buatan AI, simbol AI klise (otak, robot, kilau), lebih dari satu gaya caption, emoji di dalam teks kanvas (huruf tidak memuatnya), angka/hasil karangan, dan apa pun yang terlihat seperti template.

## 4. Pemeriksaan sebelum menunjukkan ke pengguna

- Gambar diam di setiap momen penting (hook, tiap kartu/grafis besar, transisi, penutup) lewat `render.py --still`, lalu **lihat `still/kontak.jpg` sendiri**: teks terpotong, tumpang tindih, caption menutupi wajah, kontras rendah, grafis muncul sebelum katanya.
- Pratinjau 540p (`--pratinjau`) untuk tempo dan sinkron.
- Sesudah final: `cek.py` harus `BERES` (durasi, loudness -14 LUFS, true peak, tidak ada lonjakan satu-bingkai di luar potongan/transisi). Lihat `cek/kontak.jpg` dari MP4 yang sudah didekode.
- Tanya diri sendiri: apakah setiap bingkai penting layak jadi gambar iklan? Apakah ada detik mati? Apakah ada yang terlihat seperti template?
