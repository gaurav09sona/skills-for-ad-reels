## 500+ Prompt Siap Pakai — Bank Prompt Karakter

> File ini adalah pusat referensi prompt karakter. Prompt di sini dikelompokkan berdasarkan kebutuhan spesifik.
> Gunakan bersama `modules/02-character-design.md` untuk pipeline lengkap.

---

## Daftar Isi

- [Prompt Generasi Karakter Dasar](#prompt-generasi-karakter-dasar)
- [Prompt Multi-Karakter & Grup](#prompt-multi-karakter--grup)
- [Prompt Age Progression](#prompt-age-progression)
- [Prompt Ekspresi & Emosi](#prompt-ekspresi--emosi)
- [Prompt Kostum & Wardrobe](#prompt-kostum--wardrobe)
- [Prompt Karakter + Lingkungan](#prompt-karakter--lingkungan)
- [Prompt Karakter per Genre](#prompt-karakter-per-genre)
- [Prompt Karakter + Negara](#prompt-karakter--negara)
- [Referensi Modul Terkait](#referensi-modul-terkait)

---

## Prompt Generasi Karakter Dasar

### Prompt Template Universal

Gunakan template ini untuk generate karakter apa pun:

```
[usia]-year-old [gender] from [negara], [gaya],
[deskripsi wajah], [warna kulit] skin, [rambut] hair,
[warna mata] eyes, wearing [kostum],
[pose], [ekspresi],
[background], [suasana],
--ar [ratio] --safe
```

### Prompt Template Kartun

```
A cute [usia]-year-old [gender], cartoon style,
[deskripsi wajah kartun], [warna kulit] skin,
[rambut] hair, [warna mata] eyes,
wearing [kostum warna cerah],
[pose ceria], [ekspresi gembira],
clean bold outlines, cel shading, bright colors,
[background sederhana],
--ar 3:4 --style expressive --safe
```

### Prompt Template Realistis

```
A [usia]-year-old [gender], realistic portrait,
[deskripsi wajah detail], [warna kulit] skin,
[rambut natural] hair, [warna mata] eyes,
wearing [kostum detail],
natural lighting, skin texture, depth of field,
[background realistis],
85mm lens, cinematic, --ar 3:4 --style realistic --safe
```

---

## Prompt Multi-Karakter & Grup

### Dua Karakter Berdampingan

```
A [usia1]-year-old [gender1] from [negara1] and a [usia2]-year-old
[gender2] from [negara2], [gaya],
[deskripsi singkat karakter1], [deskripsi singkat karakter2],
standing side by side, [interaksi],
[background bersama], [pencahayaan],
--ar 16:9 --safe
```

### Grup 3+ Karakter

```
Group of [jumlah] characters, [gaya],
[deskripsi per karakter],
arranged in [komposisi: circle/line/triangle],
[interaksi grup], [latar],
cohesive color palette, balanced composition,
--ar 16:9 --safe
```

### Karakter + Interaksi Fisik

```
[karakter1] and [karakter2], [gaya],
[interaksi fisik: berpelukan/bergandengan/bertengkar],
[deskripsi karakter1], [deskripsi karakter2],
[ekspresi masing-masing], [latar],
--ar 16:9 --safe
```

---

## Prompt Age Progression

### Flashback (Usia Muda)

```
[nama karakter] at age [usia lebih muda], [gaya],
younger version, [wajah lebih muda],
shorter, [rambut gaya dulu], wearing [pakaian dulu],
innocent expression, softer features,
[background era dulu], --ar 3:4 --safe
```

### Flashforward (Usia Tua)

```
[nama karakter] at age [usia lebih tua], [gaya],
older version, aged features, [keriput/beruban],
[rambut berubah], wearing [pakaian lebih tua],
mature expression, wisdom in eyes,
[background era nanti], --ar 3:4 --safe
```

### Side-by-Side Perbandingan Usia

```
Split screen: [nama karakter] at age [muda] on left,
[nama karakter] at age [tua] on right,
same character aged progression, [gaya],
consistent facial structure, aging details visible,
--ar 16:9 --safe
```

---

## Prompt Ekspresi & Emosi

### Expression Sheet (8 Ekspresi)

```
Expression sheet of [nama karakter], [gaya],
8 expressions: neutral, happy, angry, sad, surprised,
fearful, disgusted, mischievous, arranged in a grid,
same character in each, consistent design,
[deskripsi visual], uniform lighting, --ar 16:9 --safe
```

### Emosi Spesifik

```
[nama karakter], [emosi: crying with joy / suppressing anger /
heartbreaking sadness / terrified / mischievous grin],
[gaya], close-up on face,
[deskripsi detail ekspresi: mata, alis, mulut, air mata],
[lighting sesuai emosi: soft/harsh/dramatic],
--ar 3:4 --safe
```

---

## Prompt Kostum & Wardrobe

### Variasi Kostum

```
[nama karakter], wearing [deskripsi outfit], [gaya],
[deskripsi karakter], full body, fashion illustration,
[background sesuai outfit], [suasana],
--ar 3:4 --safe
```

### Turnaround Sheet (5 Sudut)

```
Character turnaround sheet of [nama karakter], [gaya],
front view, 3/4 left view, side view, 3/4 right view,
back view, all angles consistent, [deskripsi visual],
uniform lighting, no background, neutral expression,
--ar 16:9 --safe
```

---

## Prompt Karakter + Lingkungan

### Karakter di Ruang Pribadi

```
[nama karakter] in their [ruang pribadi: kamar/studio/bengkel],
[gaya], [deskripsi karakter],
surrounded by [benda-benda khas karakter],
[aktivitas], [pencahayaan ruang],
[suasana: cozy/messy/steril], --ar 16:9 --safe
```

### Karakter di Tempat Kerja

```
[nama karakter] at work as [profesi], [gaya],
[deskripsi karakter dalam seragam/pakaian kerja],
[aktivitas kerja], [lingkungan kerja],
[rekan kerja jika ada], [suasana profesional],
--ar 16:9 --safe
```

### Karakter di Alam

```
[nama karakter] in [alam: hutan/pantai/gunung/sawah],
[gaya], [deskripsi karakter],
[interaksi dengan alam: berjalan/duduk/berlari],
natural lighting, [cuaca],
[suasana: tenang/dramatis/petualang],
--ar 16:9 --safe
```

---

## Prompt Karakter per Genre

### Fantasy

```
[usia]-year-old [gender] [role fantasi: wizard/knight/elf/dwarf],
fantasy style, [deskripsi karakter],
wearing [kostum fantasi detail],
holding [senjata/magic item],
[background fantasi: castle/forest/dungeon],
magical atmosphere, dramatic lighting,
--ar 3:4 --safe
```

### Sci-Fi

```
[usia]-year-old [gender] [role sci-fi: pilot/hacker/scientist],
sci-fi style, [deskripsi karakter],
wearing [futuristic outfit],
[tech accessories: visor/gauntlets/hologram],
[background futuristik: spaceship/neon city/lab],
neon lighting, high-tech atmosphere,
--ar 3:4 --safe
```

### Historical

```
[usia]-year-old [gender] from [era sejarah: 1920s/Victorian/Medieval/
Edo period], historical style, [deskripsi karakter],
wearing [pakaian era sejarah autentik],
[pose sesuai era], [background era],
period-accurate colors, historical atmosphere,
--ar 3:4 --safe
```

### Horror / Misteri

```
[usia]-year-old [gender], horror/mystery style,
[deskripsi karakter dengan elemen gelap],
wearing [pakaian gelap/lusuh],
[ekspresi: cemas/takut/misterius],
[low-key lighting, bayangan tajam],
[background gelap: lorong/kuburan/ruang kosong],
eerie atmosphere, --ar 3:4 --safe
```

---

## Prompt Karakter + Negara

> Untuk database karakter per negara yang lengkap (Asia, Afrika, Eropa, Amerika, Oseania),
> upload `references/02-countries.md`.

### Template Prompt Realistis per Negara

```
A [usia]-year-old [gender] from [negara], realistic style,
[fitur wajah khas negara], [warna kulit] skin,
[rambut] hair, [warna mata] eyes,
wearing [kostum khas negara],
[pose], [ekspresi],
[background with negara-specific location],
photorealistic, cinematic portrait, 85mm lens,
--ar 3:4 --style realistic --safe
```

### Template Prompt Anime/Kartun per Negara

```
A [usia]-year-old [gender] from [negara], [gaya animasi lokal],
[fitur wajah khas dengan gaya animasi], [warna kulit] skin,
[rambut] hair, [warna mata] eyes,
wearing [kostum],
[pose], [ekspresi], [background negara],
[gaya warna khas budaya], [suasana],
--ar 3:4 --style expressive --safe
```

---

## Referensi Modul Terkait

| Untuk kebutuhan ini... | Upload file ini... |
|----------------------|-------------------|
| Pipeline karakter lengkap (intake → bible → variasi) | `modules/02-character-design.md` |
| Database karakter per 80+ negara | `references/02-countries.md` |
| Prompt bank budaya, adaptasi, depth, produksi | `modules/07-prompt-bank.md` |
| Prompt engineering teknik lanjut | `modules/08-film-prompt-engineering.md` |
| Semua dalam satu file (upload sekali) | `SKILL.all-in-one.md` |

## Table of Contents

<!-- TOC_START -->

- [500+ Prompt Siap Pakai — Bank Prompt Karakter](#500-prompt-siap-pakai-bank-prompt-karakter)
- [Prompt Generasi Karakter Dasar](#prompt-generasi-karakter-dasar)
- [Prompt Multi-Karakter & Grup](#prompt-multi-karakter-grup)
- [Prompt Age Progression](#prompt-age-progression)
- [Prompt Ekspresi & Emosi](#prompt-ekspresi-emosi)
- [Prompt Kostum & Wardrobe](#prompt-kostum-wardrobe)
- [Prompt Karakter + Lingkungan](#prompt-karakter-lingkungan)
- [Prompt Karakter per Genre](#prompt-karakter-per-genre)
- [Prompt Karakter + Negara](#prompt-karakter-negara)
- [Referensi Modul Terkait](#referensi-modul-terkait)

<!-- TOC_END -->


> **📖 Bank prompt lengkap: [references/02-prompts.md](../references/02-prompts.md)** — 500+ prompt siap pakai untuk karakter dari berbagai negara, genre, dan situasi.