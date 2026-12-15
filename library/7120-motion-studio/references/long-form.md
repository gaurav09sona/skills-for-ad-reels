# Long-form and flagship pieces

Load this for pieces over 45 s (the explainer default is 60 s) and for flagship work: a launch, a series opener, anything the user calls their best. Run these at max effort.

Plan for iteration. The famous "one-shot" AI films were not one-shot. One watercolour short took 163 model calls over about 6.75 hours. One music video came out of a 12-hour autonomous run. Their briefs ran 9,500 to 19,000 characters. The brief, the gates and the critique loop are the work.

## 1. The director's brief

Copy templates/docs/director_brief.md to build/docs/director_brief.md and fill every section before any scene code. It sits on top of docs/brief.md. The brief says what the piece must do; the director's brief says how the film gets made.

| Section | What goes in | Done when |
|---|---|---|
| Film in one line | the logline, plus what the viewer should feel or do at the end | every later decision can be tested against it |
| References | build/refs/, with what to take (pacing, type, palette) and what to leave (content, logos, characters); past pieces from ledger.md to rhyme with or avoid | the grammar is written down, never the content |
| Tools and keys, with budget | skills to load, paid services and their costs, keys by env var name only, a credit or dollar budget, "spend it economically" | the user has approved every paid call |
| Look | the named style from styles.md, palette tokens, type, texture, camera language, banned looks, in 3 to 5 lines | it matches the approved style frame |
| Visual bible | every recurring object, character or shape: proportions, palette, how it moves, an identity lock that survives scene changes | each element has one source file (logo shapes from tools/logo_vectors.py) |
| Beat sheet | acts with timestamps on the beat grid, a hook in the first 2 s, a visual payoff every 3 to 5 s; for a loop, the last frame sets up the first | no stretch over 5 s without a payoff |
| On-screen text plan | every line with its words, hold and size per format; when type goes huge and when it sits like a caption; the space each composition reserves for it | every hold meets house-rules.md |
| Workflow gates | plan, assets, stills, animatic, full pass, polish, audio, final, and who approves each | none skipped |
| Critique loop | per chapter: stills, sheet, score, fix the three worst, repeat | all nine scores at 8+ (critique.md) |
| Deliverables | finalize.py targets, loop check, poster, contact sheet, README, YouTube chapters | listed before the build starts |

Keys stay in .env or the tool's own auth. Never paste one into a prompt, a brief or a log. Known costs: vidIQ music is 25 credits per track; the ElevenLabs clone voice is about 1 credit per character on eleven_multilingual_v2, and `python voice.py estimate` prints the exact count. Read the tool description for the current cost before asking, and ask the user before every paid call with the count and the cost.

## 2. Chapters

Split the scene into ES modules, so chapters can be built in parallel and reviewed alone.

```
build/
  scene.html             the engine's fixed shell (layer markup); never edit it
  scene.js               boot, camera, grain, vignette, chapter dispatch (lead agent only)
  scene.css              shared styles
  script.json            the voice's lines (section 5); the engine draws the captions from them
  chapters/ch01-hook.js  one module per chapter
  chapters/ch02-problem.js
  docs/animation_guide.md
```

Every chapter module follows the scene contract (house-rules.md) plus these rules:

- It exports `draw(t)`, where t is local time: 0 at the chapter's start cue. It runs on every seek, sets every property it owns absolutely, and hides its roots outside its window.
- A chapter's window ends at the next chapter's cue. A transition that overlaps a neighbour extends both windows by the length set in animation_guide.md.
- It exports `images`, the image paths it needs, so scene.js can pass them all to `boot()`.
- It exports `setup(layers)`, which scene.js calls from boot's setup. It builds its DOM there, once, under two roots of its own: one in `layers.art` for imagery, one in `layers.type` for text. That keeps the shared grain between them (motion-craft.md, section 6). It touches nothing else.
- It imports only lib/motion.js and lib/stage.js. No shared mutable state, no timers, no globals.
- Every time comes from timeline.json. Chapter cues are `ch01`, `ch02` and so on. Sub-cues carry the chapter prefix (`ch03_logo`).

Chapter modules evaluate before scene.js's own body runs, so before boot() has loaded the timeline, fonts and images. At import `cue()` and `pick()` throw, `IMG` is empty and text measures in a fallback font. A chapter builds nothing at import: its `setup(layers)` runs after all of that has loaded.

```js
// scene.js (lead agent only)
import { boot } from './lib/stage.js';
import { cue } from './lib/motion.js';
import * as ch01 from './chapters/ch01-hook.js';
import * as ch02 from './chapters/ch02-problem.js';

const CHAPTERS = [['ch01', ch01], ['ch02', ch02]];
boot({
  fonts: ['900 italic 100px {display}'],                        // {role} resolves to the brand's family
  images: CHAPTERS.flatMap(([, ch]) => ch.images ?? []),
  setup(layers) {
    for (const [, ch] of CHAPTERS) ch.setup(layers);             // fonts and images are ready here
    setupGrain(layers);                                          // scene.js's own layer; stage.js mounts the captions
  },
  draw(t) {
    for (const [name, ch] of CHAPTERS) ch.draw(t - cue(name));   // each chapter hides itself outside its window
    drawCamera(t); drawGrain(t);                                  // scene.js owns these, chapters never do
  },
});
```

```js
// chapters/ch02-problem.js
import { spring, cue } from '../lib/motion.js';
import { el, IMG } from '../lib/stage.js';

export const images = ['assets/site/<slug>/screen_390.png'];
let art, type;

export function setup(layers) {
  art = el('div', { class: 'ch02' }, layers.art);
  type = el('div', { class: 'ch02' }, layers.type);
  art.appendChild(IMG[images[0]]);                               // decoded by boot() before setup runs
}

export function draw(t) {
  const on = t >= 0 && t < cue('ch03') - cue('ch02');
  for (const root of [art, type]) root.style.visibility = on ? 'visible' : 'hidden';
  if (!on) return;
  // set every property this chapter owns from t
}
```

### Write docs/animation_guide.md first

Write it before any chapter code, so parallel agents code in one style. Copy templates/docs/animation_guide.md and fill in:

- The style name, a link to style_guide.md, and the approved style frames.
- Spring roles: which preset moves what (motion-craft.md), and any custom slow spring with its k and d.
- Stagger steps, hold rules, and the direction rule (a common rule: enter from the left or bottom, exit right or top).
- Type scale per format as `pick()` tables, colour tokens, and the z-order of layers.
- The transition family and every handoff. Name the object that crosses each chapter boundary, with its position (stage px, per format), scale and colour at the handoff time.
- Naming for cues, data-keys and CSS classes.
- What scene.js owns (camera, grain, vignette, dispatch) and what chapters must never touch. The engine owns the captions: no module builds or draws them.
- The module contract above, the banned looks (house-rules.md) and performance limits: no full-frame canvas filters on every sample.

### Parallel chapter agents

- Give each chapter or chapter group its own agent on model opus. Keep the fan-out small and forbid nested delegation.
- Each agent gets animation_guide.md, style_guide.md, director_brief.md, its slice of shotlist.md and its own chapter file. It edits nothing else.
- Each agent runs `python render.py check`, renders `python render.py stills --t <its key times>`, reads them, and reports its file path, the stills it checked and any open issues with file:line references. No file dumps.
- Harvest finished output before re-running an agent.

## 3. Integration and continuity review

When the chapters land, the lead agent integrates them and reviews the whole film before the animatic.

1. `python render.py check`
2. `python render.py sheet --every 1.0` across the whole piece.
3. `python render.py strip --at <t>` at every chapter boundary.
4. Walk the continuity list:
   - Each shared object matches position, scale, colour and spring across its handoff. Nothing jumps on the boundary frame.
   - One camera, owned by scene.js. No chapter moves it.
   - Type sizes, weights and colours match per format across chapters.
   - Grain, vignette and light run continuously, from one owner.
   - Nothing is double-drawn in an overlap window, and nothing shows outside its window.
   - Every hard cut is in `timeline.cuts`. Every SFX still sits on its event after any timing change.
   - Fast-slow-fast holds at the film level. No two neighbouring chapters share a rhythm.
5. Log the findings in docs/review_log.md and fix them.

## 4. The draft render is your animatic gate

`python render.py draft` writes out/draft_<fmt>.mp4 at half scale, at most 30 fps, without motion blur, muxed with audio/score.wav when it exists. For 16:9 that is 960x540, the animatic size the course used.

- Make it early. Blocked-out motion and placeholder audio are fine. The question is pacing and story, not polish. Watch it yourself as the director, fix pacing before any polish, and log the call in docs/brief.md.
- The animatic never goes to the user: nothing reaches them below 8 (SKILL.md non-negotiable 8). They see the SKILL.md phase-8 draft, after the critique loop brings every score to 8, with one question: are the pacing and the story right, or what should change? For a voiced piece that draft is in the clone voice and carries the script for their take.
- Send a later cut again only if pacing or sound changed materially since they saw the draft.
- Render finals by range so a fix never re-renders the whole film: `python render.py final --from A --to B --keep-frames`. A 60 s piece at 30 fps with 8 subframes is 14,400 screenshots per format.

## 5. Voice, captions and ducking

The voice-led workflow (script.json, estimate, clone, take, anchors, stale checks, the mix and the captions) lives in references/sound.md, Voice, and in SKILL.md phase 4. This section adds what changes on a long piece.

### Who speaks

1. **Drafts: the speaker's ElevenLabs clone.** The user's own clone by default: `python voice.py estimate`, the user's yes on that number, then `python voice.py clone --spend`. A 60 s script of about 150 words runs about 850 characters, so about 850 credits on eleven_multilingual_v2. Quote the estimate's own number when you ask.
2. **The final: the speaker's own take**, through `python voice.py take <file>`. One file holds the whole script in one clean read from the top (sound.md, The final). A phone is fine. For a flagship, a proper mic recorded to its own track is better: ask for that track exported as one file.
3. A teammate voices only their own pieces, with their own clone and their own take. Never imitate anyone else's voice.

### The voice sets the clock

- Lock the script before voicing. It becomes the captions word for word, so it goes through the intake copy check like any on-screen line.
- Until the first clone exists, plan at about 150 words a minute (2.5 words a second). After that, the voice sets every voice-led time.
- Name the lines after the beat sheet (`hook`, `problem`, `part1`). A line end is always a caption break, so keep each line to a sentence or a phrase. Give a chapter turn a longer breath than `gap` with that line's `gap_after`.
- Anchor each chapter cue to its first line in `vo_cues`, with a lead when the picture should turn just before the voice: `"ch02": "problem-0.3"`. Sub-cues anchor to words: `"ch03_logo": "proof.w4-0.067"`. Then run `python voice.py cues --write`.
- Set `end_hold` in script.json to at least 2.5 s (the end card's hold), so `dur` follows the voice on every new take.
- Music-led cues still sit on bars. `beats.py snap` skips the voice-led ones.
- A new take re-times the whole film with one command: `python voice.py take <file>`, then, in this order, `python score.py build`, `python voice.py status` (nothing stale) and `python render.py check`. Chapters read every time through `cue()`, `voLine()` and `voWord()`, never as numbers inside a module, so nothing else has to change.

### Ducking

score.py's voice bus ducks the bed under the voice (sound.md, Mixing and ducking). There is no manual ffmpeg mix: every `python score.py build` holds the voice, the ducked bed and the SFX, mastered to the timeline target. After `finalize.py`, run `python qa.py loudness all`.

### Captions

Social cuts carry the story with the sound off, so a voiced piece keeps `captions.on` true.

- The engine draws the captions from `vo.cards` (sound.md, Captions from the voice). scene.js and the chapters never build or draw them, and there is no caption list to edit.
- The style is one value per timeline, picked by the primary format (sound.md, Captions from the voice).
- Every composition keeps clear of the caption band. Chapters lay their type out in `freeRoom()` and can read `CAPTION_BAND` (lib/stage.js). Write the band into animation_guide.md, so parallel chapter agents keep clear of it too.
- YouTube closed captions: the `srt` finalize target writes `<base>-<fmt>.srt`. Uploading it waits for the user's yes.
- The editors' uncaptioned master: sound.md (Captions from the voice).
- `qa.py all` runs `qa.py captions`. Run it on its own after every new take.

## 6. Generate-then-trace (advanced)

A video model renders base shots with characters or physics, and the scene redraws them in code, so the viewer sees only the code-drawn layer. The model supplies motion that is hard to hand-code (a person walking, water, cloth, a crowd). The code supplies a consistent look you own. In the course, a 142 s music video was made this way on Seedance 2.5.

It needs a paid video model (Higgsfield is connected here) and the user's explicit OK, with a budget, before the first call. It never stands in for real people: if the film is about real people, film or photograph them.

1. Get the user's yes on the model, the number of shots and the cost.
2. Generate each base shot at the final aspect and length: plain, well lit, nothing that fights the trace.
3. Create refs/shot01/, then extract every frame at the project fps: `ffmpeg -i refs/shot01.mp4 -vf fps=30 refs/shot01/%05d.png` (use the timeline's fps).
4. Write a project script that traces with OpenCV: contours (`cv2.findContours`), edges (`cv2.Canny`) or tracked points (`cv2.calcOpticalFlowPyrLK`). Simplify the results and save each shot as an ES module, `assets/trace/shot01.js` with `export default [...]`, so it loads like code before READY.
5. Draw the traced data in the style's line, fill and texture at frame `frameOf(t)` (stage.js). The generated frames never appear in the render.
6. Critique it like any other shot.

Watch-outs:

- Generated shots drift between takes. Lock the visual bible and trace every shot with the same rules.
- The provider's license terms cover the base footage (confirm in intake).
- Trace files grow fast. Simplify paths before saving.

## 7. Deliverables

- finalize.py exports per target. YouTube gets `<base>-16x9.mp4` and its thumbnail.
- Loops get `qa.py loop` and its loop-check video. Every piece gets a poster, a contact sheet and the deliverables README.
- YouTube chapters: list the chapter cue times as timestamps in the delivery message. YouTube needs the first one at 0:00, at least three chapters, and each at least 10 s long.
- A voiced piece gets its closed-caption file from the `srt` target (`<base>-<fmt>.srt`, from `vo.cards`).
