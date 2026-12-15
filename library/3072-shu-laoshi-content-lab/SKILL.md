---
name: shu-laoshi-content-lab
description: Distill and apply a Shu Laoshi-inspired short-video content system for Douyin/TikTok-style copywriting, creator account analysis, topic ideation, script drafting, sample breakdowns, and content operation planning. Use when the user mentions 叫我舒老师, 舒老师, 文字科学, short-video marketing copy, creator sample analysis, imitation with transformation, topic selection, script creation, or account operations based on a collected sample library.
---

# Shu Laoshi Content Lab

Use this skill to turn raw short-video samples into a reusable content operating system: account positioning, topic logic, hook patterns, script structures, language moves, case framing, conversion paths, and weekly operating plans.

Do not copy protected wording or impersonate the creator. Extract transferable patterns, then produce transformed drafts for the user's own audience, offer, and voice.

## Workflow

1. Clarify the user's target:
   - `breakdown`: analyze one or more samples.
   - `topic`: generate topic candidates.
   - `script`: write short-video scripts.
   - `rewrite`: transform a draft toward the learned pattern.
   - `operation`: plan account positioning, content columns, cadence, and conversion.
2. Check whether sample files exist. Prefer `data/samples.csv`, `data/samples.jsonl`, or pasted transcripts.
3. If raw samples exist, run `scripts/analyze_samples.py` to produce a Markdown report.
4. Load only the references needed for the task:
   - `references/sample-schema.md` for sample collection fields and formats.
   - `references/creator-profile.md` for the current distilled account positioning and pattern hypotheses.
   - `references/distilled-patterns.md` for the transferable content formulas, signature moves, and script structures.
   - `references/breakdown-framework.md` for analysis dimensions.
   - `references/output-patterns.md` for output templates.
5. Produce transformed outputs that retain the method, not the original phrasing.

## Sample Pipeline

Accept any mix of:

- CSV exported from a spreadsheet.
- JSONL, one video sample per line.
- Markdown notes copied from Douyin, Feishu, Notion, or manual viewing.
- Pasted transcripts or video subtitles.

For batch work, ask the user to put materials under `data/`:

```text
data/
├── samples.csv
├── links.txt
├── samples.jsonl
└── raw-notes.md
```

If the user only provides links, put one link per line in `data/links.txt`, then initialize sample rows:

```bash
python3 scripts/links_to_samples.py data/links.txt --out data/samples.csv
```

After the rows exist, open each public link when needed and fill title, cover text, transcript, metrics, tags, and comments as available. If Douyin blocks public extraction, ask the user for exported captions, copied share text, screenshots, or authenticated browser access rather than inventing missing fields.

Then run:

```bash
python3 scripts/analyze_samples.py data/samples.csv --out reports/sample-analysis.md
```

If saved Douyin aweme detail JSON files exist under `reports/`, extract audio and generate ASR transcripts:

```bash
.venv/bin/python scripts/download_audio_from_details.py 'reports/aweme-detail-*.json' --out-dir media
for f in media/*.wav; do id=${f##*/}; id=${id%.wav}; out=transcripts/${id}.small.txt; if [ -f "$out" ]; then echo "skip $id"; else .venv/bin/python scripts/transcribe_audio.py "$f" --out "$out" --model small; fi; done
.venv/bin/python scripts/update_transcripts_from_files.py data/samples.csv --transcripts-dir transcripts --suffix .small.txt
python3 scripts/analyze_samples.py data/samples.csv --out reports/sample-analysis.md
```

Treat ASR as working transcripts, not official subtitles. Keep obvious recognition errors in mind during close reading.

## Analysis Rules

Separate observations from conclusions:

- Observation: words, structure, hooks, topics, examples, engagement signals.
- Inference: likely positioning, audience desire, persuasion strategy, reusable pattern.
- Application: how to adapt the pattern to the user's own account.

Use a three-layer output:

1. `What happened in the sample`
2. `What pattern it reveals`
3. `How to reuse it without copying`

## Generation Rules

When generating topics, scripts, or plans:

- Start from the user's niche, audience, offer, and credibility source.
- Use the sample library as a pattern bank, not as text to paraphrase.
- Make the hook concrete and opinionated.
- Prefer conflict, counterintuitive judgment, product-as-person, hidden cost, misunderstood value, or business-model tension.
- Include a short reason for each topic or script structure so the user can learn the system.
- Mark uncertain conclusions when sample coverage is thin.

## Quality Bar

Before finalizing, check:

- Does this sound like a transformed application instead of a clone?
- Is the audience specific enough?
- Is the opening useful in the first 3 seconds?
- Is there one clear claim rather than several loose observations?
- Does the script contain a case, contrast, or imageable example?
- Is the conversion step natural and non-pushy?

## Useful Commands

Create an empty CSV template:

```bash
python3 scripts/analyze_samples.py --init-csv data/samples.csv
```

Analyze samples:

```bash
python3 scripts/analyze_samples.py data/samples.csv --out reports/sample-analysis.md
```

Analyze pasted Markdown notes:

```bash
python3 scripts/analyze_samples.py data/raw-notes.md --out reports/raw-notes-analysis.md
```

Download audio from saved detail JSON:

```bash
.venv/bin/python scripts/download_audio_from_details.py 'reports/aweme-detail-*.json' --out-dir media
```

Transcribe one audio file:

```bash
.venv/bin/python scripts/transcribe_audio.py media/7522343734151777551.wav --out transcripts/7522343734151777551.small.txt --model small
```
