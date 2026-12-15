# Where the style targets come from

The targets in `SKILL.md` were measured on two popular storytelling shorts in Portuguese (2-3 min each) and compared with a
first attempt made in a 3D cartoon pipeline. Measured with ffmpeg (cuts, motion, loudness), faster-whisper (word timings)
and frames every 2 s. The references themselves are not part of this repository.

| Measure | References | First attempt (what we fixed) |
|---|---|---|
| Length | 156-175 s | 69-70 s |
| Shots per minute | 19.6-23.3 | 19.9-23.1 (already fine) |
| Typical shot | 2.0-2.1 s | 2.3-2.4 s |
| Words per second | 3.4-3.6 | 3.05-3.2 |
| Typical pause between sentences | **0.30 s** | **0.70 s** (TTS default) |
| Words between breaths (median) | **27-36** | **7.5-8** |
| Music + effects under the voice | 12-14.5 dB | 10 dB |
| Highs (1-8 kHz) in the bed between words | 19-23 % | 7 % (muddy) |

What the numbers did not show and the frames did:
- **Characters**: flat 2D, big heads, very large eyes with white, iris, pupil and highlight, thick brows, varied silhouettes,
  hands with fingers or mittens, outfits with one strong accessory.
- **Images follow words**: every sentence gets its literal picture (a thought bubble for a thought, an extreme close-up of
  an eye for "I will tell you why", a drawer seen from above for "in the sock drawer"), split panels for lists.
- **Acting**: mouths change shape on every syllable of the speaker; constant blinks and small bobs; poses snap on words.
- **Mood by colour**: night blue, washed warm flashbacks, golden glow at the climax, dark vignette in sad moments.
- **Captions**: word-by-word, current word highlighted.

Measure your own references (only videos you are allowed to study) with `scripts/estudar_referencia.py`.
