# Playbook: Talking head

Motion graphics over filmed footage: an editor's export of a host, a guest or a pastor speaking. Overlays and captions come from code and sit on the footage the editor already cut. Two jobs share one lane: a long-form YouTube or podcast episode gets overlay clips the editor drops on a track, and a 9:16 sermon clip or Reel comes back as a finished MP4 with captions and graphics. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full; this file adds what changes when the program is footage, not a scene.

## Defaults

`new_project.py --type talking-head` sets these (plan I7). `python footage.py add <video>` then overrides fps, dur, format, audio and targets from the editor's export, so these are the starting values only.

| Setting | Default |
|---|---|
| dur | 60 s (footage.py add sets it from the export) |
| fps | 29.97 (the footage's rate; footage.py add copies it) |
| formats | 9x16 (footage.py add sets it: 1080x1920 gives `9x16`; 1920x1080 or 3840x2160 gives `16x9`, or `16x9-4k` with `--overlay-res 4k`) |
| subframes, shutter | 4, 0.5 centered |
| audio | none until footage.py add; then `voice` mode on the footage audio |
| loudness | -14 LUFS, true peak -1.0 dBTP |
| deliver.targets | composite, srt (long-form: overlays, srt) |
| alpha, loop | alpha on, loop no (the type is transparent without `--alpha`) |
| cues, poster | `hook` 0.0; poster at half the clip |
| Project folder | Your own motion folder, e.g. `Motion/<slug>/`; sermon clips can sit under the series, e.g. `<Series>/clips/<slug>/` |

The footage stays where the editor exported it. footage.py add records its path, size and the sha256 of its first 64 MB, and never copies it.

## What matters here

- **The face is the show.** Overlays earn their place. Two to seven a minute, nothing before 1.0 s, nothing over a story, a confession or a prayer.
- **Say it, show it.** An overlay shows words the speaker says at that moment (taste.md). No claim appears on screen that the speaker doesn't make.
- **Frame for frame.** The piece keeps the footage's frame rate, drop-frame timecode included, so overlays land where the plan put them in the editor's sequence.
- **The editors.** Your editors' tool sets the overlay format; this lane assumes Premiere Pro (record it in taste.md). Overlay clips are ProRes 4444 with alpha.
- **Approve the plan, then build.** The user sees the overlay plan and the free-space picture before one overlay is built.
- **Real words, real numbers.** A stat on screen is a stat the speaker says, sourced in docs/sources.md.

## Intake specifics

Pre-fill from the request, taste.md and ledger.md, then ask only what is open (references/intake.md). Scaffold with the series guessed from the request and confirm it in the intake. If the user names another series, move the project folder before the first render: the footage path is absolute and everything else is relative.

| Question | Pre-filled answer (Recommended) | Notes |
|---|---|---|
| The editor's export path? | The path in the request; otherwise ask, before anything else | footage.py add records it in place, and it runs before the rest of the intake |
| Long-form or a 9:16 clip? | From the request: a full episode is long-form, a sermon clip or a Reel is 9:16 | The footage's size confirms it |
| Who speaks? | From the request, the file name and the transcript footage.py inspect already wrote (silent prep, below) | Decides the brand, the lower-third name and the caption spelling |
| The series or episode? | From the request, the folder or the transcript | Names the project folder and the file base |
| Export settings, when the editor hasn't sent one yet | H.264 or ProRes; the sequence's own frame rate (29.97 is common for camera recordings); the sequence start timecode (Premiere's default is 00:00:00;00, and 01:00:00;00 is common) | Send this to the user for the editor, never to the editor yourself |
| Which graphics? | The user's words ("a couple of graphics") set a starting count; the plan decides the rest | The plan rules below cap it |
| Captions? | 9:16 yes, punch style, between the graphic and the speaker. Long-form no: the `.srt` ships | |

These questions replace Round 1 of references/intake.md: where the piece runs, the CTA, the audience and the length do not apply to a footage piece. Look and sound are decided after the plan is approved, at the style frames, and sound defaults to the footage audio with no music.

Never ask about anything footage.py reads from the file: size, frame rate, duration, audio, timecode (read from the file; ask the editor only when there is no file yet, which is the export-settings row). Never ask for a transcript: footage.py inspect makes it.

## Workflow additions

The order differs from the other types, so read it once:

1. Phase 0 sets up (`--type talking-head`, no `--vo`).
2. **Footage first, as silent prep before the intake.** `footage.py add` and `inspect` (below) run before any question, because the transcript answers who speaks and which series.
3. Phase 1, the intake, asks only what is still open.
4. **The overlay plan and the user's approval** (phase 5, below) come next, before any style frame.
5. **Style frames after the approved plan**, as two looks for the approved treatments (a panel, a stat, a lower third as the plan has them), not a hook frame and an end card (phase 3).
6. Phases 6 to 10 build, critique, send a draft, run QA and deliver.

**Footage first.** Inside build/:

```
python footage.py add "<export path>" [--name main] [--overlay-res 4k]
python footage.py inspect
```

- `add` probes the export and sets the timeline from it: fps, dur, format, `alpha: true`, the audio and the delivery targets. A 9:16 piece gets the footage audio extracted to `audio/footage_<name>.wav` as `audio.voiceover`. It warns when the export has no timecode tag (timecodes then start at 00:00:00;00 at 29.97 or 59.94, or 00:00:00:00 at any other rate).
- `inspect` runs four steps: the transcript (faster-whisper small.en, offline), the hard cuts, the free-space grid and the contact sheet. It writes `docs/footage.md`, `out/footage_free.png` and `out/footage_sheet.png`. Read docs/footage.md and look at both PNGs. The transcript names every sentence (`s014`) and every word (`s014.w3`) for the plan to anchor to.
- Footage transcripts come from footage.py inspect, never from `voice.py take`. take is for the speaker's phone re-record of a script: it re-times a piece to a new read, silences everything outside the read and denoises. Run on a sermon clip it would shift the first word and silence the rest. There is no voice.py estimate, clone or take in this lane, and no spend to ask about.
- `inspect` also writes the caption cards and sets the captions (9:16: punch style at y 0.6; long-form: off), so no `voice.py cards --write` is needed. Both get `plate: true`: each card sits on a solid rounded backing in the brand's ink at 85%, because white words straight on footage fail `qa.py text` over a wall, a window or a white shirt, and contrast comes from a shape, never a shadow. Keep it on. Run `python voice.py cards --write` only after you edit the captions settings in timeline.json.
- Proper names and verse references are where small.en slips, and no in-engine fix exists yet (a known limitation). Check docs/footage.md, write the overlay `line` as the words were heard (plan-check matches the transcript), and tell the user which caption words are wrong when you send the draft. Whisper mishears names, verse references and non-English words. Never ship a final with a wrong name in the burned-in captions without the user's yes.
- When the editor re-exports, run `footage.py add` again with the same name, then `inspect`. It keeps the free-space pick only when the file is byte-identical in its first 64 MB.
- A second clip under another `--name` (a B-roll export, a second camera) is only recorded in `footage.<name>`: the piece's fps, length, format, audio and targets keep following the primary footage (`main`, or the one the transcript came from).

**Phase 5 is the overlay plan**, and it has a gate.

1. Draft `timeline.overlays` from the transcript (the rules are under Structure). Each entry: `id` (lowercase letters, digits, `_`), `in` and `out` (seconds of footage time), `treatment`, `line` (the spoken words it shows), `reason`, optional `track` (default `V2`), `anchor_in`, `emotional`, `enter`, `exit`.
2. `python footage.py plan --write` moves every overlay that has an `anchor_in` so its entrance lands two frames before the anchor word, prints each move, saves timeline.json and writes `docs/overlay_plan.md`. Without `--write` it changes nothing.
3. `python footage.py plan-check` runs the rules (density, a clear hook, holds, face time, lengths, one overlay per track, spoken lines). It exits 1 on any FAIL. Fix the plan and run it again until it passes.
4. Send `docs/overlay_plan.md` and `out/footage_free.png` with SendUserFile, then ask ONE AskUserQuestion: approve, change rows, or adjust the density. Nothing is built until the user approves. Autopilot skips the gate.

Phase 4 is short: the footage audio is the program (Sound).

**Seeing the piece over the footage.** `render.py stills`, `sheet` and `phone` show the transparent layer only, over a checkerboard. Two routes put the footage underneath.

*Style frames (cheap, nothing at the project top).* For each look, render the settled frame of each approved treatment as a still, then composite it over the footage frame at the same time. Inside build/:

```
python render.py stills --t <t> --fmt 9x16
ffmpeg -ss <t> -i "<export>" -i out/stills/9x16_<t as NN.NN>.png -filter_complex "[0:v]scale=1080:1920,setsar=1[bg];[bg][1:v]overlay=format=auto" -frames:v 1 -update 1 out/look_a_<t>.png
```

The still is named `<fmt>_<t padded to 5 characters>.png` (`9x16_02.00.png` for `--t 2`). Scale the footage to the format's pixels (`1080:1920` for 9x16, `1920:1080` for 16x9). Use `look_a_` and `look_b_` for the two looks, read the PNGs and send them to the user. Everything lands in out/. Pick `<t>` where an overlay has settled and the speaker's face reads.

*Critique evidence and the draft (the full composite).* Run `python render.py final --fmt 9x16`, then `python finalize.py --targets composite`, then pull frames from the delivered MP4:

```
ffmpeg -ss <t> -i "../<base>-9x16-v<N>.mp4" -frames:v 1 out/review_<t>.png
```

The draft the user watches and the final both use `deliver.version` 1 unless they ask for a new version. A partial re-render (`render.py final --from A --to B`) re-renders into the frame folder of an earlier full render, so pass `--keep-frames` to that full `render.py final`. finalize never deletes `out/frames_*` for a footage piece.

Long-form overhead (references/long-form.md: the director's brief, the animation guide, chapters) does not apply to a footage piece because the footage runs over 45 s. Its length is the footage's. The plan, docs/brief.md and the shot list cover the job. Use the long-form kit only when the user calls the piece flagship.

## Structure

### Treatments

| Treatment | Length | What it is |
|---|---|---|
| `cutaway` | 1.5-6 s | Full frame, opaque: B-roll, a screen or a picture that replaces the face |
| `panel` | 2-8 s | A card in the free third (16:9) or the top band (9:16), the face still visible |
| `stat` | 2-8 s | One number, said aloud, with its label |
| `quote` | 2-8 s | Verbatim words with the speaker's name |
| `lower_third` | 3-6 s | Name and title; start from recipe 10 in references/recipes.md |
| `chapter` | no length rule | A chapter title card, 6 words at most (a house rule: plan-check does not enforce it) |
| `hold` | any | An emotional line kept clean. It draws nothing and keeps every other overlay off that window |

### Density rules

`footage.py plan-check` and `qa.py all` enforce these. Each lives under `qa.overlays.*` in timeline.json when a piece needs another value.

- **2 to 7 overlays per rolling 60 s window** (`min_per_min`, `max_per_min`). Over 7 FAILs: cut or merge, the face is the show. Under 2 WARNs: check the bare stretch is on purpose. A clip under a minute is scaled to a rate.
- **Nothing before 1.0 s** (`hook_clear`). The face opens the piece.
- **Holds on stories, confessions and prayers.** Record the line as `"treatment": "hold"` with `"emotional": true`. A drawn overlay marked `emotional` FAILs ("make it a hold"), and any overlay that overlaps a hold FAILs.
- **2.0 s of face between cutaways** (`face_between`), so the viewer never feels the footage is only a backdrop.
- **One overlay per track at a time.** Two overlays that need the same moment go on different tracks (`V2`, `V3`).
- **Each overlay's `line` is spoken inside its window**, within 0.25 s (`words_slack`). The check reads the transcript.

### The lead-in rule

`enter` (0.35 s by default) is the entrance. With `anchor_in`, `in = anchor - enter - 2 frames`, so the entrance lands two frames before the anchor word and the graphic is settled as the word is said. `exit` (0.3 s) runs inside `out`: the overlay is fully gone by its last frame. After `python footage.py plan --write`, which snaps every `in` and `out` to the frame grid, the first and last frames of every clip are transparent to the eye (at 1 subframe exactly; with motion blur a few samples straddle `in` and the last frame, which leaves at most about 2/255 of alpha).

### Layout

- **9:16 (howseen).** The speaker sits low in the frame, so the graphic takes `topBand()`, the safe rect above the captions. The punch captions sit between the graphic and the speaker at y 0.6. Everything stays inside the 9x16 safe rect (x 65-1015, y 269-1248). This face-aware layout overrides "fill the safe band" for footage pieces: a graphic that grows past `topBand()` covers the speaker or the captions.
- **Long-form.** The graphic takes `panelRect()`, the third footage.py inspect picked (`footage.<name>.panel` in timeline.json, shown green in `out/footage_free.png`). Captions are off: the `.srt` ships. A `cutaway` is full frame and may cover everything.
- Look at `out/footage_free.png` before trusting the pick: red cells move or carry detail.

A scene.js sketch (one node per overlay, driven only by `ovPhase`):

```js
import { boot, el, css, TL, U } from './lib/stage.js';
import { E } from './lib/motion.js';
import { overlays, ovPhase, topBand, panelRect } from './lib/overlays.js';

let NODES = [];

boot({
  fonts: ['700 56px {display}', '600 36px {body}'],
  setup({ type }) {
    const room = TL.primary_format === '9x16' ? topBand() : panelRect();   // a 16:9 cutaway ignores it
    NODES = overlays().map((o) => {
      const box = el('div', { class: 'abs card', style: { left: room.x, top: room.y, width: room.w, height: room.h } }, type);
      el('div', { class: 'ov-line', 'data-key': `${o.id}-line`, text: o.line }, box);
      return { o, box };
    });
  },
  draw(t) {
    for (const { o, box } of NODES) {
      const ph = ovPhase(t, o);                       // { on, enter 0..1, exit 0..1, local }
      const a = ph.on ? E.outExpo(ph.enter) * (1 - ph.exit) : 0;
      css(box, { opacity: a, transform: `translateY(${(1 - a) * 24 * U}px)` });
    }
  },
});
```

The `card` and `ov-line` classes come from the scene's own scene.css. The sketch positions each box through `.abs`: keep `.abs { position: absolute; left: 0; top: 0; }` in scene.css (the starter has it), or the boxes stack in the page flow. Rules the sketch follows: set opacity and transform from `ovPhase` every draw; give every text node a `data-key`; build every node in setup (render.py overlays renders one overlay per clip with `?only=<id>` and `ovPhase` hides the rest). Pick a treatment's own look per overlay type; the sketch is one card.

## Copy

- An overlay shows words the speaker says at that moment (taste.md: on-screen text is spoken at that beat). `line` holds them and plan-check proves it.
- Lower thirds: exact spelling, confirmed by the user. Use the speaker's real name and title as they give it; never a wrong title (never "Pastor" for someone who is not one).
- Numbers are real and sourced in docs/sources.md.
- Scripture is a `quote` treatment with the reference on its own line, in the translation recorded in taste.md (ask once if none is recorded, then record it). plan-check matches each `line` to what was spoken. When the preacher reads the verse verbatim, the card shows the verse in the church's translation with the reference. When the preacher paraphrases, the card shows the words as spoken with the reference as "(see <ref>)", never a printed verse that was not said. If neither works, leave the card out.
- Follow the brand kit's copy rules (its banned words and proof numbers). Name the action in plain words. No em dashes.

## Look

- The brand kit for whoever owns the piece (brands/<name>/brand.md).
- Over footage, contrast comes from a solid or semi-solid shape behind the text, never a drop shadow or a glow. `qa.py text` measures it over the real frame.
- Styles that suit a face on screen: Swiss Grid, Bold Minimal and Editorial Kinetic. Data Story for a stat. Calm motion; the speaker's words are the event.
- Check ledger.md so a series keeps its own signature.

## Sound

- Sermon-clip Reels master to -14 LUFS like every social piece. The church-screen deliverables in the church brand kit (1080p60 and 1080p30, a title slide, -16 LUFS) do not apply to a footage piece.
- The footage audio is the program. On a 9:16 piece footage.py add sets it as `audio.voiceover` and the mode to `voice`, and `python score.py build` masters it to -14 LUFS into `audio/score.wav`. On long-form clips the overlays carry no audio and the editor keeps their own mix.
- No ElevenLabs music unless the user asks. If they do, set `audio.mode` to `track`: the footage audio ducks the music, and any music credit needs the user's yes before it is spent (references/sound.md).
- Rebuild `score.wav` with `score.py build` after the footage changes (`render.py check` and finalize FAIL when it is older than the extracted audio).

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **The plan.** `python footage.py plan-check` passes, and `qa.py all` repeats it as `overlays` rows.
2. **Text over the footage.** `qa.py text` measures contrast over the footage frame when the piece has footage (`--plate footage`, automatic). Never over the bare scene.
3. **The footage on disk.** `render.py check` FAILs when the export changed since `footage.py add`.
4. **Captions.** `qa.py all` checks the cards, the word sync and the spoken text against the footage's own words.
5. **Clip specs.** For long-form, `qa.py all` checks each overlay clip: ProRes 4444 with alpha, the footage's fps, the planned frame count. For 9:16, finalize checks the composite: size, duration against the footage, loudness.
6. **Critique looks at the picture.** The evidence is frames from the delivered composite (the full route under Workflow additions), or `overlays/overlays_sheet.png` for long-form. `render.py sheet` and `phone` show the overlay layer on a checkerboard and say nothing about legibility or where the speaker's face is. The sonnet message test gets those composite frames, not a sheet.
7. **The speaker's face.** Every graphic stays off it at phone size.
8. **Captions on the footage words.** Read three caption cards against the audio.
9. **Measures that behave differently here.** `qa.py energy` WARNs on face-only stretches, which is expected and only a WARN. `qa.py sync` SKIPs without a beat grid.
10. **The critique rubric (references/critique.md) bends to the footage.** The speaker's face and first line are the hook (nothing before 1.0 s). A CTA card appears only if the speaker says it.

Run order for a 9:16 piece: `python render.py check`, the build and critique, `python render.py final --fmt 9x16`, then `python qa.py all`, then `python finalize.py`. finalize itself runs the composite checks (spec, the composite's duration and size against the footage, loudness) on the delivered MP4 and writes them to docs/qa_report.md, so nothing goes unchecked. Long-form: `python render.py overlays`, `python qa.py all`, `python finalize.py`.

## Deliverables

**Long-form** (overlays target). Inside build/:

```
python render.py overlays
python finalize.py
```

`render.py overlays [--only id]` writes one `NN_HH-MM-SS-FF_<id>.mov` per drawn overlay to `out/overlays/` (ProRes 4444 with alpha, at the footage's fps, timecoded). After moving an overlay, re-render it with `--only <id>`.

| File (project folder) | What |
|---|---|
| `overlays/NN_HH-MM-SS-FF_<id>.mov` | The editor's clips. The name carries the sequence timecode of the first frame |
| `overlays/TIMING.md` | Where each clip goes: in, out, frames, track, line. States that 3840x2160 footage takes 1920x1080 clips and says to Set to Frame Size |
| `overlays/overlays_sheet.png` | Each overlay at its midpoint over its footage frame |
| `<base>-16x9.srt` | The captions, from the transcript |

**9:16** (composite target). Inside build/:

```
python score.py build
python render.py final --fmt 9x16
python qa.py all
python finalize.py
```

A footage piece renders with alpha, and the punch captions render into that same transparent layer. `render.py final --fmt 9x16` writes `out/video_9x16_alpha.mov` (the overlays and captions) beside its opaque files, and finalize composites that layer over the footage with `audio/score.wav`.

| File (project folder) | What |
|---|---|
| `<base>-9x16-v<N>.mp4` | The finished Reel, H.264, -14 LUFS, the footage's frame rate |
| `<base>-9x16-v<N>-thumb.png` | A frame of the composite at `poster_t`, with the real picture under the graphics; the captions on screen at that moment are in it, which suits a Reel |
| `<base>-9x16.srt` | The captions |

The name is `<base>-9x16-v<N>.mp4`, never `-story-`: `deliver.basename` and `deliver.version` work as for every piece. footage.py add sets `poster_t` to the middle of the clip. Move it to a frame where an overlay has settled and the speaker's face reads, before finalize.

The draft for the user on a footage piece is the composite: run `render.py final --fmt 9x16`, then `python finalize.py --targets composite`, and send the MP4. The bare overlay draft shows graphics on black.

Footage pieces write no deliverables README. TIMING.md is the editor's guide. Add the ledger.md row and any new preference to taste.md.

## Out of scope without the user's explicit yes

- Uploading, posting or scheduling the Reel or the episode.
- Sending clips or the plan to the editors, or posting them in Slack.
- A Premiere XML or a project file (not built yet).
- Face detection: the layout rule and `out/footage_free.png` stand in for it.
- A paid Meta ad from a sermon clip: the lane makes no 4:5 pair from 9:16 footage.
- Editing or re-exporting the footage itself: the editors cut it.
- Committing or pushing anything.
