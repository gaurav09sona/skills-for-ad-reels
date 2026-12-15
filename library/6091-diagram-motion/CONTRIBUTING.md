# Contributing

Bug reports and small, verified patches are very welcome. This is a single Go binary with no
runtime dependencies for two of its four commands, and the goal is to keep it that way.

## Getting set up

```bash
git clone https://github.com/muthuishere/diagram-motion.git
cd diagram-motion
bash install.sh          # builds ./motion, links it into ~/.local/bin, links the skill
```

You need **Go 1.26**. There is no Python, no `uv`, no Playwright, and nothing is downloaded at
runtime. `motion video` additionally needs an already-installed Chromium-based browser
(located, never downloaded — override with `$HDD_CHROMIUM`) and `ffmpeg`; `spot`, `canvas` and
`arch` need neither.

## Tests

```bash
go vet ./...
go test -short ./...     # what CI runs
go test ./...            # everything; internal/video really drives Chromium + ffmpeg, ~70s
```

CI runs `go vet ./...` and `go test -short ./...` on every push and pull request. `-short`
skips only the capture suite. Run the full suite locally before sending anything that touches
`internal/video`, and say in the PR if you could not.

## What a good change looks like

**Small and sharp.** One behaviour per PR. Match the surrounding style; the code is commented
where the *reason* is not obvious from the mechanism, not to narrate what a line does.

**Tested where the bug was.** A fix for a wrong survey belongs in `internal/arch`'s tests with
a fixture under `internal/arch/testdata/`, not in an end-to-end script.

**Honest about what it did not do.** If a change caps, merges, samples or truncates something,
the output has to say so. That is the rule the whole `arch` command is built on and it is not
negotiable — see the disclosure lines in any `examples/*/*.txt`.

### Rules that hold regardless of what you are fixing

- **Secrets never enter the process.** The walker refuses `.env*`, `vault/`, `secrets/`, keys
  and certificates, and only env-var *names* are ever extracted — never a value. A change that
  widens what gets read has to keep that true.
- **`motion canvas` pages stay self-contained.** No CDN, no external stylesheet, no network at
  view time. There is a test asserting this; do not weaken it.
- **`motion spot` leaves every byte it did not target alone.** It injects SMIL into the
  elements a spec names and nothing else.
- **Refuse rather than guess.** A loud error beats a plausible-looking wrong diagram. If you
  find a case where motion invents something, that is a bug worth reporting on its own.

## Reporting a bad diagram

If `motion arch` drew something wrong, use the
[bad-diagram issue template](.github/ISSUE_TEMPLATE/bad-diagram.yml). It asks for the repo
path, which tier ran, and the command's full output — the tier and the disclosure lines are
usually where the problem is already visible, so please paste them whole rather than trimmed.

Only share what you are allowed to share. Directory names and file counts from a private repo
are still yours; describing the shape of the repo is enough to start.

## Regenerating the example gallery

```bash
bash examples/generate.sh
```

It clones three upstream repos at pinned commits, re-runs the surveys, and rewrites
`examples/`. Commit the result when a change moves the output — the gallery is meant to be
what the tool currently produces, not a snapshot of what it once did.

## Discussions vs issues

Ask questions, show diagrams, and float ideas in
[Discussions](https://github.com/muthuishere/diagram-motion/discussions). Open an issue when
something is actually broken or a specific change is being proposed.

## License

By contributing you agree your contribution is licensed under the [MIT License](LICENSE).
