# video-copywriter-distill

Self-contained AI skill for short-video spoken-copy extraction, multi-sample style distillation, and similar-script generation.

It can be used for Chinese or English short-video copywriting workflows. The public examples in this repository are written in ASCII English to avoid cross-platform encoding issues.

## Release status

Current release candidate: `v0.1.0`

This repository is ready for public use as a Codex Skill. It includes the skill definition, UI metadata, reusable references, examples, extraction and corpus utilities, smoke test fixtures, and an MIT license.

## Why this exists

Many short-video workflows jump from raw transcripts directly to "write a viral script". This skill adds the missing middle layer:

1. Normalize collected transcripts or sample notes
2. Analyze each sample
3. Distill reusable patterns
4. Generate a new script from the learned structure
5. Check originality and factual uncertainty

It is designed for creators, marketers, operators, and researchers who study short-form spoken content across Douyin, Xiaohongshu, Bilibili, Kuaishou, or manually collected transcripts.

## Capabilities

- Extract spoken copy from supported short-video links or direct media URLs
- Download public video media, extract audio with `ffmpeg`, and transcribe speech with local Whisper
- Normalize pasted transcripts, subtitles, notes, and structured sample files
- Analyze hooks, topic frames, audience pressure, structure, proof style, emotional curve, and CTA logic
- Distill multi-sample "style DNA" into reusable writing formulas
- Generate similar spoken scripts without copying distinctive source lines
- Mark uncertain claims as `needs_verification`
- Merge local transcript files into one reviewable corpus with `scripts/prepare_corpus.py`

## Repository layout

```text
video-copywriter-distill/
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- references/
|   |-- analysis-schema.md
|   |-- input-formats.md
|   |-- output-templates.md
|   |-- platform-workflows.md
|   `-- generation-rubric.md
|-- scripts/
|   |-- extract_copy.py
|   |-- prepare_corpus.py
|   `-- vendor/
|-- examples/
|   |-- sample-request.md
|   |-- sample-transcripts.md
|   `-- sample-output.md
|-- tests/
|   `-- fixtures/
|       |-- sample-1.txt
|       `-- sample-2.json
`-- LICENSE
```

## Install as a WorkBuddy / CodeBuddy Skill

Clone or copy this folder into your WorkBuddy skills directory:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.workbuddy\skills" | Out-Null
git clone https://github.com/phwannaseeu/video-copywriter-distill.git "$env:USERPROFILE\.workbuddy\skills\video-copywriter-distill"
```

If your runtime uses the CodeBuddy directory layout, install it here instead:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codebuddy\skills" | Out-Null
git clone https://github.com/phwannaseeu/video-copywriter-distill.git "$env:USERPROFILE\.codebuddy\skills\video-copywriter-distill"
```

Restart WorkBuddy/CodeBuddy or open a new task after installation so the skill list is refreshed.

Install runtime dependencies once:

```powershell
cd "$env:USERPROFILE\.workbuddy\skills\video-copywriter-distill"
pip install -r requirements.txt
```

Install `ffmpeg` and make sure it is available on `PATH` (see [Install ffmpeg](#install-ffmpeg)).

Then invoke the skill with a video link:

```text
Use $video-copywriter-distill to extract the full spoken audio transcript from this Douyin link, then analyze the hook and generate a similar 60-second script.
```

The skill should run its bundled script first:

```powershell
python "${CODEBUDDY_SKILL_DIR}/scripts/extract_copy.py" --url "<share text or URL>" --mode both --model tiny --json
```

The extracted copy is the `corrected_transcript` or `transcript` field produced from the video audio. Titles, captions, descriptions, hashtags, and platform labels are metadata only.

## Install as a Codex Skill

Clone or copy this folder into your Codex skills directory:

```powershell
git clone https://github.com/phwannaseeu/video-copywriter-distill.git "$env:USERPROFILE\.codex\skills\video-copywriter-distill"
```

Then invoke it in Codex:

```text
Use $video-copywriter-distill to extract the full spoken audio transcript from these video links, distill their style, and generate a new 60-second script for Xiaohongshu.
```

## Typical workflow

1. Provide one or more video links, direct media URLs, transcripts, subtitles, sample notes, or link-plus-transcript bundles.
2. For video links, extract the full spoken audio transcript first.
3. Keep source metadata separate from spoken copy.
4. Normalize each sample before analysis.
5. Extract sample-level features with `references/analysis-schema.md`.
6. Distill cross-sample formulas.
7. Generate a new script.
8. Check the result with `references/generation-rubric.md`.

## Example prompt

```text
Use $video-copywriter-distill.

Here are 5 transcripts from similar accounts. Please:
1. Extract the shared hook patterns
2. Distill the structure formula
3. Build a phrase bank
4. Generate a new 45-second spoken script about AI tools for small business owners
5. Mark any claims that need verification
```

See `examples/sample-output.md` for a compact example of the expected output shape.

For link-first workflows:

```text
Use $video-copywriter-distill.

Here are 5 Douyin/Xiaohongshu/Bilibili video links. Please:
1. Extract the full spoken audio transcript from each link
2. Do not use titles, captions, or hashtags as the spoken copy
3. Distill the shared structure and hook formula
4. Generate a new 45-second spoken script
```

## Install ffmpeg

`ffmpeg` is required only for the link-to-copy transcription workflow (downloading a video and converting it to audio before Whisper transcribes it). Analysis, distillation, and generation from pasted transcripts do not need it.

Install it with one command for your platform:

- **Windows** (winget):
  ```powershell
  winget install Gyan.FFmpeg
  ```
- **macOS** (Homebrew):
  ```bash
  brew install ffmpeg
  ```
- **Linux** (Debian/Ubuntu):
  ```bash
  sudo apt update && sudo apt install -y ffmpeg
  ```

After installing, restart your terminal (Windows) and verify:

```powershell
ffmpeg -version
```

If it prints a version banner, link transcription is ready to use.

## Extract copy from a link

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

Install `ffmpeg` and make sure it is available on `PATH` for transcription (see [Install ffmpeg](#install-ffmpeg)).

Extract and transcribe the full spoken audio:

```powershell
python scripts/extract_copy.py --url "<share text or URL>" --mode both --model tiny --json
```

`tiny` is the default model for responsive short-video extraction. Larger Whisper models are much slower and should be used only when you explicitly need a higher-quality word-for-word transcript.

Use this output field for analysis:

```json
{
  "corrected_transcript": "Full spoken transcript from the video audio."
}
```

The script output is raw local Whisper ASR. The skill then corrects obvious ASR errors using the video context (tool names, numbers, common phrases) before delivery, keeps the speaker's wording and structure, and marks anything uncertain as `needs_verification`.

Metadata-only inspection is separate:

```powershell
python scripts/extract_copy.py --url "https://example.com/video.mp4" --mode parse
```

Titles, captions, hashtags, descriptions, and series labels are source metadata. They should not be used as the extracted spoken copy. The JSON output includes `corrected_transcript` when transcription succeeds, so it can be fed into `scripts/prepare_corpus.py` or analyzed directly with the skill.

If dependencies are missing, install them and retry extraction instead of asking the user to provide the transcript first.

## References

- `references/analysis-schema.md`: how to extract useful features from each sample
- `references/input-formats.md`: accepted input shapes and normalization rules
- `references/output-templates.md`: repeatable formats for analysis, generation, and reusable prompts
- `references/platform-workflows.md`: adaptation notes for Douyin, Xiaohongshu, Bilibili, Kuaishou, and generic short-video channels
- `references/generation-rubric.md`: final quality and originality checks

## Prepare a local corpus

Merge local `.txt`, `.md`, or `.json` transcript files into one Markdown corpus:

```powershell
python scripts/prepare_corpus.py tests/fixtures -o work/corpus.md
```

The script accepts JSON fields named `corrected_transcript`, `transcript`, `text`, or `content`.

Run the smoke test:

```powershell
python tests/smoke_test.py
```

## Design principles

- Reuse structure, not distinctive wording
- Preserve spoken rhythm instead of polishing into essays
- Keep facts separate from style
- Prefer small reusable formulas over broad "viral copy" claims
- Default to medium similarity unless the user asks otherwise

## Limitations

- This skill does not crawl social platforms or bypass platform access controls.
- Link extraction is best effort and depends on public URL availability, platform page changes, `ffmpeg`, and local Whisper dependencies.
- Generated scripts are not guaranteed to perform well on any platform.
- Factual claims from source videos should be verified before reuse.

## License

MIT
