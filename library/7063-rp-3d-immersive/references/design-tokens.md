# Phase 6b · Derive the palette and the type pairing

Read [design-system.md](design-system.md) first. That file is the fixed house system: spacing ratio, type scale, tracking, motion, restraint rules, blocklist. None of it varies.

**This file covers the five values that do vary**, the ones marked `DERIVED PER PROJECT` at the top of the token block:

```
--ground   --ink   --accent   --font-display   --font-ui
```

Five values. That is the entire surface on which one build differs from another, and it is enough: a warm handheld resume reel and a cold nocturnal product film built on the identical system look nothing alike, because the palette and the voice carry all of the difference while the structure carries all of the quality.

## Derive, do not default

Before writing any CSS, look at the stills harvested in Phase 1 and answer these in a sentence each. Answer them from the actual frames, not from an imagined mood board.

**What are the dominant colours already in the frame?** A film shot at golden hour has warm practical light in it already. A film shot at night under cool showroom lighting has something else. `--ground` should be a colour the footage already lives in, so the video sits on the page rather than on top of it. Pull it from a real pixel: sample a dark region of a representative still and use that, rather than reaching for `#0A0A0A`.

**Where is the one warm or saturated thing?** That is `--accent`. It has to be something genuinely in the footage: the brass of a lamp, the yolk in a cracked egg, the gold of a clasp, a brake caliper. An accent invented independently of the film will fight every frame it sits next to, and no amount of tuning fixes that. Remember the under-five-percent budget; this colour is rare by design.

**What is `--ink`?** The readable extreme against `--ground`, and usually not pure white or pure black. Pure `#FFFFFF` on a dark ground glares and flattens the film's own highlights. A white pulled slightly toward the footage's temperature, an off-white with a trace of the warm or cool cast in the film, sits down properly.

**What is the pacing telling you about tone?** Fast, punchy cuts want a tighter transition feel within the allowed bands and a more compressed type scale. Long, slow holds want the reveals at the top of the `--d-reveal` band and more air.

**Whose voice is this?** A resume site should sound like the person, not like a luxury brand. A brand film inherits the brand's real palette and type if the user has them, rather than inventing a competing one. Ask for brand assets before deriving a palette that will be overridden later.

## Choosing the two families

Two families: `--font-display` for statements, `--font-ui` for everything functional. The count of two is fixed. Which two is the decision.

- The display face carries the voice. A serif reads as heritage, editorial, considered. A wide grotesque reads as modern and industrial. A condensed face reads as urgent. Choose against the footage, not against fashion.
- The UI face should be quiet and boring on purpose. Its job is labels, captions, timecodes and body copy at small sizes without competing.
- The display face may **not** be Inter, Poppins, Montserrat, Roboto, Open Sans, Lato or Nunito. See the blocklist for why.
- At most two weights per family. A family used at four weights reads as indecision.
- Self-host or use `next/font` so the faces load without a flash and without a third-party request on the critical path.

## State the derivation out loud

Before building, write one line that makes the choice visible and correctable:

> "The footage is warm, handheld, and shot mostly indoors under practical light, so the ground is the deep brown of the unlit worktop at 00:14, the accent is the copper of the pan rim that recurs through the middle act, and type pairs a humanist serif for statements with a plain grotesque for everything functional."

This costs one sentence and it is the difference between a derived palette and a defaulted one. It also gives the user something specific to disagree with, which is far more useful to them than a finished page they vaguely dislike.

## Worked examples, for calibration only

These are answers to the questions above for specific footage. They are not house styles and reusing one wholesale on unrelated footage is the mistake this file exists to prevent.

| footage | ground | accent | display face |
| --- | --- | --- | --- |
| Nocturnal luxury car film, warm metallic highlights on dark showroom | near-black with a green cast | champagne gold, from the trim | Cormorant Garamond |
| Pastry production, flour-dusted, daylight | warm paper white | egg-yolk amber, from the wash | a high-contrast didone |
| Jewellery macro, cool key light on velvet | deep neutral charcoal | the metal itself, warm | a fine-stroked serif |

Note that two of the three are dark and one is light. Dark is not a requirement of the system. It suited that footage.
