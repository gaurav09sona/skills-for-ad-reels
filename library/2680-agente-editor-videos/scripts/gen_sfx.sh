#!/bin/bash
# Sintetiza los SFX base con ffmpeg (whoosh, pop, impact, riser).
# Uso: gen_sfx.sh "<sfx_dir>"
#   <sfx_dir> = ruta ABSOLUTA a .../public/assets/sfx (default: ./remotion-motions/public/assets/sfx del cwd)
set -e
export PATH="$HOME/.npm-global/bin:$PATH"
SFX="${1:-$(pwd)/remotion-motions/public/assets/sfx}"
mkdir -p "$SFX"

# WHOOSH: ruido rosa filtrado con envolvente
ffmpeg -y -v error -f lavfi -i "anoisesrc=d=0.4:c=pink:a=0.5" \
  -af "highpass=f=300,lowpass=f=6000,afade=t=in:st=0:d=0.12:curve=exp,afade=t=out:st=0.18:d=0.22,volume=2.2" "$SFX/whoosh.wav"
# POP: blip corto
ffmpeg -y -v error -f lavfi -i "sine=frequency=820:duration=0.09" \
  -af "afade=t=in:st=0:d=0.005,afade=t=out:st=0.02:d=0.07,volume=1.4" "$SFX/pop.wav"
# IMPACT: thump grave + click
ffmpeg -y -v error -f lavfi -i "sine=frequency=70:duration=0.45" -f lavfi -i "anoisesrc=d=0.12:c=white:a=0.6" \
  -filter_complex "[0:a]afade=t=out:st=0.06:d=0.39,volume=4[a];[1:a]highpass=f=1500,afade=t=out:st=0.02:d=0.1,volume=1.5[b];[a][b]amix=inputs=2:duration=longest" "$SFX/impact.wav"
# RISER: tono ascendente
ffmpeg -y -v error -f lavfi -i "sine=frequency=200:duration=0.7" \
  -af "volume=1.0,afade=t=in:st=0:d=0.4,afade=t=out:st=0.55:d=0.15" "$SFX/riser.wav"

echo "SFX listos en assets/sfx/: whoosh pop impact riser"
ls -1 "$SFX"/*.wav
