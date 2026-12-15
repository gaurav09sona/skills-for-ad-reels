# Script and voice

Read this when you write the script, cast the voices and prepare the timeline.

## Script

- 90 to 110 words. Narration in a fast, bright tone reads at about 2.7 words per second once the lines are trimmed, so the voice runs 35 to 41 seconds.
- Talk to "you". No names. Short sentences of at most 15 words, in the words a 10-year-old uses.
- Put the game into every scene: servers, Robux, spawn, shop, ping, FPS (frames per second, how smooth a game runs).
- Use things every kid in the audience's country knows. For Brazil, that could be rice and beans, the school bus, a test or the family group chat.
- Keep every gag harmless. No hitting, no punishment, and the kid wins by a clever act, never by buying.
- The two turns are the payoff. The kid wins first, then the other side wins in one image and one line.

## Worked script

Script and scene list for "What if life had LAG?", 106 words, counting a hyphenated word as one:

| # | Who | Line | Seconds |
| --- | --- | --- | --- |
| 1 | Narrator | What if life had LAG? | 0.0 to 1.9 |
| 2 | Kid | Mom... I'm... lag-ging! | 2.1 to 4.1 |
| 3 | Narrator | Day 1! | 4.45 to 5.05 |
| 4 | Narrator | You run for the bus, freeze in mid-air and go back to spawn | 5.25 to 8.65 |
| 5 | Kid | Noooo! | 8.85 to 9.65 |
| 6 | Narrator | Day 2! | 10.0 to 10.6 |
| 7 | Narrator | In the test, the server deletes your answers three times | 10.8 to 13.7 |
| 8 | Teacher | Zero! | 13.9 to 14.5 |
| 9 | Narrator | Day 3! | 14.85 to 15.45 |
| 10 | Narrator | Mom calls you for dinner, and her voice is stuck... | 15.65 to 18.6 |
| 11 | Narrator | ...then ten DINNER calls arrive at once! | 18.8 to 21.0 |
| 12 | Narrator | Subscribe, and your ping drops a tiny bit | 21.2 to 23.7 |
| 13 | Narrator | Then you get tired | 24.0 to 25.0 |
| 14 to 16 | Narrator | Restart the router... close forty tabs... plug in the cable! | 25.2 to 27.75 |
| 17 | Narrator | Now you have a million FPS, the fastest in the server! | 28.0 to 31.4 |
| 18 | Kid | I won! | 31.6 to 32.3 |
| 19 | Mom | I got fast internet too, sweetie! | 32.8 to 34.8 |
| 20 | Narrator | And now bedtime arrives at a million FPS | 35.0 to 38.4 |
| 21 | Kid | Wait... what? | 38.7 to 39.7 |
| - | - | Hold, then rewind, no speech | 39.7 to 40.40 |

Scene notes: on Day 3, Mom's speech bubble shows a loading spinner, then ten "DINNER!" bubbles pop
out at once and bounce around the kitchen while the counter jumps by 10. The kid ducks and dodges
them. On the turn, the kid restarts the router, closes forty tabs and plugs in the cable, with a spark
on the plug and the FPS counter rocketing to one million. Nothing is bought. On the second turn, Mom
spins round holding her own fast router, and the bedroom clock races to bedtime.

Keyword colours in this script: LAG and ZERO in red, DINNER in pink for the parent, FPS in green and
MILLION in gold.

## Voice casting

| Role | Direction |
| --- | --- |
| Narrator | Bright and fast, the same voice across the channel |
| Kid | A high cartoon voice |
| Parent | Smart and amused |
| Teacher | Lower and dry |

Options, in order of preference:

1. **A local model** such as Kokoro-82M (Apache-2.0). It supports Brazilian Portuguese with language code `p`, but its non-English quality is thinner, so test it by ear.
2. **A cloud voice whose terms allow this use,** such as a paid cloud speech service.
3. **A free unofficial client of a browser read-aloud service,** such as edge-tts. It returns word boundaries and has good Portuguese voices, but the service has no published terms for this use. Use it only when the user accepts that.

A kid voice can come from an adult voice pitched up, for example FFmpeg's `rubberband=pitch=1.45`,
or from a voice's own pitch setting. Compare both in the samples.

## Numbered samples

Before recording everything, make one sample file per group:

- An announcer voice says "Kid, option 1", then the candidate plays, with 0.6 s of silence between items.
- Groups: each character's voice (3 to 5 options each, such as different pitch methods) and the tricky game words (lag, spawn, ping, FPS, router) in 2 or 3 spellings.
- The user picks by number.

## Respellings

Respell only in the voice text. The caption keeps the right spelling. For Portuguese voices, for
example, write LAG as "légui" and spawn as "spóun". Keep the original word when the samples show the
voice already reads it well. Translate ordinary words, such as "Day 1" to "Dia 1", in both the caption
and the voice.

## Recording and editing

1. Record one take per character, all of that character's lines joined with blank lines, asking for word boundaries.
2. Stop if the returned word count differs from the script. Punctuation such as "..." often causes it.
3. Retry when the service returns no audio.
4. Cut each line from its first word minus 0.06 s to its last word plus 0.15 s, never closer than 20 ms to a neighbouring word.
5. Shorten inner pauses longer than 0.22 s to 0.22 s by removing the middle, with 5 ms fades. Allow 0.30 s for a stammer line.
6. For a stammer, repeat the first syllable, such as "lag-lag-lagging", and map the caption to the first repeat.
7. Match each role's median loudness to the narrator's, then lift any line still more than 1.5 dB below.
8. Assemble with fixed gaps: 0.2 s normally, 0.32 s before a day card, 0.12 s in a fast montage, 0.4 to 0.6 s before the turn, the twist and the last line.
9. Never speed up the finished voice. Cut words instead.

## Timeline

Save `timeline.json` and load the same data in the film page:

```json
{ "duration": 39.7, "lines": [{ "id": 1, "role": "narrator", "caption": "What if life had LAG?", "start": 0.0, "end": 1.9, "gain_db": 0.0, "words": [{ "w": "What", "s": 0.0, "e": 0.22 }] }] }
```

The caption words pair one to one with the voice words. When a stammer or a spelled-out number
changes the voice word count, give the line a `map` list that pairs each caption word with its voice
word index.

Some voices return no word times, and a local model may give them only for English. Then force-align
the known text, which means matching it to the audio to find word times, with an aligner such as WhisperX, and say so in the report. A local Portuguese voice
may also need `espeak-ng` installed. When FFmpeg was built without `rubberband`, pitch a kid voice up
with `asetrate=48000*1.45,aresample=48000,atempo=0.69`.
