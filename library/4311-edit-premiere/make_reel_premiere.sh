#!/usr/bin/env bash
# make_reel_premiere.sh — ONE COMMAND. Turn a take folder into a finished reel LIVE in Adobe Premiere Pro.
#
#   ANTHROPIC_API_KEY=... ~/.claude/skills/edit-premiere/make_reel_premiere.sh \
#       "$BOOST_DATA/reels/2026-06-24/03" ["Reel 03"]
#
# Premiere must be OPEN with the CEP bridge started (Window > Extensions > MCP Bridge; /tmp/premiere-mcp-bridge),
# and the local Adobe_Premiere_Pro_MCP must carry the edit-premiere patches (clip Position in
# set_clip_properties; alphaUsage in set_footage_interpretation) — reinstalling the MCP reverts them.
#
# Runs the same NLE-agnostic prep as edit-kdenlive (cached/idempotent; FORCE=1 to redo), then composes the
# reel LIVE into a new Premiere sequence instead of writing a .kdenlive file:
#   1 sync (GCC-PHAT)            2 verbatim transcript -> tight word times -> retake removal -> edge snap
#   3 b-roll (plan+fetch+render) 4 subject matte (RVM)   5 compose cut + SRT captions + b-roll + cutout
# Toggles: NO_BROLL=1 NO_MATTE=1 NO_CAPTIONS=1. PROXY=1 to pre-render proxy stand-ins (off by default —
# Premiere edits the original footage and does its own proxying).
# PHASE=cut builds ONLY a straight cut (video on V1, audio aligned on A1) then STOPS so you can hand-edit
# the timeline; PHASE=resume re-reads the edited timeline and adds captions/b-roll/cutout/styles aligned to
# your edits (captions+cutout follow trims/deletes/reorders; b-roll/styles follow trims+deletes+block moves).
# Default PHASE=full = the one-shot below. LCUT=1 restores the staggered L/J-cut audio bed (full mode).
# STYLES=1 builds the per-beat auto-pick demo over black as STYLE_REELS=5 distinct styled final-reel
# sequences by default (seeds DEMO_SEED..DEMO_SEED+N-1; STYLE_REELS=1 for a single reel). STYLE_OPTS=N
# is b-roll options/beat. The demo look
# is VISION-RANKED (rank_styles.py) when ANTHROPIC_API_KEY is set; DEMO_RANK=0 / no key -> seeded pick
# (DEMO_SEED=N re-rolls), DEMO=0 skips the demo. Premiere-specific limits vs kdenlive: no hideable options
# palette (toggle_track_visibility is a no-op -> STYLE_PALETTE=1 is degraded), and STYLE captions are
# native SRT/centered (STYLE_CAPTIONS=overlay = positioned burned captions, currently non-compositing).
# Heavy stages use the shared model venvs under ~/.cache/edit-reels (see edit-kdenlive SKILL.md).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TAKE="${1:?take folder, e.g. .../reels/2026-06-24/03}"; TAKE="${TAKE%/}"
NAME="${2:-Reel $(basename "$TAKE")}"
CV="$HOME/.cache/edit-reels/crisper-venv"
WV="$HOME/.cache/edit-reels/whisperx-venv"
W="$TAKE/.work"; mkdir -p "$W" "$TAKE/broll"
WAV="$TAKE/.sync/dji_synced.wav"
REFINED="$W/crisper_refined.json"
FORCE="${FORCE:-}"
PHASE="${PHASE:-full}"     # full | cut | resume  (two-phase hand-edit workflow; see compose_reel_premiere.py)
have () { [ -z "$FORCE" ] && [ -s "$1" ]; }
step () { echo; echo "########## $1 ##########"; }

# ===== Optional Langfuse tracing (opt-in; a no-op if unconfigured — see lf_trace.py) =====
# Put your keys in langfuse.env (cp langfuse.env.example langfuse.env) to see every prompt + output
# of this build in Langfuse:  LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY / LANGFUSE_BASE_URL.
LF_ENV="${LANGFUSE_ENV_FILE:-$HERE/langfuse.env}"
[ -f "$LF_ENV" ] && { set -a; . "$LF_ENV"; set +a; }
# ===== Machine-specific absolute paths (gitignored; copy local.env.example -> local.env) =====
# Sets BOOST_DATA (your reels / company_logos / footage_library root) for the Python stages.
LOCAL_ENV="${LOCAL_ENV_FILE:-$HERE/local.env}"
[ -f "$LOCAL_ENV" ] && { set -a; . "$LOCAL_ENV"; set +a; }
# Tie every LLM-calling stage of THIS build into ONE clickable Langfuse session.
export REEL_NAME="$NAME"
export REEL_SESSION="${REEL_SESSION:-$(date +%Y%m%d-%H%M%S)-$(basename "$TAKE")}"
[ -n "${LANGFUSE_PUBLIC_KEY:-}" ] && echo "langfuse: tracing this build as session '$REEL_SESSION'"

# ===== API keys: Jake keeps ANTHROPIC_API_KEY / DEEPGRAM_API_KEY exported in ~/.zshrc =====
# Non-interactive shells (e.g. an agent's Bash tool) source ~/.zshenv, NOT ~/.zshrc, so those
# keys are invisible and the :? checks below would abort. Pull just the keys we need from an
# interactive zsh (which sources ~/.zshrc) when they're missing from the current env. Values
# are eval'd straight into this shell — never printed.
for _k in ANTHROPIC_API_KEY DEEPGRAM_API_KEY OPENAI_API_KEY; do
  if [ -z "$(eval "echo \${$_k:-}")" ] && command -v zsh >/dev/null 2>&1; then
    eval "$(zsh -ic "printf 'export %s=%q\n' $_k \"\$$_k\"" 2>/dev/null)"
  fi
done

# ===== PHASE 1 lead-in (cut + full): sync + transcript (+proxy). Skipped on resume (cached). =====
if [ "$PHASE" != "resume" ]; then
  step "1 sync (GCC-PHAT)"
  have "$WAV" && echo "cached $WAV" || /usr/bin/python3 "$HERE/sync_audio.py" "$TAKE" || exit 1

  step "2 transcript: word-timing (Deepgram default) -> retake removal -> edge snap"
  if have "$REFINED"; then echo "cached $REFINED"; else
    # TRANSCRIBER=deepgram (default): ONE cloud call (asr_provider.py) returns tight word-end
    # times, replacing the CrisperWhisper + WhisperX forced-align pair. Chosen 2026-07-13 —
    # Deepgram nova-3 bounds word ends tightly (no dead-air tails); ElevenLabs Scribe inflated
    # last-word ends across pauses and CrisperWhisper needs the WhisperX pass to fix the same.
    # TRANSCRIBER=crisper restores the local two-model path.
    TRANSCRIBER="${TRANSCRIBER:-deepgram}"
    if [ "$TRANSCRIBER" = "deepgram" ]; then
      : "${DEEPGRAM_API_KEY:?set DEEPGRAM_API_KEY (or TRANSCRIBER=crisper) for transcription}"
      "$WV/bin/python" "$HERE/asr_provider.py" deepgram "$WAV" "$W/crisper_aligned.json" || exit 1
    else
      "$CV/bin/python" "$HERE/transcribe_crisper.py" "$WAV" "$W/crisper_clean.json" || exit 1
      "$WV/bin/python" "$HERE/align_words.py" "$W/crisper_clean.json" "$WAV" "$W/crisper_aligned.json" || exit 1
    fi
    : "${ANTHROPIC_API_KEY:?set ANTHROPIC_API_KEY for retake removal}"
    "$WV/bin/python" "$HERE/correct_takes.py" "$W/crisper_aligned.json" "$W/crisper_corrected.json" || exit 1
    "$WV/bin/python" "$HERE/refine_edges.py" "$W/crisper_corrected.json" "$WAV" "$REFINED" || exit 1
  fi

  if [ -n "${PROXY:-}" ]; then
    step "4b proxy clips (smooth-playback stand-ins for hand-editing; same frame timing as originals)"
    /usr/bin/python3 "$HERE/proxies.py" "$TAKE" || echo "!! proxy gen failed (editing off originals)"
  fi  # OFF by default — Premiere edits/proxies the originals itself; PROXY=1 to pre-render stand-ins
fi

# ===== PHASE 1 stop: build ONLY the straight cut, then hand off for editing =====
if [ "$PHASE" = "cut" ]; then
  step "5 compose CUT ONLY -> straight cut on V1 + aligned A1 (Premiere must be open + CEP bridge started)"
  /usr/bin/python3 -c "import sys; sys.path.insert(0,'$HERE'); import premiere_nle as P; c=P.MCPClient(timeout=12); c.call('get_project_info'); c.close()" \
    || { echo "!! Premiere CEP bridge not responding — open Premiere + start the MCP Bridge panel, then re-run."; exit 1; }
  PHASE=cut /usr/bin/python3 "$HERE/compose_reel_premiere.py" "$REFINED" "$TAKE" "$NAME" || exit 1
  echo; echo "PHASE 1 DONE -> hand-edit '$NAME cut' in Premiere (trim / delete / reorder), leave it ACTIVE,"
  echo "       then run:  PHASE=resume $0 \"$TAKE\" \"$NAME\"   to add captions / b-roll / cutout / styles."
  exit 0
fi

# ===== asset prep (full + resume; NOT needed for the cut-only phase) =====
[ "$PHASE" = "resume" ] && [ ! -s "$REFINED" ] && { echo "!! $REFINED missing — run PHASE=cut (or full) first."; exit 1; }

if [ -z "${NO_BROLL:-}" ]; then
  step "3 b-roll: segments -> plan -> fetch (logos/images/screenshots/news) -> render designs -> brand verify"
  if have "$TAKE/broll/broll_plan.json"; then
    echo "cached b-roll -> $TAKE/broll  (FORCE=1 to re-plan/fetch/render designs)"
  else
    : "${ANTHROPIC_API_KEY:?set ANTHROPIC_API_KEY for b-roll planning}"
    /usr/bin/python3 "$HERE/broll_segments.py" "$REFINED" "$W/broll_segments.json" || echo "!! segments failed"
    "$WV/bin/python" "$HERE/plan_broll.py" "$W/broll_segments.json" "$TAKE/broll" || echo "!! plan failed"
    /usr/bin/python3 "$HERE/fetch_logos.py" "$TAKE/broll" || echo "!! logos (continuing)"
    "$WV/bin/python" "$HERE/fetch_web_images.py" "$TAKE/broll" || echo "!! web images (continuing)"
    /usr/bin/python3 "$HERE/shoot_webpages.py" "$TAKE/broll" || echo "!! screenshots (continuing)"
    "$WV/bin/python" "$HERE/fetch_news.py" "$TAKE/broll" || echo "!! news (continuing)"
    /usr/bin/python3 "$HERE/render_designs.py" "$TAKE/broll" || echo "!! designs (continuing)"
    [ -n "$ANTHROPIC_API_KEY" ] && "$WV/bin/python" "$HERE/review_designs.py" "$TAKE/broll" \
      || echo "!! design overlap review skipped (no key / continuing)"
    # brand-compliance design review (one revision iteration) — only acts on brand-styled designs
    # (DESIGN_STYLE!=default); self-skips otherwise. Deterministic palette/effect audit + vision check
    # vs the brand guide, then one fix + re-verify. BRAND_REVIEW_MAX=2 (=one revision). BRAND_GUIDE=path.
    "$WV/bin/python" "$HERE/verify_brand.py" "$TAKE/broll" || echo "!! brand verify skipped (continuing)"
  fi
fi

if [ -z "${NO_MATTE:-}" ]; then
  step "4 subject matte (RVM background removal @29.97)"
  "$WV/bin/python" "$HERE/matte_subject.py" "$TAKE" || echo "!! matte failed (continuing without cutout)"
fi

if [ -n "${STYLES:-}" ]; then
  step "4c upright speaker source (style bands cover-crop the speaker in upright 1080x1920 space)"
  /usr/bin/python3 "$HERE/upright_speaker.py" "$TAKE" || echo "!! upright speaker failed"

  step "4d inset b-roll crops (vision: pan each inset photo so nothing important is cut, <=3 looks)"
  if [ -z "${ANTHROPIC_API_KEY:-}" ]; then echo "no ANTHROPIC_API_KEY -> inset uses center crop"
  elif have "$TAKE/broll/inset_crops.json"; then echo "cached $TAKE/broll/inset_crops.json"
  else "$WV/bin/python" "$HERE/inset_crops.py" "$TAKE/broll" || echo "!! inset crops (continuing, center crop)"
  fi

  step "4e rank styles (vision: look at each beat's style×b-roll options, pick the best look + fit)"
  if [ "${DEMO_RANK:-}" = "0" ] || [ -z "${ANTHROPIC_API_KEY:-}" ]; then
    echo "ranking off (DEMO_RANK=0 or no ANTHROPIC_API_KEY) -> demo falls back to seeded random pick"
  elif have "$TAKE/styles/demo_picks.json"; then echo "cached $TAKE/styles/demo_picks.json"
  else "$WV/bin/python" "$HERE/rank_styles.py" "$REFINED" "$TAKE" \
         || echo "!! style ranking (continuing, demo uses random)"
  fi
fi

STEP5="5 compose -> LIVE Premiere sequence (Premiere must be open + CEP bridge started)"
[ "$PHASE" = "resume" ] && STEP5="5 resume -> add captions/b-roll/cutout/styles onto your EDITED sequence"
step "$STEP5"
# Preflight: confirm the bridge answers before the long compose, so we fail fast with a clear message.
/usr/bin/python3 -c "import sys; sys.path.insert(0,'$HERE'); import premiere_nle as P; c=P.MCPClient(timeout=12); c.call('get_project_info'); c.close()" \
  || { echo "!! Premiere CEP bridge not responding — open Premiere and start the MCP Bridge panel (/tmp/premiere-mcp-bridge), then re-run."; exit 1; }
PHASE="$PHASE" /usr/bin/python3 "$HERE/compose_reel_premiere.py" "$REFINED" "$TAKE" "$NAME" || exit 1

echo; echo "DONE -> live Premiere sequence '$NAME cut'  (review in Premiere; b-roll options are stacked tracks — solo/delete to keep one)"
[ -n "${STYLES:-}" ] && echo "       STYLES: the demo·* tracks are the vision-ranked per-beat reel over black (no hideable palette on Premiere)"
echo "       Export when ready: Premiere File > Export, or export_sequence via a vertical 1080x1920 .epr (AME may be blocked in headless envs)."
