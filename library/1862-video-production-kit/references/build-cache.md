# Incremental build cache (per-beat signatures)

A `build_clip.sh` renders every beat and then re-encodes the full crossfade
chain on each run. During iteration — tuning one beat's duration, crop, caption,
or re-timing beats to a narration take — rebuilding all of them plus the
full-length encode is the slow part. `scripts/build_cache.sh` makes the loop
incremental: unchanged beats are skipped, and the expensive final assembly runs
only when something changed.

## The idea

Each beat is a shell function that produces one output file. The cache signs a
beat as:

```
signature = hash( `declare -f <func>`  ⊕  shasum of each declared input file )
```

- Edit the beat's **code** (a duration, focal point, caption, crop) → the
  function's source text changes → that beat rebuilds.
- Change an **input asset** (a still, the PDF, a subtitle sidecar) → its hash
  changes → that beat rebuilds.
- Change **nothing** → cache hit, skipped.

`declare -f` normalizes away comments and whitespace, so re-commenting or
reformatting a beat does **not** cause a rebuild — only real logic changes do.

Measured on an 11-beat cue: full build ~120s → **1s** on a no-op re-run, **~25–35s**
when one beat changes (that beat + the full-length re-encode).

## Wiring it in

```sh
source "$KIT/scripts/build_cache.sh"

build_cue() {
  local T="tmp/cue"; mkdir -p "$T"
  local BEAT_REBUILT=0                 # the "something changed" flag
  local CR="assets/credits.tsv"        # source_credit.sh burns from it → sign it

  # beats: each produces one $T/<name>.mp4 (nested defs are fine)
  beat_a() { ken_burns.sh assets/x.jpg "$T/a_v.mp4" 8 zoom-in ... ; add_silence "$T/a_v.mp4" "$T/a.mp4"; }
  beat_b() { ... "$T/b.mp4"; }

  cached_beat "$T/a.mp4" beat_a assets/x.jpg "$CR"
  cached_beat "$T/b.mp4" beat_b assets/y.png "$CR"

  # Re-run the full-length chain/mux ONLY when a beat changed (or output gone):
  if [[ "$BEAT_REBUILT" -eq 1 || ! -f "stage/cue.mp4" ]]; then
    crossfade.sh "$T"/a.mp4 "$T"/b.mp4 "$T/chain.mp4"
    audio_attach.sh "$T/chain.mp4" narration.mp3 stage/cue.mp4
  else
    echo "  cache hit:  chain (no beat changed)"
  fi
}
```

**List every input the beat reads** in the `cached_beat` call — source
stills/video, subtitle sidecars, and `credits.tsv` if the beat runs
`source_credit.sh` (the credit text is burned into the frame). A missed input is
how a cache goes stale.

## Where it does and doesn't cache

- **Caches on:** the beat's own code + its listed input files.
- **Does NOT see:** shared helper functions the beat *calls* (your
  `srccred`/`add_silence` wrappers) or the kit scripts it invokes
  (`ken_burns.sh`, `caption_overlay.sh`, …). If you edit one of those, the beats
  that use it won't notice — force a rebuild with `rm <marker>` (one beat) or
  `rm -rf <tmp-dir> <output>` (all). The `.sig` files live beside the markers in
  the git-ignored `tmp/`.
- **Credit changes over-invalidate (intentionally):** editing any line in
  `SOURCES.md` regenerates `credits.tsv`, whose hash then differs, so every beat
  that lists `credits.tsv` rebuilds. Safe, occasionally broad.

## Gotcha: cue-level existence gates defeat it

If your top-level build has an existence gate like
`[[ -f stage/cue.mp4 ]] || build_cue`, it skips `build_cue` wholesale whenever
the output exists — so the internal per-beat cache never runs. For a cue under
active iteration, **always call `build_cue`** and let its internal cache + the
"rebuild the chain only if a beat changed" guard decide. Keep existence gates
only for finished cues you're not touching.

See also [build-conventions.md](build-conventions.md) for the overall
build-script shape.
