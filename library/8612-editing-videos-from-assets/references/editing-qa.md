# Editing and QA contract

Read this once the edit direction is chosen, including a brief already supplied
by the user.

## Working state

Keep originals read-only. Store manifests, frames, proxies, transcripts,
subtitles, timelines, graphs, logs, and candidates in the work directory. Put
only QA-approved deliverables in the output directory.

## Timeline v2

The root records `schema_version`, `selected_proposal`, `preset`, `audio_mode`,
`subtitle`, and ordered `segments`. Each segment records:

| Field | Requirement |
| --- | --- |
| `id` / `shot_id` / `asset_id` | Unique segment ID, selected shot ID, and its exact manifest asset ID |
| `source_in` / `source_out` | Valid video range; both `null` for images |
| `duration` / `speed` | Positive output duration and supported speed |
| `framing` | `fit` or evidence-safe `crop` |
| `transition` | `cut` with zero duration, or bounded `crossfade` |
| `audio` | Keep or mute source audio; optional range, offset, gain, fades |
| `text` | Short visible title or `null`; top-aligned for the segment's duration and carried through its transitions |

Use [timeline.schema.json](timeline.schema.json) as the authoritative structure.
Use [export-presets.md](export-presets.md) for canvas and quality settings.

The renderer writes title ASS files next to the candidate in `<stem>-titles/`.
Titles work even when `subtitle.mode` is `none`; burned dialogue subtitles are
applied separately at the bottom. Check the preview for glyph availability and
line wrapping. Keep `text` brief; use the existing ASS subtitle input for more
elaborate text timing or styling, without claiming the segment field supports it.

## Subtitle rules

Transcribe only assets with audio. Use 16 kHz mono extraction, VAD, word
timestamps, and detected language. Map a kept word from source to output as
`output_start + (word_time - source_in) / speed`. Exclude cut words. Keep no more
than two lines, about 18 CJK characters per line, and 1–6 seconds per caption.
Do not repair low-confidence speech by guessing. If a local font cannot display
the text, deliver SRT or omit burned subtitles and disclose the limitation.

## Preflight and rendering

Resolve `validate_selection.py` errors before proposals. `render_timeline.py`
already invokes selection and timeline validation. Supply both `shots.json` and
`selection.json`: every video segment must reference a `selected` shot and stay
inside both its shot range and recommended range; every image must reference a
selected image shot. Reinspect changed sources and refresh dependent artifacts. Normalize
timestamps, orientation, SAR, canvas, CFR, and pixel format before composition.
Use cuts by default, light motion on stills, and crossfades only when selected.
Export H.264 MP4, 30 fps, `yuv420p`, and fast-start metadata. Source audio may be
trimmed, faded, offset, limited, and AAC encoded. Never introduce a separate
background-music input.

## QA and repair

Run `qa_output.py` on a candidate. Probe and fully decode it; verify video stream,
dimensions, pixel format, and duration. Review black, freeze, silence, and
loudness diagnostics. Sample the opening, ending, cuts, crops, transitions, and
titles and subtitles visually before delivery. A technical QA pass establishes
decoding and format checks; it does not establish readable text or a good edit.

For a failure, change only the responsible segment, filter, subtitle, or source
audio decision. Revalidate, rerender, and rerun QA. Make at most two automatic
repair attempts. Never promote a candidate while a critical check fails.

## Production note

Record selected proposal, final filename, codec, dimensions, frame rate,
duration, source-audio mode, subtitle mode, used and excluded assets, deviations,
warnings, and the pass/fail result of each QA category.
