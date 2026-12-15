# Voice, alignment, and sound design

## Voiceover-first timing

Narration is the master clock. Generate and measure it before animation; conform the picture to the
read, never squeeze the read into guessed scene lengths.

Pipeline:

1. Approve the script (gate 3).
2. Generate one complete take, or one clip per scene.
3. Measure actual durations and word boundaries.
4. Write `script/timings.json` and set `state.locks.vo_total_s`.
5. Conform scene boundaries to the read; update the shot plan start/end values.
6. Animate against the locked timings (gate 4).
7. If the script changes, reopen gate 4 and regenerate the affected audio.

Pace target: about 2.5 words per second. Aim for 85–94% fill per scene — enough breath, no dead air.
If a scene clip overruns, extend the scene and move the following beats; do not speed up the voice
unless the user explicitly asks.

## Narration

Delivery: clear, curious, intelligent, conversational, expressive without theatrics, paced for
explanation. Use an original or licensed voice. Never clone or imitate a specific channel's narrator.

- 60 s: 150–180 words. 100 s: 260–310. At 2.5 w/s this is the realistic range.
- Generate one raw take and one edited take per script version.
- Trim silences longer than 350 ms at head and tail; keep natural pauses inside sentences.
- Do not cut breaths that carry emotion; remove clicks and plosives.
- Normalize the take to −18 LUFS before mixing, then mix to −14 LUFS integrated.

## Word alignment

```python
from faster_whisper import WhisperModel

model = WhisperModel("small.en", device="cpu", compute_type="int8")
segments, _ = model.transcribe("audio/vo-raw.wav", word_timestamps=True)
words = [
    {"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
    for seg in segments for w in seg.words
]
```

Write `script/timings.json`:

```json
{
  "total_s": 58.4,
  "words": [{ "w": "grows", "s": 21.2, "e": 21.5 }],
  "scenes": [{ "id": 4, "start": 18.4, "end": 25.2, "vo_start": 18.6, "vo_end": 25.0 }]
}
```

Checks before animating:

- Word count matches the script; investigate insertions and drops.
- No word gap exceeds 0.6 s unless intentional.
- First word starts within 0.3 s of the intended beat.
- Total speech ends at least 1.5 s before `END`.
- If alignment is wrong, re-run with a larger model or fix the transcript; never animate against
  known-bad timings.

Bake the words into `EV` and the shot plan's `sync_words`. Scene changes snap to the nearest word
boundary, not to round numbers.

## Per-scene clips

When generating one clip per scene (useful for resumability and parallel work):

- Name `audio/vo/beat-01.wav` … `beat-NN.wav`; record each duration.
- Set each scene duration to `clip_duration + breathing room` (0.5–1.5 s), never less than the clip.
- Concatenate with matching gaps for the final track; keep the per-clip files for re-edits.
- If a clip is 105% of its scene, extend the scene; if 70%, trim the scene or add a visual hold.
- One voice, one microphone chain, one room tone for the whole film.

## Music

- Mood from `config.music.mood`; default curious-adventurous, slightly cinematic.
- Licensed or royalty-free only. Record the license in the manifest.
- Structure: soft intro under the hook, lift at setup, pulse during explanation, open at the twist,
  resolve on the conclusion.
- Duck under speech: −10 to −14 dB relative to the bed, 150 ms attack, 300 ms release.
- No lyrics under narration.
- Match the arc, not just the mood: a mid-track drop landing on a quiet beat is a defect.

## SFX

Build the cue sheet from the shot plan. One sound per meaningful action, never per frame.

| Moment | Sound |
| --- | --- |
| object appears | soft pop |
| scene transition | whoosh, directional to match motion |
| discovery / reveal | sparkle or shimmer |
| machine activates | mechanical thunk + hum loop |
| landing | soft impact, weight-matched |
| environment | low ambient bed per location |
| twist | short musical accent |

Keep SFX 6–12 dB below narration. Pan subtle, keep dialogue centered. Fade every stem in/out by at
least 20 ms.

## Mix and delivery

- Sample rate 48 kHz, stereo.
- Narration −16 to −14 LUFS short-term; mix integrated −14 LUFS; true peak ≤ −1 dBTP.
- Export stems: `vo.wav`, `music.wav`, `sfx.wav`, `mix.wav`.
- Verify sync at three points: first word, a mid-film reveal, final word.
- If captions are `burn-in`, build the ASS file from word timings now; max two lines, bottom safe
  area, no covering faces.

## QC

Listen once on speakers and once on headphones. Check intelligibility of every fact-bearing sentence,
that no SFX masks a number or name, and that the ending does not cut off. Fix before render.
