# Reference study

Use when: the user supplies reference clips or says "like this film". Goal: find **how it is designed**, then design something else with that knowledge.

## 1. Look properly
Twelve frames hide the design. Make two kinds of sheet and open both:
- **Whole film:** `node tools/contact-sheet.mjs <clip> --out refs/<name> --count 36 --cols 6`
- **Each interesting join:** `node tools/contact-sheet.mjs <clip> --out refs/<name>-j1 --range 4.9-5.9 --count 10 --cols 10`
- **Pace numbers:** `node tools/reference-profile.mjs <clip>`. Soft joins hide from cut detection: `node tools/join-profile.mjs <clip>` lists them with lengths (about one in seven is false); use its times for the strips, and trust the strip.

Use files the user supplies. Do not download from video sites.

## 2. Write it down (one page per film)
| Question | Record |
|---|---|
| Ground plan | the order of grounds, and what changes when the ground does |
| Density | which frames are full, which are nearly empty |
| Motif | what repeats, and whether its state means something |
| Hero | how the product is shown: macro component, object, full screen |
| Type | sizes used, what is emphasised and how (colour, weight, scale) |
| Joins | for each: what is carried, first and last frame time, where the eye is |
| Ending | what is called back, how long the last frame holds |
| Weak points | frames you would not repeat, and why |

Say what you did not observe: easing from stills is a guess, and sound needs listening.

## 3. Translate
For each idea worth having, write: **device > why it works there > what in our product could do that job > how ours will differ.** If the third column is empty, drop the idea.
Example: "ring opens when the result is stale > a state you can see > our lock has an open and a shut state > the bolt is the motif, in its own steel".

## 4. Limits
Take structure, pacing and technique. Never take a film's shots in sequence, characters, artwork, wording, music, logo treatment or signature look. Combine ideas from at least two references, and change the carrier, the ground plan or the mode. If the user asks for a direct copy of someone else's film, offer this route.

## Check
Put our sheet beside the reference sheet. A stranger should see shared craft, not the same film. Record the sheets in `evidence/`.
