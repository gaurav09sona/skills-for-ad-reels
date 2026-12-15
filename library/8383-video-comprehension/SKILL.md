---
name: video-comprehension
description: >
  Enterprise-grade video/course analysis using Gemini (native video understanding) + a second LLM
  (transcript analysis) + Claude synthesis. Watches every second, captures key visual moments,
  extracts frameworks, generates test suites. Use when "analyze this video", "watch this course",
  "comprehend this", "study this video", "learn from this video", "what does this teach",
  "summarize this video", "I downloaded a course", "analyze these workshops".
  ALSO: for a SHORT social link (Instagram reel, TikTok, YouTube Short, X video), run
  scripts/social-reel-transcribe.py (see "Short Social Reels" below) — do NOT answer from the caption.
  Requires: GEMINI_API_KEY, ffmpeg, whisper CLI, yt-dlp.
---

# Video Comprehension Skill

Multi-model video analysis that produces deep, teach-it-back-level comprehension of any video or course.

Two lanes. Pick the right one FIRST:

| Input | Lane |
|-------|------|
| Short social clip (reel / TikTok / YT Short / X video, under ~20 min) | **Short Social Reels** — one script, done |
| Course, workshop, long video, local file, multi-hour content | **Full Pipeline** (steps 1-8) |

## Short Social Reels (Instagram / TikTok / YT Short / X)

When the input is a SHORT social link, do NOT run the heavy Gemini pipeline and NEVER answer from
the caption. Run the one-shot script:

```bash
python3 scripts/social-reel-transcribe.py "<url>" --json
```

It does: download (yt-dlp, cookie-aware; ScrapeCreators API for Instagram if `SCRAPECREATORS_API_KEY`
is set) → transcript (OpenAI Whisper API if `OPENAI_API_KEY` set, local whisper CLI otherwise) →
summary (Gemini Flash, `claude -p` fallback). Flags: `--pdf` renders a shareable PDF, `--title`
overrides the title, `--json` emits machine-readable output.

Hard rules:
- Instagram usually needs auth: either set `SCRAPECREATORS_API_KEY` (no cookies needed), or provide
  a Netscape cookie file via `INSTAGRAM_COOKIES` env var (defaults to trying a logged-in Chrome).
  If the script reports a cookie error, that is the real blocker — surface it, do NOT fake a
  caption-only answer.
- ffmpeg + ffprobe must be on PATH.
- Clips over ~20 min are refused by the script; use the full pipeline below.

## Full Pipeline Overview

```
VIDEO INPUT
    |
    v
[1] COMPRESS (ffmpeg - 640p, CRF 28 for Gemini upload)
    |
    v
[2] SPLIT if >2.5 hours (Gemini token limit)
    |
    v
[3] GEMINI watches every second (native video understanding)
    |        - Chapter breakdown with timestamps
    |        - All frameworks, models, matrices
    |        - Every slide/whiteboard described
    |        - Key quotes verbatim
    |        - Case studies with numbers
    |        - 10 comprehension questions
    |
    v
[4] WHISPER transcribes full audio (word-level accuracy)
    |
    v
[5] SECOND LLM analyzes transcript (independent perspective)
    |        - Catches what Gemini missed
    |        - Different analytical lens
    |        - Business implementation focus
    |
    v
[6] CLAUDE SYNTHESIS merges both analyses
    |        - Resolves conflicts
    |        - Fills gaps
    |        - Generates unified analysis
    |        - Creates implementation plan for target business
    |        - Builds test suite
    |
    v
[7] OPTIONAL: deploy as an interactive playbook page
```

## Step-by-Step Execution

### Step 1: Receive Video Input
Accept video files from: local path, or URL (yt-dlp).

```bash
# If URL provided, download first
yt-dlp -f "bestvideo[height<=1080]+bestaudio" -o "$WORK_DIR/%(title)s.%(ext)s" "$URL"
```

### Step 2: Compress for Gemini Upload
```bash
ffmpeg -i "$INPUT" -vf "scale=640:-2" -c:v libx264 -crf 28 -preset fast -c:a aac -b:a 64k "$OUTPUT_compressed.mp4" -y
```

### Step 3: Split if Needed
Videos over 2.5 hours MUST be split. Gemini hits token limits on longer content.

```bash
DURATION=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$INPUT")
HALF=$(echo "$DURATION / 2" | bc)

ffmpeg -i "$INPUT" -t $HALF -c copy "${BASE}_part1.mp4" -y
ffmpeg -i "$INPUT" -ss $HALF -c copy "${BASE}_part2.mp4" -y
```

### Step 4: Gemini Video Understanding
Run `scripts/gemini_watch.py` on each part. This is the core — Gemini WATCHES every frame and hears
every word. Needs the `google-genai` package (`pip install google-genai`) and `GEMINI_API_KEY`.

```bash
python3 scripts/gemini_watch.py "$VIDEO_PATH" "$OUTPUT_MD" "$VIDEO_TITLE" ["$BUSINESS_CONTEXT"]
```

The prompt instructs Gemini to:
- Break video into logical chapters with timestamps
- Extract EVERY framework, model, matrix, formula
- Capture 10-15 verbatim quotes
- Describe every slide, whiteboard, and on-screen graphic
- Document all examples and case studies with specific numbers
- List every actionable step
- Apply to target business context (pass as 4th arg)
- Generate 10 comprehension test questions

The script enforces a >10KB quality gate itself: short/empty responses fall through to the next
model in the fallback chain (3.5 Flash → 3.1 Pro Preview → 2.5 Pro) and it exits non-zero if none
produce usable output. The reel summarizer uses the `gemini-flash-latest` alias, which auto-tracks
Google's newest Flash model.

### Step 5: Whisper Transcription
```bash
ffmpeg -i "$INPUT" -vn -acodec pcm_s16le -ar 16000 -ac 1 "$AUDIO.wav" -y
whisper "$AUDIO.wav" --model medium --output_dir "$OUTPUT_DIR" --output_format txt --language en
```

### Step 6: Second-Model Transcript Analysis
Send the whisper transcript to a DIFFERENT strong model (GPT, Claude, etc.) for an independent
analysis. The point is a second, uncorrelated perspective on the same material:
- Framework extraction from a pure text perspective
- Nuances Gemini might miss from visual-only analysis
- Business strategy recommendations
- Contrarian perspectives and edge cases

### Step 7: Claude Synthesis
Read both analyses. Merge into a unified knowledge document:
- Resolve any contradictions (visual vs text analysis)
- Fill gaps from either analysis
- Generate unified framework list
- Create business-specific implementation plan
- Build comprehensive test suite (20+ questions)
- Produce executive summary

### Step 8: Optional Deployment
Package the synthesis as an interactive page (executive summary, chapters, frameworks,
implementation plan, interactive test suite) and deploy to your host of choice.

## Output Structure

```
$VIDEO_NAME/
  raw/                    # Original video files
  compressed/             # Compressed for Gemini
  parts/                  # Split parts (if needed)
  gemini/                 # Gemini analyses (one per part)
  transcript/             # Whisper transcription
  second-model/           # Independent transcript analysis
  synthesis/              # Claude merged analysis
    MASTER_ANALYSIS.md    # The unified document
    IMPLEMENTATION.md     # Business-specific action plan
    TEST_SUITE.md         # Comprehension questions
```

## Business Context Injection

When analyzing for a specific business, provide context upfront:
- Business name and what it does
- Pricing model
- Target customer
- Current constraints

This gets injected into ALL model prompts (Gemini via the 4th arg to gemini_watch.py) so every
analysis is tailored.

## Quality Gates

1. Gemini analysis must be >10KB per video segment (enforced inside gemini_watch.py)
2. Second-model analysis must identify at least 5 frameworks (otherwise re-prompt)
3. Test suite must have 20+ questions across all segments
4. Every framework must have a business-specific implementation note

## Important Notes

- NEVER take screenshots on a timer. Take them when there is meaningful visual content.
- Gemini handles visual comprehension natively — it watches every frame.
- Videos over 2.5 hours MUST be split or Gemini hits token limits.
- Long videos are large; keep working files on a scratch/external volume.
