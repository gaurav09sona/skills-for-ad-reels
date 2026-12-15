# Rebuild the Viral Video for the User's Brand

You have a deconstruction (previous prompt) and a one-line brand/topic the user gave you. Produce a rebuild — a video that uses the original's STRUCTURE and MECHANICS, but NOT its surface-level content or voice.

## Inputs you should already have

- The deconstruction (sections 1–9).
- Brand and topic in one sentence (e.g. "An insulated cup brand launching a matte-sand colorway for outdoor-adventure buyers.")
- Any constraints the user named (length, platform, brand-mark visibility).

## Output

```
# Rebuild — <brand>: <topic>

**Original mechanic we're keeping:** (1 line — pulls from deconstruction §1 + §8)
**What we're explicitly NOT copying:** (1 line — pulls from deconstruction §9)
**Target platform & duration:** (e.g. IG Reel, 9:16, 8s)

## Shot-by-shot script

| Shot | Time | Visual | Audio | On-screen text |
|---|---|---|---|---|
| 1 | 0:00–0:01.5 | … | … | … |
| 2 | 0:01.5–0:03 | … | … | … |
| … | | | | |

## Caption draft

(One paragraph, ≤200 chars for the visible cutoff, then expansion. Match the user's brand voice — NOT the original creator's voice.)

## Higgsfield video prompt

Use templates/higgsfield-rebuild-prompt.md. Single-action prompt — Higgsfield works best on one coherent action across 5–8s. If the rebuild needs a multi-shot structure, render the dominant shot as the Higgsfield prompt and document the cut sequence above.
```

## Rebuild rules

- **Keep:** hook archetype, pattern-interrupt cadence, payoff shape, CTA mechanic.
- **Change:** subject, setting, voice, specific words, music.
- **Never copy verbatim:** captions, on-screen lines, phrasings. Paraphrase the structure, write fresh language.
- **One mechanic per rebuild.** If the original used 3 stacked mechanics (curiosity-gap + status-transfer + comment-bait), pick the one that maps cleanest to the user's brand and audience.
- **Resist on-the-nose.** If the original was about a sushi chef and the user makes insulated cups, don't rebuild it as "an insulated cup chef." Translate the mechanic to the brand's actual world.

## Length discipline

- ≤8 seconds for the Higgsfield render (the model's sweet spot).
- Full edit can be longer; the Higgsfield prompt is for the dominant shot only.
- Cut anything that doesn't earn its time. If shot 4 is "supporting," it dies first.

## Sanity check before delivering

- Read the rebuild caption. Does it sound like the brand or like the original creator? If it sounds like the original creator, rewrite.
- If you removed every brand-specific word, would the rebuild still make sense for the user's audience? If not, it's too generic.
