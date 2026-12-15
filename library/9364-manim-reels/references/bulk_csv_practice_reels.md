# Bulk CSV practice-question reels

Use this reference when turning one or more practice-test CSV files into many short vertical reels.

## Durable lessons

- Count the source data first. Sum actual CSV row counts and report the real expected video total. Do not rely on shorthand such as `360*3`; some CSV groups may have different row counts.
- Preserve one reel per question. The final video count must match the total number of rows/questions across all selected CSVs.
- Arrange outputs by class/category and test number, for example:
  - `ALL_CSV_REELS/<cert-or-dataset>/Practice_Test_01/Q001.mp4`
  - `ALL_CSV_REELS/<cert-or-dataset>/Practice_Test_01/frames/Q001_question.png`
  - `ALL_CSV_REELS/<cert-or-dataset>/Practice_Test_01/audio/Q001.mp3`
- Always write a `manifest.csv` with global index, source CSV, category, test, question number, output path, status, duration, and size.
- Always write a `SUMMARY.json` with output root, expected total, generated/existing count, source CSV list, and timestamp.
- Make long bulk renders resumable: if an MP4 already exists and is non-trivially sized, skip it unless a force flag is set.

## Visual layout pitfalls

For multiple-choice reels, small alignment defects are noticeable in review screenshots:

- Center A/B/C/D letters by measuring text bounding boxes, not by relying on approximate anchor coordinates.
- Vertically center option text inside each card based on wrapped text block height.
- Keep card height consistent, but reduce empty vertical space when answer text is short.
- Verify both pre-answer and answer-reveal frames; answer overlays can create new overlaps even when the question frame looks fine.

## Fast bulk rendering pattern

For very large batches, a full animated Manim render per question can be too slow. A practical production compromise is:

1. Generate a high-quality question PNG.
2. Generate a high-quality answer-reveal PNG.
3. Generate TTS audio for the question/options/explanation.
4. Use ffmpeg concat to hold the question image for ~65-70% of the audio duration and the answer image for the remainder.
5. Mux with the TTS audio into a 1080x1920 MP4.

This keeps the visual style consistent while making hundreds/thousands of reels feasible and resumable.

## Verification

Before declaring completion:

- `ffprobe` representative videos for duration, size, video resolution, and audio stream.
- Extract at least one pre-answer frame and one answer-reveal frame and visually inspect for centered badges, centered answer text, no overflow, and correct brand palette.
- Compare generated manifest rows against expected total question rows.
