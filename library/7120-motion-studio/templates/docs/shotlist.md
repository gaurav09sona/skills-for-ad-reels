# Shot list: FILL: piece title

> Every shot sits on the beat grid, and every text card carries a word count and a hold time that meets references/house-rules.md. Replace every `FILL:` before building scene.js, and check from build/ with `Select-String -Path docs\shotlist.md -Pattern 'FILL:'`.

## Beat grid [REQUIRED]

| | |
|---|---|
| bpm | FILL |
| beat_offset (s) | FILL |
| Beats per bar | FILL |
| Bar length (s) | FILL: beats per bar x 60 / bpm |
| Duration | FILL: seconds and bars |
| Grid source | FILL: synth grid, or measured from <track> (measured_bpm, stretched or not) |
| Hook complete by | 2.0 s |
| Big downbeats | FILL: bar n at t s, and what lands there |

*`python beats.py grid --bars N` prints the bar, beat and time table to plan against. Paste it at the bottom of this file if it helps.*

## Shots [REQUIRED]

| # | Start-end (s) | Bars.beats | On screen | Text (exact) | VO anchor | Words | Hold (s) | Motion (preset) | Transition out | Device | SFX (type at t) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.00-FILL | 1.1-FILL | FILL | FILL | FILL: e.g. hook, or none | FILL | FILL | FILL | FILL | FILL: reveal / transition / camera, e.g. mask rise / spring push / hold | FILL | Hook. Builds in: first mark by 0.15 s, fully legible by about 1.0-1.3 s (social). |
| 2 | FILL | FILL | FILL | FILL | FILL | FILL | FILL | FILL | FILL | FILL | FILL | |

*Bars.beats counts from 1, so 3.1 is the downbeat of bar 3. Hold is the time a card stays fully legible: its entrance spring settled within 2% and its opacity at 0.95 or more. Minimum holds: in ads, the larger of 2.0 s and 0.5 s + words / 3. On church screens, the larger of 1.5 s and 0.5 s + words / 2.5, with scripture and key cards at 2.0-2.5 s. End cards hold at least 2.5 s. Write "none" in Text, Words and Hold for shots with no words.*

*VO anchor is where the voice drives the shot, in the anchor grammar of references/sound.md (Voice): `line`, `line.end`, `line.wN` or `line.wN.end`, with an optional `+/-` seconds, e.g. `offer.w3-0.067` for a hit 2 frames before the word. It goes into `vo_cues` in timeline.json. Write "none" for shots the music or the beat drives, and for pieces with no voice. On-screen text in a voiced piece is spoken at its beat.*

*No device twice without a visible variation (critique.md, device check).*

## Cues for timeline.json [REQUIRED]

| Cue name | t (s) | Snapped to | Read by |
|---|---|---|---|
| hook | 0.0 | downbeat | scene |
| FILL | FILL | FILL: beat, half, bar, or vo (its anchor) | FILL: scene, sfx, chords |
| end_card | FILL | FILL | scene |

*These names go into `timeline.cues`. The scene reads them with `cue()`. Music-led cues: `python beats.py snap --write` moves them onto the grid. Voice-led cues (Snapped to "vo"): their anchors go into `vo_cues`, and `python voice.py cues --write` writes their times, so never type them; snap skips them. `sfx` times are plain numbers, and an sfx sitting exactly on a cue moves with it on a snap or a cues write, so re-check the others.*

## Checks [REQUIRED]

- [ ] Ads: something new on screen every 2-4 s. Church: one thing to read at a time.
- [ ] Every text card meets its minimum hold.
- [ ] Every SFX belongs to a visual event, and every big visual hit has a sound or a deliberate silence.
- [ ] Social pieces: the hook builds in (first mark by 0.15 s, fully legible by about 1.3 s) and poster_t is a finished frame.
- [ ] The end card holds 2.5 s or more and its CTA reads at 360 px wide.
- [ ] Cues snapped and timeline.json saved.
- [ ] Voiced pieces: every voice-led cue is in `vo_cues`, and `python voice.py cues --write` has run.
