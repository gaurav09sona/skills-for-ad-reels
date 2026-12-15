#!/usr/bin/env bash
# Render a dialogue video.
# Required: --audio <path|url> --json <path|url> --storyboard <path>
# Optional: --headshot <path|url> --out <path> --aspect 16:9|9:16|1:1 --brand "TEXT" --workdir <dir> --thumbnail
#
# Env: PEXELS_API_KEY (optional) — for hook bg_video lookups

set -euo pipefail
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"

AUDIO=""; JSON=""; STORYBOARD=""; OUT="./out.mp4"
HEADSHOT=""; ASPECT=""; BRAND=""; WORKDIR=""; MAKE_THUMB=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --audio) AUDIO="$2"; shift 2 ;;
    --json) JSON="$2"; shift 2 ;;
    --storyboard) STORYBOARD="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --headshot) HEADSHOT="$2"; shift 2 ;;
    --aspect) ASPECT="$2"; shift 2 ;;
    --brand) BRAND="$2"; shift 2 ;;
    --workdir) WORKDIR="$2"; shift 2 ;;
    --thumbnail) MAKE_THUMB=true; shift ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
done

[ -z "$AUDIO" ] && { echo "Missing --audio"; exit 1; }
[ -z "$JSON" ] && { echo "Missing --json"; exit 1; }
[ -z "$STORYBOARD" ] && { echo "Missing --storyboard"; exit 1; }

if [ -z "$WORKDIR" ]; then
  WORKDIR="$(mktemp -d -t dialogue-video.XXXX)"
fi
mkdir -p "$WORKDIR"
echo "[1/7] Project at $WORKDIR"

# Sync template (rsync if available)
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete "$SKILL_DIR/template/" "$WORKDIR/"
else
  rm -rf "$WORKDIR"/*
  cp -R "$SKILL_DIR/template/." "$WORKDIR/"
fi

# Always (re)generate SFX into public/sfx/ so they're served by staticFile
mkdir -p "$WORKDIR/public/sfx"
if [ ! -f "$WORKDIR/public/sfx/whoosh.wav" ]; then
  bash "$SKILL_DIR/scripts/gen-sfx.sh" "$WORKDIR/public/sfx" >/dev/null
fi

fetch() {
  if [[ "$1" =~ ^https?:// ]]; then curl -sSL -o "$2" "$1"; else cp "$1" "$2"; fi
}

echo "[2/7] Fetching audio + json"
fetch "$AUDIO" "$WORKDIR/public/dialogue.wav"
fetch "$JSON" "$WORKDIR/assets/dialogue.json"
cp "$STORYBOARD" "$WORKDIR/assets/storyboard.json"

# Apply meta overrides + headshot
if [ -n "$ASPECT" ] || [ -n "$BRAND" ] || [ -n "$HEADSHOT" ]; then
  HEADSHOT_BASENAME=""
  if [ -n "$HEADSHOT" ]; then
    HEADSHOT_BASENAME="$(basename "$HEADSHOT")"
    fetch "$HEADSHOT" "$WORKDIR/public/$HEADSHOT_BASENAME"
  fi
  python3 - "$WORKDIR/assets/storyboard.json" "$ASPECT" "$BRAND" "$HEADSHOT_BASENAME" << 'PY'
import json, sys
path, aspect, brand, headshot = sys.argv[1:5]
d = json.load(open(path))
d.setdefault("meta", {})
if aspect: d["meta"]["aspect"] = aspect
if brand: d["meta"]["brand"] = brand
if headshot: d["meta"]["headshot"] = headshot
json.dump(d, open(path, "w"), ensure_ascii=False, indent=2)
PY
fi

# Pre-fetch Pexels b-roll for hook scenes (only if bg_video set + key available)
echo "[3/7] Pre-fetching assets (Pexels b-roll + Simple Icons logos)"
mkdir -p "$WORKDIR/public/broll" "$WORKDIR/public/logos"
python3 - "$WORKDIR/assets/storyboard.json" "$WORKDIR" "$SKILL_DIR" << 'PY'
import json, os, subprocess, sys
sb_path, workdir, skill_dir = sys.argv[1:4]
sb = json.load(open(sb_path))

pexels_key = os.environ.get("PEXELS_API_KEY", "")

for sc in sb.get("scenes", []):
    props = sc.get("props", {})
    # Hook bg_video → Pexels lookup
    if sc.get("template") == "hook" and props.get("bg_video"):
        query = props["bg_video"]
        if pexels_key:
            slug = "".join(c if c.isalnum() else "_" for c in query)[:32]
            out = f"{workdir}/public/broll/{slug}.mp4"
            try:
                env = {**os.environ, "PEXELS_API_KEY": pexels_key}
                subprocess.run(["bash", f"{skill_dir}/scripts/fetch-pexels.sh", query, out], check=True, env=env, capture_output=True)
                # rewrite prop to local file path (relative to public/)
                props["bg_video"] = f"broll/{slug}.mp4"
                print(f"  ✓ Pexels: {query} → {slug}.mp4")
            except subprocess.CalledProcessError as e:
                print(f"  ✗ Pexels fetch failed for '{query}': {e.stderr.decode()[:200]}", file=sys.stderr)
                props["bg_video"] = None
        else:
            print(f"  ⚠ No PEXELS_API_KEY, skipping bg_video '{query}'", file=sys.stderr)
            props["bg_video"] = None
    # logo_flash → fetch SVGs from Simple Icons CDN; drop any that fail
    if sc.get("template") == "logo_flash":
        kept = []
        for slug in props.get("logos", []):
            out = f"{workdir}/public/logos/{slug}.svg"
            if os.path.exists(out) and os.path.getsize(out) > 200:
                kept.append(slug); continue
            url = f"https://cdn.simpleicons.org/{slug}/white"
            try:
                subprocess.run(["curl", "-sSL", "-o", out, url], check=True)
                if os.path.getsize(out) < 200:
                    os.remove(out)
                    print(f"  ✗ Logo dropped (404): {slug}", file=sys.stderr)
                else:
                    print(f"  ✓ Logo: {slug}")
                    kept.append(slug)
            except Exception as e:
                print(f"  ✗ Logo fetch failed: {slug} ({e})", file=sys.stderr)
        props["logos"] = kept

json.dump(sb, open(sb_path, "w"), ensure_ascii=False, indent=2)
PY

# Install deps if missing
if [ ! -d "$WORKDIR/node_modules" ]; then
  echo "[4/7] Installing npm deps (~30s)"
  (cd "$WORKDIR" && npm install --no-audit --no-fund --silent)
else
  echo "[4/7] Deps cached"
fi

CHROME="$(bash "$SKILL_DIR/scripts/find-chrome.sh")"
CHROME_FLAG=""
if [ -n "$CHROME" ]; then
  echo "[5/7] Chrome: $CHROME"
  CHROME_FLAG="--browser-executable=$CHROME"
else
  echo "[5/7] No local Chrome; Remotion will download"
fi

echo "[6/7] Rendering video → $OUT"
mkdir -p "$(dirname "$OUT")"
(cd "$WORKDIR" && npx remotion render Storyboarded "$OUT" --concurrency=4 $CHROME_FLAG --log=error)
echo "  ✓ Video: $OUT"

if [ "$MAKE_THUMB" = true ]; then
  THUMB_OUT="${OUT%.*}.thumb.png"
  echo "[7/7] Rendering thumbnail → $THUMB_OUT"
  (cd "$WORKDIR" && npx remotion still Thumbnail "$THUMB_OUT" $CHROME_FLAG --log=error)
  echo "  ✓ Thumbnail: $THUMB_OUT"
else
  echo "[7/7] Skipping thumbnail (pass --thumbnail to enable)"
fi

echo "✓ Done"
