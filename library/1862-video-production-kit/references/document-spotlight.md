# Document-spotlight beats (cite a paragraph from a paper/PDF)

When a beat quotes a specific passage from a source document — a journal
article, a declassified report, a book scan — you want the audience to *see* the
words on the page, not just hear them. Two beat shapes do this; both dim
everything except the target lines so the eye lands where the narration is.

Toolchain: **[pdf_page_render.sh](../scripts/pdf_page_render.sh)** (render a PDF
page to PNG) → locate the target lines → crop the column → the **image-spotlight**
skill (`spotlight.py`, dims all but a band and adds a soft glow) → mount on black
→ [ken_burns.sh](../scripts/ken_burns.sh). This differs from
[text_spotlight.sh](../scripts/text_spotlight.sh) (a *single* slow-pan-then-reveal
on one tall image) — here the whole beat is about a document page.

## Locating the target lines

The Read tool downscales big images, so work from coordinates, not eyeballing.
PyMuPDF gives pixel rectangles for any phrase (multiply page points by the render
zoom):

```sh
pdf_page_render.sh report.pdf 3 tmp/page4.png 4          # page 4 (idx 3) @ 4×
python3 - <<'PY'
import fitz; pg = fitz.open("report.pdf")[3]
for s in ("With the air defense", "spider net", "accessible to enemy aircraft"):
    print(s, [tuple(round(v*4,1) for v in r) for r in pg.search_for(s)])   # ×4 = zoom
PY
```

Those give the crop box (the column around the paragraph) and the spotlight band
(the lit lines) in PNG pixels.

## Recipe A — paragraph-in-column (the "it's a real page" look)

The target paragraph is **lit** while the neighbouring paragraphs above and below
stay dimly visible and fade to black. Reads as a paragraph embedded in a longer
column — the most legible, most honest treatment.

1. Render + crop a **tall** column window that includes the target paragraph plus
   a neighbour paragraph on each side.
2. Spotlight the whole target paragraph, feathered:
   ```sh
   python3 <image-spotlight>/spotlight.py page4.png col_spot.png \
     --orient horizontal --crop X0,Y0,X1,Y1 --band 0.20 0.80 --dim 0.36 --feather 44
   ```
   `--band A B` are fractions of the crop height; set them to the paragraph's
   top/bottom within the crop. `--dim` lower = darker neighbours; `--feather`
   softens the edge.
3. Mount on black (`scale=-2:H`, overlay centered) and `ken_burns.sh … crop`
   (a gentle push toward the lit lines).

## Recipe B — page → zoom → spotlight (3-stage compound)

Establishes the document first, then homes in. Three Ken Burns sub-clips,
crossfaded:

1. **Full page**, pushing toward the target column (`zoom-in:fx,fy` over the
   column's location in the mounted frame).
2. **Zoom** — the clean column crop (same window as stage 3), readable.
3. **Spotlight** — the same crop with the paragraph lit (Recipe A's PNG).

```sh
# each stage mounted on black at the same scale so the crossfade is a clean
# push, not a reframe:
ken_burns.sh mnt_page.png  kv1.mp4 4.5 zoom-in:0.36,0.42 1920x1080 30 crop 1.28
ken_burns.sh mnt_clean.png kv2.mp4 4.5 zoom-in:0.5,0.5   1920x1080 30 crop 1.06
ken_burns.sh mnt_spot.png  kv3.mp4 4.5 zoom-in:0.5,0.5   1920x1080 30 crop 1.06
ffmpeg -i kv1.mp4 -i kv2.mp4 -i kv3.mp4 -filter_complex \
  "[0:v][1:v]xfade=transition=fade:duration=0.8:offset=3.7[a];\
   [a][2:v]xfade=transition=fade:duration=0.8:offset=7.4[v]" -map "[v]" ... compound.mp4
```

Stage 2 and stage 3 must share the **same crop** so only the lighting changes.
~11.9s total for 3×4.5s stages with 0.8s crossfades.

## Side-by-side variant — subject | evidence

To pair the document with its subject (e.g. an aircraft photo beside the report
paragraph that assesses it), composite them with
[sidebyside.sh](../scripts/sidebyside.sh): the photo on one half, the spotlit
column on the other, on black.

## Notes

- If a stage is a fixed-length pre-rendered video (a compound beat you built
  once) but the narration for it runs longer, hold the last frame to fill —
  `-vf tpad=stop_mode=clone:stop_duration=N` (see
  [narration-timing.md](narration-timing.md)).
- Credit the document via the normal `source_credit.sh` path. For a composite of
  two PD sources, write one combined credit line keyed on one panel's filename
  (see [cue-format.md](cue-format.md) → Source credits).
- **A document's on-screen credit is a Chicago-style footnote, not the
  `来源：File:…` image shape** — the beat is quoting an authored work, so the
  burned credit *is* the citation: `Author, "Title," Journal vol, no. (Year):
  page.` (article) or `Author, Title (City: Publisher, Year), page.` (book); a
  quote-within-a-source adds `…, quoting <Author, *Title* (Year), page>`. Keep the
  Chinese gloss of the passage in a **caption/subtitle** and the citation in the
  **`credit`** strip — one lit passage, one gloss, one footnote. Wrap the
  italicised *journal*/*book* titles in `*asterisks*`; `source_credit.sh` renders
  a Latin citation in Times New Roman with those spans in italic (CJK credits stay
  Songti, no italic). See [cue-format.md](cue-format.md) → Source credits.
