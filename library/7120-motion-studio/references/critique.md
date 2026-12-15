# Critique loop

You can read images, so you can watch your own film. The habit of looking hard at real frames, and fixing what you see, is what separates a strong piece from a mediocre one. Score as a harsh motion director, never as the proud author.

## The rubric

Score each dimension 1-10. Anchors keep the scale honest.

| Dimension | 4 looks like | 7 looks like | 9 looks like |
|---|---|---|---|
| 1. Hook (first 2 s) | generic opener, a slow fade from black, finished text already sitting at frame 0, subject unclear | subject clear by 2 s, but familiar, or the build-in runs past 1.3 s | the hook builds in fast and is fully legible by about 1.3 s, and its finished frame (poster_t) stops a thumb and names the problem |
| 2. Readability | a card unreadable at 360 px wide, or held under its minimum | everything readable, one tight hold | every card effortless at phone size, with hold to spare |
| 3. Motion quality | linear slides, pops, jitter, things snapping | springs throughout, little overlap | weighted, overlapping motion that settles, with anticipation where it helps |
| 4. Pacing and variety | dead beats, or a wall of same-speed moves | steady rhythm, little contrast | fast-slow-fast rhythm locked to the grid (church: calm, never empty) |
| 5. Composition and hierarchy | everything centred, competing focal points, safe-rect misses | clean but generic | one focal point per moment, grid discipline, each format composed for itself |
| 6. Brand accuracy | wrong fonts or colours, a redrawn logo, off-voice copy | kit used, small deviations | unmistakably the brand, on the current kit, voice rules met |
| 7. Sound sync and mix | SFX off the grid, too loud or wall to wall | on the grid, mix fine | the score breathes with the picture, every hit lands on its frame, loudness on target |
| 8. Message and CTA | the viewer can't say what to do | CTA clear but brief | one action, unmistakable, held long enough to act on |
| 9. Craft and polish | any banned look from house-rules.md | clean, no tells | texture, transitions with meaning, details a motion designer would notice |

A talking-head piece bends the rubric (playbooks/talking-head.md): the speaker's face and first line are the hook, nothing draws before 1.0 s, and a CTA card appears only if the speaker says it. Score frames of the delivered composite.

## One round

1. Measure first (inside build/, after `render.py draft`): `python qa.py text`, `python qa.py energy`, `python qa.py sync`, `python qa.py lint`, `python render.py wave` when the piece has a score (audio/score.wav), `python qa.py captions` when it has a voice, and `python qa.py arc` when `qa.arc.payoff` names the payoff cue. Read out/text_<fmt>.png, out/energy_<fmt>.png and out/wave.png before the contact sheet. Every FAIL is a problem for this round's list. Every WARN gets one line in the log: real (fix it) or intended (say why, then mark the element `data-qa-ignore` / `data-qa-ok` or list the moment in the timeline's `qa` settings; see QA settings and markers, at the end).
2. Render the evidence (inside build/). A talking-head piece uses frames from the delivered composite instead of the sheet, phone and strip (playbooks/talking-head.md, Seeing the piece over the footage):
   - The contact sheet: `python render.py sheet --per-beat` when the beat grid sets the cues and the piece runs 30 s or less; `python render.py sheet --every 1.0` when the voice sets the cues (`vo_cues` in timeline.json holds anchors) or the piece runs over 30 s
   - `python render.py phone`
   - `python render.py strip --at <t>` for the one to three fastest moments: swaps, morphs, transitions
   - `python qa.py safezone` for 9:16
   - sound: `audio/score_report.json` (loudness, events) against the cues in timeline.json
3. Read every PNG with the Read tool. Before scoring, write one line per tile describing what is actually on screen. This forces you to look instead of remembering what you meant to build.
4. Score all nine dimensions using the anchors.
   - Message test: give a fresh read-only subagent (model: sonnet) only the contact sheet and ask "What is this saying, and what does it want me to do?" If its answer misses the message or the action, Message is capped at 6 this round.
   - Still-frame test: the poster frame and the settled frame of every beat must work as a static ad. A frame that only makes sense in motion caps Composition at 7.
   - Device check: read the shot list's Device column. The same reveal, transition or camera move used twice without a visible variation caps Craft at 7. Compare the frames, not the parameters.
5. Hunt for the specific failures in the list below.
6. Log the round in docs/review_log.md: round number, date, the nine scores, the three biggest problems with timestamps, and the fix for each.
7. Fix the three worst problems. Re-render only the affected moments (`render.py stills --t ...` or a `sheet` of that range), then confirm the fix with your own eyes.

## Stop rule

Your own scores are a working tool, not the gate. Authors grade their own work too kindly. The gate is: every qa.py check passes (or each WARN is logged as intended), and the fresh-eyes critic below finds no problem it rates as serious. Cap at four rounds. If something is still open at the cap, name it and why in the draft message to the user.

## Hunt list

- Text overlapping during a swap, or two lines readable at once when reading matters
- Anything sliding at constant speed, or snapping without a spring
- Corner labels, frame borders, centred-on-gradient shots
- Blurry scaled text (look for `will-change`, fractional scale on small type)
- A dead beat: four seconds or more with nothing new (ads)
- A social hook that opens on finished text, sits empty for more than 0.15 s, or is still building after 1.3 s (read the first two seconds of `render.py sheet --every 0.25 --scale 0.2 --cols 9`: the first row)
- A stutter or jump at the loop seam (loops)
- Key content outside the safe rect; content cropped instead of recomposed in a second format
- Widows in headlines; huge type with bad kerning; italics clipped by a mask
- A logo under its minimum size, crowded inside its clear space, or recoloured
- Low contrast once grain and compression land on it
- Two elements competing for attention in the same moment
- An element leaving frame awkwardly or popping out on a cut
- An SFX with no visual event, or a visual hit with no sound
- Drift from the approved style frame (compare against the stills the user picked)

## Fresh eyes

Every piece gets one critic pass before it goes to the user: a subagent (model: opus) that never saw your intent or your code. Give it only: the contact sheet, the phone sheet, any strips, docs/brief.md and this file. Ask for the three biggest problems with timestamps, each rated serious or minor, plus its nine scores. Fix every serious problem, then re-run the critic once on the changed moments. Its verdict outranks yours.

## What you can't judge

You can't hear the mix. You can check the loudness numbers, the event times against the cues, the chord changes against the beats, and a mono fold-down. The draft the user plays on their phone is the real listening test, so ask about sound directly in the draft message.

## Feels cheap: cause and fix

| It feels | Usual cause | Fix |
|---|---|---|
| Robotic | linear or same-ease motion everywhere | springs or eases by role (motion-craft.md, easing roles) |
| Busy | several things move at once | one boss per moment; others wait or hold |
| Cheap pop-in | things grow from zero | arrive from 0.6-0.85 scale, or through a mask |
| Slideshow | fades between two pictures | one object changes shape, or a match cut carries the eye |
| Dead | a hold with nothing alive | slow drift, a breathing accent, a ghost of the last move |
| Template | identical stagger and timing on every group | vary by role: lead fast, follow slower, the hero last |
| Floppy | overshoot on big type or logos | heavy, never playful, on anything large |
| Jittery camera | drift keyed to sections or scenes | key drift to global t; one glide per musical seam |
| Unmotivated camera | the camera moves before anything asks it to | the cause appears 10-14 frames before the move |
| Muddy end card | headline, CTA and logo land together | one at a time, in the end-card order of the piece's playbook (its cue table); the playbook is the truth for its type |
| Off-beat | cuts a few frames off the grid | `qa.py sync`, then `beats.py snap` |
| Low-rent type | default weights and tracking on display type | weight contrast, display tracking -0.03 to -0.05 em |

## QA settings and markers

The measured checks read `timeline.json` → `"qa": {"text": {...}, "energy": {...}, "sync": {...}, "arc": {...}, "captions": {...}}`, merged over the defaults below. To clear one intended moment, list that moment or mark that element. Never loosen a threshold for the whole piece to make a flag go away.

| Key | Default | Use it when |
|---|---|---|
| `qa.text.every` | 0.25 s, plus every cue ±0.05 s | a long piece where a coarser sample is enough (`--every` on the command line wins) |
| `qa.text.overlap_px`, `qa.text.clip_px` | 4 px, 2 px | almost never; mark the one element with `data-qa-ignore` instead |
| `qa.text.contrast_fail`, `qa.text.contrast_warn` | 3.0, 4.5 | almost never; the WCAG floors hold on phones |
| `qa.text.small_px`, `qa.text.small_bold_px` | 24 px, 18.7 px (on a 1080-wide frame) | text under these sizes is held to contrast_warn |
| `qa.text.rest_px` | 0.5 px per frame | a slow push-in drifts held type faster than this, so the check treats it as moving and skips it |
| `qa.text.delta_e` | 12 | rarely: how far (CIE ΔE) a pixel sits from the text colour to count as background |
| `qa.energy.dead_max` | 3.0 s (sermon-bumper 4.0 s, loop 6.0 s) | a piece type that holds longer by design |
| `qa.energy.rest_min`, `qa.energy.rest_max` | 0.08, 0.85 | the share of still frames the piece should land between |
| `qa.energy.ok` | `[]` | `[[start, end], ...]` in seconds for an intended hold (a scripture card, the offer). A still end card that runs from the `end_card` cue to the last frame needs no entry |
| `qa.sync.grid` | `"beat"` | `"half"` for a piece cut on half beats, `"bar"` to hold cuts to bar lines |
| `qa.sync.off_grid_ok` | `[]` | cut times that sit off the grid on purpose, such as a whip's cut at peak velocity |
| `qa.arc.payoff` | none, so arc SKIPs | name the payoff cue to check the quiet before it |
| `qa.arc.dip_db` | 6.0 dB | how far the hit must rise over the window before it |
| `qa.arc.window` | 0.5 s | the length of that quiet window |
| `qa.captions.unspoken_ok` | `[]` | the `data-key`s of on-screen text the voice never says on purpose (the end-card URL, the logo), so `qa.py captions` stops warning about them |

```json
"qa": { "energy": { "ok": [[18.2, 21.0]] }, "sync": { "off_grid_ok": [2.553] }, "arc": { "payoff": "drop" } }
```

Markers are attributes on an element under #type or #captions. They never change a pixel.
- `data-qa-ignore` takes any of `overlap`, `clip` and `contrast`: `qa.py text` skips those rules for the element and everything inside it.
- `data-qa-ok="chrome"`: `qa.py lint` stops reading the element's subtree as invented chrome (phone and website mock-ups).
- Each check reads only the nearest marked ancestor, so an inner marker replaces an outer one instead of adding to it. List every word the subtree needs on that one element: inside a scroll view marked `clip`, a mock-up that also needs `contrast` carries `data-qa-ignore="clip contrast"`.
