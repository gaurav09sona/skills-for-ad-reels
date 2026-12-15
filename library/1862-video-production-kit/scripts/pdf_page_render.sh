#!/usr/bin/env bash
# pdf_page_render.sh — render one page of a PDF to a PNG at a chosen zoom, so a
# paragraph/quote from a document can be spotlighted on screen.
#
# The documentary "cite the source document" beat: quote a specific paragraph
# from a journal article, a declassified report, or a book scan. Render the page
# here, then crop the target column and dim everything but the key lines with the
# image-spotlight skill. See references/document-spotlight.md for the full recipe
# (page → zoom → spotlight, and paragraph-in-column).
#
# To locate the target paragraph precisely, PyMuPDF's text search gives pixel
# rectangles: at zoom Z a point/coordinate P in the page maps to P*Z in the PNG.
#   python3 - <<'PY'
#   import fitz; pg=fitz.open("doc.pdf")[IDX]
#   for r in pg.search_for("the key phrase"): print([v*4 for v in r])   # Z=4
#   PY
#
# Usage:
#   pdf_page_render.sh INPUT.pdf PAGE_INDEX OUTPUT.png [ZOOM]
#
# PAGE_INDEX : 0-based page number.
# ZOOM       : render scale (default 4 → 4× the 72dpi page ≈ 288 dpi; crisp
#              enough to crop one column and still read at 1080p). Use 3 for
#              speed, 6 for a very small target.
#
# Requires: python3 with PyMuPDF.   pip3 install --user PyMuPDF
#
# Examples:
#   pdf_page_render.sh report.pdf 3 tmp/page4.png          # page 4 (idx 3) @ 4×
#   pdf_page_render.sh paper.pdf 0 tmp/p1.png 6            # first page @ 6×

set -euo pipefail

PDF="${1:?usage: pdf_page_render.sh INPUT.pdf PAGE_INDEX OUTPUT.png [ZOOM]}"
IDX="${2:?missing PAGE_INDEX (0-based)}"
OUT="${3:?missing OUTPUT.png}"
ZOOM="${4:-4}"

[[ -f "$PDF" ]] || { echo "pdf_page_render: no such file: $PDF" >&2; exit 1; }
if ! python3 -c 'import fitz' >/dev/null 2>&1; then
  echo "pdf_page_render: missing python3 package PyMuPDF (import fitz). Install: pip3 install --user PyMuPDF" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")"
PDF="$PDF" IDX="$IDX" OUT="$OUT" ZOOM="$ZOOM" python3 - <<'PY'
import os, sys, fitz
pdf, idx, out, zoom = os.environ["PDF"], int(os.environ["IDX"]), os.environ["OUT"], float(os.environ["ZOOM"])
doc = fitz.open(pdf)
if idx < 0 or idx >= doc.page_count:
    sys.exit(f"pdf_page_render: page index {idx} out of range (0..{doc.page_count-1})")
pix = doc[idx].get_pixmap(matrix=fitz.Matrix(zoom, zoom))
pix.save(out)
print(f"pdf_page_render: {out}  {pix.width}x{pix.height}  (page {idx}, zoom {zoom})")
PY
