---
name: filmcraft-edit
description: Headless video editing with filmcraft-cli via staged JSONL workflows — place clips, razor, static volume, Thai/Unicode captions, HyperFrames intro/outro, and MP4 render. Use when creating or editing .fcproj files, rendering real output, burning subtitles, or compositing motion graphics onto a timeline.
---

# FilmCraft Edit (headless JSONL)

## 1. Find the binary

`filmcraft-cli` (`filmcraft-cli.exe` on Windows) — pure Rust NLE from upstream [storytold/filmcraft](https://github.com/storytold/filmcraft):
1. Check `filmcraft-cli` on `PATH`
2. If absent and the user did not bring a build, offer skill `install-filmcraft` (downloads from the official FilmCraft releases — `libraries/filmcraft/DOWNLOAD.md`)
3. Otherwise build from source and use `<checkout>/target/release/filmcraft-cli.exe`

Set `FC="<path>"` for the whole session — full paths plus command-surface exploration live in `libraries/filmcraft/reference.md`

## 2. Explore the command surface before writing JSONL — always

```bash
"$FC" --help
"$FC" commands            # full command list as text (600+ and growing per release)
"$FC" commands timeline --json
"$FC" describe file.exportMedia
"$FC" exec fonts.list
```

## 3. Iron rules of JSONL (3 rules — proven by real errors)

1. `id` must be a real command id, never a self-invented label (labels get `{"error":"unknown command \`o\`","id":"o","line":1,"ok":false}`)
2. Match replies by the `"line"` field (1-based), not by `id` — reply `{"id","line","ok","result"}`
3. `run` stops at the first failing line and later lines (such as `file.save`) never run → pass `--keep-going` on every run:
   ```bash
   "$FC" run "$TEMP/fc_probe.jsonl" --keep-going 2>&1 | grep -c '"ok":true'
   ```

## 4. Never `run -` (stdin)

Replies buffer until EOF (verified: reply while stdin is open = None) → write JSONL to a file and `run stage.jsonl`

## 5. Staged workflow A/B/C — save every stage

Each CLI invocation is a fresh session; state lives only in the `.fcproj`. item/clip ids die across processes unless the creating process called `file.save` → capture ids from the reply and save immediately; every later round starts with `file.open`:

- **Stage A (Init)**: `file.open` the `project.fcproj` shell created at intake (if none exists — e.g. older project — create it with `file.newProject` → `file.newSequence` matching the brief's format) → `file.import` (capture item IDs from `result.items`, ordered by the paths you sent) → `file.save`
- **Stage B (Timeline)**: `file.open` → `timeline.place` ×N (capture clip IDs from `result.clips`, index 0 = video, 1 = audio) → `captions.newTrack` → `file.save`
- **Stage C (Polish)**: `file.open` → `effects.apply` / `effects.setParam` / `captions.add` → `file.save`

The `run_stage` Python driver pattern plus verbatim lifecycle payloads live in `libraries/filmcraft/reference.md`

## 6. Ticks

**254,016,000,000 ticks = 1 second** (8,467,200,000 per frame @30fps, or use seconds/frame) — commands accept `time` (ticks), `frame`, or `seconds`; place on the frame grid `round(sec*30)`

## 7. place / razor / volume — static only

- `timeline.place` with `insert:false` = overwrite without pushing other clips; place on the frame grid; placing over an existing clip range on the same track is an error (frame start >= previous clip's end)
- Track layout from the reference run: A1 = dialogue, A2 = music, A3 = sfx
- Music duck/hold = razor + static volume only: two razors → `effects.apply {"effect":"volume"}` → `effects.setParam {"param":"level"}` per segment — `effects.apply` must precede `effects.setParam` on a fresh clip
- Full place/razor/volume/transition signatures live in `libraries/filmcraft/reference.md`

## 8. Delivery export

`burnCaptions:true` + `loudnessLufs:-16` + `wait:true` every time (verbatim delivery payload):

```jsonl
{"id":"file.open","params":{"path":"projects/<name>/project.fcproj"}}
{"id":"file.exportMedia","params":{"path":"output/final.mp4","format":"mp4","burnCaptions":true,"loudnessLufs":-16,"wait":true}}
```

- `burnCaptions` default is **false** — forget it and the MP4 ships without subtitles even though `file.exportFrame` shows them (it always lies)
- Without `wait:true` the command returns a job id and the process can end before the file is done
- The full signature (`bitrateMode`/`crf`/`captionSidecar`/`proresProfile` etc.) lives in `libraries/filmcraft/reference.md`
- Full-length renders are deterministic and take several minutes; audit the audio with the `filmcraft-audio-audit` skill before handing off

## 9. Captions (Thai / non-Latin scripts)

- `captions.newTrack {"format":"Subtitle","name":...,"language":"th"}` → `captions.setStyle` → `captions.add {"track":id,"text":...,"seconds":...,"durationSeconds":...}`
- **Style binds to the track**, not per caption — set a script-capable font (`"Leelawadee UI"`, `"Mali"`, or any installed font with the glyphs) in `captions.setStyle` every time; the full style object lives in `libraries/filmcraft/reference.md`
- Installing Mali (when `"$FC" exec fonts.list` lacks it): download from google/fonts → install per-user under `%LOCALAPPDATA%\Microsoft\Windows\Fonts` → register it:
  `reg add "HKCU\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts" /v "Mali Bold (TrueType)" /d "<path to font file>" /f` → verify `"$FC" exec fonts.list` returns `{"family": "Mali", "styles": ["Regular","Bold"]}`

## 10. HyperFrames intro/outro

Pin version **0.8.227** in every package.json script:

```json
"dev": "npx --yes hyperframes@0.8.227 preview",
"check": "npx --yes hyperframes@0.8.227 check",
"render": "npx --yes hyperframes@0.8.227 render ..."
```

Working loop:

```bash
cd "hf/intro" && npx -y hyperframes lint
cd "hf/intro" && npx -y hyperframes check --json
cd "hf/outro" && npx -y hyperframes check && npx -y hyperframes snapshot --at 1.0,2.4,3.6
cd "hf/intro" && npx -y hyperframes render --quality looks -o output/hf_intro.mp4
```

Gotchas:
- A tiny frame rendered in the top-left corner = the host div `id` in index.html does not match the scene's `data-composition-id` (`--docker` fails, `--no-browser-gpu` does not help) — fix the id to match
- `<style>` inside a scene template renders blank white frames → use inline styles only (`@font-face` in the head of index.html still works)
- gsap is vendored locally: copy from the hyperframes package's bundled gsap into `assets/gsap.min.js`
- Normal render output looks like: `47.3 KB · 3.5s video · rendered in 10.1s`
- Place on the timeline: put hf_intro.mp4/hf_outro.mp4 into the Stage A `file.import` list, then `timeline.place` at frame 0 (head) / 117.62 (tail) on V1 like any clip

## 11. Gotchas (symptom → fix)

1. **Stuck duck** — full export is quiet (-45dB across the intro) but a short export sounds fine: `generateDucking` leaves a baked ducking state ~-26dB across the whole clip; OTIO does not show it and deleting keyframes does not remove it → NUKE AND RE-PLACE: `timeline.delete` the clip → re-import the music → place fresh with static volume; never use `generateDucking` (the proof procedure lives in the `filmcraft-audio-audit` skill)
2. **Audio keyframes are broken** — `effects.addKeyframe` snaps to the wrong frame, `effects.setKeyframe` misinterprets values, `effects.deleteKeyframe` needs exact mediaTime ticks → build the whole duck/hold system with razor + static level per segment instead
3. **`selectClipAtPlayhead` returns `selection: null`** — call `timeline.setTargeting {"track":...,"targeted":true}` on every track first, then `playhead.set` → `timeline.selectClipAtPlayhead` (verbatim payload in `libraries/filmcraft/reference.md`)
4. **Scale with rotation metadata** — a phone clip 1920x1080 with rotation -90 is already displayed as 1080x1920 → keep motion `scale` at **100**, never 200; rule = percent of native size (540x960 clip on a 1080x1920 timeline = 200)
5. **Subtitles render as hollow boxes (`NO GLYPH`)** = the script-capable font is missing from `captions.setStyle`
6. **Overlapping captions** = error `"a caption already covers this time"` (a failed add leaves no partial state) — keep caption time ranges non-overlapping before adding
7. **lumetri on an Adjustment Layer** = the engine refuses → apply to each video clip individually
8. **ids die across processes** — end every stage with `file.save`/`file.saveAs`; every new round starts with `file.open` before touching ids

## Done when

- The project went through staged A/B/C fully; every stage ended with `file.save`/`file.saveAs` and item/clip ids were captured from the real `result` fields (`items`/`clips`), never guessed
- `file.exportMedia` ran with `burnCaptions:true` + `loudnessLufs` + `wait:true` and the MP4 exists (`ffprobe` duration matches the timeline length)
- Subtitles are readable on frames from the exported MP4 (not `file.exportFrame`), and audio passed the per-window audit per the `filmcraft-audio-audit` skill
