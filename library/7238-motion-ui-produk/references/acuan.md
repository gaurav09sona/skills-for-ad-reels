# Acuan visual dari pengguna: gaya ikut acuan, topik tetap bebas

Sejak 5 Des 2026 (permintaan pengguna: "bisa saya kasih referensi dan langsung dapat menyesuaikan"). Pengguna boleh mengirim **video, gambar, tangkapan layar, tautan situs/reel** sebagai acuan tampilan. Yang diikuti hanya **gaya**: latar, palet, huruf, bentuk kartu, gerak, ritme, bunyi. **Topik, naskah, data, dan aset tetap dari pengguna**; isi akun acuan (logo, nama, kalimat, footage, musik) tidak disalin.

Acuan **menang atas** resep bawaan (`references/gaya.md` §1): pengguna memilih tampilan itu dengan sengaja. Tanpa acuan, pilih salah satu dari 7 resep `KONFIG.gaya` seperti biasa.

## 1. Bedah (wajib, sebelum menulis konfig)
Skrip bedah ada di skill saudara (sama-sama di `Skill\` repo dan di `~/.claude/skills`):
1. Tautan publik: `python -X utf8 ../otak-sutradara/scripts/ambil_acuan.py <url> --ke <_kerja>/acuan-unduh` (tanpa login/cookie; YouTube/IG yang menolak → minta pengguna mengunduh MP4-nya).
   Berkas lokal/gambar: `python -X utf8 -I ../motion-explainer/scripts/bedah_acuan.py <_kerja> <video/gambar ...>`
   → `_kerja/acuan/`: `lembar-*.jpg` (2 bingkai/dtk berlabel detik), `potongan-*.jpg`, `ringkasan.json` (palet 6 warna + porsi, kecerahan, saturasi, kontras, rata-rata bidikan), `gaya-acuan.md`.
2. **Terjemahkan angka otomatis**: `python -X utf8 ../otak-sutradara/scripts/gaya_acuan.py _kerja/acuan/ringkasan.json --mesin ui-produk --keluar _kerja/gaya-acuan.konfig.js` → potongan `Object.assign(KONFIG, { gaya, warna:{latar, latar2, teks, redup, garis, kartu, aksen, aksen2} })`. Tempel **di akhir** `konfig.js` (menimpa resep; elemen yang memakai `warna: 'aksen'` dll. ikut berubah).
3. **Lihat semua lembar sendiri** (Read gambar) dan isi bagian » di `gaya-acuan.md`. Angka hanya memberi warna; sisanya dibaca dari mata (tabel §2).
4. Tulis ringkasan 6–8 baris "Gaya acuan" di chat (apa yang diikuti, apa yang tidak).

## 2. Ciri acuan → fitur mesin (`references/mesin.md`)
| Ciri di acuan | Fitur mesin |
|---|---|
| terang/gelap, palet, aksen | `gaya_acuan.py` (otomatis) → `KONFIG.gaya` + `KONFIG.warna`; koreksi tangan bila aksen salah pilih (mis. warna kulit di foto terbaca sebagai aksen) |
| huruf judul serif/sans/kondensasi/bulat | `KONFIG.huruf: { tampil, ui, serif, mono }` → `'Inter'` · `'Serif'` (Instrument Serif) · `'Mono'` (Geist Mono) · `'Kondensasi'` (Big Shoulders) · `'Bricolage'`; tracking/berat lewat `berat`, `tracking`, `beratAksen` |
| judul tipis-tebal, kata miring serif di ekor, stabilo | markah `*aksen*` · `_ekor serif_` · `[stabilo]`, `gradienAksen`, `beratAksen` |
| latar polos / titik / grid / gradasi | `KONFIG.latar: { jenis, warna }` (§8 mesin) |
| kartu bersudut bulat berbayang, kaca buram, garis tipis | `kartu`, `jendela`, `peramban`, `hp` + warna `kartu`/`kartuGaris`; bayangan ikut resep (`studio`/`editorial` lebih lembut) |
| kursor mengeklik, composer AI, chat, notifikasi | `kursor` (§5 mesin), `isian` + `papanKetik` (composer AI), `chat`, `notif` (`references/resep-adegan.md`) |
| gerak pegas tegas vs larut lembut | `references/gaya.md` §3 (pegas, stagger, ketik); jangan memantul bila acuan tenang |
| perpindahan (zoom tembus, iris, sapu, banjir warna) | `masuk` adegan berikut (§6 mesin): `zoom`/`iris`/`banjir`/`larut`/…; elemen dunia `KONFIG.lapis` yang berubah (`ubah`) lintas adegan |
| layar miring 3D / pisah lapisan, tilt-shift | ruang 3D `miring` + `pisah` (§5 mesin), `lensa` (§6) |
| ritme (rata-rata bidikan `ringkasan.json`) | panjang adegan ± rata bidikan acuan; tulis di ketukan musik (`'b12'`) |
| bunyi (klik, whoosh, pop, ketik) | bunyi otomatis per kejadian + Epidemic senada (bukan audio acuan) |
| elemen unik yang tidak ada | gabungkan elemen yang ada (`ubah` bentuk, `bentuk`, `ikon`); bila dipakai berulang di beberapa video, baru tambahkan ke mesin + `references/mesin.md` |

## 3. Membangun dan membandingkan
1. Storyboard tetap dari topik pengguna; pilih elemen yang menunjukkan isi topik **dengan bahasa visual acuan**.
2. `rakit` → `cek` BERES → `kontak` → bandingkan **berdampingan** dengan `acuan/lembar-*.jpg` (latar, huruf, kartu, kepadatan, warna, ritme). Perbaiki sampai sekilas terasa satu keluarga, baru pratinjau.
3. Pesan Tahap 2 menyebut: yang diikuti, yang sengaja tidak ditiru, dan yang belum bisa sama (dengan alasan).

Diuji 5 Des 2026: reel terang (earn.edits) → `gaya: 'terang'`, latar lavender pucat, aksen merah muda pada contoh `showreel`, cek BERES.

## 4. Jangan
- Jangan menyalin logo/watermark/nama/kalimat iklan/footage/musik acuan; buat ulang gayanya.
- Jangan mengorbankan kontras teks dan zona aman demi kemiripan (`cek` kontras tetap berlaku).
- Acuan satu video tidak otomatis berlaku untuk video berikutnya; tanya "pakai gaya acuan yang sama?" (tersimpan di `_kerja/acuan/` video lama).
