# Composition: fill the frame with one idea

Read this before choosing a concept and again before rendering. `taste.md` says what to avoid; this says what to put
in the frame. Phase 0 evals lost 4 of 8 briefs to "restraint that reads as unfinished": half-empty slides, text-only
stories, a product video with no product. Restraint means one idea, not an empty canvas.

## The five rules

1. **No empty half-frames.** No single empty block taller than 30% of the frame. Stories may leave one planned empty
   block for a sticker; name it in the brief card. `medialab check` measures this ("empty band": WARN at 30%, FAIL at 40%).
2. **A hero on every slide or frame.** Each one has one element that is clearly biggest and most important: a photo
   subject, an illustration, a huge number, a product shot, a chart, or a headline set very large. Copy that only
   explains the hero is support, never the hero itself.
3. **Show the product when there is one.** A café offer shows the drink. An app shows its screen (mock it if needed),
   and a sale shows the thing on sale. Text that only describes the product loses to a picture of it.
4. **One visual idea per piece, tied to the topic.** Examples: rain and an umbrella for a monsoon gig, a battery that
   shivers for "phones die in the cold", crossed-out cards for "deleted 80%". "Photo + text" is a layout, not an idea.
5. **Fill the canvas to the target density** (below), then check it at 160 px wide.

## Illustrate, photograph or type-only?

| Use | When | Avoid when |
|---|---|---|
| **Real photo** (yours or CC0) | Mood, place, people, food, events that happened | The subject is abstract (a rule, a feature), or no photo fits the exact topic. A generic stock photo is worse than a drawing. |
| **Illustration** (shapes drawn in code) | Abstract ideas, products that don't exist yet, playful events, explainers | It drifts into clip-art: keep shapes bold and few, in 2-3 colours |
| **Type-only** | A quote with strong words, a manifesto, a single huge number, a data story | Offers, products, events and thumbnails: they need a picture |
| **Mock UI** | Apps and tools | A tiny screen: the UI should be at least 60% of the frame width |

## Density targets per format

| Format | Hero size | Text | Empty-block limit |
|---|---|---|---|
| Carousel slide (4:5) | hero ≥ 40% of the slide | headline ≥ 64 px, body ≥ 36 px at 1080 wide; ≤ 30 words | 30% |
| Cover slide | hero ≥ 55%; promise ≤ 8 words | headline ≥ 80 px | 25% |
| Poster / feed post | hero ≥ 50%; every brief fact present | title ≥ 120 px; facts ≥ 40 px | 25% |
| Story (9:16) | hero in the middle 60%; sticker space named | inside y 250-1500 | 30% for the sticker block only |
| Thumbnail (16:9) | subject ≥ 40% of the width | ≤ 4 words, ≥ 90 px at 1280 wide | 20% |
| Short / launch frame | something moving or changing every 2-4 s | captions in y 1100-1450 | 30% on any frame |
| Quote card | the words or the photo is the hero, not both competing | ≥ 52 px | 35% (a quote can breathe) |

## Hook and thumbnail gates (must pass before handoff)

- **Hook on screen in frame 1 / slide 1.** The first frame shows the promise as text and as a picture. A black or
  logo opening fails.
- **Topic readable at 160 px.** Open `small-01.png` from `medialab review`. A stranger must be able to say what the
  video or post is about from that image alone. "-80%" alone fails: it reads as a sale. "DELETED 80% OF MY PORTFOLIO"
  passes.
- **Story, not aftermath.** The thumbnail shows the transformation (before → after) or a person with stakes, not just
  the destruction or the result alone. Every word on it comes from the title, script or brief: no invented claims
  (`formats/thumbnail.md`, "Story rule").
- **Title + thumbnail tell one story without repeating each other.** The thumbnail shows what the title leaves out.

## Captions

- Chunks never cross a sentence end. Use `scripts/captions.py --script script.txt`, then verify with
  `medialab captions script.txt captions.ass`. A chunk like "POWER FAST THE" ("...power fast. The...") reads as garbled.
- Captions appear on every spoken frame, including the last line. End cards carry the name or the payoff, not an empty background.
