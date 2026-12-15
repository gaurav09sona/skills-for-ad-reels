# Accessibility of generated media: pictures, voices and clips

Read when a picture, voice or clip came from a model and goes out under a
client's name. Verified: 2026-12-14. Tags: [S#] source; [judgment];
[run here]; [not run].

## What was run, and what was not

- Run here: the flash count and contrast ratios in
  [photosensitivity and contrast](photosensitivity-and-contrast.md); the
  flicker index in
  [generation metrics](
../../../generation-specialist/library/open-generation/generation-metrics.md).
- Not run: a screen reader on a page, since this host has none. Alt text
  rules are the W3C's; the rest are pack rules.

## 1. Each kind of generated media

- A picture: needs a text alternative on a page. W3C separates informative
  images (describe what they convey) from decorative ones (empty text
  alternative) [S7446]. Alt text states the purpose, not "AI image of".
- A voice-over: needs captions and a transcript; a generated voice has no
  script the viewer can read unless it is supplied [S7442] [S7443].
- A clip: needs captions, description if the picture tells the story,
  and the flash and flicker checks above.
- A song or an effect: captioned by role if it matters [S7442].

## 2. The generated-media rules [judgment]

1. Generated text inside a picture is unreliable (Arabic especially);
   never let it carry a claim, and put real text in live type, which a
   screen reader and a translator can read.
2. Every generated clip gets the flash count and the flicker screen before
   the edit.
3. Write alt text from the approved picture, after any repair, not from
   the prompt: the prompt describes what was asked, not what came out.
4. A generated voice is labelled as the agency labels a synthetic voice;
   the label is in the caption or the credits as well as in the file
   metadata ([provenance and labels](../../../gemini/synthid.md)).
5. Keep the written script and the prompt in the hand-over so a
   description writer or a captioner starts from text, not from the audio.

## 3. Choosing

- Alt text fits: a page, an email, a post that allows it; for a flat
  poster, put the words in the post text.
- Live type over a generated picture fits: any message; baked text fits
  nothing that carries a price, a date or a claim.
- A transcript fits: a spoken piece of 30 seconds or more; for a very
  short spot, captions are enough.
- Skipping a flash screen fits nothing; it is a minute's work.
