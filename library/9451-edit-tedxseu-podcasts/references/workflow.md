# TEDxSEU Long-Form Podcast Workflow

## 1. Intake and Inventory

Inspect the project itself before proposing edits:

- raw audio and backup recordings
- episode proposal, guest notes, interview outline, and naming conventions
- ASR and music-generation API documentation
- existing transcripts, plans, noise reports, music candidates, and renders
- required exclusions, publication constraints, and target duration

Create a simple source inventory with file path, duration, sample rate, channels, likely speaker coverage, and known defects. Never expose API keys while reading local documentation.

## 2. ASR and Speaker Mapping

Transcribe from an unprocessed or lightly filtered proxy. Strong denoising can damage recognition.

Normalize output to:

```json
{
  "source_file": "recording_01.wav",
  "segments": [
    {
      "id": "seg_0001",
      "speaker": "host_1",
      "start": 12.42,
      "end": 18.91,
      "text": "..."
    }
  ]
}
```

Correct guest names, show names, production names, character names, and repeated specialist terms. Speaker labels need to be consistent enough for editorial decisions; they do not need forensic perfection.

## 3. Content Map and Paper Edit

Before cutting audio, divide the interview into semantic blocks. For each block record:

- source range and speakers
- topic and short summary
- narrative role
- specificity and novelty
- emotional value
- dependencies on earlier context
- keep, shorten, move, review, or remove recommendation
- cold-open potential
- audio quality

Then define:

- one-sentence episode thesis
- intended listener experience
- target duration range
- required chapters or story arcs
- sensitive or explicitly excluded source ranges
- material that must remain continuous

When the structure is uncertain, prepare two or three paper-edit options. Do not render several full-length versions before the editorial differences are clear.

## 4. Dialogue Editing

Build the main narrative from source ranges, not from destructively exported fragments.

Use these default priorities:

1. Remove setup chatter, repeated confirmations, dead starts, and passages with no editorial value.
2. Tighten host questions that are slow or repetitive.
3. Preserve guest explanations as coherent passages.
4. Preserve the setup, action, and reflection of important stories.
5. Keep live creative demonstrations substantially continuous while removing equipment searches and unrelated interruptions.
6. Use history or background only when it explains the guest's method or the episode thesis.
7. Give personal-growth material enough duration to feel like an arc rather than disconnected anecdotes.

Record every keep/remove decision in the plan or editorial notes.

## 5. Noise Analysis and Auditions

Inspect representative regions:

- steady speech
- quiet speech
- short pauses between words
- longer room-tone gaps
- rain, HVAC, traffic, handling noise, and transient disturbances

Useful analysis includes RMS/noise-floor estimates, spectrograms, frequency-band energy, and listening tests. Measurements identify the problem; listening decides whether the treatment works.

Create short candidates before processing the full episode:

- conservative speech enhancement
- stronger speech enhancement
- optional expander or VAD/envelope treatment

Compare intelligibility, consonants, room-tone continuity, pumping, and fatigue. For the LingoPunk project, the accepted result was DeepFilterNet3 at 80% processed and 20% dry with no expander or ASR envelope. Treat that as a proven starting point, not a universal setting.

## 6. Intro Montage and Music

The default cold open is approximately one minute and uses several quotes:

1. a concrete or surprising claim
2. a short host question or connective line
3. a vivid example, conflict, or emotional turn
4. a final line that creates forward momentum
5. sonic logo or formal show introduction

Keep quotes independently understandable and avoid inventing a false exchange.

Create a music brief from the episode's narrative:

- core emotions
- desired energy and pacing
- instruments or texture
- dialogue space
- unsuitable styles
- required duration and edit points

Generate multiple instrumental candidates. Reject vocals, obvious artifacts, dense `1-4 kHz` arrangements, excessive trailer dynamics, or music that dictates an emotion stronger than the conversation supports. Save model, version, prompt, negative prompt, seed, generation date, and selection reason.

Use sidechain ducking or explicit volume automation so music falls under speech and recovers during gaps. Keep the release smooth enough to avoid audible pumping.

## 7. Plan, Validation, and Rendering

Use one neutral plan as the source of truth. Validate:

- source files exist
- source ranges fit media duration
- dialogue items do not overlap accidentally
- excluded source ranges are absent
- IDs are unique
- chapters reference valid timeline positions
- total duration fits the editorial target

Render dialogue and music separately, then mix. Apply light dialogue filtering and dynamics, sidechain music against dialogue, and master the complete program with two-pass loudness normalization.

## 8. Version Packaging

Each version gets a separate directory containing:

```text
VERSION_NAME/
├── episode_plan.json
├── 剪辑文字版.md
├── 版本说明.md
├── episode.master.wav
├── episode.mp3
└── episode.render_report.json
```

For review-heavy iterations, also include:

- relative-to-original removal summary
- relative-to-previous-version change summary
- denoise or intro audition files
- music provenance
- low-confidence cut list

## 9. Final QA

Automated:

- plan validation passes
- expected and rendered duration agree
- integrated loudness is near target
- true peak stays within target
- no clipping
- no unexpected long silence
- all expected files exist
- transcript and chapter positions are plausible

Listening:

- full episode from beginning to end
- cold open clarity and quote order
- host pacing
- guest continuity
- speech cut naturalness
- noise consistency across pauses
- music ducking and recovery
- chapter transitions
- outro timing

Do not call a release final until the full-length listening pass is complete.
