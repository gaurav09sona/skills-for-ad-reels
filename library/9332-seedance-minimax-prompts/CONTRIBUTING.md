# Contributing

Thanks for contributing to `seedance-minimax-prompts`. This project is a
neutral, open-source director layer for AI video prompts — it is not affiliated
with ByteDance or MiniMax. Keep that posture in every contribution: official
facts stay official, third-party claims stay attributed to their source, and
nothing from another repository is copied in.

## Ground rules

- **No third-party copying.** Do not copy prompts, code, images, or text from
  other repositories (see `THIRD_PARTY_SOURCES.md`). Everything here is
  original work with attributed facts.
- **No unlicensed content.** Examples must not use movie/TV/brand IP,
  celebrities, or unlicensed assets.
- **Facts are sourced and dated.** Any capability number you write must be
  verifiable at the `source_url` you provide, with a `checked_at` date.
- **No credentials.** Never commit API keys, tokens, or secrets (see
  `SECURITY.md`).

## Adding an example

Each example lives in `examples/<model-id>/<NN-name>/` with exactly two files:
`spec.yaml` (a `VideoProjectSpec`) and `prompt.txt` (the compiled prompt).

1. **Pick the model** — `seedance-2.5` or `minimax-h3` — and a mode that model
   officially supports (Seedance 2.5: text-to-video, image-to-video,
   video-extension, video-edit; MiniMax H3: text-to-video, first-frame,
   last-frame, first-last-frame, ref2va).
2. **Write the spec** so it conforms to `schemas/video-project.schema.json`.
   Required fields: `spec_version`, `project_goal`, `model`,
   `duration_seconds`, `aspect_ratio`, `subject`, `action`, `evidence`.
   Respect per-model duration caps (Seedance 2.5: 1–30 s per generation;
   MiniMax H3: 4–15 s) and reference limits (Ref2VA: <= 9 images, <= 3 videos,
   <= 3 audio, <= 12 files total).
3. **Validate the spec** — this must pass:

   ```bash
   pip install -e ".[dev]"
   python -c "from ai_video_director.validators import validate_example; validate_example('examples/<model-id>/<NN-name>/spec.yaml')"
   ```

4. **Compile the prompt** and write the output verbatim to `prompt.txt`. The
   prompt must **round-trip**: compiling the spec again must reproduce exactly
   the same `prompt` string you committed (no hand-editing, no drift):

   ```bash
   python - <<'PY'
   import yaml
   from pathlib import Path
   from ai_video_director.router import route

   spec_path = Path("examples/<model-id>/<NN-name>/spec.yaml")
   spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
   prompt = route(spec)["prompt"]
   assert prompt == Path(spec_path.with_name("prompt.txt")).read_text(encoding="utf-8")
   print("round-trip OK")
   PY
   ```

5. Run the full suite (below) and add the example to the layout/example lists
   in `README.md` and `README.en.md` if you want it surfaced there.

## Updating capability facts

Capability and constraint facts live in `models/<model-id>/capability.yaml` and
`models/<model-id>/constraints.yaml`.

- **Every change must bump `checked_at`** to the date you actually re-fetched
  the source, and keep the `source_url` that verifies the fact.
- Official capability files may contain **only official facts**. If a fact
  comes from a third-party wrapper, record it in
  `sources/third-party-providers.yaml` instead — never in the official files.
- When you re-check sources, update `verified_at` (and any fetch-status notes)
  in `sources/official-sources.yaml`. If a source is unreachable, record the
  exact network error and how you verified the content instead of dropping the
  source silently.
- If you change facts that affect compiler behavior (duration limits, modes),
  update the compilers, the skills (`skills/*/SKILL.md`), and the affected
  examples in the same PR so the repository stays internally consistent.

## Tests and lint

```bash
pip install -e ".[dev]"
pytest -q                  # full suite (currently 80 tests)
python -m evals.runner     # rubric and round-trip evals
ruff check src tests evals # lint (line length 100, target Python 3.10)
```

New validation logic or compiler behavior must come with pytest tests in
`tests/`.

## PR checklist

- [ ] `pytest -q` passes (including any new tests).
- [ ] `python -m evals.runner` passes all cases.
- [ ] `ruff check src tests evals` is clean.
- [ ] New `spec.yaml` files validate via `validate_example`.
- [ ] New `prompt.txt` files round-trip: recompiling the spec reproduces the
      committed prompt exactly.
- [ ] All facts carry `source_url` + `checked_at`; changed facts re-verified
      and dates bumped.
- [ ] No third-party content copied; no unlicensed assets; no credentials.
- [ ] README / README.en / llms.txt updated where they list examples or
      facts (numbers stay identical across all files).
- [ ] CHANGELOG.md updated for user-visible changes.
