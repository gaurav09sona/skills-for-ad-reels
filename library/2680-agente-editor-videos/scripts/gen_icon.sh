#!/bin/bash
# Genera UN ícono transparente: GPT Image 2 -> bria/remove-background -> <iconos_dir>/<slug>.png
# Uso: gen_icon.sh "<slug>" "<prompt en inglés>" "<iconos_dir>"
#   <iconos_dir> = ruta ABSOLUTA a .../public/assets/iconos (default: ./remotion-motions/public/assets/iconos del cwd)
set -e
export PATH="$HOME/.npm-global/bin:$PATH"
SLUG="$1"; PROMPT="$2"
ICO="${3:-$(pwd)/remotion-motions/public/assets/iconos}"
mkdir -p "$ICO"
STYLE="3D glossy rendered icon, vibrant saturated colors, centered, full object visible, plain light grey studio background, soft studio lighting, premium modern app-icon style, subtle orange rim light, high detail, no text, no checkerboard pattern"

echo "  [gen_icon] generando '$SLUG'…"
wavespeed run openai/gpt-image-2/text-to-image \
  --input prompt="$PROMPT. $STYLE" \
  --input output_format="png" --input size="1024x1024" --input quality="high" \
  --download "$ICO/${SLUG}_raw.png" >/dev/null 2>&1

URL=$(wavespeed upload "$ICO/${SLUG}_raw.png" --json 2>/dev/null | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('url') or d.get('download_url',''))" 2>/dev/null)
if [ -z "$URL" ]; then echo "  [gen_icon] ERROR: upload falló ($SLUG)"; exit 1; fi

wavespeed run bria/remove-background --input image="$URL" --download "$ICO/${SLUG}.png" >/dev/null 2>&1
ALPHA=$(python3 -c "from PIL import Image;print(Image.open('$ICO/${SLUG}.png').convert('RGBA').load()[0,0][3])" 2>/dev/null)
rm -f "$ICO/${SLUG}_raw.png"
echo "  [gen_icon] OK: assets/iconos/${SLUG}.png  (corner alpha=$ALPHA, 0=transparente)"
