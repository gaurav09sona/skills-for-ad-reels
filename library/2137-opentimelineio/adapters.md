# OTIO Adapters

Adapters convert between OTIO's in-memory schema and a specific file format. Each adapter loses different information. This file documents the matrix and the install requirements.

## Built-in vs. plugin adapters

`pip install opentimelineio` ships with these adapters built in:

- **`otio_json`** — Native `.otio` (JSON). Lossless. Always prefer this for OTIO-to-OTIO workflows.
- **`otioz`** — `.otioz` bundle. The OTIO file plus all referenced media zipped together. Lossless for OTIO; useful for handoff.
- **`cmx_3600`** — CMX EDL (`.edl`).
- **`fcp_xml`** — Final Cut Pro 7 XML (`.xml`). Premiere also reads/writes this format.
- **`fcpx_xml`** — Final Cut Pro X XML (`.fcpxml`).

These require a separate install:

- **`otio-aaf-adapter`** — AAF (`.aaf`). `pip install otio-aaf-adapter`. Depends on `pyaaf2`.

There are many community adapters out in the wild — `otio-mlt-adapter`, `otio-cdl-adapter`, `otio-premiereproject` (reads `.prproj`), and so on. List what's actually installed with:

```bash
otiopluginfo
```

or programmatically:

```python
import opentimelineio as otio
otio.adapters.available_adapter_names()
otio.adapters.suffixes_with_defined_adapters()
```

## What survives a round-trip

Concise version. "→" means information that survives going **out** of OTIO into that format.

| Information | otio_json | otioz | EDL | FCP7 XML | FCPX XML | AAF |
|---|---|---|---|---|---|---|
| Multiple video tracks | ✓ | ✓ | ✗ (V1 only) | ✓ | ✓ | ✓ |
| Multiple audio tracks | ✓ | ✓ | partial | ✓ | ✓ | ✓ |
| Source paths | ✓ | embedded | reel name only | ✓ | ✓ | ✓ |
| Transitions | ✓ | ✓ | partial | ✓ | ✓ | ✓ |
| Markers | ✓ | ✓ | comments | ✓ | ✓ | ✓ |
| Effects (opaque) | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ |
| Speed changes | ✓ | ✓ | partial | ✓ | ✓ | ✓ |
| Image sequences | ✓ | ✓ | ✗ | ✓ | ✓ | partial |
| Generators (slug, color bars) | ✓ | ✓ | ✗ | partial | partial | partial |
| Nested compositions | ✓ | ✓ | ✗ | partial | ✓ | ✓ |
| Metadata (arbitrary) | ✓ | ✓ | ✗ | partial | partial | partial |

For anything beyond simple video-track structure, prefer FCPX XML or AAF over EDL or FCP7 XML.

## Reading and writing

```python
import opentimelineio as otio

# Read — adapter inferred from extension
tl = otio.adapters.read_from_file("edit.otio")
tl = otio.adapters.read_from_file("edit.edl")
tl = otio.adapters.read_from_file("edit.aaf")

# Read with explicit adapter (when extension is ambiguous or wrong)
tl = otio.adapters.read_from_file("edit.xml", adapter_name="fcp_xml")
tl = otio.adapters.read_from_file("edit.xml", adapter_name="fcpx_xml")

# Read from string
tl = otio.adapters.read_from_string(json_string, adapter_name="otio_json")

# Write
otio.adapters.write_to_file(tl, "edit.otio")
otio.adapters.write_to_file(tl, "edit.edl", rate=24)            # EDL needs rate
otio.adapters.write_to_file(tl, "edit.fcpxml", adapter_name="fcpx_xml")

# Write to string
s = otio.adapters.write_to_string(tl, adapter_name="otio_json")
```

## Per-adapter notes

### `otio_json` (native `.otio`)

Lossless, JSON-formatted, human-readable, version-tagged. Supports the schema downgrade mechanism — if writing for an older consumer (like Resolve's bundled OTIO), pass `target_schema_versions`:

```python
otio.adapters.write_to_file(
    tl,
    "edit.otio",
    target_schema_versions={"Clip": 2, "Timeline": 1},  # see resolve_compatibility.md
)
```

### `otioz` (`.otioz` bundle)

A zip archive with:
- `content.otio` — the timeline JSON
- `media/` — referenced media files
- `version.json` — bundle version manifest

OTIO rewrites every `target_url` in the contained timeline to point at the bundled `media/` paths.

```python
# Write a bundle, copying media into it
otio.adapters.write_to_file(
    tl, "edit.otioz",
    media_policy=otio.adapters.otioz.MediaReferencePolicy.AllMissing
    # or .ErrorIfNotFile, or .DoNotCopy
)
```

If you build a `.otioz` manually with Python's `zipfile`, you can produce a bundle with paths or structure that Resolve refuses to open. **Don't.** Use the adapter.

### `cmx_3600` (EDL)

Severely lossy. Single video track, limited audio, reel names instead of file paths, transitions barely supported, no nested anything.

EDLs don't carry a frame rate, so you must specify it on read:

```python
tl = otio.adapters.read_from_file("edit.edl", rate=24)
# Or, for messy EDLs with timecode mismatches:
tl = otio.adapters.read_from_file("edit.edl", rate=24, ignore_timecode_mismatch=True)
```

Known EDL adapter bugs to be aware of:
- Three-clip transition handling has historical bugs in the duration calculation; sanity-check transition durations after read.
- The frame-rate-mismatch error message can report rate as `0.000000`; the actual rate it tried is the one you passed as `rate=`.

### `fcp_xml` (FCP7 XML)

The format used by Final Cut Pro 7 and read/written by Premiere Pro. Decent fidelity for cuts-and-fades editing. Frame-rate handling has rounding edge cases — clips imported from FCP7 XML at 23.976 into a 29.97 timeline have caused cumulative drift bugs (a known historical issue).

If you're going FCP7 XML → OTIO → Resolve, validate the time math on a sample first.

### `fcpx_xml` (FCPX XML)

Higher fidelity than FCP7 XML. Better for nested compositions, multicam, and effects metadata. Resolve imports FCPX XML well; if you have a choice between FCPX XML and FCP7 XML for a Resolve target, FCPX XML usually round-trips better.

### `otio-aaf-adapter` (AAF)

Highest fidelity for Avid pipelines. Quirks:

- Separate package: `pip install otio-aaf-adapter`. Depends on `pyaaf2`.
- Nested compositions are partially supported — deeply nested AAFs may flatten unexpectedly.
- Audio handling has historically had edge cases around track grouping and pan/level keyframes.
- Round-tripping AAF → OTIO → AAF is **not** byte-identical and can lose Avid-specific metadata.

## CLI tools

```bash
otioview edit.otio                        # GUI inspector — first thing to try when debugging
otiocat edit.otio                         # dumps as JSON to stdout
otiostat edit.otio                        # structural statistics
otiopluginfo                              # list installed adapters

otioconvert -i in.edl -o out.otio --input-args "rate=24"
otioconvert -i in.aaf -o out.fcpxml
otioconvert -i in.otio -o out.otioz       # bundle media
```

## Adapter arguments

Read/write functions accept arbitrary keyword arguments and pass them to the adapter. Common ones:

```python
# EDL
otio.adapters.read_from_file("e.edl", rate=24, ignore_timecode_mismatch=True)
otio.adapters.write_to_file(tl, "e.edl", rate=24, style="nucoda")

# OTIO native
otio.adapters.write_to_file(tl, "e.otio", target_schema_versions={...})

# OTIOZ
otio.adapters.write_to_file(tl, "e.otioz", media_policy=...)
```

When using `otioconvert`, pass adapter args via `--input-args` and `--output-args`:

```bash
otioconvert -i in.edl -o out.otio --input-args "rate=24,ignore_timecode_mismatch=True"
```

## Schema versioning across adapters

OTIO's schema can evolve between releases. Each `SerializableObject` has a `schema_name` and `schema_version`. When OTIO reads JSON written by an older library, it auto-upgrades. When you write JSON, you can request a downgrade:

```python
# What schema versions does this OTIO library use?
print(otio.SCHEMA_UPGRADE_FUNCTIONS_BY_VERSION)

# Downgrade on write — use this to target older consumers like Resolve
otio.adapters.write_to_file(
    tl, "for_resolve.otio",
    target_schema_versions={"Clip": 2, "Timeline": 1, "ExternalReference": 1, ...}
)
```

The exact target dict depends on what version the consumer ships. For Resolve specifics, see `resolve_compatibility.md`.
