# Animation guide: FILL: piece title

> Shared rules for every chapter subagent on a long-form piece (references/long-form.md). Leave this file untouched for anything shorter. Write it before any chapter code. Each subagent gets this file, docs/director_brief.md, docs/style_guide.md and its own rows of docs/shotlist.md, so it never has to guess. Sections marked FIXED hold for every project: don't edit them. Replace every `FILL:`, and check from build/ with `Select-String -Path docs\animation_guide.md -Pattern 'FILL:'`.

## 1. The style in one paragraph [REQUIRED]

FILL: the named style, the feel, the signature move, and the one quality every chapter must share.

## 2. Palette [REQUIRED]

| Role | Variable | Hex | Use |
|---|---|---|---|
| Canvas | `var(--c-FILL)` | FILL | |
| Primary text | `var(--c-FILL)` | FILL | |
| Accent | `var(--c-FILL)` | FILL | one per frame |
| FILL | | | |

*Chapters use the variables, never hex literals, and no colour outside this table.*

## 3. Type sizes [REQUIRED]

| Role | Variable | Weight, style | Size per format | Tracking | Max words per line |
|---|---|---|---|---|---|
| Headline | `var(--f-display)` | FILL | FILL | FILL | FILL |
| Support | `var(--f-body)` | FILL | FILL | FILL | FILL |
| Label or reference | FILL | FILL | FILL | FILL | FILL |
| Caption | FILL | FILL | FILL | FILL | FILL |

*Minimums and holds: references/house-rules.md.*

*A voiced piece's captions are not in this table: the engine draws them from `vo` in the `captions.style` look (references/sound.md, Captions from the voice). The Caption row is the scene's own small caption text. When captions are on, write the caption band per format here (`CAPTION_BAND`, top and bottom in px) so every chapter lays out in `freeRoom()` and keeps clear of it.*

## 4. Springs per role [REQUIRED]

| Role | Preset | Notes |
|---|---|---|
| Big type, logo lockups | `heavy` | No overshoot on type. |
| Cards, containers, camera | `default` | |
| UI leading edges, buttons | `snappy` | |
| Titles and scripture in church pieces | `gentle` | |
| Celebration pops only | `playful` | |
| FILL: roles specific to this film | FILL | |

Stagger: FILL: step and jitter in seconds, e.g. `stagger(i, 0.03, 0.1)`.
Text swaps use the `swapAlpha` defaults. Springs for anything with mass; eases by role for the rest: fades, wipes and colour, exits that accelerate away, travel between rests and curves measured from a reference (motion-craft.md, Easing roles).

## 5. Transitions and texture [REQUIRED]

FILL: the transition family between chapters and inside them, which chapter owns each boundary, and the shared texture (grain, bloom, paper). Shared texture lives in scene.js, never in a chapter.

## 6. File layout [REQUIRED]

FILL: confirm or adjust this default, and follow references/long-form.md where it differs:

```
build/
  scene.js                  lead agent only: boot, global layers (grain, camera), chapter order
  chapters/chNN-<slug>.js   one ES module per chapter, one owner each
  assets/ch/NN/             images used by one chapter only
  timeline.json             lead agent only, chapters read cues and never write
  docs/review_log.md        one section per chapter
```

## 7. Chapter contract (FIXED)

- A chapter builds its DOM once, in its exported `setup(layers)`, under two roots of its own (class `chNN`): one in `layers.art` for imagery, one in `layers.type` for text, so the shared grain sits between them. Its exported `draw(t)` takes local time (0 at its `chNN` cue) and sets every property absolutely on every call. Format-dependent layout goes through `pick()`, in setup or draw.
- Chapter timing comes from cues: `cue('chNN')` opens a chapter, the next chapter's cue closes it, and sub-cues carry the prefix (`cue('chNN_logo')`). No time literals.
- Every readable element, logo and CTA carries `data-key`. Canvas layers call `keyRect()`.
- Each format is composed for itself with `pick()`. No format is made by cropping another.
- Imports come from `../lib/motion.js` and `../lib/stage.js` only. Chapters never import each other.
- On-screen words come only from the approved copy in docs/brief.md.

## 8. What not to do (FIXED)

- No `Math.random`, `Date`, `performance.now`, timers, `requestAnimationFrame`, CSS transitions or animations, carried state, or network requests.
- No `will-change`. No new fonts, CDN files or remote images. No logo except the kit's own files.
- None of the banned looks in references/house-rules.md, among them centred titles on gradients, fade-everything entrances, corner labels, glows on UI chrome, particle bursts, overshoot on type, linear slides and dead time.
- Don't edit timeline.json, scene.js, scene.html, the engine or another chapter's file. Ask the lead agent.
- Don't run `render.py final`, `render.py draft`, `finalize.py` or `score.py`. Those belong to the lead agent, and parallel runs would fight over the machine.
- No em dashes in on-screen text.

## 9. Chapter hand-off (FIXED)

1. `python render.py check` passes for the whole film.
2. Stills at the chapter's in, middle and out times, in every format, read with the Read tool: `python render.py stills --t <in>,<mid>,<out> --fmt <fmt>`.
3. A critique round logged in docs/review_log.md under the chapter's name.
4. The first and last frames meet the neighbouring chapters' transitions as planned.
5. The report to the lead agent names files and line numbers and never pastes file contents.
