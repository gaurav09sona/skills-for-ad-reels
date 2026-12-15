# Phase 4 · Writing the script

## One beat per shot, never two

If two ideas both want the same shot, cut one or move it to a different moment. Doubling up reads as clutter no matter how the fade timing is tuned, see [architecture.md](architecture.md#adaptive-fade-windows) for why overlapping text is a structural problem, not a styling one.

## Copy length must match shot length

Check the Shot Map from Phase 1 before writing, not after. A 0.5-second cut gets a label and one short line, no paragraph, because there's no time for anyone to read a paragraph before the frame changes. A 2.5-second hold can carry thirty or forty words. Writing without the Shot Map in front of you produces text that's paced for an average shot length that doesn't exist anywhere in the actual edit.

## Never print a word the footage is already showing

If the video itself has a title card, on-screen caption, or burned-in text at some moment, the page's own copy at that same moment must not restate it. Two copies of the same word stacked on screen doesn't read as intentional reinforcement, it reads as a bug, like the page glitched and duplicated a layer. This has actually happened (a title card reading a single word, with the page's own headline landing on the same word at the same scroll position) and the fix was moving the page's text to a different, nearby beat rather than trying to make the duplication look deliberate.

You will not reliably catch this by re-reading the Shot Map. Catch it by looking at an actual screenshot of that moment during Phase 7, collisions like this are obvious in a picture and easy to miss in your own reasoning about timecodes.

## Research the subject properly

Specific, checkable facts are what separate this from marketing filler. A number, a date, a name, a mechanism, something a reader could independently verify, carries far more weight than an adjective. If you can't verify a specific-sounding claim, cut it rather than presenting it as fact. This applies to any subject: a product's real specifications, a person's real history for a resume site, an event's real details for a recap page. Never invent a number to fill a gap in the copy.

## Anti-slop rules, enforced without exception

- No generic numbering (`01 / 02 / 03`) as a structural device.
- No em dashes anywhere in the copy. Use a full stop or restructure the sentence.
- No cheap gradients as a design crutch, no neon, no "AI purple-to-pink."
- Avoid the tell-tale vocabulary: "elevate", "unleash", "seamless", "game-changing", "in today's world", "step into", "experience the future of."
- Write plain declaratives. The premium feeling should come from restraint, pacing, and whitespace, not from adjectives working overtime to claim it.

## Structure copy as data, not JSX

Every beat, chapter name, gallery card caption, hotspot label, and stat should live in one content file (e.g. `lib/film.js` or equivalent), each beat carrying the exact timecode it belongs to. Components read this data and stay dumb, they don't contain hardcoded strings. This means retiming the film, translating the copy, or reskinning the whole page for a different subject later is a single-file edit rather than a hunt through component trees. See [architecture.md](architecture.md#author-in-timecode-render-in-scroll-space) for how the timecode field is consumed.

## Worked example

From a luxury car film, a beat timed to a 2.3-second hold on a detail shot of an interior speaker grille:

> **Label:** Acoustics
> **Head:** You feel the bottom octave in your spine.
> **Body:** Fifteen speakers, seventeen hundred and fifty watts, four-dimensional surround. Two resonance transducers are mounted in the seat frames so the lowest frequencies arrive through the body instead of the ear.

Notice the specific numbers (verified against real spec sheets, not invented), the plain declarative sentences, and the total length calibrated to a shot that holds for a bit over two seconds, long enough for one short paragraph, not longer.
