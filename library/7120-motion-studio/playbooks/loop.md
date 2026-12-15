# Playbook: Loop

Seamless loops: landing-page hero loops, lobby and kiosk screens, worship motion backgrounds and social loops. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full.

## Defaults

`new_project.py --type loop` sets these (plan I7).

| Setting | Default |
|---|---|
| dur | 8 s |
| fps | 30 |
| formats | 16x9 |
| subframes, shutter | 8, 0.5 centered (slow loops are fine at 4) |
| audio | none (the -14 LUFS target applies only if sound is added) |
| deliver.targets | web |
| alpha | no |
| loop | yes: the renderer wraps sub-frame times into [0, dur) (the math of `loopT`), so motion blur crosses the seam |
| Project folder | Your own motion folder, e.g. `Motion/<slug>-<yyyy-mm>/` |

## What matters here

- **Every motion is periodic,** with a period that divides dur exactly.
- **Time-based sequencing uses `loopT(t, dur)`.**
- **The last frame flows into the first** exactly as any frame flows into the next: position and velocity both match across the seam. `python qa.py loop` proves it.
- **Web delivery is small:** a muted MP4, a WebM and a poster JPG.
- **Worship backgrounds** are very slow (10-20 s periods), low contrast and carry no text.
- **Nothing behind text fights readability.**
- **No flashing more than 3 times per second** (WCAG 2.3.1).

## Intake specifics

| Question | Pre-filled answer (Recommended) | Notes |
|---|---|---|
| Where does it play? | From the request | Landing-page hero, lobby or kiosk screen, worship background, or social |
| Screen size, orientation and player? | Web: the hero size from `capture.py site <url>`. Church screens: confirm in intake (resolution, orientation, presentation software). | Kiosks may be portrait. Record the answers in taste.md. |
| What sits on top, and where? | Worship: lyrics (position: confirm in intake). Landing page: the page headline, located from the capture. | That zone stays calm and low contrast |
| Length and periods? | Hero 8 s. Worship 20 s with 10 s and 20 s periods. Social UI loop 16 s (8 bars at 120 BPM). | dur is a common multiple of every period |
| Sound? | None | A social loop may take an ambient bed |
| File size budget? | As small as the look allows; confirm in intake whether the page has a budget | Report sizes at delivery |

Never ask about fonts, colours or codecs.

## Seam rules: loop by construction

- **Periodic primitives.** Drive motion with sin and cos of `2*pi*k*t/dur`, k an integer. Organic drift is a sum of two or three such terms with phases drawn once from `rng(seed)`.
- **Drifts.** A linear drift moves a whole number of pattern tiles per loop.
- **Rotation.** The angle is `360 * k * t / dur` degrees, k an integer.
- **Noise.** `noise1` does not wrap on its own. Drive looping motion with a sum of sines whose periods divide dur, or crossfade two noise windows as in references/motion-craft.md section 9.
- **Grain and per-frame variation.** Seed by frame index modulo the frame count: `hash1(frameOf(t), seed)`. stage.js `frameOf` already wraps the index when `loop` is true.
- **Events.** A spring event (a card arriving, a UI state change) settles fully before the seam, and the state at dur equals the state at 0. Leave at least `settleTime(preset, 0.001)` between the last event's release and dur.
- **Cursor loops.** The cursor ends where it started, at rest, or travels through the seam on a periodic path: position and velocity match.
- **Beat grids.** Start on a downbeat and make dur a whole number of bars.
- **No duplicate frame.** seek(dur) equals seek(0), so frame N-1 is one step before frame 0. Never make frame N-1 identical to frame 0: the same picture twice at the seam is a stutter.

## Structure

### Landing-page hero (8 s, 16x9, plus a mobile format if the page needs one)

| Layer | Period | Cycles per loop |
|---|---|---|
| Background field drift | 8 s | 1 |
| Mid layer (shapes or captured UI) | 4 s | 2 |
| Accent (a pulse or a highlight sweep) | 2 s | 4, one per bar at 120 BPM |

- Keep the headline zone calm. If no text sits over the video, the loop may carry one short line of its own, held by the house rules every cycle.
- A mobile cut is composed for its own frame with `pick()`, never cropped.

### Worship background (20 s, no text)

| Layer | Period | Cycles per loop |
|---|---|---|
| Base colour field | 20 s | 1 |
| Light or texture drift | 10 s | 2 |
| Secondary drift | 20 s | 1, phase-shifted |

- Low contrast. Lyrics are usually white: every pixel where lyrics can sit stays at or below relative luminance 0.18, which keeps white text at 4.5:1 or better. For dark lyrics, invert the test.
- The banned list still holds: no embers, bokeh orbs, lens flares or particle bursts.
- Other periods need dur at a common multiple: 12 s and 20 s periods give a 60 s loop.

### Lobby and kiosk screen

- Text is allowed, one thing to read at a time, with church hold times every cycle (house-rules.md). dur is at least the sum of every card's entrance, hold and exit.
- Orientation and resolution come from intake. A portrait kiosk gets its own composition.

### Social loop (UI morph, 16 s)

- 120 BPM, 8 bars (32 beats), something on every beat, 8-12 UI states, starting on a downbeat.
- One container never cuts; a cursor drives every change; the last frame flows into the first with cursor position and velocity matched.
- Formats 9x16 and 4x5 with their safe zones. Frame 0 is complete, since it is also the thumbnail. Social rules apply (playbooks/meta-ad.md).

## Copy

- Worship backgrounds: no text.
- Hero loops: usually none; the page carries the words.
- Kiosk and social loops: the brand kit's voice rules (playbooks/meta-ad.md for ad-style copy, playbooks/sermon-bumper.md for church pieces). No em dashes.

## Look

| Use | Styles that fit |
|---|---|
| Worship background | Scripture Light (light and haze, no words), Cinematic Title textures, Paper and Collage, Bold Minimal |
| Landing-page hero | UI Morph, Native UI, Swiss Grid, Data Story, Map and Place |
| Lobby and kiosk | Bold Minimal, Swiss Grid, Editorial Kinetic |
| Social loop | UI Morph, Native UI, Annotated Artifact |

- Kit colours. Worship backgrounds use the church brand's palette, or the current series' palette and accent, at low contrast.
- Grain doesn't compress, so it bloats web files. Keep it out of hero loops or keep it faint.

## Sound

- `audio.mode` none by default; web and screen loops ship muted.
- A social loop with sound: `style` ambient, dur a whole number of bars, -14 LUFS. score.py crossfades the tail into the head when `loop` is true.

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **Seam.** `python qa.py loop` passes. With a final present it also builds out/loop_check_<fmt>.mp4.
2. **Seam strips.** `python render.py strip --at <dur - 0.2>` and `--at 0`: motion steps across the seam like anywhere else, with no jump, no hold and no stutter.
3. **Periods.** docs/shotlist.md lists every animated layer with its period; dur divided by each period is a whole number.
4. **Flashes.** `python qa.py flash all`: no more than 3 flashes in any second.
5. **Readability zone.** In stills across the loop, measure the brightest pixel in the text zone. Worship: relative luminance 0.18 or lower under white lyrics. Hero: the page headline keeps 4.5:1.
6. **Size.** Report each web file's size. If one is heavy, shorten dur, cut grain or slow the motion before raising CRF.
7. **Banding.** Slow gradients can band at CRF 20. Check the web MP4 at full size; if it bands, add faint grain or also deliver the screen master (below).
8. **Silent files.** With `audio.mode` none the files carry no audio stream by design. If `qa.py spec` fails only on that, record it in docs/qa_report.md and tell the user.

## Deliverables

| Target | Files (project folder) |
|---|---|
| web | `<base>-<fmt>-web.mp4` (muted, CRF 20), `<base>-<fmt>-web.webm` (VP9, muted), `<base>-<fmt>-poster.jpg` |
| Church screens | Also copy `build/out/video_<fmt>.mp4` (CRF 14, silent) to `<base>-<fmt>-screen.mp4` for the presentation software |

- `poster_t` is a representative frame, never mid-transition.
- Tell the user the loop length and each file's size. Add the ledger.md row.

## Out of scope without the user's explicit yes

- Putting the loop on a website or any other site: editing it, committing, pushing or deploying.
- Loading it into the church's presentation software or a kiosk player.
- Posting a social loop.
- Committing or pushing anything.
