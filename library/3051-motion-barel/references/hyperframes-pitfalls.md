# HyperFrames pitfalls (observed on October 9 and 10, 2026, CLI 0.8.143)

Every pitfall was hit in production; each one comes with the fix that was applied.

| Pitfall | Fix |
|---|---|
| `hyperframes init` updates the global skills without asking (`--skip-skills` is ignored) | `HYPERFRAMES_SKIP_SKILLS=1` in front of every `init` and `capture` command |
| Without a HeyGen account: no voice and no music; Kokoro and MusicGen are not installed (and Kokoro is weak in French) | Voice and music from the tool chosen at step 5; premixed music bed supplied as a "host" file (`audio_meta.json`: `bgm` with `source: "host"`, `volume: 1.0`, `sfx: []`) |
| `build-frame.mjs` can produce an unreadable palette (accent #123356 on a #163B5F background, self-check says "ok") | Proofread `frame.md` and rewrite the colors from `BRAND.md` |
| Capture does not pick up the fonts, and not always the logo | `scripts/polices_locales.py` (local fonts); logo taken from the website or supplied, copied into `capture/assets/` and `assets/` |
| The catalog's `world-map` block loads its data from the Internet at render time | Local map with `scripts/carte_svg.py` |
| `frame-packets.mjs` rejects a packet larger than 48,000 bytes | At most 3 animation rules per shot; drop the last one if it is rejected |
| `blueprint:` must contain the identifier alone (`spatial-pan-stations (Adapt)`) | Any explanation goes in `blueprint_note:` |
| `stage-assets.mjs` handles several names in `asset_candidates` poorly | Copy the files you need into `assets/` by hand; `asset_candidates: none` when there are none |
| The role requires identifiers prefixed with the `frame_id`, which starts with a digit; the lint flags them | Prefix with a letter: `f01-map-hook-…` |
| `check` reports false overlaps (double-sided cards, watermarks) | `data-layout-ignore` on the decorative element |
| Contrast measured halfway through a light-to-dark background transition | Hard cut (`cut`) at that junction |
| `audio.mjs sync-durations` only knows about voice lines | Shot durations = voice durations (margins included); for a music video, write the durations by hand from the musical grid |
| Agents share the browser pane | Forbid them from using it: verify with `snapshot` on a test copy |
| Bash heredoc containing apostrophes (frequent in French copy): fails under Git Bash | Write scripts to `.py` files instead of inline |
| `python -I` ignores `PYTHONIOENCODING` (accented characters display incorrectly) | `sys.stdout.reconfigure(encoding="utf-8")` inside the script |

Pinned, tested version: HyperFrames skills at commit `1de8b5ae` (October 9, 2026) with CLI 0.8.143. Before moving to a newer version: test it on a small project, then update this sheet.
