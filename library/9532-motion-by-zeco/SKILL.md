---
name: motion-by-zeco
description: Buat atau revisi aset footage animasi lepas pakai untuk editing dan compositing, termasuk bentuk 2D/3D, benda, ikon, ornamen event, motion graphics, HUD, VFX, overlay, logo reveal, stinger dan transisi. Gunakan untuk permintaan Motion by Zeco atau ekspor aset animasi MOV transparan 1:1. Untuk cerita berbasis akting dan dialog karakter, pilih cinematic-blocky-animation.
---

# Motion by Zeco

Buat aset yang langsung bisa ditumpuk di atas video lain. Pusatkan aksi pada bentuk, benda, simbol atau efek yang diminta. Ambil kualitas gerak dan pencahayaan Cinematic Blocky Animation dari bentuk membulat, material yang terbaca, sorot cahaya terarah, kamera mengikuti aksi dan reaksi yang tepat waktu. Sesuaikan bahasa visual dengan bidang dan acaranya. Biarkan karakter, lingkungan, teks, logo dan ajakan hanya muncul bila diperlukan brief.

## Kontrak hasil

- Ikuti spesifikasi pengguna. Default satu aset per **QuickTime MOV ProRes 4444 dengan alpha**, 1080 × 1080 piksel persegi, 30 fps konstan, 3 detik. Gunakan straight alpha untuk sumber PNG. Pertahankan warna sRGB pada alur bawaan. Jangan hilangkan alpha saat encoding.
- Pakai latar transparan sebenarnya. Simpan latar uji, grid, matte warna, watermark dan papan presentasi di luar master. Aset cincin, bingkai dan ornamen punya ruang dalam transparan untuk isi editor.
- **Default tanpa suara** untuk seluruh hasil. Ekspor master dan pratinjau tanpa trek audio. Jangan buat atau sertakan SFX, musik, voice-over, WAV, maupun pemutar audio dalam sumber kecuali pengguna secara eksplisit meminta suara. Saat mengekspor video gunakan -an dan pastikan FFprobe mendeteksi nol trek audio.
- Simpan sumber yang dapat diedit beserta nilai warna, ukuran, durasi dan seed bila ada. Untuk satu paket, samakan skala, titik jangkar dan gaya material antaraset. Tawarkan master, pratinjau dan sumber dengan tautan yang jelas.

## Rancang satu aksi yang mudah dibaca

1. Tentukan kegunaan di timeline. Untuk kemunculan tunggal, rancang masuk, momen bentuk jelas, lalu keluar. Untuk putaran mulus, sampel waktu `i/N` tanpa mengulang frame awal di akhir. Untuk transisi, tetapkan frame penutup layar dan titik potong. Lihat [arah visual per bidang dan gerak](references/design.md) untuk memilih motif, gerak dan perlakuan cahaya.
2. Pilih Blender untuk volume, rotasi, material, pita dan partikel yang saling menutupi. Gunakan bentuk vektor, sprite, Three.js atau Remotion untuk grafis layar dan gerak parametrik sesuai kebutuhan. Buat bentuk dan koreografi baru untuk brief baru. Gunakan contoh bawaan sebagai titik awal bila relevan.
3. Pertahankan titik jangkar dan ruang aman sekitar 6–10% sampai puncak overshoot, termasuk blur, bayangan dan pendar. Pakai pergerakan kamera ketika memperjelas volume. Untuk elemen UI yang akan dilacak editor, jaga kamera stabil. Render pose ekstrem, pose paling jelas dan beberapa frame gerak cepat sebelum render penuh.
4. Aktifkan Film Transparent di Blender, simpan PNG RGBA 8 atau 16 bit. Di renderer lain pastikan canvas RGBA dibersihkan dengan alpha nol dan hasil akhir PNG straight. Gunakan cahaya lingkungan untuk refleksi tanpa memperlihatkan dunia. Beri glow lapisan alpha yang meluruh, pertahankan warna di tepi, dan cek apakah pendar masih terlihat setelah komposit. Tangani konversi premultiplied ke straight sekali saja.
5. Ikuti [perintah produksi dan pemeriksaan](references/export.md). Tinjau master yang sudah didekode pada latar gelap dan terang. Cek bentuk, batas bingkai, kontak, kedipan, jejak warna dan kelancaran temporal. Untuk loop, lihat sambungannya dua putaran. Perbaiki sumber jika cek gagal dan ekspor ulang ke nama baru. Laporkan ukuran, durasi, fps, format, hasil pemeriksaan alpha serta batasan yang masih ada.

