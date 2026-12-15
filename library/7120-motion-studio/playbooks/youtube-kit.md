# Playbook: YouTube kit

Reusable motion pieces for a YouTube channel and its podcast. Editors drop these into their timelines. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full.

## Defaults

`new_project.py --type youtube-kit` sets these (plan I7).

| Setting | Default |
|---|---|
| dur | 6 s |
| fps | 29.97 (match the footage's frame rate; 29.97 is common for true 4K camera recordings) |
| formats | 16x9-4k (3840x2160) |
| subframes, shutter | 8, 0.5 centered |
| audio | synth, punchy |
| loudness | -14 LUFS, true peak -1.0 dBTP |
| deliver.targets | youtube, overlay |
| alpha | a flag: pass `--alpha` for overlays (lower thirds, chapter cards, stat callouts, quote cards over footage); leave it off for the intro sting and the end-screen background |
| loop | no |
| Project folder | Your own motion folder, e.g. `Motion/<slug>/` |

The overlay target writes a ProRes 4444 `.mov` and a WebM, both with alpha. Each editor's software decides which one they use.

## What matters here

- **The pieces.** An intro sting (3-6 s, with audio, placed after the cold-open hook rather than at 0:00); lower thirds (name + title: in about 0.6 s, hold 4-6 s, out about 0.4 s, first and last frames fully transparent); chapter cards; stat callouts; quote cards; an end-screen background that keeps YouTube's end-screen element areas clear in the last 5-20 s.
- **Match the footage.** 3840x2160 at the footage's frame rate (29.97 here) with alpha, so overlays sit on the recordings with no scaling and no drift.
- **The people.** Ask once which editor software (Premiere, Resolve or CapCut) each editor uses and record it in taste.md. The answer decides formats.
- **Say it, show it.** On-screen text in a YouTube video is also spoken at that beat. Chapter titles, stats and quotes appear when the host says them, in the script's words.
- **Channel focus.** Stay on the channel's own subjects, in copy and in look.
- **Brand.** The brand kit tokens. The brand name as the kit spells it. Sentence case. No em dashes. Show name: confirm in intake.
- **Batch, don't rebuild.** One lower-third scene renders every name.

## Intake specifics

| Question | Pre-filled answer (Recommended) | Notes |
|---|---|---|
| Which pieces? | From the request; for a new show, the intro sting plus lower thirds | Each piece is its own project unless it batches |
| Show name? | confirm in intake | Record in taste.md |
| Each editor's software? | Whatever taste.md records; ask only for people not yet recorded | Premiere or Resolve: ProRes 4444. CapCut: confirm alpha import with a test file |
| Lower-third names and titles? | From the request, e.g. Jane Smith / Founder, Example Church. Guests from the request. | The user confirms spelling and wording; never a wrong title |
| Overlays for Shorts? | Only if an editor uses them | Adds 9x16 to formats, composed for the Shorts band |
| End-screen layout and length? | The channel's current end-screen template, 20 s | confirm in intake; those zones stay empty |
| Sting length and sound? | 4 s with a short punchy score | 3-6 s allowed |
| Sound on overlays? | Silent | A separate SFX WAV on request |

Never ask about resolution, frame rate, fonts or colours.

## Structure

### Lower third (6 s, alpha)

For lower thirds placed over a specific episode (transcript anchors, sequence timecodes, the plan rules), use playbooks/talking-head.md. This section is the reusable template.

| Time (s) | What |
|---|---|
| 0.000 | Fully transparent (frame 0) |
| 0.05-0.65 | In: the accent shape wipes in, the name rises on the `default` spring, the title follows 0.1 s later |
| 0.65-5.45 | Hold 4.8 s; nothing moves except an optional slow drift |
| 5.45-5.85 | Out: a fade and a short drift, about 0.4 s |
| 5.85-6.00 | Fully transparent, including the last frame (frame 179 of 180 at 29.97) |

- Start the entrance at least one frame (0.033 s) after 0 and finish the exit at least four frames before the end, so the motion-blur samples on the first and last frames stay empty.
- Sizes at 4K: name at least 96 px, title at least 60 px (the house-rule lower-third minimums, doubled).
- Sit inside the 16x9-4k safe rect, lower left unless the shot says otherwise.
- The shape sizes itself to the text, measured in the DOM. Test the longest name and title before batching.

### Batch lower thirds

The scene reads `Q.get('name')` and `Q.get('title')` (stage.js `Q`) and falls back to the longest pair for tests. One render per person:

```
python render.py final --query "name=Jane Smith" --query "title=Founder, Example Church" --tag jane-smith
python render.py final --query "name=Sam Lee" --query "title=Content Director, Example Church" --tag sam-lee
```

After the first render, list out/ and confirm the tagged alpha files exist under their own names (a later render must not overwrite an earlier one). Then run `python finalize.py --targets overlay`. If finalize.py does not carry tags yet, copy each tagged `.mov` and `.webm` pair to the project folder as `<base>-<tag>-alpha.mov` and `<base>-<tag>-alpha.webm`.

### Intro sting (3-6 s, no alpha, with audio)

At 120 BPM a 4 s sting is 2 bars.

| Time (s) | What |
|---|---|
| 0.0 | A strong frame 0: it cuts in straight after the cold-open hook, so nothing builds from black |
| 0.0-2.0 | The show name builds on the beat |
| 2.0 | The lockup lands on the bar-2 downbeat; the logo signs it |
| 2.0-4.0 | Hold, then a clean exit or a hard end the editor cuts on |

A 6 s sting is 3 bars with the lockup on the bar-3 downbeat (4.0 s).

### Chapter cards, stat callouts and quote cards

Starting points; confirm with the editor and record the agreed lengths in taste.md.

| Piece | dur | In | Hold | Out |
|---|---|---|---|---|
| Chapter card | 4 s | 0.5 s | at least 2.5 s | 0.4 s |
| Stat callout | 5 s | 0.6 s; a count-up ends on the true value | at least 3 s | 0.4 s |
| Quote card | the hold + 1 s | 0.5 s | the larger of 2.0 s and 0.5 s + words / 3 | 0.4 s |

Over footage they use `--alpha` and the overlay target; as full-frame cards they use the youtube target. A templated set batches through `--query` like lower thirds.

### End-screen background (no alpha)

- Full frame, 20 s by default (match the end-screen length the editor sets, 5-20 s).
- Calm motion and brand texture, with the show name or one short line at most.
- The end-screen element zones (videos, subscribe) stay as calm, empty fields for the whole piece. Draw the zones only in `?debug` to check them.
- Silent unless the user asks. Slow drifts can drop `subframes` to 4 to save 4K render time.

## Copy

- Names and titles: exact spelling, confirmed by the user, in sentence case or as the person writes it.
- Chapter titles: the script's words, said aloud at that moment, 6 words at most.
- Stats: sourced in docs/sources.md and said aloud as they appear.
- Quotes: verbatim from what was said in the episode, with the speaker's name.
- Follow the brand kit's copy rules (banned words, tone). No em dashes.

## Look

The kit is one system: every piece shares type, motion and accent, so the channel looks consistent.

| Style | Fit |
|---|---|
| Swiss Grid | A strong base for the system: lower thirds and chapter cards |
| Bold Minimal | A strong base: one accent shape and big, clean type |
| Editorial Kinetic | Quote cards and chapter cards with personality |
| Data Story | Stat callouts |
| Cinematic Title | An intro sting that wants weight |
| Retro Broadcast | Only when the show's identity calls for it |
| Native UI, Annotated Artifact | Inserts that quote a post, a page or a review; not the kit base |
| Scripture Light | Avoid on this channel |

- Style frames for this type: one lower third and one chapter card per direction, composited over a real frame of the footage (`python capture.py frames <recording> --every 5`).
- Over busy footage, contrast comes from a solid or semi-solid shape behind the text, never a drop shadow or a glow.

## Sound

- Intro sting: synth, punchy, -14 LUFS, true peak -1.0 dBTP. One hit on the lockup downbeat and a tail short enough for the editor to cut.
- Overlays ship silent; the editor's mix decides. A UI whoosh for lower thirds, if the user wants one, ships as a separate WAV.
- End-screen background: silent unless asked (the episode audio may run under it; confirm in intake).

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **Transparent ends.** `python render.py frame --t 0` and `--t 5.9726` (the last frame of a 6 s piece at 29.97). Then `python -c "from PIL import Image; import sys; print([Image.open(p).getchannel('A').getextrema() for p in sys.argv[1:]])" <first.png> <last.png>` must print `(0, 0)` twice.
2. **Alpha files.** ffprobe: the `.mov` is `prores` in `yuva444p10le`; the `.webm` is VP9 carrying alpha (an `alpha_mode` tag of 1 or a yuva pix_fmt). Frame rate exactly 30000/1001.
3. **Over real footage.** Composite stills onto a real frame from the footage (PIL) and read them at phone size: name and title legible, edges clean, no dark fringe.
4. **Longest name.** The longest name and title fit with no wrap or clip. Special characters (&, apostrophes, accents, any okina) render in the kit font, not a fallback, and survive the `--query` round trip.
5. **Timing.** `render.py strip --at 0.3` and `--at 5.6`: in about 0.6 s, out about 0.4 s, a 4-6 s hold between.
6. **Spoken match.** docs/shotlist.md pairs every chapter title, stat and quote with its script line. Each appears as it is said.
7. **End-screen zones** stay empty for the whole background.
8. **Editor import.** Before a batch, ask the user to have the editor import one file into their actual software. A file nobody can import isn't delivered.
9. **Silent pieces.** Overlays and silent backgrounds carry no audio by design. If `qa.py spec` fails only on a missing audio stream, record that in docs/qa_report.md and tell the user.

## Deliverables

| Target | Files (project folder) |
|---|---|
| overlay | `<base>-<fmt>-alpha.mov` (ProRes 4444), `<base>-<fmt>-alpha.webm` (VP9 with alpha) |
| youtube | `<base>-16x9.mp4` and `<base>-16x9-thumb.png` for the sting and the end-screen background (the deliverables README lists the exact names for 16x9-4k) |
| batch | one alpha pair per tag (Batch lower thirds) |

- Add a short "For editors" section to the deliverables README: which file each tool takes, the frame rate, and each piece's in, hold and out times.
- Record each editor's software and any agreed lengths in taste.md, and add the ledger.md row.

## Out of scope without the user's explicit yes

- Uploading to YouTube, editing end screens in YouTube Studio, or changing channel settings.
- Sending files to the editors, or posting them in Slack.
- Editing the episodes themselves; the editors cut them.
- Committing or pushing anything.
