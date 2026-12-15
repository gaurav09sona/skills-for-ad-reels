# Playbook: Sermon bumper

A cinematic series title for a church's Sunday screens. It plays between the announcements and the sermon and opens a sermon series. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full; this file adds the church-room rules.

## Defaults

`new_project.py --type sermon-bumper` sets these (plan I7).

| Setting | Default |
|---|---|
| dur | 30 s (9 bars at 72 BPM, see Structure) |
| fps | 60 (a native 30 fps render ships as well) |
| formats | 16x9 (1920x1080) |
| subframes, shutter | 4, 0.5 centered |
| audio | synth, cinematic |
| loudness | -16 LUFS, true peak -1.0 dBTP |
| deliver.targets | church, phone-preview |
| alpha, loop | no, no |
| brand | your church's brand (`--brand <your-brand>`) |
| Project folder | `Sermon-Series-<Book-or-Topic>/` |

## What matters in a church room

Lessons from real bumpers:

- **No church logo on the bumper.** The series title is the payoff.
- **Room to read.** 15 s is too fast; about 30 s works. A longer bumper beats a crammed one.
- **One thing to read at a time.** Every text card stays fully legible at least 1.5 s after its entrance; quotes and key cards 2-2.5 s. The end card holds about 2.5 s so the tech can cut.
- **Back rows.** Scripture references at least 26 px and names at least 24 px at 1080p. Scripture itself 48-72 px (house-rules.md).
- **Calm motion.** No camera shake, no hit flashes. Words fade or rise in on the `gentle` spring and never slam.
- **Cinematic score.** Continuous legato strings and choir, swells not hits, chord changes on beats. A progression that works: D, Bm, G, Em, Gmaj9, Asus4/A, D, at about -16 LUFS to match walk-in music. Avoid taiko hits, booms and bell ticks.
- **A new identity per series.** Check ledger.md; never clone the previous series' look (for example a canvas look with bloom and grain). Palette and fonts come from the brand kit (display and label fonts), plus at most one series accent.
- **The Word, exactly.** Scripture verbatim in the church's translation, in the brand kit's voice (Copy below).

## Intake specifics

Pre-fill from the request, taste.md and ledger.md, then ask only what is open (references/intake.md).

| Question | Pre-filled answer (Recommended) | Notes |
|---|---|---|
| Series title? | If none is given: 2-3 options, each a title, a subtitle and an anchor verse from the passage | e.g. "MATTHEW / God With Us" |
| Passage scope? | From the request (whole book, or a chapter range) | Decides which verses can appear |
| Bible translation? | The one recorded in taste.md; if absent, ask once and record it | Every verse on screen comes from it |
| First Sunday? | confirm in intake | Goes in PLAYBACK-NOTES.md and the announcement cut |
| A "Starts <date>" announcement cut? | Yes when the first Sunday is at least a week away | A sibling cut with one extra bar (Structure) |
| Who approves? | The user, plus whoever signs off for the church (confirm in intake) | Log the approval in docs/brief.md |
| Screen resolution and presentation software? | 1920x1080 assumed; software unknown (confirm in intake) | Decides 60 or 30 fps playback; record both in taste.md |

Never ask about colours, fonts, a logo (there is none), length, loudness or frame rates. The kit and this playbook answer them.

## Structure

Grid: 72 BPM, 4/4, `beat_offset` 0. A beat is 0.833 s and a bar 3.333 s, so 30 s is exactly 9 bars. One card per bar; chords change on downbeats.

| Bar | Time (s) | Chord | On screen | Score |
|---|---|---|---|---|
| 1-2 | 0.00-6.67 | D | The opening image; the first scripture line rises in around 0.4 s and holds | Choir alone, then strings enter and build |
| 3 | 6.67-10.00 | D, swelling | Key card: the series' heart phrase or verse | Full swell; a reverse swell ends on 6.67 |
| 4 | 10.00-13.33 | Bm | Card 1 | Legato chord; choir holds the common tones |
| 5 | 13.33-16.67 | G | Card 2 | |
| 6 | 16.67-20.00 | Em | Card 3, the low point | A hush (lower `level`) |
| 7 | 20.00-23.33 | Gmaj9 | Card 4, the lift | Opens up |
| 8 | 23.33-26.67 | Asus4, then A on beat 3 (25.00) | The bookend line | Climbs and resolves |
| 9 | 26.67-30.00 | D | The series title lands on the downbeat, settles by about 27.4 and holds to the end | The final chord rings into the fade |

- Cues: `hook` 0.0, `key` 6.667, `card1` 10.0, `card2` 13.333, `card3` 16.667, `card4` 20.0, `bookend` 23.333, `title` 26.667, `title_slide` 29.0. All but `title_slide` sit on bar lines; it sits off the bar on purpose, so if you run `beats.py snap`, set it back to 29.0 afterwards. The scaffold sets `poster_t` to the `title_slide` time (29.0), and finalize grabs the title slide there.
- `audio.chords`: D at 0, Bm at 10.0, G at 13.333, Em at 16.667 (lower `level`), Gmaj9 at 20.0, Asus4 at 23.333, A at 25.0, D at 26.667. score.py brings each pad in 0.05-0.15 s early.
- Reading time (house-rules.md, church): the larger of 1.5 s and 0.5 s + words / 2.5. A `gentle` entrance settles in about 0.75 s and an exit takes about 0.4 s, so one bar leaves about 2.2 s fully legible (4 words at most) and two bars about 5.5 s (12 words at most). The opening scripture line usually needs both of its bars.
- Never let two cards be readable at once: the next card enters after the last one has gone.
- When the copy needs more time, add bars (3.333 s each) and lengthen dur rather than cramming. Keep the title's bar last and intact.
- A church bumper may open from black; rooms are not feeds. It ends holding on the title.

### Announcement cut ("Starts <date>")

Build it after the user approves the bumper, as a sibling project (`<Series>-Bumper-Starts`) scaffolded with new_project.py, with the approved scene.js and scene.css copied in. dur becomes 33.333 s (10 bars). The title lands in bar 9 as before; in bar 10 the date line enters under it in the label font (at least 26 px, larger when it fits), fully legible about 2.5 s; the final D holds both bars. Render it at the room's playback rate. If the user wants it on social media too, that cut becomes a social piece: complete frame 0, -14 LUFS, safe zones.

## Copy

- Scripture verbatim in the translation recorded in taste.md. Paste the source text into docs/sources.md with its reference. Reference format: "Matthew 1:23".
- The brand kit's voice rules. Avoid church jargon and buzzwords; the kit's never-list applies. Run the lines through your own copy/voice skill if you have one.
- Spell any non-English word the way the brand kit does, with its diacritics or okina (for example the okina, U+02BB), never an apostrophe or a curly quote.
- No ALL CAPS for emphasis. A series name set as a display title is a title treatment, not emphasis; follow the brand kit.
- No em dashes.
- Card limits: one bar holds 4 words, two bars 12. Short declaratives read best from the back rows.
- The copy check (references/intake.md) goes to the user with every line, its word count and its hold. Note who else approves, if confirmed.

## Look

| Style | Fit | Use it when |
|---|---|---|
| Scripture Light | Strong | Light, haze and texture carry the words |
| Cinematic Title | Strong | Big, slow title design with depth and atmosphere |
| Paper and Collage | Strong | Letters, scrolls, maps and handmade texture (epistles, narratives) |
| Editorial Kinetic | Good, the calm version | Type is the image; words rise one at a time on `gentle` |
| Swiss Grid | Good | Clear structure for teaching series: themes, lists, lines of a creed |
| Map and Place | Good | Journeys and places (Acts, Exodus, the life of Jesus) |
| Bold Minimal | Good | One strong colour field and one idea |
| Annotated Artifact, Native UI, UI Morph, Data Story, Retro Broadcast | Avoid | Ad and product looks; the wrong room |

- The kit's palette, plus at most one series accent. Value contrast first.
- The kit's display font for titles, its label font for labels and references.
- Each series gets its own signature: a texture, a motion idea and an accent that no earlier series in ledger.md used.
- Text lives in the DOM over the canvas texture. Grain and bloom are welcome only while contrast stays above the house rule.

## Sound

- `audio.mode` synth, `style` cinematic: legato strings, choir and glass pads following `audio.chords`, a 4.6 s hall, no percussion, the final chord sustaining into the fade (references/sound.md). -16 LUFS, true peak -1.0 dBTP.
- Default to the progression above (D, Bm, G, Em, Gmaj9, Asus4/A, D). Move it to a new `audio.key`, or vary the middle chords, so the new series does not sound like the last one. Log key and progression in ledger.md.
- SFX: only `swell`, `reverse_swell` (it ends at its t, so it lands into a downbeat) and a soft `shimmer` on the title. Never `impact`, `thump`, `tick`, `click`, `pop`, `bell`, `whoosh` or `scribble`.
- Let it breathe: lower the `level` on the low card's chord (bar 6) and open back up into the lift (bar 7).
- Church PA systems often sum to mono, so the score must survive a mono fold-down (QA 5).

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **Back-row test.** `python render.py phone`, plus `python render.py sheet --every 1.0` at the default scale 0.25, which makes 480x270 tiles. Every word must read on both.
2. **Sizes.** In a full-size still, measure references (at least 26 px), names (at least 24 px) and scripture (48-72 px).
3. **Holds.** docs/shotlist.md lists every card with words, settle time and hold: at least 1.5 s, quotes and key cards 2-2.5 s, the title about 2.5 s or more. Never two cards readable at once.
4. **Contrast on pixels.** For each card, take a still at mid-hold and compute the WCAG ratio between the rendered text colour and the brightest background pixels behind it, after grain and bloom. At least 4.5:1 under 48 px and 3:1 above.
5. **Mono fold-down.** `ffmpeg -i audio/score.wav -af "pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1" out/score_mono.wav`, then `python qa.py loudness out/score_mono.wav` and compare its integrated loudness with the stereo master's (ignore its pass or fail line). The drop must be under 1 LU. Then compare momentary loudness over time (ffmpeg `ebur128` on both files): no 400 ms window where mono falls more than 3 LU below stereo, which would be a phase dropout. If either fails, narrow the hall or the pads in the mix, rebuild and test again.
6. **No logo.** Nothing in scene.js loads anything from build/assets/logo/.
7. **No hits.** `python qa.py flash all` is clean, and timeline.sfx holds only swells and shimmer.
8. **Scripture.** Every verse on screen matches the source text in docs/sources.md character for character, punctuation included.
9. **Voice scan.** Search scene.js for every word on the never-list, ALL CAPS emphasis, an apostrophe standing in for a required diacritic or okina, and em dashes. Confirm any special glyph renders in the kit font, not a fallback.
10. **Both frame rates.** `out/video_16x9.mp4` (60 fps) and `out/video_16x9_30fps.mp4` (a native 30 fps render, not a decimation) both pass `python qa.py spec`.

## Deliverables

Inside build/:

```
python render.py final
python render.py final --fps 30 --tag 30fps
python finalize.py
python render.py frame --t 29.0 --query plate=1
```

| File (project folder) | Source |
|---|---|
| `<base>-16x9-1080p60.mp4` | church target, from `video_16x9.mp4` |
| `<base>-16x9-1080p30.mp4` | church target, from `video_16x9_30fps.mp4` |
| `<base>-Title-Slide-1920x1080.png` | church target, the frame at the `title_slide` cue, for sermon slides |
| `<base>-Background-1920x1080.png` | The blank series background with no text, so scripture slides match. With `?plate=1` (stage.js `PLATE`) the engine hides `#type` and `#captions` by itself, so every word must live in those layers; copy the PNG that `render.py frame` writes in out/. |
| `<base>-Score.wav` | A copy of `build/audio/score.wav` (48 kHz, 16-bit stereo) for the sound booth |
| `<base>-16x9-phone-preview.mp4` | phone-preview target, for your phone |
| `PLAYBACK-NOTES.md` | Written by you (below) |
| `README.md` | Written by finalize |

Basename pattern: `<Series>-Bumper-<Subtitle>`, e.g. `Matthew-Bumper-God-With-Us`.

PLAYBACK-NOTES.md covers:

- Which file to play, and when to use the 30 fps file (a playback system or switcher running 29.97 or 30).
- Length, how it opens, and that it ends holding on the title.
- Level: the score sits at about -16 LUFS; set the video channel to the walk-in music level, then adjust in the room.
- When to fire it: announcements wrap, house lights come down, fire it. Once the title has landed (give the time), bring up the pastor's camera or mic and cross-fade, or let it play out and cut.
- Where the title slide and the blank background go.
- A cue sheet: time, on screen, music.
- One run-through on the room speakers and screen before Sunday.

## Out of scope without the user's explicit yes

- Sending files to church staff, the sound booth or the approver, or loading them into the presentation software.
- Posting the bumper, the slides or any cut to social media or YouTube.
- Adding a logo, percussion, hits, flashes or camera shake.
- Committing or pushing anything.
