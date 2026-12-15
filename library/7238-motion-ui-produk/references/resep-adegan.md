# Resep adegan per kategori galeri

Potongan KONFIG siap salin, disusun mengikuti 11 kategori prompt-motion.com. Angka waktu di dalam elemen = detik sejak elemen muncul. Semua resep sudah dipakai di `assets/contoh/katalog-elemen.konfig.js` atau `assets/contoh/showreel.konfig.js`.

## Product UI
**U1 Composer AI + ketik + kirim** (paling khas)
```js
{ jenis: 'isian', id: 'komposer', y: .46, lebar: 980, tinggi: 150, ukuran: 38, pendar: true,
  placeholder: 'Tanya apa saja…', teks: 'Buat rencana makan seminggu', ketik: { tunda: .5, cps: 17 }, kirim: 2.4 },
{ jenis: 'kursor', jalur: [[0, .86, .9], [1.9, 'komposer', .44, .22]], klik: [2.4] }
```
Lanjutkan dengan adegan berikut `masuk: 'banjir', opsiMasuk: { dari: [<x tombol>, <y tombol>] }` (tombol kirim ±(lebar/2 − 56) px dari tengah isian).

**U2 Tombol jadi halaman** (elemen dunia; adegan di bawahnya berganti saat layar tertutup)
```js
lapis: [{ jenis: 'pil', teks: 'Mulai gratis', x: .5, y: .82, dari: 'A5', tekan: [.5],
  ubah: [[.9, { lebar: 2400, tinggi: 1500, radius: 0, y: .5 }, 'halus'], [1.4, { alfa: 0 }]] }]
```
Aturan: pil tetap membulat sampai menyentuh tepi; label membesar jadi judul adegan berikut (tulis judul di adegan berikut di posisi yang sama).

**U3 Satu tombol, banyak keadaan** (morph status UI): satu `pil`/`bentuk` dengan `ubah` berantai: tombol → pemuat (lebar = tinggi, radius penuh) → centang (`pemuat selesai`) → pil notifikasi → kembali. Teks di dalam berganti lewat `ubah { teks }` (berganti di tengah pegas).

**U4 Dasbor angka mengunci**: `kartu` berisi `teks` label (redup), `angka` (mono, `lama` 1,3), `grafik` (`tunda` .35, `labelAkhir`), metrik kecil menyusul dengan `masuk:{jenis:'naik', tunda}` bertahap 0,08 dtk.

**U5 Kartu miring ke 3D** (momen 2D → 3D): wadah + `ubah: [[1.6, { miring: { x: 14, y: -22 } }, 'halus']]`; `pisah: 40` untuk memisahkan anak jadi lapisan.

**U6 Notifikasi bertumpuk**: beberapa `notif` dengan `dari` 0,6 dtk berjarak dan `y` bertahap (0,22 / 0,36 / 0,50) — satu per ketukan.

**U7 Kontrol cair**: `toggle` (`nyala`), `slider` (`nilai`), `tab` (`aktif`) di satu kartu; kursor menekan masing-masing (waktu klik = waktu perubahan).

**U8 Halaman di browser**: `peramban` (`url`, `gulir` lewat `kf`) berisi kartu/teks; kamera `fokus` ke satu bagian.

## Phone
```js
{ jenis: 'hp', x: .5, y: .5, lebar: 430, isi: [
  { jenis: 'chat', x: .5, y: .58, lebar: .9, tinggi: .72, pesan: [
    { dari: 'saya', teks: 'Halo, bisa bantu?', t: .3 }, { dari: 'dia', teks: 'Tentu, mulai dari mana?', t: 1.1 } ] } ] }
```
- HP **diungkap**: adegan sebelumnya hanya isi layar (chat penuh), adegan HP masuk dengan kamera `tarik` dari zoom 2 → 1 (`kamera: [[0, 2.2, .5, .5], [1.2, 1, .5, .5]]`).
- Dynamic island berubah: `ubah: [[1, { lebarPulau: 300, tinggiPulau: 70 }]]`.
- 9:16: HP tinggi ±70 % layar, tanpa elemen lain di sampingnya.

## Charts
- **Grafik pegas**: titik/grafik digambar dari fungsi yang sama dengan gerak objeknya (data naik lalu mengendap). `grafik` + `labelAkhir`.
- **Batang dengan satu sorotan**: `batang { sorot: 3 }` — batang lain abu, satu aksen.
- **Angka besar per layar**: `angka { ke, ukuran: 220, label }`, push kamera kecil di akhir hitungan.
- **Donat**: `donat { data, tengah: '60%' }`.
- Wajib `KONFIG.sumber`.

## Diagrams
- **Alur 3 langkah**: `alur` (simpul + sambung, titik mengalir). Sorot simpul hasil (`sorot: true`).
- **Linimasa**: `waktu { item: [{label:'2019', teks:'…'}] }`, `arah: 'tegak'` untuk 9:16.
- **Resep "kosong → jadi"**: gelas/kotak (`bentuk` + `garis`) diisi lapisan berwarna satu per ketukan (bentuk dengan `ubah` tinggi) + label bahan (`teks` kecil) muncul saat masuk.

## Kinetic type
- **Naik dari masker** (bawaan `teks`), stagger kata 0,05–0,07.
- **Pernyataan + ekor serif**: `'Kerja lebih _cepat_'`.
- **Kata raksasa sebagai alat perpindahan**: `teks` ukuran 260+ dengan `ubah: [[.8, { skala: 12 }]]` (zoom menembus lubang huruf) lalu adegan berikut `masuk: 'iris'` dari titik yang sama.
- **Acak lalu mengunci di ketukan**: `masuk: 'acak'`.
- **Daftar slot**: `putar { item: [...30 hal], berhenti }` lalu tanda baca pop 0,2 dtk sesudahnya (`teks` kecil `dari: lama + .2`).
- **Stabilo**: `'Bayar [tepat waktu]'` (sapuan aksen sesudah kata muncul).
- **Ketik prompt ≤ 3 baris lalu dicoret**: `teks { masuk: 'ketik' }` + `garis` di atasnya `dari` sesudah selesai, garis itu `ubah` posisi jadi garis bawah kalimat berikutnya.

## Shapes
- **Satu bentuk, banyak keadaan**: `bentuk` + `ubah` berantai (lingkaran → pil → bintang → kotak), warna berganti di keadaan terakhir.
- **Bentuk memenuhi layar**: `ubah { lebar: 2400 }` (> diagonal) lalu adegan berikut di warna itu (`latar: { warna: 'aksen' }`).
- **Kepingan berkumpul jadi logo**: beberapa `bentuk` kecil dengan `kf x/y` dari tepi ke posisi akhir, lalu `logo` muncul `masuk: 'pudar'` di bawahnya tepat saat kepingan menutup.

## Particles (hanya bila bermotivasi, wajib `alasan`)
```js
{ jenis: 'partikel', teks: 'HALO', ukuran: 200, lebar: 1000, tinggi: 300, jumlah: 600, dari: 'acak', lama: 1.4, alasan: 'nama produk terbentuk' }
```
- Medan halftone bereaksi: `pola { reaksi: { x, y, r }, penuh: 1.2 }` (tumbuh memenuhi layar = perpindahan ke hitam/aksen).

## Characters
- **Maskot geometris**: `maskot { bentuk: 'kotak', ekspresi: [[0,'senang'],[1.4,'kaget']], lompat: [.8], bicara: 'L02' }` — duduk di atas kartu/UI, bereaksi pada kejadian (kaget saat angka besar muncul).
- Tokoh rumit (piksel, 3D, ilustrasi) → bukan skill ini (pakai `kartun-3d`, `motion-graphic`, atau gambar Flow + `foto`).

## Photos (aset saya)
- **Foto + Ken Burns + label**: `foto { sumber: 'produk', geser: { dari: [1, .5, .5], ke: [1.08, .55, .45] }, isi: [ { jenis: 'pil', teks: 'Baru', x: .2, y: .12 } ] }`.
- **Lukis di atas foto**: `garis` (coretan lingkaran/panah) + `teks` tulisan di atas `foto` (mode `isi`).
- **Galeri kipas/kisi**: `galeri { sumber: ['a','b','c'], tata: 'kipas' }`.
- **Logo akhir**: `logo { sumber: 'logo', lebar: 420 }` + tagline verbatim.

## Music
- `KONFIG.bpm` dari `jalankan.py ketukan`; adegan di `'bN'`; drop = shot tanda tangan (`musikDrop`).
- **Potong cepat di drop**: 3 adegan × 1 ketukan (`mulai: 'b16'`, `'b17'`, `'b18'`, `masuk: 'potong'`), lalu kembali ke perpindahan dari objek.
- Elemen yang "menyala" tiap ketukan: `kf { skala: [[0,1],[.06,1.04],[.3,1]] }` diulang per ketukan (tulis beberapa kf) atau maskot `lompat` di ketukan.

## Code
```js
{ jenis: 'kode', judul: 'app.js', teks: 'const hasil = await tanya("halo")\nprint(hasil)', ketik: { tunda: .2, cps: 30 }, sorot: [[1.6, 2]] },
{ jenis: 'terminal', baris: [{ teks: 'npm run build', t: .2 }, { teks: 'selesai dalam 1,2 dtk', jenis: 'sukses', t: 1.4 }] }
```
- Teks kode ditulis pendek (≤ 6 baris), nyata (dari repo/README pengguna bila ada).

## Footage (mode edit, lihat `edit-aset.md`)
```js
{ id: 'A1', mulai: 0, lama: 1, kamera: 'tidak', lapis: [   // adegan terakhir otomatis memanjang sampai narasi selesai
  { jenis: 'klip', sumber: 'utama', lebar: 1, tinggi: 1, ikutNarasi: true, fokus: [.5, .38] },
  { jenis: 'teks', teks: 'Tiga _kesalahan_', ukuran: 110, y: .2, dari: 'L01', sampai: 'L01.akhir' } ] }
```
`caption: 'kata'`; grafis (angka, daftar, pil label) memakai `dari: 'L04.w3'` di kata pemicunya.
