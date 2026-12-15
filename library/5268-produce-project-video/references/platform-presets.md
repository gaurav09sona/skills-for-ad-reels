# Platform presets

Starting points for the preflight interview. **Recommendations only** — every
one of these is asked with a reason and decided by the user (SKILL.md
non-negotiable 3). Nothing here is a default the pipeline may apply silently.

## Historical Route parity measurement

This table preserves the earlier Route parity study. It is historical
measurement evidence, not the current release status: the README now shows
the later human-accepted IdeaSense and Route deliveries. In this study, the
original Route promo was human-accepted; its M1 rebuild was rendered and
QC-passed only, with no `HUMAN_ACCEPTED` gate record.

| Field | Value | Evidence |
|---|---|---|
| Platform | LinkedIn (project/feed post) | shipped Route promo (human-accepted) |
| Dimensions | 1080 × 1350 (4:5) | shipped + rebuilt |
| fps | 30 | shipped + rebuilt |
| Duration | 70 s | shipped + rebuilt |
| Audio | narration + music | shipped |
| Subtitles | none — the owner's explicit choice | manifest comment |
| Loudness | −16 LUFS integrated, true peak ≤ −1.5 dBTP | shipped master; rebuild measured −16.2 / −3.1 (rendered + QC PASS, not human-accepted) |
| Size | 24.1 MB shipped, 22.5 MB rebuilt | ffprobe |

Everything below this line is a conventional starting point, **not measured
by this project**. Re-measure before treating any of it as a benchmark.

## Conventional geometries to offer

| Where | Geometry | Note |
|---|---|---|
| Feed post (LinkedIn, X, Facebook) | 1080 × 1350 (4:5) | the tallest shape most feeds render without cropping |
| Square | 1080 × 1080 | safest across embeds |
| Landscape / site embed / YouTube | 1920 × 1080 (16:9) | the only shape that shows a 16:9 recording without insets |
| Vertical (Reels, Shorts, TikTok) | 1080 × 1920 (9:16) | demands designed scenes; a screen recording recropped to 9:16 is unreadable |
| Website hero loop | 1920 × 1080, silent, short | silent means **no audio stream** — QC checks that literally |
| Poster / OG frame | 1200 × 630 image output | an output, never a story kind |

## Aspect ratio is a design decision, not a crop

A 16:9 screen recording never becomes 4:5 or 9:16 by recropping — that throws
away the UI the story is about (a measured lesson, not a taste call). The
renderer insets the
footage at its own aspect into a designed frame, and per-beat punch-ins are
what make dense UI readable at feed scale.

## Duration

Ask, do not assume. `story.target_duration_seconds` drives the script; each
output's `duration_seconds` is that deliverable's own constraint and may
differ (an 8 s hero loop can come from a 70 s story). The one data point here:
70 s carried eight narration segments and twelve footage beats comfortably.

## Subtitles

Asked per output, never defaulted, and recorded per output. Burned-in
subtitles are a rendering commitment (they change the composition); sidecar
files are not. Whichever is chosen, the **language is a per-output manifest
decision** — the renderer refuses to infer it from the UI language of the
recording (a validation draft once shipped the wrong caption language
exactly that way).

## Budgets

`outputs[].budgets` (`max_file_size_bytes`, `max_avg_bitrate_kbps`) is checked
by QC when declared and skipped when not. No numbers are recommended here:
the historical rebuild supplied one measurement (22.5 MB / ~2570 kbps at
1080 × 1350 × 70 s), and one measurement is not a benchmark.
