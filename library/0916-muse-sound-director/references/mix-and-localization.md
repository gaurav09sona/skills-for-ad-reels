# Audio timing, localization, and delivery

## Timing contract

Treat all project-frame ranges as half-open: `[start_frame, start_frame + duration_frames)`.
Use rational frame rate `num / den` and the project's audio sample rate `R`.
Compute each absolute boundary independently:

```text
start_sample = round(start_frame × den × R / num)
end_sample   = round((start_frame + duration_frames) × den × R / num)
sample_count = end_sample - start_sample
```

Use one documented nearest-integer tie rule consistently. Avoid repeated rounding of clip durations, which can accumulate drift.
Keep original source samples and a separate edit map; do not rewrite original voice files after every cut.
Resolve an audio cue's absolute frame from its shot's current start plus its shot-relative offset.
Allow audio to bridge picture cuts when intentional; do not force voice crossfades whenever pictures overlap.

At 24 fps and 48,000 Hz, frame 36 begins at sample 72,000. A cue lasting 48 frames ends at sample 168,000.
Treat this as a timing example, not a requirement to change another project's settings.

## Dialogue revision dependencies

| Change | Recheck |
|---|---|
| Spoken words or language | Meaning, timing, captions, lip sync |
| Voice model or settings | Identity, pronunciation, performance, duration |
| Shot start | Cue placement and subtitle times |
| Shot duration | Line fit, sound tails, transitions |
| Mix processing | Intelligibility, peaks, loudness, stem reconstruction |
| Export codec | Decoded duration, start offset, true peak, audible artifacts |

Keep `script_revision`, `picture_revision`, and `voice_take_id` in each dialogue sidecar.
Reserve native-script subtitle text for display; keep pronunciation substitutions in the speech payload only.
Record nonverbal vocalizations separately from words so translations do not accidentally speak them.

## Voice audition recipe

Use a short sample containing a neutral sentence, an emotional sentence, a proper name, and a natural pause.
Listen before batching. Record identity, performance, pronunciation, and technical defects separately.
Change one cause at a time: text normalization, pronunciation, performance instruction, or selected voice.
Keep a known-good reference take for later episodes and scenes.

## Delivery profile

Fill the template with the actual destination, specification URL or creative rationale, and verification date.
Set numeric integrated-loudness target/tolerance and true-peak ceiling before calling a mix compliant.
Use null for unknown targets; do not substitute an assumed broadcast or social-media standard.
State whether measurement covers the full program, a dialogue segment, a stem, or an encoded export.
Measure silence and intentionally quiet passages without “fixing” them automatically.
Export stems from the same origin with the same length, even where a stem contains intentional silence.

## Tool adapter

Discover the installed audio tools and check their version-specific help before constructing commands.
For FFmpeg, check `ffmpeg -h filter=loudnorm` and `ffmpeg -h filter=ebur128` if present.
The `loudnorm` filter accepts loudness, range, and true-peak targets and can use measured first-pass statistics for a second pass. Preserve its report, explicitly set the required output sample rate, and measure the result after encoding. Linear mode has conditions and may fall back to dynamic mode; inspect the report rather than assume linear gain was used.

Source: [FFmpeg loudnorm documentation](https://ffmpeg.org/ffmpeg-filters.html#loudnorm), consulted 9 December 2026. Follow the installed version when it differs.

Use actual documented speech or music tools through their supported interfaces. Store provider settings in sidecars, not in the shared schema as invented universal fields.

## Repair order

Repair story or wording errors first, then timing and identity, then intelligibility and artifacts, then polish.
Keep the last valid mix until the replacement has been rendered and checked.
Regenerate a defective line or cue instead of replacing a whole approved sequence when dependencies permit.
