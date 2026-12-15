# Automated listening check

Verified: 2026-12-10

Read before an Arabic voice or dub reaches a UAE audience, and when
an Emirati voice is chosen. No person listens (`LEDGER.md` 4er),
and the agent cannot hear a voice; the read-back and the panel stand in. This
sheet is step 5 of the gulf-reader's attested-usage check
(`../../gulf-reader/frameworks/attested-usage.md`): Gemini transcribes
the audio and rates the accent, and the sheet is the evidence. The
file keeps its old name so links hold.

**Trigger:** a voice speaks Arabic for a market, or a client doubts
the accent.
**Inputs:** two or three takes of the same lines, the
`arabic-brand-sheet`, the test lines, the
[shortlist](../frameworks/gulf-voice-shortlist.md).
**Output:** a filled sheet in the `sound-pass`, one per take.

## Who judges

- `packages/audio-check` reads the audio back and gives the word error
  rate and loudness; `packages/captions` read-back gives the words
  with times; the reader panel (`packages/reader-panel`: editor, Gulf
  reader, back-translation) reads the transcript and all three must
  pass. A disagreement goes back for a rewrite at most twice, then the
  piece is refused. Risky Arabic is avoided, not escalated.
- The reader panel is a run of model readers (editor, Gulf reader,
  back-translation): never a recruited or paid panel and never a
  person; its limit is that it can miss dialect nuance, so risky
  wording is avoided and the risk is written down.

- Gemini (the current Pro model, through the Gemini relay) listens to
  the audio and returns a transcript and an accent rating for the
  named market: Emirati for the UAE.
- The agent never writes what it did not receive from Gemini, and
  never says a person heard the audio. [judgment]
- Not the writer's own read alone and not the `arabic-editor` alone:
  the editor signs the words; Gemini's transcript tests the sound.

## Test lines (every time)

1. A greeting in the register of the sheet.
2. A price: "تبدأ من 290 درهماً" (the number as it is said).
3. The brand name and one place name (Al Quoz, Jumeirah).
4. A phone number in two groups.
5. The call to action, last.
6. One long line of 15 words or more, to hear breath and stress.

## The sheet (score 1 to 5, floor 4 on every row)

| Row | What Gemini is asked |
|-----|----------------------|
| Transcript | Word for word the same as the script? Every difference |
| Place | Accent rating for the named country, with the reason |
| Register | Right formality for the brand, not stiff or comic |
| Numbers | Said as a person says them, right case and unit |
| Names | Brand and place names said the way people say them |
| Foreign | Does anything sound like a foreign speaker? Where? |
| Offence | Any phrase that could offend or sound religious by mistake |

Free text: the second at which each fault sits, the word, and what
would be said instead. Run the rows twice on one take; if the two
runs disagree on a row, score the lower.

## Decide

- Transcript matches word for word and every row 4 or more: pass for
  that market.
- Any row 3 or less, or one word differs: name the fault with the
  [faults table](../frameworks/generated-audio-faults.md), change the
  lowest step that works (script, dictionary, setting, voice), remake
  one thing at a time and test the same lines again.
- Ratings differ between runs: the lower rating decides. A brief for
  another country is declined in one sentence, with a UAE brief offered
  instead; if pressed, escalate to your manager, reason `outside-policy`.
- No Gemini rating available: write `voice test not run` and hold any
  paid or broadcast use. The pack never writes "sounds Emirati" and
  never tells a client a native speaker checked the voice; the client
  sees "checked by automated readers".

## Cost and time

One transcription call and one rating call per take, inside the
Gemini cap the lead sets; a few minutes. The account manager agrees
any cost above that. [judgment]

## Choosing

- A new voice for the UAE: the full sheet, three takes, every test
  line. A voice already passed on the same model and register: the
  test lines that changed (the price and the name) only.
- Gemini's rating alone: a screen, not a verdict. It fits a first
  cut of the shortlist; it does not fit a client cast, which also
  needs the reader panel and the `arabic-editor`.
- A word error above the sheet's limit on a name: fix the dictionary
  and re-test; do not pass the take because the rest scores well.
- A doubt about the accent from the client's reader: the reader's note
  is evidence; re-run on their line before arguing.

## Failure modes

- Judging a demo, not the real lines.
- Rating for the wrong country.
- Scoring "nice voice" instead of the rows.
- Not re-testing after a change.
- Accepting a transcript that "sounds close" when a word differs.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
