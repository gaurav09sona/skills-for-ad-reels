#!/usr/bin/env bash
# Mithqal Studio — one-time setup per session (safe to run again; skips what is already there).
# Workspace: $MS_HOME (default ./mstudio). Writes $MS_HOME/env.sh — every other script sources it.
set -u
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
MS_HOME="${MS_HOME:-$PWD/mstudio}"
mkdir -p "$MS_HOME/assets/fonts" "$MS_HOME/models"
cd "$MS_HOME"
ok(){ printf '  \033[32m✓\033[0m %s\n' "$1"; }
bad(){ printf '  \033[31m✗\033[0m %s\n' "$1"; MISSING=1; }
MISSING=0
echo "Mithqal Studio setup → $MS_HOME"

# --- system tools
command -v ffmpeg >/dev/null && ok "ffmpeg" || bad "ffmpeg (needed for audio and the final video)"
command -v node >/dev/null && ok "node $(node --version)" || bad "node / npm (needed for HyperFrames)"
command -v python3 >/dev/null && ok "python3" || bad "python3"

# --- npm: HyperFrames, GSAP, fonts
if [ ! -d node_modules/hyperframes ]; then
  [ -f package.json ] || npm init -y >/dev/null 2>&1
  npm i --no-audit --no-fund hyperframes gsap @fontsource/cairo @fontsource/tajawal @fontsource/amiri @fontsource/aref-ruqaa \
    @fontsource/reem-kufi @fontsource/lalezar @fontsource/el-messiri @fontsource/markazi-text >/dev/null 2>&1
fi
[ -d node_modules/hyperframes ] && ok "HyperFrames" || bad "HyperFrames (npm install failed — is the npm registry reachable?)"
[ -f node_modules/gsap/dist/gsap.min.js ] && cp node_modules/gsap/dist/gsap.min.js assets/ && ok "GSAP" || bad "GSAP"

# --- fonts → assets/fonts + assets/fonts.css
python3 - <<'EOF'
import os, glob, shutil
AR = "U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC"
LA = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
FAM = {"cairo": "Cairo", "tajawal": "Tajawal", "amiri": "Amiri", "aref-ruqaa": "Aref Ruqaa", "reem-kufi": "Reem Kufi",
       "lalezar": "Lalezar", "el-messiri": "El Messiri", "markazi-text": "Markazi Text"}
css = []
for pkg, fam in FAM.items():
    for f in sorted(glob.glob(f"node_modules/@fontsource/{pkg}/files/{pkg}-*-normal.woff2")):
        base = os.path.basename(f); parts = base[len(pkg) + 1:].split("-")      # subset-weight-normal.woff2
        if len(parts) != 3 or parts[0] not in ("arabic", "latin"): continue
        shutil.copy(f, "assets/fonts/" + base)
        css.append(f'@font-face{{font-family:"{fam}";font-weight:{parts[1]};font-style:normal;font-display:block;'
                   f'src:url(fonts/{base}) format("woff2");unicode-range:{AR if parts[0] == "arabic" else LA};}}')
open("assets/fonts.css", "w").write("\n".join(css))
print(f"  \033[32m✓\033[0m fonts ({len(css)} faces)")
EOF

# --- a Chrome for rendering
BR=""
for c in "${HYPERFRAMES_BROWSER_PATH:-}" "$(command -v google-chrome 2>/dev/null)" "$(command -v chromium 2>/dev/null)" "$(command -v chromium-browser 2>/dev/null)" \
         $(ls -d "$HOME"/.cache/ms-playwright/chromium-*/chrome-linux/chrome 2>/dev/null) $(ls -d "$MS_HOME"/browsers/chrome-headless-shell/*/*/chrome-headless-shell 2>/dev/null); do
  if [ -n "$c" ] && [ -x "$c" ]; then BR="$c"; break; fi
done
if [ -z "$BR" ]; then
  npx --yes @puppeteer/browsers install chrome-headless-shell@stable --path "$MS_HOME/browsers" >/dev/null 2>&1
  BR="$(ls -d "$MS_HOME"/browsers/chrome-headless-shell/*/*/chrome-headless-shell 2>/dev/null | head -1)"
fi
if [ -z "$BR" ]; then   # second try: Playwright's Chromium
  (pip install -q --break-system-packages playwright >/dev/null 2>&1 || pip install -q playwright >/dev/null 2>&1) && python3 -m playwright install chromium >/dev/null 2>&1
  BR="$(ls -d "$HOME"/.cache/ms-playwright/chromium-*/chrome-linux*/chrome 2>/dev/null | head -1)"
fi
[ -n "$BR" ] && ok "Chrome: $BR" || bad "Chrome — no browser found and the download was blocked. Rendering is not possible here."

# --- python: ASR + audio
python3 -c "import sherpa_onnx, soundfile, numpy, scipy" 2>/dev/null || pip install -q --break-system-packages sherpa-onnx soundfile numpy scipy >/dev/null 2>&1 \
  || pip install -q sherpa-onnx soundfile numpy scipy >/dev/null 2>&1
python3 -c "import sherpa_onnx, soundfile, numpy, scipy" 2>/dev/null && ok "python: sherpa-onnx, soundfile, numpy, scipy" || bad "python packages (sherpa-onnx …)"

# --- Whisper turbo (open source, sherpa-onnx build) — ~560 MB, once
M="$MS_HOME/models/sherpa-onnx-whisper-turbo"
if [ ! -f "$M/turbo-tokens.txt" ]; then
  curl -sSL -o "$MS_HOME/models/w.tar.bz2" https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2 \
    && tar xjf "$MS_HOME/models/w.tar.bz2" -C "$MS_HOME/models" && rm -f "$MS_HOME/models/w.tar.bz2"
fi
[ -f "$M/turbo-tokens.txt" ] && ok "Whisper turbo (ASR)" || echo "  ! Whisper model not downloaded — transcription will need the words pasted by the user (--text)."

cat > "$MS_HOME/env.sh" <<EOF
export MS_HOME="$MS_HOME"
export MS_SKILL="$SKILL_DIR"
export MS_ASR="$M"
export HYPERFRAMES_BROWSER_PATH="$BR"
export HYPERFRAMES_SKIP_SKILLS=1
EOF
echo "env → $MS_HOME/env.sh"
[ "$MISSING" = 0 ] && echo "READY" || echo "NOT READY (see ✗ above)"
