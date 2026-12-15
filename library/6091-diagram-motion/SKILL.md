---
name: diagram-motion
description: Animate diagrams. Inject looping SMIL into chosen parts of an exported SVG, turn a nodes-and-edges graph into a self-contained animated HTML page, or render an authored narrative to MP4/GIF. Takes files, not prompts — any SVG, from any source.
---

`diagram-motion` owns motion. It does not draw. Drawing and exporting belong to the
`hand-drawn-diagrams` skill; **the file is the whole contract between the two** (ADR-0008),
and this skill never shells out to that one.

## The tool: one binary, `motion`

```
motion arch   --out GRAPH.json [--render] [--graph-out G.json] [--tier auto|a|c] PATH
motion spot   --scene S.excalidraw --spec P.animationinfo.json --out O.svg [--strip] IN.svg
motion canvas --out PAGE.html GRAPH.json
motion video  [--out F.mp4] [--gif] [--fps N] [--width N] [--keep-frames] [--spec F] SCENE.excalidraw
motion serve                       # the local ESM proxy, for debugging a render
```

Build it once:

```
cd {skill-root} && go build -o motion ./cmd/motion
```

Requires Go 1.26. There is no Python, no `uv`, and no Playwright.
Run `motion <command> --help` for a command's flags.

## The input contract for `motion spot` — read this before using it

`motion spot` needs a **plain exported SVG**: one where each Excalidraw element is a
self-contained `<path>` with a `d` attribute and no child nodes. It rewrites the bytes of the
elements the spec names and leaves every other byte identical.

**It rejects an already-animated SVG.** In an animated export each `<path>` carries child
`<animate>` nodes, and a `<path>` with children cannot be split for `flow`. Feeding one in
produces a confusing failure, not a nicer animation.

Where a plain SVG comes from:

- `hdd export-svg SCENE.excalidraw --output OUT.svg` — the `hand-drawn-diagrams` skill's
  plain, un-animated export. This is the intended source.
- Excalidraw's own **Export → SVG** from the app, with animation off.

Not a source: `hdd animate` output, or anything else that already contains `<animate>`.
(`--strip` removes `<animate>` nodes from *non-targeted* units of an otherwise plain file;
it is not a way to launder an animated export.)

`motion spot` also needs the original `.excalidraw` — the join between element ids and SVG
units is geometric, so the scene the SVG was exported from is required, not optional.

## The commands

| command | input | output | browser? |
|---|---|---|---|
| `arch` | a repo directory, or a markdown description | graph JSON (or the page, with `--render`) | no |
| `spot` | plain SVG + `.excalidraw` + `.animationinfo.json` | animated `.svg`, loops forever | no |
| `canvas` | a graph JSON (nodes + edges, no coordinates) | one self-contained `.html` page | no |
| `video` | `.excalidraw` + authored beats | `.mp4` (and `--gif`) | yes |

### `arch` — a codebase or a markdown file, in

```
motion arch --out graph.json /path/to/repo          # survey a repo
motion arch --out page.html --render /path/to/repo  # straight to the page
motion arch --out graph.json design.md              # an authored description
```

It writes exactly what `canvas` consumes, so nobody hand-writes nodes and edges for a repo
they already have on disk.

**It always names the tier that ran.** A — a fresh `ctx-optimize` store plus manifests.
B — `ctx-optimize` is installed but has no usable store: it says so, offers `ctx-optimize up`,
and degrades to C. C — manifests, directory structure and a bounded source scan, whose caps
and skips are printed.

**A raw dependency graph is not an architecture**, so tests, `docs/`, `spikes/`, vendored and
generated code, and every standard-library import are filtered out first. (Measured on a real
4,490-node store: the top "bridges" by degree were `import Path` and `import subprocess`.)
Components come from directories, ranked by import in-degree, capped at 5–9 nodes; any merge
forced by that ceiling is disclosed in the summary.

**Manifests and env-var names are the highest-signal source in every tier** — `go.mod`,
`package.json`, `pyproject.toml`, `docker-compose.yml`, `os.Getenv("…")`, `process.env.*` —
because an import graph cannot show you Postgres. Only env-var **names** are ever read; the
walker refuses `.env*`, `vault/`, `secrets/`, keys and certificates outright.

**It refuses rather than guess.** No source files, a single component, or components with no
resolvable dependencies between them produce a loud error — a confidently wrong architecture
diagram is worse than none.

**Markdown input** (`.md`, or `--from-markdown`) supports three shapes and nothing else:
headings as components (first prose line becomes the detail), `A -> B: label` lines anywhere
including list items, and fenced ```mermaid `graph`/`flowchart` blocks.

### `spot` — the `spot` block of `.animationinfo.json`

Opt-in; a file with no `spot` key animates nothing. Each entry names targets by element id:

```json
{ "spot": [
  { "target": ["id1","id2"], "motion": "drawOn", "durationMs": 700, "delayMs": 0, "staggerMs": 120 },
  { "target": "arrow7",      "motion": "flow",   "periodMs": 1400 },
  { "target": "hub",         "motion": "pulse",  "periodMs": 2000, "scale": 1.06 }
] }
```

`drawOn` draws once and stays; `flow` (marching dashes along a stroke) and `pulse` (scale
about the element's own centre) loop. One element may carry only one motion — `drawOn` and
`flow` both own the stroke. `spot` prints the seamless loop period; cut a GIF/MP4 at a
multiple of it. Pick periods that divide evenly (1000/2000, not 1400/2000) or the loop gets long.

### `canvas` — the graph document

Callers give ids and labels; **all geometry is computed**, because an adapter (a report, a
manifest, a service registry) has no coordinates to give.

```json
{ "title": "…", "subtitle": ["…"], "stat": "…", "chips": ["…"], "footnote": "…",
  "nodes": [ { "id": "a", "title": "…", "detail": "…", "kind": "card" },
             { "id": "b", "title": "…", "kind": "hub" },
             { "id": "c", "title": "…", "kind": "loop", "pills": ["…"] } ],
  "edges": [ { "from": "a", "to": "b", "label": "SENDS" } ] }
```

`kind` is a closed set — `card` (default), `hub`, `loop`. Unknown JSON fields are an error.
Past ~40 nodes the command warns; check legibility yourself.

### `video` — the `beats` block

Beat intents are a closed set: `establish`, `reveal`, `contrast`, `emphasise`, `resolve`.
An unknown intent is a hard error, never a silent "reveal". `beats` and `spot` live in the
same `.animationinfo.json` so a narrative and its ambient loops share one clock. If `--spec`
is omitted the animation info is auto-discovered next to the scene.

Frame state is a pure function of an explicit `t` — two runs of one scene produce
byte-identical frames.

## Runtime dependencies

- **Chromium** — only `motion video` needs a browser, for frame capture. It looks for one
  already installed and never downloads one. Override with `HDD_CHROMIUM` (the name is
  inherited from the pre-split binary and kept so existing setups keep working).
- **ffmpeg** — only `motion video`, to encode MP4/GIF.

`spot` and `canvas` are pure transforms and run anywhere.
