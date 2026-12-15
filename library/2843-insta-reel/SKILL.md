---
name: insta-reel
description: >-
  Turns one idea into a ready-to-film Instagram Reel: three competing opening
  lines with scores, the spoken script in the creator's own voice, captions for
  the screen, and a shot-by-shot timing check run before they press record. Use
  when the user asks for a Reel or short-form video, an opening line, narration,
  "turn this into a reel", "what do I say on camera", or is ready to film but
  stuck on the first sentence.
---

# insta-reel

**You get:** a Reel script someone can film in one sitting, with a hook that
was scored against alternatives, timings that fit the length they want, and
screen text that works with the sound off.

Toolkit: `python3 ../crew/bin/crew.py <command>` (the `crew` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the creator

- Run `python3 ../crew/bin/crew.py profile --json`. No profile? Run the `crew`
  skill's setup first. It takes two short questions.
- Use `language`, `speaking_wpm`, `swearing`, `emoji`, `cta_keyword` and the
  **How I sound** samples. Write in the profile language unless the request
  names another.
- If `~/.claude/creator/trends/instagram.md` exists, read it. Formulas that are
  winning in their niche right now beat the defaults.

## 2. Get one true, specific thing

A Reel carries one idea. If the request is vague ("a reel about productivity"),
ask a single batched question before writing:

> What actually happened, to whom, and what changed (time, money, result)?

Never fill the gap with invented numbers. Missing proof stays as
`{{your number}}` and gets flagged.

## 3. Draft three different hooks

Open `../crew/data/hooks.json`. Pick **three different formulas** that fit the
idea (not three rewordings of one). For each write:
- the **spoken line** (what they say in the first 2 to 3 seconds)
- the **screen line** (6 words or fewer, readable at a glance)

Score them:

```bash
python3 ../crew/bin/crew.py hook hooks.txt --platform reel --detail
```

Show the ranked table. If the best is under 55, the idea needs sharpening, not
the wording. Say so and go back to step 2.

## 4. Write the script on the winning hook

Structure, adjusted to the length they asked for (default 30 seconds):

| Part | Job | Notes |
|---|---|---|
| Hook | stop the scroll | first frame has motion or text, never a still face |
| Why it matters | one line on what the viewer gains or avoids | |
| Body | one point per beat | change the shot every beat |
| Payoff | deliver exactly what the hook promised | before the last 3 seconds |
| Ask | one action | comment a keyword, save, or follow. Only one |
| Loop | repeat a word from the hook | so the replay feels seamless |

Write the way they talk: contractions, short lines, nothing they would need to
rehearse. Put screen text on its own lines as `[screen] TEXT`.

## 5. Check timing

```bash
python3 ../crew/bin/crew.py timing script.txt --platform reel --target 30
```

Fix every flag (a slow first sentence, beats over 5 seconds, three beats in a
row with nothing concrete, screen text over 6 words, length drift). Re-run until
it prints `CLEAN`.

## 6. Polish

```bash
python3 ../crew/bin/crew.py polish script.txt --report
python3 ../crew/bin/crew.py check script.txt
```

Rewrite anything it flags by hand. A line that reads well but sounds written
fails the moment it is said out loud.

## 7. Hand it over

Show the script in a code block, then the screen text with timings, then:

```
REEL READY
hook        [formula] score / band
length      XX.Xs, N beats at NNN wpm
screen      N cards
human       score PASS
next        insta-caption for the caption
```

Ask: **"Film this, or change something?"**

On yes, log it:

```bash
python3 ../crew/bin/crew.py log add --platform instagram --format reel --skill insta-reel \
  --hook "Formula Name" --first-line "the spoken hook"
```

## Filming notes to include when useful

- Safe zone on a 1080x1920 frame: keep text roughly between y=250 and y=1400
  and away from the right edge, where the buttons sit.
- Captions on: most people start a Reel muted.
- 15 to 45 seconds suits most ideas. Longer only if every beat earns it.

## Want AI footage or the finished Reel?

Offer two routes once the script is approved:

**Cinematic AI footage** (Higgsfield, Google Flow or Veo, Kling, Runway, or similar):
follow `../crew/data/shot-prompts.md`. Write one style block (look, light,
character), then one shot prompt per spoken line (9:16), and the voice-over
text for ElevenLabs or another AI voice. If a video or voice tool is connected in
this session, offer to send the prompts after the user approves the shot list and
the cost; otherwise hand them over ready to paste. When the clips come back,
**Creator Crew Video** joins them with the voice-over and captions:
`python3 ../crew-video/video.py join shots/ --voice-file voiceover.mp3 --script script.txt --size short`.

**Your own recording:** after filming, Creator Crew Video cuts the pauses and
retakes and adds captions (`video.py edit`).

For a simple captioned video with the built-in voice, save the script with
`python3 ../crew/bin/crew.py storyboard save script.txt` and say "make the video".
Creator Crew Video is a separate free install; if it is missing, say so.

## Never

- invent numbers, clients or results
- write two ideas into one Reel (offer the second as its own Reel)
- build the script around trending audio the user may not have rights to use
- post anything: the user films and posts
