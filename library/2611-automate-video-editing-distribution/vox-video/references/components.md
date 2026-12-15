# Component reference

Every component, what contract section it implements, and the rules that come with it.
Read the section you need; do not bulk-load.

## Component map (contract § → code)

| Contract | Component | Notes |
|---|---|---|
| §0b layer 1 Surface | `layers/Surface.tsx` | the stock — 6 procedural textures or `scan` for a real sheet. Static, one global layer, ONE per piece |
| §0b layer 2 Evidence | `layers/Evidence.tsx` | slide-in with weight, hard short shadow, tilt ≤3°, slow parallax drift. `instant` for cut-entered objects; `shadow={false}` for non-rectangular children |
| §0b layer 3 Gesture | `components/MarkerCircle.tsx`, `components/HighlighterSwipe.tsx` | draw-on trim, edge boil at 12fps, always accent colour |
| §0b layer 4 Voice | `layers/Voice.tsx` | three registers (sans=our voice, serif=quote, mono=metadata), never tilted |
| §0b layer 5 Finish | `layers/Finish.tsx` | grain over everything (ONE layer), vignette, ambient drift, gate weave — weave has its own `weaveAmp`/`weavePeriod`/`flickerAmp`, NOT the boil clock |
| §1 12fps cadence | `motion.ts` `q12()` | quantize any hand-drawn jitter/boil to 12fps |
| §2 texture / §4 rough edge | `textures.ts` | seeded paper fibre + torn-edge path (static — paper doesn't boil) |
| §5 easing table | `motion.ts` `voxEaseOut`, `punchEase` | elements 12–20f hard ease-out; ambient linear; punches ease in+out |
| §0c arrivals & exits | `layers/Staged.tsx` | an object's whole life on the page: arrive → demote → leave. The default way a piece changes subject |
| §5b literal transition | `transitions.ts` `pageTurn`, `components/curveCut.ts` | page lift when the object IS paper; curve cut when you genuinely need a cut |
| long-form assembly | `VoxDesk.tsx` | camera travel across one surface. The EXCEPTION, not the default — see below |
| §0b quote lift | `components/QuoteLift.tsx` | document → push → highlighter → type lifts off, doc ghosts behind |
| §8b chart morph | `VoxBarChart` `morphTo` | morph to the next state, rows matched by label so ranks travel |
| §7b documents | `components/DocumentCard.tsx` | paper stock + halftone screen + torn edge; `focus` isolates BY SUPPRESSION, not highlight |
| §7c paper cutouts | `components/PaperizedImage.tsx` + `scripts/paperize.mjs` | halftone/newsprint + silhouette paper border + soft shadow |
| §7d type | `layers/Voice.tsx`, `components/VoxCounter.tsx`, `fonts.ts` | tabular figures, tiny gray source line, three loaded registers |
| §8b charts | `components/VoxBarChart.tsx` | furniture deleted, direct labels, accent = the series that matters, 2–4f stagger, source line |
| §10 footage | `layers/Footage.tsx` | full-frame plate graded to the palette so it welds to the graphics either side |
| §12 checklist | `VoxFrame.tsx` | wraps Surface + children + Finish so no scene ships without the pass |

All colours/fonts/timings come from `remotion/vox-theme.ts`. **Never hardcode a hex
or a duration in a scene file.** If a value is missing, add it to the theme first.

## Surface stocks (§2)

"They almost never use solid colors — everything is mapped to a texture", and
textures are sourced deliberately, "like a chef picking the right ingredient".
Note §2b's sharper version of the same point: **a textured flat colour is still
a flat solid**, so a barely-there noise is not a stock.

Pick ONE per piece and mount it once on `<VoxFrame>` — the page must not change
under a cut (§0 "one system"), only the objects lying on it.

| Stock | Reads as |
|---|---|
| `fibre` | neutral cartridge paper (the original; very subtle) |
| `laid` | laid + chain lines — archival, letterpress, official document |
| `kraft` | flecks and pulp inclusions — recycled board, zine |
| `canvas` | woven crosshatch — book cloth, board backing |
| `mottle` | soft cloudy density — aged stock, foxing, damp |
| `crumple` | streaky anisotropic creasing — paper that's been folded |
| `scan` | a real photographed sheet via `surfaceSrc` |

Register `remotion/TextureSwatches.tsx` (1920×1080, 1 frame) and
`npx remotion still TextureSwatches out/stocks.png`. Identical content on every
panel, so the only variable is the stock. **Judge it at 100%** — several are
deliberately subtle and vanish in a downscaled contact sheet, which is how you
end up shipping something indistinguishable from a flat fill.

**A scan always needs a grade before it multiplies.** A photographed sheet
carries its own colour AND its own mid-tone, so multiplying it raw drags the
page toward it — a kraft scan turns a warm off-white page into cardboard.
`Surface` defaults to `grayscale(1) contrast(0.42) brightness(1.85)`, and the
ORDER is the point: CSS filters apply left to right, and `contrast()` pulls
toward mid-grey, so the lift has to come after the compression. This is §2's
"control strength with Curves (luminance), not opacity" — set depth with
`surfaceStrength`, not by weakening the grade.

### Bringing your own sheet

Drop it in `public/vox-assets/textures/` and pass it to the swatch sheet first —
`<TextureSwatches scanSrc={staticFile('vox-assets/textures/yours.jpg')} />` puts
it in the last panel next to the procedural six, which is the only honest way to
tell whether it's better than what you already had.

Then mount it once on `<VoxFrame>`:

```tsx
surfaceTexture="scan"
surfaceSrc={staticFile('vox-assets/textures/yours.jpg')}
surfaceStrength={0.62}
```

**The default grade assumes a mid-tone paper scan.** `grayscale(1)
contrast(0.42) brightness(1.85)` desaturates, compresses the range, then lifts
it back to paper white so only the specks and staining survive. If your sheet
is much darker (concrete, board, a heavy kraft), that lift won't reach — raise
`brightness` until the page reads as paper again. If it's very light, lower it,
or the texture disappears entirely. Override per composition with
`surfaceScanGrade`; set depth with `surfaceStrength`, never by weakening the
grade (§2: curves, not opacity).

Prefer the largest size the source offers — a small sheet upscaled to cover 1080p
survives as a soft multiply layer but won't be sharp.

### Where to get one

Use any sheet you already have — a scan, a photograph of paper, anything with
real low-frequency life in it. If you want a known-good starting point, the
piece this skill was built alongside used **Paper 120 ("grungy cardboard")** from
Texturelabs: <https://texturelabs.org/textures/paper_120/> — free for commercial
use, no attribution required, and available up to 7952×5304. Take the largest
size offered; the 960×640 preview upscales ~2× to cover 1080p and survives as a
soft multiply layer, but it won't be sharp.

Download it yourself from that page rather than expecting it here — see below.

**Licensing.** Sourced textures belong to the PROJECT, never to this package.
Most free-texture libraries (Texturelabs among them) permit commercial use
without attribution but explicitly forbid redistribution or sublicensing —
bundling their files into a skill zip is redistribution. This skill therefore
ships the procedural stocks and the `scan` code path only, and LINKS to sources
rather than mirroring them. Each user downloads their own sheets — from the
source page, so they accept its terms — into `public/vox-assets/textures/`.

The practical test: shipping a link is fine, shipping the file is not.

## Image stylization (attached image → Vox paper look)

**Documents are not photos.** An article or screenshot goes through
`<DocumentCard>`, never `PaperizedImage` — a real halftone remaps luminance and
turns body copy into dots, and §7b's entire job on a document is pointing at a
region the viewer still has to be able to READ. `DocumentCard` gets the same
newsprint surface from a dot SCREEN over the top plus paper fibre and a torn
edge, and leaves the text alone. Photos and people still take the paths below.

Two paths for photos, pick by need:

- **Runtime (default):** `<PaperizedImage src={...} mode="newsprint"|"accent" />` —
  canvas halftone inside the component, parametric via props, deterministic
  (seeded PRNG, `delayRender` until processed). Tweak in Remotion Studio.
- **Bake (heavy assets / reuse):** `node scripts/paperize.mjs in.jpg out.png --mode accent`
  — writes a stylized PNG into `public/vox-assets/`. Needs `npm i @napi-rs/canvas`.

**Cutouts (§7c):** the silhouette matte is PREP, not an effect. Sources of mattes,
in preference order: (1) assets that are already transparent PNGs; (2) local
open-source `rembg` (`uvx rembg i in.jpg out.png` — runs fully offline, this is a
local model, not an external GenAI service; confirm team policy); (3) skip the
cutout and use the rectangular newspaper-clipping frame — authentic Vox too.
`PaperizedImage` auto-detects alpha and draws the paper border + soft shadow.

