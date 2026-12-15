# QC checklist

The project's quality contract as a per-output checklist, marked by who
actually performs each item. **Exit codes are not evidence** — every run must
leave a `qc-report.json` and a human-readable summary.

`scripts/qc-video.mjs check <render> --manifest <m> --output-id <id>` runs
everything marked *automated*. `render-final` calls it on every render.

Verdicts are three, not two: **PASS**, **FAIL**, and **INCOMPLETE** — a
critical check (duration, dimensions, fps, format, audio policy, loudness on
a file that has audio) could not be judged, so the file is *unverified*.
INCOMPLETE exits non-zero and must never be read as a pass.

## Source-quality preflight (before any cutting)

A hard-won validation lesson: the criticisms of a finished draft divided into
"normal draft-to-final work" and "problems that were in the recording all
along". The second kind is only cheap to fix here, so run this on the pass-1
contact sheets and say what you find.

| Signal | Why it matters | Ask |
|---|---|---|
| Test-project or placeholder names ("test 1", "asdf", lorem data) | reads as a QA environment, not a product | re-record with realistic project names? |
| Dev tooling visible — devtools, local ports, staging banners, debug tooltips | undermines the "this is real" claim | close them and re-record? |
| Capture artifacts — cursor trails, resize jitter, misaligned window chrome | looks broken at feed scale | re-capture at a fixed window size? |
| Long loading voids / spinners | dead air that cutting can only hide, not fill | warm the caches and re-record? |
| Weak end state — empty list, error toast, half-rendered page | the last beat is the one viewers remember | drive to a populated final state? |
| Finished-state review with no live interaction | produces a museum tour; the story wants at least some live beats | can you click through it live once? |
| In-app identifiers — UUID headers, account chips, workspace names | privacy, and they cannot be masked without covering the UI | re-record on a clean profile? |

**One curated re-record fixes most of these in a single pass** and is the
highest-leverage step available before cutting. Recommend it plainly, with
the specific tells you saw; the user decides.

## Video

| Item | Who | Notes |
|---|---|---|
| Duration within tolerance | automated | `duration`, default ±0.25 s against `outputs[].duration_seconds` |
| Dimensions | automated | `dimensions` |
| Frame rate | automated | `fps`, nominal, ±0.02 |
| Codec and container | automated | `format`; a declared `format` qc-video has no expectation for **FAILS** — an unverifiable declaration is not a pass |
| Pixel format | reported | recorded in the report's stream list; no declared field to check it against yet |
| No blank first/last frame | automated (warn) | `edge_frames`; limited-range black is Y=16, so the threshold is mean luma > 17. A deliberate fade-from-black warns — that is the point |
| No unintended subtitles, overlays, names, private data | **agent + human** | privacy scan and the review surfaces; no script can judge this |
| Critical UI legible at phone size | **agent + human** | extract a frame, view at ~400 px wide; punch-ins are the fix (see editorial grammars) |
| No broken transitions or frozen-source errors | **agent** | frame spot-checks either side of every cut |
| Contact-sheet / selected-frame review | **agent + human** | `edl-tools sheets` produces the sheets |

## Narration and music

| Item | Who | Notes |
|---|---|---|
| Integrated loudness at the declared target | automated | `loudness_integrated`, ±1.0 LUFS. Only judged when a target is passed — the audio plan's `master.target_lufs` supplies it; there is no default, because a default would be a guess about someone else's mix. A file that HAS audio and no target is **INCOMPLETE**, not passed |
| True peak at or below the ceiling | automated | `true_peak` against `master.max_true_peak_dbtp` |
| Audio-stream policy | automated | `audio_policy`; `silent` means **zero** audio streams, not a silent one |
| Music does not swallow first/last words | **agent** | check the duck envelope's lead-in against the first narration onset; `final-report.json` records every breakpoint |
| No clipped, truncated, repeated or hallucinated words | **agent** | listen; a pre-amplified bed that clips is flagged at render time (`max_volume >= -0.1 dB`) |
| Transcription vs the approved script | **not yet automated** | the audio plan carries `segments[].text` so this can be mechanised when a local ASR is chosen; until then, agent work, and say so |
| Intelligible on phone speakers | **human** | |

## Web derivatives

| Item | Who | Notes |
|---|---|---|
| File-size budget | automated | `budget_file_size`, when `outputs[].budgets` declares one |
| Average bitrate budget | automated | `budget_bitrate` |
| Silent outputs contain no audio stream | automated | same `audio_policy` check |
| Loop behaviour | **human** | |
| Browser codec/container compatibility | **human** | the format check proves what the file *is*, not what a target browser accepts |
| Poster/OG dimensions and safe areas | **agent + human** | image outputs get dimensions and format checks only |

## Determinism (render-to-render)

`qc-video determinism <a> <b>` — required whenever a render is repeated and
claimed equivalent.

- **Both files must carry a video stream.** Determinism judges renders; an
  audio-only pair FAILS rather than passing vacuously.
- **Decoded frame counts and video-stream durations must match, checked
  before any per-frame comparison.** ffmpeg's psnr/ssim filters run under
  framesync, which pads the shorter input by repeating its last frame — a
  60-frame render vs a 59-frame render can measure "every frame identical".
  The count check exists because that padding was demonstrated to mask a
  missing frame.
- **Audio stream bytes must hash equal, on every stream** (and the stream
  counts must match). They do: measured identical on both the parity pair
  and two independent `render-final` runs.
- **Video is judged per frame** (PSNR ≥ 30 dB, SSIM ≥ 0.98 on every frame),
  never by whole-file MD5 — video streams are not byte-stable at 70 s
  (measured). The file MD5 is recorded as provenance only.
- Measured references: the hand-built parity pair scored 1567/2100 frames
  identical, worst frame 39.21 dB / 0.993 SSIM; two `render-final` runs of
  the same composition (warm caches) came out **every frame identical**;
  later warm pairs measured 1300–1466/2100 identical, worst frame
  50–52 dB.
- A real regression looks different: a brightness nudge of 0.06 measured
  28.07 dB and failed.
- **Cold first renders are suspect for equivalence receipts.** Measured in
  development: the session's first (cold-cache) render produced an audio
  stream that differed slightly from every warm re-render (difference peak
  ≈ −28 dBFS, RMS −71 dB) and correctly FAILED the audio hash; warm
  back-to-back pairs were byte-identical. Render a determinism pair
  back-to-back, and never use the first render of a cold session as one
  half of an equivalence claim.

## What QC cannot do

QC checks the artefact against what was declared. It cannot tell you the
declaration was right, that the clips show what their labels claim, or that
the copy is honest — those are the EDL's `verification` field, the claims
rule, and the human gates.
