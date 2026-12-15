# Architecture

AI Video Director ships agent skills and prompt compilers for two video
generation models — **Seedance 2.5** (ByteDance) and **MiniMax H3** (Hailuo) —
behind **one** unified director protocol.

## Pipeline

```text
VideoProjectSpec (one unified protocol, model-agnostic)
  → validate_spec()            schema + per-model hard constraints
  → route()                    pick compiler by spec["model"]
  → model-specific compile()   Seedance 2.5 or MiniMax H3 prompt grammar
  → validate_generation_request()  schema + per-model constraints again
  → GenerationRequest          provider-ready output
```

Nothing flows from one model's capability data into the other. Constraints
(duration limits, allowed modes) are always resolved from **per-model data**:
`models/<model-id>/capability.yaml` when present, built-in defaults otherwise
(Seedance 2.5 max 30s; MiniMax H3 4–15s).

## File layout

```text
schemas/
  video-project.schema.json        VideoProjectSpec — the unified protocol
  shot-plan.schema.json            ordered shot list with continuity notes
  reference-manifest.schema.json   reference assets, roles, attribution
  generation-request.schema.json   compiler output contract
models/
  seedance-2.5/capability.yaml     per-model facts (facts pipeline owned)
  minimax-h3/capability.yaml
sources/
  official-sources.yaml            vendor docs/demos with verified_at dates
  third-party-providers.yaml       third-party providers, kept separate
src/ai_video_director/
  router.py                        route(spec) + AVAILABLE_MODELS metadata
  validators.py                    schema + hard per-model constraints
  source_registry.py               recency checks over sources/*.yaml (supports sources and third_party_sources)
  compilers/
    seedance_25.py                 compiler (separate workstream)
    minimax_h3.py                  compiler (separate workstream)
tests/                             pytest suite; never imports compilers
```

## Compiler interface contract

Each compilers module MUST implement exactly this:

```python
def compile(spec: dict, manifest: dict | None) -> dict:
    '''Compile a validated VideoProjectSpec into a generation request.

    Returns a dict conforming to schemas/generation-request.schema.json.
    Raises ai_video_director.validators.ValidationError with a clear,
    actionable message on any model constraint violation.
    '''
```

Contract details:

- `spec` arrives **already validated** by `validate_spec()`. Compilers may
  assume schema validity but must still enforce constraints that depend on the
  compiled result (e.g. mode-specific reference requirements).
- `manifest` is an optional reference manifest
  (`reference-manifest.schema.json`). When the chosen mode needs reference
  assets (first frame, last frame, ref2va inputs), the compiler reads them
  from the manifest and embeds them in the request's `reference_manifest`.
- The returned dict MUST set `model` to the compiler's own model. The router
  re-validates the output with `validate_generation_request()` and rejects a
  compiler that emits another model's requests.
- `ValidationError` (a `ValueError` subclass) is imported from
  `ai_video_director.validators`. Messages must say what is wrong and what to
  change — never bare assertion failures.

## Evidence and constraint philosophy

1. **Every dynamic fact carries evidence.** Specs and generation requests
   include an `evidence` block: `evidence_level`
   (`official-doc` / `official-demo` / `third-party` / `unverified`),
   `checked_at` (ISO date), and `source_url`.
2. **Official and third-party data never mix.** Third-party provider
   parameters live in `provider` blocks and `sources/third-party-providers.yaml`.
   They must never appear in official capability files.
3. **Constraint violations are hard errors.** Validators raise; nothing is
   silently clamped, rounded, or retried with different parameters.
4. **No silent capability inheritance.** A mode or limit from Seedance 2.5 is
   never assumed valid for MiniMax H3 or vice versa. The generation-request
   schema's `mode` enum is the *union* of both models; per-model validity is
   enforced in code against per-model data.
5. **Graceful absence.** Missing `sources/*.yaml`, `capability.yaml`, or
   compiler modules produce warnings or dedicated errors
   (`CompilerNotAvailableError`), never tracebacks from unrelated layers.

## P0 acceptance rules

- MiniMax H3 requests are **never longer than 15 seconds** (and never shorter
  than 4 seconds). Violations raise `ValidationError`.
- Seedance 2.5 requests stay within the model max (30s default, from
  capability data when present). Longer timelines are expressed through the
  official `video-extension` mode — at most two extensions, each its own
  generation within the 30s cap — never by exceeding the per-request limit.
  Seedance 2.5 modes: `text-to-video`, `image-to-video`, `video-extension`,
  `video-edit`. MiniMax H3 modes: `text-to-video`, `first-frame`,
  `last-frame`, `first-last-frame`, `ref2va`.
- Third-party provider parameters never appear in official capability files.
- `pytest -q` passes without importing `ai_video_director.compilers`.
- `ruff check src tests evals` is clean (line length 100, target Python 3.10).
- H3 Ref2VA video/audio references carry measured `duration_seconds`; the compiler rejects missing, out-of-range, or over-15-second aggregate durations.
