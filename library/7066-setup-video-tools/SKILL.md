---
name: setup-video-tools
description: Pasang semua alat yang diperlukan untuk edit video talking head (Node.js, FFmpeg, Python, Remotion, faster-whisper, MoviePy) dan salin engine ke folder ~/video-studio. Guna bila pengguna minta "setup", "install", atau bila skill talking-head-edit gagal sebab alat tiada.
---

# Setup alat video

Tujuan: sediakan `~/video-studio` (Windows: `%USERPROFILE%\video-studio`) yang mengandungi engine
(`edit.py`, projek Remotion) beserta semua dependency.

## Langkah

1. Kesan sistem operasi.
2. Jalankan skrip yang sesuai dari folder skill ini (`scripts/`). Engine sumber berada di `../../engine`
   relatif kepada folder skill ini.
   - **Windows** (PowerShell):
     ```
     powershell -ExecutionPolicy Bypass -File "<folder skill>/scripts/setup-windows.ps1"
     ```
     Skrip guna `winget` untuk pasang Node.js LTS, FFmpeg (Gyan) dan Python 3.12 jika belum ada.
     Windows mungkin minta kebenaran admin (UAC) — beritahu pengguna untuk klik "Yes".
   - **macOS / Linux / cloud**:
     ```
     bash "<folder skill>/scripts/setup-unix.sh"
     ```
3. Jika winget baru pasang Node/FFmpeg/Python, PATH dalam sesi semasa mungkin belum dikemas kini.
   Jika arahan seterusnya gagal dengan "not recognized", minta pengguna tutup dan buka semula
   Claude Code, kemudian jalankan skrip sekali lagi (ia akan langkau apa yang dah ada).
4. Sahkan:
   - `node --version`, `ffmpeg -version`
   - `~/video-studio/.venv` (Windows: `.venv\Scripts\python.exe`) boleh `import faster_whisper`
5. Laporkan ringkas apa yang dipasang dan lokasi engine.

## Nota

- Kali pertama transkrip, model Whisper `small` (~460MB) akan dimuat turun automatik.
- Remotion percuma untuk individu dan syarikat ≤3 orang; syarikat lebih besar perlukan lesen
  syarikat (remotion.dev/license). Sebut perkara ini sekali jika pengguna guna untuk bisnes.
- Jalankan semula skrip ini selepas `/plugin marketplace update` untuk salin engine versi terbaru.
