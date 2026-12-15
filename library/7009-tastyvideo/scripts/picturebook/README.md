# picturebook: pen-line + watercolour animated picture book starter

A working one-chapter starter for the style in
[../../references/styles/pen-watercolor-picturebook.md](../../references/styles/pen-watercolor-picturebook.md):
a Vite + TypeScript canvas engine, three example shots (a hook close-up that draws itself on, a wide, and a walk-off),
example character rigs, voicing, music, stills, a recorder, QA tools, and a Windows render script. Story content has been
stripped. The fox, owl and bunny rigs in `src/story/actors.ts` and the night kit in `night.ts` are kept only as examples
of the conventions; replace them with your own cast.

This project does not use the tastyvideo `lib/` page contract: it has its own engine (it has made two books). It still uses the same rules: deterministic `render(t)`, stills first, and QA before delivery.

## Start a new book

```bash
cp -r scripts/picturebook ~/work/my-book && cd ~/work/my-book    # never edit scripts/ for one book
npm install                         # vite 8, typescript, playwright-core (uses system Chrome)
npm run dev                         # http://localhost:5174/  (Start screen → plays chapter 1)
npm run typecheck
```

1. **Story first.** Write `STORY.md` with the chapters, a beat list per chapter and 4–7 shots per chapter. Put the hook
   inside 5 s.
2. **Style reference.** AI stills may be used only as a mood or style reference. The user expects real code stills next.
3. **Write the chapter as data** in `src/story/script1.ts`:
   - `LINES1` (`who` / `text` / `gap` / `at`) and `VOICES`.
   - `EV1` named beats; `climax` and `end` are required by `music.py`.
   - `SHOTS1`: camera keys, actor tracks with `keys` (`set` + `blend`) and `cycles`, and `portrait` framing.
   - `DRAW_ON` windows, `CARD1`, `TEMPO`.

   An actor's `id` must equal its voice `who`, because lip-sync matches them. Anchors are `When` values:
   `{ line, frac | at:'end' | word, off }`.
4. **Paint the plates** in `src/story/scenes1.ts`, one function per scene. Use depth layers
   `sky / far / back / mid / actors / fore`, and give every item a seed. Skies extend far up and ground extends far down.
5. **Bind it** in `src/story/runtime1.ts`. Hooks cover variants (lit / unlit bakes), plate, ground, light, state,
   actors, hand (draw-on) and opts (overlay masks). For more chapters, copy `script/scenes/runtime` to `N` and add the
   chapter to `CHAPTERS` in `src/main.ts`.
6. **Code stills.** With `npm run dev` running, run `node tools/render-stills.mjs` and edit `JOBS` per book. Then run
   `python3 tools/check-stills.py "stills-code/*.png"`. Each iteration needs new file names, because image viewers and
   tools cache by path. Show the stills and wait for approval.
7. **Voice.** Run `pip install edge-tts numpy`, then `python3 tools/tts/tts_book.py 1`. This writes:
   - `public/narration/ch1.{m4a,lrc,json}` and `public/voice/*.m4a`.
   - The generated `src/story/narrationpack.ts` and `voicepack.ts`: data URIs, real timings, word times and mouth
     envelopes.

   It uses Doubao when `VOLC_TTS_APPID` and `VOLC_TTS_TOKEN` are set. It retries when edge-tts truncates a line.
8. **Music.** Run `python3 tools/music.py 1`, which writes `public/music/ch1.m4a` laid on the real line timings. Then
   set `HAS_MUSIC = true` in `runtime1.ts`.
9. **Short checks.** Run `T1=9 node tools/record-preview.mjs /tmp/clip.mp4` with `URL` pointing at the dev
   server. Then run `python3 tools/flicker-check.py /tmp/clip.mp4 --t1 9` and expect 0 flicker frames.
10. **Full render on a fast machine (Windows script).** Zip the project without `node_modules`, `stills-code`, `preview` or `tools/tts/cache`
    (about 3.5 MB when voiced) and copy it over. Then run, as one approved command:
    `powershell -NoProfile -ExecutionPolicy Bypass -File <proj>\tools\pc-render.ps1 -Out preview\ch1.mp4 -Phone`
    Send later fixes as small patch zips (`Expand-Archive -Force`).

## Files

| Path | What |
|---|---|
| `src/engine/` | `rng` (seeded), `color`, `clock`, `ink` (tapered, wobbly `inkStroke`), `watercolor` (deformed layered washes, `softEllipse`, `glow`, `mistBand`, paper texture, knockout, `purpleFraction`), `plate` (depth layers, per-shot layer caches, `renderCached`), `camera` (log zoom, shake, `baseScale`), `stage` (paper, chapter card, page curl, gold flood, wet-brush wipe), `film` (chapters + book transitions), `tracks` (audio slaved to t), `drawrec` + `drawon` (stroke-by-stroke hand-drawn opening) |
| `src/story/shotkit.ts` | `resolveShots` (When → seconds), `trackAt` (keys, quantised param in-betweens, cycles, blink, lip-sync), `ShotFilm` (bake, draw-on, wipes, render) |
| `src/story/types.ts` | Script data shapes (`When`, `Shot`, `ActorTrack`, `ActorKey`, `Cycle`, `Line`) |
| `src/story/actors.ts` | SVG part-based rigs → rasterised, paper knockout, light tint, cached by params; `drawActor` with hand-drawn reveal. Example rigs. |
| `src/story/art.ts`, `night.ts` | Day painting kit (mountains, firs, rocks, grass, sun, mist…) and night kit (teal-not-violet `NP` palette, night sky, hills, firs, doors, lantern light) |
| `src/story/script1.ts` / `scenes1.ts` / `runtime1.ts` | Example chapter: data / plates / binding |
| `src/main.ts` | Start screen + controls (start, pause, sound, replay, chapter skip); `?still=<shot\|card\|cardN\|t:secs>` → `window.__STILL`; `?record=1` → `window.__film.renderAt(t)` |
| `tools/render-stills.mjs` | Code stills via headless Chrome (`URL`, `OUT`, `CHROME`) |
| `tools/record-preview.mjs` | Frame-stepped MP4: JPEG frames → ffmpeg crf 18, audio mix with adelay/amix, loudnorm to `LUFS` (default -14), `+faststart`, and `PHONE=1` for a phone copy. Env: `FPS W H T0 T1 URL CHROME LUFS PHONE` |
| `tools/check-stills.py` | Purple share and bare paper at the bottom edge (exit 1 when a still needs checking) |
| `tools/flicker-check.py` | Change-then-revert block detector on a clip (exit 1 on flicker) |
| `tools/tts/tts_book.py` | edge-tts (or Doubao) voicing, truncation retry, placement `t = max(at·TEMPO, prevEnd + gap·TEMPO)`, LRC from real durations, RMS mouth envelopes (30 fps), generated packs |
| `tools/music.py` | numpy pentatonic pads, plucks and bells with comb reverb; sections on `EV` beats; starts 2.3 s early under the card |
| `tools/pc-render.ps1` | Windows: npm install if needed, start vite hidden, wait, record, stop vite (`-Out`, `-Port`, `-Phone`) |
| `public/fonts/` | Fraunces (SIL OFL), bundled so phones render the same storybook face |

Phone copy by hand:
`ffmpeg -i ch1.mp4 -vf scale=960:-2 -c:v libx264 -profile:v main -crf 26 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart ch1-phone.mp4`
