# Director's brief: FILL: piece title

> For pieces over 45 s and flagship pieces (references/long-form.md). Leave this file untouched for anything shorter. The long films cited in the course this skill grew from ran on briefs of 9,500 to 19,000 characters, so be that specific. Write it before any chapter code, keep it current, and hand it to every chapter subagent together with docs/animation_guide.md. Replace every `FILL:` before the first chapter starts, and check from build/ with `Select-String -Path docs\director_brief.md -Pattern 'FILL:'`.

This film is made in code across several sessions. You direct, animate, design the sound and run the renders. Take the gates in order and leave the final render for last.

## 1. The film in one line [REQUIRED]

Logline: FILL
What the viewer feels at the end: FILL

*Check every decision against these two lines. A shot that serves neither gets cut.*

## 2. References and inputs [REQUIRED]

| Input | Path | Keep | Push or leave |
|---|---|---|---|
| FILL: source video, frame library, earlier work, script | FILL: build/refs/... | FILL | FILL |
| Track, if any | FILL: audio/... | Use it unchanged. Run `python beats.py analyze <track> --write` first. | |

*Take the grammar of a reference, never its content, logos or characters.*

## 3. Tools, keys and budget [REQUIRED]

| | |
|---|---|
| Engine | this build, ENGINE_VERSION FILL |
| Skills to load | FILL: e.g. your own copy/voice skill for every on-screen line |
| Paid tools | FILL: e.g. the ElevenLabs clone voice (the count from `voice.py estimate`), ElevenLabs music, vidIQ music at 25 credits a track. Each one needs the user's yes. |
| Keys | FILL: names only. Keys live in `.env` and never appear in a prompt, a doc or a screenshot. |
| Budget | FILL. Spend it economically. |
| Docs | the skill's references/ folder, plus build/docs/ |

## 4. Character and identity bible [REQUIRED]

FILL: for every recurring character, host, mascot or hero object (for example a mascot that carries an ad): proportions, palette sampled as hex, its states or expressions, and the identity lock, meaning what must never change across chapters or style shifts. Write "no recurring characters" when there are none.

*Real people appear only through real footage or photos. AI never stands in for a real person.*

## 5. Beat sheet [REQUIRED]

| Time | Act or chapter | Beat | Visual payoff | On-screen text | Sound |
|---|---|---|---|---|---|
| 0:00-0:02 | Hook | FILL: the single most striking image | FILL | FILL | FILL |
| FILL | FILL | FILL | FILL | FILL | FILL |
| FILL | End | FILL | FILL | FILL | FILL |

*A new visual payoff every 3-5 s. Church pieces trade payoffs for reading time: one thing to read at a time. If the film loops, its last frame sets up the first.*

## 6. Text on screen [REQUIRED]

FILL: when words go huge and carry the frame, when they sit low like captions, and where each composition keeps room for them. Sizes come from docs/animation_guide.md. Social cuts carry burned-in captions for sound-off viewing. Every line comes from the approved copy in docs/brief.md.

## 7. Workflow gates [REQUIRED]

| # | Gate | Output | Status | Date |
|---|---|---|---|---|
| 1 | Voice (voiced pieces; write "no voice" otherwise) | the approved script in build/script.json, `python voice.py estimate`, the user's yes, `python voice.py clone --spend`; the chapter cues anchored in `vo_cues` and `python voice.py cues --write`; `python score.py build` (SKILL.md phase 4) | PENDING: | |
| 2 | Plan | docs/style_guide.md, docs/shotlist.md, this brief, docs/animation_guide.md | PENDING: | |
| 3 | Assets | build/assets/ complete, docs/sources.md filled | PENDING: | |
| 4 | Stills | a still for every shot, a contact sheet, one critique round | PENDING: | |
| 5 | Animatic | `python render.py draft`, in the clone voice when the piece has one (placeholder audio otherwise). Your own gate: the user does not see it (non-negotiable 8). Fix pacing before polish. | PENDING: | |
| 6 | Full animation | every chapter built and handed off (docs/animation_guide.md, section 9) | PENDING: | |
| 7 | Polish | critique rounds until every score reaches 8 | PENDING: | |
| 8 | Draft to the user | SKILL.md phase 8: the draft in the clone voice, plus the script as plain text for the speaker's take | PENDING: | |
| 9 | Sound | `python score.py build`, sync checked against the cues. A voiced piece first takes the speaker's take: `python voice.py take audio/takes/<file>`, `python score.py build`, `python voice.py status` (nothing stale), `python render.py check` | PENDING: | |
| 10 | Final | `python render.py final`, `python finalize.py`, `python qa.py all` | PENDING: | |

*Don't skip gates. The user sees the style frames and the draft cut at the checkpoints in SKILL.md, never the animatic, and autopilot skips the waits, never the gates. After the first full pass, an optional docs/storyboard.md (one still and one line per shot) helps the next session pick up the thread.*

## 8. Critique loop [REQUIRED]

FILL: how this film runs references/critique.md. Default: each chapter gets at least two rounds on its own stills, logged in docs/review_log.md under the chapter's name, until all nine scores reach 8. Then the whole film gets rounds of its own, with a fresh-eyes critic for flagship pieces.

## 9. Deliverables [REQUIRED]

| File | Where |
|---|---|
| FILL: the finals for each finalize target (references/formats.md) | deliver.dir |
| Loop check, when the film loops | out/loop_check_<fmt>.mp4 |
| Poster and contact sheet | out/poster_<fmt>.png, out/contact_<fmt>.png |
| Deliverables README | written by finalize.py into deliver.dir |
| Clean source | build/, with every file in docs/ complete |
