# Edit grammars, split edits, pace, screen recordings

A grammar is how a kind of video is cut, framed and paced, written as numbers instead of adjectives. Pick one at
intake from the footage (or the brand kit's `default_grammar`), apply it to the first cut, then keep editing:

```
vedit grammar list
vedit grammar show produced
vedit grammar apply <p> --grammar produced|selfie|showcase|tutorial|faceless [--pace calm|normal|punchy]
                    [--turn 18.4] [--heavy 31.2,44.0] [--emphasis 12.1-13.0,40.2-41.0] [--dry-run]
```

`--turn` is the line where the video turns ("but here's the catch"). `--heavy` marks the heaviest beats.
`--emphasis` marks the phrases that matter. All three are timeline seconds; read them from `takes_packed.md` and
`vedit words --find`. Applying a grammar is one reversible save: re-apply with other choices, or undo in the Studio.

| Grammar | For | What it sets (presets/grammars/*.json) |
|---|---|---|
| **produced** | sit-down take, locked-off camera, ideally 4K | <ul><li>J-cut lead 0.30 s on every real cut;</li><li>WIDE/CLOSE framings alternating on real cuts (CLOSE 1.6× on 4K, 1.25× on 1080p), anchored on the face;</li><li>a settle 1.045→1 in 0.32 s each time the speaker comes back;</li><li>a punch-in 1.12→1 on the turn;</li><li>black and white (grayscale, contrast 1.2) on at most 2 heavy beats;</li><li>cards hard-cut in and out on word boundaries;</li><li>no wipes, dissolves or zoom transitions.</li></ul> |
| **selfie** | phone take, handheld, vertical | <ul><li>the same J-cuts, stopped before a cut already in the phone take;</li><li>CLOSE 1.25×;</li><li>hard zooms (in hard, out hard) on emphasised phrases, total ≤ 1.4×;</li><li>at most 1 black-and-white beat;</li><li>captions at most 4 words / 24 characters at y −0.373 (y 1318 of 1920), lit word by word;</li><li>overlays pop 0.94→1 in 0.16 s in the upper zone (y 300–1290) and cut out hard.</li></ul>The speaker never leaves the frame. |
| **showcase** | the show-off edit, any footage | <ul><li>a different camera transition on every real cut (whip, zoom blur, spin, push, drop, reveal), 6 frames a side;</li><li>no transition on cuts a full-frame graphic covers;</li><li>lo-fi caption layout.</li></ul>Then a technique per line (`references/motion-graphics.md` effects library). |
| **tutorial** | screen recordings | <ul><li>auto-zoom to what is clicked, from the cursor log, or to what changes on screen when there is no log;</li><li>the pointer redrawn smooth and larger;</li><li>small captions low in the frame.</li></ul>A demo holds one framing 7–10 s while the UI acts. |
| **faceless** | voice-over over b-roll, graphics or animation | <ul><li>the voice is the main track;</li><li>information lands within about 2.5 s of its line, then holds;</li><li>the hero fills ≥ 40 % of the frame.</li></ul> |

**Pace** (all grammars):

| Pace | Something new every | Entrances |
|---|---|---|
| calm | 6–10 s | 0.35–0.5 s |
| normal | 4–6 s | 0.25–0.4 s |
| punchy | 2–4 s | 0.2–0.3 s |

The pace sets QA's static-stretch limit (`knobs.qa_static_max`). Wherever nothing new lands for longer, the
grammar leaves a suggestion card (graphic / b-roll / punch-in / leave it). Pace never means transitions:
punchy is more changes, not more wipes.

The numbers are measured defaults, not taste. The owner's brand kit overrides any of them per grammar (`modes`,
below), and so does a reference they give you. Sources:
- reel-kit's hi-fi, lo-fi and showcase modes (Justyn Berkovits, MIT);
- HyperFrames' measured motion and overlay guides (HeyGen, Apache-2.0).

## J and L cuts (split edits)

`Clip.audio_lead` on a main clip is the split on the join *into* it:
- **J** (> 0): this clip's voice starts that many seconds before its picture; the previous picture runs on.
- **L** (< 0): the previous voice runs under this clip's picture, which starts early.

The sound always follows the keeps, so captions, words, anchors and the edit's length never move. Only the
picture join moves.

The engine keeps a split honest (`Edit.split_leads()`):
- It needs a hard cut between two video clips; none across a transition or a still.
- The lead is clamped to the source the picture needs (tail handle for J, head handle for L) and to a frame under
  either clip, in whole frames.
- The grammars also stop a J before a hard cut the take already has, which avoids a stutter on phone takes.

Every output carries it:
- **render:** pictures cut at the shifted joins over the sound cut at the keeps;
- **Studio:** the next clip plays unseen for its sound;
- **FCPXML, XML, OTIO, EDL and MLT:** picture-only clips plus a detached dialogue track;
- **CapCut:** muted picture plus a dialogue audio track.

Why: a J-cut lets the next line pull the viewer across the cut, and the 0.30 s lead hides under a framing change.
Use it on talking heads; never on screen recordings.

## Style onboarding (once per creator)

The brand kit holds the creator's look and how each grammar edits for them:

```
vedit brand create <name> --fields '{"colors": {...}, "fonts": {...}, "default_grammar": "selfie", "pace": "punchy",
  "modes": {"produced": {"lead": 0.25, "bw": {"max": 1}}, "selfie": {"captions": {"max_words": 3}}}}'
vedit brand board <name> [--frame still.jpg] [--out board.html]
```

Build it from one of:
1. **their brand file** (colours, fonts, logo);
2. **2–3 inspiration videos.** `vedit style analyze` measures cuts per minute, shot length, caption look and
   loudness. Map those to a grammar and pace. Never copy a creator's face, voice, logo or show name.
3. **four questions:**
   - what they film;
   - the feeling (calm explainer, energetic, premium);
   - colours they own;
   - captions (big word-by-word or quiet lines).

Then publish the board (`vedit brand board`, an HTML page: palette, three type voices including Bangla, a
caption over a still of their footage, the grammar overrides) as an artifact. They approve it before the first
edit. "Change my style" later edits the same kit.

## Screen recordings

```
vedit record devices                             # microphones for --mic
vedit record screen [--monitor 0 | --region x,y,w,h | --window "Title"] [--mic "Microphone (...)"]
                    [--duration 120] [--keys] [--out D:/recordings]
                    # Ctrl+Shift+F10, `vedit record stop`, or --duration ends it
vedit record zoom <p> --clip <id> [--detect] [--scale 1.8] [--dry-run]
vedit record cursor <p> --clip <id> [--ripple]
vedit record detect <video>                      # UI changes found in the picture
```

**Recording** (Windows):
- `ddagrab` (Desktop Duplication) when the PC can, else `gdigrab`. The recording goes to `personal/recordings`
  unless `--out`.
- The system cursor is left out of the picture. A logger writes the pointer and buttons at 120 Hz to
  `<video>.cursor.jsonl`, in physical pixels like the capture. `<video>.json` records the frame on the desktop.
- `--keys` adds shortcuts only: combinations with Ctrl, Alt or Win. Typed text is never logged.
- Recording the screen captures whatever is on it: start it only when the owner asks, and tell them how to stop.

**Auto-zoom** (`vedit record zoom`, or the tutorial grammar):
- Clicks close in time (2.5 s) and place (30 % of the frame) share one zoom.
- It lands 0.2 s before the first click (0.6 s, ease in-out), holds 1.2 s after the last, and leaves in 0.7 s.
- The recording is split into pieces with a zoom each, anchored so the clicked point stays where it is while it
  grows. Its length never changes.
- `--detect` finds the moments in the picture instead: a part of the screen changes (a menu, a field, a dialog);
  whole-screen changes (a cut, a scroll) are skipped.

**Cursor** (`vedit record cursor`): the log smoothed (0.12 s, zero phase), enlarged 1.6×, mapped through each
piece's fit and zoom onto the canvas. It is drawn by the `cursor_path` graphic, with an optional subtle click
ripple. Only for recordings with a hidden cursor. A recording made elsewhere has its own pointer baked in: zoom
it, leave the pointer.

Look at the zoomed preview: a zoom that hides what the narration talks about is wrong, whatever the click log says.
