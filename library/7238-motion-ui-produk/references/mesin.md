# Mesin Motion Desain 1.0 — API KONFIG

Satu file HTML = `assets/templat.html` + `assets/mesin/*.js` (digabung urut nama) + huruf `assets/huruf/` (ditanam `rakit`). Per video hanya blok `KONFIG` yang ditulis (`_kerja/konfig.js`, berisi `const KONFIG = {…};`).

## Daftar isi
1. Kerangka KONFIG
2. Waktu (detik, ketukan, narasi, adegan)
3. Elemen: sifat umum, `ubah` (pegas), `kf`, masuk/keluar
4. Katalog elemen (teks, UI, HP, data, bentuk, media, kode)
5. Wadah, kursor, dan ruang 3D
6. Adegan, kamera, perpindahan
7. Elemen dunia (`KONFIG.lapis`)
8. Gaya, latar, permukaan
9. Audio: musik, bunyi, narasi, caption
10. Cek kualitas
11. `jalankan.py`
12. Angka uji

## 1. Kerangka KONFIG
```js
const KONFIG = {
  judul: 'Nama video',              // jadi nama berkas ekspor
  rasio: '16:9',                    // '16:9' 1920×1080 · '9:16' 1080×1920 · '1:1' 1080×1080 · '4:5' 1080×1350
  fps: 30,                          // 60 hanya bila diminta (render 2×)
  gaya: 'terang',                   // terang · gelap · poster · editorial · navy · asam · studio (gaya.md)
  warna: { aksen: '#2f6bff' },      // timpa peran warna: latar, latar2, teks, redup, garis, kartu, kartuGaris, aksen, aksen2, gelap
  huruf: { tampil: 'Serif' },       // peran: tampil, ui, serif, mono → 'Inter' | 'Serif' | 'Mono' | 'Kondensasi' | 'Bricolage' | nama huruf lain
                                    // huruf merek (OFL milik proyek, mis. Poppins situs): sisipkan <style>@font-face data-URI dari awal konfig.js
                                    // (pemutar memuat semua document.fonts sebelum bingkai pertama), lalu huruf: { tampil: 'Poppins', ui: 'Poppins' }
  bpm: 120, mulaiKetukan: 0,        // kisi ketukan untuk waktu 'b12'
  durasiTarget: [14, 16],           // cek menolak di luar rentang
  loop: false,                      // true: cek bingkai akhir = bingkai pertama
  sumber: ['BPS 2024: …'],          // WAJIB bila ada angka/grafik; atau dataContoh: true (nilai ilustrasi yang jelas sintetis)
  latar: { jenis: 'titik' },        // latar bawaan semua adegan (§8)
  kameraBawaan: 'diam',             // gerak kamera adegan yang tidak menulis kamera
  masukBawaan: 'potong',            // perpindahan bawaan
  adegan: [ /* §6 */ ],
  lapis: [ /* elemen dunia, §7 */ ],
  caption: 'baris',                 // hanya bila ada narasi: 'baris' | 'kata' | 'tidak' | {gaya, y, ukuran, maks}
  musik: { sintesis: 'denyut', vol: .45, drop: 'b16' },  // atau berkas lewat rakit --musik (§9)
  musikDrop: { lagu: 42.1, di: 'b16' },                  // drop lagu berkas mendarat di ketukan film
  sfx: [], sfxPeta: {}, sfxOtomatis: true,
  blur: 1, rana: .5,                // subbingkai blur gerak saat ekspor (jalankan.py ekspor --blur 3 menimpa)
  butir: .025, vinyet: .06,         // tekstur permukaan (0 = mati)
  pudar: ['akhir-0.6', 'akhir'],    // opsional: pudar ke hitam (hanya akhir film)
  thumbnail: { t: 'b20' }, posterAkhir: 1.5
};
```

## 2. Waktu
- **Adegan**: `mulai`, `akhir`, `lama` → angka = detik film. Tanpa `mulai` adegan menyambung adegan sebelumnya; `mulai` adegan berikut yang tertulis menutup adegan sebelumnya.
- **Elemen di dalam adegan**: `dari`, `sampai` → angka = detik relatif ke awal adegan (bawaan 0 dan akhir adegan). Elemen dunia: detik film.
- **Di dalam elemen** (`ubah`, `kf`, `tekan`, `klik`, `nyala`, `aktif`, `nilai`, `selesai`, `pesan[].t`, …): angka = **detik sejak elemen muncul**.
- **Rujukan teks** (di mana saja): `'b12'` ketukan ke-12 (0 = awal, `KONFIG.bpm`) · `'b12.5'` · `'bar3'` = birama ke-3 (4 ketukan) · `'L03'`, `'L03.akhir'`, `'L03.w2'` baris/kata narasi · `'A2'`, `'A2.akhir'` adegan · `'akhir'` akhir film · tambahan `'+0.2'`/`'-0.1'`.
- Tulis film dalam ketukan: 120 BPM → 1 ketukan 0,5 dtk, 1 birama 2 dtk; 16 dtk = 32 ketukan.

## 3. Elemen: sifat umum
```js
{ jenis: 'kartu', id: 'k1', dari: 0.4, sampai: 'b20',
  x: .5, y: .5,            // pecahan bingkai/induk (0–1) ATAU px desain (> 2) — di dalam wadah relatif ke kotak wadah
  jangkar: 'tengah',       // 'kiri', 'kanan', 'atas', 'bawah', 'atas-kiri', … (teks memakai `rata`)
  lebar: 520, tinggi: 320, // px desain (sisi pendek 1080) atau pecahan induk (≤ 2)
  skala: 1, putar: 0, alfa: 1, z: 0, blurLensa: 0,
  masuk: 'pegas',          // atau { jenis, lama, tunda, jarak, pegas }
  keluar: 'turun',         // atau { jenis, lama, jarak }
  ubah: [[1.2, { lebar: 1920, tinggi: 1080, radius: 0, y: .5 }, 'pegas']],   // perubahan berpegas
  kf: { putar: [[0, 0], [1, 8, 'inOutCubic']] },                              // keyframe biasa
  isi: [ /* anak (wadah) */ ] }
```
- **`ubah`** = inti "satu dunia": tiap perubahan menambah satu pegas (`pegas(t)` bentuk tertutup, murni fungsi waktu). Properti angka dijumlahkan; warna dicampur; teks/`bentuk` berganti di tengah pegas. Preset pegas: `halus` (tanpa lewat sasaran), `sedang` (bawaan, lewat ±2–3%), `pegas`, `lentur` (memantul — hanya stiker/maskot), `cepat`, `lambat`.
- **`kf`**: `[[t, nilai, ease], …]`, ease: `outExpo` (bawaan), `inOutCubic`, `outCubic`, `inOutSine`, `outBack`, `pegas`, `pegas:lentur`, …
- **masuk**: `pegas` (skala .9→1 + muncul cepat; bawaan wadah) · `naik` / `turun` (dari bawah/atas) · `geser-kiri|kanan|atas|bawah` · `pop` (skala 0→1 memantul; stiker) · `buka` (terbuka dari kiri) · `tulis` (garis menggambar diri) · `fokus` (blur-in; hindari) · `pudar` (hindari) · `tidak`. Easing masuk = eksponensial τ ≈ 0,2 dtk (shot masuk sudah bergerak).
- **keluar**: `turun`, `naik`, `geser-*`, `kecil`, `tutup`, `pudar`. Lama bawaan 0,32 dtk, berakhir tepat di `sampai`.

## 4. Katalog elemen
### Teks
| jenis | sifat | catatan |
|---|---|---|
| `teks` | `teks`, `ukuran` (px, bawaan 64), `huruf` (`tampil`/`ui`/`serif`/`mono`), `berat`, `rata` (`tengah`/`kiri`/`kanan`), `lebar` (lebar bungkus), `jarakBaris`, `tracking`, `warna`, `warnaAksen`, `stabilo`, `stagger`, `ikut` ('L03' = kata muncul tepat saat diucapkan), `caret`, `latar` (kotak di belakang teks: true = gelap, atau warna; untuk teks di atas video/foto) | markah: `*aksen*` · `_ekor serif miring_` · `[stabilo]` · `~redup~` · `|` baris baru · `\_` `\*` `\|` … = tanda itu sendiri (di string JS tulis `'Q3\\_Scale'`). Teks tanpa `lebar` dibungkus ke 88 % lebar induk: beri `lebar` besar untuk label satu baris di kotak kecil. `gradienAksen: ['#ffd2a3', '#8fb0ff']` (atau `[[0, w], [.6, w], …]`) = kata `*aksen*` di tiap baris diisi satu gradien mendatar (judul web bergradasi; boleh digabung `_serif_`). `beratAksen: 700` = kata `*aksen*` dicetak dengan tebal itu (judul tipis-tebal ala situs: `berat: 300, beratAksen: 700`; samakan `warnaAksen` dengan `warna` bila hanya tebalnya yang beda). **masuk** khusus teks: `naik` (bawaan, kata naik dari garis masker bergiliran) · `kata` (kata muncul berpegas) · `ketik` (`{jenis:'ketik', cps:18, tunda}`; huruf demi huruf, jeda alami, caret tegas) · `acak` (huruf diacak lalu mengunci) · `lebar` (tracking merapat) · `pudar` · `blur` · `tidak`. **keluar**: `turun`/`naik` (masuk ke masker), `pudar`. `x` = tengah (rata tengah), tepi kiri (rata kiri), tepi kanan (rata kanan) |
| `angka` | `dari`, `ke`, `lama` (1,4), `awalan`, `akhiran`, `desimal`, `ukuran` (160), `huruf` (`tampil`/`mono`), `label`, `warna` | digit lebar tetap (tidak bergoyang), easing outExpo, bunyi `hitung` otomatis |
| `putar` | `item` [teks…], `berhenti` (indeks), `lama` (1,8), `putaran` (2), `ukuran` | daftar slot berputar lalu mendarat pelan, item terpilih beraksen |

### UI produk
| jenis | sifat | catatan |
|---|---|---|
| `kartu` | `lebar`, `tinggi`, `radius` (28), `warna` (`kartu`), `garis` (garis rambut; `false`), `bayangan` (0–3), `isi` | wadah ber-clip |
| `jendela` | `judul`, `gaya` (`mac`/`polos`), `lebar`, `tinggi`, `isi` | bilah judul 52 px; anak di bawah bilah |
| `peramban` | `url`, `gulir` (px, bisa `ubah`/`kf`), `isi` | jendela browser |
| `pil` / `tombol` | `teks`, `ikon`, `gaya` (`penuh`/`garis`), `warna` (`gelap`), `warnaTeks`, `ukuran` (28), `berat`, `tekan` [t…] | lebar otomatis dari teks; ditekan mengecil berpegas + bunyi klik. "Tombol jadi halaman": `ubah` lebar/tinggi/radius 0 |
| `isian` | `teks` (diketik), `placeholder`, `ketik` {tunda, cps}, `kirim` (t tombol kirim ditekan), `pendar` (pendar AI berputar — satu-satunya glow bawaan), `tombol`, `ukuran` (30), `radius` | composer/kolom input |
| `papanKetik` | `ikut` (id `isian`) | tombol menyala sesuai huruf yang sedang diketik |
| `chat` | `pesan` [{dari:'saya'\|'dia', teks, t}], `ukuran`, `warnaSaya`, `warnaDia` | bubble naik berpegas, pesan lama terdorong |
| `notif` | `app`, `judul`, `teks`, `ikon`, `warnaIkon` | turun dari atas, bunyi notifikasi |
| `toggle` | `nyala` [[t, true/false]], `awal`, `warna` | dua tepi berpegas beda (meregang cair) |
| `slider` | `nilai` [[t, 0–100]], `awal`, `satuan`, `gelembung` | gelembung angka menempel di knob |
| `tab` | `item` […], `aktif` [[t, i]], `awal`, `warna` | indikator pil dua tepi berpegas |
| `pemuat` | `selesai` (t), `ukuran`, `warna` | spinner → centang menggambar diri + bunyi benar |
| `daftar` | `item` [teks \| {teks, sub, ikon, t, centang}], `centang` (true = semua dicentang), `gaya` (`kartu`), `stagger`, `ukuran` | baris naik bergiliran |
| `ikon` | `nama`, `ukuran` (64), `warna`, `tebal`, `latar` (true/'kotak'/warna), `isi` | 47 ikon garis: centang silang plus minus panah-kanan/kiri/atas/bawah bintang hati petir gembok cari rumah pengguna grafik jam lonceng kirim uang dompet keranjang surat hp kamera mikrofon play pause file folder awan tautan mata api daun globe chat kalender lokasi kilau kode terminal naik turun tas target pengaturan |

### HP
`hp`: `lebar` (430; tinggi otomatis 2,167×), `bingkai` (warna bezel), `bezel` (11), `layar` (warna layar), `jam` ('9:41'), `status` (false = tanpa status bar), `pulau` (false = tanpa dynamic island), `lebarPulau`/`tinggiPulau` (bisa `ubah` → pulau berubah jadi pil/panel), `gulir` (px isi), `isi` (koordinat relatif layar). HP sebaiknya **diungkap** (kamera mundur dari isi layar) bukan muncul begitu saja.

### Data
| jenis | sifat |
|---|---|
| `batang` | `data` [{label, nilai, warna}], `arah` (`tegak`/`datar`), `maks`, `sorot` (indeks beraksen, lainnya abu), `tampilNilai`, `awalan`/`akhiran`/`desimal`, `stagger`, `tunda`, `ukuranLabel` |
| `grafik` | `data` [angka…], `rentang` [min,max], `warna`, `tebal` (5), `area`, `titik`, `garisDasar`, `halus`, `lama` (1,4), `tunda`, `labelAkhir` ('+22%' pil di kepala garis) |
| `donat` | `data` [{nilai, warna}], `ukuran` (440), `tebal` (.24), `tengah` (teks tengah), `lama` |
| `alur` | `simpul` [{id, teks, x, y (pecahan kotak), ikon, sorot, t}], `sambung` [{dari, ke, t, lengkung}], `aliran` (titik mengalir), `ukuran` |
| `waktu` | `item` [{label, teks, t}], `arah` (`datar`/`tegak`), `lama`, `tunda`, `warna` |
Semua angka wajib dari sumber (`KONFIG.sumber`) atau dari saya.

### Bentuk, garis, pola, partikel, maskot
| jenis | sifat |
|---|---|
| `bentuk` | `bentuk` (`lingkaran`/`kotak`/`pil`/`segitiga`/`bintang`/`poligon`+`sisi`/`plus`/`cincin`), `lebar`, `tinggi`, `radius`, `warna` (null = tanpa isi), `garis`, `tebal`, `bayangan`, `isi`. Morph: `ubah` lebar/tinggi/radius/warna (lingkaran ↔ kotak ↔ pil: lingkaran yang dilebarkan otomatis jadi pil; `elips: true` untuk elips) atau `ubah {bentuk:'bintang'}` (morph titik). Bentuk yang memenuhi layar: lebar/tinggi > diagonal |
| `garis` | `titik` [[x,y]…] (koordinat induk), `lengkung` (false = lurus), `tebal`, `warna`, `panah`, `putus`; masuk `tulis` (bawaan) `{jenis:'tulis', lama, tunda}` |
| `pola` | `rapat` (30), `besar` (2,2), `warna`, `reaksi` {x, y, r, kuat} (titik membesar di sekitar objek), `penuh` (t: halftone tumbuh memenuhi bingkai), `lamaPenuh` |
| `partikel` | `teks` / `bentuk` (`teks`/`lingkaran`/`cincin`), `jumlah` (500), `ukuran` (huruf), `dari` (`acak`/`pusat`/`bawah`), `besar`, `sebar`, `lama`, `benih`, **`alasan`** (wajib; partikel hanya bila bermotivasi) |
| `maskot` | `bentuk` (`bulat`/`kotak`/`pil`), `warna`, `ukuran` (280), `ekspresi` ('senang' atau [[t, senang\|datar\|kaget\|sedih\|yakin\|marah\|bingung]]), `mataSenyum`, `kedip`, `lihat` [[t, dx, dy]], `lompat` [t…], `bicara` (true / 'L03': mulut ikut energi narasi) |

### Media + kode
| jenis | sifat |
|---|---|
| `foto` | `sumber` (nama `--gambar`), `lebar`, `tinggi`, `radius` (24), `isiMode` (`tutup`/`muat`), `geser` {dari:[z,fx,fy], ke:[z,fx,fy]} (Ken Burns sepanjang umur), `topeng` (`lingkaran`/`pil`), `bingkai` (`polaroid`), `bayangan`, `garis`, `isi` (lukis elemen di atas foto) |
| `logo` | `sumber`, `lebar` (tinggi ikut rasio) — selalu berkas asli; `gradien: [[0, '#fff'], [.58, '#ff8a1f'], [.92, '#3b6dff']]` = bentuk logo (alfa) diwarnai gradien tegak, seperti `mask-image` di situs |
| `klip` | `sumber` (nama `--klip`), `lebar`/`tinggi` (1 = penuh), `mulai` (detik di video), `laju`, `ikutNarasi` (video = narasi, bibir sejajar), `zoomPotong` (bawaan: zoom berganti 1 ↔ 1,12 di tiap titik potong `segmen.json`), `zoomDekat`, `fokus` [fx, fy], `radius`, `isiMode`, `isi` |
| `galeri` | `sumber` [nama…], `tata` (`kisi`/`kipas`), `kolom`, `stagger`, `radius` |
| `kode` | `teks` (baris dipisah `\n`), `judul`, `ketik` {tunda, cps 30}, `nomor`, `sorot` [[t, baris]], `ukuran` (26), `warna` (latar) |
| `terminal` | `baris` [{teks, t, jenis: 'perintah'\|'keluaran'\|'sukses'\|'galat'}], `judul`, `cps`, `ukuran` |

## 5. Wadah, kursor, ruang 3D
- Wadah: `kartu`, `jendela`, `peramban`, `hp`, `kelompok`, `bentuk`, `foto`, `klip`. Anak di `isi` memakai koordinat relatif kotak wadah (pecahan atau px dari kiri-atas) dan terpotong di tepi wadah.
- **`kursor`**: `jalur` [[t, x, y] | [t, 'idElemen', ox, oy]] (rujukan id = mengunci ke posisi elemen yang *sedang tampil*, ikut kamera), `klik` [t…], `gaya` (`mac`/`titik`), `ukuran` (pengali skala, bawaan 1; bukan px), `warna` (cincin klik). Kursor tiba 0,3–0,6 dtk sebelum klik; reaksi target sesudah klik (`tekan` tombol di t klik). Gerak antar-titik melengkung, inOutCubic, sedikit miring ke arah gerak; tekan = mengecil 15 % + cincin aksen. Kursor selalu digambar paling atas dalam wadahnya.
- **Ruang 3D**: wadah apa pun + `miring: {x, y, z}` (derajat; bisa `ubah`/`kf` → momen 2D ke 3D), `jarak` (1800 px), `pisah` (px: anak jadi lapisan bertingkat = UI "meledak"). WebGL perspektif benar + bayangan lembut. Teks di dalam elemen miring tidak dicek zona.

## 6. Adegan, kamera, perpindahan
```js
{ id: 'A3', mulai: 'b8', lama: 4,            // atau akhir
  latar: { jenis: 'titik', warna: 'latar' },
  kamera: 'dorong',                          // atau {gerak, kuat, ke, zoom, lama, tunda} atau [[t, zoom, x, y, ease], …]
  masuk: 'banjir', opsiMasuk: { dari: 'tombolKirim', ke: [.5, .4], warna: 'aksen' },
  lapis: [ … ] }
```
- **Kamera** (satu gerak ber-easing per adegan, tidak berbalik): `diam` (bawaan: merambat 3 % supaya tidak ada bingkai mati; `kuat`), `dorong`, `tarik`, `geser-kiri|kanan`, `naik`, `turun` (`kuat` .06), `fokus` (`{gerak:'fokus', ke:'idElemen'|[x,y], zoom:1.6, lama:1.1, tunda}` dorong ke elemen), `tidak`, atau keyframe `[[t, zoom, x, y, ease]]` (t relatif adegan; zoom diinterpolasi di ruang log, titik fokus bergerak lurus di layar). `KONFIG.kamera` (keyframe waktu film) = satu kamera untuk seluruh film.
- **Perpindahan** (`masuk` adegan berikut, `opsiMasuk`): `potong` (bawaan; hanya di drop/ketukan) · `banjir` (lingkaran aksen dari `dari` [id atau [x,y]] mencapai sudut terjauh ±0,36 dtk, menyusut ke `ke` ±0,4 dtk; bunyi whoosh + dum) · `iris` (adegan baru membuka dalam lingkaran/`bentuk:'kotak'` dari titik) · `zoom` (menembus titik `dari`, adegan baru mengendap dari 1,35×) · `larut` (potong di puncak blur) · `sapu` (panel warna, `arah`) · `dorong` (adegan didorong, `arah`) · `whip` (dorong cepat berblur; jarang) · `kilat` (kilat putih, hantaman). `lama` di `opsiMasuk` mengganti durasi.
- Perpindahan paling kuat = **elemen dunia** yang hidup lintas adegan dan berubah (`ubah`), bukan transisi.
- **Lensa tilt-shift** (`adegan.lensa`, atau `KONFIG.lensa` untuk semua adegan; `lensa: false` = mati): `{ fokus: .55, lebar: .16, transisi: .26, blur: 14, kabut: 0, kuat: 1 }`. Pita tajam di `fokus` (pecahan tinggi layar), kabur penuh sejauh `transisi` dari tepi pita, `blur` px desain, `kabut` = kabut warna latar di atas pita (ujung jauh bidang miring menghilang). `fokus`/`lebar`/`blur`/`kuat` boleh keyframe `[[t, v, ease]]` (t relatif adegan); `kuat` 0 → tajam semua. Dipakai untuk halaman/UI yang dibaringkan `miring` dan diterbangi kamera. Elemen dunia digambar sesudah lensa (tetap tajam) kecuali yang `bawahLensa: true`.

## 7. Elemen dunia (`KONFIG.lapis`)
Elemen dengan waktu film yang tidak terikat adegan, digambar di atas adegan memakai kamera adegan aktif (`layar: true` = tanpa kamera). `bawahLensa: true` = digambar sebelum lensa sehingga ikut dikaburkan (bidang halaman miring), sedangkan elemen dunia lain (kartu yang "terangkat" dari halaman, judul) tetap tajam. `cekTeks: false` di wadah mana pun = isi UI besar (halaman web, dasbor) yang bukan teks layar: teks di dalamnya tidak ikut cek terpotong/zona/ukuran (posisi `id` tetap tercatat untuk kursor).
Contoh pola "halaman diterbangi" (`D:\automation\Skill-Video-Editing-Rizky\Hasil Video\motion-ui-produk\2026-12-02 Balesin Ads Landing Page\_kerja\konfig.js`): jendela `kartu` 1500 × 2900 transparan + `miring` berisi `kelompok` halaman yang digulir (`kf.y` pecahan supaya tidak melewati ambang ±2 px; **pecahan juga harus tetap di −2…2**: halaman panjang → jendela lebih tinggi (maks ±3900 px, tekstur ≤ 4096) + `jangkar: 'tengah'`, lihat proyek Jorgtech; sesudah jendela dibuka penuh, ganti ke px (`PH / 2`) karena pecahan ikut tinggi jendela yang berubah), lalu `miring` → 0, jendela dibuka penuh dalam satu bingkai (isi tidak bergeser), kamera mundur ke strip, `tinggi` diciutkan → halaman menggulung jadi kartu hero. Tekstur `miring` dibatasi 4096 px per sisi (lebar × skala kamera), jadi bidang miring yang tinggi dibuat sebagai jendela yang digulir, bukan satu bidang sepanjang halaman. Untuk: tombol yang meluas jadi halaman lalu jadi latar adegan berikut, titik pemandu yang membawa mata dari adegan ke adegan, logo yang bertahan, bentuk yang melewati banyak keadaan. Pastikan saat elemen dunia menutup layar penuh, adegan di bawahnya berganti (oklusi = perpindahan sempurna).

## 8. Gaya, latar, permukaan
- `gaya` memilih resep (palet + huruf + pola latar + bayangan). `warna`/`huruf`/`berat`/`tracking` menimpa sebagian. Peran warna dipakai di mana saja: `warna: 'aksen'`.
- `latar` (global atau per adegan): `jenis` `polos` · `gradien` · `titik` (grid titik) · `garis` · `lantai` (studio) · `kertas` (butir) · `hud`, `warna`, `warna2`, `rapat`, `warnaTitik`. Digambar di ruang kamera (ikut zoom/geser).
- Permukaan: `butir` (butir film, bawaan .025), `vinyet` (bawaan .06 terang / .22 gelap). `?draf` / `KONFIG.draf` = stempel DRAF (mode edit dengan konten pribadi sampai disetujui).

## 9. Audio
- **Musik berkas** (Epidemic/saya): `rakit --musik musik.mp3 --vol-musik .35 [--musik-sekali]`; `KONFIG.musikDrop {lagu, di}` = drop lagu mendarat di ketukan film; `KONFIG.redamMusik` (.3) saat narasi. **Musik sintesis** (cadangan): `musik: { sintesis: 'denyut' | 'lembut' | 'pulsa' | 'pad' | 'ceria' | 'tegang' | 'jenaka', bpm, vol, kunci, drop: 'b16', mulai, akhir }` (`denyut`: kick tiap ketukan, hat, bas, birama sebelum drop napas + riser, boom di drop).
- **Bunyi otomatis** dari elemen dan perpindahan (`klik`, `ketik`, `hitung`, `pop`, `tik`, `notif`, `benar`, `swish`, `whoosh`, `dum`). `sfxPeta: { klik: 'klikKu', whoosh: false }` mengganti dengan berkas `rakit --sfx DIR` atau mematikan; `sfxOtomatis: false` mematikan semua. `sfx: [{ t: 'b16', jenis: 'boom', vol: .8 }, { t: 'A3', berkas: 'swoosh', vol: .7, lama, dari }]`. Jenis sintesis: whoosh swish pop klik tik ketik impact boom riser ding benar salah kaching koin notif glitch dum jantung kamera sub hitung geser. `volume`, `volumeSfx`, `volumeSuara`, `lufs` (−14).
- **Narasi**: `rakit --naskah naskah.txt --narasi narasi.mp3 --kata kata.json [--laju-narasi 1.1] [--rapatkan 0.4]`. Video mentah: `--rapatkan 0 --mulai 0` + `klip.ikutNarasi: true`. Waktu bisa merujuk `'L03.w2'`; `teks.ikut: 'L03'` memunculkan kata tepat saat diucapkan.
- **Caption** (narasi): `caption: 'baris'` (satu kalimat di pil, kata belum diucap redup; bawaan bila ada narasi) · `'kata'` (1–3 kata besar, kata aktif beraksen; talking head) · `'tidak'` · `{gaya, y (.7 di 9:16), ukuran, maks, warna, latar}`.

## 10. Cek kualitas (`hasilCek`, `jalankan.py cek`)
SALAH: teks terpotong tepi / masuk 24 % bawah (9:16) > 0,4 dtk · tahan mati > 1,2 dtk (< 4 piksel berubah di 320 px; poster akhir 1,5 dtk dimaafkan) · angka/grafik tanpa `sumber` · loop putus · LUFS di luar −14 ±1 · klip/gambar tidak tertanam · galat mesin · durasi di luar `durasiTarget`. SARAN: tahan 0,7–1,2 dtk · pop satu bingkai · teks < 24 px · kontras < 3:1 · teks bertumpuk · kolom tombol kanan · waktu baca < kata/3 + 0,5 · celah tanpa kejadian > 2,2 dtk · zoom berbalik · narasi mulai > 0,6 dtk · partikel tanpa `alasan` · tanpa audio/SFX. Ringkasan: adegan, elemen, bunyi, `persenDiam`.

## 11. `jalankan.py`
| Perintah | Guna |
|---|---|
| `rakit konfig.js film.html [--gambar n=f] [--klip n=f] [--naskah --narasi --kata] [--potong segmen.json] [--musik f --vol-musik v --musik-sekali] [--sfx DIR] [--rapatkan] [--laju-narasi] [--mulai]` | rakit HTML mandiri (huruf + mesin + aset ditanam; gambar > 2400 px diperkecil) |
| `suara naskah.txt DIR [--edge] [--suara ID] [--laju +8%] [--perkiraan]` | narasi Edge (gratis) / ElevenLabs Brian `eleven_v3` + kata.json |
| `kata naskah.txt rekaman kata.json` | waktu kata rekaman saya (Whisper lokal) |
| `transkrip video DIR` | narasi + kata.json + naskah.txt dari video bicara (tanpa potong) |
| `potong video DIR [--jeda .4] [--sisa .12] [--buang-kata …] [--buang a-b,…] [--urut 2,0,1]` | video mentah dipotong: jeda, kata ragu, take buang; `--urut` pindah segmen terkuat ke depan → potong.mp4 + narasi.mp3 + kata.json + naskah.txt + segmen.json (cetak daftar segmen bernomor) |
| `ketukan lagu.mp3 [--keluar k.json] [--bpm]` | BPM, ketukan, bar, drop lagu → `bpm` + `musikDrop` |
| `cek film.html` | JSON + kode keluar 0 = BERES |
| `kontak film.html out.jpg [--n 24 \| --t 1,2 \| --ketukan]` | lembar kontak (satu bingkai per ketukan) |
| `bingkai film.html detik out.png` · `thumbnail film.html out.png` | gambar diam |
| `ekspor film.html out.mp4 [--blur 3] [--fps 60] [--hijau]` | MP4 H.264 + AAC (Chrome), latar hijau untuk CapCut |

## 12. Angka uji (PC ASUS AMD Vega 8, 2 Des 2026, Chrome lewat Playwright)
- Render bingkai 2–10 ms per bingkai untuk adegan biasa; adegan `miring` 3D ±60–100 ms (jaring segitiga, tergantung jumlah lapisan `pisah`).
- `katalog-elemen` (16:9, 23 dtk, 31 elemen): rakit 2,0 MB · cek ±1 menit · ekspor `--blur 1` 70 dtk (11,4 MB).
- `showreel` (16:9, 16 dtk): cek BERES ±40 dtk · ekspor `--blur 3` 53 dtk (7,7 MB).
- Mode edit (video mentah 16,7 dtk berjeda): `potong` 35 dtk (Whisper small) → 8,75 dtk, 5 segmen; rakit 9:16 + klip 5,6 MB; cek BERES.
- **Chrome di PC ini**: encoder dan dekoder video **perangkat keras** bermasalah (encoder H.264 perangkat keras membuat tab crash; dekoder tidak menghasilkan bingkai sesudah dicari). Mesin memakai encoder perangkat lunak (`KONFIG.encoderPerangkatKeras: true` untuk mencoba perangkat keras), `jalankan.py` menyalakan Chrome dengan `--disable-accelerated-video-decode`, dan klip dimuat ulang otomatis bila gagal. Bila pengguna menekan "Ekspor MP4" di Chrome biasa dan klip tampil hitam: matikan "Use graphics acceleration" sementara, atau ekspor lewat `jalankan.py`.
