---
name: motion-ui-produk
description: "Video motion design bersih ala studio dari SATU file HTML (gaya prompt-motion.com): teks kinetik, UI produk (composer AI, kursor mengeklik, chat, notifikasi, toggle/slider/tab), layar HP, grafik dan angka yang menggambar diri, diagram, bentuk yang berubah wujud, partikel membentuk kata, maskot, kode/terminal diketik, momen 2D ke 3D. Tiga mode: dari nol untuk topik/produk apa pun; EDIT VIDEO MENTAH saya (talking head, vlog, rekaman HP/layar, kumpulan klip: jeda/ehm/salah ucap dipotong otomatis dari transkrip per kata, hook di depan, zoom per potongan, caption kinetik per kata, judul/label/angka/daftar di kata pemicu, B-roll, musik ber-ducking dan drop, bunyi efek, -14 LUFS, MP4 9:16/16:9/1:1, tanpa CapCut); atau memakai foto, logo, tangkapan layar saya sebagai bahan. Adegan lahir dari adegan sebelumnya, kamera satu gerak, ditulis per ketukan musik, bunyi di tiap kejadian, cek kualitas, ekspor MP4. Alur 5 tahap dua klik sampai unggah YouTube; MP4 + HTML dikirim. Pakai saat saya memanggil /motion-ui-produk (nama lama /motion-desain, /motion-edit-video, /video-edit-motion), minta motion graphics/motion design gaya prompt-motion, video peluncuran produk/aplikasi, demo UI, showreel, explainer bergaya keynote, animasi data, mengirim atau menyebut file video mentah lalu minta diedit, dipotong, dikasih caption/subtitle, dibuang jedanya, atau dibikin Reels/Shorts/TikTok, atau membalas proyek ini (gas, lanjut, setujui, full, revisi). Bukan untuk memecah video panjang jadi banyak klip (clip-video-reels)."
---

# Motion UI Produk (dulu Motion Desain): video UI/produk + motion design dari satu file HTML

Acuan: galeri **prompt-motion.com** (242 video motion graphics buatan Claude beserta prompt-nya) yang sudah dibedah: `D:\automation\Video AI\Video Refrensi\prompt-motion\bedah\` (`bagian-1.md` tipografi/bentuk/partikel/musik, `bagian-2.md` sistem prompt UI paling rinci, `bagian-3.md` Product UI + Shapes, `skill-github.md` 5 skill motion publik). Inti yang ditanam di mesin dan aturan ini: **satu ide per layar, setiap gerak punya alasan, setiap bunyi jatuh di kejadian, adegan lahir dari adegan sebelumnya, tidak ada yang terlihat seperti templat.** Yang ditiru hanya teknik; prompt, nama, logo, dan video kreator di galeri tidak disalin.

Semua ada di satu file HTML mandiri: `assets/templat.html` + mesin `assets/mesin/*.js` + huruf OFL `assets/huruf/` (Inter, Instrument Serif, Geist Mono, Big Shoulders, Bricolage Grotesque), ditanam oleh `scripts/jalankan.py rakit`. Setiap bingkai dihitung dari waktu `seek(t)` (tanpa animasi CSS/timer), jadi gambar diam, pratinjau, dan ekspor selalu sama. Per video **hanya `KONFIG`** yang ditulis.

## Isi folder
| Berkas | Isi |
|---|---|
| `assets/templat.html`, `assets/mesin/` | mesin Motion Desain 1.0: 01 dasar (pegas tertutup, easing, waktu) · 02 suara · 03 gaya · 04 teks · 05 elemen · 06 UI · 07 data · 08 bentuk/partikel/maskot/ikon · 09 media/kode · 10 ruang 3D · 11 adegan/kamera/perpindahan/caption · 12 audio · 13 ekspor · 14 cek · 15 pemutar |
| `references/mesin.md` | **API KONFIG lengkap**: adegan, elemen (40 jenis), waktu, ubah/pegas, kamera, perpindahan, gaya, audio, caption, `jalankan.py` |
| `references/gaya.md` | 7 resep gaya, peran huruf, palet, angka gerak (pegas, durasi, stagger), kamera, perpindahan, **daftar larangan** |
| `references/resep-adegan.md` | resep adegan siap pakai per kategori galeri (Product UI, Phone, Charts, Diagrams, Kinetic type, Shapes, Particles, Characters, Photos, Music, Code) |
| `references/naskah.md` | konsep satu kalimat, shot tanda tangan, **peta ketukan** (BPM → ketukan → aksi), struktur, aturan teks layar |
| `references/edit-aset.md` | foto/logo/tangkapan layar/desain sebagai bahan adegan, klip pendek di dalam film motion, warna merek, privasi |
| `references/edit/`, `scripts/edit/`, `assets/edit/` | **jalur edit video mentah** (dulu skill `motion-edit-video` / `video-edit-motion`, digabung 3 Des 2026): `references/edit/PANDUAN.md` (alur + perintah), `references/edit/` (`gaya-edit.md`, `data-edit.md` = format `edit.json`), `scripts/edit/` (`mulai`, `potong`, `waktu`, `ketukan`, `render`, `cek`, `mix`), `assets/edit/` (mesin kanvas `mesin-edit.js` + huruf). Render dari bingkai di disk lewat ffmpeg, suara asli dipertahankan, tidak dibatasi ukuran HTML |
| `references/acuan.md` | **video/gambar acuan dari saya** → bedah (`../motion-explainer/scripts/bedah_acuan.py`) → warna otomatis (`../otak-sutradara/scripts/gaya_acuan.py --mesin ui-produk`) → tabel ciri acuan ke fitur mesin → bandingkan dengan lembar acuan |
| `references/kemasan.md` | judul, deskripsi, thumbnail, unggah |
| `assets/contoh/` | contoh teruji (konfig + catatan) |
| `scripts/jalankan.py` | `rakit`, `suara`, `kata`, `transkrip`, `potong`, `ketukan`, `cek`, `kontak`, `bingkai`, `thumbnail`, `ekspor` |

**PC Windows ini**: alias `python` rusak. Selalu `C:\Users\ASUS\AppData\Local\Programs\Python\Python312\python.exe -X utf8 scripts\jalankan.py …` (Playwright memakai Chrome terpasang). ffmpeg dari `imageio_ffmpeg` (sudah ada), Whisper `faster-whisper` model `small` untuk mode edit. Cloud: `python3 scripts/jalankan.py …` (aturan cloud di `CLAUDE.md`).

## Tiga mode
| Mode | Kapan | Bahan |
|---|---|---|
| **Buat dari nol** (bawaan) | topik, produk, aplikasi, merek, angka, ide, lirik | semua digambar mesin; aset saya (logo, foto, tangkapan layar) boleh ditambahkan |
| **Edit video mentah** (`references/edit/PANDUAN.md`) | saya mengirim/menyebut video mentah sebagai isi utama (talking head, vlog, rekaman HP/layar, kumpulan klip) dan minta diedit, dipotong, diberi caption, dibuang jedanya, atau dibikin Reels/Shorts/TikTok | jalur sendiri: baca `references/edit/PANDUAN.md` lalu `references/edit/gaya-edit.md` + `data-edit.md`; setup, pratinjau, dan serah terima ikut alur 5 tahap di bawah (klik 1 = format/gaya/musik/akhir, klik 2 = setujui pratinjau). Video mentah dari `D:\automation\Prompt Motion\Video Mentah\`; proyek edit di `Hasil Video\motion-ui-produk\<tanggal> <nama>\` (dibuat `mulai.py`) |
| **Edit aset lain** | foto, logo, tangkapan layar, desain, atau klip **pendek** sebagai bahan di dalam film motion design yang dirancang (showreel, peluncuran produk, demo UI) | mesin utama: `rakit --gambar` / `--klip`, `jalankan.py potong` bila klipnya perlu dipotong. Detail `references/edit-aset.md` |
Mode ditebak dari pesan saya (video mentah sebagai isi utama = edit video mentah; film yang dirancang dengan bahan dari saya = edit aset lain); tanya hanya bila tidak jelas.

## Tim agen (sama dengan semua skill video)
Agen bersama di `D:\automation\Video AI\.claude\agents\` (`subagent_type` = nama agen); alat audio di `_bersama/audio/` (`musik.py`, `sfx.py`). Sesi utama = sutradara: dialog dengan saya, brief lengkap ke tiap agen (skill `motion-ui-produk`, folder `_kerja`, rasio + durasi + BPM, peta ketukan, keputusan setup), menggabungkan hasil, memutuskan. Agen yang tidak saling bergantung dijalankan **paralel**; agen tidak memegang alat MCP (konektor Epidemic/ElevenLabs di cloud tetap di sesi utama). Tanpa folder agen: kerjakan sendiri.
| Tahap | Agen | Tugas di motion-ui-produk | Serahan |
|---|---|---|---|
| 1–2 | `penulis-naskah` | riset produk/topik + angka bersumber, konsep satu kalimat + shot tanda tangan, **peta ketukan** (`naskah.md`), teks layar persis; narasi `Lxx | …` bila bersuara | `_kerja/naskah.md` (+ `naskah.txt` bila narasi) |
| 2, 3 | `pengisi-suara` | pemandu `jalankan.py suara … --edge`; final ElevenLabs sesudah klik 2; rekaman saya → `kata`; video mentah → `potong` | `narasi.mp3` + `kata.json` (+ `segmen.json`) |
| 2, 4 | `penyusun-video` | KONFIG dari peta ketukan (`mesin.md`, `resep-adegan.md`), `rakit`, `cek` sampai BERES | `_kerja/film.html` |
| 3 | `penata-musik` | **Epidemic utama** (120–130 BPM, drop jelas) atau musik saya (`musik.py sendiri`); `jalankan.py ketukan` → `bpm` + `musikDrop` | `_kerja/audio/musik.mp3` → `rakit --musik … --vol-musik <v>` + kredit |
| 3 | `penata-sfx` | bunyi otomatis mesin tetap jalan (klik, ketik, hitung, pop, swish, whoosh, dum); berkas hanya untuk bunyi khas dari `D:\Sound\Sound Effect` lalu Epidemic, dipasang lewat `sfxPeta`/`sfx` | `_kerja/audio/sfx/` → `rakit --sfx …` |
| 2, 4 | `pemeriksa-video` | `cek`, `kontak --ketukan` (satu bingkai per ketukan) + `--t` di setiap perpindahan, **semua dilihat**; bingkai MP4 final juga | temuan per detik → `penyusun-video` |

## Otak sutradara (bersama semua skill video, sejak 5 Des 2026)
Keputusan kreatif (hook, cerita, ritme, transisi, kamera, bunyi, QC) diambil dari skill saudara **`otak-sutradara`** (`../otak-sutradara/` di `Skill\` repo ini dan di `~/.claude/skills`), tidak disalin ke sini. Aturan dan rumus skill ini tetap menang bila bertentangan.
- **Tahap 1 (topik/konsep)**: `references/pustaka/story/cerita.md` (8 jenis hook, curiosity gap, setup → payoff), `references/pustaka/short-form/short-form.md` (hook 1 & 3 dtk, retensi, loop), `references/pustaka/visual/metafora.md` (konsep abstrak → gambar yang bergerak membuktikan).
- **Tahap 2 (naskah + storyboard)**: `references/pustaka/core/editing.md` (ritme bervariasi), `references/pustaka/motion/transisi.md` (transisi bermotivasi), `references/pustaka/audio/musik.md` + `references/pustaka/audio/sound-design.md` (ketukan, drop, hening, SFX berlapis), `references/pustaka/style/gaya-visual.md` (20 gaya + resep hasil bedah) bila memilih gaya; khusus skill ini: `references/pustaka/motion/ui-digital.md`, `references/pustaka/type/tipografi-kinetik.md`, `references/pustaka/motion/prinsip-animasi.md`. Musik: `otak-sutradara/scripts/ketukan.py <lagu> --kata <kata.json>` untuk titik potong di ketukan.
- **Sebelum pratinjau dan sebelum ekspor final**: `references/pustaka/polish/qc.md` QC-1 / QC-2 (BLOKIR/PENTING/POLES + audit anti tampilan AI), bersama agen `pemeriksa-video`.
- **Acuan visual dari saya** (video/gambar/tautan): ikuti `references/acuan.md` (bedah + warna otomatis `gaya_acuan.py`).
- **Tidak terpasang** (zip claude.ai, sesi cloud tanpa repo itu): lanjut dengan panduan skill ini saja; bedah acuan cukup dengan melihat gambar/bingkai yang saya kirim.

## 1. Alur (5 tahap, dua klik)
| Tahap | Isi | Saya |
|---|---|---|
| 1 Topik | brief/topik/aset dari saya atau 4 konsep, satu dialog setup | **klik 1** |
| 2 Peta ketukan + build | konsep + shot tanda tangan, peta ketukan, KONFIG, cek BERES, 4–8 still kunci + kontak per ketukan, pratinjau, setujui + channel | **klik 2** |
| 3 Audio | musik Epidemic/saya diselaraskan ke ketukan, narasi final bila ada | — |
| 4 Render | rakit final, cek, ekspor (blur gerak), lihat bingkai MP4, thumbnail | — |
| 5 Paket unggah | judul, deskripsi, unggah lewat `unggah-youtube`; kirim **MP4 final + HTML** | — |

Baris status di awal setiap jawaban: `Tahap 2/5 · Peta ketukan + build — <JUDUL> · topik <kategori> · 16:9 · 120 BPM · 20 dtk`.
Balasan singkat: `gas`/`lanjut` = semua Rekomendasi · `full` = semua tahap tanpa berhenti (channel Rekomendasi) · `revisi …` · `render` = langsung Tahap 4.
Pilihan lewat AskUserQuestion (maks. 4 pertanyaan, opsi pertama "(Rekomendasi)"); tanpa alat itu, menu teks bernomor. Bahasa Indonesia santai, singkat.

## Topik (berlaku untuk semua topik)
- Di Tahap 1 tentukan kategori dari `references/topik/README.md` (tulis di brief: `Topik: teknologi`), baca `references/topik/<kategori>.md`; di luar daftar → `references/topik/umum.md`. Aturan sumber/keamanan topik menang atas gaya skill ini; `categoryId` ikut topik.
- `references/topik/` adalah salinan `_bersama/topik/` (dibuat `_skills/sinkron_topik.ps1`); jangan diubah di sini.

## 2. Tahap 1 — Topik (klik 1)
1. **Tanpa brief**: tawarkan 4 konsep (judul kerja + konsep satu kalimat + shot tanda tangan + gaya). **Dengan brief/produk/URL/aset**: riset dulu (situs/landing page/README/aplikasi: copy, warna, huruf, logo, fitur nyata; angka dicek ≥ 1 sumber), lalu setup. Brief sependek "bikin video keren untuk X" tetap harus menghasilkan film kelas prompt kaya: selera ada di mesin + aturan ini, bukan di brief.
2. **Dialog setup** (satu dialog, jangan tanya yang sudah saya sebut): **Format** (`16:9 · 15–20 dtk (Rekomendasi untuk produk/showreel)` · `9:16 · 20–35 dtk Shorts/Reels` · `1:1 · 15 dtk` · `16:9 · 30–60 dtk explainer`) · **Gaya** (2 resep yang cocok dari `gaya.md`, Rekomendasi pertama + `Warna merek saya` + `Ikuti video/gambar acuan saya`) · **Audio** (`Musik Epidemic + bunyi kejadian (Rekomendasi)` · `Narasi + musik` · `Musik saya` · `Tanpa audio, kirim cue sheet`) · **Bahan** (hanya bila belum jelas: `Dari nol` · `Pakai logo/foto/tangkapan layar saya` · `Edit video mentah saya`).
   **Acuan** (sejak 5 Des 2026): bila saya mengirim/menyebut video, gambar, atau tautan sebagai acuan tampilan ("gaya seperti ini", "ikuti referensi ini"), jalankan `references/acuan.md` §1 sebelum naskah; gaya acuan menang atas resep bawaan dan pertanyaan **Gaya** tidak ditanyakan lagi.
3. **Folder proyek**: `D:\automation\Skill-Video-Editing-Rizky\Hasil Video\motion-ui-produk\<tanggal> <Judul>\_kerja\` (cloud: `Hasil Video/motion-ui-produk/<tanggal> <Judul>/` di akar repo; `Hasil Video/` tidak di-commit). Isi `_kerja\`: `naskah.md`, `konfig.js`, `aset\` (logo/foto saya), `klip\`, `audio\`, `film.html`, `kontak.jpg`, `still\`, `pratinjau.mp4`, `ekspor\`, `thumbnail\`.
4. **Masuk di tengah** ("lanjut <judul>"): tanpa `naskah.md` → Tahap 2; ada `film.html` tanpa persetujuan → pratinjau + dialog Tahap 2; disetujui tanpa `ekspor\` → Tahap 3/4; ada MP4 final → Tahap 5.

## 3. Tahap 2 — Peta ketukan + build + cek (klik 2)
Baca `references/naskah.md`, `gaya.md`, `resep-adegan.md`, `mesin.md` (+ `edit-aset.md` di mode edit).
1. **Konsep + shot tanda tangan** (satu baris masing-masing; shot tanda tangan = momen terkuat, semua adegan membangun ke sana) dan **peta ketukan**: BPM (bawaan 120), jumlah ketukan, lalu `ketukan → aksi` dengan teks layar persis. Ketukan 0–2 = hook (bingkai 0 sudah bergerak), satu teknik per birama yang lahir dari yang sebelumnya, birama penuh terakhir = momen terkuat, setengah birama akhir = judul akhir / poster (atau bingkai akhir = bingkai pertama bila `loop`).
2. **KONFIG** (`mesin.md`): adegan memakai waktu ketukan (`mulai: 'b8'`), elemen dari `resep-adegan.md`, perpindahan dari objek (banjir, ubah, iris, zoom menembus) — potong keras hanya di drop. Angka/klaim wajib `KONFIG.sumber` (atau `dataContoh: true` untuk ilustrasi yang jelas sintetis).
3. **Build**: `jalankan.py rakit _kerja/konfig.js _kerja/film.html [--gambar logo=_kerja/aset/logo.png] [--klip utama=_kerja/klip/potong.mp4 --naskah … --narasi … --kata … --potong _kerja/audio/klip/segmen.json --rapatkan 0 --mulai 0]`.
4. **Cek (wajib, ulangi sampai BERES)**: `jalankan.py cek _kerja/film.html`. SALAH: teks terpotong/zona aman > 0,4 dtk, tahan mati > 1,2 dtk, angka tanpa sumber, loop putus, LUFS di luar −14 ±1, aset hilang, galat mesin, durasi di luar target. Saran dibaca semua (pop satu bingkai, teks kecil/kontras/bertumpuk, waktu baca, celah tanpa kejadian > 2,2 dtk, kamera berbalik).
5. **Lihat sendiri**: `jalankan.py kontak _kerja/film.html _kerja/kontak.jpg --ketukan` (satu bingkai per ketukan) + `--t` di setiap perpindahan dan shot tanda tangan. Nilai jujur dengan pertanyaan di `gaya.md` §7 (layak jadi iklan diam? ada detik mati? ada yang terasa templat? teks terbaca dalam satu bingkai?). Perbaiki, rakit, cek lagi.
6. **Still + pratinjau**: 4–8 still kunci (`bingkai`) ke `_kerja/still/`; `jalankan.py ekspor _kerja/film.html _kerja/pratinjau.mp4 --blur 1`. Kirim **pratinjau.mp4 + film.html** (+ still terbaik).
7. Di chat: baris status, konsep, shot tanda tangan, peta ketukan ringkas, gaya + palet, angka cek, rencana audio (lagu Epidemic + BPM/drop, atau musik saya), perkiraan kredit ElevenLabs bila narasi.
8. **Dialog persetujuan** (satu dialog): (1) **Setujui & render (Rekomendasi)** · **Revisi adegan/teks** · **Ganti gaya** · **Ganti durasi/format**; (2) **Unggah ke channel mana?** (satu opsi per channel di `_youtube/config.json`, `default_channel` Rekomendasi) + `Jangan unggah, simpan MP4 saja`. Ini satu-satunya izin untuk kredit, unduhan Epidemic, dan unggah.

## 4. Tahap 3 — Audio
- **Musik: Epidemic pilihan utama** (tanpa vokal, 115–130 BPM, drop jelas; agen `penata-musik`), atau **musik saya** dirapikan `musik.py sendiri`. Lagu berhak cipta orang lain tidak dipakai di video yang diunggah. `jalankan.py ketukan _kerja/audio/musik.mp3` → isi `KONFIG.bpm` + `KONFIG.musikDrop: { lagu: <detik drop di lagu>, di: '<ketukan momen terbesar>' }` supaya drop mendarat di shot tanda tangan; geser adegan ke kisi ketukan lagu bila perlu. Tanpa lagu: musik sintesis `KONFIG.musik: { sintesis: 'denyut' | 'lembut', drop: 'b16' }` (cadangan, napas satu birama sebelum drop).
- **Bunyi**: otomatis dari setiap kejadian (klik kursor, ketik, angka menghitung, notifikasi, pop, swish/whoosh perpindahan, dum di banjir); ganti dengan berkas lewat `rakit --sfx DIR` + `KONFIG.sfxPeta`, tambah lewat `KONFIG.sfx`. Bunyi pelan di bawah musik; master −14 LUFS (otomatis di mesin).
- **Narasi** (jarang di gaya ini; explainer boleh): Edge pemandu → ElevenLabs final sesudah klik 2 (`jalankan.py suara`), atau rekaman saya (`kata`). Teks layar tetap sedikit; narasi tidak dibacakan ulang di layar kata per kata kecuali caption diminta.
- **Tanpa audio** (pilihan saya): film harus tetap jalan tanpa suara; kirim cue sheet (detik → musik/bunyi) di laporan.

## 5. Tahap 4 — Render
1. Rakit final dengan audio final, `cek` sampai BERES.
2. `jalankan.py ekspor _kerja/film.html "<folder video>/<Judul>.mp4" --blur 3` (blur gerak 3 subbingkai, rana 180°; `--blur 1` = cepat; `--fps 60` hanya bila diminta, render 2×). Video > 30 dtk: jalankan di latar dan sebutkan perkiraan waktunya.
3. **Lihat bingkai dari MP4 hasil**, bukan hanya dari browser (warna, teks, tidak ada bingkai hitam): ekstrak 8 bingkai dengan ffmpeg `imageio_ffmpeg` ke `_kerja/cek/` dan lihat.
4. Thumbnail (§ `kemasan.md`), salin `film.html` jadi `<Judul>.html` di akar folder video.

## 6. Tahap 5 — Paket unggah
`references/kemasan.md`: judul (3, satu dipakai), deskripsi pendek **tanpa menyebut alat/cara buat**, thumbnail `_thumbnail/otomatis.py --gaya motion-ui-produk`, tag, kategori ikut topik, lalu skill `unggah-youtube` (channel pilihan klik 2). **Kiriman ke saya: MP4 final + file HTML.** `_kerja\` dibuang setelah terunggah (kecuali mau revisi).

## 7. Aturan yang tidak boleh dilanggar
- **Satu ide per layar**; teks layar ≤ 3–4 kata per baris, tanpa titik di akhir, waktu baca ≥ kata/3 + 0,5 dtk.
- **Adegan lahir dari adegan sebelumnya** (elemen dunia `KONFIG.lapis` + `ubah`, banjir, iris dari objek, zoom menembus, match). Crossfade/pudar biasa dilarang; potong keras hanya di drop/ketukan.
- **Kamera satu gerak ber-easing per adegan**, tidak berbalik arah, tidak pernah diam total (bawaan merambat), tahan ≤ 1 dtk kecuali poster akhir.
- **Pegas tanpa memantul berlebihan** (preset `sedang`/`halus`; `lentur` hanya untuk stiker/maskot); bentuk yang memenuhi layar harus melewati keempat sudut.
- **Angka dan fitur hanya yang nyata** (sumber atau dari saya); tagline/kutipan pengguna verbatim; logo = berkas asli.
- **Larangan bawaan** (`gaya.md` §6): partikel/glow tanpa alasan, lens flare, guncangan kamera, RGB split, glassmorphism di mana-mana, gradien di UI, teks kecil di sudut ala AI, label "eyebrow", istilah animator di layar, simbol AI klise, apa pun yang terasa templat.
- **Zona aman 9:16**: tidak ada teks penting di bawah 24% dan kolom kanan 13%; 9:16 **disusun ulang**, bukan dipotong dari 16:9.
- Video, audio, dan render tidak pernah di-commit; aset kreator galeri tidak dipakai.
