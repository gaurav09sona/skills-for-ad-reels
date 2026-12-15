# Subtitle Troubleshooting

Symptom → cause → fix. Diagnose before adjusting: the same visible problem has
different causes, and guessing produces a second wrong position.

## "It looked fine in the editor, then it was cut off on the platform"

**Cause:** the editor preview does not draw the platform's UI. The caption was inside the
*frame* but under the *interface*.

**Fix:** place inside the safe box, not the frame, and verify with the overlay:

```bash
python3 skills/platform-safe-zones/scripts/safezone.py \
  overlay --platform tiktok-ad --input out.mp4 --at 5 --output check.png
```

Then open `check.png` and look. Anything readable under the red is covered on a phone.

## "Most cues are fine, a few are cut off at the bottom"

**Cause:** top-anchored text. The short cues fit; the ones that wrap to two lines grow
downward past the band.

**Fix:** bottom-anchor. Fix the baseline of the *last* line and let the block grow upward.
Then size the band for the **maximum** line count, not the typical one.

Diagnostic: `subtitle_check.py` prints the worst-case block — if the worst case is taller
than your band, this is your bug.

## "The end of long lines is behind the like/share buttons"

**Cause:** the band is wider than the rail-safe width. On TikTok the icon rail occupies
x 840–1080 from y≈804 down.

**Fix:** cap the band at x=840 (ads) or x=900 (organic) and centre on x=540. Do not widen
the band to fit a long line — break it into two lines or two cues.

## "Captions jump up and down between cues"

**Cause:** the position is derived per cue from that cue's own height, so one-line and
two-line cues get different baselines.

**Fix:** one fixed anchor for the whole video. Reserve the band for the entire runtime and
keep other elements out of it, including on shots with no caption.

## "Thai/Arabic/Hindi tone marks and vowels are in the wrong place"

**Cause:** `drawtext` or libass. Neither runs a real shaping engine, so combining marks
land beside the base character instead of above or below it.

**Fix:** render each cue as a transparent PNG through a browser (correct shaping, real
webfonts, plates) and `overlay` it. Never `drawtext` for subtitles.

## "Words are split in the middle of a word"

**Cause:** width-based wrapping on a script with no word spaces (Thai, Lao, Khmer, Chinese,
Japanese).

**Fix:** break at phrase boundaries. Use `pythainlp.word_tokenize` for Thai or ICU line
breaking more generally; failing that, break where the speaker paused — `silencedetect`
already told you where that is.

## "The text is unreadable over bright footage"

**Cause:** shadow or outline only.

**Fix:** a solid plate per line, `rgba(0,0,0,0.75)`, radius 16, padding 10px 24px. White
text on a white shirt survives no shadow.

## "Nobody can keep up with the captions"

**Cause:** characters per second over the limit — 20 cps for Latin, ~12 for Thai and CJK.

**Fix:** shorten the wording or hold the cue longer. `subtitle_check.py` flags this;
it is the check people skip most.

## "Captions drift out of sync later in the video"

**Cause:** cue times carried over from a different cut, or a frame-rate mismatch when the
transcript came from a source at a different fps.

**Fix:** re-time to the current timeline. Never carry a full-length cue sheet onto a
shorter cut — offsets compound after the first trim.

## "A product name is spelled wrong in the burned-in captions"

**Cause:** an ASR transcript was burned in without a human reading it.

**Fix:** there is no fix but a re-render. Prevent it: write the cue sheet to `.srt`, mark
unclear spans `[unclear]`, and have a human check it against the audio before burning.

## "The ffmpeg overlay job gets killed"

**Cause:** a still image input without `-loop 1 -framerate <fps>`. `overlay` buffers the
entire video waiting for frames that never arrive.

**Fix:** `-loop 1 -framerate 30` on every PNG input. Also prefer the concat **demuxer**
over the concat filter for long inputs.

## "Subtitles are there but nobody sees them"

**Cause:** they were delivered as a soft `.srt` sidecar to a platform where viewers never
enable captions.

**Fix:** burn in for TikTok, Reels, and Shorts. Ship a soft `.srt` alongside for YouTube
long-form, where it is searchable and translatable.
