#!/usr/bin/env bash
# Regenerate the example gallery in ../README.md.
#
# Clones the three upstream repos at the pinned commits below, runs
# `motion arch --render` against each, and writes the graph JSON, the
# self-contained page, and a PNG still into examples/<name>/.
#
# The PNG is only for the README — `motion arch --render` produces the .html,
# and everything animated lives there.
#
#   bash examples/generate.sh
#
# Requires: the `motion` binary (bash install.sh), git, and a Chromium-based
# browser for the stills (override with $MOTION_EXAMPLES_CHROMIUM).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(dirname "$here")"
work="${MOTION_EXAMPLES_WORK:-${TMPDIR:-/tmp}/motion-examples}"

motion="${MOTION_BIN:-$root/motion}"
[ -x "$motion" ] || motion="$(command -v motion)"

chromium="${MOTION_EXAMPLES_CHROMIUM:-}"
if [ -z "$chromium" ]; then
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" \
           "$(command -v google-chrome || true)" \
           "$(command -v chromium || true)"; do
    [ -n "$c" ] && [ -x "$c" ] && chromium="$c" && break
  done
fi

# name | upstream | pinned commit | extra motion arch flags
examples='
fzf|https://github.com/junegunn/fzf|15f64c4|
hugo|https://github.com/gohugoio/hugo|49dceb1|--max-nodes 6
fastapi|https://github.com/tiangolo/fastapi|66b2c5a|--max-nodes 6
'

mkdir -p "$work"
echo "$examples" | while IFS='|' read -r name url sha flags; do
  [ -n "$name" ] || continue
  src="$work/$name"
  if [ ! -d "$src" ]; then
    echo "--- cloning $name"
    git clone -q "$url" "$src"
  fi
  git -C "$src" fetch -q origin "$sha" 2>/dev/null || true
  git -C "$src" checkout -q "$sha"

  out="$here/$name"
  mkdir -p "$out"
  echo "--- surveying $name"
  # shellcheck disable=SC2086
  "$motion" arch --out "$out/$name.html" --render \
      --graph-out "$out/$name.json" $flags "$src" 2>&1 \
      | tee "$out/$name.txt"

  # The stdout is committed, so scrub the two machine-specific absolute paths out
  # of it: the clone under $work, and this checkout.
  perl -pi -e "s{\Q$src\E}{<repo>}g; s{\Q$out\E/}{examples/$name/}g" "$out/$name.txt"

  if [ -n "$chromium" ]; then
    echo "--- still for $name"
    "$chromium" --headless --disable-gpu --hide-scrollbars \
      --window-size=1600,1000 --virtual-time-budget=6000 \
      --screenshot="$out/$name.png" "file://$out/$name.html" >/dev/null 2>&1
  else
    echo "--- no Chromium found; skipping the still for $name"
  fi
done

echo "done — examples/*/ updated"
