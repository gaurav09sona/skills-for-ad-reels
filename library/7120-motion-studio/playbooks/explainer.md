# Playbook: Explainer

An animated explanation, from a 30 s Reel to 3 min, or a set of motion inserts for a talking-head YouTube video. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full. Pieces over 45 s, and flagship pieces, also follow references/long-form.md: the director's brief, the animation guide and chapters. Shorter pieces skip those three and build in scene.js like any other piece.

## Defaults

`new_project.py --type explainer` sets these (plan I7). Add `--vo` when a voice explains, which is most explainers.

| Setting | Default |
|---|---|
| dur | 60 s; `--dur 30` for a Reel. With a voice, script.json `end_hold` sets it from the voice |
| fps | 30 |
| formats | 16x9 (primary), 9x16. A Reel or Short puts 9x16 first: `--formats 9x16`, or `--formats 9x16,4x5` when it also runs as a Meta ad |
| subframes, shutter | 8, 0.5 centered |
| audio | synth, ambient: a placeholder bed until the chosen one exists (Sound below) |
| voice (`--vo`) | build/script.json for voice.py, build/audio/takes/, captions on at y 0.86 (the style follows the primary format: references/sound.md, Captions from the voice), an empty `vo_cues` |
| loudness | -14 LUFS, true peak -1.0 dBTP |
| deliver.targets | youtube, phone-preview, plus srt with `--vo`. A Reel adds `meta`: references/formats.md (What new_project.py sets per piece type) has the file names and the 4x5 + 9x16 pair rule |
| alpha, loop | no, no |
| Talking-head inserts | `--formats 16x9-4k` and `--fps` set to the footage's frame rate (29.97 is common); `--alpha` when the insert sits over the speaker |
| Project folder | Your own motion folder, e.g. `Motion\<slug>-<yyyy-mm>\` |

## What matters here

- **The speaker's own voice.** Drafts use their ElevenLabs clone, after `python voice.py estimate` and the user's yes on that number. The final is their own recorded take, which re-times the piece (`python voice.py take`). references/sound.md, Voice, has the whole path.
- **Captions burned in**, lit word by word from the voice, reading exactly what is said.
- **A bed that stays under the voice.** score.py ducks the music wherever the voice speaks.
- **The shape.** Hook, problem, a three-part explanation, proof, CTA.
- **Pacing before polish, and nothing below 8.** Watch your own animatic (`render.py draft`, in the clone voice) and fix pacing before any polish. The user sees the SKILL.md phase-8 draft only after every critique score reaches 8 (non-negotiable 8). Over 45 s, the director's brief comes first.
- **Inserts serve the script.** Talking-head inserts tie to script beats, and their on-screen text is spoken at that beat.
- **Brand rules hold.** On-screen copy follows the brand kit's rules and your own copy/voice skill if you have one. Proof numbers are sourced, no em dashes. Church pieces follow the voice rules in playbooks/sermon-bumper.md.

## Intake specifics

| Question | Pre-filled answer (Recommended) | Notes |
|---|---|---|
| The film in one line? | A logline drafted from the request | Heads the brief (the director's brief over 45 s) |
| Who is it for, and where will it run? | The brand's audience; YouTube 16:9 and 9:16 | Add 4x5 when it runs as a Meta ad (Feed is the primary placement) |
| Length? | 60 s | 30 s for a Reel, up to 3 min; the script decides. Over 45 s adds the long-form docs |
| Voice? | The speaker's clone for drafts, their recorded take for the final (taste.md) | Another speaker's piece uses their own clone. The credits are asked after the copy check, with `voice.py estimate` |
| Script? | Drafted from the request, through your own copy/voice skill if you have one | The user approves it before anything is voiced. It becomes the captions word for word |
| Proof? | A sourced number | |
| CTA and destination? | The matching landing page | confirm the URL |
| Inserts: which video and which beats? | The video's script | Which editor cuts it comes from taste.md |

Never ask about fonts, colours or specs.

## Workflow additions

On top of the SKILL.md phases. A voiced explainer follows the voice-led order in SKILL.md phase 4.

1. **Voice first.** Scaffold with `--vo`, put the approved script in build/script.json, run `python voice.py estimate`, ask the user, then `python voice.py clone --spend`. Anchor the section cues in `vo_cues` and run `python voice.py cues --write` before the shot list.
2. **Director's brief (over 45 s and flagship).** Copy templates/docs/director_brief.md into build/docs/ and fill it: the film in one line; references (what to keep, what to leave); tools and budget (ElevenLabs and vidIQ credits need a yes); the look; a beat sheet with timestamps and a payoff every 3-5 s; how text sits on screen; the gates; the critique loop; the deliverables.
3. **Animation guide (over 45 s and flagship).** Fill docs/animation_guide.md (from templates/docs) before any chapter code: type scale, spring preset per role, transitions, colour, and the caption band every composition keeps clear of. Every chapter follows it.
4. **Chapters as ES modules (over 45 s and flagship).** Follow references/long-form.md section 2: one module per chapter in build/chapters/ (`ch01-hook.js`, `ch02-problem.js` and so on). Each builds its DOM once under its own roots in `#art` and `#type`, exports `images` and a `draw(t)` in local chapter time, and hides itself outside its window. scene.js imports and dispatches them. Chapter times come from timeline cues, never from numbers inside a module. Hard cuts between chapters go in `timeline.cuts`.
5. **Animatic (your own gate).** Once every section is blocked (stills and rough motion), `python render.py draft` makes a half-size cut with the clone voice. Watch it yourself as the director and fix pacing before any polish. Log the call in docs/brief.md. It never goes to the user.
6. **Long pieces.** Over 90 s, chapters may go to parallel subagents (model: opus) once the animation guide exists. Each gets the guide, its chapter's shot list and its cues.
7. **Critique.** The contact sheet follows critique.md: a voiced explainer uses `render.py sheet --every 1.0` for the whole film, then per chapter. Add `python qa.py captions`. Loop until every score reaches 8.
8. **Draft to the user (SKILL.md phase 8).** Only now: send the draft in the clone voice with one question about pacing and sound, plus the script as plain text for the speaker's take.
9. **The speaker's take.** They send one clean take from a phone; save it to `<project>/build/audio/takes/`. Inside build/, run `python voice.py take audio/takes/<file>`, then, in this order, `python score.py build`, `python voice.py status` (nothing stale) and `python render.py check` (references/sound.md, The final). Their pacing moves every voice-led cue, so run a critique round on the moments that moved before the final.

## Structure

60 s at 100 BPM (the scaffold default): a bar is 2.4 s, so 25 bars. The voice leads; music-led cues sit on bars.

| Section | Time (s) | Bars | Job |
|---|---|---|---|
| Hook | 0-4.8 | 1-2 | The question or the problem in one line. It builds in from the first frames and is fully legible by about 1.0 s (house-rules.md, banned looks 3) |
| Problem | 4.8-14.4 | 3-6 | Why it matters, shown concretely |
| Part 1 | 14.4-26.4 | 7-11 | The first idea, with its own visual payoff |
| Part 2 | 26.4-38.4 | 12-16 | The second idea |
| Part 3 | 38.4-48 | 17-20 | The third idea |
| Proof | 48-52.8 | 21-22 | One sourced number or example |
| CTA | 52.8-60 | 23-25 | One action; the end card holds at least 2.5 s |

- Other lengths keep the proportions: hook about 8%, problem 16%, the three parts 56%, proof 8%, CTA 12%.
- A visual payoff every 3-5 s. A bed under the voice doesn't excuse dead time.
- Until the first clone exists, plan at about 150 words a minute (2.5 words a second). After that, the voice sets the cues through `vo_cues`.

### Voice timing

- voice.py gives every word a time (references/sound.md, Voice). Never measure phrases from the waveform, and never type a cue time for something the voice says.
- Name the script lines after the sections (`hook`, `problem`, `part1`, `part2`, `part3`, `proof`, `cta`) and anchor each section cue to its line in `vo_cues`: `"problem": "problem"`, `"cta": "cta-0.2"`. A visual hit on a word uses `line.wN` with a 2-frame lead (motion-craft.md, Word-synced motion).
- Set `end_hold` in script.json (at least 2.5 s, for the end card), so `dur` follows the voice on every take.
- Music-led cues sit on bars. `beats.py snap` skips the voice-led ones.

### Captions

- Engine captions from the voice: `captions.on` in timeline.json (references/sound.md, Captions from the voice). Never a hand-built caption list or a typed caption time.
- The style follows the primary format (references/sound.md, Captions from the voice).
- Lay out every section in `freeRoom()`, so the scene's own type stays clear of the caption band.
- The card rules are in references/house-rules.md (Captions), and `qa.py captions` checks them.

### Motion inserts for talking-head videos

- One short project per insert, named for its script beat (`insert-03-<beat-slug>`), scaffolded at 3840x2160 and the footage's frame rate (29.97 is common).
- Length: the spoken line plus 0.5 s of hold at the head and the tail, so the editor can trim.
- The on-screen words are the words the speaker says at that beat.
- Full-frame inserts use the youtube target; inserts over the speaker use `--alpha` and the overlay target. `audio.mode` none: the editor has the voice.
- Templated inserts (stat callouts, quote cards) batch like lower thirds: playbooks/youtube-kit.md.
- To lay overlays on the recorded episode itself, from an overlay plan the user approves, use playbooks/talking-head.md (`footage.py add`, one clip per overlay, timecoded for Premiere).

## Copy

- Script first, through your own copy/voice skill if you have one. The user approves it before anything is voiced.
- On-screen text is a subset of the spoken words. Never put a claim on screen that the voice doesn't make. `qa.py captions` WARNs when on-screen text isn't spoken within 1.5 s of coming to rest.
- Numbers are sourced in docs/sources.md.
- When the take changes a line on purpose, edit script.json to match and run `voice.py take` again (free), so the captions read what was said.

## Look

One style carries the whole film; chapters vary technique, never style.

| Style | Use it when |
|---|---|
| Data Story | The explanation turns on numbers or a before and after |
| Swiss Grid | A process, a system or a list of steps |
| Paper and Collage | A warm, human story; ministry examples |
| Editorial Kinetic | The voice carries it and type is the visual |
| UI Morph | A product walkthrough with real captured UI |
| Map and Place | Local search, geography, "near me" |
| Annotated Artifact | A teardown or review of a real page or document |
| Bold Minimal | A short explainer with one idea per beat |

Real sources only: captured UI, real photos, the real logo. No AI imagery standing in for real people.

## Sound

The voice leads and the bed sits under it. Which bed: references/sound.md (Which bed).

- The scaffold's synth ambient is a placeholder until the chosen bed exists. Your own animatic may run on it; the phase-8 draft carries the chosen bed.
- score.py's voice bus ducks the music by `audio.voiceover.duck_db` (-10 dB by default) wherever the voice speaks. There is no manual mix: every `python score.py build` holds the voice, the ducked bed and the SFX, mastered to -14 LUFS.
- Rebuild the score after every new voice or take. `render.py check` FAILs until you do.
- SFX sparingly: 12-20 dB under the music, on visual events only, never over a key word.
- You can't hear the mix. Ask the user about voice clarity and bed level in the draft message.

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **Gates kept.** Your animatic reviewed before polish (logged in docs/brief.md), and the draft sent to the user only after every critique score reached 8.
2. **Captions.** `python qa.py captions` (also part of `qa.py all`): the card rules, every word lit within a frame of its start, on-screen text spoken at its beat.
3. **The take matches the script.** `voice.py take` prints the match rate (thresholds: references/sound.md, The final). Read any unmatched words: when the speaker changed a line on purpose, edit script.json to what they said and run take again, so the captions read their words.
4. **Payoff rhythm.** In the contact sheet (critique.md's rule; `--every 1.0` for a voiced explainer), a new visual payoff at least every 5 s.
5. **Chapter seams** (chaptered pieces). `render.py strip --at <each cut>`: no pop, no blur across the cut, nothing left behind.
6. **Determinism across chapters.** `python qa.py determinism --t` with one time from each chapter.
7. **Loudness.** `python qa.py loudness audio/score.wav`: -14 LUFS within 0.5 LU, true peak within the ceiling.
8. **Inserts.** ffprobe shows 3840x2160 at the footage's frame rate; the on-screen words match the script line; overlay inserts pass the alpha checks in playbooks/youtube-kit.md.

## Deliverables

| Target | Files (project folder) |
|---|---|
| youtube | `<base>-16x9.mp4`, `<base>-16x9-thumb.png` |
| meta | the story and feed files named in references/formats.md |
| srt | `<base>-<fmt>.srt` for each format, from the voice's caption cards |
| phone-preview | `<base>-<fmt>-phone-preview.mp4` |
| Uncaptioned master (when an editor needs one) | references/sound.md (Captions from the voice) |
| Inserts | per insert project: the youtube file (full frame) or `<base>-<fmt>-alpha.mov` and `.webm` (overlay); the deliverables README lists the exact names |

build/script.json, build/audio/vo/ (the voice and the clone cache) and build/audio/takes/ stay in build/ for re-cuts. Add the ledger.md row at delivery.

## Out of scope without the user's explicit yes

- Spending ElevenLabs or vidIQ credits (voice, music or effects).
- Any voice but the speaker's own: their clone for drafts, their take for the final. Never imitate anyone else's voice, and no AI imagery in place of real people.
- Uploading to YouTube or Meta, or creating ads.
- Sending files to the editors or posting them in Slack.
- Committing or pushing anything.
