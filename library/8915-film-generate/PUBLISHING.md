# Panduan Publikasi ke GitHub

Gunakan checklist berikut untuk mempublikasikan repositori ini menjadi open-source di GitHub:

1. [ ] **Buat Repositori Baru:** Buat repositori baru di akun GitHub Anda. Jangan inisialisasi dengan file `README`, `.gitignore`, atau `LICENSE` karena file-file tersebut sudah ada.
2. [ ] **Ganti Placeholders:** Cari dan ganti setiap teks placeholder seperti `<OWNER>/<REPO>` (di dalam `README.md`, `README.en.md`, dan `.github/ISSUE_TEMPLATE/config.yml`), `@<OWNER>` (di `.github/CODEOWNERS`), serta username pendanaan (di `.github/FUNDING.yml`) dengan username dan nama repository Anda yang asli.
3. [ ] **Push Kode:** Jalankan `git push` untuk mengirim seluruh file repositori lokal ini ke repositori GitHub yang baru dibuat.
4. [ ] **Aktifkan Actions:** Buka tab **Actions** di halaman GitHub repositori Anda, lalu klik persetujuan untuk mengaktifkan alur kerja (workflows).
5. [ ] **Verifikasi Docs Check:** Pastikan workflow `docs-check` berjalan dan muncul dengan status hijau (Passed). Ini menandakan bahwa tidak ada link rusak di dokumentasi.
6. [ ] **Push Tag v1.0:** Jalankan `git push origin v1.0` agar tag rilis muncul di GitHub.
7. [ ] **Buat GitHub Release (Opsional):** Di bagian **Releases**, pilih tag `v1.0`, isi judul `Complex Film Director v1.0`, dan salin isi `RELEASE_NOTES.md` ke body rilis.
8. [ ] **Upload Social Preview:** Buka **Settings** → **General** → **Social preview**, lalu upload `assets/banner.png`.
9. [ ] **Tambahkan Topics/Tags (Opsional):** Klik ikon roda gigi (Settings) di bagian "About" pada halaman utama repositori Anda, lalu tambahkan tag yang relevan agar mudah dicari (contoh: `ai`, `film-director`, `prompt-engineering`, `chatgpt`, `claude`).
