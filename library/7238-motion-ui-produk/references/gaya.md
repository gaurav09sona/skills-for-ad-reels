# Gaya: palet, huruf, gerak, kamera, perpindahan, larangan

Diturunkan dari bedah 242 prompt prompt-motion.com (`Video Refrensi\prompt-motion\bedah\`). Prompt kaya di galeri hanya ±20; sisanya satu kalimat "buat showreel, go all out" yang tetap bagus karena modelnya punya selera. Jadi **selera ditulis di sini dan di mesin**, bukan di brief pengguna.

## 1. Tujuh resep (`KONFIG.gaya`)
| gaya | latar · teks · aksen | huruf (tampil / UI / ekor) | cocok untuk |
|---|---|---|---|
| `terang` (bawaan) | putih hangat #f5f5f2 · hitam #0e0e10 · biru #2f6bff | Inter 650 / Inter / Instrument Serif miring | peluncuran produk, aplikasi, AI, SaaS, tips |
| `gelap` | hampir hitam #0b0b0d + grid titik · putih · oranye #ff5a1f | Inter / Inter / Serif; label Geist Mono | showreel, teknologi, AI, developer, "reel studio" |
| `poster` | krem #ece6da · hitam · merah #e8342a | Big Shoulders (kondensasi) / Inter | hype, pengumuman, kutipan keras, musik, potong di ketukan |
| `editorial` | krem #f3efe7 + butir kertas · hitam · bata #c2410c | Instrument Serif / Inter | cerita, esai, sejarah, buku, merek tenang |
| `navy` | navy #0c0f1a · putih kebiruan · emas #e8b84b (hijau/merah hanya bermakna) | Inter 600 / Inter / Geist Mono angka | keuangan, dasbor, B2B, premium |
| `asam` | hitam · putih · hijau asam #b8ff00 + magenta #ff2bd6 | Bricolage / Inter | bumper identitas, anak muda, gim, energi tinggi |
| `studio` | lantai studio #f9fbfb → #eef0f4 · hitam · ungu #5b5bf0 | Inter / Inter | UI/halaman melayang, mockup, fly-through |
- **Warna merek pengguna** dipetakan ke peran: latar, teks, aksen (satu warna penunjuk mata), aksen2 (jarang), kartu, garis. Jangan menambah warna di luar peran.
- **Aksen = penunjuk mata** untuk 1–3 fungsi saja (tombol utama, stabilo, halo kursor, banjir drop, satu kata). Aksen menutupi paling banyak ±1/10 bingkai kecuali saat banjir.
- Latar terang hangat atau hampir hitam, bukan putih/hitam murni. Mode gelap diturunkan dari palet yang sama.

## 2. Tipografi
- Tiga peran: **tampil** (judul 1–4 kata), **UI** (komponen, label), **mono** (angka, kode, label kecil ≤ 18 karakter). Satu huruf UI saja; jangan lebih dari tiga keluarga.
- Pola judul paling khas: **pernyataan tegak + ekor serif miring** → `Kerja lebih _cepat_`.
- Tracking tampil rapat (−0,035 em bawaan; poster −0,01), mono +0,02. Teks layar tanpa titik di akhir; huruf kecil semua bila merek begitu.
- Ukuran menurut jumlah kata (sisi pendek 1080): 1–2 kata 160–240 px · 3–4 kata 110–150 · 5–6 kata 84–100 · kalimat 48–64 · label 24–30 · minimum 24 (cek menyarankan bila lebih kecil).
- Satu baris ≤ 3–4 kata untuk judul. Waktu baca ≥ jumlah kata/3 + 0,5 dtk.

## 3. Angka gerak (dari prompt terbaik)
| Hal | Angka |
|---|---|
| Masuk | ease-out eksponensial τ ≈ 0,16–0,26 dtk (bawaan 0,2): sudah bergerak saat muncul, tidak pernah mulai dari diam |
| Pegas | `sedang` (lewat sasaran ±2–3 %, ζ ≈ .8) untuk kartu/tombol; `halus` untuk angka, grafik, kamera; `lentur` hanya stiker/maskot |
| Stagger | kata 0,04–0,06 dtk; baris 0,08–0,12; 1/16 not = 0,125 dtk di 120 BPM untuk huruf yang dikunci ke ketukan |
| Ketik | ±18 huruf/dtk, jeda tiap 2–3 huruf, jeda panjang sesudah tanda baca, caret tegas (tidak berkedip saat mengetik), teks di baris tetap |
| Kursor | tiba 0,3–0,6 dtk sebelum klik, tekan 0,1 dtk mengecil 15 %, reaksi target sesudah klik (bukan sebelum) |
| Beat | sesuatu baru tiap 0,8–2,2 dtk; 16 ketukan pertama tiap ketukan ada yang mendarat, sesudahnya cukup tiap 2 ketukan |
| Tahan | ≤ 1 dtk (kamera tetap merambat); kecuali poster akhir 1–1,5 dtk |
| Banjir | lingkaran harus mencapai sudut terjauh dalam ±0,35 dtk (kalau tidak, terasa seperti kilatan) |
| Blur gerak | ekspor `--blur 3` (rana 180°); benda diam tetap tajam |
| Durasi | showreel/produk 15–20 dtk; Shorts 20–35 dtk; explainer 30–60 dtk |

## 4. Kamera
- **Satu dunia**: semua komponen ditata di satu ruang; close-up = kamera bergerak di ruang itu, bukan elemen yang dibesarkan.
- **Satu gerak ber-easing per adegan** (dorong, tarik, geser, fokus ke elemen). Tidak dua gerak sekaligus, tidak berbalik arah, tidak zoom masuk lalu keluar berturutan.
- Push lambat ±1,5× ke teks yang harus dibaca; push besar (2–3×) ke subjek pembuka; tarik mundur di payoff untuk **mengungkap** konteks (HP di sekeliling chat, dasbor di sekeliling angka).
- Kamera tidak pernah diam total (bawaan merambat 3 %). Gerak kamera 1,5–3 dtk, inOutCubic/Sine; tidak menyentak kecuali punch-in di ketukan (1,0 → 1,08).
- Tanpa guncangan kamera, tanpa rotasi miring acak, tanpa orbit lambat sebagai satu-satunya ide.

## 5. Perpindahan
Urutan pilihan (paling kuat dulu):
1. **Estafet elemen** (elemen dunia + `ubah`): tombol meluas jadi halaman (tetap berbentuk pil sampai menyentuh tepi, radius → 0), kartu terbang ke slotnya, titik grafik membesar jadi bentuk berikutnya, satu bentuk melewati 8–12 keadaan UI.
2. **Banjir warna** dari objek yang baru ditekan/disebut, menyusut ke objek di adegan berikut (`masuk:'banjir'`, `opsiMasuk:{dari:'id', ke:[x,y]}`).
3. **Iris dari objek** (adegan baru membuka dari titik/kotak elemen) dan **zoom menembus** (kamera masuk ke satu elemen, adegan baru muncul dari dalamnya).
4. **Match**: elemen yang sama berada di posisi sama di kedua adegan (tulis koordinat sama); radius tile turun ke 0 saat full-bleed.
5. **Potong keras** hanya di drop atau ketukan kuat (burst 3 klip × 1 ketukan, angka besar dengan push cut). `larut` (potong di puncak blur) untuk ganti topik.
- Satu gerakan utama per perpindahan; jangan menutupi animasi keluar; teks lama harus pergi sebelum teks baru menempati ruangnya.
- **Dilarang**: crossfade/pudar biasa, wipe acak, putar, glitch, whip tiap 2 dtk, slide-kiri ala SaaS, zoom-blur berulang.

## 6. Larangan (anti-"slop")
Bawaan **mati**, nyala hanya bila adegan memberi alasan yang ditulis (`alasan`):
- partikel/ledakan partikel (boleh: membentuk kata/logo, data, sebab bunyi, perayaan satu kali); glow/neon/lens flare (boleh: pendar AI di composer `pendar:true`);
- easing memantul di semua hal; huruf memantul; CTA memantul;
- tahan mati > 1 dtk; crossfade; gradien di UI; glassmorphism di mana-mana; cincin kejut; RGB split; guncangan kamera; lantai grid; latar berkedip;
- teks kecil di sudut / bingkai sudut / timecode / label "eyebrow" di atas judul (ciri video AI); istilah animator di layar (easing, stagger, keyframe);
- simbol AI klise (otak, robot, kilau berlebihan); neon ungu;
- angka, persentase, nama pelanggan, fitur, atau hasil **karangan**; tagline diparafrasa; logo digambar ulang; tangkapan layar ditempel mentah (pecah jadi komponen);
- stok foto/kartu placeholder; stroke ikon tidak seragam; 3D tanpa alasan di film 2D;
- apa pun yang terasa seperti templat SaaS atau "PowerPoint yang dipermak".

## 7. Pertanyaan penilaian (dipakai di setiap lembar kontak)
1. Apakah setiap bingkai penting layak jadi iklan diam? (komposisi, ruang kosong, satu titik fokus)
2. Apakah ada detik mati atau gerak yang tidak punya alasan?
3. Apakah adegan berikut terasa **lahir** dari adegan sebelumnya?
4. Apakah teks terbaca dalam satu bingkai, tidak terpotong, tidak menumpuk, kontras ≥ 3:1?
5. Apakah aksen dipakai hemat dan konsisten?
6. Apakah ada yang terasa templat? Kalau ragu, ulangi adegan itu dengan ide lain.
7. 9:16: apakah teks penting di atas 76 % tinggi dan di kiri kolom tombol? Apakah disusun ulang (bukan dipotong dari 16:9)?

## 8. 9:16 dan zona aman
- Bawah 24 % dan kanan 13 % tertutup UI Shorts/Reels/TikTok: tidak ada teks penting di sana (cek SALAH bila > 0,4 dtk).
- Susun ulang untuk vertikal: tumpuk vertikal (judul atas, objek tengah, label bawah di 60–70 %), elemen lebih besar, satu objek per layar, HP penuh tinggi.
- Caption narasi di ±70 % tinggi.
