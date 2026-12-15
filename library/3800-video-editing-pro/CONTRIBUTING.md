# Contributing

1. Open an issue first for new features; small fixes can go straight to a pull request.
2. Keep both engines in mind: a new job key needs a `ffbuild.py` implementation, a line in `docs/engines.md`
   (and `vegas_prep.py` either maps it to VEGAS or bakes it), an entry in `schema/job.schema.json` and in
   `jobfile.py` validation, and a test.
3. Code: Python 3.9+ standard library only for the engine and tools (faster-whisper is optional and lives in a
   venv). C# for VEGAS must compile with C# 5 (`csc /langversion:5`).
4. Tests: `python -m pytest -q tests` (needs ffmpeg ≥ 6.1 in PATH). Render-affecting changes: also render the
   examples (`python examples/run_examples.py`) and look at the contact sheets.
5. Media: never commit video/audio. New example media must have a licence that allows reuse; add it to
   `examples/media.json` (URL, licence, author; `fetch_media.py --pin` fills size + SHA-256) and regenerate
   `examples/CREDITS.md` (`fetch_media.py --credits examples/CREDITS.md`).
6. Documentation and code in English; no personal paths, names or tokens in commits.
