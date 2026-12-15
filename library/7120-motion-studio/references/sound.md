# Sound

Picture and sound run on one clock. `bpm`, `beat_offset`, `cues`, `audio.chords` and `sfx` all live in timeline.json, and `python score.py build` renders `audio/score.wav` from them. Move a time in one place, rebuild, and both sides move together.

## Pick a mode

| `audio.mode` | Use when | What score.py does |
|---|---|---|
| `track` | The default for social pieces and long-form YouTube explainers (Which bed, below): an ElevenLabs track. Also a vidIQ track (the fallback) or one the user supplies. | Loads it, stretches it to `bpm` when `stretch_to_bpm` is true, shifts its first measured downbeat onto `beat_offset`, trims it to `dur`, then sweeps a low-pass and fades over the last 1.5 s. SFX layer on top. |
| `synth` | Church rooms (cinematic), loops that carry sound and the explainer scaffold's placeholder (ambient), and the last resort for social pieces (punchy, always flagged to the user) | Composes the score and SFX in code, seeded from the slug, so two builds are byte-identical. |
| `voice` | Voice-only pieces: the voice and the SFX, no music bed | Places `audio.voiceover` (voice.py writes it) and the SFX, then masters. Run `voice.py clone --spend` or `take` first (Voice, below). |
| `none` | Captions-only pieces, or overlays the editor will score | Exits cleanly and writes nothing. The words carry the whole message. |

### Which bed

Social pieces (Reels, Feed, Stories, Shorts, ads, product reels and social explainers) and long-form YouTube explainers take ElevenLabs music and effects: ask the user before spending credits. Voice-only pieces use `audio.mode` "voice", with no music. Church rooms keep the cinematic synth.

Social pieces pick their music in this order: ElevenLabs, then vidIQ when ElevenLabs is unavailable (no key, no credits, or the user says so), then synth `punchy` as a last resort. Whenever a social piece ships on synth punchy, say so at the top of the delivery message: the synthesized punchy score can sound silly next to a real track. The cinematic synth stays the choice for church rooms.

### Synth styles

| Style | What you hear | Use for | Default for |
|---|---|---|---|
| `punchy` | plucked bass on the beats (chord root), a soft thump on downbeats, quiet ticks on eighths, risers into the cues listed in `sfx`, a light pad | A last resort for social pieces (flagged to the user), a placeholder bed while drafting, YouTube stings | meta-ad, product-reel, youtube-kit (the scaffold's placeholder until a real track exists) |
| `cinematic` | legato strings, choir and glass pads following `audio.chords`, swells instead of hits, a 4.6 s hall, no percussion, the last chord ringing into the fade | sermon bumpers, scripture, anything played in a church room | sermon-bumper |
| `ambient` | pads, bells on the key's pentatonic and air, with a crossfaded tail when `loop` is true | a placeholder bed under a voice while drafting, loops that carry sound | explainer (the scaffold's placeholder until the chosen bed exists: playbooks/explainer.md, Sound) |
| `minimal` | a sub drone, beat ticks and one bell motif on downbeats | UI demos, data pieces, short stings that need a pulse and little else | none |

An empty `audio.chords` gets a default progression for the style and key, one chord per bar. Write your own when the picture has emotional turns.

### Social pieces: ElevenLabs music and effects

The synthesized punchy score can sound silly next to a real track, so social pieces and long-form YouTube explainers (Which bed, above) get ElevenLabs music and ElevenLabs sound effects. engine/elevenlabs.py is copied into every project's build/. The key comes from the `ELEVENLABS_API_KEY` environment variable, or from a file holding `ELEVENLABS_API_KEY=...` whose path is in `ELEVENLABS_CREDENTIALS` (README.md). Never print it.

| Need | Command (inside build/) |
|---|---|
| Confirm the key works and read the credit balance (spends none) | `python elevenlabs.py check` |
| A music track | `python elevenlabs.py music "<prompt>" --dur <dur + 2> [--out audio/track.mp3]` |
| One sound effect | `python elevenlabs.py sfx "<prompt>" --dur 0.6 --out audio/sfx/tap.mp3 [--influence 0.5]` |

- **Ask before spending.** Every music and sfx call spends credits. Get the user's yes in the intake sound question, and say what the yes covers: one track of N seconds plus K effects. One file per distinct sound keeps K small, because a repeated tap reuses the same file.
- **Music prompt.** Genre + mood + instrumentation + tempo, plus the word "instrumental". Match the grid tempo (120 BPM for ads). Describe what you want rather than what to leave out, and keep it to a few lines. Ask for the exact length the piece needs: `--dur` is the film's `dur` plus 2 s, which covers the downbeat shift (score.py trims to `dur` and warns when the track runs short). A starting point for an ad: "Modern cinematic pop, confident and hopeful, warm piano, muted electric guitar, soft synth bass, light claps, steady 120 BPM, instrumental".
- **Use the track.** Set `audio.mode` to `track`, `audio.track` to the file and `audio.stretch_to_bpm` to true, then run `python beats.py analyze audio/track.mp3 --write`. Check `measured_bpm` against the tempo you asked for, because beat trackers lock onto half or double time. Put cues on the measured beats and downbeats. Log the prompt, the date and the file in docs/sources.md.
- **Effects.** Prompt the material and the action, and say "dry" or "close" for a clean sound: `python elevenlabs.py sfx "felt marker scribbling a circle on paper, close and dry" --dur 0.8 --out audio/sfx/scribble.mp3`. Other starting points: "single soft fingertip tap on a phone screen, dry", "short airy whoosh, fast", "tense riser that builds for 2 seconds and stops on its peak", "deep soft thump with a short tail". Short files (0.5-1.5 s) suit taps, pops and whooshes; 1.5-2.5 s suits a riser or a logo thump with a tail. `--influence` (0 to 1, default 0.5) sets how literally it follows the prompt. Place each one at the frame of its visual event: `{"t": 1.32, "file": "audio/sfx/tap.mp3", "gain_db": -16, "pan": 0.2}`.
- **Anchor.** `anchor` is the second inside the file where the event lands. It defaults to the file's onset (where it first reaches half its peak), which suits taps, pops, whooshes and thumps. A riser or reverse swell that must END on `t` needs `anchor` set to the file's length. After a build, read `audio/score_report.json` to confirm where each effect landed.
- **Level.** Effects sit 12-20 dB under the music (default -14 dB). Generated files vary in loudness, so expect to trim `gain_db` per file, and ask the user about the mix in the draft.
- **Licence.** Check once that your ElevenLabs plan covers commercial use in paid ads, and record the answer in taste.md.
- **When ElevenLabs is unavailable** (no key, HTTP 401 or 402: references/troubleshooting.md), use vidIQ music, then synth punchy as a last resort, and flag it.

### Track mode: vidIQ (the fallback)

`vidiq_generate_music` makes one original, royalty-free track per call. From the tool's own description:

- 25 credits per track, charged on submit and refunded when generation fails. Generate only after the user picks this option in intake.
- `durationSeconds` takes 10-180 (default 30) and is approximate. Ask for at least `dur + 5` so the downbeat shift and the tail have room, then read the duration the job returns.
- It runs as a job: poll `vidiq_job_poll` with the `mcpJobId` until it completes, then download the file from the permanent URL into `build/audio/`.
- Prompt formula: genre + mood + instrumentation + tempo, plus the word "instrumental" to keep vocals out. Up to 2000 characters. Negative phrasing such as "no drums" isn't supported, so describe what you want instead.
- The provider's safety filter blocks ordinary prompts often. When it does, suggest one rephrased prompt to the user and wait for their OK before spending more credits.

Starting points, to adapt:

- Ad: "Modern cinematic pop, confident and hopeful, warm piano, muted electric guitar, soft synth bass, light claps, steady 120 BPM, instrumental"
- Church: "Cinematic orchestral, reverent and hopeful, legato strings, soft choir pads, slow piano, gentle swells, 70 BPM, instrumental"

A vidIQ "WAV" can be MP3 data under a .wav name. One such track was MP3 at 44.1 kHz. `audio_lib.load_audio` decodes anything through ffmpeg and resamples to 48 kHz, so the engine copes, but other tools trust the extension and fail. Log the prompt, job id, date and credits in docs/sources.md.

### Tracks the user supplies

Record the source and license in docs/sources.md. If the license doesn't clearly cover paid ads or YouTube, ask before using it, because YouTube's Content ID can claim the video.

Keep stretches small. One track measured 120.25 BPM and was stretched 0.2% to 120. When a track sits far from a round tempo, set `stretch_to_bpm: false`, keep its measured tempo and cut to it.

## BPM by mood

| Feel | BPM | Pieces |
|---|---|---|
| Calm, reverent | 60-80 | church bumpers, scripture, prayer |
| Warm, uplifting | 90-110 | stories, explainers, announcements |
| Driving | 110-128 | Meta ads, product reels, stings |

At 120 BPM a beat is 0.5 s and a 4/4 bar is 2 s, which keeps cue math simple. The cinematic style has no percussion, so plan church pieces on bars: one card and one chord per bar or two.

## The beat-grid workflow

With synth:

1. Set `bpm` from the table, `beats_per_bar` (usually 4) and `beat_offset`, the time of beat 0. Beat n sits at `beat_offset + n*60/bpm`.
2. Run `python beats.py grid --bars 8` for a bar, beat and time table. Plan docs/shotlist.md on it: state changes on beats, big moments on downbeats.
3. Write the cue times into timeline.json, then run `python beats.py snap --only <cues> --to beat --write` (or `--to half`, `--to bar`) to land the cues that belong on the grid. `--skip <cues>` excludes some instead, and cues listed in `locked_cues` never move. Snap never pushes a cue to the last frame, and an sfx event sitting exactly on a moved cue moves with it; re-check the other sfx times after a snap.
4. Write `audio.chords` as `{t, chord, level?, swell?, breath?}` (the cinematic flags shape a swell or a breathing dip) and `sfx` as `{t, type, gain_db?, pan?, dur?, send?, params?}`. An sfx entry can instead carry a recorded or ElevenLabs effect: `{t, file, anchor?, gain_db?, pan?}`, where `anchor` is the second inside the file where the event lands (default: the file's onset). Default sfx gain is -14 dB, right for ads; church swells sit around -20 dB.
5. `python score.py build` writes `audio/score.wav` and `audio/score_report.json` (LUFS, true peak, duration, mode, style, events). Compare the report's event times with your cues.
6. Rebuild after every timing change. A time typed in two places is a bug.

With a track:

1. `python beats.py analyze audio/<track> --write` fills `grid` with `measured_bpm`, `beats`, `downbeats` and `hits`. The downbeat is the beat phase carrying the most low-frequency onset energy. With `stretch_to_bpm: false` it also sets `bpm` and `beat_offset` to the measured values.
2. Choose: stretch to a round tempo (`stretch_to_bpm: true` with `bpm` set to the target, and rubberband keeps the pitch), or cut to the track's own tempo.
3. Put state changes on `beats`, big moments on `downbeats`, and SFX on the `hits` that line up with a visual event. These grid times are film times: beats.py stores them after the stretch and shift that score.py applies, so scenes use them directly. score.py warns when the grid is stale; re-run analyze after changing the track or `bpm`.
4. Check `measured_bpm` against the tempo you asked vidIQ for. Beat trackers can lock onto half or double time, and score.py stretches by `bpm / measured_bpm`, so a wrong value plays the track at half or double speed. Fix `grid.measured_bpm` and `bpm` by hand when that happens.

Example: a 15 s ad's track was stretched to exactly 120 BPM so the bars land on 1.5 + 2k s, and the logo drops on the 11.5 s downbeat. That build measured the beat phase but placed the downbeat by hand. beats.py measures the downbeat too.

## Chords that work

An example church bumper is in D major, one legato chord per card:

| Card | Chord | Function |
|---|---|---|
| Opening card | D (open fifth, sus2 on top) | I |
| Title word | D add9 bloom | I |
| Line 1 | Bm | vi |
| Line 2 | G | IV |
| Line 3 (the low point) | Em, fading to a hush | ii |
| Line 4 (the lift) | Gmaj9 bloom | IV |
| Closing promise | Asus4, resolving to A as the last word lands | V |
| End card | D, ringing out | I |

Pads enter 50-150 ms ahead of the picture cue. In that score Bm starts at 13.15 for 13.3, Asus4 at 23.8 for 23.9 and the final D at 27.36 for 27.42. Strings and choir have slow attacks (0.3-0.6 s there), so an early start makes the chord bloom as the word lands. Write each chord's `t` at the picture cue and the cinematic style adds the early entry.

The bumper also let the moment breathe. The whole mix dipped about 11 dB over 0.4 s after the low-point line and opened again into the lift A low `level` on the chord before a reveal is how the timeline asks for that dip.

Other progressions that hold up, written in the symbols score.py reads (`G`, `Em`, `Gmaj9`, `Asus4`, `D/F#`, `Bm7`, `Cadd9`):

| Feel | In G | In D |
|---|---|---|
| Uplifting, steady (I-V-vi-IV) | G D Em C | D A Bm G |
| Building hope (vi-IV-I-V) | Em C G D | Bm G D A |
| Pastoral, settled (I-vi-IV-V) | G Em C D | D Bm G A |
| Arrival for an end card (IVmaj9-Vsus4-V-I) | Cmaj9 Dsus4 D G | Gmaj9 Asus4 A D |

G and D sit well for strings. One ad pitched its ticks and bells on G major pentatonic, which matched its G major track.

## SFX

Every SFX belongs to a visual event and sits 12-20 dB under the music. The bus defaults to -14 dB gain, centre pan and a 0.15 reverb send. `python score.py list` prints the full set. Social pieces take these sounds from ElevenLabs files (see above); the names below are the vocabulary to prompt with and the synth fallback.

| Sound | Belongs to |
|---|---|
| `whoosh` | an element crossing or leaving frame, a camera push |
| `riser` | tension into a reveal, ending on the hit |
| `reverse_swell` | a reveal or a logo landing, ending on the hit |
| `swell` | a soft rise into a church moment (a bumper's air swells ended on the title word, the lift and the end card) |
| `impact` | a hard landing on a downbeat, ads only |
| `thump` | a soft landing: a card settling, a downbeat in a punchy bed |
| `tick` | a counter step or a list row. Pitch a run of them up the pentatonic. |
| `click` | a cursor click, a toggle, a timer starting |
| `pop` | an item popping forward, a badge, a dot |
| `bell` | a lock-in: a score settling, a resolution |
| `shimmer` | a light sweep across a CTA or the logo |
| `scribble` | a pen or marker drawing on screen |

- Set `t` where the eye registers the event: the landing frame for impacts, pops and ticks. Risers and reverse swells end at `t`. After a build, read the events in `audio/score_report.json` to confirm where each one landed.
- Pitch pitched sounds to the key. One ad ran ten ticks up G major pentatonic, one per score row.
- Pan with the picture. Those ticks panned across the rows, and the CTA shimmer swept from left to right.
- If you can't name the frame a sound belongs to, cut it. Keep SFX selective, never wall to wall.
- Church rooms get swells only: no impacts, no thumps, no rhythmic ticks or bells.

## Voice

A voice-led piece runs on the voice's clock. engine/voice.py turns build/script.json into audio/vo/vo.wav with a time for every word, writes those times to `timeline.vo`, moves the anchored cues and builds the caption cards. score.py mixes the voice in. Nothing about the voice is timed or mixed by hand: no ffmpeg duck, no phrase detection, no hand-typed cue or caption times.

### Whose voice

- Drafts use the user's own ElevenLabs clone (record its name once in taste.md), the default voice. Teammates may have clones for their own pieces. `python elevenlabs.py voices` lists the exact names and spends nothing.
- The final uses the speaker's own recorded take (below). It re-times the whole piece.
- A clone of a person's own voice, made with their consent (the user or a teammate), may voice their pieces. Never imitate anyone else's voice.
- No other voice service stands in for the clone. When ElevenLabs is unavailable, ask the user to record their take instead.

### script.json

`new_project.py --vo` writes a template with one placeholder line. Replace it with the approved script. Its words become the captions exactly as written, so the script goes through the copy check (references/intake.md) like any on-screen line. Keep each line to one sentence or phrase: a line end is always a caption break, and anchors name lines.

```json
{
  "voice": "Your Clone Name",
  "model": "eleven_multilingual_v2",
  "settings": { "stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "speed": 1.0 },
  "start": 0.5,
  "gap": 0.35,
  "end_hold": null,
  "lines": [
    { "id": "hook", "text": "Guests pick a church on Saturday night.", "gap_after": 0.6 },
    { "id": "turn", "text": "Most church websites hide the one thing they need." }
  ]
}
```

| Field | What it does | Default |
|---|---|---|
| `voice` | the ElevenLabs voice name (any case), looked up when clone runs | "Your Clone Name" |
| `model` | the ElevenLabs model. eleven_multilingual_v2 costs about 1 credit a character; eleven_flash_v2_5 and eleven_turbo_v2_5 about half that | eleven_multilingual_v2 |
| `settings` | stability, similarity_boost, style and speed, sent to ElevenLabs as written | the values above |
| `start` | the film time the first word lands on | 0.5 |
| `gap` | the silence between lines, in seconds | 0.35 |
| `gap_after` | on one line: the gap after that line, in place of `gap` | none |
| `end_hold` | a number sets `dur` to the last word's end (rounded up to the millisecond) plus this hold (room for the end card). null leaves `dur` alone: a voice that runs past it stops clone and take (nothing saved), and a voice that ends inside the master fade-out (`audio.fade_out`, 0.4 s) warns | null |
| `lines[].id` | unique, `[a-z0-9_]+`. Anchors and `voLine()` use it | |
| `lines[].text` | one line of the approved script | |

### The draft: a clone (spends credits)

1. `python voice.py estimate` prints each line's characters and state, then the total and the credits. A line is `voice` (it would be voiced), `cached` (voiced already, free) or `skipped (needs voice)` (outside `--only` but still unvoiced).
2. Ask the user with that number. Their yes covers that estimate. A script edit means a new estimate and a new yes.
3. `python voice.py clone --spend`. Without `--spend`, clone prints the estimate and exits with status 2 whenever a line needs voicing, so no credits go out by accident. Pass `--spend` only after the user's yes in chat. When every line is cached, clone re-assembles the voice for free and needs no `--spend`.

- **Cache.** Each voiced line is kept in audio/vo/clone/, keyed on its text, the voice, the model, the settings and its neighbours' text (ElevenLabs reads the lines on either side to keep the delivery continuous). A rerun voices only the lines whose key changed and reuses the rest for free. An edit to one line usually re-voices its neighbours too, so `--only a,b` cannot voice part of a change: clone refuses before spending when any line outside `--only` still needs voicing. The normal call is plain `clone --spend`.
- **Assembly.** The lines sit back to back: the first word on `start`, and each next line after the previous line's last sound plus its gap.
- Tests swap in a fake voice through the `MS_FAKE_ELEVENLABS` variable. It is for tests only, never for a piece.

### The final: the speaker's take (free)

1. Send the speaker the script as plain text, one line per paragraph, exactly as in script.json. Ask them to record it in one take on a phone and send you the file.
2. A take is one clean read from the top. If the speaker stumbles, they start the whole take again: take keeps everything between the first and last word, so a flubbed line read twice stays in the audio.
3. Save the file the speaker sends to `<project>\build\audio\takes\` (`new_project.py --vo` makes the folder).
4. Inside build/, run `python voice.py take audio/takes/<file>`.
5. Then, in this order: `python score.py build`, `python voice.py status` (nothing stale), `python render.py check`.

take copies the file into build/audio/takes/ with a timestamp, converts it to 48 kHz mono, cleans it (an 80 Hz high-pass and a light denoise; `--raw` skips both) and transcribes it on this machine with faster-whisper `small.en` (`--model` picks another). It matches the spoken words to the script and places the first word on `start`, found from the take's energy onset because the transcriber starts first words early. It keeps the audio from 0.15 s before the first word to 0.3 s after the last, with 30 ms fades at both edges, and silences the rest, so room noise or talk before and after the read never reaches vo.wav. The captions keep the script's spelling. The timing is his.

- **Match rate.** Below 85% of the script's words matched, take FAILs (the wrong file, or an ad-lib) and changes nothing; from 85% to 97% it WARNs, lists the unmatched words and still uses the take; 97% and up passes clean. Unmatched words get times shared out between their matched neighbours. A misheard first or last script word (a name or a URL in the CTA, even one heard as several connected words) takes the time of the words heard there, when they sit within 1.5 s of the nearest matched word: the take keeps its audio and its caption lands on it. A word heard further off, or not at all, is timed next to its matched neighbour and listed in the warning. When the speaker changed a line on purpose, edit script.json to say what the speaker said and run take again (free), so the captions read the speaker's words.
- **Offline only.** take never downloads anything. A missing faster-whisper package or model stops it with the one command that fixes it.
- **A quiet take.** When take cannot find where the first word starts, it warns: the voice may land up to 0.4 s late. Ask the speaker to re-record closer to the phone.
- **After a take.** Their pace sets `dur` when `end_hold` is set. If `dur` moved and the piece runs on an ElevenLabs track, check that the track still covers `dur` plus its fade (score.py warns when it runs short). If it is short, ask the user before re-requesting it: a new track spends credits.

### Both paths finish the same way

voice.py writes `timeline.vo` (the source, the file and its sha256, the script's hash, every line with its word times, and the caption cards), points `audio.voiceover` at audio/vo/vo.wav (keeping your `gain_db` and `duck_db`), resolves `vo_cues` into `cues`, and prints the lines, the length and the cues that moved. Then run `python score.py build`. `vo` belongs to voice.py: never edit it by hand. `python voice.py status` shows the source, each line's times and anything stale.

Both check the new timeline before they write anything. A voice past `dur`, an anchor outside 0..dur, an invalid timeline or `audio.mode` none stops them, and a failed clone or take changes nothing: the timeline, vo.wav and audio/score.wav stay as they were. Only the take's two files stay in audio/takes/ (the timestamped copy and its 48 kHz WAV), and, for a clone, any line it voiced stays in the cache, so the rerun is free.

### Anchors: cues that follow the voice

`vo_cues` in timeline.json maps a cue name to a place in the voice. clone and take resolve them. After you edit `vo_cues`, run `python voice.py cues --write` (without `--write` it only shows what would move). When it moves anything it prints `then: python score.py build`: an sfx on a moved cue moved with it. The scene reads the results with `cue()` like any other cue, and an sfx sitting exactly on a moved cue moves with it.

| Anchor | Resolves to |
|---|---|
| `turn` | the start of line `turn` (its first word) |
| `turn.end` | the end of line `turn` (its last word) |
| `offer.w3` | the start of word 3 of line `offer` (words count from 1) |
| `offer.w3.end` | the end of that word |
| any of these plus `+0.2` or `-0.067` | that time, moved by the seconds given |

```json
"vo_cues": { "turn": "turn", "offer": "offer.w3-0.067", "cta": "cta.end+0.2" }
```

- A word-synced hit lands 2 frames before its word, so a hit cue takes a lead of 2 / fps: `-0.067` at 30 fps (motion-craft.md, Word-synced motion).
- A cue in `locked_cues` never moves. When its anchor disagrees, voice.py reports the conflict. Take the cue out of `locked_cues` to let it follow the voice.
- An anchor that resolves outside 0..dur stops with an error. Set `end_hold` in script.json, or raise `dur`.
- `beats.py snap` skips voice-led cues. Snap only the music-led ones.
- For motion inside a line, read the word times directly with `voLine(id)` and `voWord(id, n)` from lib/motion.js.

### Stale checks

`render.py check` FAILs a voiced piece before any render when the voice and the timeline disagree. `voice.py status` lists the same problems, and `qa.py all` reports them as its `vo` row: all three read one model, voice.py's `vo_problems`.

| FAIL | Fix |
|---|---|
| a `vo_cues` cue is off its anchor | `python voice.py cues --write` |
| script.json changed since the voice was made, or no longer parses | fix it, then `voice.py estimate`, the user's yes and `voice.py clone --spend`; or `voice.py take <file>` (free) |
| the voice file (`vo.file`) is missing, or it does not match `timeline.vo` (its sha256 differs: the file was swapped or edited) | `voice.py take <file>`, or `voice.py clone --spend` (free when every line is cached; otherwise ask first) |
| the voice ends past `dur` | raise `dur`, or set `end_hold` in script.json and run clone (free when cached) or take again |
| the caption cards are stale (`captions` changed since they were built) | `python voice.py cards --write` |
| `audio.mode` is none, so nobody hears the voice | set `audio.mode` to voice, track or synth |
| audio/score.wav is older than the voice | `python score.py build` |

Two notes, never FAILs: a locked cue that disagrees with its anchor (the user locked it on purpose), and a last word inside the master fade-out (raise `end_hold` or `dur`).

### Mixing and ducking

- voice.py sets `"audio": { ..., "voiceover": {"path": "audio/vo/vo.wav", "start": 0.0, "gain_db": 0, "duck_db": -10} }`. Change only `gain_db` and `duck_db`.
- `python score.py build` levels the voice 4 LU over the music bed, trims it by `gain_db`, ducks the music (never the SFX) by `duck_db` wherever the voice speaks (50 ms look-ahead, 20 ms attack, 400 ms release), then masters the mix. `audio/score_report.json` reports `"voiceover": true`. This works the same over a synth bed and over a track.
- `audio.mode` "voice" is a voice with no music: the voice and the SFX only. `new_project.py --vo` sets it when the piece type has no score.
- Keep the bed 10-15 dB under the voice while it speaks. No SFX on top of words.
- Rebuild the score after every new voice. render.py check fails until you do.
- Check with `python qa.py loudness audio/score.wav`, then ask the user about voice clarity and the bed level in the draft message.

### Captions from the voice

Captions come only from `vo`. voice.py builds the caption cards from the word times, and stage.js mounts lib/captions.js whenever `captions.on` is true and `vo.cards` exists. The scene never builds or draws captions, and nobody types a caption or its time.

```json
"captions": { "on": true, "style": "punch", "y": 0.86 }
```

| Style | For | Look |
|---|---|---|
| `clean` | long-form and 16:9 | 44 px at 1080 on a translucent ink pill; the current word turns to the accent |
| `punch` | Reels, Shorts, Feed and every other social cut | 68 px, weight 800; the current word is filled with the accent, its text in a brand colour (ink, bg or text) that reads at 4.5:1 on it, else white or black (example kit: ink on the accent); upcoming words at 70% |

- One style per timeline. `new_project.py --vo` writes `punch` unless the primary format is 16x9 or 16x9-4k, which get `clean`. To switch, edit `captions.style`, then run `python voice.py cards --write`.
- `y` places the cards as a fraction of the safe rect's height. 0.86 is the default for both styles: low in the frame, and in 9:16 just above the Reels caption UI.
- `plate: true` puts each card on a solid rounded backing (the brand's ink or bg at 85%) so the words read over real footage. footage.py inspect sets it for footage pieces; every other piece leaves it off, since its own background already carries the contrast.
- The card rules are the house rules (house-rules.md, Captions). punch is tighter: 24 characters a line, and a single line up to 18. Override any rule inside `captions` (`max_lines`, `max_chars`, `one_line`, `min_dur`, `max_dur`, `max_cps`, `min_hold`, `gap_frames`). After changing the style or a rule, run `python voice.py cards --write`.
- Captions are frame-locked (no motion blur) and shrink to fit the safe width.
- The scene keeps its own type out of the band: lay out in `freeRoom()` from lib/stage.js, the free part of the safe rect above or below the cards (all of SAFE when captions are off). `CAPTION_BAND` is the band itself. No cards exist before the first voicing, so the layout changes once the voice exists: look at the stills again after the first clone. Keep the house type floors inside the smaller room.
- Delivery: the `srt` finalize target writes `<base>-<fmt>.srt` (`python voice.py srt` writes out/captions.srt for a quick look). For an uncaptioned master, run `python render.py final --query captions=0 --tag nocaps`; finalize delivers it as `<base>-nocaps-...`. `captions=0` only leaves the cards out: the band stays reserved and the layout is the captioned one, so the editors' or YouTube's own captions land in the same clear band.
- Thumbnails (meta, youtube, web poster) and the church Title-Slide are rendered with `captions=0`, so no caption card lands in a still.
- `python qa.py captions` checks the card rules, that each word lights within one frame of its start, and that on-screen text is spoken within 1.5 s of coming to rest (a WARN; list keys such as the end-card URL in timeline.json `qa.captions.unspoken_ok`). `qa.py all` runs it whenever the piece has a voice.

## Loudness

| Destination | Integrated | True peak |
|---|---|---|
| Meta, YouTube, web | -14 LUFS | -1.0 dBTP |
| Church rooms | about -16 LUFS | -1.0 dBTP |

- Set them in `audio.loudness_lufs` and `audio.true_peak_db`. score.py masters with a 30 Hz high-pass, gain and a true-peak limiter, repeating up to three passes until it sits within 0.2 LU of the target.
- `python qa.py loudness` passes within 0.5 LU of the target and 0.2 dB of the ceiling. The AAC encode can raise peaks a little, which is why the ceiling check has a margin.
- YouTube turns playback louder than about -14 LUFS down, so a hotter master just loses its punch.
- -16 matches the walk-in music. Playback notes told the tech team to set the video channel at the walk-in level and adjust in the room. That score measured -15.9 with no loudness code at all.
- `audio.fade_out` (default 0.4 s) shapes the ending. Track mode adds its own 1.5 s low-pass and fade.

## Mono fold-down for church rooms

Many church PA systems run mono, or the board sums the playback channel to mono, and wide stereo can cancel itself in the sum. Ask once whether the room runs mono and record the answer in taste.md. Until then, check every church mix:

```
ffmpeg -hide_banner -nostats -i audio/score.wav -af ebur128 -f null -
ffmpeg -hide_banner -nostats -i audio/score.wav -af "pan=mono|c0=0.5*c0+0.5*c1,ebur128" -f null -
```

Compare the `I:` lines in the two summaries. Centred material reads 3 LU lower in mono, and wide, uncorrelated material 6 LU lower (measured on test signals). A drop of more than 6 LU means something is cancelling, and fully out-of-phase content disappears. Stereo wideners and phase tricks in supplied tracks are the usual cause. Narrow or replace that part and rebuild.

## Taste notes

- Church: continuous legato strings and choir, swells instead of hits, chord changes on beats. Taiko hits, booms and dense bell ticks read as wrong for church.
- Ads: one approved 15 s ad ran a vidIQ track stretched to 120 BPM under synthesized SFX: marker scribbles, a pentatonic tick run, whooshes on exits, a riser into the split, an impact on the 11.5 s downbeat and a shimmer across the CTA. The synthesized punchy score later read as silly, so social pieces now get ElevenLabs music and real-sounding ElevenLabs effects; the synth effects above are the fallback.
- You can't hear the mix. Check the numbers, the event times and the mono fold-down, then ask the user about sound in the draft message. Their phone is the real listening test.

## Commands (inside build/)

| Need | Command |
|---|---|
| Render the score | `python score.py build` |
| List voices and SFX | `python score.py list` |
| Measure a track | `python beats.py analyze <audio> [--write]` |
| Print the grid | `python beats.py grid [--bars N]` |
| Snap cues | `python beats.py snap [--only a,b] [--skip a,b] [--to beat\|half\|bar] [--write]` |
| Confirm the ElevenLabs key (spends no credits) | `python elevenlabs.py check` |
| Generate music (spends credits, ask first) | `python elevenlabs.py music "<prompt>" --dur <dur + 2> [--out audio/track.mp3]` |
| Generate one effect (spends credits, ask first) | `python elevenlabs.py sfx "<prompt>" --dur 0.6 --out audio/sfx/x.mp3` |
| List the account's voices and clones (spends nothing) | `python elevenlabs.py voices` |
| Count the characters and credits a clone would spend | `python voice.py estimate [--only a,b]` |
| Voice the draft with the clone (spends credits, ask first) | `python voice.py clone --spend` |
| Re-time the piece to the speaker's take (free) | `python voice.py take <file> [--raw] [--model small.en]` |
| Resolve `vo_cues` into cues | `python voice.py cues [--write]` |
| Rebuild the caption cards | `python voice.py cards [--write]` |
| Write captions as SubRip | `python voice.py srt [--out out/captions.srt]` |
| Show the voice and anything stale | `python voice.py status` |
| Check the captions | `python qa.py captions` |
| Check loudness | `python qa.py loudness <file\|all>` |
