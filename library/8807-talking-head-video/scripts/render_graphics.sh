#!/bin/bash
# Render every Remotion composition listed (or all) to ProRes 4444 .mov (alpha).
# Alpha matters: the clipFade in theme.tsx fades each clip's edges to transparent
# so it crossfades onto the talking head instead of cutting to black.
#
# Usage:
#   render_graphics.sh REMOTION_DIR OUT_DIR [Comp1 Comp2 ...]
#   (no comp names -> renders the default list below; edit to match your Root.tsx)
set -e
RDIR="$1"; OUT="$2"; shift 2 || true
mkdir -p "$OUT"
COMPS=("$@")
if [ ${#COMPS[@]} -eq 0 ]; then
  COMPS=(RecruitChart ThesisKeys MedicalCards WetDry PromptToDrug Edison)
fi
cd "$RDIR"
for id in "${COMPS[@]}"; do
  echo "=== render $id ==="
  npx remotion render src/index.ts "$id" "$OUT/${id}.mov" --codec=prores --prores-profile=4444
done
echo "done -> $OUT"
