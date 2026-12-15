# edit.json: format lengkap

Satu file per proyek (`<proyek>/edit.json` (`Hasil Video/motion-ui-produk/<tanggal> <nama>/`)). Semua waktu grafis, kamera, dan transisi memakai **detik video hasil** (sesudah dipotong), ambil dari `python waktu.py PROYEK` atau `kata.json`. Waktu di `potong` memakai **detik video mentah** (dari `transkrip.txt`).

## Daftar isi
1. Kerangka
2. potong
3. footage dan kamera
4. caption dan tekan
5. grafis (12 jenis)
6. transisi
7. suara, musik, bunyi
8. Contoh lengkap

## 1. Kerangka

```json
{
 "judul": "Judul video (jadi nama file final)",
 "format": {"w": 1080, "h": 1920, "fps": 30},
 "gaya": "punchy",
 "warna": {"aksen": "#ffd60a"},
 "potong": {...},
 "footage": {...},
 "kamera": [...],
 "caption": {...},
 "tekan": ["kata", "penting"],
 "grafis": [...],
 "transisi": [...],
 "suara": {...}, "musik": {...},
 "progres": false,
 "tambah": 1.2,
 "blur": 1
}
```

| kunci | arti |
|---|---|
| format | 9:16 `1080x1920`, 16:9 `1920x1080`, 1:1 `1080x1080`, 4:5 `1080x1350`. fps 30 (atau 60 untuk gerak cepat, render 2x lebih lama) |
| gaya | `punchy`, `minimal`, `keynote`, `poster`, `montase` (lihat `gaya-edit.md`) |
| warna | timpa palet gaya: `latar`, `teks`, `aksen`, `aksen2`, `gelap`. Pakai warna merek pengguna kalau ada |
| gaya_ubah | timpa nilai gaya lain, mis. `{"zoom_potong": [1, 1.08], "vinyet": 0, "sfx": 0.5}` |
| huruf | timpa keluarga huruf: `{"tampil": "Outfit"}`. Tersedia: Inter, BigShoulders, Bricolage, Outfit, InstrumentSerif (miring), GeistMono |
| progres | garis kemajuan tipis di atas |
| tambah | detik tambahan sesudah footage habis (untuk kartu penutup) |
| blur | subbingkai motion blur per bingkai final (1 = mati, 2 = halus, 3–4 untuk banyak gerak cepat; render naik sebanding) |

## 2. potong

```json
"potong": {
 "segmen": [
   {"s": "a", "dari": 25.8, "sampai": 29.4},
   {"s": "a", "dari": 0, "sampai": 25.8},
   {"s": "b", "dari": 2, "sampai": 6, "tanpa_kata": true, "fokus_x": 0.3}
 ],
 "jeda_maks": 0.4, "sisa_jeda": 0.16,
 "buang_kata": ["eh", "ehm", "em", "hmm", "anu"],
 "buang": [["a", 12.3, 15.8]]
}
```
- `segmen` dipakai berurutan. **Urutan boleh diubah** untuk memindah kalimat terkuat ke depan (hook). Tanpa `segmen`: semua sumber bersuara, utuh.
- Di dalam segmen, jeda antar-kata > `jeda_maks` dipotong dan disisakan `sisa_jeda`. Naikkan `jeda_maks` (0.6–0.8) untuk tempo santai; turunkan (0.25) untuk tempo cepat.
- `buang`: kalimat salah ucap, ulangan take, kata kasar. Pilih take terakhir yang utuh kalau pengguna mengulang kalimat.
- `tanpa_kata`: ambil potongan utuh tanpa melihat transkrip (footage tanpa bicara).
- `fokus_x`/`fokus_y` (0–1): titik tengah pemotongan kalau rasio sumber beda dari format (landscape → 9:16). Lihat `kontak_<id>.jpg` untuk letak wajah.
- Cek dulu dengan `potong.py PROYEK --rencana` sebelum mengekstrak.

## 3. footage dan kamera

```json
"footage": {"tata": "penuh", "fokus_x": 0.5, "fokus_y": 0.42, "zoom": 1.0, "kotak": [0.06, 0.08, 0.88, 0.66]},
"zoom_potong": true,
"kamera": [{"t": 4.2, "zoom": 1.25, "fx": 0.5, "fy": 0.35}, {"t": 6.0, "zoom": 1.0}]
```
- `tata`: `penuh` (memenuhi layar) atau `kartu` (kartu bersudut bulat di atas latar; bawaan gaya keynote). `kotak` = posisi kartu manual [x, y, w, h] pecahan layar.
- Zoom otomatis: tiap titik potong berganti level zoom (`zoom_potong` gaya, mis. 1.0 ↔ 1.13) supaya jump cut terasa disengaja; kata di `tekan` mendorong kamera masuk sedikit. `"zoom_potong": false` mematikan.
- `kamera`: dorongan manual, pegas halus ke target (`zoom` dikalikan dengan zoom otomatis, `fx`/`fy` titik fokus).

## 4. caption dan tekan

```json
"caption": {"gaya": "kata", "posisi": 0.70, "maks_kata": 3, "ukuran": 0.083, "huruf_besar": true},
"tekan": ["gratis", "rahasia", "90"]
```
- `gaya`: `kata` (1–3 kata besar, muncul per kata dengan pegas, kata aktif berwarna aksen), `baris` (satu baris kalimat, kata yang belum diucap redup), `karaoke` (baris di pil gelap, kata aktif dalam kotak aksen), `tidak`.
- `posisi` = tinggi tengah caption (pecahan layar). Jauhkan dari wajah dan dari grafis.
- `tekan`: kata kunci (huruf kecil, tanpa tanda baca). Berwarna `aksen2`, memicu dorongan zoom dan bunyi pop. Maksimal satu per kalimat.
- Caption otomatis tersembunyi saat `kartu`/`penutup` menutup layar, atau saat grafis punya `"sembunyikan_caption": true`.

## 5. grafis

Setiap item: `jenis`, `t` (mulai), `sampai`, opsional `id`, `sfx: false`. Posisi `x`, `y` pecahan layar (0–1), `ukuran` pecahan sisi pendek. Teks mendukung `*aksen*`.

| jenis | kunci | catatan |
|---|---|---|
| `judul` | teks, posisi (`atas`/`tengah`/`bawah`) atau y, ukuran, latar, rata (`kiri`) | hook di 1,5 dtk pertama; kata naik dari garis masker bergiliran |
| `kartu` | teks, sub, warna, aksen (true = warna aksen), x, y (titik asal flood), gambar, lebar_gambar | layar penuh: lingkaran flood melewati keempat sudut ±0,36 dtk lalu menyusut kembali ke footage. Satu ide besar |
| `label` | teks, x, y, aksen, panah [px, py], ukuran | pil kecil, opsional garis penunjuk ke titik |
| `stiker` | teks, x, y, sudut, latar, warna, ukuran | lencana miring yang meletup (overshoot besar). Untuk reaksi |
| `angka` | dari, ke, awalan, akhiran, desimal, label, lama, x, y, ukuran, latar | penghitung naik + tik + ding. **Hanya angka yang diucapkan atau diberikan pengguna** |
| `daftar` | isi [...], waktu [...], jeda, judul, x, y, lebar, ukuran | butir dicentang satu per satu; samakan `waktu` dengan saat tiap butir diucapkan |
| `gambar` | file (relatif ke folder proyek), x, y, lebar, sudut, sudut_bulat, bayangan | logo, tangkapan layar, foto produk |
| `broll` | klip (id sumber), dari (detik sumber), tata (`penuh`/`pip`/`atas`/`bawah`), x, y, lebar, rasio, sudut, fokus_x, suara, suara_db | bingkainya diekstrak `potong.py`; jalankan ulang `potong.py` setiap B-roll berubah |
| `sorot` | x, y, r | cincin perhatian di satu titik footage |
| `penutup` | teks, sub, gambar, warna | flood ke kartu akhir sampai video habis; pakai bersama `tambah` |

## 6. transisi

```json
"transisi": [{"t": 10.13, "jenis": "whip"}, {"t": 12.53, "jenis": "zoom"}, {"t": 15.0, "jenis": "kilat"}]
```
Pasang tepat di titik potong (`waktu.py` mencetaknya). `whip` = sapuan horizontal berjejak, `zoom` = hentakan zoom, `kilat` = kilatan putih singkat. Maksimal satu tiap ±4 dtk; sisanya cukup jump cut + ganti zoom.

## 7. suara, musik, bunyi

```json
"suara": {"bersihkan": true, "volume_db": 0},
"musik": {"file": "musik/lagu.mp3", "mulai": 0, "drop_lagu": 42.1, "drop_di": 6.0, "volume_db": 0, "duck_db": -10, "masuk": 0.4, "keluar": 1.5},
"sfx_volume_db": 0,
"sfx_tambahan": [{"t": 3.2, "jenis": "riser", "gain": 0.6}, {"t": 5.0, "file": "musik/klik.wav"}],
"sfx_tekan": true,
"sfx": false
```
- Suara utama: highpass 80 Hz, pengurang desis ringan, kompresi ringan. `bersihkan: false` kalau audionya sudah bagus.
- Musik dinormalkan ke ±-21 dBFS lalu turun `duck_db` saat ada suara bicara; fade masuk/keluar. `ketukan.py LAGU` memberi BPM, ketukan, dan `drop` untuk `drop_lagu`.
- Bunyi efek dibuat otomatis dari grafis (judul whoosh, label pop, kartu whoosh + hit, angka tik + ding, daftar klik, transisi whoosh, kata tekan pop) dan ditaruh di **puncak terukurnya**. Jenis sintesis: `pop`, `klik`, `tik`, `whoosh`, `swish`, `riser`, `hit`, `ding`. `sfx: false` mematikan semuanya; `"sfx": false` di satu grafis mematikan bunyinya saja.
- Hasil akhir loudnorm dua lintasan ke -14 LUFS, true peak -2 dBTP; `cek.py` mengukur ulang dari MP4.

## 8. Contoh lengkap (talking head 9:16, gaya punchy)

```json
{
 "judul": "Tiga aturan edit premium",
 "format": {"w": 1080, "h": 1920, "fps": 30},
 "gaya": "punchy",
 "potong": {"segmen": [{"s": "a", "dari": 0, "sampai": 33.7}]},
 "footage": {"fokus_x": 0.5, "fokus_y": 0.4},
 "tekan": ["premium", "silence", "beat"],
 "progres": true, "tambah": 1.2, "blur": 2,
 "grafis": [
  {"jenis": "judul", "t": 0.0, "sampai": 2.1, "teks": "You edit the *hard way*", "posisi": "atas"},
  {"jenis": "kartu", "t": 2.15, "sampai": 4.55, "teks": "3 *rules*", "sub": "for a premium edit", "aksen": true},
  {"jenis": "label", "t": 4.62, "sampai": 5.3, "teks": "RULE 01", "y": 0.2, "aksen": true},
  {"jenis": "broll", "t": 6.45, "sampai": 7.65, "klip": "b", "dari": 1.0, "tata": "penuh"},
  {"jenis": "stiker", "t": 6.9, "sampai": 7.6, "teks": "SKIP!", "x": 0.68, "y": 0.3},
  {"jenis": "broll", "t": 8.4, "sampai": 9.9, "klip": "b", "dari": 3.0, "tata": "pip", "x": 0.7, "y": 0.27, "lebar": 0.4, "sudut": 4},
  {"jenis": "angka", "t": 13.35, "sampai": 15.9, "ke": 90, "akhiran": "%", "label": "stay to the end", "y": 0.3},
  {"jenis": "penutup", "t": 16.0, "teks": "Follow for *part 2*", "sub": "@akunkamu"}
 ],
 "transisi": [{"t": 10.13, "jenis": "whip"}, {"t": 12.53, "jenis": "zoom"}],
 "musik": {"file": "musik/beat120.wav", "drop_lagu": 8.23, "drop_di": 4.6}
}
```
