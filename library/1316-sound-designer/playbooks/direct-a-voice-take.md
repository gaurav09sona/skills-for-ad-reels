# Direct a voice take

Read when preparing the text and settings of generated speech and when
choosing between takes.

**Trigger:** a voice is cast and lines are due.
**Inputs:** `copy-deliverable` (the lines), `rough-cut` (slots),
the locked voice, `arabic-brand-sheet` where needed.
**Output:** per line, an accepted take with its asset id, seed and
duration, in the `voice` rows.

## Steps

1. Prepare the script for the ear: numbers and prices as words, brand
   names keyed, one idea a sentence, no abbreviation. Done when a
   reader aloud would not stumble. See
   [models](../frameworks/speech-models-and-settings.md).
2. Cut the script into lines at the picture's beats; one request per
   line, or per 2 to 3 sentences, so a bad line is remade alone.
3. Write the brief to the `generation-specialist`: model, voice id,
   language code, settings, seed, previous and next text, the line,
   target seconds. Done when a request could be made from it alone.
4. Judge each take on four counts: words (transcript equals script),
   name, delivery (fits the line's weight), seconds (within 4 per cent
   of the slot). Done when all four pass or the fault is named
   ([faults](../frameworks/generated-audio-faults.md)).
5. Choose between passing takes by the one that sits best beside its
   neighbours, not the best alone.
6. Level lines to the voice target; trim breaths; fade 2 to 3 frames.
7. Record the take: asset id, seed, duration, the transcript check.

## Decision points

- Two attempts fail on one word: rewrite the word with the copywriter.
- A line sounds flat: lower stability 0.1, change the sentence, add a
  tag that describes a voice quality; never shout through capitals.
- A take is good but 5 per cent long: ask for a cut word.
- A number line fails twice: write the number as words and set
  normalisation `on`.
- Max attempts: the plan's `attempts` row (1 or 2). Past it, ask the
  Director; you do not spend.

## Quality gate

Transcript check per line is stored; each take's seed and settings are
recorded; the film's voice reads as one voice.

## Choosing

- One request per line when lines are separate beats; one per two or
  three sentences when the line must breathe as one. A whole script
  in one request fits only a flat long read and costs the remake of
  everything for one bad word.
- A flat take: first rewrite the sentence, then lower stability by
  0.1, then add a voice-quality tag. Volume or capitals do not fit.
- A name that fails twice: dictionary alias, then respell; never a
  third paid attempt (the plan's attempts row rules).
- A take 5 per cent long: ask for a cut word; speed is the last
  resort and stays within 0.9 to 1.1.
- A matching set of lines made on different days: send previous and
  next text or request ids; a seed alone does not hold the voice.

## Failure modes

- Judging by the first ten seconds.
- A take chosen for energy that clashes with the music.
- Direction spoken aloud in the take.
- Mixed models inside one film: a visible join.

**Effort:** about 5 minutes a line plus remakes.
