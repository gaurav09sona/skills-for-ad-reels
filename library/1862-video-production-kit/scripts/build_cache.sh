#!/usr/bin/env bash
# build_cache.sh — a per-step signature cache for build scripts. SOURCE this
# file (do not execute it); it defines the shell function `cached_beat`.
#
# Why: a documentary build_clip.sh renders every beat (Ken Burns pass, spotlight,
# composite) from scratch on each run, then re-encodes the full crossfade chain.
# While you iterate on ONE beat's duration/crop/caption, rebuilding all of them
# plus the full-length encode is slow. This cache skips beats that did not change
# and re-runs the expensive final assembly only when something did — turning a
# ~2-minute rebuild into ~1s (no-op) or ~one-beat + the chain.
#
# How: each beat is a shell function that produces one output file (the MARKER).
# `cached_beat` signs the beat as hash( the function's SOURCE TEXT ⊕ the
# content-hash of every input file you list ). Editing the beat's code (a
# duration, a focal point, a caption string, a crop) OR any input asset changes
# the signature, so that beat — and only that beat — rebuilds. Comments and
# whitespace are stripped by `declare -f`, so re-commenting/reformatting a beat
# does NOT trigger a rebuild.
#
# Usage (inside a build script):
#   KIT="${KIT:-.../video-production-kit}"
#   source "$KIT/scripts/build_cache.sh"
#   local BEAT_REBUILT=0                       # the "something changed" flag
#   local CR="$A/credits.tsv"                  # burned by source_credit.sh → sign it
#   beat_a() { ken_burns.sh "$A/x.jpg" "$T/a_v.mp4" 8 zoom-in ...; caption ...; add_silence ...; }
#   cached_beat "$T/a.mp4" beat_a "$A/x.jpg" "$CR"
#   cached_beat "$T/b.mp4" beat_b "$A/y.png" "$CR"
#   ...
#   # Re-run the full-length chain/mux ONLY if a beat rebuilt (or output missing):
#   if [[ "$BEAT_REBUILT" -eq 1 || ! -f "$OUT/cue.mp4" ]]; then
#     crossfade.sh "$T"/*.mp4 "$T/chain.mp4"; audio_attach.sh ...
#   else echo "  cache hit: chain (no beat changed)"; fi
#
# cached_beat MARKER FUNC [INPUT...]
#   MARKER : the output file the beat produces (its .sig is written alongside).
#   FUNC   : name of the beat function (must be defined before this call).
#   INPUT  : EVERY file the beat reads — source stills/video, subtitle sidecars,
#            AND the derived credits.tsv if the beat calls source_credit.sh
#            (the credit text is burned in). Miss one and the cache can go stale.
#   On rebuild, sets BEAT_REBUILT=1 in the caller (bash dynamic scope) so a
#   downstream assembly step can tell something changed.
#
# CAVEATS — document these where you use it:
#   - Shared helpers the beat CALLS (your srccred/add_silence wrappers) and the
#     kit scripts it invokes (ken_burns.sh, caption_overlay.sh, …) are NOT part
#     of FUNC's source text. Editing THOSE will not invalidate a beat — force it
#     with `rm <marker>` (one beat) or `rm -rf <tmp> <output>` (all).
#   - Changing a credit line in SOURCES.md changes credits.tsv → every beat that
#     lists credits.tsv rebuilds. That over-invalidation is intentional (safe).
#   - Define beats as functions (nested inside the cue builder is fine — bash
#     defines them globally at runtime, before the cached_beat calls run).
#
# Dependencies: shasum, awk (both standard on macOS/Linux). No ffmpeg here.

cached_beat() {
  local marker="$1" func="$2"; shift 2
  local f sig
  sig=$( { declare -f "$func"; for f in "$@"; do shasum "$f"; done; } | shasum | awk '{print $1}' )
  if [[ -f "$marker" && -f "$marker.sig" && "$(cat "$marker.sig" 2>/dev/null)" == "$sig" ]]; then
    echo "  cache hit:  $func"
    return 0
  fi
  echo "  building:   $func"
  "$func"
  printf '%s\n' "$sig" > "$marker.sig"
  BEAT_REBUILT=1
}
