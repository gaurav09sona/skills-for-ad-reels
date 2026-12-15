# Prompt Critic per Tahap

Orchestrator memakai teks ini apa adanya saat men-spawn `critic` baru. Ganti `{slug}`. **Jangan tambahkan** apa pun tentang ronde sebelumnya atau perbaikan builder.

## Storyboard (Gate 1)
> Nilai storyboard `projects/{slug}/storyboard.md` terhadap `projects/{slug}/brief.md`, `projects/{slug}/style_guide.md`, dan `brands/<klien>/`. Belum ada render. Fokus: apakah hook 2 detik kuat, apakah setiap perubahan jatuh di beat grid (`beats.json`), apakah tiga signature moments bisa dideskripsikan tanpa nama efek, apakah ada larangan yang dilanggar, apakah semua teks layar & angka ada di `facts.md`. Ronde: {n}. Jangan baca ledger.md, README proyek, atau laporan agent lain.

## Styleframes (Gate 2)
> Nilai `projects/{slug}/out/styleframes.png` (satu still per shot) terhadap brief, style guide, storyboard, dan brand. Fokus: komposisi, hierarki, keterbacaan di 360 px, akurasi warna/font, kekuatan frame 0 sebagai poster. Gerak dan suara belum ada — nilai `motion_quality`, `sound_sync`, `rhythm` dari rencana di storyboard. Ronde: {n}. Jangan baca ledger.md, README proyek, atau laporan agent lain.

## Render (critique loop)
> Nilai `projects/{slug}/out/final.mp4` lewat `contact.png`, `strip.png`, `phone.png`, `poster.png` di `projects/{slug}/out/` terhadap brief, style guide, storyboard, dan brand. Buat gambar review yang belum ada dengan `bash scripts/contact.sh`. Render still di waktu mencurigakan bila perlu. Kamu belum pernah melihat proyek ini; nilai hanya apa yang terlihat dan terdengar. Ronde: {n}. Jangan baca ledger.md, README proyek, atau laporan agent lain.

## Verifikasi item (ronde ≥2)
Tambahkan ke prompt render, tanpa menyebut bahwa item sudah diperbaiki:
> Periksa juga secara khusus lokasi berikut dan nilai apa adanya: {daftar `where` dari ronde sebelumnya, tanpa `issue`/`fix`}.
