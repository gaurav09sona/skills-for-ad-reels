---
name: motion-render
description: Use when writing or rendering a Route A composition ("animasikan", "render", "styleframe", "animatic", "full pass", "seek(t)"). Covers the render contract, scripts/motion.js primitives, and scripts/render.mjs flags.
---

# Motion render (Route A)

Setiap video adalah program: `projects/<slug>/src/index.html` yang menggambar frame mana pun dari `t`. `scripts/render.mjs` memanggil `window.seek(t)` per (sub)frame di Chromium headless, menyimpan PNG ke `out/frames/`, lalu ffmpeg meng-encode.

## Mulai
`mkdir -p projects/<slug>/src && cp .claude/skills/motion-render/templates/index.html projects/<slug>/src/index.html` — template sudah berisi kontrak (FPS, DURATION, READY, seek, `?t=`). Contoh lengkap: `projects/_demo/src/index.html`.

## Kontrak (wajib — lihat juga CLAUDE.md)
- Frame = fungsi murni `t`. Dilarang: `Date.now`, `performance.now`, `setTimeout`/`setInterval`, CSS transition/animation, `requestAnimationFrame`, `Math.random`.
- Noise/acak → `mulberry32(seed)`. Easing → `ease.*`. Spring → `spring`/`track` + `presets`. Tidak ada angka easing inline.
- Path relatif dari `src/index.html`: `../../../scripts/motion.js`, `../../../brands/<klien>/fonts/...`. Renderer menyajikan root repo via HTTP lokal, jadi file di luar repo tidak bisa dimuat — salin aset ke `brands/<klien>/` atau `projects/<slug>/src/`.
- Font via `@font-face` + `font-display: block`; `window.READY = document.fonts.ready` (tambahkan Promise lain bila memuat gambar).
- Loop: frame N-1 mengalir ke frame 0.
- Tanpa `will-change` pada elemen yang di-scale kamera.
- Library pihak ketiga: vendored di `src/` dengan versi di nama file (contoh jebakan: three.js r160 `TextGeometry` membaca `height`, bukan `depth`).

## Primitif `scripts/motion.js`
| Ekspor | Pakai |
|---|---|
| `track(t, from, [{t, to}], preset)` | nilai dengan banyak target; satu spring per perubahan |
| `spring(t, {stiffness, damping, mass})` | respons 0→1 |
| `presets.snappy/default/heavy/playful` | UI / kontainer & kamera / tipe besar & logo / maskot |
| `ease.outExpo`, `ease.inOutCubic`, … | transisi berdurasi tetap: `ease.x(range(t, t0, t1))` |
| `range(t, t0, t1)`, `lerp`, `clamp` | progres terklem |
| `mulberry32(seed)` | PRNG deterministik |

## Perintah
| Tahap | Perintah |
|---|---|
| Preview satu frame | `node scripts/render.mjs projects/<slug> --still 2.5` → `out/still_2.5.png` |
| Styleframes | `--still <t>` per shot, lalu `ffmpeg -v error -pattern_type glob -i 'projects/<slug>/out/still_*.png' -vf "scale=360:-1,tile=4x2" -frames:v 1 projects/<slug>/out/styleframes.png` |
| Animatic | `node scripts/render.mjs projects/<slug> --w 540 --h 960 --crf 18` (9:16; 16:9 → `--w 960 --h 540`). Layout harus memakai unit relatif atau skala `innerWidth/1080` |
| Full pass | `node scripts/render.mjs projects/<slug> --subframes 4` (motion blur, 4× lebih lambat) |
| Perbaikan sebagian | `node scripts/render.mjs projects/<slug> --from 3.2 --to 4.0 --subframes 4` (subframes harus sama dengan full pass terakhir) |

Default `--fps`/`--duration` dari `window.FPS`/`window.DURATION`; `--w 1080 --h 1920`; `--crf 16`. Output `out/silent.mp4` (H.264, yuv420p, +faststart).

## Setelah render
Selalu `bash scripts/contact.sh projects/<slug>/out/silent.mp4 projects/<slug>/out` dan **buka** `contact.png` + `phone.png` sebelum melapor. Cek: teks terpotong, elemen duplikat, flash satu frame, perubahan latar mendadak, frame 0 utuh.

## Error umum
- `window.seek not defined` → error JS di halaman; pesan pertama ikut dicetak.
- `frames missing; run full render first` → `--from/--to` butuh full render dengan `--subframes` yang sama.
- RAM: render memakai satu Chromium; tutup aplikasi berat bila mesin kehabisan memori.
