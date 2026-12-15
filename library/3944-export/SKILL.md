---
name: export
description: Getting a finished file out of a fenshen project — video, audio, subtitles or an NLE handoff. Use when the user asks to export, render, download, "make me the file", or wants captions as SRT or a timeline for Premiere/Resolve.
---

# Getting the file out

`submit_export` renders what the user has saved. It runs **in their browser tab**
and it is **synchronous** — the call returns when the file exists. There is no
job to poll and nothing to track.

A tab has to be open. With none open the tool is not listed at all, which is the
same answer as "the editor is where this happens".

## Pick the format from what they asked for

| They said | `format` | Notes |
| --- | --- | --- |
| video, MP4, "the file", "render it" | `video` | `codec` defaults to h264 |
| audio, MP3, podcast, "just the sound" | `audio` | `codec` defaults to mp3 |
| captions, subtitles, SRT | `subtitles` | `subtitleFormat` defaults to srt |
| "open it in Premiere / Resolve / Final Cut" | `xml` | FCPXML; set `nleFormat` |

Partial range: `startFrame` / `endFrameExclusive`. The range is half-open and
exporting **does not change the timeline** — so exporting a section to show
someone is safe, and does not need a checkpoint.

## Two things that go wrong

**Unsupported fonts.** `submit_export` answers with `unsupportedFonts` rather
than quietly substituting. Do not pass `confirmFontFallback: true` to get past
it — that decides for the user how their titles look. Offer alternatives from
`search_fonts`, or ask, and only retry with the flag once they have accepted.

**No tab.** Export is not something you can do on their behalf from the backend.
Open their editor with the browser handoff (see `fenshen-basics`) or ask them to
open it, then export.

## After it succeeds

Say the format, the duration and the range you exported — and where the file is.
You cannot watch or hear it, so do not say it looks good or sounds clean. If
they need to know that, ask them to check.

`read_export_history` lists what has already been exported from this project,
which is the cheap way to answer "didn't I already render that?" without
spending another render.

## What this build does not have

There is no server-side render farm here. `submit_render_job` and `track_export`
exist in the editor's own code and are **not** available: the endpoint they need
is not part of fenshen. Browser export is the export. If someone asks for a
queued background render of a two-hour timeline, say that plainly rather than
starting something that cannot finish.
