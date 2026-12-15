# Bulk CSV Exam Reels — Practice Questions (multi-brand)

Use this reference when a user wants one short vertical reel per question from CSV practice-test files, especially certification/exam question banks (NVIDIA, Databricks, etc.).

## Durable workflow

1. Discover all CSVs and count rows before rendering.
   - Do not assume totals from the user's estimate.
   - Report expected videos as the exact sum of CSV rows.
   - Example: 18 CSVs; two families 6×60, one 6×65 → 1110 videos, not 1080.

2. Smoke-test path before full batch:
   - Render Q001 sample → `ffprobe` + vision on question/answer frames.
   - Optional small batch (first 5) after sample approval.
   - Let the user correct style before generating the rest.

3. Make the generator resumable.
   - Stable paths: `<output_root>/<cert>/<Practice_Test_XX>/` with `{CERT}_PT##_Q###_{slug}.mp4`.
   - Skip existing non-trivial MP4s on rerun.
   - Maintain `manifest.csv` and `SUMMARY.json`.

4. Option-card legibility:
   - Vertically center text and circular letter badges (bbox-center).
   - Grow question-card height with wrapped stem; shrink options if needed so answer panel never overlaps.

5. Verify counts at the end.
   - Manifest rows / successful rows / MP4 count all equal expected.
   - Count by `_Q(\d+)_`; exclude only `*_silent.mp4` suffix — never filter the word `silent` in slugs.
   - Zero-byte / tiny MP4s = fail; per-test counts required.

6. Retry transient TTS failures until `errors=0` and count matches.

7. Publishing metadata (when requested):
   - One master CSV; append YouTube → Instagram → LinkedIn columns.
   - See `references/multi_platform_social_metadata.md`.

## Brand themes

| Theme | BG | Accent | Notes |
|-------|-----|--------|-------|
| NVIDIA | `#050805` | `#76B900` | Green correct highlight |
| Databricks | `#0A1216` | `#FF3621` (Lava) | Navy panels `#152228`, oat text `#F9F7F4` |

Full palettes: `references/brand_themes_csv_reels.md`.

## Fast pipeline

PIL question/answer stills + TTS + ffmpeg still-image concat beats full Manim for 60–1000 MCQ reels when motion is not required.

## Output organization

```text
<brand_root>/   # e.g. databricks_ml_reels/ or ALL_CSV_REELS/
  manifest.csv
  SUMMARY.json
  YOUTUBE_SHORTS_METADATA.csv   # master multi-platform after publish step
  SOCIAL_METADATA/
    youtube_shorts_upload_ready.csv
    instagram_reels_upload_ready.csv
    linkedin_posts_upload_ready.csv
    per_video/
  <CERT_FAMILY>/
    Practice_Test_01/
      <CERT>_PT01_Q001_<slug>.mp4
      frames/
      audio/
```

## Pitfalls

- Do not treat `360*3` as authoritative if CSV row counts disagree.
- Do not launch the full batch before sample approval.
- Do not leave temporary TTS failures unresolved.
- Do not use `grep -v silent` for MP4 inventory when slugs may contain “silent”.
- Windows: use native `C:/...` paths for Windows Python; MSYS `/c/...` can break.
- Background long batches with `background=true` + `notify_on_complete=true`.
