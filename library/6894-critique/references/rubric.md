# Rubrik Critic (8 dimensi, skor 1–10)

Skor 8 = layak tayang untuk klien. `pass` hanya jika **semua** ≥8.

| Kunci | Dimensi | 4 | 6 | 8 | 10 |
|---|---|---|---|---|---|
| `hook_2s` | Hook di 2 detik pertama | frame awal kosong/lambat; tidak ada alasan menonton | ada gerak, tapi generik atau pesan belum muncul | pattern-interrupt jelas; frame 0 kuat sebagai thumbnail | tidak bisa berhenti menonton; hook langsung membawa pesan inti |
| `readability_phone` | Keterbacaan di 360 px (`phone.png`) | teks penting tak terbaca atau terpotong | terbaca tapi terlalu singkat tampil / terlalu kecil | setiap frasa penting terbaca, di dalam safe margin 96 px | hierarki tipe membuat pesan terbaca sekali lihat, bahkan tanpa suara |
| `motion_quality` | Kualitas gerak (`strip.png`) | linear/kaku, jitter, flash frame | easing benar tapi seragam; overshoot salah tempat | satu hero per shot, sekunder menunggu 100–200 ms, spring sesuai kelas | gerak terasa fisik dan disengaja di setiap frame |
| `variety` | Variasi (`contact.png`) | tile berulang/identik | variasi ada tapi acak | perubahan bermakna sesuai kepadatan format (1–2 s short-form) | setiap beat baru tetapi satu bahasa visual |
| `brand_accuracy` | Akurasi brand | warna/font salah, UI/fakta rekaan | brand benar tapi ada larangan dilanggar | hex, font, UI asli, fakta dari `facts.md` semua benar | terasa milik brand ini dan tidak bisa ditukar ke brand lain |
| `sound_sync` | Sinkron suara | audio tidak terkait visual | hit kebanyakan cocok, beberapa meleset | setiap hit 1 frame setelah event, transisi besar di downbeat | suara dan gambar terasa satu instrumen |
| `hierarchy` | Hierarki | semua elemen berteriak bersamaan | fokus kadang ambigu | satu titik fokus per momen, aksen hanya untuk keputusan | mata dipandu tanpa usaha dari awal sampai CTA |
| `rhythm` | Ritme | monoton atau kacau | ritme ada tapi rata, tanpa napas | mengikuti beat grid, ada satu momen hampir diam | pacing membangun dan melepas ketegangan seperti musik |

Skor ganjil (5, 7, 9) = di antara dua deskripsi.

## Penalti wajib
- Pelanggaran `references/banned-patterns.md` tanpa izin brief → dimensi terkait ≤5.
- Angka/klaim di layar yang tidak ada di `facts.md` → `brand_accuracy` ≤3.
- Frame 0 dengan kata setengah masuk → `hook_2s` ≤5.
