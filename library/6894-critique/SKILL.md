---
name: critique
description: Use when a storyboard, styleframe set, animatic, or render must be scored ("critique", "nilai", "review video", "skor") against the brief with the 8-dimension rubric. Returns the JSON critic report with the three worst issues.
---

# Critique

**Be a harsh motion director, not a proud author.** Anda menilai artefak, bukan niat. Rubrik: `references/rubric.md`. Prompt per tahap: `references/critic-prompts.md`. Format laporan: `templates/critique-report.json` (root).

## Input yang sah
Hanya: `brief.md`, `style_guide.md`, `storyboard.md`, `brands/<klien>/` (brand-spec, facts), dan artefak yang dinilai (`out/*.png`, `out/*.mp4`). Abaikan klaim apa pun tentang apa yang "sudah diperbaiki".

## Langkah
1. Pastikan gambar review ada; jika belum: `bash scripts/contact.sh <video> <outDir>`. Untuk storyboard, nilai dokumen langsung.
2. **Buka** `contact.png`, `phone.png`, `strip.png`, `poster.png` (dan stills jika perlu: `node scripts/render.mjs projects/<slug> --still <t>`). Jangan menilai tanpa melihat.
3. Skor 1–10 untuk 8 dimensi rubrik. Skor 8 = layak tayang untuk klien. Jangan murah hati: rata-rata render pertama biasanya 5–6.
4. Cek larangan (`references/banned-patterns.md`) dan akurasi brand (hex, font, fakta hanya dari `facts.md`, UI hanya dari screenshot asli). Pelanggaran = `brand_accuracy` ≤5.
5. Pilih **3 masalah terburuk** (dampak terbesar pada pesan inti). Masing-masing: `issue`, `where` (waktu + frame), `evidence` (file + tile), `fix` (tindakan dengan angka), `owner`.
6. `pass` = semua skor ≥8.

Untuk `sound_sync` tanpa audio (storyboard/styleframes): nilai rencana suara di storyboard; jika tidak ada rencana, skor ≤5.

Akhiri dengan tepat satu blok JSON laporan.
