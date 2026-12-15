# Reference-Driven Hand-Drawn Video

> Distilled workflow that turns a Chinese narration script (or a reference video URL) into a polished 1920×1080 hand-drawn explainer MP4. Same character, same visual grammar, same BGM loudness — every video.

## When to use

- User asks: "make a video like the [codex / skill-guide] one", "replicate this Douyin", "produce a 30-second Chinese explainer on X", "I have this script, give me a video".
- Output: 1920×1080 horizontal MP4, 30 fps, H.264 + AAC 48kHz, ~2 minutes.
- Vertical only when explicitly requested.

## Pipeline (one command)

```powershell
python scripts/make_video.py --script examples/demo-8-beats.json
#   -> out/demo-8-beats.mp4  (with auto-validated contact sheet)
```

That single command does everything in the rest of this document. Read on only if you need to customise.

## 1. Read the input

- **Topic or script**: free text in Chinese. Strip any production notes ("[制作提示]", "[镜头说明]", "[API 调用说明]") — they must never reach the screen.
- **Reference URL** (optional): a Douyin / YouTube / Bilibili URL. Open it in the browser, capture frames at the actual video element (not the page background), write a `reference-analysis.md`. If the page only exposes a `blob:` stream or a tiny placeholder MP4, do not mistake it for the source video.

## 2. Plan the beats

For 2-minute videos, plan **6–10 chapters × 3–5 beats = 30–50 beats total**. For a 30-second demo, 3–8 beats is enough.

For each beat record:
- `id` (1-based), `chapter`, `stage`
- `narration` (the spoken text, 1–2 short sentences)
- `caption` (on-screen text, must be shorter and more punchy than narration; never meta)
- presenter side and pose: book / think / write / push / magnifier / point
- new visual elements and their exact target bounds

Distribute poses by chapter using the table below; the visual layer reads `PRESENTER_BY_CHAPTER[chapter]` and the character just looks the same in every video.

| chapter | typical role | suggested pose |
|---|---|---|
| 0 | intro / hook | book or think |
| 1, 3, 5, 7 | odd chapters | book, magnifier, point |
| 2, 4, 6 | even chapters | push, write, think |
| 7+ | summary | think |

## 3. Write the JSON

```json
{
  "name": "my-topic",
  "voice": "zh-CN-XiaoyiNeural",
  "speed": 1.32,
  "beats": [
    { "id": 1, "chapter": 0, "stage": 0,
      "narration": "今天讲三个让你的视频更专业的小技巧。",
      "caption": "三个小技巧" }
  ]
}
```

Full schema in `examples/SCHEMA.md`.

## 4. Run the pipeline

`scripts/make_video.py` does the following six steps, in order, with logging:

1. TTS each `narration` with `edge-tts` (defaults: `zh-CN-XiaoyiNeural`, `+8%`, `+8Hz`).
2. Probe each clip's real duration with `ffprobe`; add 0.25 s tail. Store the raw+tail in the durations JSON; the generated `*Beats.ts` divides by `speed` itself. (Both sides must agree - if the TS file hardcodes `SPEED = 1.0` while the audio plays at 1.32x, every beat will cut off mid-sentence by ~30%.)
3. Write `src/data/{name}Beats.ts` and `src/data/{name}Durations.json`.
4. Write `src/compositions/{Name}Horizontal.tsx` — a thin wrapper that reuses the CodexNovel atoms.
5. Patch `Root.tsx` to register the new composition.
6. Run `remotion render --concurrency=1 --codec=h264 --crf=18`, then `ffprobe + blackdetect + volumedetect` + 8s contact sheet.

The result lands in `out/{name}.mp4` plus `out/{name}-contact.png`.

## 5. Inspect the contact sheet

Open the PNG. Walk every tile left-to-right, top-to-bottom, and check:

- Captions readable, not clipped at the bottom safe area.
- Presenter never covers a key element.
- Arrows and underlines hug their target.
- No duplicate circles / underlines.
- The character looks the same in every chapter (it will, because the assets are fixed).
- The BGM never overpowers speech — see § 7.

Iterate by editing the JSON and re-running the script.

For deep visual changes, edit the generated `{Name}Horizontal.tsx` to add bespoke chapter functions. The pattern that actually fills the canvas is **one React component per chapter** (`C0Open`, `C1Chapter`, ..., `C5Plus`), each rendering the headline plus chapter-specific hand-drawn elements (cards, swatches, question circles, mock layouts, connector arrows). Stage 0 shows the headline + main visual; stage >=1 adds extra annotations. See the worked example in `examples/codex-three-design-skills` and study `project-template/src/compositions/SkillGuide.tsx` for the rich style.

## 6. Per-chapter visuals (the biggest quality lever)

The default template renders a single headline + a placeholder "point 1 / point 2 / point 3" row. That is the cheapest acceptable output and **leaves the middle of every frame empty** on stage-0 beats.

For any video that should look like the reference outputs in `final/`, replace those placeholders with **one custom component per chapter**. The chapter dispatcher lives at the bottom of the generated `{Name}Horizontal.tsx`:

```tsx
const Visual: React.FC<{beat: NovelBeat}> = ({beat}) => {
  const c = beat.chapter;
  if (c === 0) return <COpen    stage={beat.stage}/>;  // 3 skill name cards
  if (c === 1) return <CSoft    stage={beat.stage}/>;  // color swatches
  if (c === 2) return <CTaste   stage={beat.stage}/>;  // 3 question circles
  if (c === 3) return <CMinimal stage={beat.stage}/>;  // 2x2 layout mock
  if (c === 4) return <CConnect stage={beat.stage}/>;  // 3 connecting circles
  return <CClose stage={beat.stage}/>;                  // formula + next-step
};
```

Rules:
- Reveal the **headline** AND the **main visual** at `at={0}` so both appear from stage 0.
- Use `at={1}` only for additional annotations that reinforce the second beat of a chapter.
- Use the existing atoms from `CodexNovel.tsx`: `Reveal`, `SketchBox`, `HandArrow`, `Underline`. Compose, do not reach for new primitives.
- The worked example in `examples/codex-three-design-skills` (6 chapters, 12 beats, 53 s) ships this exact pattern - copy it as the starting point for any new video.

## 7. The fixed character

The host is the **watercolor girl** in six poses stored at `project-template/public/presenter-minimax/`:

```
pose-book-strong2.png       pose-think-strong2.png
pose-write-strong2.png      pose-push-strong2.png
pose-magnifier-strong2.png  pose-point-strong2.png
```

These are transparent-background PNGs. Do not regenerate them. If a new pose is needed, append it under the same identity prompt (see `course/03-minimax-assets.md`) and add it to `PRESENTER_BY_CHAPTER` in the composition.

The character moves between left and right safe margins (x = 10 or 1450) with a 0.55 s spring. Within a beat it adds a 2.5 px breathing bob and a 1.2° lean. Never rely on a global shake; vary by stage.

## 8. The fixed BGM

`project-template/public/bgm/default-tutorial-bgm.mp3` is normalized to **-30 LUFS** with `loudnorm I=-30:TP=-1:LRA=11`. Mean ≈ -32 dB, peak ≈ -17 dB. The narration is much louder (peak ~-3 dB), so the BGM sits ~12 dB below speech.

In the composition, the BGM `<Audio>` `volume` prop returns only `[0, 1]` fade in/out curves — **no `0.08` multiplier**. Loudness is a property of the file, not of the runtime.

If the BGM is too quiet or too loud:
- Do **not** change the multiplier in the composition. It is not reliable across Remotion versions.
- Re-run `python scripts/normalize_bgm.py --input <new> --output public/bgm/default-tutorial-bgm.mp3` with the target file.

Final mix validation:
- `ffprobe -af volumedetect` → expect `mean_volume ≤ -25 dB` and `max_volume ≤ -3 dB`.

## 9. The non-negotiable rules

- Horizontal 1920×1080, 30 fps, H.264 + AAC 48kHz. Vertical only on request.
- Every animation is **seek-safe and deterministic**. `spring`, `interpolate` or paused timeline. No wall-clock timers, no `Math.random()`.
- Transform / opacity / paint only. No layout width/height tweens.
- Authored target boxes. Arrows terminate at the actual object, not at a centre. Circles hug the target with a small pad.
- Presenter stays in the reserved margin; never on top of the diagram.
- Bottom caption strip is fixed at 176 px. Type 76–94 px with black outline, dynamic sizing by caption length.
- Captions never contain production notes, prompt text, or generation comments.
- Validate before delivery: `ffprobe + blackdetect + volumedetect` + 8s contact sheet.

## 10. Failure modes to avoid

- Reusing the previous job's narration or audio folder.
- Treating a page placeholder video (`uuu_265.mp4`, gradient background) as the source.
- Making one static image per scene instead of progressive draws.
- Letting the character cover the diagram or captions.
- Asking an image model to render Chinese labels inside a diagram.
- Rendering before checking the late-stage frame, where overlap usually appears.
- Writing a multiplier in the `volume` function to control BGM loudness (use a normalised file instead).
- Hardcoding `SPEED = 1.0` in `scripts/make_video.py` while the audio plays at `1.32x`. Symptom: every beat cuts off mid-sentence by ~30%. Fix: write `SPEED = script["speed"]` into the generated TS and divide durations by SPEED in the TS map (matching `novelBeats.ts` / `skillGuideBeats.ts`).
- Forgetting the `--concurrency=1` flag and the `NODE_OPTIONS=--max-old-space-size=8192` env when rendering.

## 11. Reference outputs

Two reference videos are committed in `final/`:

- `codex-novel-horizontal.mp4` — 39-beat novel-writing tutorial (130 s, -26.2 dB mean, peak -7.3 dB).
- `codex-skill-guide-horizontal.mp4` — 31-beat skill-selection tutorial (116 s, -25.3 dB mean, peak -6.2 dB).

`final/manifest.json` lists their SHA256 hashes; `*contact.png` are the 8s-interval contact sheets.

## 12. Where to look next

- `course/00-prerequisites.md` — what to install.
- `course/01-reference-analysis.md` — how to extract a real reference video.
- `course/02-storyboard-and-script.md` — chapter / stage / beat grammar.
- `course/03-minimax-assets.md` — when to use `image-01` for new props.
- `course/04-remotion-animation.md` — CodexNovel atoms and the seek-safe rules.
- `course/05-audio-and-mixing.md` — TTS, durations, BGM loudness.
- `course/06-hyperframes-validation.md` — what to check before delivery.
- `course/07-student-rebuild.md` — exercise: rebuild the demo from scratch.
- `course/08-troubleshooting.md` — common errors.
- `course/production-checklist.md` — pre-render and post-render gates.