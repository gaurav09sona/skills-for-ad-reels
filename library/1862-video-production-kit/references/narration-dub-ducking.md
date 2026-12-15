# Narration dub over archival footage (replace a foreign VO, keep the music/SFX)

You have an archival clip whose audio is a **single mixed track** — a foreign
narration (English newsreel, say) *plus* music *plus* battle/ambient SFX — and you
want to swap the narration for your own, **without losing the music and SFX**. The
naïve move (mute the clip, lay your narration on silence) throws away the SFX; full
ML source separation (Demucs/Spleeter) is heavy and leaves artifacts on old
spoken-over-music tracks. This recipe avoids both.

Read alongside [narration-timing.md](narration-timing.md) (the anchor/offset
arithmetic this reuses), [subtitles.md](subtitles.md) (the *other* option — keep
the original VO and translate in a subtitle), and
[audio_attach.sh](../scripts/audio_attach.sh) / [trim_window.sh](../scripts/trim_window.sh).

## The key idea — envelope-duck keyed to the *original* VO

Don't remove the foreign voice. **Duck the whole original track down where the
foreign VO is talking** (your narration rides on top and dominates), and **keep it
at full volume where the VO is absent** — the action/combat gaps, title stings,
music breaks. Two things make this work and sound clean:

- **Under narration the music bed is usually thin.** On a newsreel the loud,
  continuous audio (engines, gunfire, dramatic score) lives in the *no-VO* action
  passages; under the voice there's often just a sparse bed. So ducking mostly
  buries the *foreign voice* (what you want gone) and costs you little music.
- **The rich audio you want to keep is exactly where you have no new narration
  anyway** — so it plays at full, uninterrupted.

The ducked foreign voice becomes a faint archival murmur under your narration —
usually a feature, not a bug.

## Diagnose first (decide if it's even worth it)

Extract the clip's audio and look before you build:

```sh
ffmpeg -i clip.mp4 -vn seg.wav
ffmpeg -i seg.wav -lavfi showspectrumpic=s=1500x500:legend=1 spectrogram.png   # content map
ffmpeg -ss GAP0 -t GAPLEN -i seg.wav -af volumedetect -f null -                 # action-gap level
ffmpeg -ss VO0  -t VOLEN  -i seg.wav -af volumedetect -f null -                 # under-VO level
```

On the spectrogram, speech shows **dark vertical gaps between words**; a rich
continuous bed fills them. If the under-VO region is gappy/thin and the action
gaps are loud and full → ducking wins. If the *whole* track is thin, skip this
recipe: just mute and narrate. If the original VO is worth preserving, use the
subtitle route instead ([subtitles.md](subtitles.md)).

## Pipeline

**1. Anchors from both voices.** Whisper-transcribe the *foreign* VO (gives the
target time-anchors, including any silent action gap) and your *narration take*
(gives its phrase timings). See [narration-timing.md](narration-timing.md) §3.

**2. Normalize your narration.** Recorded takes are often quiet-on-average with
near-0 peaks, so flat gain clips. Loudness-normalize instead:

```sh
ffmpeg -i narration.mp3 -af "loudnorm=I=-16:TP=-1.5:LRA=11,\
aformat=sample_rates=48000:channel_layouts=stereo" narr_norm.wav
```

**3. Align the narration to the foreign anchors.** Cut the take into blocks at
phrase boundaries, delay each to its anchor start, keep the action gap silent, pad
to the clip's full duration. Coarse block-level placement with a few strategic
pauses beats fussy per-phrase alignment — and watch that a block's length doesn't
overrun the next anchor (overlap). A translated narration is usually *more compact*
than the original; insert the slack as pauses where the original had lines you
dropped.

```sh
# example: 4 blocks, a mid pause, and a silent action gap (GAP0..GAP1)
ffmpeg -i narr_norm.wav -filter_complex "
[0:a]asplit=4[b1][b2][b3][b4];
[b1]atrim=0:T1,asetpts=PTS-STARTPTS,adelay=A1|A1[s1];
[b2]atrim=T1:T2,asetpts=PTS-STARTPTS,adelay=A2|A2[s2];
[b3]atrim=T2:T3,asetpts=PTS-STARTPTS,adelay=A3|A3[s3];
[b4]atrim=T3:T4,asetpts=PTS-STARTPTS,adelay=A4|A4[s4];
[s1][s2][s3][s4]amix=inputs=4:normalize=0:duration=longest,apad=whole_dur=DUR[narr]
" -map "[narr]" narr_aligned.wav
```

Verify with `silencedetect=noise=-40dB:d=0.8` — the speaking spans should land on
the anchors and the action gap should read as silence.

**4. Duck the original, full in the gap.** `volume` with a timeline expression —
full (`1`) inside the action gap (and any tail), ducked elsewhere:

```sh
# 0.079 = -22 dB. Tune by ear: -16 dB is often too shallow (foreign voice bleeds).
volume=eval=frame:volume='if(between(t,GAP0,GAP1),1,if(gte(t,TAIL),1,0.079))'
```

**5. Mix and attach** (per the archival-audio convention: `adelay`/`amix`, not
`acrossfade`):

```sh
ffmpeg -i clip.mp4 -i narr_aligned.wav -filter_complex "
[0:a]volume=eval=frame:volume='if(between(t,GAP0,GAP1),1,if(gte(t,TAIL),1,0.079))'[duck];
[duck][1:a]amix=inputs=2:normalize=0:duration=first[aout]" \
-map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k dub.mp4
```

`normalize=0` on both `amix` calls is essential — the default halves levels.

## Store it as a baked asset

The output is a self-contained clip: video + the dubbed mix. Reference the **dub
file** in `script.md`/`build_clip.sh` (it carries its own audio — don't
`audio_attach` the narration again), and keep the **raw cut** around as the re-bake
source if you later tweak the take or the duck depth. Both share the source's
provenance credit.

## Levels that worked (starting points)

- Narration: `loudnorm I=-16 LUFS`, `TP=-1.5`.
- Duck depth: **−22 dB** (start at −16, deepen if the foreign voice bleeds).
- Action gap stays at full (often the loudest passage, ~−8 dB) — a ~10–14 dB jump
  into the action reads as dramatic, not broken. Pull it down a few dB only if it
  startles.

Validated on FlyingTigers chapter02 clip03 Cue 2 (OkraJoe AVG newsreel, English VO
→ Chinese, 132 s with a ~22 s silent combat gap).
