---
name: opentimelineio
description: Use this skill whenever working with OpenTimelineIO (OTIO) — reading, writing, or manipulating .otio / .otioz files; converting between AAF, EDL, FCP7 XML, or FCPX XML via OTIO; building timelines programmatically for ingest into DaVinci Resolve, Premiere, Hiero, or other NLEs; doing RationalTime / TimeRange math; debugging timeline interchange; or any mention of OpenTimelineIO, OTIO, otioconvert, otioview, or otiostat. ALWAYS trigger when the goal is to generate an OTIO file that DaVinci Resolve will import — Resolve has specific compatibility requirements that make naive OTIO output unsafe and can corrupt the destination project.
---

# OpenTimelineIO (OTIO)

OTIO is an editorial interchange format and Python toolkit from the Academy Software Foundation. It represents timelines, clips, transitions, and effects in a structured way and ships with adapters that read/write AAF, EDL, FCP7 XML, FCPX XML, and its own native JSON (`.otio`) and bundle (`.otioz`) formats.

This skill exists because LLMs consistently get OTIO wrong in a few specific ways — confusing the data model, fumbling time math, and producing output that opens fine in `otioview` but corrupts NLE projects on import. The Resolve case is the most dangerous: a malformed OTIO can render a `.drp` project file unopenable, with no recovery short of restoring from autosave.

## When to read which reference file

This SKILL.md is the index. For any non-trivial task, open the relevant reference file before writing code:

- **`data_model.md`** — Schema hierarchy, what holds what, how `tracks` is actually a Stack, MediaReference variants. Read this before constructing or traversing a timeline.
- **`time_handling.md`** — RationalTime, TimeRange, `source_range` vs `available_range` vs `trimmed_range_in_parent()`, drop-frame, rate conversion. Read this before doing ANY arithmetic on time values.
- **`adapters.md`** — Adapter matrix: what survives a round-trip through EDL vs AAF vs FCPX vs native, plugin discovery, install requirements (AAF needs a separate package). Read this before any conversion task.
- **`resolve_compatibility.md`** — **Read this before generating any OTIO destined for DaVinci Resolve.** The full list of structural rules that, if violated, can crash Resolve or corrupt the destination project file. Includes the schema-downgrade pattern.
- **`pitfalls.md`** — The known LLM/human mistakes: float arithmetic on time, deprecated APIs, track-kind case sensitivity, transition spec violations, etc. Skim before building anything.
- **`recipes.md`** — Working code: read/write, build-from-scratch, conform check, marker extraction, format conversion, safe Resolve export.
- **`examples/`** — Reference OTIO files (good and intentionally-broken) plus a runnable validator and test suite. Look here when you want to see what a known-good OTIO actually looks like, or when adding/changing validator rules.

## Minimal mental model

Just enough to navigate; the real model lives in `data_model.md`.

```
Timeline
└─ tracks                       (this IS a Stack — not a list)
   └─ Track (kind="Video"|"Audio")
      └─ Clip | Gap | Transition | Stack (nested)
         └─ Clip has a MediaReference
            (ExternalReference | ImageSequenceReference |
             GeneratorReference | MissingReference)
```

Every Item has a `source_range` (what's used). Every MediaReference has an `available_range` (what exists). Every time value is a `RationalTime(value, rate)` — never a float.

## The non-negotiable rules

These prevent the most common project-corruption and import-failure cases. Each is expanded in the reference files; they are restated here because skipping them is how things break.

1. **Read `resolve_compatibility.md` before exporting to Resolve.** Always. Even for "simple" cases.
2. **Never do floating-point arithmetic on time values.** Use `RationalTime` and the `opentime` helpers. Use `rescaled_to()` for rate conversion.
3. **Use `find_clips()`, not the deprecated `each_clip()`.** Same for `find_children()` over `each_child()`.
4. **Use the `TrackKind` enum, not raw strings.** `otio.schema.TrackKind.Video`, not `"video"` or `"VIDEO"`.
5. **Format `target_url` as a `file://` URI**, especially on Windows. Use `pathlib.Path(p).as_uri()` — never paste raw Windows backslash paths.
6. **A Track's children must all share the track's frame rate**, or you'll get cumulative drift. If a clip arrives at a different rate, `rescaled_to()` it onto the track rate before appending.
7. **Transitions cannot extend past their adjacent clips' durations**, and two transitions cannot be adjacent without a Clip or Gap between them. OTIO does not enforce this; Resolve crashes on it.
8. **Always validate before committing.** Round-trip through `otioview` and run `otiostat` on the output. For Resolve, also test-import into a throwaway project before touching anything real.

## Workflow expectations

For any non-trivial OTIO task:

1. Identify the input format and the target format (or in-memory operation).
2. Open the relevant reference file(s).
3. Sketch the data model transformation in plain language before writing code — what's the source structure, what's the target structure, where do time values get rescaled, where do MediaReferences get rewritten?
4. Write the code using `RationalTime`, the `TrackKind` enum, and `find_clips()`.
5. Validate: `otiostat output.otio`, then `otioview output.otio` to inspect.
6. If destined for Resolve, follow `resolve_compatibility.md` end-to-end including the schema downgrade and the safe-export checklist.

## Tooling

- **`otioview`** — GUI inspector. First line of debugging. If it can't open the file, no NLE will.
- **`otiostat`** — Prints structural statistics and surfaces obvious problems (zero-duration clips, missing references, etc.).
- **`otioconvert -i in.X -o out.Y`** — Format conversion via the adapter system.
- **`otiopluginfo`** — Lists installed adapters and what extensions/types they handle.
- **`otiocat`** — Dumps OTIO as JSON for grepping and diffing.

## Install reminders

```bash
pip install opentimelineio          # core + native + EDL + FCP7 XML + FCPX XML
pip install otio-aaf-adapter        # AAF — separate package, requires pyaaf2
```

The AAF adapter is **not** built in. Don't assume it's available.

## When NOT to use this skill

- General NLE scripting that doesn't touch OTIO (use the NLE's own scripting API directly — Resolve's `DaVinciResolveScript`, Premiere's CEP/UXP, etc.).
- Direct `.drp` (Resolve project file) manipulation — that's a SQLite/proprietary container, not an OTIO concern.
- Plain video processing (FFmpeg, etc.) where no timeline data is involved.
