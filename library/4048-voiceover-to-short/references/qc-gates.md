# Short QC Gates

A render is deliverable only when every blocking gate below passes. Record results in a machine-readable QC report plus a short human summary. Do not mark “pass with known issue” for a blocking failure.

## Automated gates — run all of these, on both masters

| What it proves | Command | Passes when | Report |
|---|---|---|---|
| No speech was silently dropped by ASR | `rms_profile.py <audio> <asr.json>` | every voiced RMS run is covered by at least one word | `work/asr_coverage.json` |
| No clip is reused or looped | `check_repeats.py` | no shared source range **and** no cut pair closer than 26 differing dHash bits | `qc/repeat-check.json` |
| Nothing is drawn over the gameplay rectangle | `check_gameplay_rect.py <final> <background>` | hot pixels ≤ 1 %, worst row deviation ≤ 20 levels | `qc/gameplay-rect*.json` |
| Technical delivery | `qc_short.py <final> --expected-frames N --expected-duration-ms M` | all 12 gates | `out/qc-report*.json` |
| No black stretch, caught before rendering | `check_black.py <precomposite>` | no run of at least 0.12 s of black | `qc/black.json` |
| Music does not sit on the voice | `speech_band.py <v1> <v2>` | 300–3400 Hz moves ≤ 0.5 dB after loudness alignment | `qc/speech-band.json` |

The music master is checked with `--skip-before 16` on the rectangle gate: frames
0–13 carry the requested entry punch, which is a whole-canvas scale and exposure
ramp rather than an element drawn over the rectangle. Excluding it explicitly is
required; loosening the thresholds to absorb it is not acceptable.

Two review steps are deliberately **not** gates, because a threshold calibrated
to catch them also fails good work:

- `review_adjacent.py` renders the frames meeting at every cut whose two sides
  came from nearly the same place in one source. Judge by eye whether the image
  changed; see the same-take trap in `SKILL.md` for the measurements showing why a hash
  cannot decide this.
- Subject-state review: does each cut show the right *version* of the character
  for the line it plays under? See section 2c of `semantic-scene-mapping.md`.

The twelve `qc_short.py` gates are: resolution 1080x1920, square pixels, constant
60 fps, progressive, h264/yuv420p, BT.709 tagged, AAC 48 kHz stereo, exact frame
count, duration within 40 ms, integrated loudness −15..−13 LUFS, true peak
≤ −1.0 dBTP, no black gap.

An automated pass is necessary and not sufficient: these gates prove the footage
is unique, clean and correctly encoded. They cannot prove it shows the thing being
said. That is the evidence-sheet review in the semantic gates below.

## Required evidence package

Keep these beside the project or final render:

- Original voiceover and its fingerprint.
- Corrected transcript plus word-level timing data.
- Source manifest with local path/URL, authorization or licence note, and SHA-256 fingerprint.
- Separate visual cut map and formatting map.
- Evidence frames for every semantic shot requirement.
- Render configuration and cache hash.
- Final MP4 plus probe, loudness, frame-scan, platform-overlay, and human-review results.

## Gate 1 — Voiceover and transcript

**Pass only if:**

- The supplied audio decodes completely, has no accidental truncation, and its measured duration is used as the master timeline.
- Final speech content, order, speed, and pitch match the original unless the user explicitly authorized processing.
- A human listening pass corrects ASR errors, especially proper names, weapons, forms, Hindi/Hinglish words, and negation.
- Word timings follow audible speech. Critical names/actions and caption-page boundaries are manually spot-checked.
- No caption remains after its spoken phrase or appears before speech in a way that changes meaning.

**Fail for:** missing words, rewritten meaning, fake silence, clipped start/end, unreviewed ASR names, or timing drift that accumulates across the Short.

## Gate 2 — Sources, rights, and independence

**Pass only if:**

- Every clip, image, music cue, and sound effect has a manifest entry and a credible authorization/licence basis.
- User-provided, official, licensed, captured-by-user, or public-domain sources are preferred.
- Watermark removal is not used to conceal unauthorized reuse. Cropping and rights are evaluated separately.
- No scene map, timestamps, code, cached segment, or rendered footage was copied from Claude/Fable/a competing edit unless the user explicitly requested that reuse.

**Fail for:** unknown provenance, an unresolved copyright risk represented as safe, disguised ownership marks, or dependency on another agent’s creative selection.

## Gate 3 — Semantic visual match

Review the visual map against the audio, then repeat the review using the final rendered frames.

**Pass only if:**

- The visual cut map covers the complete voiceover without gaps or unintended overlaps.
- Every spoken beat records the required entity, form, weapon, physical action, opponent/outcome when relevant, source in/out, focus, zoom, evidence frame, and semantic confidence.
- The correct named character is visible while named; the correct weapon is visible while described; the stated attack, transformation, defence, defeat, or arrival visibly occurs while spoken.
- Each critical event includes enough anticipation/contact/reaction to be understood on a phone.
- Semantic confidence is at least `0.80` for every delivered shot; ambiguous or disputed shots are replaced or explicitly resolved before render.
- A second independent semantic pass compares the final render to transcript claims without seeing the editor’s rationale first.

**Fail for:** a similar-looking substitute, correct character with the wrong weapon/form, reaction shown instead of stated action, late/early proof, evidence from a different frame than the delivered crop, or any unresolved confidence below `0.80`.

## Gate 4 — Pixel layout and crop

Inspect frames at the opening, every cut boundary, every formatting change, the payoff, and the last frame.

**Pass only if:**

- Canvas is exactly `1080x1920`; foreground gameplay is exactly `x=0, y=656, w=1080, h=608`.
- No pixel of caption, header, context tag, logo, progress bar, particle, border, or flash overlays the gameplay rectangle.
- Header content remains within `left=82, top=294, width=770, height=92` without wrap, crop, or overlap.
- Caption container, plate, and progress rail match `locked-format.md`; nothing clips the canvas edge.
- Foreground is uniformly scaled, fills the rectangle, has no bars, and retains the required subject/action.
- Background fills the canvas, remains visibly related to the current shot, and is dark/blurred enough for UI readability without banding or crushed detail.
- Zoom is the minimum needed, normally `1.00–1.15`, and its purpose and focus are recorded per shot.

**Fail for:** format drift on any shot, hidden action due to crop, stretched footage, exposed edge/watermark, accidental overlay in the screen, or a caption/header collision.

## Gate 5 — Captions

Check at native resolution and on a phone-sized preview, both with sound and muted.

**Pass only if:**

- Text exactly represents the audible words and uses consistent spelling/transliteration.
- Pages break on meaning/breath, normally contain no more than `5–7 words`, and remain readable at conversational speed.
- Word highlighting tracks the spoken word; critical cue words should be perceptually aligned within roughly `±80 ms` and never highlight the wrong word.
- Caption plate stays below gameplay, maximum width is `930 px`, and type follows the `58/51/46 px` fallback sizes without squeeze or overflow.
- Active word is legible as black on gold/yellow; inactive words retain sufficient contrast; emphasis is restrained to one power word.
- No orphaned punctuation, one-word flash caused by a timing error, duplicated/missing token, or context tag wrapping.

**Fail for:** unreadable speed, wrong language, mistranscribed name, highlight lag visible at normal playback, more text added than spoken, or any caption over the gameplay screen.

## Gate 6 — Audio

Measure the encoded deliverable, not only the mix input.

**Pass only if:**

- Voice is clear on phone speakers and headphones, with no clipping, clicks, abrupt edit, phase cancellation, or noise introduced by processing.
- Integrated programme loudness targets approximately `-14 LUFS`; accepted delivery band is `-15 to -13 LUFS` unless the destination specifies otherwise.
- True peak is `<= -1.0 dBTP`.
- Music and authorized effects never mask a word. Check the loudest bass/impact cue specifically on small speakers.
- Bass hits occur only on a visibly verified clash/reveal/transformation/impact and are sample-accurately close enough to feel attached to it.
- Final audio is AAC, normally stereo at `48 kHz`, and spans the intended video duration without a clipped tail.

**Fail for:** arbitrary SFX, an unlicensed cue, pumping/ducking that damages speech, loudness outside band, true-peak violation, distorted bass, missing channel, or audible sync error.

## Gate 7 — Video encoding, timing, and color

Use `ffprobe`/equivalent plus a decoded-frame scan.

**Pass only if:**

- Exactly `1080x1920`, square pixels (`SAR 1:1`), constant `60 fps`, progressive scan.
- H.264 with broadly compatible `yuv420p` output and AAC audio; both streams decode from first timestamp through the intended end.
- Frame count agrees with the Remotion duration within one frame; audio/video start timestamps and final duration do not create visible drift or an unintended freeze.
- No unexplained black frame, frozen section, duplicate-frame burst, corrupt frame, missing media, offline placeholder, or flash at cut boundaries.
- Output is tagged and viewed as BT.709: color primaries `bt709`, transfer `bt709`, matrix/colorspace `bt709`, with a consistent broadcast/web range choice through the pipeline.
- Representative dark, skin/character, fire/lightning, saturated, and blurred-background frames show no washed blacks, illegal conversion, severe banding, gamut clipping, or unexpected gamma shift.

**Fail for:** variable/incorrect frame rate, wrong orientation, non-square pixels, missing color tags, RGB/full-vs-limited mismatch that visibly changes the grade, decoding errors, or duration mismatch.

## Gate 8 — Platform-overlay verification

Platform controls change. Verify against current platform behavior at delivery time; do not rely on a guessed permanent safe-zone rectangle.

**Pass only if:**

- First, representative middle, payoff, CTA, and final frames are checked with current YouTube Shorts and Instagram Reels UI/editing guides; include TikTok when targeted.
- Header, caption text, context tag, progress rail, named subject, weapon, and payoff remain unobscured and legible under current controls.
- Any needed correction is a documented, smallest template-level adjustment and is rechecked across all sampled frames.

**Fail for:** relying solely on an old overlay PNG or ad-safe-zone diagram, controls covering critical text/action, or inconsistent per-shot nudges.

## Gate 9 — Human end-to-end watch

Perform three uninterrupted watches of the final encoded MP4:

1. Sound on, full attention: verify story, exact proof, pacing, and emotional payoff.
2. Muted, phone-sized: verify captions and visual comprehension.
3. Phone speaker/headphones: verify speech dominance, bass behavior, and audio/video sync.

**Pass only if:** the first frame identifies the subject, no moment feels semantically wrong, the payoff lands before any CTA, the final frame is intentional, and there is no editor-visible defect.

## Delivery decision

The Short is `PASS` only when Gates 1–9 all pass and the QC report contains no unresolved blocking item. If any gate fails:

1. Stop delivery.
2. Record the exact timestamp, observed failure, evidence, and owning pipeline stage.
3. Fix the source map, formatting, mix, or render—not merely the QC report.
4. Re-run the failed gate plus every downstream gate affected by the change.

Upload remains the user’s decision. Deliver the QC-passed MP4 and evidence package; never auto-publish.
