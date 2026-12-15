# CSV Practice-Question Reel Pipeline Notes

Use this reference when converting a CSV of exam/practice questions into many vertical reels where the user wants to approve one sample before bulk generation.

## Pattern from NVIDIA NCA-AIIO + Databricks ML Professional sessions

CSV shape:
- `Question`
- `Question Type`
- `Answer Option 1..6`
- `Explanation 1..6`
- `Correct Answers`
- `Overall Explanation`
- `Domain`

Recommended workflow:
1. Inspect the CSV headers and first 1-3 rows; print exact row count.
2. Create exactly one sample reel first (usually Q001), extract question + answer frames, run `ffprobe`, wait for user approval before bulk.
3. Smoke-test a small batch (e.g. first 5) after sample approval, then full resumable batch.
4. Use descriptive names: `{CERT}_PT##_Q###_{slug}.mp4`.
5. Prioritize legibility: large question card, option cards, clear correct-answer reveal, concise explanation.
6. Verify with `ffprobe` for resolution, FPS, duration, streams, and file size.
7. Extract at least one late-frame PNG after the answer reveal; check overflow, panel overlap, brand colors.
8. Only after sample approval, batch-render all rows.
9. When publishing, append multi-platform metadata (YouTube → Instagram → LinkedIn) into one master CSV — see `references/multi_platform_social_metadata.md`.
10. Brand palettes: `references/brand_themes_csv_reels.md`.

## Brand palettes (summary)

### NVIDIA-style
- Background: `#050805` · Accent: `#76B900` · Panels: `#101510` · Text: `#F5F7F5` · Muted: `#B8C2B8`

### Databricks-style
- Background: `#0A1216` · Lava: `#FF3621` · Navy: `#1B3139` · Panel: `#152228` · Text: `#F9F7F4` · Muted: `#A8B5B8`
- Footer: `Lakehouse · MLflow · Feature Store`

## Layout notes for 1080x1920

- Top ~180px: brand, series, progress, Q n/total.
- **Question card height grows with wrapped stem** (do not hard-clip at fixed y=560). Cap so four options still fit above answer panel (~y 1485).
- Options: ~150px height + ~18px gaps for 4 options; shrink if 5–6.
- Center A/B/C/D badges by text bbox; vertically center option text in card.
- Answer panel ~y=1508–1815: `Correct: B` + short overall explanation.
- Footer below answer card.

## Proven bulk render (fast)

PIL two stills + TTS + ffmpeg:
1. `Q###_question.png` / `Q###_answer.png`
2. Edge/Sarvam TTS: question + options + correct letter + explanation
3. ffmpeg: question ~68% of audio duration, answer remainder; mux AAC

Resumable: skip MP4s >100KB; `manifest.csv` + `SUMMARY.json`.

## Pitfalls

- Prefer `Correct: B` + short explanation — not full option restated huge.
- CORRECT label top-right of card, not inline with option text.
- Fixed-height question cards clip long stems — auto-size from wrap height.
- Prefer two-frame stills + 24fps + veryfast/ultrafast unless Manim motion needed.
- Never bulk-render 60–1000 before sample approval.
- Do not `grep -v silent` for inventory — slugs can contain “silent”. Count `_Q(\d+)_`; exclude only `*_silent.mp4` suffix.
- Windows CPython: `C:/Users/...` not MSYS `/c/Users/...`.
- Long batches: `background=true` + `notify_on_complete=true`.

## Verification

```bash
ffprobe -v error -show_entries format=duration,size -show_streams -of json '<final.mp4>'
ffmpeg -y -ss 00:00:32 -i '<final.mp4>' -frames:v 1 -update 1 '<preview_frame.png>'
```

CLI delivery: plain absolute paths only (no `MEDIA:` tags).
