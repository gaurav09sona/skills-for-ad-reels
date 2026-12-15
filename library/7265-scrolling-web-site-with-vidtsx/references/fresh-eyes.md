# Fresh eyes: an independent critic gates the deploy

The builder cannot judge its own page. It knows what it meant, so it sees the intent, not
the screen. On one build in this skill's history, the builder's rubric scored 8.1 and
every automated check passed, yet the owner's verdict was "it looks like AI slop". The
rebuild passed every check again, and the verdict was "too simple, no animation, no video".
Both times a person caught what the builder could not.

So after the sweep passes, a critic that never saw the build judges the screenshots and
gates the deploy. A first critic judges the first screen alone, before the rest of the page
is built on it (section 8). The tells a script can measure are already checked by
`scripts/verify.mjs` (`ai-tells.md`), so the critic spends its eyes on taste.

## 1. Who the critic is

- **A fresh agent, never a fork.** Spawn it with the Agent tool as a new general-purpose
  agent. A fork inherits the builder's whole context and is anchored the same way.
- **It sees only the evidence:** the review pack (section 2) and the one-paragraph brief
  (section 3).
- **It never sees** the spec, the code, the concept pitch, the builder's scores or this
  conversation. Anything the builder explains is anchoring.
- **A new critic every round.** One that judged round 1 is invested in its own advice.

## 2. The evidence: the review pack

After `scripts/verify.mjs` passes on the served production build:

```bash
node scripts/review-pack.mjs shots/ review/ --url http://127.0.0.1:5199 --pin .story
```

`--pin` takes the selector of a pinned scroll story, if the page has one.

| File | Shows |
|---|---|
| `desktop-sheet.jpg` | every section at 1440x900, in scroll order |
| `phone-sheet.jpg` | every section at 390x844, in scroll order |
| `motion-desktop.jpg` | the first screen at 0.4, 1.5, 3, 6 and 9 s, no scrolling |
| `motion-phone.jpg` | the same on a phone |
| `scroll-desktop.jpg`, `scroll-phone.jpg` | with `--pin`: the pinned story at 10, 30, 50, 70 and 90 % of its scroll |

The strips matter: a still sheet cannot show "nothing moves", and a page that is identical
across five frames is static whatever its CSS says. The scroll strip does the same for a
pinned story: the section sheet catches it at two points, and its idea may happen between
them. Evenly spaced stops, never frames the builder picks.

## 3. The brief (the only words the critic gets)

One paragraph, facts only:
- the business and what it does;
- the visitor, and where they arrive from;
- the one action the page wants;
- the language and direction;
- whether the brand, photos and phone are real or a demo.

Add the owner's recorded verdicts on past builds, **verbatim**, when they exist (from
memory or a taste file). They are the bar. Never add what the page is "trying to do".

## 4. The critic prompt (send as written, fill the braces)

```text
You are a senior creative director reviewing a website before it goes live. You did not
build it and owe it nothing. Judge only what you can see.

The brief: {one paragraph from section 3}
{The owner's past verdicts, verbatim, if any: "..."}

Evidence (open every file with the Read tool and look at it before judging):
{absolute paths of desktop-sheet.jpg, phone-sheet.jpg, motion-desktop.jpg, motion-phone.jpg,
 and scroll-desktop.jpg, scroll-phone.jpg when the page has a pinned story}

Judge in this order:
1. The swap test. Put a competitor's name on this page. Does it stay true? If yes, it is
   a template: say so.
2. Template tells (AI slop). List every one you see:
   - the skeleton hero, then 3 stats, 3 steps, 3 cards, an FAQ and a dark CTA band;
   - every section opened by the same small eyebrow and a two-tone "X. Y." heading;
   - everything in threes;
   - glass pills, numbers in rounded squares, rounded soft-shadow cards as the only
     component;
   - slogan cadence instead of a voice;
   - generic stock-like or AI photos;
   - text that repeats the picture.
3. Too-simple tells. List every one you see:
   - the first screen is identical across the motion frames (nothing moves);
   - no image or video in the first screen;
   - one flat component repeated down the page;
   - it reads like a document or an app screen, not a designed site;
   - no depth or light;
   - every section the same tone.
4. Score 1-10:
   - first glance (one focal point in 3 seconds);
   - signature (one thing worth a screenshot);
   - typography; composition; colour and light; media; motion (from the strips);
   - mobile; copy (specific, believable); polish.
5. What a first-time visitor on a phone would say about it, in one sentence.

Answer in exactly this shape:
VERDICT: SHIP | FIX | REDO-CONCEPT
SWAP TEST: pass | fail, and why in one line
SLOP TELLS: ...
TOO-SIMPLE TELLS: ...
SCORES: first glance n, signature n, typography n, composition n, colour n, media n,
  motion n, mobile n, copy n, polish n (average n)
TOP 3 FIXES: for each, the screenshot, what is wrong, the concrete change (values, not
  adjectives)
VISITOR: "..."

Rules for the verdict:
- REDO-CONCEPT if the swap test fails, or two or more slop tells, or two or more
  too-simple tells.
- SHIP only if the swap test passes, at most one tell in total, the average is 8 or more
  and nothing is under 7.
- FIX otherwise.
Be specific and unsentimental. No praise padding.
```

## 5. How the verdict gates the build

| Verdict | The builder does |
|---|---|
| SHIP | Deploy. Report the critic's verdict and scores next to the URL and the audit table. |
| FIX | Apply the top 3 fixes, re-run the sweep, rebuild the pack, then a **new** critic. Up to 3 rounds. |
| REDO-CONCEPT | Back to STEP 0's pitch with a different concept, not polish. Tell the user why, in the critic's words. |

- The builder never overrules the critic. Only the user does, and the user's verdict also
  outranks a SHIP.
- Stop early when the rounds stall: if the average moves less than half a point and the new
  top 3 asks for things the builder cannot make honestly (real photos, a real job, real
  proof), hand the decision to the owner with a preview link instead of polishing on.
- When the critic and the builder's own rubric disagree, the critic wins. That
  disagreement is the reason the critic exists.
- Report honestly: "the critic said FIX twice, then SHIP". Never just "passed".
- Cost: one agent reading four to six images, about a minute. A REDO is cheaper before the
  owner sees it than after.

## 6. Calibration

A critic is only worth its agreement with the people the sites are for. Before trusting
it on a new kind of client, run it blind on past builds the owner already judged. It
must reject what they rejected. Results so far are in section 7.

## 7. Calibration results

Blind test, 2026-11-02. Three fresh critics were each given one version of the same
landing page (a Hebrew leak-detection demo) under a neutral name, with an identical brief
and the owner's two past verdicts quoted as the bar.

| Version | Owner's verdict | Critic | Average |
|---|---|---|---|
| v1: the template skeleton | "it looks like an AI slope" | REDO-CONCEPT, 7 of 7 slop tells | 5.9 |
| v2: a flat WhatsApp thread | "too much simple, no animation, no video" | REDO-CONCEPT, 5 too-simple tells (a frozen first screen, an app clone) | 4.6 |
| v3: cinematic, a thermal tile scene | not rejected | REDO-CONCEPT: the swap test failed, plus 2 slop tells | 6.4 |

- **It matched both rejections** and ranked the three in the owner's order. Unprompted, the
  v1 critic proposed the concept that v3 later used.
- **It is stricter than the owner on v3.** The fair parts:
  - two-beat slogan headlines;
  - a colour-cycling gradient headline and a shine border, read as library effects;
  - mobile bugs: a phone mockup cut off at the fold, and narrow CTAs.

  The debatable part is the swap test on a demo brand. An invented business has no
  person, place or proof, so its claims are the category's claims however good the
  concept. A real client's specifics (their name used as an idea, their towns, their
  reply time, their guarantee) are what pass it.
- **Use:** the critic is reliable at catching template and too-simple pages, and its fix
  lists are concrete. Treat its SHIP bar as above the owner's; when the owner and the
  critic disagree, the owner decides.

Second run, 2026-11-11: the same landing rebuilt from the v3 critique, judged by a new critic
each round, with the scroll strip added to the pack.

| Round | Verdict | Average | What it asked for next |
|---|---|---|---|
| 1 | FIX, swap test passed "only just" | 6.9 | open on the thermal state, a path for the water-bill ad, no black bars mid-flip |
| 2 | FIX, swap test passed | 7.1 | the image first on phones, one report card instead of two, a close that is not a glow |
| 3 | FIX, swap test passed | 6.9 | believable imagery (damp does not stain glazed tile), a real pipe in the opened hole, no phone mockup on desktop |

- **Naming did it.** The swap test flipped from fail to pass when the brand name became a
  drawn line (the stain's tide mark, then the pipe, then into the WhatsApp button) and the
  headline used the name as an idea.
- **The scores plateau near 7 on a demo.** Each critic accepted the earlier fixes and found
  a new top 3, and by round 3 the asks were assets: generated photos that a trade eye
  rejects. Code cannot fix those, so that is where the owner takes over.

## 8. The hero review: one critic before the rest of the page exists

Most of the critic's findings across both runs were about the first screen, and each was
fixed after the whole page had been built around it. So the first screen gets its own fresh
critic first (an idea from Hallmark's hero review, MIT, rewritten here).

**When:** in STEP 2, once the nav and the first screen are built and serve, before any
section below the fold.

**The evidence:**

```bash
node scripts/review-pack.mjs --hero review-hero/ --url http://127.0.0.1:5199
```

That writes `hero-sheet.jpg` (the first screen at 1280x800, 1440x900, 1920x1080 and 390x844)
plus the two motion strips. Run `scripts/verify.mjs` first only if it already passes on the
partial page; the hero review does not wait for it.

**The critic:** a NEW general-purpose agent, as in section 1, with the section 3 brief and
this prompt:

```text
You are a senior creative director reviewing the first screen of a website that is still
being built. Nothing below the first screen exists yet: that is not a finding. You did not
build it and will not be told why anything is the way it is. Judge only what you can see.

The brief: {one paragraph from section 3}
{The owner's past verdicts, verbatim, if any: "..."}

Evidence (open every file with the Read tool and look at it before judging):
{absolute paths of hero-sheet.jpg, motion-desktop.jpg, motion-phone.jpg}

Ask:
1. Does the headline say something only this business could say, in about seven words?
   Put a competitor's name on it: does it stay true?
2. Is the business's strongest real thing (its work, its place, its product doing its job)
   on this screen, big? Delete the picture in your head: if the screen says the same
   thing, the picture is too weak or too small.
3. Does the composition fill the screen at every size, or stop early over a band of
   nothing? At 1920, extra air around a capped container is fine.
4. Template tells: a small label or pill above the headline, a gradient blob, an empty
   coloured box where a picture should be, a centred stack of headline, line and two
   filled buttons, a drawn browser or phone window standing in for the product, a row of
   counting marks.
5. On the phone: are the headline, one sentence and the action visible without scrolling?
6. From the motion strip: is anything alive, and does it settle?

Answer in exactly this shape:
HERO: SHIP | FIX
FINDINGS: at most five, worst first, each naming the screenshot, what is wrong, and the
  concrete change (values, not adjectives)
MISSING MATERIAL: one line on what the owner could supply that would lift it, if anything
Never ask for copy, an action or a picture the page does not have: name it under MISSING
MATERIAL instead. Be specific and unsentimental. No praise padding.
```

**The builder:** on FIX, apply the findings, rebuild the hero pack, and score each finding
against the new shots yourself: resolved, partial or unresolved, with a reason. Send it to a
new critic again only if a finding was structural (the headline, the picture, the
composition). Then build the rest of the page. Record the outcome in the spec, for example
"hero review: FIX, 4 findings, 4 resolved", and report it with the final verdict.
