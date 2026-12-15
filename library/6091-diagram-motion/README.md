# diagram-motion

Animation for diagrams — an AI skill (for Claude Code, Codex CLI, and compatible agents) and
a single Go binary, `motion`.

It takes **files, not prompts**: an SVG, an `.excalidraw` scene, or a plain graph JSON. A user
who already has an SVG never needs a drawing tool at all — which is the point.

**Jump to:** [What this is](#what-this-is) · [The commands](#the-commands) · [Surveying a repo](#surveying-a-repo-motion-arch) · [Example gallery](#example-gallery) · [Input contract](#input-contract-for-motion-spot) · [Quick start](#quick-start)

## What this is

This skill was split out of [hand-drawn-diagrams](https://github.com/muthuishere/hand-drawn-diagrams)
(ADR-0008). That skill kept drawing and exporting; this one owns the three motion systems.
The seam between them is a file — `diagram-motion` never shells out to `hdd`.

## The commands

| command | input | output | needs a browser |
|---|---|---|---|
| `motion arch` | a repo directory, or a markdown description | graph JSON — or the page, with `--render` | no |
| `motion spot` | plain SVG + `.excalidraw` + `.animationinfo.json` | animated `.svg` that loops forever | no |
| `motion canvas` | graph JSON (nodes + edges, no coordinates) | one self-contained `.html` page | no |
| `motion video` | `.excalidraw` + authored beats | `.mp4` (and `--gif`) | yes |

```
motion arch   --out GRAPH.json [--render] [--graph-out G.json] [--tier auto|a|c] PATH
motion spot   --scene S.excalidraw --spec P.animationinfo.json --out O.svg [--strip] IN.svg
motion canvas --out PAGE.html GRAPH.json
motion video  [--out F.mp4] [--gif] [--fps N] [--width N] [--keep-frames] [--spec F] SCENE.excalidraw
motion serve                       # local ESM proxy, for debugging a render
```

`motion --help` lists them; `motion <command> --help` gives the flags.

- **arch** surveys a codebase (or reads a markdown description) and writes the graph JSON
  `canvas` consumes, so nobody hand-writes nodes and edges for a repo they already have.
- **spot** injects SMIL into exactly the elements a spec names — `drawOn`, `flow`, `pulse` —
  and leaves every other byte of the SVG identical. No browser, no roughjs, no re-render.
- **canvas** computes the whole layout itself: ranks, positions, edge routing. The caller
  supplies ids and labels only.
- **video** compiles authored beats to a deterministic timeline, captures frames straight to
  disk (flat memory across a long capture), and encodes with ffmpeg.

## Surveying a repo (`motion arch`)

```bash
motion arch --out graph.json /path/to/repo        # or a .md file
motion arch --out page.html --render /path/to/repo   # straight to the page
```

**Tiers, always named in the output.**

| tier | when | what it uses |
|---|---|---|
| A | `ctx-optimize` installed and its store fresh | `ctx-optimize report --json` + manifests + a bounded scan |
| B | installed, but no store or a stale one | says so, offers `ctx-optimize up`, degrades to C |
| C | not installed | manifests + directory structure + a bounded source scan |

**What it filters out.** Tests, `docs/`, `spikes/`, `examples/`, vendored and generated code,
hidden directories, and every standard-library import. This is not cosmetic: measured on a
4,490-node store, the top dependencies by degree were `import Path` (53) and `import
subprocess` (43), and half the top "subsystems" were docs and spikes. Components are named
from directories, ranked by import in-degree, and merged only when the node ceiling forces it
— and a merge is always disclosed.

**Manifests and env-var names** — `go.mod`, `package.json`, `pyproject.toml`,
`docker-compose.yml`, `os.Getenv("…")`, `process.env.*` — are what reveal Postgres, Redis, S3
or OpenAI. An import graph structurally cannot show you those.

**Secrets never enter the process.** The walker refuses `.env*`, `vault/`, `secrets/`, keys
and certificates, and only env-var **names** are ever extracted — never a value.

**It refuses rather than guess.** No source files, one component, or components with no
resolvable dependencies between them all produce a loud error instead of a plausible-looking
wrong diagram.

**Markdown input** (a `.md` path, or `--from-markdown`) supports exactly three shapes:
headings become components with their first prose line as detail; `A -> B: label` lines
anywhere, including list items; and fenced ```mermaid `graph`/`flowchart` blocks. Everything
else is ignored — there is no inference.

## Example gallery

Three real repositories, surveyed by `motion arch --render`. Every node, count and disclosure
below is what the command emitted — nothing is hand-drawn. Sources, exact commands, pinned
commits and full stdout: [`examples/`](examples/).

| | what it shows |
|---|---|
| [![fzf](examples/fzf/fzf.png)](examples/fzf/fzf.html)<br>**[fzf](examples/fzf/)** · 6 components · 60 files | The default path, no flags. 213 stdlib/unresolved imports, 29 test files and 2 vendored trees filtered out before anything was drawn. |
| [![hugo](examples/hugo/hugo.png)](examples/hugo/hugo.html)<br>**[hugo](examples/hugo/)** · 6 components · 531 files | A large repo at `--max-nodes 6`. "Supporting Packages" merges 29 directories to fit the ceiling — and the merge names all 29 in the output rather than hiding them. |
| [![fastapi](examples/fastapi/fastapi.png)](examples/fastapi/fastapi.html)<br>**[fastapi](examples/fastapi/)** · 6 components · 527 files | External systems found in manifests, not imports: a headless browser (`playwright`) and the GitHub API (`pyproject.toml`). The unattributed one is drawn unconnected and said to be so. |

The PNGs are stills. The real output is the `.html` next to each — self-contained and animated;
clone and open it, or `open examples/hugo/hugo.html`. Regenerate the whole gallery with
`bash examples/generate.sh`.

## Input contract for `motion spot`

`motion spot` needs a **plain** exported SVG — each Excalidraw element a self-contained
`<path>` with a `d` attribute and no child nodes.

**An already-animated SVG is rejected.** In an animated export every `<path>` carries child
`<animate>` nodes, and a `<path>` with children cannot be split for `flow`.

Get a plain SVG from either:

- `hdd export-svg SCENE.excalidraw --output OUT.svg` — the plain, un-animated export from the
  `hand-drawn-diagrams` skill (the intended source), or
- Excalidraw's own **Export → SVG**, with animation off.

The original `.excalidraw` is required too: the join from element ids to SVG units is
geometric, so the scene the SVG came from is not optional.

## Quick start

```bash
git clone https://github.com/muthuishere/diagram-motion.git
cd diagram-motion && bash install.sh
```

`install.sh` builds the `motion` binary, links it into `~/.local/bin` (override with
`$MOTION_BIN_DIR`), links the skill into `~/.agents/skills` and `~/.claude/skills`, and
reports which runtime dependencies it can find.

Requirements:

- **Go 1.26** to build. There is no Python, no `uv`, no Playwright.
- **A Chromium-based browser** already installed — only for `motion video`. It is located,
  never downloaded; override with `HDD_CHROMIUM`.
- **ffmpeg** — only for `motion video`.

`spot` and `canvas` are pure transforms and need neither.

## Tests

```bash
go test ./...
```

The `internal/video` suite really drives Chromium and ffmpeg and takes about 70 seconds.

## Contributing

Bug reports and small, verified patches are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md)
for setup, what CI runs, and the invariants a change has to keep (secrets never read,
`canvas` pages self-contained, every cap and merge disclosed).

A wrong diagram is a first-class bug: there is a
[dedicated issue template](.github/ISSUE_TEMPLATE/bad-diagram.yml) that asks for the repo path,
the tier that ran, and the command's full output. Questions, ideas and diagrams you have made
belong in [Discussions](https://github.com/muthuishere/diagram-motion/discussions).

## Credits and acknowledgements

- **[Excalidraw](https://excalidraw.com/)** — the open-source virtual whiteboard whose scene
  format and SVG export this skill animates. GitHub: [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw)
- **[hand-drawn-diagrams](https://github.com/muthuishere/hand-drawn-diagrams)** — where this
  code grew up, and still the best way to produce the scenes it animates.

## License

MIT — see [LICENSE](LICENSE).
