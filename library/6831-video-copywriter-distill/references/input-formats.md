# Input Formats

Use this file when normalizing user-provided samples before analysis.

## Preferred Inputs

The skill works best with any of these:

- Pasted transcript text
- Subtitle text
- Short-video share links
- Direct video or audio media URLs
- Markdown notes with one sample per section
- `.txt`, `.md`, or `.json` transcript files
- Tables with source, title, author, platform, and transcript columns
- Link-plus-transcript bundles where the URL is metadata and the spoken copy is provided separately

## Minimal Sample

```yaml
source: manual_transcript
platform:
title:
author:
transcript: |
  [spoken copy here]
```

## Link-Plus-Transcript Sample

```yaml
source_url:
platform:
title:
author:
caption:
transcript: |
  [spoken copy, subtitles, or corrected transcript here]
```

## Link-Only Sample

For link-only inputs, first try the bundled extractor:

```powershell
python scripts/extract_copy.py --url "<share text or URL>" --mode both --model tiny --json
```

Use `--mode parse` for metadata only, and use `--mode transcribe` when the URL is already a direct `.mp4`, `.m3u8`, `.mp3`, `.wav`, or platform play URL.

The JSON output can be used directly as a sample because it includes `source_url`, `title`, `author`, `video_url`, and `corrected_transcript` when transcription succeeds.

For copywriting analysis, only `corrected_transcript`, `transcript`, `text`, or `content` can serve as spoken copy. `title`, `caption`, `description`, hashtags, and series labels are metadata only.

## JSON Sample

```json
{
  "source": "manual_transcript",
  "platform": "xiaohongshu",
  "title": "Example title",
  "corrected_transcript": "Spoken copy goes here."
}
```

Accepted text fields for bundled files:

- `corrected_transcript`
- `transcript`
- `text`
- `content`

## Normalization Rules

1. Keep source metadata separate from spoken copy.
2. Preserve the speaker's wording and rhythm.
3. Correct obvious punctuation and ASR typos only when context makes the fix clear.
4. Do not invent missing transcript content from a URL or title.
5. If extraction fails or a sample has only a URL and no spoken copy, include it in the source table but mark transcript as `missing`.
6. Mark uncertain names, numbers, examples, studies, or claims as `needs_verification`.
7. Do not analyze metadata-only rows as spoken-copy samples.

## Batch Corpus Shape

```markdown
# Corpus

## Sample 1

Source:
Platform:
Title:
Author:

Transcript:
[spoken copy]

## Sample 2

Source:
Platform:
Title:
Author:

Transcript:
[spoken copy]
```
