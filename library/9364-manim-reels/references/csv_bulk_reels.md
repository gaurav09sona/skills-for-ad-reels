# Bulk CSV Question Reels

Use this pattern when a folder of practice-test CSV files must become one reel per question.

## Durable workflow

1. Count rows in every CSV first. Do not assume totals from filenames or user shorthand. Report the actual expected video count before/while generating.
2. Create an output tree that mirrors the source grouping, for example:
   - `ALL_CSV_REELS/<cert>/Practice_Test_01/<descriptive-video>.mp4`
   - `ALL_CSV_REELS/SOCIAL_METADATA/...`
3. Generate a manifest with one row per question/video. Include source CSV, test number, question number, output video path, status, duration, and size.
4. Make the generator resumable: skip any existing valid MP4 above a minimum size threshold; retry missing/error rows only.
5. For bulk runs, write summary JSON/CSV frequently so progress survives interruption.
6. Verify final counts from filesystem and manifest:
   - manifest rows == expected CSV question count
   - successful rows == expected count
   - `*.mp4` count == expected count
   - no small/zero-byte MP4 files
   - all manifest video paths exist

## Visual layout lessons

- In option cards, center the option letter inside its circular badge using measured text bounds; do not rely on anchor behavior alone.
- Vertically center wrapped option text inside the card. Avoid fixed top offsets that leave awkward empty space or make the text look misaligned.
- Use a consistent answer reveal panel and keep the correct-answer line short; put longer explanation text below it.

## Naming and metadata

After generation, rename videos to include certificate, practice test, question number, and a safe question slug, e.g.
`NCA_GENL_PT01_Q001_What_is_the_primary_purpose_of_an_activation_function.mp4`.
Then update manifest and social metadata CSV/JSONL paths.

For upload workflows, generate a platform CSV with columns such as:
`Video File`, `YouTube Title`, `YouTube Description`, `X Post`, `LinkedIn Post`, `Reddit Writeup`, `Meta Caption`, `Instagram Caption`, `Hashtags`.
Keep X posts under 280 characters and verify row count equals video count.