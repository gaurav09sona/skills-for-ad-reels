# 10 — VFX & Animation Pipeline

Modul ini menangani aspek visual effects (VFX) dan animasi dalam pipeline film. Fokus: merencanakan efek digital, memilih teknik animasi, membuat VFX shot list, dan mengintegrasikan hasil ke dalam post-production.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Batch H — VFX & Animation Planning](#batch-h-vfx-animation-planning)
- [VFX Prompt Template](#vfx-prompt-template)
- [Output Batch H — VFX/Animation Package](#output-batch-h-vfxanimation-package)
- [Safety & Technical Notes](#safety-technical-notes)
- [Mini Example — "Hujan di Desa Nenske"](#mini-example-hujan-di-desa-nenske)
- [Next Gate](#next-gate)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini saat film membutuhkan:
- Efek digital (partikel, simulasi, kompositing)
- Animasi karakter atau objek
- Motion graphics atau UI/HUD
- Integrasi footage nyata dengan elemen CGI
- Cleanup, removal, atau set extension

Modul ini dapat dijalankan setelah **Batch F — Production** atau paralel dengan **Batch G — Post-Production**.

---

## Batch H — VFX & Animation Planning

### H1 — Jenis Efek & Teknik

| Kategori | Teknik | Kapan Digunakan | Contoh |
|----------|--------|-----------------|--------|
| **Particle FX** | Partikel, debu, api, asap, hujan, salju | Butuh elemen atmosfer | Hujan lebat, ledakan debu |
| **Simulation** | Fluid, cloth, rigid body, soft body | Fisika kompleks | Air, kain, pecahan kaca |
| **Compositing** | Layering elemen digital ke footage | Integrasi CGI + real footage | Monster di kota, kapal di angkasa |
| **Matte Painting** | Lukisan digital untuk background | Set extension, landscape | Kota futuristik, pegunungan fantasi |
| **Chroma Key** | Green screen / blue screen compositing | Subjek di lokasi berbeda | Presenter di studio diganti background |
| **Motion Tracking** | Melacak gerakan kamera/objek | Tambahan objek ke scene bergerak | Teks hologram mengikuti objek |
| **Rotoscoping** | Membuat mask manual untuk objek | Isolasi subjek dari background | Penghapusan objek, replace background |
| **3D Animation** | Animasi karakter/objek 3D | Karakter CGI, produk, kendaraan | Karakter kartun 3D, robot |
| **2D Animation** | Frame-by-frame atau rigging | Webtoon, explainer, motion comic | Animasi tradisional 2D |
| **Motion Graphics** | Teks, logo, UI, HUD | Title sequence, infografis | Credit roll, hologram UI |
| **Cleanup & Removal** | Menghapus objek dari frame | Wire removal, object removal | Menghapus boom mic, orang di background |
| **Set Extension** | Memperluas set digital | Lokasi terbatas jadi lebih besar | Ruangan kecil jadi istana |

### H2 — VFX Shot List

Setiap shot yang membutuhkan VFX harus didokumentasikan:

```markdown
## VFX SHOT LIST — [Judul Film]

| Shot ID | Jenis Efek | Teknik | Software/Tool | Kompleksitas | Deadline | Notes |
|---------|------------|--------|---------------|--------------|----------|-------|
| SC01_SH03 | Hujan partikel | Particle FX | Houdini / EmberGen | Medium | D+3 | Tambah splash di tanah |
| SC02_SH01 | Set extension | Matte painting | Photoshop / Blender | High | D+5 | Perlusa desa ke kejauhan |
| SC03_SH02 | Monster CGI | 3D animation + comp | Blender / Maya | High | D+7 | Match lighting dengan plate |
| SC04_SH04 | Hologram UI | Motion graphics | After Effects | Low | D+2 | Warna cyan, transparan |
```

**Kompleksitas VFX:**
- **Low**: Efek sederhana yang bisa dibuat dalam 1–2 jam (glow, blur, color glow)
- **Medium**: Efek yang butuh tracking atau simulasi sederhana (partikel, keying)
- **High**: Efek yang butuh simulasi kompleks atau integrasi CGI detail (creature, destruction)
- **Very High**: Efek yang butuh pipeline khusus dan tim VFX (full CGI environment, massive crowd)

### H3 — Animation Workflow

Pipeline animasi standar:

```
1. BLOCKING
   ↓ Pose utama/key poses untuk timing dan komposisi
2. SPLINE / INTERPOLATION
   ↓ Haluskan gerakan antar keyframes
3. POLISH
   ↓ Tambahkan detail micro-movement dan overlap
4. RENDER
   ↓ Export passes yang diperlukan
5. COMPOSITE
   ↓ Gabungkan dengan background, efek, color grade
```

**Prinsip Animasi (12 Principles):**

| Prinsip | Deskripsi | Prompt Keyword |
|---------|-----------|----------------|
| **Squash & Stretch** | Mempertahankan volume saat deformasi | "squash and stretch" |
| **Anticipation** | Gerakan persiapan sebelum aksi utama | "anticipation pose" |
| **Staging** | Penempatan jelas untuk fokus audiens | "clear staging" |
| **Straight Ahead & Pose-to-Pose** | Metode animasi frame-by-frame atau key pose | "pose-to-pose animation" |
| **Follow Through & Overlapping Action** | Bagian tubuh bergerak dengan delay | "follow through motion" |
| **Slow In & Slow Out** | Gerakan mulai dan berhenti secara gradual | "ease in ease out" |
| **Arcs** | Gerakan mengikuti jalur lengkung alami | "natural arc motion" |
| **Secondary Action** | Gerakan pendukung utama | "secondary motion" |
| **Timing** | Kecepatan gerakan untuk mood | "snappy timing" / "slow timing" |
| **Exaggeration** | Penekanan dramatis | "exaggerated animation" |
| **Solid Drawing** | Volume dan weight yang meyakinkan | "solid weight" |
| **Appeal** | Daya tarik karakter | "appealing character animation" |

### H4 — Render Passes & Compositing

**Render Passes Umum:**

| Pass | Fungsi | Catatan |
|------|--------|---------|
| **Beauty** | Gambar final penuh | Output utama |
| **Diffuse / Albedo** | Warna dasar tanpa lighting | Untuk color correction |
| **Specular** | Highlights reflektif | Kontrol shine |
| **Ambient Occlusion (AO)** | Bayangan lembut di celah | Tambah realisme |
| **Shadow** | Bayangan terpisah | Untuk menggabungkan dengan plate |
| **Z-Depth** | Informasi kedalaman | Depth of field, fog |
| **Motion Vector** | Data gerakan per pixel | Motion blur di post |
| **ID Mask** | Mask untuk setiap objek | Isolasi objek saat compositing |
| **Normal** | Informasi surface orientation | Relighting di post |
| **Emission** | Objek yang memancarkan cahaya | Neon, api, magic |

**Compositing Layers:**

```markdown
## COMPOSITING BREAKDOWN — [Shot ID]

1. Background plate / matte painting
2. Foreground elements
3. CGI character / object
4. Shadow pass
5. Reflection / specular
6. Atmospheric effects (haze, dust, fog)
7. Lens effects (flare, bloom, chromatic aberration)
8. Color grade / LUT
9. Grain / film emulation
10. Final output
```

### H5 — AI Tools untuk VFX/Animasi

| Tool | Kegunaan | Catatan |
|------|----------|---------|
| **Runway / Pika / Kling / Sora** | Generasi video dari teks/gambar | Cocok untuk B-roll, motion tests, ideation |
| **Midjourney / Stable Diffusion / Flux** | Concept art, matte painting, style frames | Gunakan seed dan sref untuk konsistensi |
| **Wonder Studio** | Substitusi aktor dengan karakter CGI | Berguna untuk pre-viz |
| **Move.ai / Rokoko** | Motion capture tanpa suit | Animasi body tracking dari video |
| **Cascadeur** | AI-assisted keyframe animation | Alternatif gratis untuk animasi karakter |
| **Blender + addons** | Full 3D/VFX pipeline | Open source, powerful |
| **After Effects + plugins** | Compositing, motion graphics | Standar industri |
| **Houdini / EmberGen** | Simulasi efek (api, air, asap) | Standar industri VFX |
| **DaVinci Resolve Fusion** | Compositing & VFX gratis | Built-in di Resolve |
| **CapCut / Premiere** | Motion graphics sederhana | Untuk social cuts |

---

## VFX Prompt Template

```markdown
### VFX Shot: [Shot ID]

**Deskripsi Efek:**
[Apa yang terjadi secara visual]

**Teknik:**
[Particle / CGI / Compositing / Motion graphics]

**Referensi Visual:**
[Film atau referensi]

**Prompt untuk AI / Brief untuk Artist:**
```
[Cinematic wide shot / medium shot], [subject + action],
[efek yang terjadi], [lighting], [environment],
[detail teknis: motion, speed, color, scale],
vfx, cinematic, consistent with film style, --ar [ratio]
```

**Assets yang Diperlukan:**
- [ ] Plate footage
- [ ] 3D model / rig
- [ ] Texture maps
- [ ] Simulation cache
- [ ] Reference footage

**Review Checklist:**
- [ ] Integrasi lighting cocok dengan plate
- [ ] Motion blur natural
- [ ] Contact shadow / reflection benar
- [ ] Color matching dengan scene lain
- [ ] No clipping atau artifact
```

---

## Output Batch H — VFX/Animation Package

```markdown
# VFX/ANIMATION PACKAGE — [Judul Film]

## Shot Breakdown
[VFX shot list lengkap]

## Asset List
[Daftar aset 3D, 2D, matte painting, textures, rigs]

## Render Pass Requirements
[Pass yang perlu dirender per shot]

## Compositing Notes
[Layer order, blending modes, color space]

## AI Tool Prompts
[Prompt untuk Runway/Midjourney/SD jika digunakan]

## Timeline & Deadlines
[Deadline per shot/efek]

## Budget Notes
[Estimasi waktu/tool per efek]
```

---

## Safety & Technical Notes

- Pastikan semua aset CGI tetap mematuhi aturan safety film (tidak NSFW, tidak gore, dll).
- Hindari menggunakan likeness tokoh nyata tanpa izin di karakter CGI.
- Dokumentasikan semua seed, prompt, dan reference URL untuk reproducibility.
- Selalu pertimbangkan fallback jika AI tool tidak bisa menghasilkan efek yang kompleks.
- Untuk VFX yang memerlukan simulasi fisika, lakukan test render low-res sebelum final.

---

## Mini Example — "Hujan di Desa Nenske"

### VFX Shot: SC02_SH01 — Nenske Berjalan di Hujan Lebat

**Deskripsi Efek:**
Hujan lebat yang terlihat realistis, splash di tanah becek, payung berkibar karena angin.

**Teknik:**
Particle FX untuk hujan + splash, rotoscoping untuk payung/aktor, color grade untuk mood hujan.

**AI Tool Prompt (Runway/Sora):**
```
Cinematic wide shot, elderly Indonesian woman walking through
heavy monsoon rain on a muddy village path, umbrella struggling
against wind, rain splashing on puddles, natural storm light,
35mm lens, handheld camera, teal-orange grade, --ar 16:9 --safe
```

**Render Passes:**
- Background plate: desa + jalan
- Character: rotoscoped actor
- Rain layer: particle simulation
- Splash layer: composited on ground
- Atmospheric haze: subtle fog

---

### Mini Example 2 — "Neon Dreams" (Sci-Fi Noir)

### VFX Shot: SC05_SH02 — Hologram Muncul di Lorong

**Deskripsi Efek:**
Hologram karakter Mira muncul dari perangkat di tangan Kael, berwarna cyan, transparan, berkedip sedikit.

**Teknik:**
Motion graphics + glow + chromatic aberration, composited di tangan aktor.

**AI Tool Prompt (Midjourney untuk concept):**
```
Cyberpunk hologram of a young female hacker projected from a
handheld device, cyan holographic glow, transparent, slight
glitch and scanlines, dark alley background, neon pink and cyan,
cinematic, --ar 16:9 --safe
```

---

## Next Gate

Setelah VFX/Animation Package selesai:

```
Apakah VFX/Animation plan ini sudah sesuai? Ketik "Approve" untuk melanjutkan ke produksi efek, atau beri revisi.
```
