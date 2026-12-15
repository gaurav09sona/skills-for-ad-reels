# Example gallery

Three real open-source repositories, surveyed with `motion arch --render`. Nothing here is
hand-written: every node, edge, count and disclosure note is what the command actually
emitted at the pinned commit.

Each directory holds four files:

| file | what it is |
|---|---|
| `NAME.html` | the page `--render` produced — self-contained, animated, no network |
| `NAME.json` | the graph JSON (`--graph-out`), i.e. what `motion canvas` consumes |
| `NAME.png` | a still, for the README table only |
| `NAME.txt` | the command's full stdout — tier, filter counts, and every disclosure |

## What was run

| example | upstream | commit | command |
|---|---|---|---|
| [fzf](fzf/) | [junegunn/fzf](https://github.com/junegunn/fzf) | `15f64c4` | `motion arch --out fzf.html --render --graph-out fzf.json <repo>` |
| [hugo](hugo/) | [gohugoio/hugo](https://github.com/gohugoio/hugo) | `49dceb1` | `motion arch --out hugo.html --render --graph-out hugo.json --max-nodes 6 <repo>` |
| [fastapi](fastapi/) | [tiangolo/fastapi](https://github.com/tiangolo/fastapi) | `66b2c5a` | `motion arch --out fastapi.html --render --graph-out fastapi.json --max-nodes 6 <repo>` |

`fzf` runs on defaults. `hugo` and `fastapi` pass `--max-nodes 6`: at the default ceiling of 9
both layouts crowd into a single band and the card details truncate. Lowering the ceiling
merges more directories — and the merge is disclosed in the `.txt`, as it always is.

All three ran **tier C** (`ctx-optimize` installed but with no store for a freshly cloned repo).
Tier A output names more precise components; see the tier table in the root README.

## Regenerating

```bash
bash examples/generate.sh
```

It clones each upstream at its pinned commit into `$TMPDIR/motion-examples` (override with
`$MOTION_EXAMPLES_WORK`), re-runs the surveys, and re-captures the stills with whichever
Chromium-based browser it finds (override with `$MOTION_EXAMPLES_CHROMIUM`). Bump a pin in the
`examples` table inside that script to move an example forward.

## A repo that is deliberately not here

`psf/requests` is flat — one package, no internal component boundaries. `motion arch` refuses
it rather than drawing plausible-looking boxes:

```
motion arch: survey found 2 components in .../requests but only 0 dependencies between them
that usually means imports could not be resolved (an unsupported language, a missing manifest,
or a scan truncated by the read budget), not that the components are genuinely independent
refusing to draw a diagram of disconnected boxes — describe the architecture in a markdown
file and pass that instead
```

That refusal is the intended behaviour, not a gap in the gallery.
