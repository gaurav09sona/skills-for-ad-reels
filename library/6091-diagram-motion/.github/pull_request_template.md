<!-- Thanks for sending this. Keep it small and it will land fast. -->

## What this changes

<!-- One paragraph. If it fixes an issue, say "Fixes #123". -->

## Why

<!-- The behaviour that was wrong, or the thing that was not possible. -->

## How it was verified

- [ ] `go vet ./...` passes
- [ ] `go test -short ./...` passes
- [ ] `go test ./...` passes — the full suite, including the ~70s `internal/video` run
      against a real Chromium and ffmpeg (say so if you could not run it)

<!-- For a change to a command's output, paste the before/after. -->

## If this touches `motion arch`

- [ ] The output still names its tier
- [ ] Every merge, cap and skip is still disclosed in the output — nothing got quieter
- [ ] The walker still refuses `.env*`, `vault/`, `secrets/`, keys and certificates, and still
      extracts env-var **names** only
- [ ] `bash examples/generate.sh` re-run, and `examples/` committed if the output moved

## If this touches an emitted file format

- [ ] `internal/emit` contract tests updated deliberately, not just re-baselined
- [ ] `motion canvas` pages are still self-contained — no `http://`, no `//cdn`, no external `src`
