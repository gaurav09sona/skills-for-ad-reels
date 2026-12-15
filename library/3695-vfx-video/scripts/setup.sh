#!/usr/bin/env bash
# Set up the vfx-video environment (idempotent). Creates a venv and installs the
# light core deps. Manim is OPTIONAL — only pass --with-manim if you need LaTeX
# vector math typesetting (see references/manim-optional.md).
#
# Usage:
#   bash setup.sh                # core: numpy scipy pillow (+ checks ffmpeg)
#   bash setup.sh --with-manim   # also install manim (heavier)
set -u

say()  { printf "\033[1;34m[setup]\033[0m %s\n" "$*"; }
ok()   { printf "\033[1;32m[ ok ]\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m[warn]\033[0m %s\n" "$*"; }

OS="$(uname -s)"
WITH_MANIM=0
[ "${1:-}" = "--with-manim" ] && WITH_MANIM=1

# 1) ffmpeg — required to encode MP4
if command -v ffmpeg >/dev/null 2>&1; then
  ok "ffmpeg: $(ffmpeg -version 2>/dev/null | head -n1)"
else
  say "ffmpeg not found, installing..."
  if [ "$OS" = "Darwin" ] && command -v brew >/dev/null 2>&1; then brew install ffmpeg
  elif command -v apt-get >/dev/null 2>&1; then sudo apt-get update && sudo apt-get install -y ffmpeg
  else warn "Install ffmpeg manually (mac: brew install ffmpeg)."; fi
fi

# 2) Python venv (prefer uv, fall back to venv)
VENV="${VFX_VENV:-$HOME/.cache/vfx-video-venv}"
CORE="numpy scipy pillow"
if command -v uv >/dev/null 2>&1; then
  say "uv detected -> $VENV"
  uv venv "$VENV" >/dev/null 2>&1 || true
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  uv pip install --upgrade $CORE
  [ "$WITH_MANIM" = "1" ] && uv pip install --upgrade manim
else
  say "python3 venv -> $VENV"
  python3 -m venv "$VENV"
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  python -m pip install --upgrade pip >/dev/null
  python -m pip install --upgrade $CORE
  [ "$WITH_MANIM" = "1" ] && python -m pip install --upgrade manim
fi

# 3) verify core
if python -c "import numpy, scipy, PIL" >/dev/null 2>&1; then
  ok "core deps ready: $(python -c 'import numpy,scipy,PIL;print("numpy",numpy.__version__,"scipy",scipy.__version__,"Pillow",PIL.__version__)')"
else
  warn "core deps failed to import — check pip output above."
fi
[ "$WITH_MANIM" = "1" ] && { python -c "import manim" >/dev/null 2>&1 && ok "manim ready" || warn "manim import failed"; }

cat <<EOF

------------------------------------------------------------
Environment ready. Render with scripts/render.py (it activates this venv path
automatically when you source it, or run inside the venv).
venv: $VENV   (activate: source "$VENV/bin/activate")
------------------------------------------------------------
EOF
