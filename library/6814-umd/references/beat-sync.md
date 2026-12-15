# Beat sync, bars and phrases

Use when: the piece is audio-led (step 4) or edits to music.

## What to trust
Beat trackers give **candidates**. Verify before anything is built on them.
- Loud off-beat onsets get mistaken for beats; soft onsets are missed; tempo can wander on syncopated or soft material [P].
- A tracker can score well and still drift in phase in ways an editor hears [P].
- `tools/cue_map.py` therefore fits an even grid to the attacks and prefers it when the fit is clear (`tempo.method` is `grid`). On four test tracks of known tempo it was exact, where the tracker alone was up to 3 BPM off; on a track with sweeping sounds it was 0.3 percent off. `method: tracker` means no steady pulse: trust nothing without listening.
- Half and double speed fit the same attacks. Check `tempo.candidates` if the beat feels wrong.
- An amplitude envelope is not a beat detector. Never claim sync from guessed BPM.

## Cue map
`tools/cue_map.py` writes `cues.json` and an image. Always **open the image** (waveform and spectrogram with cue lines) and check the cues that carry weight.
```
{ "source": "track.wav", "duration": 10.0, "tempoBpm": 120.0, "tempoNote": "...",
  "cues": [ { "t": 1.02, "role": "beat|downbeat|onset|section", "confidence": 0.7, "source": "tool|human-verified" } ] }
```
- `downbeat` cues are assumed (every Nth beat from the first detected beat) and capped at confidence 0.3 because librosa has no downbeat tracker.
- After listening or visual confirmation, set `source` to `human-verified` for the cues you rely on.
- Keep trim and offset (seconds) and any playback-rate change next to the map.

## Frames, not seconds
Convert once with `round(seconds * fps)` using the piece's single fps. Account for audio offset and for nested sequence-local frames. For a truly constant tempo, `beatTime = firstBeatSeconds + beatIndex * 60 / BPM`, verified against the audio. **Never accumulate rounded beat intervals**; that drifts.

## Beats, bars, phrases, sections
- A **beat** is a pulse; a **bar** groups beats (often 4); a **phrase** groups bars (often 4 or 8); a **section** is a stretch with a different energy (intro, verse, build, drop).
- Land **big** moves (a camera move, a logo, a scene change) on phrase and section boundaries. Land **small** moves (a word, a detail) on beats and offbeats. Hold across the last phrase for the hero.
- **Do not cut on every beat.** It becomes metronomic and predictable. Vary shot length; a cut slightly off the beat can create tension. Speed up cutting as the music builds, hold at the payoff. [B]
- **Measured** [13 films]: product films and reels put at most 45 percent of hard cuts within 2 frames of a beat (random cuts would score 10 to 30). They meet the sound three ways: locked to the beat for one run (a word per beat in a closing list, a panel per beat), cut on sound hits rather than the grid, or led by voice and motion. A music-led edit (an AMV, a music video) is the exception: there the cut is the beat, landed on the accents, not on a flat grid. `cue-check.mjs` flags a film locked to the beat.
- Plan a tempo map for tempo changes, pickups and syncopation; do not force a constant BPM.

## Rules for the score
- Every cue used has a role in the storyboard (riser end, impact, scene change).
- Report the ratio of cues used to cues available; near 100 percent usually means cutting on every beat.
- Say what was verified by ear and what was not.
- After rendering, map the **final mix** and run `node tools/cue-check.mjs <film> --cues cues.json` (`--half` for half beats). It gives each hard cut's distance from a beat in frames, and what random cuts would score.
