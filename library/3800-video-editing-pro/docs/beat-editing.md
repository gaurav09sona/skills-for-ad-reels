# Beat-locked editing and song lyrics

Music-driven edits (montages, trailers, lyric videos) are cut and animated from a **beat map** of the song, and their
bottom captions are the **song lyrics**, word-timed. Never invent narration captions for a music edit.

## 1. Beat map

```bash
python scripts/vep.py beatmap analyze music.mp3 -o music.beatmap.json [--start 12 --length 60]
python scripts/vep.py beatmap show music.beatmap.json
```

The map (JSON, times in the music file) holds:

| key | content |
|---|---|
| `bpm`, `beatSeconds`, `beats` | tempo + grid. The autocorrelation tempo is checked against the kick/snare hits (every BPM 70-180, 0.25 steps, least-squares refined); `tempoCandidates`, `tempoConfidence` (< 1.1: check by ear: half/double time) |
| `downbeats` | bar grid anchored on the first drop (not on the first onset) |
| `kicks`, `snares`, `hats`, `onsets` | `[time, strength 0..1]` per band (low < 130 Hz, 1.2-5 kHz, > 7 kHz, full) |
| `energy` | per beat 0..1 (full band + low band, bar-smoothed) |
| `sections` | `low` / `mid` / `high` runs (>= 2 bars) with start/end |
| `drops`, `breaks` | energy jumps into / out of loud sections (drop = first beat of the loud section) |

Songs that change tempo (medleys, two tracks back to back): analyse each part with `--start/--length`.

## 2. Effects on the accents

```jsonc
{ "type": "effects", "items": [ { "auto": "music.beatmap.json", "preset": "pvp", "from": 2.9, "to": 30,
                                  "intensity": 1.0, "curve": [[0, 0.6], [20, 1.2]], "sfx": true, "sfxDb": 0 } ] }
```

The music event that plays the analysed file gives the time offset (or set `"offset"` = timeline time of file
t=0). Presets (`vep.py beatmap presets`; default from the job `style`):

| preset | what lands where |
|---|---|
| `subtle` | drops (soft flash + punch), small downbeat pushes |
| `montage` | drop package (flash, punch, shake, RGB), punches on downbeats, RGB split on snares in loud parts, riser + impact SFX |
| `pvp` | + every kick in loud parts shakes the frame, snares alternate RGB/glitch, a one-bar colour accent on every drop/section start (the colour changes, the base grade returns), edge blur in loud sections, boom SFX |
| `trailer` | slow 4-beat pushes in loud parts, flash + boom on drops |
| `kinetic` | gentle beat pulses (zoom + exposure), no shake |

Rules built in: section level scales every effect (quiet parts stay calm), at most one accent effect per beat plus
the drop package, and bars with nothing else get a slow 1.00 -> 1.03 drift so the picture is never static.
`vep.py beatmap fx map.json --preset pvp --offset -11.15 -o fx.json` prints the items for hand editing.

## 3. Cuts and montages

```bash
python scripts/vep.py beatmap cuts map.json --from 3 --to 16.5 --offset -11.15 --preset montage
python scripts/vep.py beatmap montage map.json clips.json -o track.json --from 3 --to 30 --offset -11.15
```

Shot length follows the section (beats per shot: low 4, mid 2, high 1, first bar after a drop 1/2 for `montage`),
never shorter than 2.0 / 1.2 / 0.75 / 0.38 s (fast tempos double the beats). `montage` fills the slots from
`clips.json` (`[{file, in, out, hit, combo, focus, hud}]`): a `combo` clip is a long take that runs to its out point
(you never cut inside a combo), a clip with `hit` is offset so the hit lands on the strongest accent of its slot.

Gameplay stays at **1x** (or slow motion on hits from high-fps captures). Speeding gameplay up to hit the beat reads
as fast-forward; pick clips whose own rhythm fits the music, cut between combos on beats, and use `sync`
(`{src, at}`) to put a kill frame exactly on a beat.

## 4. Song lyrics as captions

```bash
python scripts/vep.py lyrics transcribe song.mp3 -o song.words.json --lyrics lyrics.txt [--model medium]
python scripts/vep.py lyrics show song.words.json            # "?" marks interpolated / low-confidence words
python scripts/vep.py lyrics retime song.words.json -o fixed.json --shift -0.08 --anchor "now#2=41.30"
python scripts/vep.py lyrics retime song.words.json -o fixed.json --snap song.beatmap.json   # starts on the 1/2-beat grid
```

1. **Vocal stem**: `demucs` (htdemucs two-stem) when installed in the skill venv (best; ~2 GB with torch, optional);
   otherwise an ffmpeg vocal-focus chain (mid channel, 250-5000 Hz band-pass, denoise, compression) that works for
   lead vocals over trap/pop and poorly on dense rock. `--vocals none` uses the mix.
2. **Transcription**: faster-whisper with word timestamps in music mode: no VAD (Silero VAD classifies singing over a
   beat as non-speech and returns nothing), no-speech threshold 0.9, temperature fallback. Force `--language`
   (auto-detection fails on songs). No generic `--prompt` ("song lyrics" gets transcribed as text); only names/slang. `medium` is markedly
   better on singing than `small` (needs ~2.5 GB RAM).
3. **Alignment** (`--lyrics`, or `lyrics align`): the official lyric text gives spelling and line breaks, Whisper gives
   the times (difflib matching); missed words are interpolated between neighbours.
4. **Correct**: `retime --shift` for a constant lag, `--anchor WORD[#n]=SECONDS` pins words and stretches the rest
   between pins; `--snap map.json` quantises starts to the 1/2-beat grid (within 0.12 s); `captions fix`
   replaces/drops words. Timing on a mix without an isolated vocal is +-0.3 s: check by ear.

In the job (times in the song file -> `offset` = music event start - music event offset):

```jsonc
{ "type": "captions", "words": "song.words.json", "preset": "lyrics-bottom", "offset": -11.15, "start": 3, "end": 30 }
```

Lyric presets: `lyrics-bottom` (one sung line at the bottom, the sung word lights up), `lyrics-pop` (1-2 words per
hit, condensed caps, glow), `lyrics-karaoke` (colour sweep). For edits without vocals, no captions - or story text on
the beat: `vep.py beatmap words map.json "ONE VS FOUR | NO MERCY" -o story.words.json --from 1.7`. Hand-timed lines
can also be given inline: `"lines": [{"text": "...", "start": 3.0, "end": 4.7}]`.

## 5. Hits, combos and the combo-centric montage

```bash
python scripts/vep.py hits clip.mp4 -o clip.hits.json        # audio onsets of the game sound + centre-frame spikes
python scripts/vep.py beatmap montage song.beatmap.json clips.json -o track.json --from 3 --to 40 --offset -10.72
```
`hits.py` combines the capture's own hit sounds (most reliable) with video cues in the centre box (red damage tint,
flashes, sudden motion; `--red 0` when the targets are red anyway, `--box` to move the watched area). Hits closer
than `--gap` (1 s) form combos; the kill is the last hit. In `clips.json`, `{"file": "clip.mp4", "hitsFile":
"clip.hits.json"}` expands to one long take per combo. The montage then keeps every combo at 1x as one take, lands its
kill on the strongest accent near it (drop > downbeat kick > kick), fills the gaps between fights with cuts on the
grid, offsets clips with `hits` so they land on kicks/snares, and adds impact `punches` on the hits inside each shot.

Drops: the first beat that sits on the loud plateau after a quieter beat (risers climb for a beat or two before
it); a loud section that starts within 4 beats of a drop starts on it - one answer for "the drop".

Effects from the map: `{"auto": map, "preset": "pvp", "colorAccents": false, "skip": [[0, 5.9], [44, 49]]}` -
colour accents are opt-in (never yellow/green), `skip` keeps ranges free (intro, kill grade, end card).

Lyrics: `--model medium,large-v3` runs both and averages the word times where they agree (words that disagree by
more than 0.15 s are marked `check`), stock hallucinations ("Thanks for watching", "Song lyrics") and very unsure
isolated words are dropped, and `lyrics.py check song.words.json song.mp3 -o check.wav` writes the song with a click
on every word start to verify by ear.
