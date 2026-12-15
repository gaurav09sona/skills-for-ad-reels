# Naskah: konsep, shot tanda tangan, peta ketukan

Film motion design tidak ditulis per detik tetapi **per ketukan**. Pola dari prompt terbaik galeri: konsep satu kalimat → shot tanda tangan → peta ketukan dengan teks layar persis → baru build.

## 1. Konsep satu kalimat
Satu kalimat yang menyebut **benang merah** film, mis.:
- "Satu titik oranye membawa mata dari adegan ke adegan."
- "Tinta jadi huruf, huruf jadi bangunan."
- "Kekacauan notifikasi runtuh jadi satu ringkasan tenang." (alur emosi KACAU → KENDALI → JERNIH → MEREK)
- "Satu tombol melewati dua belas keadaan."
Konsep harus terlihat, bukan diceritakan. Hindari konsep "tur efek" (deretan teknik tanpa hubungan).

## 2. Shot tanda tangan
Momen terkuat yang bisa jadi poster film. Semua adegan sebelumnya membangun ke sana; letaknya di birama penuh terakhir sebelum judul akhir atau tepat di drop musik. Contoh: dasbor miring ke 3D lalu kamera menembus titik grafiknya; tombol meluas jadi seluruh halaman; partikel merapat jadi nama produk; koridor kartu mundur dan membentuk huruf.

## 3. Peta ketukan
```
BPM 120 · 32 ketukan (16 dtk) · 16:9
b0–4    HOOK   bingkai 0 sudah bergerak; "Satu ide | per _layar_" naik dari masker; titik menggelinding masuk
b4–10   UI     banjir dari titik → composer berpendar; ketik "Buat video peluncuran 15 detik"; kursor klik kirim di b9
b10–16  DATA   banjir dari tombol kirim → kartu: angka 48.210 menghitung, grafik menggambar diri, kartu miring ke 3D
b16     DROP   zoom menembus kepala grafik (shot tanda tangan) — musik boom
b16–22  BENTUK titik → pil → bintang → kotak, "satu bentuk, banyak _keadaan_"
b22–28  ALUR   iris dari kotak → Ide → Gerak → Bunyi
b28–32  AKHIR  larut → "Motion _Desain_" (poster, kamera merambat)
```
Aturan:
- **Ketukan 0–2 = hook**: sesuatu sudah bergerak di bingkai 0; momen produk pertama paling lambat ±2 dtk. Tanpa intro logo panjang.
- **Satu teknik per birama**, lahir dari yang sebelumnya; tiap 0,8–2,2 dtk ada kejadian baru; 16 ketukan pertama tiap ketukan ada yang mendarat.
- **Birama penuh terakhir = momen terkuat**; setengah birama akhir = judul akhir/poster. Bila `loop`: bingkai akhir = bingkai pertama (termasuk posisi kursor/titik).
- Potong keras hanya di drop; selebihnya perpindahan dari objek.
- Panjang film = bilangan bulat birama bila memakai lagu.
- 9:16: peta ketukan sama, tata letak disusun ulang (lihat `gaya.md` §8).

## 4. Struktur menurut jenis video
| Jenis | Struktur |
|---|---|
| **Showreel** (15–20 dtk) | hook · tipe kinetik · bentuk berubah · momen 2D→3D · momen data/UI · judul akhir; tiap teknik porsi sama; bingkai akhir = awal |
| **Peluncuran produk/app** (15–30 dtk) | masalah dalam 1 kalimat → produk muncul dari masalah (match) → 2–3 fitur nyata, satu per birama, dipakai lewat kursor/ketik → hasil (angka nyata) → nama + tagline verbatim + URL |
| **Explainer** (30–60 dtk, boleh narasi) | pertanyaan/hook → 3 langkah (diagram/alur) → satu bukti (angka bersumber) → kesimpulan → ajakan; teks layar menegaskan kata yang diucapkan, bukan mengulang kalimat |
| **Data/angka** | satu angka besar per layar, pembanding rumahan, grafik menggambar diri, sumber di layar kecil atau deskripsi |
| **Kinetic type / kutipan / lirik** | kata sebagai objek desain (bukan tiap kata beranimasi sendiri), kata kunci raksasa jadi alat perpindahan, ketukan menentukan masuk kata; lirik orang lain tidak dipakai di video yang diunggah |
| **Tutorial UI / demo** | satu langkah = satu adegan; kursor tiba sebelum klik, reaksi sesudah klik; kamera dorong ke area yang sedang dipakai lalu tarik mundur |

## 5. Teks layar
- Tulis persis di peta ketukan (bukan "judul tentang X").
- ≤ 3–4 kata per baris judul; kalimat penuh hanya untuk kutipan/prompt yang sedang diketik.
- Tanpa titik di akhir; huruf kecil bila merek begitu; angka sebagai digit.
- Pola judul: pernyataan tegak + `_ekor serif_`.
- Jangan menulis istilah animator, nama alat, atau "dibuat dengan AI" di layar.
- Bahasa Indonesia santai kecuali saya minta lain; nama fitur/produk persis seperti aslinya.

## 6. Narasi (opsional)
Mayoritas film gaya ini tanpa narasi (musik + bunyi). Bila explainer bersuara: `naskah.txt` satu baris = satu kalimat (`L01 | …`), ±150–170 kata/menit, adegan memakai `mulai: 'L03'`, teks layar memakai `ikut: 'L03'` untuk kata kunci saja, caption `baris` atau `kata`.
