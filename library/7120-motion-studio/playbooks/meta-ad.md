# Playbook: Meta ad

Paid video for Facebook and Instagram, made for pastors and church leaders. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full; this file adds what is specific to Meta ads.

## Defaults

`new_project.py --type meta-ad` sets these (plan I7). Override with `--dur`, `--formats`, `--fps`, `--basename` or in timeline.json.

| Setting | Default |
|---|---|
| dur | 15 s (Meta cuts run 15-30 s) |
| fps | 30 |
| formats | 4x5 (primary, Feed), 9x16 (Reels and Stories) |
| subframes, shutter | 8, 0.5 centered |
| poster_t | 1.5 s, clamped inside the film. The hook has built in by then, so this finished frame is the Feed thumbnail. |
| audio | ElevenLabs music as `track` mode, plus ElevenLabs sfx files. Ask the user before spending credits. vidIQ music is the fallback; synth punchy is a last resort, flagged to the user. The scaffold leaves `synth`/`punchy` in place as a placeholder until the track exists. |
| loudness | -14 LUFS, true peak -1.0 dBTP |
| deliver.targets | meta, phone-preview |
| alpha, loop | no, no |
| Video spec | H.264, 30 fps, yuv420p, BT.709; AAC 192 kb/s, 48 kHz stereo |
| deliver.basename | `<funnel>-<concept>`, e.g. `tofu-checklist` |
| Project folder | Your own ads folder, e.g. `Videos/<slug>-<yyyy-mm>/` |

## What matters here

- **Audience.** The audience the brand kit serves. Frame the problem, the copy and the example church for that audience, never a smaller or weaker version of it.
- **Feed first.** Facebook Feed usually carries most impressions, and many viewers are older. So 4:5 is the primary cut, every text card holds at least 2 s, and headlines run 88-128 px on the 1080-wide frame.
- **Muted.** Feed autoplays without sound. Every word lives on screen and the story works with sound off. Sound is a bonus, never the carrier.
- **Hook in 2 s.** The hook builds in fast and is fully legible by about 1.0-1.3 s: a short audience eyebrow first, then the problem word by word on springs, with the artifact or UI rising in. Something is on screen within 0.15 s of frame 0. Never a slow fade up from black, and never finished text already sitting there at frame 0: the opening text comes in animated. The Feed thumbnail comes from `poster_t`, a finished frame, never from frame 0.
- **Native beats polished.** Native, "ugly" formats tend to beat polished brand graphics, chat-style ads tend to do better, and faces get noticed more. Default to artifact, UI-screenshot and native looks. No logo lead, no brand frame at the start. The logo signs the end card.
- **Andromeda.** Meta's Andromeda system groups look-alike ads, so every variant needs a genuinely different concept and look. Check ledger.md. A recolour, a new headline on the same layout, or the same artifact with new numbers is the same ad to Meta.
- **Brand on what the brand says.** Your own text uses the kit in brands/<your-brand>/tokens.json: its display and body fonts, its one accent, and the kit's default dark canvas (taste.md may keep the dark canvas open, so it is asked once: Intake specifics). Example client content (a fictional church homepage, a church's post) keeps its own client brand.
- **Fictional churches stay fictional.** A fictional church domain must not resolve to a real site. Pick a name that does not resolve (a name like gracehillchurch.org may be real) and check it in QA step 7.
- **Proven.** An Annotated Artifact ad sets the bar: 15 s, 4:5 + 9:16, 120 BPM, the logo bug drops on the 11.5 s downbeat, a one-line payoff end card with a short CTA. A new variant never clones its look.

### Safe zones

| Format | Key content (text, logo, faces, CTA) | Check |
|---|---|---|
| 9x16 (1080x1920) | Inside x 65-1015, y 269-1248, the Reels band. Fill the band: no wasted space. Only decoration sits outside. | `python qa.py safezone --fmt 9x16` |
| 4x5 (1080x1350) | Logo, headline and faces inside the centre 1080x1080 (y 135-1215), because some placements crop to square. Backgrounds fill the full frame. | `python qa.py safezone --fmt 4x5` |

## Intake specifics

Pre-fill from the request, the offer's memory notes and ledger.md, then ask only what is still open (references/intake.md, two rounds at most).

| Question | Pre-filled answer (Recommended) | Why it matters |
|---|---|---|
| Which offer and landing page? | The offer in the request. | The end card and CTA point there. |
| Funnel stage and concept name? | `tofu` plus a one-word concept, like `tofu-checklist` | Becomes deliver.basename and every file name. |
| Which concept? | Two or three genuinely different concepts, none close to the last three meta-ad rows in ledger.md | Andromeda groups look-alikes. |
| End card line and CTA? | Drafted from the offer, through your own copy/voice skill if you have one | A short payoff line plus a CTA. |
| Show the call length? | No | Only when the booking event length matches the landing page (confirm in intake). |
| A real face? | No; an artifact or UI look | Faces get noticed more, but only real photos or footage with permission. Never AI faces. |
| Length? | 15 s | 20-30 s only when the story needs the time. |
| How many variants? | One concept in both formats | Each extra variant is a new concept and look, never a recolour. |
| Dark canvas? (only while taste.md lists it as Open) | The brand kit's default dark canvas, or its ink colour | taste.md keeps it open. Ask once, then record the answer in taste.md. |

Apart from the dark canvas question above, never ask about colours, fonts, the logo, the audience age mix, formats, safe zones or specs. brands/<your-brand>/tokens.json, this playbook and formats.json answer them.

## Structure

Grid: 120 BPM, 4/4, `beat_offset` 1.5. A beat is 0.5 s and a bar 2.0 s, so 15 s is 7.5 bars: a 1.5 s pickup (the film opens on beat 2 of a bar), then bars at 1.5 + 2k s.

| Time (s) | Grid | Beat | On screen | Cue |
|---|---|---|---|---|
| 0.0 | pickup, beat 2 | Hook build | The hook builds in: the audience eyebrow first (a mark on screen by 0.15 s), then the problem word by word on springs, with the artifact or UI rising in. Fully legible by about 1.0-1.3 s. | `hook` |
| 0.5 | pickup, beat 3 | Hook build | The last headline words land and the artifact settles. Nothing else to read. | |
| 1.5 | bar 1 | Hook hit | The finished hook is the thumbnail frame (`poster_t`). A second move lands on the downbeat. The hook line stays up. | `hook_hit` |
| 3.5 | bar 2 | Turn | The mechanism: what is wrong, or what is possible | `turn` |
| 5.5 | bar 3 | Build | The next new thing. Never 4 s without one. | `build` |
| 7.5 | bar 4 | Offer | What they get, made concrete on the artifact | `offer` |
| 9.5 | bar 5 | Gather | The frame gathers toward the logo; the riser starts | `gather` |
| 11.5 | bar 6 | Logo | The logo lands on the downbeat and signs the end card | `logo` |
| 11.75 | half-beat after | End card | The headline rises in | `end_card` |
| 12.0 | bar 6, beat 2 | CTA | The CTA lands, fully legible by 12.5 and held 2.5 s | `cta` |
| 13.5 | bar 7 | Accent | One small accent on the CTA. Nothing new to read. | `accent` |
| 15.0 | bar 7, beat 4 | End | | |

- Something new on screen every 2-4 s. One focal point per moment, one line animating at a time.
- `end_card` sits on a half-beat on purpose. If you run `beats.py snap`, use `--to half`.
- Holds count from full legibility: the larger of 2.0 s and 0.5 s + words / 3 (house-rules.md). A 2 s card fits 4 words. The hook is fully legible from about 1.0-1.3 s, so it holds about 2.2-2.5 s to the turn at 3.5 s. That fits 5 words including the eyebrow (6 if it is legible by 1.0 s). A hook of 6 to 8 words needs the turn a bar later, at 5.5 s, with something new landing at 3.5 s so the middle never goes dead.
- Longer ads: keep the hook shape and the last 3.5 s; add 2-bar beats in the middle. The scaffold already puts a downbeat 3.5 s before the end for the logo at any length: `beat_offset = (dur - 3.5) mod 2` (15 s gives 1.5; 20 s and 30 s give 0.5), with cues `logo` at dur - 3.5 and `end_card` a half-beat later. poster_t defaults to 1.5 s (clamped inside the film): the hook has built in by then, and that finished frame is the Feed thumbnail.
- 9x16 plays the same timeline, recomposed with `pick()`: larger type, the artifact framed for the band. Never a crop of the 4:5.
- `poster_t`: a finished frame, never one mid-entrance. The scaffold sets 1.5 s: the hook is fully built and legible, and the hit has not moved anything yet. finalize builds each `-thumb.png` from it. If you retime the hook, keep `poster_t` at least 0.2 s after its last element settles.

## Copy

- Every on-screen line goes through your own copy/voice skill if you have one, then the copy check in references/intake.md (word counts and hold times).
- Hook: a short audience eyebrow then the problem, sentence case, 8 words at most in total. Five words or fewer keeps the turn at 3.5 s; a longer hook pushes it to 5.5 s (see Structure).
- Middle cards: 4 words at most per 2 s card.
- End card: a headline of 5 words at most and a CTA of 4 words at most.
- Proof: only sourced numbers, from the brand kit or the user.
- Use the brand name as the kit spells it. Typographic apostrophes on screen (church's with a curly apostrophe).
- Never: em dashes, small-church framing, any word the brand kit bans, or a call length that does not match the booking event and landing page.
- The ad's primary text and headline fields are outside this playbook. If the user asks for them, write them with your own copy/voice skill if you have one.

## Look

Pick two contrasting styles from references/styles.md for the style frames. Native looks lead.

| Style | Fit | Use it when |
|---|---|---|
| Annotated Artifact | First choice, proven | A real-looking document or homepage gets marked up, graded, stamped or circled |
| Native UI | First choice | A chat thread, notes list, inbox or search result tells the story |
| Paper and Collage | Strong | Printouts, sticky notes, cut paper: tactile and unpolished |
| Data Story | Good | The offer turns on one number: a score, a count, a before and after |
| Map and Place | Good | Local search and "near me" offers: a map, pins, the town's results |
| UI Morph | Good | A product moment told by one morphing container and a cursor |
| Editorial Kinetic | With care | Type-led hooks; it drifts toward polished |
| Swiss Grid, Bold Minimal | End card only | Too polished to lead a Meta ad |
| Cinematic Title, Scripture Light, Retro Broadcast | Avoid | Church-room or novelty looks; only with a clear concept reason |

- The logo is the real file from the kit, or vectors from tools/logo_vectors.py when the bug shapes must move. It never leads.
- One accent: the brand accent on your own text. Client content keeps the client's colours.

## Sound

- The picture carries the story. Read it muted before you tune the mix.
- Music comes from ElevenLabs, not the synth (the synthesized punchy score sounds cheap). Ask the user first, because every call spends credits. Then `python elevenlabs.py music "<prompt>" --dur <dur + 2>` inside build/, set `audio.mode` to `track` with `stretch_to_bpm` true and `bpm` 120, and run `python beats.py analyze audio/<file> --write`. references/sound.md has the prompt recipe. A 120.25 BPM track is stretched to 120 the same way.
- Effects are real-sounding ElevenLabs files, not synth hits: `python elevenlabs.py sfx "<prompt>" --dur 0.6 --out audio/sfx/<name>.mp3`, then a timeline sfx entry `{"t", "file", "anchor"?, "gain_db"?, "pan"?}` at the frame of the visual event. One file per distinct sound, reused for repeats.
- SFX belong to visual events, 12-20 dB under the music: a pen scribble for marks, a click or tap for taps, a soft pop for small arrivals, a whoosh for big moves, a riser that ends on the logo downbeat (set `anchor` to the riser file's length so its end lands on t), a thump or impact under the logo, a shimmer on the final accent. The synth names (`scribble`, `click`, `tick`, `pop`, `whoosh`, `riser`, `thump`, `impact`, `shimmer`) are the fallback vocabulary.
- Fallbacks, in order: vidIQ music (25 credits a track, the user's yes first), then the synthesized `punchy` style, which is a last resort. If a social piece ships on synth punchy, say so at the top of the delivery message, because it sounds cheap next to a real track.
- Mix: 120 BPM, -14 LUFS, true peak -1.0 dBTP (references/sound.md).

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **Muted read.** Read the phone sheet (`render.py phone`) as a viewer in your audience with the sound off. The story and the action must come through from the words alone.
2. **Thumbnail frame and the build-in.** `render.py stills --t <poster_t>` in both formats: the hook fully built, readable, the eyebrow visible, nothing half-entered. Then `render.py stills --t 0.15` and a `render.py sheet --every 0.25 --scale 0.2 --cols 9` (its first row is the first two seconds): frame 0 is not empty for more than 0.15 s, the build-in is clean, and the hook is fully legible by about 1.3 s.
3. **Holds.** docs/shotlist.md lists every text card with words, settle time and hold. Every card meets its formula and 2 s; the end card holds at least 2.5 s.
4. **Sizes.** In a full-size still: headlines 88-128 px on the 1080 width; anything that must be read at least 42 px; nothing under 28 px.
5. **Safe zones.** `qa.py safezone --fmt 9x16` and `--fmt 4x5` both exit 0. Then look at the 9x16 stills: the band is full, not shrunk.
6. **Copy scan.** Search scene.js and docs/shotlist.md for the brand kit's banned words, unverified call lengths and em dashes. Zero hits.
7. **Fictional domains.** `nslookup <domain>` returns no address for every fictional church domain on screen.
8. **Andromeda.** Put the hook still beside the hook stills of the last three meta-ad rows in ledger.md. If a stranger would call them the same ad, change the concept, not the colours.
9. **Thumbnails.** Open each `-thumb.png`: legible, on message, no half-entered type.

## Deliverables

`python finalize.py` (targets meta and phone-preview) writes into the project folder:

| File | What |
|---|---|
| `<base>-feed-v<N>.mp4` + `-thumb.png` | 4x5 Feed cut |
| `<base>-story-v<N>.mp4` + `-thumb.png` | 9x16 Reels and Stories cut |
| `<base>-square-v<N>.mp4` + `-thumb.png` | Only when 1x1 is in formats |
| `<base>-4x5-phone-preview.mp4`, `<base>-9x16-phone-preview.mp4` | Small previews for your phone |
| `README.md` | File list, specs, re-render commands |

N is `deliver.version`. Names follow the `[funnel]-[concept]-[feed|story]-[v#]` pattern (match your brand's Meta spec), so `tofu-checklist` gives `tofu-checklist-feed-v1.mp4`. Bump the version for any revision after the user has the files; never overwrite a version they already have.

Then add the ledger.md row (concept, style, accent use, hook line) so the next variant can steer away from it.

## Out of scope without the user's explicit yes

- Uploading videos to Meta, or creating or changing ads, ad sets, campaigns, audiences or budgets.
- Committing or pushing anything.
- Posting the files to Slack or emailing them.
- Spending vidIQ or ElevenLabs credits (music, effects or voice).
- Showing a real church's site, name or people in an ad. Fictional examples are the default.
