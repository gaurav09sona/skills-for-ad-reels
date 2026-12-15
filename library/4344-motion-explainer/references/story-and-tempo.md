# Story and tempo

The motion must tell the story. Decide the arc and the colours before choosing a single technique: the same whip
reads as panic in red on black and as confidence in the accent on a colour field.

## The arc

| beat | job | motion language | share of the film |
|---|---|---|---|
| **hook** | stop the thumb in the first second: a word at full strength on frame 0 | a type wall, a whip, a slam, a burst | about 7% |
| **the problem** | name the pain in the site's words, under pressure | hard slams with no bounce, jitter, a wall of the problem word, hits that come faster | 10 to 15% |
| **the turn** | the X crashes through the problem line, then the answer's colour floods in | crash, then iris from the X | one beat |
| **the answer** | the product's name and promise, as a release | drops and squashes that spring, the accent colour | 7 to 10% |
| **features / walkthrough** | 3 or 4 features or steps, on the real screens | beat cuts, pushes, highlights, taps, colour worlds | 35 to 50% |
| **proof** | one thing the site can back up: a published number, a before and after | a count-up stat, a versus card | 10% |
| **CTA** | the site's own call to action, clicked | the button pops, a cursor clicks on the beat, the URL types | 10% |
| **lockup** | the brand resolves | starburst, the name reveals, the tagline rises | 8 to 10% |

A site with no problem statement: open on the promise (a type wall or a slam of the h1) and skip the strike. A site
with no number: skip the stat (never invent one); use a versus card or a race for the proof instead.

## Beat budgets (120 BPM: 2 beats a second)

| length | beats | shape |
|---|---|---|
| 15s | 30 | hook 4, problem with strike 6, answer 4, one screen 6 (or beat-cuts 4 + 2), CTA 5, lockup 5 |
| 30s | 60 | hook 4, problem 7, answer 4, beat-cuts 4, screen 7, proof 6, second screen or title 5, whip-word 3, CTA 7, lockup 6, plus 7 spare for longer headlines or a race |
| 45s | 90 | burst 4, problem 8, answer 5, beat-cuts 5, screen 8, versus 7, stat 4, screen 8, title 4, morph 4, whip-word 3, CTA 7, lockup 6, plus 17 spread over the screens and headlines |

With music at another tempo the same beats take a different time: `node build.mjs` prints the END and a SIGN-OFF
line with how many beats to add or remove to hit `"length"`.

## A worked 15-second 9:16 brief

```json
"scenes": [
  { "type": "type-wall", "word": "LATE" },
  { "type": "headline", "lines": ["Still chasing", "!invoices!", "by email?"], "strike": true, "field": "LATE", "beats": 6 },
  { "type": "headline", "lines": ["Get paid", "*on time.*"], "beats": 4 },
  { "type": "screen", "title": "Send. Remind. Get paid.", "shots": [ { "shot": "hero", "highlight": "cta-1", "tap": "cta-1" } ], "beats": 6 },
  { "type": "cta", "lines": ["Start your", "*free trial.*"], "button": "Start free trial", "beats": 5 },
  { "type": "lockup", "tagline": "Get paid on time.", "beats": 5 }
]
```

(The words here are an example of the form. Yours come from your site.)

## Tempo rules

1. **No picture holds still for more than about 1.2 seconds.** Holds stay alive with a slow push, a drift, a
   breathing width wave, a pulse on the beat. `tools/qa_scan.sh` runs ffmpeg's freezedetect at 1.2s on every render.
2. **Every cut is punctuated**: whip, hard colour cut, iris, truchet, push, flash. No crossfades.
3. **Hits land on the beat or the word.** Words land on half beats (text-only) or on their spoken syllable
   (narrated). Scene changes land on beats. The build prints `tempo:` with any gap over 1.2s without a hit.
4. **Accelerate into the turn.** Before the X crashes, pressure hits come faster and harder (the strike does this
   for you). Then the crash, then the flood.
5. **Release into order.** After the turn: centred compositions, springy settles, the accent colour.
6. **Entrances are fast** (0.2 to 0.45s, expo.out and power4); exits faster (0.14 to 0.23s).
7. **Frame 0 is the thumbnail.** The first scene's first word is already landed on frame 0.
8. **Spend the big transitions at the turns** (iris after the strike, truchet into the product, dive into the CTA).
   Whips, cuts and pushes carry everything between.

## Palette as story

- **The problem** lives in the look's dark theme with the problem (alarm) colour: red, coral, signal red.
- **The answer's colour arrives AS the transition** that ends the problem (the iris that eats the X). From then on
  the accent means "the answer". Keep the problem colour out of the answer half.
- **Sections own a colour** (the screen scenes cycle the look's world colours), so the viewer always knows where they
  are.
- **Relief is confetti**: specks in the accent on the lockup (looks that allow it).

## Per-beat checklist

- What is the one idea of this beat, and which word carries it? That word gets the accent (`*word*`).
- Problem or release? That decides the palette and whether it bounces.
- What moves during the hold?
- Is every word on screen from the site (or the user)?
- Is anything readable under a caption or the platform's buttons? (safe-zones.md)
