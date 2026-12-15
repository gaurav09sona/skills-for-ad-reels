---
name: render-ekspor
description: Render dan ekspor video untuk YouTube, TikTok, dan Reels. Preset resolusi, fps, CRF, bitrate, dan audio yang masuk akal per platform. Pakai saat pengguna minta ekspor video untuk diunggah, tanya setelan render, atau hasil render terlalu besar atau pecah.
---

# Render dan Ekspor

Pilih preset dari tujuan unggah, bukan dari kebiasaan. Tiap platform punya kanvas, fps, dan batas yang berbeda. Preset di bawah memakai encoder dan filter yang sama dengan yang teruji di TESTED.md repo ai-video-editing, tapi tiap preset belum dijalankan ujung ke ujung sebagai satu perintah. Uji satu kali di videomu sebelum memakai untuk video final.

## 1. YouTube landscape

Kanvas 1920x1080, 30 atau 60 fps, h264 kualitas tinggi:

```bash
ffmpeg -i mentah.mp4 -vf scale=1920:1080 -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18 -preset slow -r 30 -c:a aac -b:a 320k -ar 48000 -movflags +faststart youtube.mp4
```

Pertahankan fps sumber bila sumber 60 fps, ganti `-r 30` menjadi `-r 60`. CRF 18 memberi kualitas tinggi dengan ukuran berkas yang masih wajar. Untuk video panjang di atas 30 menit, CRF 20 menghemat ukuran tanpa penurunan yang terlihat di YouTube.

## 2. TikTok dan Reels vertikal

Kanvas wajib 1080x1920, 30 atau 60 fps, h264:

```bash
ffmpeg -i mentah.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18 -preset slow -c:a aac -b:a 320k -ar 48000 -movflags +faststart tiktok.mp4
```

Pertahankan fps sumber, 60 bila sumber 60. Audio dinormalisasi ke -14 LUFS dulu, lihat skill `color-audio`. Teks dijaga minimal 150 piksel dari tepi bawah dan 120 piksel dari tepi kanan pada kanvas 1080x1920, karena di sana ada tombol dan caption bawaan TikTok.

Bila sumber sudah 9:16, lewati scale dan crop, langsung encode dari sumbernya.

## 3. YouTube Shorts

Sama dengan preset TikTok, kanvas 1080x1920 dan CRF 18. Bedanya hanya durasi: Shorts maksimal 60 detik untuk format lama dan 3 menit untuk format baru. Potong dulu dengan skill `ffmpeg-dasar` bila video lebih panjang.

## 4. Tabel preset

| Tujuan | Kanvas | fps | Video | Audio |
|---|---|---|---|---|
| YouTube landscape | 1920x1080 | 30 atau 60 | h264, CRF 18, preset slow | aac 320k, 48 kHz |
| TikTok | 1080x1920 | 30 atau 60 | h264, CRF 18, preset slow | aac 320k, 48 kHz |
| Reels | 1080x1920 | 30 atau 60 | h264, CRF 18, preset slow | aac 320k, 48 kHz |
| Shorts | 1080x1920 | 30 atau 60 | h264, CRF 18, preset slow | aac 320k, 48 kHz |
| Arsip kualitas tinggi | Resolusi sumber | fps sumber | h264, CRF 16, preset slow | aac 320k, 48 kHz |
| Hemat ukuran | 1280x720 | 30 | h264, CRF 28, preset veryfast | aac 96k, 48 kHz |

Preset hemat ukuran teruji nyata di repo ini. Dari sumber 297227 byte, hasil CRF 28 di 1280x720 adalah 224470 byte, sekitar 24 persen lebih kecil.

## 5. Aturan CRF dan preset

- CRF lebih kecil berarti kualitas lebih tinggi dan berkas lebih besar. Selisih CRF 6 kira-kira setengah atau dua kali ukuran berkas.
- Preset `slow` memberi kualitas lebih baik dari `veryfast` pada CRF yang sama, tapi render lebih lama. Untuk video final pakai `slow`, untuk draf pakai `veryfast`.
- `-movflags +faststart` memindah metadata ke awal berkas supaya video bisa mulai diputar sebelum unduhan selesai. Selalu pakai untuk video yang diunggah.
- `-pix_fmt yuv420p` wajib untuk kompatibilitas pemutar. Tanpa ini, sebagian pemutar dan platform menolak berkas.

## 6. Periksa hasil render

Setelah render, periksa tiga hal sebelum mengunggah:

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration,size -of default=noprint_wrappers=1 hasil.mp4
ffmpeg -v error -i hasil.mp4 -f null -
```

Perintah pertama memastikan resolusi, fps, durasi, dan ukuran sesuai preset. Perintah kedua memastikan berkas bisa di-decode penuh tanpa rusak. Bila decode gagal, render ulang dari sumber, jangan perbaiki berkas rusak.
