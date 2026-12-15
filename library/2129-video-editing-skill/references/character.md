# Moni, vedit's own character

Moni (মণি, "jewel") is an ink drop wearing a fountain-pen nib: thoughtful, a little shy, the editor's editor. It is
an original design for vedit. The owner picked it on 2026-11-11 from three concepts; the concept sheets are in
`anim/character/concepts/`. Moni is drawn in code (`anim/character/moni/rig.js`), so it stays sharp at any size and
takes any emotion, view or act. Every frame is a pure function of time, so a re-render gives the same picture.

Never use or imitate Clawd or any other brand's mascot. Moni is the owner's character.

## What Moni can do

| | |
|---|---|
| Views | front, three-quarter and side (both ways), back; `turn` (-1..1) blends between them |
| Emotions (24) | neutral, happy, joyful, excited, proud, love, surprised, shocked, curious, thinking, confused, skeptical, sad, crying, worried, scared, angry, annoyed, shy, sleepy, bored, determined, relieved, disgusted |
| Extras that come with an emotion | sparkles, hearts, `!` and `?`, sweat, tears, steam, zzz, a shake, and Moni's own sadness: an ink drop running down its side |
| Mouth shapes (9) | X rest, M (m b p · ম ব প), A (a · আ া), E (e i · ই এ), O (o · অ ও), U (u w · উ), F (f v · ফ), L (l t d n · ল ত দ ন), S (s ch k · স চ ক) |
| Acts (15) | wave, point, point_left, nod, shake, shrug, cheer, hop, think (hand to the chin), write (writes in the air with its nib and leaves an ink trail), bow, present (open arms), hold, lookat, turn |
| Idle | breathing, a slow sway, seeded blinks (sometimes a double blink) and glances; while speaking, a small bob on the loud syllables |
| Looks | `flat` (default, fast) and `painted` (brush texture inside the body, a hand-inked outline that boils on twos) |
| Lettering | speech bubbles that highlight the word being spoken. Bangla wraps at spaces only (a cluster is never split), uses Hind Siliguri with taller lines for the vowel signs, and never gets letter spacing |
| Keyline | `--keyline` adds a light outline, for dark footage |

The model sheet shows all of it: `vedit character sheet --out moni_sheet.png`.

## Commands

| Command | What it does |
|---|---|
| `vedit character perform <p>` | Moni acts the edit's first voice-over clip, lined up with it, as an overlay. The defaults suit most edits |
| `... --clip vo2` / `--voice <voice.json \| transcript.json \| piece>` | another voice: a clip, a transcript, or an animated piece's voice |
| `... --line hi` / `--from 3.2 --to 9.8` | one line, or a stretch of the voice |
| `... --place auto\|right\|left\|center\|x,y --height 0.22` | where Moni stands (the ground point) and how tall it is, as fractions of the frame |
| `... --bubble --keyline --look painted --emotion happy --cues cues.json` | a speech bubble, the outline, the look, the base mood, the acting |
| `vedit character check <p>` | the lip-sync sheet: frames at word onsets and in pauses, labelled. Look at it before rendering |
| `vedit character still --emotion joyful --act wave --say "হ্যালো!" --transparent --size 1080x1080` | one picture: a sticker, an end card, a thumbnail cut-out |
| `vedit character emotions` / `acts` | the names |

The overlay is an ordinary MG composition: the rig and the stage are copied into the project
(`custom/character/moni/`), so it renders with the edit (`vedit mg render`, or the full render) and plays in the
Studio.

## Placement

`auto` follows the frame:

- **Vertical:** Moni stands clear of the platform buttons (bottom fifth, right edge) and just above the captions,
  at x 0.72 and 0.22 of the frame tall.
- **Wide:** it stands in the bottom corner beside the captions, 0.32 tall.

`perform` warns when Moni crosses the captions or the platform UI. When Moni stands on the right half, its acts are
mirrored, so it waves and points into the frame.

## Lip sync

The mouth comes from two things:

1. **The words' timings.** Each word's spelling gives its mouth shapes:
   - Latin: digraphs (th, sh, ch, oo, ee...) and a silent final e.
   - Bangla: vowel signs, consonant groups, the inherent vowel (O) after a bare consonant except at the end of a
     word, and the hasanta.

   Vowels hold twice as long as consonants. Each shape blends into the next in the last third of its slot. The mouth
   rests between words.
2. **The voice's loudness**, measured at 30 fps in a 30 dB window under its loud syllables, with a short release.
   It opens the jaw, so the mouth shuts in pauses inside a word.

Spelling is not pronunciation, so English words like "though" can come out slightly wrong. When a word matters, set
its shapes by hand: add `"v": ["O", "L"]` to that word in the overlay's `mg.data.track.words`. Always look at
`vedit character check` before the render, and verify on real frames.

## Acting

The acting comes from cues, on the voice's clock (seconds from the start of the voice):

```json
[{"t": 0.2, "emotion": "excited"}, {"t": 0.3, "act": "wave", "dur": 2.0},
 {"t": 4.1, "emotion": "thinking"}, {"t": 6.8, "act": "write", "dur": 2.4}, {"t": 9.0, "act": "nod", "dur": 0.9}]
```

Emotions blend over 0.3 s. Acts ease in and out over 0.25 s. An act's own mood (a wave is happy) shows only over a
mild emotion (neutral, happy, curious), so a stronger chosen emotion is kept. In an animated piece, `emotion` and
`act` keys on a script line become cues at that line.

With no cues, a light default applies:
- a greeting line gets a wave;
- a question gets curious and a hand to the chin;
- an exclamation gets excited and open arms;
- every other line is happy;
- the end gets a nod.

Write real cues for anything that matters. Moni should react to what is said: the payoff, the surprise, the joke.

## In animated pieces

Add `"character/moni/rig.js"` after `"kit/core.js"` in the piece's `piece.json` `"build"` list. Then, in a scene:

```js
const track = MONI.fromVoice(VOICE, { x: 760, y: 1500, scale: 2.2, mirror: true });
MONI.draw(ctx, MONI.at(t, track));     // one call per frame; MONI.say(ctx, text, {...}) for a bubble
```

`MONI.draw(ctx, state)` also takes a hand-made state (`{emotion, view, arms: {l: [x, y], r: [x, y]}, mouth, ...}`)
for a single pose.

## Design rules

- Keep the palette:

  | Part | Colour |
  |---|---|
  | body | #22396B |
  | edge | #121F3D |
  | shine | #4C6FB0 |
  | nib | #E2B54A and #9C7417 |
  | cheeks | #E86A92 |

  The nib hat is always on. The drop's point is under the hat.
- Moni never talks for the owner without a script the owner approved; it is a presenter, not a fake person.
- New emotions, acts or costumes go into `rig.js`. Look at the sheet after each change, and keep the 24 emotions
  readable at 96 px tall.
- Credit: the shape of the rig follows ideas from John Heibel's ClaudeAnimationBase (MIT): views, an emotion set,
  mouths, emotes, model sheets, contact-sheet checks. The code and the character are vedit's own (`ATTRIBUTIONS.md`).
