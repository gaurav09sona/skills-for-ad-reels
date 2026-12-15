---
name: script
description: >-
  Writes a channel video script from a topic and rough lines, plus the visual plan (scenes.json), an animatic preview and a teleprompter page to record from. Use when the user gives a topic for a new video ("make a video on Kafka", "script for how DNS works", "next video: CAP theorem, cover X Y Z"), asks to write, rewrite or tighten a script, or asks for the teleprompter. Not for an existing recording (that is the video skill).
---

# Script: topic in, a script ready to record out

The user gives a topic and rough lines. You hand back `script.md` (what they read), `scenes.json`
(what the viewer sees on each word), a preview of the visuals, and `read.html` to record from.

Read first, every time: `docs/identity.md` (this channel's voice, format and look),
`docs/script-guide.md`, `docs/visual-guide.md`, `docs/taste.md` (the creator's own rules, which beat
everything else). `docs/principles.md` explains why the rules exist.

No `docs/identity.md` yet? Run the `channel-identity` skill first.

## 1. Brief

```bash
python3 tools/yt.py new <slug>          # short kebab slug from the topic: kafka-explained
```

Fill `videos/<slug>/brief.md` from what the user said: topic, must-cover points (their rough lines,
kept in their words), audience, running example, length. Fill gaps with sensible defaults (developers
with 0 to 3 years, 8 to 12 minutes, a running example that fits the topic). Ask only if the topic
itself is ambiguous.

## 2. Research the facts

Check every technical claim you plan to make against primary sources (official docs, RFCs, the
project's own site) with web search. Write `videos/<slug>/research.md`: the facts, the numbers you may
use, and each source URL. Note the common misconceptions about the topic: those become the best
beats. Never use a number you can't source.

## 3. Plan, then write

Plan in `research.md` before prose: the open loop, the running example (one of the identity's
running examples, or a new one that fits the topic), the chapter list with each
chapter's problem, misconception and takeaway line, and where the pause-and-guess goes.

Write `videos/<slug>/script.md` in the format of `docs/script-guide.md`. While writing each stage,
picture what is on screen: if you can't picture it, the sentence is too abstract.

```bash
python3 tools/yt.py lint <slug>
```

Fix every ERROR. Fix WARNs unless they are deliberate. Then reread the whole script once as a viewer:
cut any sentence that doesn't move the explanation forward, and any line that sounds written rather
than said.

## 4. Show the user

In the chat, give: 3 title options (curiosity plus a clear promise, under 60 characters, no clickbait
the video doesn't pay off), the hook (first ~60 words) quoted, the chapter list, the estimated length
from lint. Point them to `videos/<slug>/script.md` for the full text. **Wait for approval.** Every
note they give that is about taste rather than this one script goes into `docs/taste.md` as a rule.

## 5. Visuals

After the script is approved, write `videos/<slug>/scenes.json` following `docs/visual-guide.md`.
Every stage in script.md gets an entry. Every element's `at` is a phrase from that stage.

```bash
python3 tools/yt.py lint <slug>            # also checks every `at` phrase resolves
python3 tools/yt.py animatic <slug>        # timing estimated from reading speed
python3 tools/yt.py stills <slug>          # one still per stage, fully built, + build/contact.jpg
```

Look at `build/contact.jpg` and every still that looks off (Read the PNG). Fix before showing:
overlaps, anything under the headline (y < 240), labels colliding, empty halves of the frame,
elements too small to read on a phone, colour without meaning. `yt.py stills <slug> s04 s07` renders
chosen stages with in-between moments. Fix every `PACE` warning from the build.

Offer a preview video: `python3 tools/yt.py render <slug>` writes `out/animatic.mp4` (no voice, about
2.5 minutes of rendering per minute of video on this laptop). Render it in the background if they want
it.

## 6. Hand over for recording

```bash
python3 tools/yt.py read <slug>
```

Give the creator `videos/<slug>/read.html` (open it full screen while recording) and these tips:
- Record in a quiet, soft room, phone or mic a hand's width from the mouth, WAV or the phone's
  best quality. One continuous take is fine.
- Read at a relaxed, conversational pace. Small wording changes are fine: the pipeline follows what
  they actually said.
- Flubbed a line? Stop, wait a second, and say the whole sentence again. The cut keeps the last take.
- Then send the file path and say "make the video".
